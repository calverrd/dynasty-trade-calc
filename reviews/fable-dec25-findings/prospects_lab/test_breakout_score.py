#!/usr/bin/env python3
"""Test continuous Breakout Score formulas for WR (and RB/TE) strictly on yr <= 2023!
Compares:
  1. LIVE_WR (lr + ed + eb) vs DC_ONLY (lp)
  2. site_breakout_score (existing continuous score on site)
  3. production (wr_inputs.csv: max(log(PPR/team_pass_att + 0.035) + SOS*(sos-4) - 0.35*clock))
  4. Continuous breakout_age transforms (hinge, linear, exp decay, capped)
  5. Low-df blends of production + binary eb / site_breakout_score
  6. RB & TE continuous breakout-age / production score replacements
"""
import os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score, brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))

def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def boot_ci(dl, yrs, seed=42, B=1000):
    rng = np.random.default_rng(seed)
    uy = np.unique(yrs)
    idx = [np.where(yrs == y)[0] for y in uy]
    stats = np.empty(B)
    for b in range(B):
        pick = rng.integers(0, len(uy), size=len(uy))
        stats[b] = dl[np.concatenate([idx[j] for j in pick])].mean()
    return np.percentile(stats, [5, 95])

def fit_bin(tr, te, cols, thr, C=0.2):
    Xtr = tr[cols].copy().astype(float); Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    clf = LogisticRegression(C=C, max_iter=1000)
    clf.fit((Xtr - mu) / sd, (tr["best_two"].values >= thr - 1e-9).astype(int))
    return clf.predict_proba((Xte - mu) / sd)[:, 1]

def fit_rb_cont(tr, te, cols, thr=14, alpha=5.0):
    from scipy.stats import norm
    Xtr = tr[cols].copy().astype(float); Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    Ztr = ((Xtr - mu) / sd).values; Zte = ((Xte - mu) / sd).values
    y = tr["best_two"].values.astype(float)
    pos = y > 0
    clf = LogisticRegression(C=1.0, max_iter=1000).fit(Ztr, pos.astype(int))
    p_act = clf.predict_proba(Zte)[:, 1]
    reg = Ridge(alpha=alpha).fit(Ztr[pos], y[pos])
    pred = reg.predict(Zte)
    sig = max(np.std(y[pos] - reg.predict(Ztr[pos]), ddof=1), 1.0)
    return p_act * (1.0 - norm.cdf((thr - pred) / sig))

def z_yr(df, col):
    s = pd.to_numeric(df[col], errors="coerce")
    return s.groupby(df["yr"]).transform(lambda g: (g - g.mean()) / (g.std() if g.std() > 1e-9 else 1.0))

