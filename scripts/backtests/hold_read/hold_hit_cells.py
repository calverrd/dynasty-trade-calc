"""Card text check (Dec 19, owner: should the "right about 6 in 10" line say how often trades like this one worked out?).
Same trades as hold_hit.py. For each card state (2-year edge sign x Hit plus / even / minus, and the edge size), the share
ahead after 24 months, by season (2020-2024), so a per-cell number is shown only if it holds across seasons."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1])
src = open(os.path.join(HERE, "bt3.py")).read(); exec(compile(src[:src.index("print(f\"\\nTRADES:")], "bt3.py", "exec"))
import numpy as np, pandas as pd
T = T[T.r24.notna()].copy(); T["e2"] = T.m + T.h; T["up"] = T.r24 > 0
T["hit"] = np.where(T.d > 0.15, "plus", np.where(T.d < -0.15, "minus", "even"))
T["edge"] = pd.cut(T.e2, [-9, -0.15, -0.05, 0, 0.05, 0.15, 9], labels=["-15 or less", "-15 to -5", "-5 to 0", "0 to +5", "+5 to +15", "+15 or more"])
lines = []; say = lambda t="": (print(t), lines.append(t))
say(f"24-month results, {len(T)} trades from 2020-2024 snapshots (one side's view); share of trades whose side ended ahead")
say("\n## 2-year edge sign x Hit")
for sgn, X in [("edge > 0", T[T.e2 > 0]), ("edge <= 0", T[T.e2 <= 0])]:
    for h in ["plus", "even", "minus"]:
        Y = X[X.hit == h]; bys = Y.groupby("season").up.mean()
        say(f"  {sgn:9} Hit {h:5}  n {len(Y):6d}  {100 * Y.up.mean():5.1f}%   by season " + " ".join(f"{s} {100 * v:.0f}" for s, v in bys.items()) + f"   spread {100 * (bys.max() - bys.min()):.0f} pts")
say("\n## 2-year edge size x Hit")
for e, X in T.groupby("edge", observed=True):
    say(f"  edge {e:12} " + " | ".join(f"Hit {h}: {100 * X[X.hit == h].up.mean():4.1f}% (n {len(X[X.hit == h])})" for h in ["plus", "even", "minus"]))
open(os.path.join(HERE, "hold_hit_cells_out.txt"), "w").write("\n".join(lines) + "\n")
