#!/usr/bin/env python3
"""Lab 55: does the usage score (Role Forecast v2) beat xFP/G, and does adding xFP/G as a sixth input help?
Plan: lab55_plan_usage_vs_xfp.txt (filed first). Windows and fits exactly as scripts/backtests/role_forecast_blend.py.
Usage: python3 l55.py <repo root> <role_forecast_blend.py printout>"""
import json, os, sys, re
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge, LinearRegression
ROOT = sys.argv[1]; NB = 5000
R = []
for y in range(2016, 2026):
    d = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json"))); C = d["cols"]
    for pid, p in d["players"].items():
        if p["pos"] not in ("RB", "WR", "TE", "QB"): continue
        for row in p["rows"]:
            r = dict(zip(C, row)); r.update(pid=pid, pos=p["pos"], yr=y); R.append(r)
df = pd.DataFrame(R)
num = [c for c in df.columns if c not in ("tm", "opp", "pid", "pos")]
df[num] = df[num].apply(pd.to_numeric, errors="coerce").fillna(0)
df["ppr"] = 0.04 * df.py + 4 * df.ptd - 2 * df.int + 0.1 * (df.ry + df.cy) + 6 * (df.rtd + df.ctd + df.sttd) + df.rec + 2 * (df.p2 + df.r2 + df.c2) - 2 * df.fl
tc = df.groupby(["yr", "w", "tm"]).car.sum().rename("tcar"); df = df.join(tc, on=["yr", "w", "tm"])
df["rsh"] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)
sk = df[df.pos.isin(["RB", "WR", "TE"])].sort_values(["pid", "yr", "w"])
feats = lambda a: [a.snpp.mean(), a.rsh.mean(), a.tsh.mean(), a.aysh.mean(), a.ppr.mean(), a.xfp.mean()]
out = []
for (pid, yr), g in sk.groupby(["pid", "yr"]):
    g = g.reset_index(drop=True)
    if len(g) < 8: continue
    for i in range(3, len(g) - 4):
        out.append(dict(pos=g.pos[0], yr=yr, nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                        **{f"f{j}": v for j, v in enumerate(feats(g.iloc[i - 3:i + 1]))},
                        **{f"s{j}": v for j, v in enumerate(feats(g.iloc[:i + 1]))}))
W = pd.DataFrame(out)
mae = lambda y, p: float(np.mean(np.abs(y - p)))
def ridge(Xtr, ytr):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    m = Ridge(alpha=1.0).fit((Xtr - mu) / sd, ytr)
    return lambda X: m.predict((X - mu) / sd)
SPEC = {"RF": [0, 1, 2, 3, 4], "X": [5], "RFX": [0, 1, 2, 3, 4, 5]}
def run(X, y, yrs, cols, mode):
    F, S = [f"f{j}" for j in cols], [f"s{j}" for j in cols]
    base, blend = np.full(len(X), np.nan), np.full(len(X), np.nan)
    for s in sorted(set(yrs)):
        tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
        if tr.sum() < 500: continue
        f = ridge(X.loc[tr, F].values, y[tr]); base[te] = f(X.loc[te, F].values)
        lr = LinearRegression().fit(np.c_[f(X.loc[tr, F].values), f(X.loc[tr, S].values)], y[tr])
        blend[te] = lr.predict(np.c_[f(X.loc[te, F].values), f(X.loc[te, S].values)])
    return base, blend
rng = np.random.default_rng(55)
def gain(y, yrs, pa, pb):
    """miss(a) - miss(b), positive = b closer; 5,000 season resamples"""
    ok = ~np.isnan(pa) & ~np.isnan(pb); e = np.abs(y - pa) - np.abs(y - pb); us = sorted(set(yrs[ok]))
    S = {u: e[ok & (yrs == u)].sum() for u in us}; N = {u: (ok & (yrs == u)).sum() for u in us}
    bs = np.array([sum(S[u] for u in pick) / sum(N[u] for u in pick) for pick in (rng.choice(us, len(us)) for _ in range(NB))])
    by = {u: S[u] / N[u] for u in us}
    h1 = e[ok & (yrs <= 2020)].mean(); h2 = e[ok & (yrs >= 2021)].mean()
    return e[ok].mean(), bs, by, h1, h2