def eval_block(title, df, thr, dc_fn, live_fn, cands):
    A = df[df.yr >= 2011].copy().reset_index(drop=True)
    O = df[df.yr <= 2010].copy().reset_index(drop=True)
    yA = (A.best_two.values >= thr - 1e-9).astype(int)
    yO = (O.best_two.values >= thr - 1e-9).astype(int)
    K_A, K_O = int(yA.sum()), int(yO.sum())
    m1, m2 = (A.yr <= 2017).values, (A.yr >= 2018).values

    def run_loco(fn):
        p = np.zeros(len(A))
        for y in sorted(A.yr.unique()):
            m = (A.yr == y).values
            p[m] = fn(A[~m], A[m])
        return p

    def run_wf(fn):
        ys, ps = [], []
        for y in range(2016, 2024):
            tr, te = A[A.yr < y], A[A.yr == y]
            ys.append((te.best_two.values >= thr - 1e-9).astype(int))
            ps.append(fn(tr, te))
        return np.concatenate(ys), np.concatenate(ps)

    p_dc = run_loco(dc_fn); l_dc = ll(yA, p_dc)
    p_lv = run_loco(live_fn); l_lv = ll(yA, p_lv)
    yw, p_lw = run_wf(live_fn); l_lw = ll(yw, p_lw)
    _, p_dw = run_wf(dc_fn)
    pO_dc = dc_fn(A, O); lO_dc = ll(yO, pO_dc)
    pO_lv = live_fn(A, O); lO_lv = ll(yO, pO_lv)

    print(f"\n{'='*134}")
    print(f"{title} | 11-23 n={len(A)} ({K_A} hits) | 05-10 n={len(O)} ({K_O} hits)")
    print(f"  DC_ONLY: 11-23 LL={l_dc.mean():.4f} AUC={roc_auc_score(yA,p_dc):.3f} T{K_A}={int(yA[np.argsort(-p_dc)[:K_A]].sum())} | WF={ll(yw,p_dw).mean():.4f} | 05-10 LL={lO_dc.mean():.4f} AUC={roc_auc_score(yO,pO_dc):.3f}")
    print(f"  LIVE:    11-23 LL={l_lv.mean():.4f} (vs DC {(l_lv-l_dc).mean():+.4f}) Brier={brier_score_loss(yA,p_lv):.4f} AUC={roc_auc_score(yA,p_lv):.3f} T{K_A}={int(yA[np.argsort(-p_lv)[:K_A]].sum())} | WF={l_lw.mean():.4f} | 05-10 LL={lO_lv.mean():.4f} AUC={roc_auc_score(yO,pO_lv):.3f}")
    print(f"{'='*134}")
    print(f"  {'Candidate':28s} | {'vs LIVE':>7s} {'vs DC':>7s} {'[90% CI vs LV]':>17s} {'w/13':>4s} {'11-17':>7s} {'18-23':>7s} {'no1':>7s} {'AUC':>5s} {'TK':>3s} | {'WF dLV':>7s} | {'05-10 dLV':>9s} {'AUC05':>5s}")

    for nm, fn in cands:
        p = run_loco(fn); l = ll(yA, p)
        dl, dd = l - l_lv, l - l_dc
        ci = boot_ci(dl, A.yr.values)
        w13 = sum(dl[(A.yr == y).values].mean() < 0 for y in sorted(A.yr.unique()))
        no1 = np.sort(dl)[1:].mean()
        _, pw = run_wf(fn)
        wf_d = (ll(yw, pw) - l_lw).mean()
        pO = fn(A, O); lO = ll(yO, pO)
        dO = (lO - lO_lv).mean()
        tk = int(yA[np.argsort(-p)[:K_A]].sum())
        mk = " ★" if (dl.mean() < -0.002 and no1 < 0 and wf_d < 0 and dO < 0) else (" ◆" if (dl.mean() < -0.003 and no1 < 0 and wf_d < 0 and dl[m1].mean() < 0 and dl[m2].mean() < 0) else "")
        print(f"  {nm:28s} | {dl.mean():+7.4f} {dd.mean():+7.4f} [{ci[0]:+7.4f},{ci[1]:+7.4f}] {w13:4d} {dl[m1].mean():+7.4f} {dl[m2].mean():+7.4f} {no1:+7.4f} {roc_auc_score(yA,p):.3f} {tk:3d} | {wf_d:+7.4f} | {dO:+9.4f} {roc_auc_score(yO,pO):.3f}{mk}")

# ==================== WR ====================
wr = pd.read_csv(os.path.join(DIR, "wr_inputs.csv"))
wr = wr[(wr.yr >= 2005) & (wr.yr <= 2023) & wr.best_two.notna()].copy()
wr["lr"] = -np.log(wr["rank"].astype(float) + 2.0)
wr["lp"] = -np.log(wr["pick"].astype(float))
wr["ed"] = wr["site_early_declare"].where(wr["site_early_declare"].notna(), wr["flag_early_declare"]).astype(float)
wr["eb"] = wr["site_breakout"].where(wr["site_breakout"].notna(), wr["flag_breakout"]).astype(float)
wr["prod"] = pd.to_numeric(wr["production"], errors="coerce")
wr["prod_z"] = z_yr(wr, "prod")
wr["bsp"] = pd.to_numeric(wr["site_breakout_score"], errors="coerce")
wr["bsp_log"] = np.log1p(wr["bsp"].clip(lower=0))
wr["boa"] = pd.to_numeric(wr["breakout_age"], errors="coerce")
# Smooth breakout age curves (higher = younger breakout)
wr["boa_lin"] = (24.0 - wr["boa"].clip(17.5, 24.0))
wr["boa_exp"] = np.exp(-0.5 * (wr["boa"].clip(17.5, 24.0) - 18.0))
wr["boa_hinge"] = (21.5 - wr["boa"]).clip(lower=0.0, upper=4.0)
wr["prod_pos"] = wr["prod"].clip(lower=-1.0)
wr["prod_plus_eb"] = wr["prod"].fillna(wr["prod"].median())  # test in 3-col / 4-col

