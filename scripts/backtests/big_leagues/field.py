#!/usr/bin/env python3
"""J158, after the result: field.mjs's chances against the real brackets. usage: python3 field.py OUT.jsonl[,...]; out/field.txt"""
import os, sys; import numpy as np, pandas as pd
d = pd.concat([pd.read_json(x, lines=True) for x in sys.argv[1].split(",")], ignore_index=True); g = np.random.default_rng(158); o = []
for nm, x in (("10 to 14 teams", d[d.kind == "div"]), ("15 or more", d[d.kind == "big"])):
    a, b = (x.win - x.made) ** 2, (x["all"] - x.made) ** 2; z = pd.DataFrame(dict(l=x.lg, e=a - b)).groupby("l").e.agg(["sum", "size"]).values; q = z[g.integers(0, len(z), (4000, len(z)))].sum(1); q = q[:, 0] / q[:, 1]
    o.append(f"{nm}, with divisions: {x.lg.nunique()} league seasons 2021-2025, after Weeks 4, 8 and 12, {len(x)} team-weeks, in the real bracket or not. Brier score: division winners first {a.mean():.4f}, the overall table {b.mean():.4f}: {a.mean() - b.mean():+.4f} [95% {np.percentile(q, 2.5):+.4f}, {np.percentile(q, 97.5):+.4f}], {100 * (a.mean() / b.mean() - 1):+.1f}%; seasons better {sum((a - b).groupby(x.s).mean() < 0)} of {x.s.nunique()}")
    for c, w in (("win", "winners first"), ("all", "the overall table")): r = x.groupby(pd.cut(x[c], [-.01, .02, .1, .25, .5, .75, .9, .98, 1]), observed=True).agg(s=(c, "mean"), d=("made", "mean"), n=("made", "size")); o.append(f"  {w}, said / in (team-weeks): " + "; ".join(f"{100 * s:.0f} / {100 * e:.0f} ({int(k)})" for s, e, k in r.values))
print("\n".join(o)); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "field.txt"), "w").write("\n".join(o) + "\n")
