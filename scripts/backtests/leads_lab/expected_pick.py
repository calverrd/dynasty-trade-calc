#!/usr/bin/env python3
"""Leads lab, lead 4: how well a college profile + combine fit predicts where a drafted player goes (log overall pick),
each class held out. Decides whether an expected-pick fill could order the board's unranked ("Pending") players better
than file order. Drafted players only: the dataset holds few undrafted rows, so this is an upper bound on the fill's use.
usage: python3 -I expected_pick.py DATASET_CSV OUT_TXT
"""
import sys, numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from scipy.stats import spearmanr
ds = pd.read_csv(sys.argv[1]); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
FE = {"WR": ["best_yard_share", "best_target_share", "final_yard_share", "breakout_age", "early_declare", "draft_age", "wt", "ht", "forty", "no_forty", "college_seasons"],
      "RB": ["best_rush_share", "best_scrim_pg", "best_rec_share", "early_declare", "draft_age", "wt", "forty", "no_forty", "speed_score", "college_seasons"],
      "TE": ["best_yard_share", "best_rec_share", "early_declare", "draft_age", "wt", "ht", "forty", "no_forty", "college_seasons"]}   # QBs live in their own builder

say("# Leads lab, lead 4: expected pick from profile + combine (ridge alpha 1, each class held out; drafted players)")
for pos, fe in FE.items():
    w = ds[(ds.pos == pos) & ds.pick.notna()].copy(); fe = [c for c in fe if c in w]
    X = w[fe].astype(float).values; y = np.log(w.pick.astype(float).values); yr = w.yr.values; p = np.full(len(w), np.nan)
    for c in sorted(set(yr)):
        tr, te = yr != c, yr == c; med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        p[te] = Ridge(alpha=1.0).fit((Xf[tr] - mu) / sd, y[tr]).predict((Xf[te] - mu) / sd)
    rho = np.mean([spearmanr(p[yr == c], y[yr == c])[0] for c in sorted(set(yr)) if (yr == c).sum() > 5])
    r2 = 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    late = w.pick.values > 150; rl = spearmanr(p[late], y[late])[0]
    say(f"  {pos}: {len(w)} drafted, classes {yr.min()}-{yr.max()}; held-out R² {r2:.2f}, within-class Spearman {rho:.2f}; among picks 151+ only {rl:.2f}")
open(sys.argv[2], "w").write("\n".join(lines) + "\n")