print("LAB 55. Windows (seasons 2016-2025): " + ", ".join(f"{p} {int((W.pos == p).sum())}" for p in ("RB", "WR", "TE")))
L0 = []
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode, lab in (("loso", "other seasons"), ("fwd", "earlier seasons only")):
        base, blend = run(X, y, yrs, SPEC["RF"], mode)
        ok = ~np.isnan(base); seas = sorted(set(yrs[ok]))
        better = sum(mae(y[yrs == s], blend[yrs == s]) < mae(y[yrs == s], base[yrs == s]) for s in seas)
        h1, h2 = ok & (yrs <= 2020), ok & (yrs >= 2021)
        L0.append(f"{pos}, fit on {lab}: n {ok.sum()} windows, {seas[0]}-{seas[-1]} | miss: blend {mae(y[ok], blend[ok]):.2f} vs last 4 "
                  f"{mae(y[ok], base[ok]):.2f} PPG | blend better in {better} of {len(seas)} seasons | halves "
                  f"{mae(y[h1], blend[h1]) - mae(y[h1], base[h1]):+.3f} / {mae(y[h2], blend[h2]) - mae(y[h2], base[h2]):+.3f}")
ok0 = L0 == open(sys.argv[2]).read().strip().splitlines()
print("STEP 0: the lab's RF reproduces role_forecast_blend.py's printout line for line -> " + ("MATCH" if ok0 else "MISMATCH"))
if not ok0: sys.exit("STEP 0 failed: stop")

verdict = {}
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    P = {k: run(X, y, yrs, c, "loso")[1] for k, c in SPEC.items()}
    Pf = {k: run(X, y, yrs, c, "fwd")[1] for k in ("RF", "RFX") for c in [SPEC[k]]}
    print(f"\n{pos} (n {len(X)}): miss, next-4 PPR PPG, held out by season: RF (shipped) {mae(y, P['RF']):.3f} | xFP/G fitted {mae(y, P['X']):.3f} | "
          f"RF + xFP {mae(y, P['RFX']):.3f} | raw season xFP/G {mae(y, X.s5.values):.3f} | raw season PPG {mae(y, X.s4.values):.3f}")
    g, bs, by, h1, h2 = gain(y, yrs, P["X"], P["RF"])
    print(f"  Q1 RF vs xFP/G: RF closer by {g:+.3f} PPG (90% {np.percentile(bs, 5):+.3f} to {np.percentile(bs, 95):+.3f}), better in {sum(v > 0 for v in by.values())} of {len(by)} seasons; halves {h1:+.3f} / {h2:+.3f}")
    g, bs, by, h1, h2 = gain(y, yrs, P["RF"], P["RFX"]); gf = gain(y, yrs, Pf["RF"], Pf["RFX"])[0]
    nb = sum(v > 0 for v in by.values())
    G = dict(bound=g > 0 and np.percentile(bs, 5) > 0, seasons=nb >= 7, halves=h1 > 0 and h2 > 0, earlier=gf > 0)
    verdict[pos] = all(G.values())
    print(f"  Q2 RF + xFP vs RF: {g:+.4f} PPG closer (5th pct {np.percentile(bs, 5):+.4f}), better in {nb} of {len(by)} seasons, halves {h1:+.4f} / {h2:+.4f}, "
          f"fit on earlier seasons only {gf:+.4f} -> {'PASS' if verdict[pos] else 'no'} ({', '.join(k for k, v in G.items() if not v) or 'all met'})")
    print("     by season: " + " ".join(f"{u}:{v:+.3f}" for u, v in by.items()))
print("\nVERDICT (RF + xFP): " + ", ".join(f"{p} {'PASS' if v else 'no'}" for p, v in verdict.items()))
