"""After the run, no rule: what two men with the same points a game differ by. The column's top quarter against its bottom quarter, points a game after the cutoff
left over once points a game so far is taken out (one line per position, all rows). Usage: python signs.py STATS_DIR"""
import sys, numpy as np, pandas as pd
from lab import rows, COLS, SNAP, ROUTE
R = rows()
for p in COLS:
    out = []
    for c, n in COLS[p]:
        q = R[(R.pos == p) & (R.season >= (2013 if c in SNAP else 2016 if c in ROUTE else 2011))]; q = q[q.rt_sum > 0] if c in ROUTE else q
        A = np.column_stack([np.ones(len(q)), q.pts]); left = q.y - A @ np.linalg.lstsq(A, q.y, rcond=None)[0]; own = q[c] - A @ np.linalg.lstsq(A, q[c], rcond=None)[0]
        hi, lo = own >= own.quantile(.75), own <= own.quantile(.25); out.append((left[hi].mean() - left[lo].mean(), n))
    print(p + ": " + "; ".join(f"{n} {v:+.1f}" for v, n in sorted(out, key=lambda t: -abs(t[0]))))
