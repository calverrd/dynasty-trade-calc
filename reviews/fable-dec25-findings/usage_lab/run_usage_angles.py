#!/usr/bin/env python3
"""Usage Score (US3) & Role Forecast (RF3) — 6 McFarland / METHODS.md §3 angles
DEVELOPMENT ONLY: 2013-2019 LOSO (7 seasons, RB/WR/TE, onfield, nf>=1).
2020-2025 holdout & 2026 veto are NOT loaded or touched here!"""
import os, warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import SplineTransformer

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
A = pd.read_pickle(f"{DIR}/usage_frame.pkl")

# STRICT DEV GATE: drop 2020-2026 immediately so holdout/veto cannot leak
D = A[A.season.between(2013, 2019)].sort_values(["player_id", "season", "week"]).reset_index(drop=True)
del A

# Match role_build.py EXACTLY: 2013 has no py_ppg (because xframe starts in 2013)
# (We also test adding 2012 prior-year PPG separately as a labeled cleanup note.)
D_s12 = D.copy()
m13 = D.season == 2013
D.loc[m13, ["py0", "py_t", "has_py"]] = 0.0
D.loc[m13, "nopy"] = 1.0
D.loc[m13, "nopy_t"] = D.loc[m13, "thin"]
D.loc[m13, "lp_n"] = D.loc[m13, "lp"]
D.loc[m13, "lp_nt"] = D.loc[m13, "lp"] * D.loc[m13, "thin"]

g = D.groupby(["player_id", "season"], sort=False)

# --- Angle 1: Raw Volume (targets, carries, ay_pos, receptions: L4 + STD, and x thin) ---
VOL_BASE = ["targets_4", "targets_s", "carries_4", "carries_s", "receptions_4", "receptions_s", "ay_pos_4", "ay_pos_s"]
VOL_TH = [c + "_t" for c in VOL_BASE]
for c in VOL_BASE:
    D[c + "_t"] = D[c] * D["thin"]
# Also test compact raw volume (targets + carries + receptions L4/S only, no air_yards)
VOL_CMP = ["targets_4", "targets_s", "carries_4", "carries_s", "receptions_4", "receptions_s"]
# Also test log-volume? Keep linear first matching McFarland.

# --- Angle 2: Per-Snap Earning Rates (Bayesian-shrunk with prior snaps = 20) ---
sn = D["offense_snaps"].values
for col, name in [("targets", "t_ps"), ("carries", "c_ps"), ("ay_pos", "ay_ps"), ("receptions", "r_ps")]:
    num_4 = g[col].transform(lambda x: x.rolling(4, min_periods=1).sum())
    num_s = g[col].transform(lambda x: x.expanding().sum())
    sn_4 = g["offense_snaps"].transform(lambda x: x.rolling(4, min_periods=1).sum())
    sn_s = g["offense_snaps"].transform(lambda x: x.expanding().sum())
    # Position-specific zero/shrunk prior: Bayesian shrink toward 0 with 20-snap pseudocount (or fold mean)
    D[f"{name}_4"] = num_4 / (sn_4 + 20.0)
    D[f"{name}_s"] = num_s / (sn_s + 20.0)
PER_SNAP = [f"{nm}_{h}" for nm in ("t_ps", "c_ps", "ay_ps", "r_ps") for h in ("4", "s")]
PER_SNAP_TH = [c + "_t" for c in PER_SNAP]
for c in PER_SNAP:
    D[c + "_t"] = D[c] * D["thin"]

# --- Angle 3: Early-Exit / Injury-Game Protection ---
# (3a) Snap-weighted L4 averages (sum(snaps * x) / sum(snaps) over last 4 games)
sn_floor = np.maximum(D["offense_snaps"], 1.0)
D["_snw"] = sn_floor
sn_w4 = g["_snw"].transform(lambda x: x.rolling(4, min_periods=1).sum())
for col in ("tsh", "rsh", "aysh", "ppr"):
    D[f"_{col}_w"] = D[col] * D["_snw"]
    D[f"{col}_sw4"] = g[f"_{col}_w"].transform(lambda x: x.rolling(4, min_periods=1).sum()) / sn_w4
