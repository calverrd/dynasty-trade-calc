#!/usr/bin/env python3
"""Near-miss round 2, R2-D (PLAN.md round 2): QB simulated ranks, new angles. Built on item 10 (nm_qbsim.py). Built on qb_sim_rank_lab/run_sim_rank.py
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
K, RUSH, BAND = 3, 4.0, (8, 16)   # PLAN R2-D a): 4+ carries a game   # PLAN: 5 carries a game over the last four, ranks 8-16
Q["rush"] = Q.carries_l4.fillna(0) >= RUSH
say(f"QB rows {len(Q)}, rushing QBs (5+ carries a game, last four) {Q.rush.mean():.0%}; a) and b) scored 2023-2025 (2022 trains the rushing scale); c) 2022-2025; k = {K}")
def scale_for(tr):
    """upper-spread multiplier for rushing QBs: the s that puts 20% of their past weeks above P50 + s (P80 - P50)"""
    R_ = tr[tr.rush]; best, sb = 1.0, 9
    for s in np.arange(0.8, 2.01, 0.05):
        e = abs((R_.y > R_.p50 + s * (R_.p80 - R_.p50)).mean() - 0.20)
        if e < sb: best, sb = s, e
    return best
res = []
for S in (2022, 2023, 2024, 2025):
    sR = scale_for(Q[Q.season < S]) if S > 2022 else 1.0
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
        def blend(t):
            key = -prank.astype(float); idx = np.where(band)[0]; order = idx[np.argsort(-t[idx])]
            key[order] = -np.sort(prank[idx]); return key
        trank = pd.Series(t0).rank(ascending=False, method="first").values
        sc = {"shown": G.c.values, "a) rushing upper tail at 4+ carries": t1 if S > 2022 else None,
              "b) average of Proj rank and top-12-chance rank": -(prank + trank + 1e-6 * prank) / 2, "c) ranks 8-16 rerank, 2022-2025": blend(t0)}
        act = G.y.values; ar = pd.Series(act).rank(ascending=False, method="first").values
        r = {"season": S, "week": w, "scale": sR}
        for k, v in sc.items():
            if v is None: r[k] = np.nan; continue
            vr = pd.Series(v).rank(ascending=False, method="first").values; r[k] = int(((vr <= TOPN) & (ar <= TOPN)).sum())
        res.append(r)
R = pd.DataFrame(res)
say("rushing-QB upper-spread scale by season (4+ carries): " + ", ".join(f"{s}: {v:.2f}" for s, v in R[R.season > 2022].groupby("season").scale.first().items()))
for k in [c for c in R.columns if c[:2] in ("a)", "b)", "c)")]:
    X = R[R[k].notna()]; d = (X[k] - X.shown).values; ns = X.season.nunique()
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(NB)]; al = 0.10 / K
    lo_, hi_ = np.quantile(bs, [al / 2, 1 - al / 2]); won = int((X.assign(d=d).groupby("season").d.mean() > 0).sum())
    say(f"  {k:48} shown {X.shown.mean():.3f}; {d.mean():+.3f} hits/week [{lo_:+.3f}, {hi_:+.3f}] better {won}/{ns} -> {'PASS' if lo_ > 0 and won >= (2 if ns == 3 else 3) else 'no'}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
