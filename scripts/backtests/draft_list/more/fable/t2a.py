import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd
import t2lib as T
A = T.Data(); D = A.D; C = list(range(2011, 2024)); print("men:", len(D), "classes", D.yr.min(), D.yr.max(), "| 2011-2023 with odds:", int((D.yr >= 2011).sum()))
for lg in "AC":
    l, fmt = T.LEAGUES[lg]; O = A.orders(fmt); w = A.worth(l, 3, C); M = np.array([w[O[c][:24]].values for c in C]); f = lambda m, a, b: m[:, a - 1:b].mean()
    print(f"League {lg}: " + "; ".join(f"{a}-{b} {f(M, a, b):.0f} ({f(M[8:], a, b):.0f})" for a, b in ((1, 1), (2, 2), (3, 6), (7, 12), (13, 18), (19, 24))))
    print("   1.01 and 1.02: " + ", ".join(f"{c} {D.name[O[c][0]]} {w[O[c][0]]:.0f}, {D.name[O[c][1]]} {w[O[c][1]]:.0f}" for c in C))