SW4 = [f"{col}_sw4" for col in ("tsh", "rsh", "aysh", "ppr")]
# Also test replacing *_4 with *_sw4 directly!
# (3b) Single-game snap-plunge guard: exit_flag = (n >= 2) & (snpp < 0.5 * snpp_s_prev)
D["snpp_s_prev"] = g["snpp_s"].shift(1)
D["exit_flag"] = ((D["n"] >= 2) & (D["snpp"] < 0.5 * D["snpp_s_prev"].fillna(0))).astype(float)
for c in ("snpp", "tsh", "rsh"):
    D[f"{c}_1d_safe"] = np.where(D["exit_flag"] == 1.0, 0.0, D[f"{c}_1d"])
    # Also try damping L2 trend slightly? Keep clean: L1 guarded first
    D[f"{c}_1d_half"] = np.where(D["exit_flag"] == 1.0, 0.5 * D[f"{c}_1d"], D[f"{c}_1d"])
EXIT_FLAG = ["exit_flag"]
print(f"Angle 3 check: exit_flag==1 on {int(D.exit_flag.sum())} / {len(D)} rows ({100*D.exit_flag.mean():.2f}%)")

# --- Angle 4: Mid-Season Trade Reset ---
D["prev_team"] = g["team"].shift(1)
D["tm_chg"] = ((D["n"] >= 2) & (D["team"] != D["prev_team"])).astype(float)
D["tm_stint"] = g["tm_chg"].cumsum()
gt = D.groupby(["player_id", "season", "tm_stint"], sort=False)
D["n_tm"] = gt.cumcount() + 1
D["traded"] = (D["tm_stint"] >= 1).astype(float)
D["thin_tm"] = 4.0 / (D["n_tm"] + 4.0)
for c in ("snpp", "rsh", "tsh", "aysh", "ppr"):
    D[f"{c}_tm4"] = gt[c].transform(lambda x: x.rolling(4, min_periods=1).mean())
    D[f"{c}_tms"] = gt[c].transform(lambda x: x.expanding().mean())
    D[f"{c}_tm2"] = gt[c].transform(lambda x: x.rolling(2, min_periods=1).mean())
D["snpp_tmd"] = D.snpp_tm2 - D.snpp_tms
D["tsh_tmd"] = D.tsh_tm2 - D.tsh_tms
D["rsh_tmd"] = D.rsh_tm2 - D.rsh_tms
for c in ("snpp", "tsh", "rsh"):
    D[f"{c}_tm1d"] = D[c] - D[f"{c}_tms"]
print(f"Angle 4 check: traded (mid-season new team) rows = {int(D.traded.sum())} / {len(D)} ({100*D.traded.mean():.2f}%)")

# --- Angle 6: Causal Team Volume Environment (known after game w finishes!) ---
ENV_BASE = ["tm_plays_4", "tm_plays_s", "tm_att_4", "tm_att_s", "tm_car_4", "tm_car_s", "tm_ppr_4", "tm_ppr_s"]
ENV_CMP = ["tm_plays_4", "tm_plays_s", "tm_att_4", "tm_att_s", "tm_car_4", "tm_car_s"]
ENV_PASS = ["tm_pass_rate_4", "tm_pass_rate_s"]
for c in ENV_BASE:
    D[c] = D[c].fillna(0.0)
for c in ENV_PASS:
    D[c] = D[c].fillna(0.57)

# Feature sets matching role_confirm.py EXACTLY
IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
RAW_F = [f"{c}_{h}" for c in IN for h in ("4", "s")]
PRI = ["py0", "py_t", "nopy", "nopy_t", "young", "young_t", "lp_y", "lp_yt", "lp_n", "lp_nt"]
TH = ["thin"] + [c + "_t" for c in RAW_F]
TR = ["snpp_d", "tsh_d", "rsh_d"]
L1 = ["snpp_1d", "tsh_1d", "rsh_1d"]

US3 = RAW_F + TH + TR + L1
RF3 = RAW_F + TH + PRI + TR + L1

# Helpers
def rfit(tr, te, cs, a=30.0):
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w)
    sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    return np.clip(Ridge(alpha=a).fit((X0 - mu) / sd, tr.nxt, sample_weight=w).predict((X1 - mu) / sd), 0, None)

