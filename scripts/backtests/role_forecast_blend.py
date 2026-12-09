#!/usr/bin/env python3
"""Role Forecast v2 backtest (Dec 8 2026): does blending his last 4 games with his season to date forecast the next four
games better than the last 4 alone? This is the check behind the Stats tab's and How it works' line "closer than the
last-4-games version in 8-9 of 10 seasons" and the misses quoted with it (Dec 9 audit R11-01: the numbers had no script
in the repo).

Data: data/stats/2016.json .. 2025.json (the site's own weekly stats). Windows: every RB / WR / TE season with 8+ games,
each game from his 4th to his 5th-last as the "now" game. Inputs (the Role Forecast's five): snap share, rush share
(his carries / his team's carries that game), target share, air-yard share, PPR points per game, over (a) his last 4
games and (b) his season to date. Target: PPR PPG over his next 4 games.
Models, per position, each season held out in turn (fit on the other seasons, and separately on earlier seasons only):
  base   ridge (alpha 1, standardized) on the last-4 inputs
  blend  that same ridge applied to the last 4 and to the season to date, combined by least squares on the training
         seasons (pred = c + a * f(last 4) + b * f(season))
Prints, per position: mean absolute miss of each, and in how many held-out seasons the blend beat the base.
Usage: python3 scripts/backtests/role_forecast_blend.py [repo root]
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge, LinearRegression

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
R = []
for y in range(2016, 2026):
    d = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json"))); C = d["cols"]
    for pid, p in d["players"].items():
        if p["pos"] not in ("RB", "WR", "TE", "QB"):
            continue
        for row in p["rows"]:
            r = dict(zip(C, row)); r.update(pid=pid, pos=p["pos"], yr=y); R.append(r)
df = pd.DataFrame(R)
num = [c for c in df.columns if c not in ("tm", "opp", "pid", "pos")]
df[num] = df[num].apply(pd.to_numeric, errors="coerce").fillna(0)
df["ppr"] = 0.04 * df.py + 4 * df.ptd - 2 * df.int + 0.1 * (df.ry + df.cy) + 6 * (df.rtd + df.ctd + df.sttd) + df.rec + 2 * (df.p2 + df.r2 + df.c2) - 2 * df.fl
tc = df.groupby(["yr", "w", "tm"]).car.sum().rename("tcar"); df = df.join(tc, on=["yr", "w", "tm"])
df["rsh"] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)
sk = df[df.pos.isin(["RB", "WR", "TE"])].sort_values(["pid", "yr", "w"])
feats = lambda a: [a.snpp.mean(), a.rsh.mean(), a.tsh.mean(), a.aysh.mean(), a.ppr.mean()]
out = []
for (pid, yr), g in sk.groupby(["pid", "yr"]):
    g = g.reset_index(drop=True)
    if len(g) < 8:
        continue
    for i in range(3, len(g) - 4):
        out.append(dict(pos=g.pos[0], yr=yr, nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                        **{f"f{j}": v for j, v in enumerate(feats(g.iloc[i - 3:i + 1]))},
                        **{f"s{j}": v for j, v in enumerate(feats(g.iloc[:i + 1]))}))
W = pd.DataFrame(out)
F, S = [f"f{j}" for j in range(5)], [f"s{j}" for j in range(5)]
mae = lambda y, p: float(np.mean(np.abs(y - p)))


def ridge(Xtr, ytr):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    m = Ridge(alpha=1.0).fit((Xtr - mu) / sd, ytr)
    return lambda X: m.predict((X - mu) / sd)


for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode, lab in (("loso", "other seasons"), ("fwd", "earlier seasons only")):
        base, blend = np.full(len(X), np.nan), np.full(len(X), np.nan)
        for s in sorted(set(yrs)):
            tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
            if tr.sum() < 500:
                continue
            f5 = ridge(X.loc[tr, F].values, y[tr])
            base[te] = f5(X.loc[te, F].values)
            lr = LinearRegression().fit(np.c_[f5(X.loc[tr, F].values), f5(X.loc[tr, S].values)], y[tr])
            blend[te] = lr.predict(np.c_[f5(X.loc[te, F].values), f5(X.loc[te, S].values)])
        ok = ~np.isnan(base); seas = sorted(set(yrs[ok]))
        better = sum(mae(y[yrs == s], blend[yrs == s]) < mae(y[yrs == s], base[yrs == s]) for s in seas)
        h1, h2 = ok & (yrs <= 2020), ok & (yrs >= 2021)
        print(f"{pos}, fit on {lab}: n {ok.sum()} windows, {seas[0]}-{seas[-1]} | miss: blend {mae(y[ok], blend[ok]):.2f} vs last 4 "
              f"{mae(y[ok], base[ok]):.2f} PPG | blend better in {better} of {len(seas)} seasons | halves "
              f"{mae(y[h1], blend[h1]) - mae(y[h1], base[h1]):+.3f} / {mae(y[h2], blend[h2]) - mae(y[h2], base[h2]):+.3f}")
