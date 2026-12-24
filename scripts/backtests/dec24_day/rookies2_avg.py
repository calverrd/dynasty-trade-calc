#!/usr/bin/env python3
"""Rookies 2.0 at RB and QB: the average of its own form and the live rookie model converted, in log-odds, against the live one the tab shows (PLAN.md, part T2).
usage: REPO python3 rookies2_avg.py old | new [--shuffle SEED]        old: classes 1999-2010, the gate. new: 2011-2023, once"""
import sys
MODE = sys.argv[1]; SEED = sys.argv[sys.argv.index("--shuffle") + 1] if "--shuffle" in sys.argv else None
sys.argv = ["x", "none"] + (["--shuffle", SEED] if SEED else [])
import re, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rookies2_pool.py")).read(); exec(compile(src[:src.index('\nif ARG[0] == "dev":')], "rookies2_pool.py", "exec"))
P2 = ["RB", "QB"]; PO[:] = P2; KS2 = KS if SEED is None else [FINAL]
D = {p: load(1999, 2010)[p] if MODE == "old" else load(2011, 2023)[p] for p in P2}
if MODE == "old":
    prior = {}
    for p in P2:
        R, S = D[p][0], F.SPEC[p]; y = (R.hit >= S["head"] - 1e-9).astype(int).values; X = np.log(R.pick.values.astype(float))[:, None]; prior[p] = {}
        for c in sorted(R.yr.unique()):
            o = np.zeros(len(R))
            for k in sorted(R.yr.unique()): a = ((R.yr != c) & (R.yr != k)).values; q = (R.yr == k).values; o[q] = lgt(chance(X[a], y[a], .3)(X[q]))
            prior[p][c] = o
else:
    import grade as GR; prior = {p: GR.draft_day(p, D[p][0].assign(prior=0.)) for p in P2}
A = {p: {k: after(D[p][0], D[p][1], k, F.SPEC[p]) for k in KS2} for p in P2}; live = {p: F.pooled(A[p], {**F.SPEC[p], "first": 1999}, "hit", prior[p]) for p in P2}; rows = []
for k in KS2:
    own = {p: F.held(A[p][k], F.paths(F.SPEC[p]), prior[p])["main"] for p in P2}; P = {"live": {p: live[p][k] for p in P2}, "own": own, "avg": {p: sig((lgt(live[p][k]) + lgt(own[p])) / 2) for p in P2}}; rows.append(table(D, A, k, P).assign(k=k))
X = pd.concat(rows, ignore_index=True); E = X[X.k == FINAL].reset_index(drop=True); print(f"classes {'1999-2010' if MODE == 'old' else '2011-2023'}, each held out: {len(E)} RBs and QBs with 2+ games, {int(E.y.sum())} hits" + (f" | SHUFFLED {SEED}" if SEED else ""))
t = show("the average against the live model converted, season end", E, "live", "avg", .025); show("  against 2.0's own form", E, "own", "avg")
if SEED is None:
    g = X[X.k != FINAL].reset_index(drop=True); s = show("  Games 4-15, each rookie counted once", g, "live", "avg", .05, (1 / g.groupby(["pos", "i"]).k.transform("size")).values); [print(f"  {n}, said / did:", said(E, n)) for n in ("live", "own", "avg")]
    ps = [(ll(x.y, x.avg) - ll(x.y, x.live)).mean() for _, x in E.groupby("pos")]; c = [t[0] <= -.003 and t[2] < 0, t[3] > t[4] / 2, s[0] < 0, max(ps) <= .005, (E.r_avg - E.r_live).mean() <= 0]; print(c, "=> all five met (the shuffles decide the sixth)" if all(c) else "=> NO PASS")
