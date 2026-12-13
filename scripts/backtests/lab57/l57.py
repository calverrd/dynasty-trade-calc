#!/usr/bin/env python3
"""Lab 57: does a smooth monotone curve (Q quadratic, H upper hinge) on Role Forecast v2's PPG fix its top-end under-read?
Plan: lab57_plan_rf_calibration.txt (filed first, commit 120a7a2). Windows and RF exactly as
scripts/backtests/role_forecast_blend.py; data/stats/2016.json .. 2025.json.
Usage: python3 l57.py <repo root> <role_forecast_blend.py printout (lab55/step0_role_forecast_blend_out.txt)>"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge, LinearRegression

ROOT = sys.argv[1]
SEASONS = list(range(2016, 2026))
R, WEEKS = [], {}
for y in SEASONS:
    d = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json"))); C = d["cols"]
    ws = set()
    for pid, p in d["players"].items():
        if p["pos"] not in ("RB", "WR", "TE", "QB"): continue
        for row in p["rows"]:
            r = dict(zip(C, row)); r.update(pid=pid, pos=p["pos"], yr=y); R.append(r); ws.add(r["w"])
    WEEKS[y] = (min(ws), max(ws))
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
    if len(g) < 8: continue
    for i in range(3, len(g) - 4):
        out.append(dict(pid=pid, pos=g.pos[0], yr=yr, w=int(g.w[i]), nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                        **{f"f{j}": v for j, v in enumerate(feats(g.iloc[i - 3:i + 1]))},
                        **{f"s{j}": v for j, v in enumerate(feats(g.iloc[:i + 1]))}))
W = pd.DataFrame(out)
F, S = [f"f{j}" for j in range(5)], [f"s{j}" for j in range(5)]
mae = lambda y, p: float(np.mean(np.abs(y - p)))
rmse = lambda y, p: float(np.sqrt(np.mean((y - p) ** 2)))


def ridge(Xtr, ytr):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    m = Ridge(alpha=1.0).fit((Xtr - mu) / sd, ytr)
    return lambda X: m.predict((X - mu) / sd)


def rf_fit(X, y, tr):
    """The shipped structure (role_forecast_blend.py 'blend'), fit on rows tr; returns a predictor for row masks."""
    f = ridge(X.loc[tr, F].values, y[tr])
    lr = LinearRegression().fit(np.c_[f(X.loc[tr, F].values), f(X.loc[tr, S].values)], y[tr])
    return lambda m: lr.predict(np.c_[f(X.loc[m, F].values), f(X.loc[m, S].values)])


# ---------------------------------------------------------------- step 0
L0 = []
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode, lab in (("loso", "other seasons"), ("fwd", "earlier seasons only")):
        base, blend = np.full(len(X), np.nan), np.full(len(X), np.nan)
        for s in sorted(set(yrs)):
            tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
            if tr.sum() < 500: continue
            f = ridge(X.loc[tr, F].values, y[tr]); base[te] = f(X.loc[te, F].values)
            blend[te] = rf_fit(X, y, tr)(te)
        ok = ~np.isnan(base); seas = sorted(set(yrs[ok]))
        better = sum(mae(y[yrs == s], blend[yrs == s]) < mae(y[yrs == s], base[yrs == s]) for s in seas)
        h1, h2 = ok & (yrs <= 2020), ok & (yrs >= 2021)
        L0.append(f"{pos}, fit on {lab}: n {ok.sum()} windows, {seas[0]}-{seas[-1]} | miss: blend {mae(y[ok], blend[ok]):.2f} vs last 4 "
                  f"{mae(y[ok], base[ok]):.2f} PPG | blend better in {better} of {len(seas)} seasons | halves "
                  f"{mae(y[h1], blend[h1]) - mae(y[h1], base[h1]):+.3f} / {mae(y[h2], blend[h2]) - mae(y[h2], base[h2]):+.3f}")
ok_a = L0 == open(sys.argv[2]).read().strip().splitlines()
ok_b = all(WEEKS[y] == ((1, 17) if y <= 2020 else (1, 18)) for y in SEASONS)
UTIL_W = {"RB": (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
          "TE": (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}
UTIL_W2 = {"RB": (0.4047, 0.6311, -0.1918, 20.75), "WR": (0.2547, 0.7902, -0.3386, 18.24), "TE": (0.3579, 0.7084, -0.341, 15.05)}
SITE, c_lines, ok_c = {}, [], True
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); b0, w = UTIL_W[pos]; v1 = lambda c: b0 + X[c].values @ np.array(w)
    Z = np.c_[v1(F), v1(S)]; lr = LinearRegression().fit(Z, X.nxt.values); p = lr.predict(Z)
    got = (round(float(lr.coef_[0]), 4), round(float(lr.coef_[1]), 4), round(float(lr.intercept_), 4), round(float(np.percentile(p, 99)), 2))
    ok_c &= got == UTIL_W2[pos]; c_lines.append(f"{pos} {got} vs site {UTIL_W2[pos]}")
    a, b, c, _ = UTIL_W2[pos]; SITE[pos] = c + a * v1(F) + b * v1(S)
print("LAB 57. Target: PPR PPG over the next 4 games. Seasons 2016-2025 (10). Rows: RB / WR / TE seasons with 8+ games, each game "
      "from his 4th to his 5th-last as 'now'.")
for p in ("RB", "WR", "TE"):
    x = W[W.pos == p]
    print(f"  {p}: {len(x)} windows, {x.groupby(['pid', 'yr']).ngroups} player-seasons, {x.pid.nunique()} players")
print("STEP 0 (a): RF reproduces role_forecast_blend.py's printout line for line -> " + ("MATCH" if ok_a else "MISMATCH"))
print("STEP 0 (b): weeks " + " ".join(f"{y}:{a}-{b}" for y, (a, b) in WEEKS.items()) + " -> " + ("regular season only" if ok_b else "UNEXPECTED"))
print("STEP 0 (c): UTIL_W2 from UTIL_W on these windows: " + "; ".join(c_lines) + " -> " + ("MATCH" if ok_c else "MISMATCH"))
if not (ok_a and ok_b and ok_c): sys.exit("STEP 0 failed: stop")


# ---------------------------------------------------------------- folds
def fold_preds(X, y, yrs, mode):
    """Per scored season: RF forecast, Q and H forecasts, and whether each curve was strictly increasing over the fold's
    observed range. Curves are fit on inner out-of-fold RF forecasts (leave one training season out, training fold only)."""
    out = {k: np.full(len(X), np.nan) for k in ("RF", "Q", "H")}; mono = {"Q": [], "H": []}; scored = []
    for s in sorted(set(yrs)):
        tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
        T = sorted(set(yrs[tr]))
        if tr.sum() < 500 or len(T) < 2 or any((tr & (yrs != u)).sum() < 500 for u in T): continue
        oof = np.full(len(X), np.nan)
        for u in T:
            itr, ite = tr & (yrs != u), tr & (yrs == u)
            oof[ite] = rf_fit(X, y, itr)(ite)
        yh_tr, y_tr = oof[tr], y[tr]
        yh_te = rf_fit(X, y, tr)(te)
        lo, hi = min(yh_tr.min(), yh_te.min()), max(yh_tr.max(), yh_te.max())
        q = LinearRegression().fit(np.c_[yh_tr, yh_tr ** 2], y_tr); c1, c2 = q.coef_
        mono["Q"].append(bool(c1 + 2 * c2 * lo > 0 and c1 + 2 * c2 * hi > 0))
        q75 = float(np.percentile(yh_tr, 75)); hz = lambda v: np.maximum(0.0, v - q75)
        h = LinearRegression().fit(np.c_[yh_tr, hz(yh_tr)], y_tr); h1, h2 = h.coef_
        mono["H"].append(bool(h1 > 0 and h1 + h2 > 0))
        out["RF"][te] = yh_te; out["Q"][te] = q.predict(np.c_[yh_te, yh_te ** 2]); out["H"][te] = h.predict(np.c_[yh_te, hz(yh_te)])
        scored.append(s)
    return out, mono, scored


def decile_bias(X, y, yrs, p, seasons):
    """bias[s][d] = mean(forecast - actual) in decile d (1..10) of season s; windows sorted by forecast, ties by player id, then week."""
    B = {}
    pid = X.pid.values.astype(str); wk = X.w.values
    for s in seasons:
        idx = np.where(yrs == s)[0]
        order = idx[np.lexsort((wk[idx], pid[idx], p[idx]))]
        B[s] = [float(np.mean(p[b] - y[b])) for b in np.array_split(order, 10)]
    return B


def madb(B, seasons):
    Bd = np.mean([B[s] for s in seasons], axis=0); return float(np.mean(np.abs(Bd))), Bd


def week_rho(X, y, p, m):
    r = []
    for _, idx in X[m].groupby(["yr", "w"]).groups.items():
        idx = np.asarray(idx)
        if len(idx) < 10: continue
        v = spearmanr(p[idx], y[idx]).correlation
        if np.isfinite(v): r.append(v)
    return float(np.mean(r))


T_CRIT = 2.262
verdict = {}
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    P, mono, sc = fold_preds(X, y, yrs, "loso")
    Pf, monof, scf = fold_preds(X, y, yrs, "fwd")
    Bs = {k: decile_bias(X, y, yrs, P[k], sc) for k in P}
    Bf = {k: decile_bias(X, y, yrs, Pf[k], scf) for k in Pf}
    Bsite = decile_bias(X, y, yrs, SITE[pos], sc)
    m_rf, Bd_rf = madb(Bs["RF"], sc)
    print(f"\n{pos} ({len(X)} windows; held out by season {sc[0]}-{sc[-1]}, {len(sc)} seasons; walk-forward {scf[0]}-{scf[-1]}, {len(scf)} seasons)")
    print("  systematic decile bias B_d (forecast - actual, PPG; equal-season mean; decile 1 = lowest forecasts .. 10 = highest):")
    for k, B in (("RF", Bs["RF"]), ("Q", Bs["Q"]), ("H", Bs["H"]), ("SITE (in-sample)", Bsite)):
        mm, Bd = madb(B, sc); print(f"    {k:16s} " + " ".join(f"{v:+.2f}" for v in Bd) + f" | MADB {mm:.4f}")
    lo_ok = np.ones(len(X), bool)
    rho_rf = week_rho(X, y, P["RF"], lo_ok)
    for k in ("Q", "H"):
        G = m_rf - madb(Bs[k], sc)[0]
        Gj = np.array([madb(Bs["RF"], [u for u in sc if u != s])[0] - madb(Bs[k], [u for u in sc if u != s])[0] for s in sc]); n = len(sc)
        se = float(np.sqrt((n - 1) / n * np.sum((Gj - Gj.mean()) ** 2))); t = G / se if se > 0 else float("nan")
        h1s, h2s = [s for s in sc if s <= 2020], [s for s in sc if s >= 2021]
        G1 = madb(Bs["RF"], h1s)[0] - madb(Bs[k], h1s)[0]; G2 = madb(Bs["RF"], h2s)[0] - madb(Bs[k], h2s)[0]
        Gf = madb(Bf["RF"], scf)[0] - madb(Bf[k], scf)[0]
        Bd_k = madb(Bs[k], sc)[1]
        Tsys_rf, Tsys = abs(Bd_rf[9]), abs(Bd_k[9])
        Tabs_rf, Tabs = float(np.mean([abs(Bs["RF"][s][9]) for s in sc])), float(np.mean([abs(Bs[k][s][9]) for s in sc]))
        eq = lambda fn, p: float(np.mean([fn(y[yrs == s], p[yrs == s]) for s in sc]))
        dmae, drmse = eq(mae, P[k]) - eq(mae, P["RF"]), eq(rmse, P[k]) - eq(rmse, P["RF"])
        allmono = all(mono[k]) and all(monof[k])
        per = [float(np.mean(np.abs(Bs["RF"][s]))) - float(np.mean(np.abs(Bs[k][s]))) for s in sc]
        sl = LinearRegression().fit(P[k].reshape(-1, 1), y); sl0 = LinearRegression().fit(P["RF"].reshape(-1, 1), y)
        rho = week_rho(X, y, P[k], lo_ok)
        Gt = {"G and t": G > 0 and t >= T_CRIT, "halves": G1 > 0 and G2 > 0, "walk-forward": Gf > 0,
              "top decile": Tsys < Tsys_rf and Tabs <= Tabs_rf, "RMSE / MAE": drmse <= 0 and dmae <= 0.002, "monotone": allmono}
        verdict[(pos, k)] = all(Gt.values())
        print(f"  {k} vs RF: G (MADB gain, systematic) {G:+.4f}, jackknife t {t:.2f} (needs {T_CRIT}); halves {G1:+.4f} / {G2:+.4f}; "
              f"walk-forward {Gf:+.4f}; top decile |B_10| {Tsys_rf:.3f} -> {Tsys:.3f}, mean per-season |bias_10| {Tabs_rf:.3f} -> {Tabs:.3f}; "
              f"equal-season MAE {dmae:+.4f}, RMSE {drmse:+.4f} (curve - RF); monotone in {sum(mono[k]) + sum(monof[k])} of "
              f"{len(mono[k]) + len(monof[k])} folds -> {'PASS' if verdict[(pos, k)] else 'no'} ({', '.join(n_ for n_, v in Gt.items() if not v) or 'all met'})")
        print(f"     printed only: per-season MADB_s better in {sum(v > 0 for v in per)} of {len(per)} seasons; pooled MAE {mae(y, P[k]):.4f} vs RF "
              f"{mae(y, P['RF']):.4f}, RMSE {rmse(y, P[k]):.4f} vs {rmse(y, P['RF']):.4f}; calibration slope {sl.coef_[0]:.3f} (RF {sl0.coef_[0]:.3f}), "
              f"intercept {sl.intercept_:+.3f} (RF {sl0.intercept_:+.3f}); within-week Spearman {rho:.4f} (RF {rho_rf:.4f})")
print("\nVERDICT: " + "; ".join(f"{p} {k} {'PASS' if v else 'no'}" for (p, k), v in verdict.items()))
