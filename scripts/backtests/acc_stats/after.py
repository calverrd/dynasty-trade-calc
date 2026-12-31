"""J97, after the run: no verdict changes here. python -W ignore after.py WORK PRICES
1. The looks whose strict end sits near zero, with five other sets of draws. 2. The points looks counted a second way: a straight line on points a game inside each week and position, the flags beside it, no matching."""
import sys
import numpy as np, pandas as pd
import lab
A = lab.Data(*sys.argv[1:3]); LK = A.looks(); print("1. The strict end (0.26%) nearest zero, main outcome, five other sets of draws")
for i in (5, 7, 8, 12, 14):
    l = LK[i]; T = list(l.rows.values())[0]; m = 100 if l.unit == "%" else 1; q = [m * np.percentile(lab.boot(T.y, T.gid, T.d, seed=s), lab.STRICT if T.d.mean() > 0 else 100 - lab.STRICT) for s in range(1, 6)]; print(f"   {l.name.split(':')[0]}: average {m * T.d.mean():+.2f}, strict end " + " ".join(f"{v:+.2f}" for v in q))
print("2. Next games against a line on points a game inside the week and position (flagged high, flagged low)")
for n, c in (("td", "n6"), ("marks", "n6"), ("mom", "n4"), ("wbA", "n4")):
    D = A.J[n]; D = D[D[c].notna()]; k = [D.y, D.W, D.pos]; H, L = (D.list == 1) * 1., (D.list == -1) * 1.; X = pd.DataFrame({"p": D.ppg, "h": H, "l": L, "o": D[c]}).astype(float); X -= X.groupby(k).transform("mean"); cols = ["p", "h", "l"] if L.any() else ["p", "h"]; b = np.linalg.lstsq(X[cols].values, X.o.values, rcond=None)[0]; print(f"   {n}, {c}: " + ", ".join(f"{a} {v:+.2f}" for a, v in zip(("high", "low"), b[1:])))
