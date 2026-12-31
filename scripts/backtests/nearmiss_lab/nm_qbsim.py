#!/usr/bin/env python3
"""Near-miss item 10 (PLAN.md): QB ranks from simulated weeks, three reworks. Built on qb_sim_rank_lab/run_sim_rank.py
(swarm/proj-lab; a copy is _run_sim_rank_ref.py) and the Stage 3 range lab it execs. usage: nm_qbsim.py RAW OUT"""
import os, sys, numpy as np, pandas as pd
RAW, OUT = sys.argv[1:3]; MYOUT = OUT
HERE = os.path.dirname(os.path.abspath(__file__))
ref = open(os.path.join(HERE, "_run_sim_rank_ref.py")).read()
# the range lab lives on swarm/proj-lab: the caller passes its folder in RANGE_LAB
ref = ref.replace('os.path.join(HERE, "..", "proj_range_lab", "run_range_blend.py")', 'os.environ["RANGE_LAB"]')
sys.argv = ["x", RAW, "/tmp/nm_qbsim_unused", "QB"]
exec(compile(ref.split("\nrows = []")[0], "run_sim_rank.py", "exec"))
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
K, RUSH, BAND = 3, 5.0, (8, 16)   # PLAN: 5 carries a game over the last four, ranks 8-16
Q["rush"] = Q.carries_l4.fillna(0) >= RUSH
say(f"QB rows {len(Q)}, rushing QBs (5+ carries a game, last four) {Q.rush.mean():.0%}; scored 2023-2025 (2022 trains the rushing scale); k = {K}")
def scale_for(tr):
    """upper-spread multiplier for rushing QBs: the s that puts 20% of their past weeks above P50 + s (P80 - P50)"""
    R_ = tr[tr.rush]; best, sb = 1.0, 9
    for s in np.arange(0.8, 2.01, 0.05):
        e = abs((R_.y > R_.p50 + s * (R_.p80 - R_.p50)).mean() - 0.20)
        if e < sb: best, sb = s, e
    return best
res = []
for S in (2023, 2024, 2025):
    sR = scale_for(Q[Q.season < S])
    for w, G in Q[Q.season == S].groupby("week"):
        if len(G) < TOPN + 4: continue
        lo = np.maximum((G.p50 - G.p20).values / Z80, 0.1); hi0 = np.maximum((G.p80 - G.p50).values / Z80, 0.1)
        hi1 = np.where(G.rush.values, hi0 * sR, hi0)
        z = rng.standard_normal((NSIM, len(G)))
        def topn(hi):
            sims = np.maximum(G.p50.values + np.where(z < 0, z * lo, z * hi), 0); fin = (-sims).argsort(1).argsort(1) + 1
            return (fin <= TOPN).mean(0)
        t0, t1 = topn(hi0), topn(hi1)
        prank = pd.Series(G.c.values).rank(ascending=False, method="first").values
        band = (prank >= BAND[0]) & (prank <= BAND[1])
        def blend(t):   # rank by Proj, but inside ranks 8-16 reorder by the top-12 chance
            key = -prank.astype(float); idx = np.where(band)[0]; order = idx[np.argsort(-t[idx])]
            key[order] = -np.sort(prank[idx]); return key
        sc = {"shown": G.c.values, "a) rushing upper tail, top-12 chance": t1, "b) top-12 chance for ranks 8-16 only": blend(t0), "c) both": blend(t1)}
        act = G.y.values; ar = pd.Series(act).rank(ascending=False, method="first").values
        r = {"season": S, "week": w}
        for k, v in sc.items():
            vr = pd.Series(v).rank(ascending=False, method="first").values; r[k] = int(((vr <= TOPN) & (ar <= TOPN)).sum())
        r["scale"] = sR; res.append(r)
R = pd.DataFrame(res)
say("rushing-QB upper-spread scale by season: " + ", ".join(f"{s}: {v:.2f}" for s, v in R.groupby("season").scale.first().items()))
say(f"top-{TOPN} hits per week, shown {R.shown.mean():.3f}")
for k in [c for c in R.columns if c[:2] in ("a)", "b)", "c)")]:
    d = (R[k] - R.shown).values; bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(NB)]; al = 0.10 / K
    lo_, hi_ = np.quantile(bs, [al / 2, 1 - al / 2]); won = int((R.assign(d=d).groupby("season").d.mean() > 0).sum())
    say(f"  {k:40} {d.mean():+.3f} hits/week [{lo_:+.3f}, {hi_:+.3f}] better {won}/3 -> {'PASS' if lo_ > 0 and won >= 2 else 'no'}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
