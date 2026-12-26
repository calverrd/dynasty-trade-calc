#!/usr/bin/env python3
"""Step 2: Ablation + 10-seed placebo shuffle + nonlinearity diagnostic on 2013-2019 DEV ONLY.
2020-2025 holdout & 2026 veto are NOT loaded or touched!"""
import os, warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
D = pd.read_pickle(f"{DIR}/dev_enriched.pkl")

IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
RAW_F = [f"{c}_{h}" for c in IN for h in ("4", "s")]
PRI = ["py0", "py_t", "nopy", "nopy_t", "young", "young_t", "lp_y", "lp_yt", "lp_n", "lp_nt"]
TH = ["thin"] + [c + "_t" for c in RAW_F]
TR = ["snpp_d", "tsh_d", "rsh_d"]
L1 = ["snpp_1d", "tsh_1d", "rsh_1d"]

US3 = RAW_F + TH + TR + L1
RF3 = RAW_F + TH + PRI + TR + L1
ENV_FULL = ["tm_plays_4", "tm_plays_s", "tm_att_4", "tm_att_s", "tm_car_4", "tm_car_s", "tm_ppr_4", "tm_ppr_s"]
ENV_PPR = ["tm_ppr_4", "tm_ppr_s"]
ENV_VOL = ["tm_plays_4", "tm_plays_s", "tm_att_4", "tm_att_s", "tm_car_4", "tm_car_s"]
ENV_ATT_PPR = ["tm_att_4", "tm_att_s", "tm_ppr_4", "tm_ppr_s"]

def rfit(tr, te, cs, a=30.0):
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w)
    sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    return np.clip(Ridge(alpha=a).fit((X0 - mu) / sd, tr.nxt, sample_weight=w).predict((X1 - mu) / sd), 0, None)

def hfit(tr, te, cs, depth=4, leaf=150, l2=20.0, iters=200, lr=0.04, seed=1):
    return np.clip(HistGradientBoostingRegressor(
        max_depth=depth, learning_rate=lr, max_iter=iters, min_samples_leaf=leaf, l2_regularization=l2, random_state=seed
    ).fit(tr[cs], tr.nxt, sample_weight=tr.nf).predict(te[cs]), 0, None)

def hgb_resid(tr, te, cs, a=30.0, depth=3, leaf=200, l2=50.0, iters=150, lr=0.03):
    """Fit Ridge first, then gently fit HGB on Ridge residuals (much lower variance than raw HGB)."""
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w); sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    reg = Ridge(alpha=a).fit((X0 - mu) / sd, tr.nxt, sample_weight=w)
    p0 = reg.predict((X0 - mu) / sd); p1 = reg.predict((X1 - mu) / sd)
    res = tr.nxt.values - p0
    hr = HistGradientBoostingRegressor(
        max_depth=depth, learning_rate=lr, max_iter=iters, min_samples_leaf=leaf, l2_regularization=l2, random_state=1
    ).fit(tr[cs], res, sample_weight=w).predict(te[cs])
    return np.clip(p1 + hr, 0, None), np.clip(p1 + 0.5 * hr, 0, None)

def eval_suite(base_cols, label):
    preds = {}
    meta = []
    for S in range(2013, 2020):
        for p in ("RB", "WR", "TE"):
            tr = D[(D.season != S) & (D.position == p)]
            te = D[(D.season == S) & (D.position == p)]
            meta.append(te[["season", "position", "nf", "nxt", "player_id"]])
            rb = rfit(tr, te, base_cols)
            re_full = rfit(tr, te, base_cols + ENV_FULL)
            re_ppr = rfit(tr, te, base_cols + ENV_PPR)
            re_vol = rfit(tr, te, base_cols + ENV_VOL)
            re_ap = rfit(tr, te, base_cols + ENV_ATT_PPR)
            hb = hfit(tr, te, base_cols)
            hb_env = hfit(tr, te, base_cols + ENV_FULL)
            hr1, hr05 = hgb_resid(tr, te, base_cols)
            hre1, hre05 = hgb_resid(tr, te, base_cols + ENV_FULL)
            # Also try Ridge-only 0.7/0.3 with HGB (gentler blend)
            items = {
                "base": rb,
                "A6_env_full": re_full,
                "A6_tm_ppr_only": re_ppr,
                "A6_tm_vol_only": re_vol,
                "A6_tm_att+ppr": re_ap,
                "A5_R75_H25": 0.75 * rb + 0.25 * hb,
                "A5_R50_H50": 0.50 * rb + 0.50 * hb,
                "A5_resid_d3_100": hr1,
                "A5_resid_d3_50": hr05,
                "A5+A6_R75_H25": 0.75 * re_full + 0.25 * hb_env,
                "A5+A6_R50_H50": 0.50 * re_full + 0.50 * hb_env,
                "A5+A6_resid_d3_100": hre1,
                "A5+A6_resid_d3_50": hre05,
                "A5_ppr_R50_H50": 0.50 * re_ppr + 0.50 * hfit(tr, te, base_cols + ENV_PPR),
                "A5_ppr_resid_d3_50": hgb_resid(tr, te, base_cols + ENV_PPR)[1],
            }
            for k, v in items.items():
                preds.setdefault(k, []).append(v)
    M = pd.concat(meta, ignore_index=True)
    for k, v in preds.items():
        M[k] = np.concatenate(v)
    print(f"\n{'='*118}")
    print(f"{label} ABLATION (2013-2019 LOSO, n={len(M)}, onfield, nf>=1, Dec 25 2026)")
    print(f"{'='*118}")
    print(f"{'Model':22s} | {'POOL dMSE':>9s} {'w/7':>3s} {'dMAE':>7s} {'rk':>6s} | {'RB dMSE':>8s} {'w':>2s} | {'WR dMSE':>8s} {'w':>2s} | {'TE dMSE':>8s} {'w':>2s} | {'WR4-10b':>7s}")
    b = M["base"].values; w = M.nf.values; y = M.nxt.values; brk = spearmanr(b, y)[0]
    for k in preds:
        c = M[k].values
        dm = np.average((c - y)**2 - (b - y)**2, weights=w)
        da = np.average(np.abs(c - y) - np.abs(b - y), weights=w)
        rk = spearmanr(c, y)[0] - brk
        wp = sum(np.average((c[M.season==s]-y[M.season==s])**2-(b[M.season==s]-y[M.season==s])**2, weights=w[M.season==s])<0 for s in range(2013,2020))
        ps = []
        for p in ("RB", "WR", "TE"):
            mp = (M.position==p).values
            pm = np.average((c[mp]-y[mp])**2-(b[mp]-y[mp])**2, weights=w[mp])
            pw = sum(np.average((c[mp&(M.season==s)]-y[mp&(M.season==s)])**2-(b[mp&(M.season==s)]-y[mp&(M.season==s)])**2, weights=w[mp&(M.season==s)])<0 for s in range(2013,2020))
            ps.append(f"{pm:+8.3f} {pw:2d}")
        mwr4 = (M.position=="WR").values & (c>=4) & (c<=10)
        wb = np.average(c[mwr4]-y[mwr4], weights=w[mwr4])
        print(f"{k:22s} | {dm:+9.4f} {wp:3d} {da:+7.4f} {rk:+.4f} | {' | '.join(ps)} | {wb:+7.3f}")
    return M

