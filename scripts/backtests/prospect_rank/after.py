"""After the run: why Prospects 2.0 trails draft order at receiver. Reports only. lab.py's environment; python3 after.py -> out/after.txt"""
import os, sys; sys.argv = ["lab.py"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, lab as M
T = M.frame(); t = T[T.pos == "WR"].reset_index(drop=True); f, y = t.best_two.values, t.yr.values; cap = M.pairs(t.cap.values, f, y)
A = M.LV.frame("WR")[0]; A = A[A.yr.between(2011, 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert (A.pick.values == t.sort_values(["yr", "pick"], kind="stable").pick.values).all(); X = np.stack(A.X.values).astype(float); t = t.sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); f, y = t.best_two.values, t.yr.values
from sklearn.linear_model import LogisticRegression as LR
z = (X - np.nanmean(X, 0)) / np.nanstd(X, 0); z = np.nan_to_num(z)
for lab, v in (("best two of Years 1-3 at 14+ (2.0)", t.best_two), ("any year at 14+ (the original)", t.best_any)): h = (v.values >= 14 - 1e-9) * 1; b = LR(C=.2, max_iter=2000).fit(z, h).coef_[0]; M.say(f"{lab}: {h.sum()} hits; pull per standard deviation: draft rank {b[0]:+.2f}, early declare {b[1]:+.2f}, early breakout {b[2]:+.2f}; the two college flags against draft rank {abs(b[1:]).sum() / abs(b[0]):.2f}")
g = t.assign(up=t.groupby("yr").pick.rank() - t.groupby("yr").p_head.rank(ascending=False)); early = g.pick <= 100
for lab, m in (("2.0 has him 5+ places above his draft place", g.up >= 5), ("within 5", g.up.abs() < 5), ("5+ places below", g.up <= -5)): q = g[m & early]; M.say(f"picks 1-100, {lab}: {len(q)} receivers, average pick {q.pick.mean():.0f}, {int((q.best_two >= 14).sum())} hits, best two {q.best_two.mean():.1f}; all picks: {int(m.sum())}, {int((g[m].best_two >= 14).sum())} hits, best two {g[m].best_two.mean():.1f}")
for lab, s in (("each mark's odds added up, not one mark", t.p_head + t.p_second + t.p_top), ("half 2.0, half draft place (class ranks)", -(t.groupby("yr").pick.rank() + t.groupby("yr").p_head.rank(ascending=False)))): d = M.gap(M.pairs(s.values, f, y), M.pairs(t.cap.values, f, y), .025); M.say(f"looked at after the run, no verdict: {lab}, minus draft pick {d[0]:+.1%} [95% {d[1]:+.1%}, {d[2]:+.1%}]")
open(os.path.join(M.HERE, "out", "after.txt"), "w").write("\n".join(M.L) + "\n")
