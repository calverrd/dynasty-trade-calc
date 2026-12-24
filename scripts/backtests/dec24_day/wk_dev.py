#!/usr/bin/env python3
"""Weekly projection, development on 2018-2021 only (each season held out): which new inputs lower the shipped form's miss?"""
from wk_lib import *
G, F = rows(); G = G[G.season <= 2021].reset_index(drop=True); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F
SE = {k: [c for c in v if c in G] for k, v in SETS.items()}; SE = {k: v for k, v in SE.items() if v}; out = []
COMB = {"mates + sums": ["mates", "Sleeper's team sums"], "m + s + edge": ["mates", "Sleeper's team sums", "edge"], "m + s + group + QB": ["mates", "Sleeper's team sums", "his group", "his QB"], "m + s + other team": ["mates", "Sleeper's team sums", "the other team"], "all but exits, defense": [k for k in SE if k not in ("exits", "defense out")]}
for S in range(2018, 2022):
    tr, te = G[G.season != S], G[G.season == S].copy(); te["shipped"] = form(tr, te, FN)
    for k, v in SE.items(): te["+" + k] = form(tr, te, FN + v)
    al = sum(SE.values(), []); te["+all"] = form(tr, te, FN + al)
    for n, ks in COMB.items(): te[n] = form(tr, te, FN + sum([SE[k] for k in ks], []))
    out.append(te)
R = pd.concat(out); R.to_pickle(LAB + "/wk_dev24.pkl"); C = ["+" + k for k in SE] + ["+all"] + list(COMB); print(len(R), "rows; missing share of each new input:", {c: round(R[c].isna().mean(), 2) for c in al if R[c].isna().mean() > .02})
rep(R, ["inc", "sl", "shipped"]); print("\nagainst shipped"); rep(R, C, base="shipped")
for c in C: a, b, n, la, lb = ss(R, c, "shipped"); print(f"{c:24s} start/sit {a:.4f} vs {b:.4f} ({n} pairs)")