M_us = eval_suite(US3, "US3")
M_rf = eval_suite(RF3, "RF3")

# === CHECK 2: Where does A5_resid_d3_100 fix RF3? Print calibration bands (RB/WR/TE) ===
print("\n=== CALIBRATION CHECK: RF3_base vs A5+A6_resid_d3_100 (2013-2019 LOSO, WR & RB bands) ===")
for pos in ("WR", "RB", "TE"):
    sub = M_rf[M_rf.position == pos].copy()
    sub["bin"] = pd.cut(sub["base"], [-1, 2, 4, 6, 8, 10, 12, 15, 40])
    print(f"\n  {pos} (grouped by RF3_base forecast band):")
    for bn, g in sub.groupby("bin", observed=False):
        if len(g) < 30: continue
        w = g.nf.values
        print(f"    {str(bn):>10s} n={len(g):4d} | base={np.average(g['base'],weights=w):5.2f} new={np.average(g['A5+A6_resid_d3_100'],weights=w):5.2f} did={np.average(g['nxt'],weights=w):5.2f} | dMSE={np.average((g['A5+A6_resid_d3_100']-g['nxt'])**2-(g['base']-g['nxt'])**2,weights=w):+.3f}")

# === CHECK 3: 10-Seed Within-Season Placebo Shuffle for A6_env_full (on team-week) ===
print("\n=== 10-SEED PLACEBO SHUFFLE: A6_env_full (team-week shuffled within season) ===")
for tag, cols, M_ref in [("US3", US3, M_us), ("RF3", RF3, M_rf)]:
    b = M_ref["base"].values; y = M_ref["nxt"].values; w = M_ref["nf"].values
    real_dm = np.average((M_ref["A6_env_full"].values - y)**2 - (b - y)**2, weights=w)
    shufs = []
    for seed in range(10):
        rng = np.random.default_rng(seed)
        Ds = D.copy()
        # Shuffle ENV_FULL across rows within each (season, position)
        for s in range(2013, 2020):
            for p in ("RB", "WR", "TE"):
                idx = Ds.index[(Ds.season == s) & (Ds.position == p)]
                perm = rng.permutation(len(idx))
                Ds.loc[idx, ENV_FULL] = Ds.iloc[idx[perm]][ENV_FULL].values
        sp = []
        for S in range(2013, 2020):
            for p in ("RB", "WR", "TE"):
                tr = Ds[(Ds.season != S) & (Ds.position == p)]
                te = Ds[(Ds.season == S) & (Ds.position == p)]
                sp.append(rfit(tr, te, cols + ENV_FULL))
        sc = np.concatenate(sp)
        shufs.append(np.average((sc - y)**2 - (b - y)**2, weights=w))
    print(f"  {tag} real={real_dm:+.4f} | shuffle min={min(shufs):+.4f} med={np.median(shufs):+.4f} max={max(shufs):+.4f} | <=real: {sum(x<=real_dm for x in shufs)}/10")

# === CHECK 4: Quick inspection of standardized Ridge coefficients for ENV_FULL on US3 & RF3 ===
print("\n=== STANDARDIZED RIDGE COEFFICIENTS FOR ENV_FULL (fit on 2013-2019) ===")
for tag, cols in [("US3", US3), ("RF3", RF3)]:
    print(f"  {tag}:")
    for p in ("RB", "WR", "TE"):
        tr = D[D.position == p]
        cs = cols + ENV_FULL
        X0 = tr[cs].values.astype(float); w = tr.nf.values
        mu = np.average(X0, axis=0, weights=w); sd = np.sqrt(np.average((X0 - mu)**2, axis=0, weights=w)) + 1e-9
        reg = Ridge(alpha=30.0).fit((X0 - mu)/sd, tr.nxt, sample_weight=w)
        coefs = {k: round(float(v), 3) for k, v in zip(ENV_FULL, reg.coef_[-len(ENV_FULL):])}
        print(f"    {p}: {coefs}")
