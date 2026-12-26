#!/usr/bin/env python3
"""Verify TE + ryd_adj (and + prog_te_10y) and WR lr+ed+prod_pos (tail-capped continuous score), yr <= 2023 ONLY."""
import os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
DP_PATH = "/home/antigravity/dec22_raw/draft_picks.csv"

def norm_col(s):
    if pd.isna(s): return ""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\bst\.?\b", "state", str(s).lower().strip()))

def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def fit_bin(tr, te, cols, thr, C=0.3):
    Xtr = tr[cols].copy().astype(float); Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    clf = LogisticRegression(C=C, max_iter=1000)
    clf.fit((Xtr - mu) / sd, (tr["best_two"].values >= thr - 1e-9).astype(int))
    return clf.predict_proba((Xte - mu) / sd)[:, 1]

def loco(df, cols, thr, C):
    p = np.zeros(len(df))
    for y in sorted(df.yr.unique()):
        m = (df.yr == y).values
        p[m] = fit_bin(df[~m], df[m], cols, thr, C)
    return p

def perm_test(df, base_cols, add_cols, thr, C, label, n_perm=100, seed=42):
    rng = np.random.default_rng(seed)
    y = (df.best_two.values >= thr - 1e-9).astype(int)
    pb = loco(df, base_cols, thr, C); lb = ll(y, pb)
    pf = loco(df, base_cols + add_cols, thr, C); lf = ll(y, pf)
    real_d = (lf - lb).mean()
    nulls = []
    for _ in range(n_perm):
        d = df.copy()
        for yr in d.yr.unique():
            idx = d.index[d.yr == yr].values
            perm = rng.permutation(idx)
            for c in add_cols:
                d.loc[idx, c] = df.loc[perm, c].values
        nulls.append((ll(y, loco(d, base_cols + add_cols, thr, C)) - lb).mean())
    nulls = np.array(nulls)
    beat = int((nulls <= real_d).sum())
    print(f"  {label:28s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {beat}/{n_perm} beat real (p={beat/n_perm:.2f})")

# --- TE ---
dp = pd.read_csv(DP_PATH)
dp = dp[(dp.season >= 1995) & (dp.season <= 2023) & dp.college.notna()].copy()
dp["ckey"] = dp.college.map(norm_col)
dp["dc"] = np.exp(-(dp.pick.astype(float) - 1.0) / 60.0)
by_ckey = {k: g for k, g in dp.groupby("ckey")}

te = pd.read_csv(os.path.join(DIR, "te_inputs.csv"))
te = te[(te.yr >= 2005) & (te.yr <= 2023) & te.best_two.notna()].copy()
te["lp"] = -np.log(te.pick.astype(float))
te["heavy"] = (pd.to_numeric(te.wt, errors="coerce") - 258.0).clip(lower=0.0)
te["ryd_adj_c"] = pd.to_numeric(te.ryd_adj, errors="coerce")
te["prog_te_10y"] = [
    np.log(0.1 + by_ckey[norm_col(c)].loc[(by_ckey[norm_col(c)].season >= y-10) & (by_ckey[norm_col(c)].season < y) & (by_ckey[norm_col(c)].position == "TE"), "dc"].sum())
    if norm_col(c) in by_ckey else np.nan
    for c, y in zip(te.college, te.yr.astype(int))
]
tA = te[te.yr >= 2011].copy().reset_index(drop=True)
tO = te[te.yr <= 2010].copy().reset_index(drop=True)
yTA = (tA.best_two.values >= 12 - 1e-9).astype(int)
yTO = (tO.best_two.values >= 12 - 1e-9).astype(int)
pb_tA = loco(tA, ["lp","heavy"], 12, 0.3)
pb_tO = fit_bin(tA, tO, ["lp","heavy"], 12, 0.3)

print("=== TE `ryd_adj` (JJ-style age+SOS adj rec yds / team pass att) & + `prog_te_10y` ===")
for nm, cols in [("TE + ryd_adj", ["lp","heavy","ryd_adj_c"]), ("TE + prog_te_10y", ["lp","heavy","prog_te_10y"]), ("TE + ryd_adj + prog_te_10y", ["lp","heavy","ryd_adj_c","prog_te_10y"])]:
    pA = loco(tA, cols, 12, 0.3); pO = fit_bin(tA, tO, cols, 12, 0.3)
    dl = ll(yTA, pA) - ll(yTA, pb_tA)
    yw = np.concatenate([(tA[tA.yr==y].best_two >= 12-1e-9).astype(int).values for y in range(2016, 2024)])
    pw = np.concatenate([fit_bin(tA[tA.yr<y], tA[tA.yr==y], cols, 12, 0.3) for y in range(2016, 2024)])
    pbw = np.concatenate([fit_bin(tA[tA.yr<y], tA[tA.yr==y], ["lp","heavy"], 12, 0.3) for y in range(2016, 2024)])
    print(f"  {nm:28s}: 11-23 dLL={dl.mean():+.4f} Brier={brier_score_loss(yTA,pA):.4f} AUC={roc_auc_score(yTA,pA):.3f} | no1={np.sort(dl)[1:].mean():+.4f} | WF={(ll(yw,pw)-ll(yw,pbw)).mean():+.4f} | 05-10={(ll(yTO,pO)-ll(yTO,pb_tO)).mean():+.4f} AUC05={roc_auc_score(yTO,pO):.3f}")