def hfit(tr, te, cs, seed=1):
    return np.clip(HistGradientBoostingRegressor(
        max_depth=4, learning_rate=0.04, max_iter=200, min_samples_leaf=150, l2_regularization=20, random_state=seed
    ).fit(tr[cs], tr.nxt, sample_weight=tr.nf).predict(te[cs]), 0, None)

def spline_rfit(tr, te, cs, sp_cols, a=30.0, n_knots=4):
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w); sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    Z0 = (X0 - mu) / sd; Z1 = (X1 - mu) / sd
    sp = SplineTransformer(n_knots=n_knots, degree=2, include_bias=False)
    S0 = sp.fit_transform(tr[sp_cols].values.astype(float))
    S1 = sp.transform(te[sp_cols].values.astype(float))
    smu = np.average(S0, axis=0, weights=w); ssd = np.sqrt(np.average((S0 - smu) ** 2, axis=0, weights=w)) + 1e-9
    F0 = np.hstack([Z0, (S0 - smu) / ssd]); F1 = np.hstack([Z1, (S1 - smu) / ssd])
    return np.clip(Ridge(alpha=a).fit(F0, tr.nxt, sample_weight=w).predict(F1), 0, None)

def build_trade_reset(base_cols):
    # Replace rolling/expanding/trend/L1/thin cols with team-stint reset versions
    rep = {
        "thin": "thin_tm",
        "snpp_d": "snpp_tmd", "tsh_d": "tsh_tmd", "rsh_d": "rsh_tmd",
        "snpp_1d": "snpp_tm1d", "tsh_1d": "tsh_tm1d", "rsh_1d": "rsh_tm1d",
    }
    for c in IN:
        rep[f"{c}_4"] = f"{c}_tm4"; rep[f"{c}_s"] = f"{c}_tms"
        rep[f"{c}_4_t"] = f"{c}_tm4_t"; rep[f"{c}_s_t"] = f"{c}_tms_t"
        D[f"{c}_tm4_t"] = D[f"{c}_tm4"] * D["thin_tm"]
        D[f"{c}_tms_t"] = D[f"{c}_tms"] * D["thin_tm"]
    return [rep.get(c, c) for c in base_cols]

US3_SW = [c.replace("tsh_4", "tsh_sw4").replace("rsh_4", "rsh_sw4").replace("aysh_4", "aysh_sw4").replace("ppr_4", "ppr_sw4") for c in US3]
RF3_SW = [c.replace("tsh_4", "tsh_sw4").replace("rsh_4", "rsh_sw4").replace("aysh_4", "aysh_sw4").replace("ppr_4", "ppr_sw4") for c in RF3]
for c in ("tsh", "rsh", "aysh", "ppr"):
    D[f"{c}_sw4_t"] = D[f"{c}_sw4"] * D["thin"]

US3_EX_ZERO = [c if c not in L1 else c + "_safe" for c in US3]
RF3_EX_ZERO = [c if c not in L1 else c + "_safe" for c in RF3]
US3_EX_HALF = [c if c not in L1 else c + "_half" for c in US3]
RF3_EX_HALF = [c if c not in L1 else c + "_half" for c in RF3]

US3_TR = build_trade_reset(US3)
RF3_TR = build_trade_reset(RF3)

def eval_loso(models, base_name, df=D):
    """models: dict[name -> callable(tr, te) -> np.ndarray]"""
    preds = {n: [] for n in models}
    meta = []
    for S in range(2013, 2020):
        for p in ("RB", "WR", "TE"):
            tr = df[(df.season != S) & (df.position == p)]
            te = df[(df.season == S) & (df.position == p)]
            meta.append(te[["season", "position", "nf", "nxt", "player_id"]])
            for n, fn in models.items():
                preds[n].append(fn(tr, te))
    M = pd.concat(meta, ignore_index=True)
    for n in models:
        M[n] = np.concatenate(preds[n])
    return M