# Merge predraft_dataset.csv for best_ypta, best_yard_share, final_ypta
pda = pd.read_csv(os.path.join(DIR, "predraft_dataset.csv"))
pda = pda[(pda.pos == "WR") & (pda.yr >= 2005) & (pda.yr <= 2023)].copy()
def nk(s): return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(s).lower().strip()))
wr["nk"] = wr["name"].map(nk); pda["nk"] = pda["name"].map(nk)
wr = wr.merge(pda[["yr","nk","best_ypta","final_ypta","best_yard_share","final_yard_share"]].drop_duplicates(["yr","nk"]), on=["yr","nk"], how="left")
# Smooth breakout age * best YPTA (JJ-style concept proxy from existing cols)
wr["bypta"] = pd.to_numeric(wr["best_ypta"], errors="coerce")
wr["bys"] = pd.to_numeric(wr["best_yard_share"], errors="coerce")
wr["jj_boa_ypta"] = np.log1p(wr["bypta"].clip(lower=0)) * wr["boa_exp"].fillna(wr["boa_exp"].median())
wr["jj_boa_ys"] = wr["bys"] * wr["boa_exp"].fillna(wr["boa_exp"].median())
wr["jj_age_ypta"] = np.log1p(wr["bypta"].clip(lower=0)) - 0.35 * (pd.to_numeric(wr["age"], errors="coerce") - 21.0)
wr["jj_age_ypta_lin"] = wr["bypta"] - 0.35 * (pd.to_numeric(wr["age"], errors="coerce") - 21.0)

wr_cands = [
    ("lr + ed (no eb)",          lambda tr, te: fit_bin(tr, te, ["lr","ed"], 14, 0.2)),
    ("lr + ed + bsp (replace)",  lambda tr, te: fit_bin(tr, te, ["lr","ed","bsp"], 14, 0.2)),
    ("lr + ed + bsp_log",        lambda tr, te: fit_bin(tr, te, ["lr","ed","bsp_log"], 14, 0.2)),
    ("lr + ed + eb + bsp",       lambda tr, te: fit_bin(tr, te, ["lr","ed","eb","bsp"], 14, 0.2)),
    ("lr + ed + prod (replace)", lambda tr, te: fit_bin(tr, te, ["lr","ed","prod"], 14, 0.2)),
    ("lr + ed + prod_z",         lambda tr, te: fit_bin(tr, te, ["lr","ed","prod_z"], 14, 0.2)),
    ("lr + ed + prod_pos",       lambda tr, te: fit_bin(tr, te, ["lr","ed","prod_pos"], 14, 0.2)),
    ("lr + ed + eb + prod",      lambda tr, te: fit_bin(tr, te, ["lr","ed","eb","prod"], 14, 0.2)),
    ("lr + prod (no ed/eb)",     lambda tr, te: fit_bin(tr, te, ["lr","prod"], 14, 0.2)),
    ("lr + bsp + prod",          lambda tr, te: fit_bin(tr, te, ["lr","bsp","prod"], 14, 0.2)),
    ("lr + ed + boa_lin",        lambda tr, te: fit_bin(tr, te, ["lr","ed","boa_lin"], 14, 0.2)),
    ("lr + ed + boa_exp",        lambda tr, te: fit_bin(tr, te, ["lr","ed","boa_exp"], 14, 0.2)),
    ("lr + ed + boa_hinge",      lambda tr, te: fit_bin(tr, te, ["lr","ed","boa_hinge"], 14, 0.2)),
    ("lr + ed + jj_boa_ypta",    lambda tr, te: fit_bin(tr, te, ["lr","ed","jj_boa_ypta"], 14, 0.2)),
    ("lr + ed + jj_boa_ys",      lambda tr, te: fit_bin(tr, te, ["lr","ed","jj_boa_ys"], 14, 0.2)),
    ("lr + ed + jj_age_ypta",    lambda tr, te: fit_bin(tr, te, ["lr","ed","jj_age_ypta"], 14, 0.2)),
    ("lr + ed + jj_age_ypta_lin",lambda tr, te: fit_bin(tr, te, ["lr","ed","jj_age_ypta_lin"], 14, 0.2)),
    ("lp + ed + prod (pick)",    lambda tr, te: fit_bin(tr, te, ["lp","ed","prod"], 14, 0.2)),
    ("lp + ed + boa_exp (pick)", lambda tr, te: fit_bin(tr, te, ["lp","ed","boa_exp"], 14, 0.2)),
    ("lp + ed + jj_boa_ypta",    lambda tr, te: fit_bin(tr, te, ["lp","ed","jj_boa_ypta"], 14, 0.2)),
]
eval_block("WR BREAKOUT SCORE CHECK (14+ PPG)", wr, 14,
           lambda tr, te: fit_bin(tr, te, ["lp"], 14, 0.2),
           lambda tr, te: fit_bin(tr, te, ["lr","ed","eb"], 14, 0.2),
           wr_cands)

