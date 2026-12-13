#!/usr/bin/env python3
"""Lab 56: can volume / reception inputs (RF_VOL) or an unfrozen blend (RF10) beat Role Forecast v2 (RF)?
Plan: lab56_plan_volume_unfrozen.txt (filed first, commit d58ac07). Windows and the RF fit exactly as
scripts/backtests/role_forecast_blend.py; data/stats/2016.json .. 2025.json.
Usage: python3 l56.py <repo root> <role_forecast_blend.py printout (lab55/step0_role_forecast_blend_out.txt)>"""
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
# inputs 0-4: the shipped five (snap share, rush share, target share, air-yard share, PPR PPG); 5-7: car / G, tgt / G, rec / G
feats = lambda a: [a.snpp.mean(), a.rsh.mean(), a.tsh.mean(), a.aysh.mean(), a.ppr.mean(), a.car.mean(), a.tgt.mean(), a.rec.mean()]
out = []
for (pid, yr), g in sk.groupby(["pid", "yr"]):
    g = g.reset_index(drop=True)
    if len(g) < 8: continue
    for i in range(3, len(g) - 4):
        out.append(dict(pid=pid, pos=g.pos[0], yr=yr, w=int(g.w[i]), nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                        **{f"f{j}": v for j, v in enumerate(feats(g.iloc[i - 3:i + 1]))},
                        **{f"s{j}": v for j, v in enumerate(feats(g.iloc[:i + 1]))}))
W = pd.DataFrame(out)
mae = lambda y, p: float(np.mean(np.abs(y - p)))


