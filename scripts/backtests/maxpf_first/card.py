#!/usr/bin/env python3
"""J162, a reading after the run: the playoff card's chance of the 1.01 in a league that drafts by lowest Max PF, before and now (card.mjs). usage: python3 card.py ROWS.jsonl[,...] > out/card.txt"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from stamp import stamp
d = pd.concat([pd.read_json(x, lines=True).assign(f=i) for i, x in enumerate(sys.argv[1].split(","))]); d["lg"] = d.f * 100000 + d.lg; print(stamp(__file__))
print(f"{d.lg.nunique()} league seasons of 10 to 14 teams without divisions, 2021-2025, {len(d)} team-weeks, after Weeks 4 to 12: does the team end up with the 1.01?")
B = {c: (d[c] - d.y) ** 2 for c in ("was", "now")}; x = (B["now"] - B["was"]).groupby(d.lg).agg(["sum", "size"]).values; r = np.random.default_rng(0); bt = [x[i, 0].sum() / x[i, 1].sum() for i in (r.integers(0, len(x), len(x)) for _ in range(2000))]
print(f"Brier score: before {B['was'].mean():.4f}, now {B['now'].mean():.4f} ({100 * (B['now'].mean() / B['was'].mean() - 1):+.1f}%; difference {x[:, 0].sum() / x[:, 1].sum():+.4f} [{np.percentile(bt, 2.5):+.4f}, {np.percentile(bt, 97.5):+.4f}]); by season " + " ".join(f"{s}: {(B['now'] - B['was'])[d.s == s].mean():+.4f}" for s in sorted(d.s.unique())))
for c, n in (("was", "before"), ("now", "now")):
    g = d.groupby(pd.cut(d[c], [-1, .05, .15, .3, .5, .7, .9, 1.01])); print(f"{n}, said / happened (rows): " + "; ".join(f"{100 * a[c].mean():.0f} / {100 * a.y.mean():.0f} ({len(a)})" for _, a in g))
