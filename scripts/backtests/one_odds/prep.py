#!/usr/bin/env python3
"""PLAN.md: each man's rest-of-season points a team game at each cutoff by past stats and the page's own injury rule (rest_ranks/page.py), by Sleeper id, in three parts a league can score: PPR points, catches, passing touchdowns. usage: env as rest_ranks/lab.py; python3 prep.py OUT.json"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "rest_ranks")); import lab as L, page as P
R, K, i, Y = L.rows(); K = K[K.season > 2020]; av, pg = P.shown(K, "tue"); ids = pd.read_csv(f"{L.RAW}/db_playerids.csv", dtype=str)[["sleeper_id", "gsis_id"]].dropna().drop_duplicates("gsis_id"); ids = dict(zip(ids.gsis_id, ids.sleeper_id)); up = pg / np.maximum(K.ppg.values, .1); out, lost = {}, 0
for r, a, g, u in zip(K.itertuples(), av, pg, up):
    s = ids.get(r.pid)
    if s is None: lost += 1; continue
    a = 0.0 if a != a else a; out.setdefault(f"{r.season}-{r.k0}", {})[s] = [r.position, round(g * a, 3), round(r.c_rec * u * a, 3), round(r.c_pass_td * u * a, 3)]
json.dump(out, open(sys.argv[1], "w")); print({k: len(v) for k, v in sorted(out.items())}, "without a Sleeper id", lost)