def ridge(Xtr, ytr, alpha=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    m = Ridge(alpha=alpha).fit((Xtr - mu) / sd, ytr)
    return lambda X: m.predict((X - mu) / sd)


def run(X, y, yrs, cols, mode):
    """The shipped two-stage structure (role_forecast_blend.py): ridge alpha 1 on the last-4 inputs, the same ridge on the
    season-to-date inputs, combined by least squares. Returns (last-4 only, blend)."""
    F, S = [f"f{j}" for j in cols], [f"s{j}" for j in cols]
    base, blend = np.full(len(X), np.nan), np.full(len(X), np.nan)
    for s in sorted(set(yrs)):
        tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
        if tr.sum() < 500: continue
        f = ridge(X.loc[tr, F].values, y[tr]); base[te] = f(X.loc[te, F].values)
        lr = LinearRegression().fit(np.c_[f(X.loc[tr, F].values), f(X.loc[tr, S].values)], y[tr])
        blend[te] = lr.predict(np.c_[f(X.loc[te, F].values), f(X.loc[te, S].values)])
    return base, blend


GRID = [0.1, 1.0, 10.0, 100.0]
TEN = [f"f{j}" for j in range(5)] + [f"s{j}" for j in range(5)]


def run10(X, y, yrs, mode, picks):
    """RF10: one ridge on the 10 standardized inputs; alpha from GRID by leave-one-training-season-out CV (MAE, windows
    pooled) inside each training fold; earlier-seasons-only folds with fewer than 3 training seasons use 10.0."""
    A = X[TEN].values; pred = np.full(len(X), np.nan)
    for s in sorted(set(yrs)):
        tr = (yrs < s) if mode == "fwd" else (yrs != s); te = yrs == s
        if tr.sum() < 500: continue
        ts = sorted(set(yrs[tr]))
        if mode == "fwd" and len(ts) < 3: a = 10.0
        else:
            cv = {}
            for al in GRID:
                e = []
                for u in ts:
                    itr, ite = tr & (yrs != u), tr & (yrs == u)
                    e.append(np.abs(y[ite] - ridge(A[itr], y[itr], al)(A[ite])))
                cv[al] = float(np.mean(np.concatenate(e)))
            a = min(GRID, key=lambda al: (cv[al], al))
        picks.append((mode, s, a))
        pred[te] = ridge(A[tr], y[tr], a)(A[te])
    return pred


def season_gains(y, yrs, pa, pb):
    """g_s = MAE_s(a) - MAE_s(b) per season where both exist; positive = b closer."""
    ok = ~np.isnan(pa) & ~np.isnan(pb)
    return {u: mae(y[ok & (yrs == u)], pa[ok & (yrs == u)]) - mae(y[ok & (yrs == u)], pb[ok & (yrs == u)]) for u in sorted(set(yrs[ok]))}


def week_rho(X, y, p):
    r = []
    for _, idx in X.groupby(["yr", "w"]).groups.items():
        idx = np.asarray(idx)
        if len(idx) < 10: continue
        v = spearmanr(p[idx], y[idx]).correlation
        if np.isfinite(v): r.append(v)
    return float(np.mean(r)), len(r)


# ---------------------------------------------------------------- step 0
L0 = []
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode, lab in (("loso", "other seasons"), ("fwd", "earlier seasons only")):
        base, blend = run(X, y, yrs, [0, 1, 2, 3, 4], mode)
        ok = ~np.isnan(base); seas = sorted(set(yrs[ok]))
        better = sum(mae(y[yrs == s], blend[yrs == s]) < mae(y[yrs == s], base[yrs == s]) for s in seas)
        h1, h2 = ok & (yrs <= 2020), ok & (yrs >= 2021)
        L0.append(f"{pos}, fit on {lab}: n {ok.sum()} windows, {seas[0]}-{seas[-1]} | miss: blend {mae(y[ok], blend[ok]):.2f} vs last 4 "
                  f"{mae(y[ok], base[ok]):.2f} PPG | blend better in {better} of {len(seas)} seasons | halves "
                  f"{mae(y[h1], blend[h1]) - mae(y[h1], base[h1]):+.3f} / {mae(y[h2], blend[h2]) - mae(y[h2], base[h2]):+.3f}")
ok_rf = L0 == open(sys.argv[2]).read().strip().splitlines()
ok_wk = all(WEEKS[y] == ((1, 17) if y <= 2020 else (1, 18)) for y in SEASONS)
print("LAB 56. Target: PPR PPG over the next 4 games. Seasons 2016-2025 (10). Rows: RB / WR / TE seasons with 8+ games, each game "
      "from his 4th to his 5th-last as 'now'.")
for p in ("RB", "WR", "TE"):
    x = W[W.pos == p]
    print(f"  {p}: {len(x)} windows, {x.groupby(['pid', 'yr']).ngroups} player-seasons, {x.pid.nunique()} players")
print("STEP 0: RF reproduces role_forecast_blend.py's printout line for line -> " + ("MATCH" if ok_rf else "MISMATCH"))
print("STEP 0: weeks per season " + " ".join(f"{y}:{a}-{b}" for y, (a, b) in WEEKS.items()) + " -> " + ("regular season only" if ok_wk else "UNEXPECTED WEEKS"))
if not (ok_rf and ok_wk): sys.exit("STEP 0 failed: stop")

# ---------------------------------------------------------------- the run
T_CRIT = 2.262
verdict, picks = {}, []
for pos in ("RB", "WR", "TE"):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    P = {"RF": run(X, y, yrs, [0, 1, 2, 3, 4], "loso")[1], "RF10": run10(X, y, yrs, "loso", picks),
         "RF_VOL": run(X, y, yrs, list(range(8)), "loso")[1]}
    Pf = {"RF": run(X, y, yrs, [0, 1, 2, 3, 4], "fwd")[1], "RF10": run10(X, y, yrs, "fwd", picks),
          "RF_VOL": run(X, y, yrs, list(range(8)), "fwd")[1]}
    rho_rf, nwk = week_rho(X, y, P["RF"])
    top = P["RF"] >= np.percentile(P["RF"], 90)
    cal_rf = float(np.mean(P["RF"][top] - y[top]))
    print(f"\n{pos} (n {len(X)} windows): mean absolute miss, next-4 PPR PPG, held out by season (full sample): "
          + " | ".join(f"{k} {mae(y, v):.4f}" for k, v in P.items()))
    print(f"  RF: within-week Spearman {rho_rf:.4f} ({nwk} weeks with 10+ windows); top decile of RF predictions ({int(top.sum())} windows) "
          f"mean signed error {cal_rf:+.3f}")
    for k in ("RF10", "RF_VOL"):
        gs = season_gains(y, yrs, P["RF"], P[k]); g = np.array(list(gs.values()))
        eq = float(g.mean()); t = eq / (g.std(ddof=1) / np.sqrt(len(g))) if g.std(ddof=1) > 0 else float("nan")
        h1 = float(np.mean([v for u, v in gs.items() if u <= 2020])); h2 = float(np.mean([v for u, v in gs.items() if u >= 2021]))
        gf = season_gains(y, yrs, Pf["RF"], Pf[k]); eqf = float(np.mean(list(gf.values())))
        pooled = mae(y, P["RF"]) - mae(y, P[k])
        rho, _ = week_rho(X, y, P[k]); cal = float(np.mean(P[k][top] - y[top]))
        nb = int((g > 0).sum())
        G = {"mean and t": eq > 0 and t >= T_CRIT, "7+ seasons": nb >= 7, "halves": h1 > 0 and h2 > 0, "earlier seasons": eqf > 0,
             "rank": rho >= rho_rf - 0.002, "top decile": abs(cal) <= abs(cal_rf) + 0.10}
        verdict[(pos, k)] = all(G.values())
        print(f"  {k} vs RF: equal-season mean gain {eq:+.4f} PPG, t {t:.2f} (needs {T_CRIT}); pooled window-weighted gain {pooled:+.4f}; "
              f"better in {nb} of {len(g)} seasons; halves (equal-season) {h1:+.4f} / {h2:+.4f}; earlier seasons only "
              f"{eqf:+.4f} ({min(gf)}-{max(gf)}, {len(gf)} seasons); within-week Spearman {rho:.4f} ({rho - rho_rf:+.4f}); top decile "
              f"mean signed error {cal:+.3f} -> {'PASS' if verdict[(pos, k)] else 'no'} ({', '.join(n for n, v in G.items() if not v) or 'all met'})")
        print("     by season (g_s, positive = closer): " + " ".join(f"{u}:{v:+.3f}" for u, v in gs.items()))
    print("  RF10 alpha picks (held out by season): " + " ".join(f"{s}:{a:g}" for m, s, a in picks if m == "loso" and s in set(yrs))
          + " | earlier seasons only: " + " ".join(f"{s}:{a:g}" for m, s, a in picks if m == "fwd"))
    picks.clear()
print("\nVERDICT: " + "; ".join(f"{p} {k} {'PASS' if v else 'no'}" for (p, k), v in verdict.items()))