def print_table(M, base_name, title):
    print(f"\n{'='*118}")
    print(f"{title}  (2013-2019 LOSO, n={len(M)}, onfield, nf>=1, nxt=1-4g PPR PPG, Dec 25 2026)")
    print(f"{'='*118}")
    print(f"{'Model':28s} | {'POOL dMSE':>9s} {'w/7':>3s} {'dMAE':>7s} {'rk':>6s} | {'RB dMSE':>8s} {'w':>2s} | {'WR dMSE':>8s} {'w':>2s} | {'TE dMSE':>8s} {'w':>2s} | {'WR4-10b':>7s} {'bias(R/W/T)':>15s}")
    b = M[base_name]; w_all = M.nf.values; y = M.nxt.values
    b_mse = np.average((b - y) ** 2, weights=w_all)
    b_mae = np.average(np.abs(b - y), weights=w_all)
    b_rk = spearmanr(b, y)[0]
    for n in M.columns[5:]:
        c = M[n].values
        d_mse = np.average((c - y) ** 2 - (b - y) ** 2, weights=w_all)
        d_mae = np.average(np.abs(c - y) - np.abs(b - y), weights=w_all)
        d_rk = spearmanr(c, y)[0] - b_rk
        w_pool = sum(
            np.average((c[M.season == s] - y[M.season == s]) ** 2 - (b[M.season == s] - y[M.season == s]) ** 2, weights=w_all[M.season == s]) < 0
            for s in range(2013, 2020)
        )
        pos_s = []
        biases = []
        for p in ("RB", "WR", "TE"):
            mp = (M.position == p).values
            dm = np.average((c[mp] - y[mp]) ** 2 - (b[mp] - y[mp]) ** 2, weights=w_all[mp])
            wp = sum(
                np.average((c[mp & (M.season == s)] - y[mp & (M.season == s)]) ** 2 - (b[mp & (M.season == s)] - y[mp & (M.season == s)]) ** 2, weights=w_all[mp & (M.season == s)]) < 0
                for s in range(2013, 2020)
            )
            pos_s.append(f"{dm:+8.3f} {wp:2d}")
            biases.append(f"{np.average(c[mp] - y[mp], weights=w_all[mp]):+.2f}")
        # WR 4-10 PPG calibration band (on model's own forecast in [4, 10])
        mwr4 = (M.position == "WR").values & (c >= 4.0) & (c <= 10.0)
        wr4b = np.average(c[mwr4] - y[mwr4], weights=w_all[mwr4]) if mwr4.any() else np.nan
        print(f"{n:28s} | {d_mse:+9.4f} {w_pool:3d} {d_mae:+7.4f} {d_rk:+.4f} | {' | '.join(pos_s)} | {wr4b:+7.3f} {'/'.join(biases):>15s}")

# ===== PART 1: US3 (0-100 Score, NO prior / draft / Sleeper) =====
us_models = {
    "US3_base":            lambda tr, te: rfit(tr, te, US3),
    "A1_raw_vol_no_thin":  lambda tr, te: rfit(tr, te, US3 + VOL_BASE),
    "A1_raw_vol_with_thin":lambda tr, te: rfit(tr, te, US3 + VOL_BASE + VOL_TH),
    "A1_raw_vol_cmp":      lambda tr, te: rfit(tr, te, US3 + VOL_CMP),
    "A2_per_snap":         lambda tr, te: rfit(tr, te, US3 + PER_SNAP),
    "A2_per_snap_thin":    lambda tr, te: rfit(tr, te, US3 + PER_SNAP + PER_SNAP_TH),
    "A3a_sw4_replace":     lambda tr, te: rfit(tr, te, US3_SW),
    "A3a_sw4_add":         lambda tr, te: rfit(tr, te, US3 + SW4),
    "A3b_exit_flag":       lambda tr, te: rfit(tr, te, US3 + EXIT_FLAG),
    "A3b_exit_zero_L1":    lambda tr, te: rfit(tr, te, US3_EX_ZERO),
    "A3b_exit_half_L1":    lambda tr, te: rfit(tr, te, US3_EX_HALF),
    "A4_trade_reset":      lambda tr, te: rfit(tr, te, US3_TR),
    "A4_traded_flag":      lambda tr, te: rfit(tr, te, US3 + ["traded"]),
    "A5_ridge+hgb_50_50":  lambda tr, te: 0.5 * rfit(tr, te, US3) + 0.5 * hfit(tr, te, US3),
    "A5_hgb_only":         lambda tr, te: hfit(tr, te, US3),
    "A5_spline_ppr_snpp":  lambda tr, te: spline_rfit(tr, te, US3, ["ppr_s", "ppr_4", "snpp_s", "tsh_s"]),
    "A6_team_env_full":    lambda tr, te: rfit(tr, te, US3 + ENV_BASE),
    "A6_team_env_cmp":     lambda tr, te: rfit(tr, te, US3 + ENV_CMP),
    "A6_team_pass_rate":   lambda tr, te: rfit(tr, te, US3 + ENV_PASS),
    "A1+A6_vol+env":       lambda tr, te: rfit(tr, te, US3 + VOL_BASE + ENV_CMP),
}
M_us = eval_loso(us_models, "US3_base")
print_table(M_us, "US3_base", "PART 1: US3 (0-100 Score, NO prior/draft/Sleeper)")

