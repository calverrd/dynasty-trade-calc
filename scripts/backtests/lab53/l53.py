#!/usr/bin/env python3
"""Lab 53: J10 team timeline, team-level check of the age curve. Plan: lab53_plan_team_timeline.txt (filed first).
Rows as brief41/tl41.py, leagues as brief41/tl41_teams.py, on base seasons 1999-2024.
Curves: S shipped ageCurves.table, F one flat ratio per position, R tl41's build() recipe on 10+ PPG rows, P plain PPG.
F and R out-of-fold two ways: leave one base season out (main) and walk-forward (from base 2004).
Usage: python3 l53.py REPO RAW_DIR   (RAW_DIR: nflverse stats_1999.csv .. stats_2025.csv and players.csv)"""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import rankdata
ROOT, RAW = sys.argv[1], sys.argv[2]; NB = 5000; NLG = 200
CUR = json.load(open(f"{ROOT}/data/age-curves.json"))["ageCurves"]["table"]; START = CUR["start"]
TOPN = {"QB": 24, "RB": 36, "WR": 48, "TE": 18}; POOL = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}; NEED = {"QB": 2, "RB": 5, "WR": 6, "TE": 2}
FIRST, LAST = 1999, 2025; BASES = range(FIRST, LAST); WF0 = 2004
HELD = [s for s in BASES if s <= 2013 or s == 2024]; B41 = [2010, 2011, 2012, 2013, 2024]

# ---------------- rows (tl41.py, window widened) ----------------
fr = [pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr"]) for y in range(FIRST, LAST + 1)]
wk = pd.concat(fr); wk = wk[(wk.season_type == "REG") & wk.position.isin(list(TOPN))]
ss = wk.groupby(["player_id", "season"]).agg(n=("player_display_name", "first"), pos=("position", "last"), gp=("week", "count"), pts=("fantasy_points_ppr", "sum")).reset_index()
ss["ppg"] = ss.pts / ss.gp
pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False)[["gsis_id", "birth_date"]].dropna().drop_duplicates("gsis_id"); bd = dict(zip(pl.gsis_id, pl.birth_date))
ss["age"] = [(pd.Timestamp(year=int(s), month=9, day=1) - pd.Timestamp(bd[p])).days / 365.25 if p in bd else np.nan for p, s in zip(ss.player_id, ss.season)]
OK = {(p, s): v for p, s, v, g in zip(ss.player_id, ss.season, ss.ppg, ss.gp) if g >= 8}
q = ss[(ss.gp >= 8) & ss.age.notna() & (ss.season < LAST)].copy()
print(f"LAB 53. 8+ game player-seasons, base {FIRST}-{LAST - 1}: {len(q)}; without a birth date (dropped): {int(((ss.gp >= 8) & ss.age.isna() & (ss.season < LAST)).sum())}")
q["rk"] = q.groupby(["season", "pos"]).ppg.rank(ascending=False, method="first")
q["top"] = [r <= TOPN[p] for r, p in zip(q.rk, q.pos)]
q["n1"] = [OK.get((p, s + 1), 0.0) for p, s in zip(q.player_id, q.season)]; q["n2"] = [OK.get((p, s + 2), 0.0) for p, s in zip(q.player_id, q.season)]
q["y1"], q["y2"] = q.n1 / q.ppg, q.n2 / q.ppg; q["a"] = np.floor(q.age).astype(int)
ci = lambda T, pos, a: T[pos][int(max(0, min(len(T[pos]) - 1, a - START)))]

# ---------------- curves ----------------
def build(df):   # tl41.py's build(), unchanged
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
TOP = q[q.top]; TEN = q[q.ppg >= 10]
def curves_for(s, walk):
    """(F1, F2, R) fit without base season s: leave-one-out, or walk-forward (1 year: base <= s-1; 2 years: base <= s-2)."""
    if walk: t1, t2, tr = TOP[TOP.season <= s - 1], TOP[TOP.season <= s - 2], TEN[TEN.season <= s - 1]
    else: t1, t2, tr = TOP[TOP.season != s], TOP[(TOP.season != s) & (TOP.season <= LAST - 2)], TEN[TEN.season != s]
    F1 = {p: t1[t1.pos == p].y1.mean() for p in TOPN}; F2 = {p: t2[t2.pos == p].y2.mean() for p in TOPN}
    return F1, F2, build(tr)
