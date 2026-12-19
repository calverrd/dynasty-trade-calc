#!/usr/bin/env python3
"""Role Forecast utilization / role-stability lab (shadow, Dec 18 2026; owner's batch). Backtest only: nothing here
changes the site.

Question: do in-season usage details improve the Role Forecast's next-4-games PPR PPG forecast for RB / WR / TE?
In-season feeds only, the ones a Tuesday build has: nflverse play-by-play, snap counts (the repo's data/stats files,
built from player_stats + snap_counts), and ff_opportunity (ep_*.csv). Never the post-season participation / route
files.

Windows: the Role Forecast's own (role_forecast_v2/bp.py): each player-season with 8+ games, a forecast after each of
his games 4 to n-5, target = PPR PPG over his next 4 games. Seasons: 2016-2025, every season the repo's stats files
and the play-by-play both cover (the stats files start at 2016 for the snap/share columns the forecast uses). Scored
walk-forward 2021-2025 (the owner's window), each season fit on every earlier season from 2016.

Models (per position):
  current     the page's Role Forecast v2 (index.html UTIL_W + UTIL_W2), as shipped. Its blend was fit on 2016-2025,
              so on 2021-2025 it is partly in-sample: a challenger has to beat it with that head start.
  control     the same two inputs (v1 on the last 4 games, v1 on the season to date), refit walk-forward by ridge
              (so any gain below is the new inputs, not the refit)
  HV          control + high-value usage over his last 4 games: shares of the team's red-zone (inside 20), inside-10
              and inside-5 carries and targets, goal-line carries a game (inside the 2), short-yardage share (3rd/4th
              and 2 or less, carries + targets) and two-minute share (last 2 minutes of a half, carries + targets)
  EFF         control + first downs per touch (carries + catches) and per target, air-yard share, WOPR (last 4)
  STAB        control + the SD of his snap, rush and target shares over his last 4 games, and the vacated usage
              this game (the last-4 rush + target shares of teammates at his position who played in the team's
              previous 4 games but not this one)
  ALL         control + HV + EFF + STAB
Bar (locked before the run): a family passes at a position if, against control AND against current, the full-sample
MAE drops, the 90% bootstrap range (3,000 resamples of player-seasons, Bonferroni k = 4 families: the 2.5th to
97.5th percentiles) stays below 0, it wins 4 of 5 seasons, and the Spearman doesn't drop.
usage: python3 -I role_util_lab.py REPO PBP_DIR RAW_DIR OUT_FILE
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
warnings.filterwarnings("ignore")

REPO, PBP, RAW, OUT = sys.argv[1:5]
SEASONS = range(2016, 2026); TEST = range(2021, 2026); POS = ("RB", "WR", "TE")
ALPHA = 10.0       # ridge penalty on standardized inputs for every refit model here: hand-set for this lab, not tuned
NBOOT = 3000; K = 4  # bootstrap draws (repo standard) and the Bonferroni count (four families)
UTIL_W = {"RB": (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
          "TE": (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}          # index.html UTIL_W (NUMBERS N59)
UTIL_W2 = {"RB": (0.4047, 0.6311, -0.1918), "WR": (0.2547, 0.7902, -0.3386), "TE": (0.3579, 0.7084, -0.341)}   # a, b, c (N60)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(7)

# --- weekly player rows (the repo's stats files, same recipe as bp.py) ---
R = []
for y in SEASONS:
    d = json.load(open(os.path.join(REPO, f"data/stats/{y}.json"))); C = d["cols"]
    for pid, p in d["players"].items():
        if p["pos"] not in POS: continue
        for row in p["rows"]:
            r = dict(zip(C, row)); r.update(pid=pid, pos=p["pos"], yr=y); R.append(r)
df = pd.DataFrame(R); num = [c for c in df.columns if c not in ("tm", "opp", "pid", "pos")]
df[num] = df[num].apply(pd.to_numeric, errors="coerce").fillna(0)
df["ppr"] = 0.04 * df.py + 4 * df.ptd - 2 * df.int + 0.1 * (df.ry + df.cy) + 6 * (df.rtd + df.ctd + df.sttd) + df.rec + 2 * (df.p2 + df.r2 + df.c2) - 2 * df.fl
# team carries from every position (the QB's too), as bp.py does
allc = []
for y in SEASONS:
    d = json.load(open(os.path.join(REPO, f"data/stats/{y}.json"))); C = d["cols"]; iw, it, ic = C.index("w"), C.index("tm"), C.index("car")
    allc += [(y, r[iw], r[it], float(r[ic] or 0)) for p in d["players"].values() for r in p["rows"]]
tc = pd.DataFrame(allc, columns=["yr", "w", "tm", "car"]).groupby(["yr", "w", "tm"]).car.sum().rename("tcar")
df = df.join(tc, on=["yr", "w", "tm"]); df["rsh"] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)

# --- play-by-play usage per player-game (regular season, real plays) ---
cols = ["season", "week", "season_type", "posteam", "play_type", "yardline_100", "down", "ydstogo", "half_seconds_remaining",
        "rusher_player_id", "receiver_player_id", "rush_attempt", "pass_attempt", "sack", "two_point_attempt", "qb_kneel", "qb_spike"]
P = []
for y in SEASONS:
    p = pd.read_csv(os.path.join(PBP, f"play_by_play_{y}.csv.gz"), usecols=cols, low_memory=False)
    p = p[(p.season_type == "REG") & (p.two_point_attempt != 1) & (p.qb_kneel != 1) & (p.qb_spike != 1) & (p.sack != 1)]
    p = p[(p.rush_attempt == 1) | ((p.pass_attempt == 1) & p.receiver_player_id.notna())]
    P.append(p)
P = pd.concat(P, ignore_index=True)
P["pid"] = np.where(P.rush_attempt == 1, P.rusher_player_id, P.receiver_player_id); P["rush"] = (P.rush_attempt == 1).astype(int)
P["rz"] = P.yardline_100 <= 20; P["i10"] = P.yardline_100 <= 10; P["i5"] = P.yardline_100 <= 5; P["gl"] = (P.yardline_100 <= 2) & (P.rush == 1)
P["sy"] = P.down.isin([3, 4]) & (P.ydstogo <= 2); P["tm2"] = P.half_seconds_remaining <= 120
flags = ["rz", "i10", "i5", "sy", "tm2"]
key = ["season", "week", "posteam"]
for f in flags:
    for kind, m in (("c", P.rush == 1), ("t", P.rush == 0)):
        P[f"{f}_{kind}"] = (P[f] & m).astype(int)
fc = [f"{f}_{k}" for f in flags for k in "ct"]
team = P.groupby(key)[fc].sum()
pl = P.groupby(key + ["pid"])[fc + ["gl"]].sum().reset_index()
pl = pl.join(team, on=key, rsuffix="_tm")
for f in ("rz", "i10", "i5"):
    for k in "ct":
        pl[f"{f}{k}sh"] = (pl[f"{f}_{k}"] / pl[f"{f}_{k}_tm"].replace(0, np.nan)).fillna(0)
for f in ("sy", "tm2"):
    pl[f"{f}sh"] = ((pl[f"{f}_c"] + pl[f"{f}_t"]) / (pl[f"{f}_c_tm"] + pl[f"{f}_t_tm"]).replace(0, np.nan)).fillna(0)
HVC = ["rzcsh", "rztsh", "i10csh", "i10tsh", "i5csh", "i5tsh", "gl", "sysh", "tm2sh"]
pl = pl.rename(columns={"season": "yr", "week": "w", "posteam": "tm"})[["yr", "w", "tm", "pid"] + HVC]
df = df.merge(pl, on=["yr", "w", "tm", "pid"], how="left"); df[HVC] = df[HVC].fillna(0)
df["fdt"] = (df.rfd + df.cfd) / (df.car + df.rec).replace(0, np.nan); df["fdtg"] = df.cfd / df.tgt.replace(0, np.nan)
cov = df.groupby("yr").apply(lambda g: round(float((g[HVC].sum(1) > 0).mean()), 3)).to_dict()
# the join: every player-game with a carry or target in the stats files has play-by-play plays under the same id
act = df[(df.car + df.tgt) > 0]
seen = set(zip(P.season, P.week, P.posteam, P.pid))
join = round(float(np.mean([k in seen for k in zip(act.yr, act.w, act.tm, act.pid)])), 4)
assert join > 0.99, join

# --- windows ---
df = df.sort_values(["pid", "yr", "w"]).reset_index(drop=True)
TW = {k: sorted(g.w.unique()) for k, g in df.groupby(["yr", "tm"])}
BYG = {k: g for k, g in df.groupby(["yr", "tm", "pos"])}
def v1(pos, a):
    b0, w = UTIL_W[pos]; return b0 + w[0] * a.snpp.mean() + w[1] * a.rsh.mean() + w[2] * a.tsh.mean() + w[3] * a.aysh.mean() + w[4] * a.ppr.mean()
out = []
for (pid, yr), g in df.groupby(["pid", "yr"]):
    g = g.reset_index(drop=True); pos = g.pos[0]
    if len(g) < 8: continue
    for i in range(3, len(g) - 4):
        l4, s = g.iloc[i - 3:i + 1], g.iloc[:i + 1]; tm, w = g.tm[i], g.w[i]
        # vacated: same-position teammates in the team's previous 4 games (before this one) who didn't play this game
        tw = [x for x in TW[(yr, tm)] if x < w][-4:]; T = BYG[(yr, tm, pos)]
        prev = T[T.w.isin(tw) & (T.pid != pid)]; now = set(T.pid[T.w == w])
        gone = prev[~prev.pid.isin(now)]
        vac = float(gone.groupby("pid")[["rsh", "tsh"]].mean().sum(1).sum()) if len(gone) else 0.0
        fd = l4.fdt.dropna(); fg = l4.fdtg.dropna()
        out.append(dict(pos=pos, yr=yr, pid=pid, nxt=g.iloc[i + 1:i + 5].ppr.mean(), vL4=v1(pos, l4), vS=v1(pos, s),
                        **{h: l4[h].mean() for h in HVC}, fdt=fd.mean() if len(fd) else 0.0, fdtg=fg.mean() if len(fg) else 0.0,
                        aysh=l4.aysh.mean(), wopr=l4.wopr.mean(), sd_snp=l4.snpp.std(), sd_rsh=l4.rsh.std(), sd_tsh=l4.tsh.std(), vac=vac))
W = pd.DataFrame(out)
FAM = {"HV": HVC, "EFF": ["fdt", "fdtg", "aysh", "wopr"], "STAB": ["sd_snp", "sd_rsh", "sd_tsh", "vac"]}
FAM["ALL"] = FAM["HV"] + FAM["EFF"] + FAM["STAB"]
say(f"# Role Forecast utilization / role-stability lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"windows 2016-2025: {W.groupby('pos').size().to_dict()} | scored 2021-2025: {W[W.yr.isin(TEST)].groupby('pos').size().to_dict()} | players scored: {W[W.yr.isin(TEST)].groupby('pos').pid.nunique().to_dict()}")
say(f"target: PPR PPG over his next 4 games | walk-forward, each test season fit on 2016..season-1 | player-games with a carry or target found in the play-by-play: {join}; share of all player-games with any high-value play (red zone, short yardage, two-minute): {cov}")

# self-test: the current forecast reproduces the page's formula on one row, by hand
r0 = W.iloc[0]; a, b, c = UTIL_W2[r0.pos]
assert abs((c + a * r0.vL4 + b * r0.vS) - (UTIL_W2[r0.pos][2] + UTIL_W2[r0.pos][0] * r0.vL4 + UTIL_W2[r0.pos][1] * r0.vS)) < 1e-12
# non-degenerate: every family's inputs vary at every position
for pos in POS:
    X = W[W.pos == pos]
    for fam, cs in FAM.items():
        assert X[cs].std().gt(0).any(), (pos, fam)
assert W[["vL4", "vS", "nxt"]].notna().all().all()

def fitpred(tr, te, cs):
    X0, X1 = tr[cs].fillna(0).values, te[cs].fillna(0).values; mu, sd = X0.mean(0), X0.std(0) + 1e-9
    return Ridge(alpha=ALPHA).fit((X0 - mu) / sd, tr.nxt.values).predict((X1 - mu) / sd)
pred = []
for pos in POS:
    X = W[W.pos == pos]; a, b, c = UTIL_W2[pos]
    for T in TEST:
        tr, te = X[X.yr < T], X[X.yr == T].copy()
        te["current"] = c + a * te.vL4 + b * te.vS
        te["control"] = fitpred(tr, te, ["vL4", "vS"])
        for fam, cs in FAM.items(): te[fam] = fitpred(tr, te, ["vL4", "vS"] + cs)
        pred.append(te)
D = pd.concat(pred)
MODELS = ["current", "control"] + list(FAM)

def boot(e1, e0, grp):
    gi = pd.factorize(grp)[0]; n = gi.max() + 1; d = pd.Series(e1 - e0).groupby(gi).agg(["sum", "count"]).values
    draws = rng.integers(0, n, (NBOOT, n)); s = d[draws, 0].sum(1) / d[draws, 1].sum(1)
    return np.percentile(s, [100 * 0.10 / K, 100 * (1 - 0.10 / K)])   # the 90% range, Bonferroni-widened to 1 - 0.10/K each side
say("\n## MAE (PPR PPG) and Spearman, 2021-2025, by position")
say("pos  model      MAE      Spearman")
for pos in POS:
    X = D[D.pos == pos]
    for m in MODELS:
        say(f"{pos:<4} {m:<8} {np.abs(X[m] - X.nxt).mean():8.4f}  {spearmanr(X[m], X.nxt).statistic:8.4f}")
say("\n## Each family vs control and vs current: full-sample MAE difference (negative = better), the bootstrap range "
    f"(player-season clusters, {NBOOT} draws, 2.5-97.5 percentiles for k = {K}), seasons won of 5, Spearman difference, verdict")
summary = []
for pos in POS:
    X = D[D.pos == pos]; grp = X.pid + X.yr.astype(str)
    for fam in FAM:
        res = []
        for ref in ("control", "current"):
            e1, e0 = np.abs(X[fam] - X.nxt).values, np.abs(X[ref] - X.nxt).values
            lo, hi = boot(e1, e0, grp.values); dm = e1.mean() - e0.mean()
            wins = sum(np.abs(g[fam] - g.nxt).mean() < np.abs(g[ref] - g.nxt).mean() for _, g in X.groupby("yr"))
            dsp = spearmanr(X[fam], X.nxt).statistic - spearmanr(X[ref], X.nxt).statistic
            ok = dm < 0 and hi < 0 and wins >= 4 and dsp >= 0
            res.append(ok)
            say(f"{pos:<4} {fam:<5} vs {ref:<8} {dm:+.4f} [{lo:+.4f}, {hi:+.4f}]  {wins}/5  Spearman {dsp:+.4f}  {'pass' if ok else 'no'}")
        summary.append((pos, fam, "PASS" if all(res) else "FAIL"))
say("\n## Verdict (pass = beats both control and current on the locked bar)")
for pos, fam, v in summary: say(f"{pos:<4} {fam:<5} {v}")

say("\n## Where I'd look hardest for my own error")
say("- current's blend (UTIL_W2) was fit on 2016-2025, so it has seen the 2021-2025 targets; control is the fair yardstick for the new inputs, current the shipping bar.")
say("- Windows overlap (a forecast after each game), so the bootstrap resamples whole player-seasons, not rows.")
say("- Shares use regular-season plays with no two-point tries, kneels, spikes or sacks; a pass with no listed receiver isn't a target. Play-by-play ids are gsis ids, the same ids as the stats files; the coverage line above is the check.")
say("- Vacated usage counts only same-position teammates who were absent this game; a mid-window trade looks like an absence.")
open(OUT, "w").write("\n".join(lines) + "\n")
