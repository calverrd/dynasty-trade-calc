"""The look before PLAN.md was written (Dec 23 2026): is the rise in own pace's weight (kdst_v2 out/era.txt, NUMBERS R67) a data fault or a trend? League kicking by season, each team's odd-week against
even-week kicking by season, and own pace's weight by blocks of seasons (K2's inputs, plain least squares, in sample). usage: LAB_DIR=... python3 diag_era.py > out/diag_era.txt"""
import os
import numpy as np, pandas as pd
LAB = os.environ["LAB_DIR"]; R = pd.read_pickle(f"{LAB}/kd/rows.pkl"); K = R["k"].copy(); T = pd.read_pickle(f"{LAB}/kd/table.pkl")
K["pts"] = 3 * (K.f0 + K.f20 + K.f30) + 4 * K.f40 + 5 * (K.f50 + K.f60) - K.fmiss + K.xpm - K.xpmiss; K["fgm"] = K.f0 + K.f20 + K.f30 + K.f40 + K.f50 + K.f60; K["fga"] = K.fgm + K.fmiss; K["long"] = K.f50 + K.f60
print("# Kicking by season, a team-game (standard scoring; every regular-season kicker team-game in the files, 1999-2026)")
print(K.groupby("season").agg(games=("pts", "size"), points=("pts", "mean"), sd=("pts", "std"), fg_tries=("fga", "mean"), fg_made=("fgm", "mean"), made_40s=("f40", "mean"), made_50plus=("long", "mean"), fg_missed=("fmiss", "mean"), xp_made=("xpm", "mean"), xp_missed=("xpmiss", "mean")).round(2).to_string())
out = []
for y, d in K.groupby("season"):
    a = d[d.w % 2 == 1].groupby("tm")[["pts", "fga", "long", "xpm"]].mean(); b = d[d.w % 2 == 0].groupby("tm")[["pts", "fga", "long", "xpm"]].mean(); out.append([y] + [a[c].corr(b[c]) for c in ["pts", "fga", "long", "xpm"]])
o = pd.DataFrame(out, columns=["season", "points", "fg_tries", "made_50plus", "xp_made"]).set_index("season")
print("\n# A team's odd weeks against its even weeks, correlation across teams, by season"); print(o.round(2).to_string()); print(o.groupby(pd.cut(o.index, [1998, 2008, 2016, 2026])).mean().round(3).to_string())
print("\n# Own pace's weight by block (K2's five inputs, least squares in sample; scored rows = Weeks 3+)")
for a, b in [(2000, 2004), (2005, 2008), (2009, 2012), (2013, 2016), (2017, 2020), (2021, 2025), (2026, 2026), (2000, 2012), (2013, 2025), (2018, 2025)]:
    t = T[T.season.between(a, b) & T.k.notna() & T.live_k.notna()]; X = np.c_[np.ones(len(t)), t.dimp_k, t.spread, t.dome, t.cold, t.own_k]; y = (t.k - t.lg_k).values
    bb = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ bb; cov = np.linalg.inv(X.T @ X) * res.var(ddof=6); print(f"{a}-{b}  n {len(t):5d}  own pace {bb[5]:+.3f} (t {bb[5] / np.sqrt(cov[5, 5]):+.1f})  spread {bb[2]:+.3f} (t {bb[2] / np.sqrt(cov[2, 2]):+.1f})  implied {bb[1]:+.3f}  dome {bb[3]:+.3f}  cold {bb[4]:+.3f}")
