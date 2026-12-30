"""The spread's own weight by era, with the other inputs in (after the verdict; K2's pieces, plain least squares, errors clustered by week). usage: RAW_DIR=... LAB_DIR=... python3 era.py"""
import os, sys
import numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forms import LAB
T = pd.read_pickle(f"{LAB}/kd/table.pkl"); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
say("# Points a game per unit, kickers: spread (a point), implied total (a point), dome, own pace, cold; t in brackets")
for lab, a, b in (("2000-2025", 2000, 2025), ("2000-2008", 2000, 2008), ("2009-2016", 2009, 2016), ("2017-2025", 2017, 2025), ("2026", 2026, 2026)):
    t = T[T.season.between(a, b) & T.k.notna() & T.own_k.notna()]; X = t[["spread", "dimp_k", "dome", "own_k", "cold"]].astype(float)
    m = sm.OLS(t.k - t.lg_k, sm.add_constant(X)).fit(cov_type="cluster", cov_kwds={"groups": t.season * 100 + t.week}); say(f"{lab}  n {len(t):5d}  " + "  ".join(f"{c} {m.params[c]:+.3f} ({m.tvalues[c]:+.1f})" for c in X.columns))
t = T[T.season.between(2017, 2025) & T.k.notna()].copy(); t["g"] = pd.cut(t.spread, [-30, -7, -3, -.5, .5, 3, 7, 30], labels=["7.5+ dog", "3.5-7 dog", "1-3 dog", "even", "1-3 fav", "3.5-7 fav", "7.5+ fav"]); t["i"] = pd.cut(t.dimp_k, [-30, -3, 0, 3, 30], labels=["low", "below avg", "above avg", "high"])
say("\nActual kicker points above the league average, 2017-2025, by implied total (rows) and spread (columns); at least 40 games a cell"); g = t.assign(y=t.k - t.lg_k).groupby(["i", "g"], observed=True).y.agg(["mean", "size"]); say(g["mean"].where(g["size"] >= 40).unstack().round(2).to_string()); say(g["size"].unstack().to_string())
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "era.txt"), "w").write("\n".join(L) + "\n")