perm_test(tA, ["lp","heavy"], ["ryd_adj_c"], 12, 0.3, "TE + ryd_adj (100-perm)")
perm_test(tA, ["lp","heavy"], ["ryd_adj_c","prog_te_10y"], 12, 0.3, "TE + ryd_adj + prog_te_10y")

# --- WR production floor sensitivity ---
wr = pd.read_csv(os.path.join(DIR, "wr_inputs.csv"))
wr = wr[(wr.yr >= 2005) & (wr.yr <= 2023) & wr.best_two.notna()].copy()
wr["lr"] = -np.log(wr["rank"].astype(float) + 2.0)
wr["ed"] = wr["site_early_declare"].where(wr["site_early_declare"].notna(), wr["flag_early_declare"]).astype(float)
wr["eb"] = wr["site_breakout"].where(wr["site_breakout"].notna(), wr["flag_breakout"]).astype(float)
wr["prod"] = pd.to_numeric(wr["production"], errors="coerce")
wA = wr[wr.yr >= 2011].copy().reset_index(drop=True)
wO = wr[wr.yr <= 2010].copy().reset_index(drop=True)
yWA = (wA.best_two.values >= 14 - 1e-9).astype(int)
yWO = (wO.best_two.values >= 14 - 1e-9).astype(int)
pb_wA = loco(wA, ["lr","ed","eb"], 14, 0.2)
pb_wO = fit_bin(wA, wO, ["lr","ed","eb"], 14, 0.2)

print("\n=== WR `lr + ed + clip(prod, floor)` SENSITIVITY (vs LIVE `lr + ed + eb`) ===")
for fl in [-99.0, -2.0, -1.5, -1.25, -1.0, -0.75, -0.5]:
    wA["pc"] = wA["prod"].clip(lower=fl); wO["pc"] = wO["prod"].clip(lower=fl)
    pA = loco(wA, ["lr","ed","pc"], 14, 0.2); pO = fit_bin(wA, wO, ["lr","ed","pc"], 14, 0.2)
    dl = ll(yWA, pA) - ll(yWA, pb_wA)
    yw = np.concatenate([(wA[wA.yr==y].best_two >= 14-1e-9).astype(int).values for y in range(2016, 2024)])
    pw = np.concatenate([fit_bin(wA[wA.yr<y], wA[wA.yr==y], ["lr","ed","pc"], 14, 0.2) for y in range(2016, 2024)])
    pbw = np.concatenate([fit_bin(wA[wA.yr<y], wA[wA.yr==y], ["lr","ed","eb"], 14, 0.2) for y in range(2016, 2024)])
    lbl = "no clip" if fl < -50 else f"clip >= {fl:5.2f}"
    pct_clip = (wA["prod"] < fl).mean() * 100
    print(f"  {lbl:14s} ({pct_clip:4.1f}% clipped): 11-23 dLL={dl.mean():+.4f} AUC={roc_auc_score(yWA,pA):.3f} | WF={(ll(yw,pw)-ll(yw,pbw)).mean():+.4f} | 05-10={(ll(yWO,pO)-ll(yWO,pb_wO)).mean():+.4f} AUC05={roc_auc_score(yWO,pO):.3f}")

# Permutation check comparing prod clipped >= -1.0 vs binary eb on WR
wA["pc"] = wA["prod"].clip(lower=-1.0)
p_noeb = loco(wA, ["lr","ed"], 14, 0.2)
print(f"\n  WR `lr+ed+clip(prod,-1.0)` vs `lr+ed` (no breakout at all): dLL={(ll(yWA,loco(wA,['lr','ed','pc'],14,0.2))-ll(yWA,p_noeb)).mean():+.4f}")
print(f"  WR `lr+ed+eb` (live binary) vs `lr+ed` (no breakout at all): dLL={(ll(yWA,pb_wA)-ll(yWA,p_noeb)).mean():+.4f}")
perm_test(wA, ["lr","ed"], ["pc"], 14, 0.2, "WR pc(-1.0) over lr+ed")
