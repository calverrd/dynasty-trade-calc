#!/usr/bin/env python3
"""Weekly projection, development on 2018-2021 only: the clean set (no input that depends on who ended up playing), and the strength of the fit."""
from wk_lib import *
G, F = rows(); G = G[G.season <= 2021].reset_index(drop=True); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F; Z = lambda *k: sum([SETS[x] for x in k], [])
B4 = Z("mates", "Sleeper's team sums", "his group", "his QB"); out = []
COMB = {"four": B4, "four + rest": B4 + Z("rest"), "four + edge": B4 + Z("edge"), "four + other": B4 + Z("the other team"), "four + rest + edge": B4 + Z("rest", "edge"), "four + rest + edge + other": B4 + Z("rest", "edge", "the other team"),
        "four w/o levels": [c for c in B4 if c not in ("tm_td", "tm_py", "tm_sl")], "sums + group": Z("Sleeper's team sums", "his group")}
for S in range(2018, 2022):
    tr, te = G[G.season != S], G[G.season == S].copy(); te["shipped"] = form(tr, te, FN)
    for n, c in COMB.items(): te[n] = form(tr, te, FN + c)
    f = FN + COMB["four + rest + edge"]; r3, h3 = fr(tr, te, f), fh(tr, te, f); te["ridge only"] = te.inc + r3; te["trees only"] = te.inc + h3
    for a in (300., 1000., 10000.): te[f"ridge {a:.0f} + trees"] = te.inc + (fr(tr, te, f, a) + h3) / 2
    for n, k in {"trees 300": dict(max_iter=300), "trees deeper": dict(max_depth=4, min_samples_leaf=100), "trees smaller leaf": dict(min_samples_leaf=80), "trees more l2": dict(l2_regularization=300., min_samples_leaf=400)}.items(): te["ridge + " + n] = te.inc + (r3 + fh(tr, te, f, **k)) / 2
    te["sum, not average, x .7"] = te.inc + .7 * (r3 + h3); out.append(te)
R = pd.concat(out); R.to_pickle(LAB + "/wk_dev24b.pkl"); C = [c for c in list(COMB) + ["ridge only", "trees only"] + [c for c in R if c.startswith(("ridge ", "sum,")) and c != "ridge only"]]; rep(R, C, base="shipped")
for c in list(COMB): a, b, n, la, lb = ss(R, c, "shipped"); print(f"{c:28s} start/sit {a:.4f} vs {b:.4f} ({n} pairs)")