CV = {(s, w): curves_for(s, w) for s in BASES for w in (False, True) if not (w and s < WF0)}
for s, w in [(2005, False), (2005, True), (2020, False)]:
    print(f"  example curve, base {s} {'walk-forward' if w else 'leave-one-out'}: flat {', '.join(f'{p} {v:.3f}' for p, v in CV[(s, w)][0].items())} | rebuilt RB {CV[(s, w)][2]['RB'][:9]}")
print(f"  shipped RB {CUR['RB'][:9]}")
def vals(D, s):
    V = {"P": D.ppg.values, "n1": D.n1.values, "n2": D.n2.values,
         "S1": D.ppg.values * np.array([ci(CUR, p, a) for p, a in zip(D.pos, D.a)]),
         "S2": D.ppg.values * np.array([ci(CUR, p, a) * ci(CUR, p, a + 1) for p, a in zip(D.pos, D.a)])}
    for tag, w in (("", False), ("w", True)):
        if (s, w) not in CV: continue
        F1, F2, Rb = CV[(s, w)]
        V["F1" + tag] = D.ppg.values * np.array([F1[p] for p in D.pos]); V["F2" + tag] = D.ppg.values * np.array([F2[p] for p in D.pos])
        V["R1" + tag] = D.ppg.values * np.array([ci(Rb, p, a) for p, a in zip(D.pos, D.a)])
        V["R2" + tag] = D.ppg.values * np.array([ci(Rb, p, a) * ci(Rb, p, a + 1) for p, a in zip(D.pos, D.a)])
    return V

# ---------------- player level (reported) ----------------
def rc(a, b): return np.corrcoef(rankdata(a), rankdata(b))[0, 1]
print("\nPLAYER LEVEL (top-N rows; leave-one-out F and R). Order = rank correlation with next-season PPG x ratio within position and season, minus plain PPG's.")
pr = []
for s in BASES:
    D = TOP[TOP.season == s].reset_index(drop=True); V = vals(D, s)
    for pos in TOPN:
        m = (D.pos == pos).values
        if m.sum() < 8: continue
        pr.append(dict(s=s, pos=pos, P=rc(V["P"][m], D.n1.values[m]), S=rc(V["S1"][m], D.n1.values[m]), R=rc(V["R1"][m], D.n1.values[m]),
                       eS=np.abs(V["S1"][m] - D.n1.values[m]).mean(), eF=np.abs(V["F1"][m] - D.n1.values[m]).mean(), eR=np.abs(V["R1"][m] - D.n1.values[m]).mean(),
                       eP=np.abs(V["P"][m] - D.n1.values[m]).mean(), n=int(m.sum())))
PR = pd.DataFrame(pr)
for nm, sel in (("held out from S (1999-2013, 2024)", PR.s.isin(HELD)), ("brief 41's set (2010-13, 2024)", PR.s.isin(B41)), ("all 1999-2024", PR.s >= FIRST)):
    x = PR[sel]; w = x.n
    print(f"  {nm}: order S {x.S.mean() - x.P.mean():+.3f}, R {x.R.mean() - x.P.mean():+.3f} (F = plain PPG within a position) | next-PPG error S {np.average(x.eS, weights=w):.2f}, F {np.average(x.eF, weights=w):.2f}, R {np.average(x.eR, weights=w):.2f}, same as now {np.average(x.eP, weights=w):.2f} ({int(w.sum())} rows)")

# ---------------- team level (tl41_teams.py's leagues) ----------------
rng = np.random.default_rng(41)
SLOTS = (("QB", 1), ("RB", 2), ("WR", 2), ("TE", 1))
def lineup_all(M, pos):
    """best QB, 2 RB, 2 WR, TE, 2 FLEX for one roster, for every column of M (players x values) at once"""
    tot = np.zeros(M.shape[1]); rest = []
    for p, k in SLOTS:
        v = -np.sort(-M[pos == p], axis=0); tot += v[:k].sum(0)
        if p != "QB": rest.append(v[k:])
    r = -np.sort(-np.vstack(rest), axis=0); return tot + r[:2].sum(0)
