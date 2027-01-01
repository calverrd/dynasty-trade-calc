"""After the run: the pass came from the sort, not the model. Reports only, on the same classes. lab.py's environment; python3 after.py -> out/after.txt"""
import os, sys; sys.argv = ["lab.py"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util; _s = importlib.util.spec_from_file_location("wrfix", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.py")); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
import numpy as np, pandas as pd; PR, LV = M.PR, M.LV; say = M.say
A = M.frame(); B = M.held("tab", A); cap = -A.pick.values.astype(float); T = PR.frame(); t = T[T.pos == "WR"].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert (t.pick.values == A.pick.values).all()
say("Receivers, the same odds, sorted different ways, against draft order:")
W = {"odds at 14+ (the tab today)": B[:, M.H], "odds at 10+ alone": B[:, 0], "12+, 14+ and 16+ added": B[:, 1:4].sum(1), "all six marks added evenly": B.sum(1), "points the six marks add up to (the test)": M.pts(B), "the tab's own Proj best 2 column": t.projected.values, "the original's odds": t.now.values}
for n, s in W.items(): say(f"  {n:42s} {M.f3(M.read(s, cap, A))}")
s = M.pts(B); y = A.yr.values; f = A.best_two.values
say("\nThe test's sort against draft order, cut up:"); [say(f"  {n}: {M.f3(M.read(s[m], cap[m], A[m]))}") for n, m in (("picks 1-100", A.pick.values <= 100), ("after 100", A.pick.values > 100), ("classes 2011-2016", y <= 2016), ("classes 2017-2023", y >= 2017))]
e = PR.gap(PR.pairs(s, f, y, True), PR.pairs(cap, f, y, True), .025); say(f"  every pair counted the same: {M.f3(e)}"); q = PR.only(PR.pairs(s, f, y, differ=cap), .025); say(f"  where the two disagree, ours is right {q[0]:.0%} of the time [95% {q[1]:.0%}, {q[2]:.0%}]"); d = {c: M.read(s[y != c], cap[y != c], A[y != c])[0] for c in M.CL}; c = min(d, key=d.get); say(f"  without its best class ({c}): {d[c]:+.2%}")
o = np.argsort(-B[:, M.H], kind="stable"), np.argsort(-s, kind="stable"), np.argsort(-cap, kind="stable"); say("  hits (14+) in the best 18 / 36 / 52, all classes together: " + "; ".join(f"{n} " + " / ".join(str(int((f[i[:k]] >= 14 - 1e-9).sum())) for k in (18, 36, 52)) for n, i in zip(("odds at 14+", "points", "draft pick"), o)))
say("\nThe other positions, points their three marks add up to against today's sort, and against draft order:")
for p in ("RB", "TE", "QB"):
    g = T[T.pos == p].reset_index(drop=True); S = LV.SPEC[p]; x = g.p_second * S["second"] + g.p_head * (S["head"] - S["second"]) + g.p_top * (S["top"] - S["head"]); say(f"  {p}: {M.f3(M.read(x.values, g.p_head.values.astype(float), g))}; against draft order {M.f3(M.read(x.values, -g.pick.values.astype(float), g))}; Proj best 2 against draft order {M.f3(M.read(g.projected.values.astype(float), -g.pick.values.astype(float), g))}")
open(os.path.join(M.HERE, "out", "after.txt"), "w").write("\n".join(M.L) + "\n")
