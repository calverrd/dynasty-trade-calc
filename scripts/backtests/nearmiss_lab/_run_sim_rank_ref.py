"""QB weekly ranks: rank by the shown number vs by simulated finishes (Dec 19 2026, lab only, swarm/proj-lab).

Question (owner, Dec 19): instead of ranking QBs by their projection, simulate the week many times and rank each QB by
his most likely finish, so ranks reflect floor / ceiling, not only the middle. Does that order QBs better?

Ranges: the Stage 3 range lab's qgbm_swap P20 / P50 / P80 (proj_range_lab/run_range_blend.py, reused by exec, walk-forward
2022-2025). Each QB's week is drawn from a two-piece normal: median P50, left spread (P50 - P20) / z80, right spread
(P80 - P50) / z80, floored at 0. QBs are drawn independently.

Rankings compared inside each week, all QBs in the panel that week:
  shown    the page's number (the blend)
  p50      the range model's median
  fin_med  median simulated finish rank (10,000 weeks)
  top12    simulated chance of a top-12 week
Scores, per week then averaged: rank correlation with the actual points (Spearman), and top-12 hits (of a ranking's top
12, how many finished top 12). Week-cluster bootstrap of the difference from `shown`, 3,000 draws, 90%, Bonferroni k=3.
Pass: range below 0 for loss / above 0 for gain, and better in 3 of 4 seasons.
"""
import os, sys, numpy as np, pandas as pd
RAW, OUT = sys.argv[1:3]; POSN = sys.argv[3] if len(sys.argv) > 3 else "QB"   # (Dec 19) other positions
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "..", "proj_range_lab", "run_range_blend.py")).read()
src = src.split("\nT = A[A.season.isin(TEST)]")[0]
sys.argv = ["x", RAW, os.path.join(OUT, "_unused")]
g = {"__name__": "lab"}; exec(compile(src, "run_range_blend.py", "exec"), g)
A, PRED = g["A"], g["PRED"]
NSIM = 10000      # hand-set: the owner's quote's simulation count (Dec 19)
TOPN = {"QB": 12, "RB": 24, "WR": 24, "TE": 12}[POSN]   # hand-set: a 12-team league's starters at each position (the page's top-12 / top-24 odds lines)
NB, LEVEL, KB, WIN = 3000, 0.90, 3, 3   # the weekly labs' bootstrap settings; seasons won 3 of 4
Z80 = 0.8416212335729143   # normal 80th percentile (a constant, not a choice)
rng = np.random.default_rng(19)

Q = A[(A.pos == POSN) & A.season.isin([2022, 2023, 2024, 2025])].copy()
P = PRED["qgbm_swap"][Q.index]
Q["p20"], Q["p50"], Q["p80"] = P[:, 0], P[:, 1], P[:, 2]
rows = []
for (s, w), G in Q.groupby(["season", "week"]):
    if len(G) < TOPN + 4: continue
    lo = np.maximum((G.p50 - G.p20).values / Z80, 0.1); hi = np.maximum((G.p80 - G.p50).values / Z80, 0.1)
    z = rng.standard_normal((NSIM, len(G)))
    sims = np.maximum(G.p50.values + np.where(z < 0, z * lo, z * hi), 0)
    fin = (-sims).argsort(1).argsort(1) + 1
    sc = {"shown": G.c.values, "p50": G.p50.values, "fin_med": -np.median(fin, 0), "topN": (fin <= TOPN).mean(0)}
    act = G.y.values; ar = pd.Series(act).rank(ascending=False, method="first").values
    r = {"season": s, "week": w, "n": len(G)}
    for k, v in sc.items():
        vr = pd.Series(v).rank(ascending=False, method="first").values
        r["rho_" + k] = pd.Series(v).corr(pd.Series(act), method="spearman")
        r["hit_" + k] = int(((vr <= TOPN) & (ar <= TOPN)).sum())
    rows.append(r)
R = pd.DataFrame(rows); os.makedirs(OUT, exist_ok=True); R.to_csv(os.path.join(OUT, f"sim_rank_weeks_{POSN}.csv"), index=False)
lines = []; say = lambda t="": (print(t), lines.append(t))
say(f"population: {POSN}s in the Stage 3 range panel, regular season 2022-2025 walk-forward; {len(R)} weeks, {R.n.sum()} player-weeks, "
    f"{NSIM:,} simulated weeks each; top-{TOPN}")
say(f"means: rank corr  " + "  ".join(f"{k} {R['rho_'+k].mean():.4f}" for k in ["shown", "p50", "fin_med", "topN"]))
say(f"means: top-{TOPN} hits/week  " + "  ".join(f"{k} {R['hit_'+k].mean():.3f}" for k in ["shown", "p50", "fin_med", "topN"]))
a = (1 - LEVEL) / KB / 2
say(f"\ndifference from shown (full-sample point difference; [{LEVEL:.0%} bootstrap range, Bonferroni k={KB}]; seasons better)")
for k in ["p50", "fin_med", "topN"]:
    for met in ["rho", "hit"]:
        d = (R[f"{met}_{k}"] - R[f"{met}_shown"]).values
        b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(NB)])
        lo, hi = np.quantile(b, [a, 1 - a]); sw = (R.assign(d=d).groupby("season").d.mean() > 0).sum()
        say(f"  {k:8} {met}  {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]  better {sw}/4 -> {'PASS' if lo > 0 and sw >= WIN else 'no'}")
say("\nhow often the orderings differ: share of weeks whose top 12 differs from shown's: " +
    "  ".join(f"{k} {(R['hit_'+k] != R['hit_shown']).mean():.0%}" for k in ["p50", "fin_med", "topN"]) + " (by hits; a floor on real differences)")
open(os.path.join(OUT, f"sim_rank_out_{POSN}.txt"), "w").write("\n".join(lines) + "\n")