def deal(D, tilted):   # tl41_teams.py's deal(), unchanged
    order = rng.permutation(12); taste = rng.standard_normal(12) if tilted else np.zeros(12)
    avail = {p: list(D[D.pos == p].sort_values("ppg", ascending=False).index) for p in POOL}
    need = [dict(NEED) for _ in range(12)]; rosters = [[] for _ in range(12)]
    az = (D.age - D.age.mean()) / D.age.std()
    for rd in range(15):
        for t in (order if rd % 2 == 0 else order[::-1]):
            opts = [p for p in POOL if need[t][p] > 0 and avail[p]]
            if not opts: continue
            p = opts[rng.integers(len(opts))]
            if tilted:
                c = avail[p][:6]; i = c[int(np.argmax([taste[t] * az[j] for j in c]))]
            else: i = avail[p][0]
            avail[p].remove(i); need[t][p] -= 1; rosters[t].append(i)
    return rosters
TL = ["S", "F", "R", "Fw", "Rw"]
rows, lab = [], []
for s in BASES:
    D = q[q.season == s].copy(); D = D[[r <= POOL[p] for r, p in zip(D.rk, D.pos)]].reset_index(drop=True)
    V = vals(D, s); keys = list(V); M = np.column_stack([V[k] for k in keys]); col = {k: i for i, k in enumerate(keys)}; pos = D.pos.values
    for mode in ("random", "tilted"):
        for _ in range(NLG):
            Rs = deal(D, mode == "tilted"); T = np.array([lineup_all(M[r], pos[r]) for r in Rs])
            g = lambda k: T[:, col[k]]
            out = dict(s=s, mode=mode, P1=rc(g("P"), g("n1")), P2=rc(g("P"), g("n2")) if s <= LAST - 2 else np.nan)
            for c in TL:
                c1, c2 = (c + "1") if len(c) == 1 else (c[0] + "1w"), (c + "2") if len(c) == 1 else (c[0] + "2w")
                if c1 not in col: continue
                out[c + "_1"] = rc(g(c1), g("n1")); out[c + "_2"] = rc(g(c2), g("n2")) if s <= LAST - 2 else np.nan
                if s <= LAST - 2 and len(c) == 1:
                    r0, r2, rt = rankdata(-g("P")), rankdata(-g(c2)), rankdata(-g("n2"))
                    for i in range(12):
                        d = r0[i] - r2[i]; lab.append((s, mode, c, "down" if d <= -3 else "up" if d >= 3 else "none", rt[i] - r0[i], r0[i]))
            rows.append(out)
R = pd.DataFrame(rows); L = pd.DataFrame(lab, columns=["s", "mode", "curve", "lab", "mv", "r0"]); R.to_csv("l53_leagues.csv", index=False)
brng = np.random.default_rng(53)
def boot(m):
    m = m.dropna(); ys = np.array(m.index); v = m.values; bs = np.array([v[brng.integers(0, len(v), len(v))].mean() for _ in range(NB)])
    return m.mean(), bs, int((m > 0).sum()), len(m)
def line(x, a, b, yrs):
    """season means of (a - b) on seasons yrs"""
    m = (x[a] - x[b]).groupby(x.s).mean(); m = m[m.index.isin(yrs)]; mu, bs, pos_, n = boot(m)
    return mu, bs, f"{mu:+.3f} ({np.percentile(bs, 5):+.3f} to {np.percentile(bs, 95):+.3f}; 2.5th {np.percentile(bs, 2.5):+.3f}), positive in {pos_} of {n}"
