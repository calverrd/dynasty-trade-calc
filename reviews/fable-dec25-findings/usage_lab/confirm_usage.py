#!/usr/bin/env python3
"""Usage Score (US3) & Role Forecast (RF3 / RF4_W) — SINGLE-SHOT UNSEEN HOLDOUT CONFIRMATION
Frozen candidates from 2013-2019 dev:
  BASE            : exact live US3 (27 inputs, Ridge 30) / RF3 (37 inputs, Ridge 30), no_s12 for 2013
  C0_R75_H25      : 75% Ridge(30) + 25% HistGBR(d4, lr=.04, iter=200, leaf=150, l2=20, seed=1) on BASE inputs
  C1_tm_ppr       : Ridge(30) on BASE + [tm_ppr_4, tm_ppr_s]
  C2_tm_ppr_R75_H25: 75% Ridge + 25% HGB on BASE + [tm_ppr_4, tm_ppr_s]

Walk-forward:
  Holdout : 2020-2025 (train strictly season < S)
  Veto    : 2026 W1-15 (train 2013-2025)
  RF4_W   : 2022-2025 + 2026 veto incremental check (next-game Sleeper projection nudge, exact rf_confirm.py form)
"""
import os, warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
RAW = "/home/antigravity/dec22_raw"
A = pd.read_pickle(f"{DIR}/usage_frame.pkl").sort_values(["player_id", "season", "week"]).reset_index(drop=True)

# Match live role_build.py EXACTLY: 2013 has no py_ppg (xframe started in 2013)
m13 = A.season == 2013
A.loc[m13, ["py0", "py_t", "has_py"]] = 0.0
A.loc[m13, "nopy"] = 1.0
A.loc[m13, "nopy_t"] = A.loc[m13, "thin"]
A.loc[m13, "lp_n"] = A.loc[m13, "lp"]
A.loc[m13, "lp_nt"] = A.loc[m13, "lp"] * A.loc[m13, "thin"]
A["tm_ppr_4"] = A["tm_ppr_4"].fillna(0.0)
A["tm_ppr_s"] = A["tm_ppr_s"].fillna(0.0)

IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
RAW_F = [f"{c}_{h}" for c in IN for h in ("4", "s")]
PRI = ["py0", "py_t", "nopy", "nopy_t", "young", "young_t", "lp_y", "lp_yt", "lp_n", "lp_nt"]
TH = ["thin"] + [c + "_t" for c in RAW_F]
TR = ["snpp_d", "tsh_d", "rsh_d"]
L1 = ["snpp_1d", "tsh_1d", "rsh_1d"]

US3 = RAW_F + TH + TR + L1
RF3 = RAW_F + TH + PRI + TR + L1
PPR_ENV = ["tm_ppr_4", "tm_ppr_s"]

NB = 3000
K = 3
AL = 0.10 / K  # Bonferroni 3 -> 96.7% CI
rng = np.random.default_rng(33)

def rfit(tr, te, cs, a=30.0):
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w)
    sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    return np.clip(Ridge(alpha=a).fit((X0 - mu) / sd, tr.nxt, sample_weight=w).predict((X1 - mu) / sd), 0, None)

def hfit(tr, te, cs):
    return np.clip(HistGradientBoostingRegressor(
        max_depth=4, learning_rate=0.04, max_iter=200, min_samples_leaf=150, l2_regularization=20, random_state=1
    ).fit(tr[cs], tr.nxt, sample_weight=tr.nf).predict(te[cs]), 0, None)

def boot_ci(d, g, w, alpha=AL):
    s = pd.DataFrame({"g": g, "n": d * w, "w": w}).groupby("g")[["n", "w"]].sum().values
    ix = rng.integers(0, len(s), (NB, len(s)))
    b = s[ix, 0].sum(1) / s[ix, 1].sum(1)
    return np.percentile(b, [100 * alpha / 2, 100 * (1 - alpha / 2)])