# ===== PART 2: RF3 (≈ PPG Forecast, WITH prior + draft) =====
rf_models = {
    "RF3_base":            lambda tr, te: rfit(tr, te, RF3),
    "A1_raw_vol_no_thin":  lambda tr, te: rfit(tr, te, RF3 + VOL_BASE),
    "A1_raw_vol_with_thin":lambda tr, te: rfit(tr, te, RF3 + VOL_BASE + VOL_TH),
    "A1_raw_vol_cmp":      lambda tr, te: rfit(tr, te, RF3 + VOL_CMP),
    "A2_per_snap":         lambda tr, te: rfit(tr, te, RF3 + PER_SNAP),
    "A2_per_snap_thin":    lambda tr, te: rfit(tr, te, RF3 + PER_SNAP + PER_SNAP_TH),
    "A3a_sw4_replace":     lambda tr, te: rfit(tr, te, RF3_SW),
    "A3a_sw4_add":         lambda tr, te: rfit(tr, te, RF3 + SW4),
    "A3b_exit_flag":       lambda tr, te: rfit(tr, te, RF3 + EXIT_FLAG),
    "A3b_exit_zero_L1":    lambda tr, te: rfit(tr, te, RF3_EX_ZERO),
    "A3b_exit_half_L1":    lambda tr, te: rfit(tr, te, RF3_EX_HALF),
    "A4_trade_reset":      lambda tr, te: rfit(tr, te, RF3_TR),
    "A4_traded_flag":      lambda tr, te: rfit(tr, te, RF3 + ["traded"]),
    "A5_ridge+hgb_50_50":  lambda tr, te: 0.5 * rfit(tr, te, RF3) + 0.5 * hfit(tr, te, RF3),
    "A5_hgb_only":         lambda tr, te: hfit(tr, te, RF3),
    "A5_spline_ppr_snpp":  lambda tr, te: spline_rfit(tr, te, RF3, ["ppr_s", "ppr_4", "snpp_s", "tsh_s"]),
    "A5_spline_all_core":  lambda tr, te: spline_rfit(tr, te, RF3, ["ppr_s", "ppr_4", "snpp_s", "tsh_s", "rsh_s", "py0"]),
    "A6_team_env_full":    lambda tr, te: rfit(tr, te, RF3 + ENV_BASE),
    "A6_team_env_cmp":     lambda tr, te: rfit(tr, te, RF3 + ENV_CMP),
    "A6_team_pass_rate":   lambda tr, te: rfit(tr, te, RF3 + ENV_PASS),
    "A1+A6_vol+env":       lambda tr, te: rfit(tr, te, RF3 + VOL_BASE + ENV_CMP),
}
M_rf = eval_loso(rf_models, "RF3_base")
print_table(M_rf, "RF3_base", "PART 2: RF3 (≈ PPG Forecast, WITH prior + draft)")

# Also save D for follow-up ablation / shuffle
D.to_pickle(f"{DIR}/dev_enriched.pkl")
M_us.to_pickle(f"{DIR}/res_us3_dev.pkl")
M_rf.to_pickle(f"{DIR}/res_rf3_dev.pkl")
