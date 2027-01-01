#!/usr/bin/env python3
"""J163 (PLAN.md): each man's projected points in the first playoff week (Week 15), as Sleeper had them, by Sleeper id: [position, PPR points, catches, passing touchdowns]. RAW_DIR=~/dec22_raw python3 week.py OUT.json [week ...]"""
import json, os, sys
import pandas as pd
d = pd.read_pickle(f"{os.environ['RAW_DIR']}/sleeper_all.pkl"); W = [int(x) for x in sys.argv[2:]] or [15]
d = d[d.season.between(2021, 2025) & d.week.isin(W) & d.spos.isin(["QB", "RB", "WR", "TE"]) & d.s_pts_ppr.notna()].fillna(0); out = {}
for r in d.itertuples(): out.setdefault(f"{r.season}-{r.week}", {})[str(r.sid)] = [r.spos, round(float(r.s_pts_ppr), 2), round(float(r.s_rec), 2), round(float(r.s_pass_td), 2)]
json.dump(out, open(sys.argv[1], "w")); print({k: len(v) for k, v in sorted(out.items())})