# Check if site_breakout_score IS actually just percentile rank of breakout_age or prod!
wA = wr[wr.yr >= 2011].copy()
print("\n=== WHAT IS wr_inputs.csv `production` vs `site_breakout_score`? ===")
print(wA[["best_two","prod","bsp","boa","eb","ed","lr"]].corr().round(3).to_string())

# Also check WR C=0.2 vs 0.5 vs 1.0 for prod replacement!
print("\n=== WR `lr + ed + prod` REGULARIZATION SWEEP (C=0.05..2.0) ===")
for cval in [0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0]:
    p_lv = np.zeros(len(wA))
    p_pr = np.zeros(len(wA))
    for y in sorted(wA.yr.unique()):
        m = (wA.yr == y).values
        p_lv[m] = fit_bin(wA[~m], wA[m], ["lr","ed","eb"], 14, 0.2)
        p_pr[m] = fit_bin(wA[~m], wA[m], ["lr","ed","prod"], 14, cval)
    yA = (wA.best_two.values >= 14 - 1e-9).astype(int)
    wO = wr[wr.yr <= 2010].copy(); yO = (wO.best_two.values >= 14 - 1e-9).astype(int)
    pO_lv = fit_bin(wA, wO, ["lr","ed","eb"], 14, 0.2)
    pO_pr = fit_bin(wA, wO, ["lr","ed","prod"], 14, cval)
    print(f"  C={cval:4.2f}: 11-23 dLL={(ll(yA,p_pr)-ll(yA,p_lv)).mean():+.4f} AUC={roc_auc_score(yA,p_pr):.3f} | 05-10 dLL={(ll(yO,pO_pr)-ll(yO,pO_lv)).mean():+.4f} AUC={roc_auc_score(yO,pO_pr):.3f}")

# Check RB continuous breakout-age / production scores (using age-adjusted pts_adj / wyd_adj / rec_adj)
rb = pd.read_csv(os.path.join(DIR, "rb_inputs.csv"))
rb = rb[(rb.yr >= 2005) & (rb.yr <= 2023) & rb.best_two.notna()].copy()
rb["lp"] = -np.log(rb["pick"].astype(float))
rb["rs"] = rb["site_rs"].where(rb["site_rs"].notna() | (rb["yr"] >= 2011), rb["rs6"]).astype(float)
rb["nf_d3"] = rb["no_forty"].fillna(0.3) * (rb["pick"] > 105).astype(float)
rb["boa"] = pd.to_numeric(rb["breakout_age"], errors="coerce")
rb["boa_exp"] = np.exp(-0.5 * (rb["boa"].clip(17.5, 24.0) - 18.0))
for c in ["rec_adj","ryd_adj","yds_adj","wyd_adj","pts_adj","wyd_car","td_pg"]:
    rb[c+"_c"] = pd.to_numeric(rb[c], errors="coerce")