def run_wf(base_cols, seas, label, return_df=False):
    out = []
    for S in seas:
        for p in ("RB", "WR", "TE"):
            tr = A[(A.season < S) & (A.position == p)]
            te = A[(A.season == S) & (A.position == p)].copy()
            rb = rfit(tr, te, base_cols)
            hb = hfit(tr, te, base_cols)
            r1 = rfit(tr, te, base_cols + PPR_ENV)
            h1 = hfit(tr, te, base_cols + PPR_ENV)
            te["BASE"] = rb
            te["C0_R75_H25"] = 0.75 * rb + 0.25 * hb
            te["C1_tm_ppr"] = r1
            te["C2_tm_ppr_R75_H25"] = 0.75 * r1 + 0.25 * h1
            out.append(te[["player_id", "season", "week", "position", "nf", "nxt", "thin", "BASE", "C0_R75_H25", "C1_tm_ppr", "C2_tm_ppr_R75_H25"]])
    R = pd.concat(out, ignore_index=True)
    if return_df:
        return R
    print(f"\n{'='*118}")
    print(f"{label}: n={len(R)}, {R.player_id.nunique()} players, onfield, nf>=1, nxt=1-4g PPR PPG, Dec 25 2026")
    print(f"{'='*118}")
    y = R.nxt.values; w = R.nf.values; b = R["BASE"].values
    brk = spearmanr(b, y)[0]
    b_bias = np.average(b - y, weights=w)
    b_mse = np.average((b - y) ** 2, weights=w)
    b_mae = np.average(np.abs(b - y), weights=w)
    print(f"BASE: MSE={b_mse:.4f} MAE={b_mae:.4f} bias={b_bias:+.3f} rank={brk:.4f}")
    is_holdout = len(seas) == 6
    for c in ["C0_R75_H25", "C1_tm_ppr", "C2_tm_ppr_R75_H25"]:
        pred = R[c].values
        dm_arr = (pred - y) ** 2 - (b - y) ** 2
        da_arr = np.abs(pred - y) - np.abs(b - y)
        dm = np.average(dm_arr, weights=w)
        da = np.average(da_arr, weights=w)
        ci_m = boot_ci(dm_arr, R.player_id.values, w, AL)
        ci_a = boot_ci(da_arr, R.player_id.values, w, AL)
        ci_m95 = boot_ci(dm_arr, R.player_id.values, w, 0.05)
        wm = sum(np.average(dm_arr[R.season == s], weights=w[R.season == s]) < 0 for s in seas)
        drk = spearmanr(pred, y)[0] - brk
        bi = np.average(pred - y, weights=w)
        pos_dm = {}
        pos_str = []
        for p in ("RB", "WR", "TE"):
            mp = (R.position == p).values
            pm = np.average(dm_arr[mp], weights=w[mp])
            pw = sum(np.average(dm_arr[mp & (R.season == s)], weights=w[mp & (R.season == s)]) < 0 for s in seas)
            pos_dm[p] = pm
            pos_str.append(f"{p} {pm:+.3f}({pw}/{len(seas)})")
        mwr4 = (R.position == "WR").values & (pred >= 4) & (pred <= 10)
        mwr4b = (R.position == "WR").values & (b >= 4) & (b <= 10)
        wr4 = np.average(pred[mwr4] - y[mwr4], weights=w[mwr4]) if mwr4.any() else np.nan
        wr4_0 = np.average(b[mwr4b] - y[mwr4b], weights=w[mwr4b]) if mwr4b.any() else np.nan
        if is_holdout:
            checks = [
                ci_m[1] < 0,
                wm >= 5,
                ci_a[1] < 0,
                drk >= 0,
                abs(bi) <= abs(b_bias) + 0.05,
                all(v <= 0.05 for v in pos_dm.values()),
            ]
            verdict = "PASS" if all(checks) else f"FAIL {[i+1 for i,ok in enumerate(checks) if not ok]}"
        else:
            verdict = "OK" if dm < 0 else "VETO"
        print(f"  {c:20s} | dMSE={dm:+.4f} [96.7% {ci_m[0]:+.4f},{ci_m[1]:+.4f}] [95% {ci_m95[0]:+.4f},{ci_m95[1]:+.4f}] {wm}/{len(seas)} | dMAE={da:+.4f} [{ci_a[0]:+.4f},{ci_a[1]:+.4f}] | rk={drk:+.4f} | bias={b_bias:+.2f}->{bi:+.2f} | WR4-10={wr4_0:+.2f}->{wr4:+.2f} | {' '.join(pos_str)} | {verdict}")
    return R

# === PART 1 & 2: US3 and RF3 Holdout 2020-2025 + Veto 2026 ===
R_us_ho = run_wf(US3, list(range(2020, 2026)), "US3 UNSEEN HOLDOUT 2020-2025 (walk-forward)")
R_us_v  = run_wf(US3, [2026], "US3 VETO 2026 (W1-15)")
R_rf_ho = run_wf(RF3, list(range(2020, 2026)), "RF3 UNSEEN HOLDOUT 2020-2025 (walk-forward)")
R_rf_v  = run_wf(RF3, [2026], "RF3 VETO 2026 (W1-15)")

# === PART 3: RF4_W (Dec 24 next-game.json nudge) INCREMENTAL CHECK 2022-2025 + 2026 VETO ===
print(f"\n{'='*118}")
print("PART 3: RF4_W (WITH NEXT-GAME SLEEPER PROJECTION NUDGE, exact rf_confirm.py form) — 2022-2025 + 2026 VETO")
print(f"{'='*118}")
ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False)
smap = {str(int(float(s))): g for s, g in zip(ids.sleeper_id, ids.gsis_id) if pd.notna(s) and str(s).replace('.','').isdigit() and isinstance(g, str)}
sl = pd.read_pickle(f"{RAW}/sleeper_2018_2026.pkl")
sl["player_id"] = sl.sid.astype(str).map(smap)
sl["sl_ppr"] = pd.to_numeric(sl.s_pts_ppr, errors="coerce")
sl = sl.dropna(subset=["player_id", "sl_ppr"]).drop_duplicates(["season", "week", "player_id"])[["season", "week", "player_id", "sl_ppr"]]

