"""Fable brief 41, part 2a: the Team timeline's retention curve, player level (A1). See PREREGISTERED.txt.
Usage: python3 tl41.py REPO RAW_DIR   (RAW_DIR: nflverse stats_YYYY.csv 2010-2025 and players.csv)"""
import sys, json, pickle
import numpy as np, pandas as pd
from scipy.stats import spearmanr
ROOT, RAW = sys.argv[1], sys.argv[2]; NB = 2000
CUR = json.load(open(f"{ROOT}/data/age-curves.json"))["ageCurves"]["table"]; START = CUR["start"]
TOPN = {"QB": 24, "RB": 36, "WR": 48, "TE": 18}
fr = [pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr"]) for y in range(2010, 2026)]
wk = pd.concat(fr); wk = wk[(wk.season_type == "REG") & wk.position.isin(list(TOPN))]
ss = wk.groupby(["player_id", "season"]).agg(n=("player_display_name", "first"), pos=("position", "last"), gp=("week", "count"), pts=("fantasy_points_ppr", "sum")).reset_index()
ss["ppg"] = ss.pts / ss.gp
pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False)[["gsis_id", "birth_date"]].dropna().drop_duplicates("gsis_id"); bd = dict(zip(pl.gsis_id, pl.birth_date))
ss["age"] = [(pd.Timestamp(year=int(s), month=9, day=1) - pd.Timestamp(bd[p])).days / 365.25 if p in bd else np.nan for p, s in zip(ss.player_id, ss.season)]
OK = {(p, s): v for p, s, v, g in zip(ss.player_id, ss.season, ss.ppg, ss.gp) if g >= 8}
q = ss[(ss.gp >= 8) & ss.age.notna()].copy()
q["rk"] = q.groupby(["season", "pos"]).ppg.rank(ascending=False, method="first")
q["top"] = [r <= TOPN[p] for r, p in zip(q.rk, q.pos)]
q["n1"] = [OK.get((p, s + 1), 0.0) for p, s in zip(q.player_id, q.season)]; q["n2"] = [OK.get((p, s + 2), 0.0) for p, s in zip(q.player_id, q.season)]
q["y1"], q["y2"] = q.n1 / q.ppg, q.n2 / q.ppg; q["a"] = np.floor(q.age).astype(int)
cur = lambda pos, a, T=CUR: T[pos][int(max(0, min(len(T[pos]) - 1, a - START)))]
q["c1"] = [cur(p, a) for p, a in zip(q.pos, q.a)]; q["c2"] = [cur(p, a) * cur(p, a + 1) for p, a in zip(q.pos, q.a)]
pickle.dump(q, open("tl_rows.pkl", "wb"))

# ---- rebuild attempt: median ratio among 8+ game pairs x share with 8+ games, 3-year windows, non-increasing after peak
def build(df):
    T = {"start": START}
    for pos in TOPN:
        d = df[df.pos == pos]; out = []
        for a in range(START, START + len(CUR[pos])):
            w = d[d.a.between(a - 1, a + 1)]; both = w[w.n1 > 0]
            out.append((both.y1.median() * (w.n1 > 0).mean()) if len(w) >= 5 and len(both) >= 3 else np.nan)
        s = pd.Series(out).ffill().bfill().values.copy(); pk = int(np.nanargmax(s[:8]))
        for i in range(pk + 1, len(s)): s[i] = min(s[i], s[i - 1])
        T[pos] = list(np.round(s, 3))
    return T
base_in = q[q.season.between(2015, 2023)]
print("REBUILD: shipped curve against three readings of 'starter-level PPG' (base seasons 2015-2023; mean absolute gap, ages 23-31)")
best = None
for lab, m in (("top-N set", base_in.top), ("12+ PPG", base_in.ppg >= 12), ("10+ PPG", base_in.ppg >= 10), ("8+ PPG", base_in.ppg >= 8)):
    T = build(base_in[m]); gaps = {p: float(np.mean([abs(T[p][i] - CUR[p][i]) for i in range(2, 11)])) for p in TOPN}
    print(f"  {lab:10s} " + " ".join(f"{p} {g:.3f}" for p, g in gaps.items()) + f" | max {max(gaps.values()):.3f}")
    if best is None or max(gaps.values()) < best[0]: best = (max(gaps.values()), lab, m)
print("  shipped RB:", CUR["RB"][:11]); print("  rebuilt RB (" + best[1] + "):", build(base_in[best[2]])["RB"][:11])
print("  shipped WR:", CUR["WR"][:11]); print("  rebuilt WR (" + best[1] + "):", build(base_in[best[2]])["WR"][:11])
REB = best[0] <= 0.02
print(f"  -> {'MATCH: leave-one-season-out rebuild used below' if REB else 'NO MATCH within 0.02: the rebuild is not used; held-out seasons carry the test'}")