rb["jj_rb_wyd"] = rb["wyd_adj_c"] * rb["boa_exp"].fillna(rb["boa_exp"].median())
rb["jj_rb_ryd"] = rb["ryd_adj_c"] * rb["boa_exp"].fillna(rb["boa_exp"].median())
rb["jj_rb_pts"] = rb["pts_adj_c"] * rb["boa_exp"].fillna(rb["boa_exp"].median())

rb_base = ["lp","rs","nf_d3"]
rb_cands = [
    ("RB + boa_exp",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["boa_exp"], 14, 5.0)),
    ("RB + pts_adj",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["pts_adj_c"], 14, 5.0)),
    ("RB + wyd_adj",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_adj_c"], 14, 5.0)),
    ("RB + wyd_car",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c"], 14, 5.0)),
    ("RB + ryd_adj",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["ryd_adj_c"], 14, 5.0)),
    ("RB + jj_rb_wyd",           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["jj_rb_wyd"], 14, 5.0)),
    ("RB + jj_rb_ryd",           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["jj_rb_ryd"], 14, 5.0)),
    ("RB + jj_rb_pts",           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["jj_rb_pts"], 14, 5.0)),
    ("RB replace rs->pts_adj",   lambda tr, te: fit_rb_cont(tr, te, ["lp","pts_adj_c","nf_d3"], 14, 5.0)),
    ("RB replace rs->wyd_car",   lambda tr, te: fit_rb_cont(tr, te, ["lp","wyd_car_c","nf_d3"], 14, 5.0)),
]
eval_block("RB BREAKOUT SCORE CHECK (14+ PPG)", rb, 14,
           lambda tr, te: fit_rb_cont(tr, te, ["lp"], 14, 5.0),
           lambda tr, te: fit_rb_cont(tr, te, rb_base, 14, 5.0),
           rb_cands)

# Check TE continuous breakout-age / production scores
te = pd.read_csv(os.path.join(DIR, "te_inputs.csv"))
te = te[(te.yr >= 2005) & (te.yr <= 2023) & te.best_two.notna()].copy()
te["lp"] = -np.log(te["pick"].astype(float))
te["heavy"] = (pd.to_numeric(te["wt"], errors="coerce") - 258.0).clip(lower=0.0)
te["boa"] = pd.to_numeric(te["breakout_age"], errors="coerce")
te["boa_exp"] = np.exp(-0.5 * (te["boa"].clip(17.5, 24.0) - 18.0))
for c in ["ryd_adj","pts_adj","ryd_car"]:
    te[c+"_c"] = pd.to_numeric(te[c], errors="coerce")
te["jj_te_ryd"] = te["ryd_adj_c"] * te["boa_exp"].fillna(te["boa_exp"].median())
te["jj_te_pts"] = te["pts_adj_c"] * te["boa_exp"].fillna(te["boa_exp"].median())

te_base = ["lp","heavy"]
te_cands = [
    ("TE + boa_exp",             lambda tr, te_: fit_bin(tr, te_, te_base + ["boa_exp"], 12, 0.3)),
    ("TE + ryd_adj",             lambda tr, te_: fit_bin(tr, te_, te_base + ["ryd_adj_c"], 12, 0.3)),
    ("TE + pts_adj",             lambda tr, te_: fit_bin(tr, te_, te_base + ["pts_adj_c"], 12, 0.3)),
    ("TE + ryd_car",             lambda tr, te_: fit_bin(tr, te_, te_base + ["ryd_car_c"], 12, 0.3)),
    ("TE + jj_te_ryd",           lambda tr, te_: fit_bin(tr, te_, te_base + ["jj_te_ryd"], 12, 0.3)),
    ("TE + jj_te_pts",           lambda tr, te_: fit_bin(tr, te_, te_base + ["jj_te_pts"], 12, 0.3)),
]
eval_block("TE BREAKOUT SCORE CHECK (12+ PPG)", te, 12,
           lambda tr, te_: fit_bin(tr, te_, ["lp"], 12, 0.3),
           lambda tr, te_: fit_bin(tr, te_, te_base, 12, 0.3),
           te_cands)