print("\nTEAM LEVEL, made-up 12-team leagues (200 per base season and mode). Rank correlation of team order with truth.")
print("Each curve minus today's order (P); then each challenger minus the shipped curve (S).")
WFH = [s for s in HELD if s >= WF0]
for mode in ("random", "tilted"):
    x = R[R["mode"] == mode]
    print(f"\n  {mode}: today's order alone {x.P1.mean():.3f} (1 year), {x.P2.mean():.3f} (2 years)")
    for nm, yrs in (("held out from S (1999-2013, 2024)", HELD), ("brief 41's set (2010-13, 2024)", B41), ("all 1999-2024", list(BASES))):
        print(f"    {nm}:")
        for c in ("S", "F", "R"):
            print(f"      {c} - P   1 year {line(x, c + '_1', 'P1', yrs)[2]} | 2 years {line(x, c + '_2', 'P2', yrs)[2]}")
        for c in ("F", "R"):
            print(f"      {c} - S   1 year {line(x, c + '_1', 'S_1', yrs)[2]} | 2 years {line(x, c + '_2', 'S_2', yrs)[2]}")
    for c in ("Fw", "Rw"):
        print(f"    walk-forward {c[0]} - S on S's held-out seasons from {WF0} ({len(WFH)}): 1 year {line(x, c + '_1', 'S_1', WFH)[2]} | 2 years {line(x, c + '_2', 'S_2', [s for s in WFH if s <= LAST - 2])[2]}")

print("\nDECISION RULE (S's held-out seasons 1999-2013 and 2024)")
xt, xr = R[R["mode"] == "tilted"], R[R["mode"] == "random"]; res = {}
for c in ("F", "R"):
    m1, bs1, _ = line(xt, c + "_1", "S_1", HELD); m2 = line(xr, c + "_1", "S_1", HELD)[0]; m3 = line(xt, c + "_2", "S_2", HELD)[0]; m4 = line(xt, c + "w_1", "S_1", WFH)[0]
    rule = dict(r1=m1 > 0 and np.percentile(bs1, 2.5) > 0, r2=m2 >= 0, r3=m3 >= 0, r4=m4 > 0); res[c] = (all(rule.values()), m1)
    print(f"  {c}: 1. tilted 1yr {m1:+.3f}, 2.5th {np.percentile(bs1, 2.5):+.3f} {'ok' if rule['r1'] else 'NO'} | 2. random 1yr {m2:+.3f} {'ok' if rule['r2'] else 'NO'} | 3. tilted 2yr {m3:+.3f} {'ok' if rule['r3'] else 'NO'} | 4. walk-forward tilted 1yr {m4:+.3f} {'ok' if rule['r4'] else 'NO'} -> {'CANDIDATE' if all(rule.values()) else 'no'}")
win = [c for c in res if res[c][0]]
print("  VERDICT: " + (f"{max(win, key=lambda c: res[c][1])} is J10's January candidate" if win else "neither passes; S stays and January re-grades it with base 2025"))

print("\nBADGES (rank moves 3+ places now -> year 2 under each curve), base seasons 1999-2023; truth = year-2 rank minus today's")
for mode in ("random", "tilted"):
    for nm, yrs in (("held out from S (1999-2013)", [s for s in HELD if s <= 2013]), ("all 1999-2023", list(range(FIRST, LAST - 1)))):
        out = []
        for c in ("S", "F", "R"):
            x = L[(L["mode"] == mode) & (L.curve == c) & L.s.isin(yrs)]; base = x[x.lab == "none"].groupby("r0").mv.agg([lambda v: (v > 0).mean(), lambda v: (v < 0).mean()]); base.columns = ["dn", "up"]
            parts = []
            for lb, colb in (("down", "dn"), ("up", "up")):
                g = x[(x.lab == lb) & x.r0.isin(base.index)]
                if not len(g): parts.append(f"{lb} none"); continue
                own = (g.mv > 0).mean() if lb == "down" else (g.mv < 0).mean()
                parts.append(f"{lb} {100 * len(g) / len(x):.0f}% of teams, right {100 * own:.0f}% vs {100 * base.loc[g.r0][colb].mean():.0f}% same-rank unlabelled")
            out.append(f"{c}: " + "; ".join(parts))
        print(f"  {mode:7s} {nm}: " + " | ".join(out))
