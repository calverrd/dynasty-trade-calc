#!/usr/bin/env python3
"""A reading of J153's rows (~/proj_lab/where/lines.pkl, written by lab.py --run), no look: the number with ESPN's points in it against each source by itself, on the same games.
Close calls = cons.py's `ss` (two men at a position in a week within reach of each other by either number). usage: as lab.py; python3 against.py"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["lab.py", "--none"]; s = importlib.util.spec_from_file_location("l153", os.path.join(HERE, "lab.py")); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
import numpy as np, pandas as pd            # noqa: E402,E401
print(M.stamp(__file__)); R = pd.read_pickle(os.path.expanduser("~/proj_lab/where/lines.pkl")); print(f"{len(R)} games with a Sleeper number, {R.season.min()}-{R.season.max()}")
for nm, c, q in (("Sleeper", "sl", R), ("ESPN", "es", R[R.has_es > 0]), ("the experts' ranks (2020 on)", "ep", R[R.ecr.notna()]), ("our live number", "now", R)):
    for y in (M.OLD, M.NEW):
        z = q[q.season.isin(y)].reset_index(drop=True)
        if c == "ep": z = z[z.season >= 2020].reset_index(drop=True)
        x, b, k = M.J.pairs(z, "new", c); W = np.array([(lambda t: (t[0] * t[2], t[1] * t[2], t[2]))(M.J.pairs(w.reset_index(drop=True), "new", c)) for _, w in z.groupby(["season", "week"])]); W = W[W[:, 2] > 0]; i = np.random.default_rng(1).integers(0, len(W), (2000, len(W))); d = (W[i, 0] - W[i, 1]).sum(1) / W[i, 2].sum(1)
        up = [(lambda t: t[0] > t[1])(M.J.pairs(w.reset_index(drop=True), "new", c)) for _, w in z.groupby("season")]; miss = lambda a: ((z[a] - z.ppr) ** 2).mean() ** .5
        print(f"with ESPN in it against {nm}, {z.season.min()}-{z.season.max()}: close calls {x:.1f} v {b:.1f} in 100, {x - b:+.2f} [95% {np.percentile(d, 2.5):+.2f}, {np.percentile(d, 97.5):+.2f}], ahead in {sum(up)} of {len(up)} seasons ({k} pairs); usual miss {miss('new'):.2f} v {miss(c):.2f}")