R = q[q.top & q.season.between(2010, 2024)].copy()
R["grp"] = np.where(R.season <= 2013, "held out 2010-13", np.where(R.season == 2014, "2014 (edge)", np.where(R.season <= 2023, "in-sample 2015-23", "held out 2024")))
BANDS = {"QB": [(0, 27, "to 27"), (28, 32, "28-32"), (33, 99, "33+")], "RB": [(0, 24, "to 24"), (25, 26, "25-26"), (27, 99, "27+")], "WR": [(0, 25, "to 25"), (26, 29, "26-29"), (30, 99, "30+")], "TE": [(0, 26, "to 26"), (27, 30, "27-30"), (31, 99, "31+")]}
def flat_for(rows, col):   # one ratio per position from the OTHER seasons
    out = np.empty(len(rows))
    for i, (p, s) in enumerate(zip(rows.pos, rows.season)): out[i] = R[(R.pos == p) & (R.season != s)][col].mean()
    return out
HO = R[R.grp.isin(["held out 2010-13", "held out 2024"])].copy(); IN = R[R.grp == "in-sample 2015-23"].copy()
for nm, D in (("HELD OUT (base 2010-2013 and 2024)", HO), ("IN-SAMPLE (base 2015-2023)", IN)):
    D = D.copy(); D["f1"] = flat_for(D, "y1")
    print(f"\n{nm}: {len(D)} player-seasons")
    print("  CALIBRATION, 1 year: curve said / happened (rows)")
    for pos in TOPN:
        cells = []
        for lo, hi, lab in BANDS[pos]:
            g = D[(D.pos == pos) & D.a.between(lo, hi)]; cells.append(f"{lab}: {g.c1.mean():.2f} / {g.y1.mean():.2f} ({len(g)})")
        g = D[D.pos == pos]; print(f"    {pos}  all {g.c1.mean():.2f} / {g.y1.mean():.2f} ({len(g)}) | " + " | ".join(cells) + f" | played 8+ next season {100 * (g.n1 > 0).mean():.0f}%")
    print("  LEVEL, mean absolute error of next-season PPG (missed season = 0): curve / flat ratio / same as this season")
    for pos in list(TOPN) + ["ALL"]:
        g = D if pos == "ALL" else D[D.pos == pos]
        print(f"    {pos:3s} {np.abs(g.ppg * g.c1 - g.n1).mean():.2f} / {np.abs(g.ppg * g.f1 - g.n1).mean():.2f} / {np.abs(g.ppg - g.n1).mean():.2f}")
def order(D, c, y, n):
    rows = []
    for (s, p), g in D.groupby(["season", "pos"]):
        if len(g) < 8: continue
        rows.append((s, p, spearmanr(g.ppg * g[c], g[n])[0], spearmanr(g.ppg, g[n])[0]))
    return pd.DataFrame(rows, columns=["season", "pos", "aged", "plain"])
rng = np.random.default_rng(41)
def rg(o, pos=None):
    o = o if pos is None else o[o.pos == pos]; ys = sorted(o.season.unique()); by = {s: o[o.season == s] for s in ys}
    d = (o.aged - o.plain).mean(); bs = [pd.concat([by[s] for s in rng.choice(ys, len(ys))]).pipe(lambda x: (x.aged - x.plain).mean()) for _ in range(NB)]
    return f"aged {o.aged.mean():.3f}, plain PPG {o.plain.mean():.3f}, difference {d:+.3f} ({np.percentile(bs, 5):+.3f} to {np.percentile(bs, 95):+.3f}), aged better in {int((o.groupby('season').apply(lambda x: (x.aged - x.plain).mean()) > 0).sum())} of {len(ys)} seasons"
print("\nORDER within position and season (rank correlation with what happened; the page shows ranks only)")
for nm, D in (("HELD OUT", HO), ("IN-SAMPLE", IN), ("ALL 2010-2024", R)):
    o1 = order(D, "c1", "y1", "n1"); print(f"  {nm}, 1 year: {rg(o1)}")
    for pos in TOPN: print(f"      {pos}: {rg(o1, pos)}")
    D2 = D[D.season <= 2023]; o2 = order(D2, "c2", "y2", "n2"); print(f"  {nm}, 2 years: {rg(o2)}")
print("\nTWO YEARS, calibration (held out, base 2010-2013): curve x curve said / happened")
D = HO[HO.season <= 2013]
for pos in TOPN:
    print(f"    {pos} " + " | ".join(f"{lab}: {D[(D.pos == pos) & D.a.between(lo, hi)].c2.mean():.2f} / {D[(D.pos == pos) & D.a.between(lo, hi)].y2.mean():.2f} ({len(D[(D.pos == pos) & D.a.between(lo, hi)])})" for lo, hi, lab in BANDS[pos]))
