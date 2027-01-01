#!/usr/bin/env python3
"""Leads lab, lead 8 (Dec 19; a public open-source engine's "platform feed + QB bias shift"): shift Sleeper's archived projection by
its own mean miss over earlier seasons (walk-forward, per position) before it enters the page's blend; score 2023-2025.
Rows: the range lab's panel (proj_raw/range_panel.csv.gz: ours, Sleeper, actual PPR). BLEND read from build_proj.py.
usage: python3 -I sleeper_bias.py REPO PANEL_CSV
"""
import ast, re, sys, numpy as np, pandas as pd
REPO, PN = sys.argv[1:3]; rng = np.random.default_rng(3)
A = pd.read_csv(PN); A = A[A.pos.isin(["QB", "RB", "WR", "TE"]) & A.sl.notna() & A.season.between(2022, 2025)].copy()
BL = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(f"{REPO}/scripts/proj/build_proj.py").read(), re.M).group(1)); A["w"] = A.pos.map(BL)
print("mean actual - Sleeper, by position and season:"); print(A.assign(r=A.y - A.sl).groupby(["pos", "season"]).r.mean().unstack().round(2))
for pos in ["QB", "RB", "WR", "TE"]:
    rows = []
    for S in (2023, 2024, 2025):
        tr = A[(A.pos == pos) & (A.season < S)]; te = A[(A.pos == pos) & (A.season == S)].copy(); b = (tr.y - tr.sl).mean(); sl2 = te.sl + b
        te["d"] = np.abs(te.y - (sl2 + te.w * (te.proj - sl2))) - np.abs(te.y - (te.sl + te.w * (te.proj - te.sl))); rows.append(te)
    T = pd.concat(rows); g = T.groupby(["season", "week"]).d.agg(["sum", "count"]); s, c = g["sum"].values, g["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1)
    print(f"{pos}: shifted by its past mean miss: Δ MAE {T.d.mean():+.4f} [{np.percentile(bs, 1.25):+.4f},{np.percentile(bs, 98.75):+.4f}] better {int((T.groupby('season').d.mean() < 0).sum())}/3")