# Match next game week (nw) for each row in A (strictly the player's next onfield game that season)
A_ord = A.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
A_ord["nw"] = A_ord.groupby(["player_id", "season"]).week.shift(-1)
# Merge Sleeper's projection for that player's next game week
B = A_ord[A_ord.nw.notna()].copy()
B["nw"] = B["nw"].astype(int)
B = B.merge(sl.rename(columns={"week": "nw", "sl_ppr": "sl_e"}), on=["season", "nw", "player_id"], how="left")
# In 2026, keep nw <= 15 matching rf_confirm.py line 4
B = B[~((B.season == 2026) & (B.nw > 15))].reset_index(drop=True)

def X_rf4(rf_vals, sl_vals, thin_vals):
    d = np.where(np.isfinite(sl_vals), sl_vals - rf_vals, 0.0)
    no = (~np.isfinite(sl_vals)).astype(float)
    return np.column_stack([d, d * thin_vals, no, no * rf_vals])

def run_rf4_check(seas, label):
    out = []
    # Precompute out-of-season RF predictions for 2018..max(seas)-1 for each candidate
    # Train seasons 2018..S-1 for RF4_W nudge, using each candidate's OWN out-of-season predictions (exact rf_confirm.py line 11!)
    cand_fns = {
        "BASE": lambda tr, te: rfit(tr, te, RF3),
        "C0_R75_H25": lambda tr, te: 0.75 * rfit(tr, te, RF3) + 0.25 * hfit(tr, te, RF3),
        "C1_tm_ppr": lambda tr, te: rfit(tr, te, RF3 + PPR_ENV),
        "C2_tm_ppr_R75_H25": lambda tr, te: 0.75 * rfit(tr, te, RF3 + PPR_ENV) + 0.25 * hfit(tr, te, RF3 + PPR_ENV),
    }
    for S in seas:
        for p in ("RB", "WR", "TE"):
            P = B[B.position == p]
            tr = P[P.season < S].copy()
            te = P[P.season == S].copy()
            rec = te[["player_id", "season", "week", "position", "nf", "nxt", "sl_e"]].copy()
            for cname, fn in cand_fns.items():
                rf_te = fn(tr, te)
                # Leave-one-season-out inside 2018..S-1 (mirrors rf_confirm.py line 11!)
                t_sub = tr[tr.season >= 2018].copy()
                rf_tr = np.zeros(len(t_sub))
                for s in range(2018, S):
                    a = tr[tr.season != s]
                    m_s = (t_sub.season == s).values
                    rf_tr[m_s] = fn(a, t_sub[m_s])
                x0 = X_rf4(rf_tr, t_sub.sl_e.values, t_sub.thin.values)
                w0 = t_sub.nf.values
                mu = np.average(x0, axis=0, weights=w0); sd = x0.std(0) + 1e-9
                m = Ridge(alpha=30.0).fit((x0 - mu) / sd, t_sub.nxt.values - rf_tr, sample_weight=w0)
                rec[cname] = np.clip(rf_te + m.predict((X_rf4(rf_te, te.sl_e.values, te.thin.values) - mu) / sd), 0, None)
            out.append(rec)
    R = pd.concat(out, ignore_index=True)
    print(f"\n{label}: n={len(R)} forecasts (Sleeper next-game coverage: {100*R.sl_e.notna().mean():.1f}%)")
    y = R.nxt.values; w = R.nf.values; b = R["BASE"].values
    brk = spearmanr(b, y)[0]
    for c in ["C0_R75_H25", "C1_tm_ppr", "C2_tm_ppr_R75_H25"]:
        pred = R[c].values
        dm_arr = (pred - y) ** 2 - (b - y) ** 2
        da_arr = np.abs(pred - y) - np.abs(b - y)
        dm = np.average(dm_arr, weights=w); da = np.average(da_arr, weights=w)
        ci_m = boot_ci(dm_arr, R.player_id.values, w, AL)
        ci_a = boot_ci(da_arr, R.player_id.values, w, AL)
        wm = sum(np.average(dm_arr[R.season == s], weights=w[R.season == s]) < 0 for s in seas)
        drk = spearmanr(pred, y)[0] - brk
        pos_str = " ".join(f"{p} {np.average(dm_arr[(R.position==p).values], weights=w[(R.position==p).values]):+.3f}" for p in ("RB","WR","TE"))
        print(f"  {c:20s} | dMSE={dm:+.4f} [96.7% {ci_m[0]:+.4f},{ci_m[1]:+.4f}] {wm}/{len(seas)} | dMAE={da:+.4f} [{ci_a[0]:+.4f},{ci_a[1]:+.4f}] | rk={drk:+.4f} | {pos_str}")

run_rf4_check([2022, 2023, 2024, 2025], "RF4_W HOLDOUT 2022-2025")
run_rf4_check([2026], "RF4_W VETO 2026 (next game <= W15)")

# Save outputs
R_us_ho.to_pickle(f"{DIR}/confirm_us3_2020_2025.pkl")
R_rf_ho.to_pickle(f"{DIR}/confirm_rf3_2020_2025.pkl")
