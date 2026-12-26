#!/usr/bin/env python3
"""Prospects 2.0 (live_on_b2s) — multi-position outside-model feature & architecture backtest.
STRICTLY yr <= 2023! 2024-2026 outcomes are NEVER loaded or read.
Evaluates:
  1) 2011-2023 LOCO (class held out) + 90% class-bootstrap CI + multi-mark avg + AUC + Rd1-3 AUC + Top-K hits + Drop-Best-1
  2) 2016-2023 Walk-Forward (train 2011..yr-1, test yr)
  3) 2005-2010 Cross-Era (train 2011-2023, test 2005-2010)
"""
import os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
COMB_PATH = "/home/antigravity/dec22_raw/combine.csv"

def norm(s):
    s = str(s).lower().strip()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)

def parse_ht(h):
    if pd.isna(h): return np.nan
    s = str(h).strip()
    m = re.match(r"^(\d+)-(\d+)$", s)
    if m: return int(m.group(1)) * 12 + int(m.group(2))
    try: return float(s)
    except Exception: return np.nan

# 1. Load combine.csv (2000-2023 only)
comb = pd.read_csv(COMB_PATH)
comb = comb[comb.season <= 2023].copy()
comb["ht_in"] = comb.ht.map(parse_ht)
comb["wt_c"] = pd.to_numeric(comb.wt, errors="coerce")
comb["forty_c"] = pd.to_numeric(comb.forty, errors="coerce")
comb["vert_c"] = pd.to_numeric(comb.vertical, errors="coerce")
comb["broad_c"] = pd.to_numeric(comb.broad_jump, errors="coerce")
comb["cone_c"] = pd.to_numeric(comb.cone, errors="coerce")
comb["shut_c"] = pd.to_numeric(comb.shuttle, errors="coerce")
comb["bench_c"] = pd.to_numeric(comb.bench, errors="coerce")
comb["nkey"] = comb.player_name.map(norm) + "|" + comb.season.astype(int).astype(str) + "|" + comb.pos.astype(str).str.upper()
COMB_COLS = ["ht_in", "wt_c", "forty_c", "vert_c", "broad_c", "cone_c", "shut_c", "bench_c"]

# Load predraft_dataset.csv (yr <= 2023)
ds = pd.read_csv(f"{DIR}/predraft_dataset.csv")
ds = ds[ds.yr <= 2023].copy()
ds["nkey"] = ds.name.map(norm) + "|" + ds.yr.astype(int).astype(str) + "|" + ds.pos.astype(str).str.upper()
DS_EXTRA = ["teammate_dc", "best_ypta", "final_ypta", "best_yds_per_team_play", "best_target_share",
            "best_yard_share", "final_yard_share", "best_rec_share", "best_scrim_pg", "draft_age",
            "speed_score", "bmi", "hass", "early_declare", "breakout_age"]
ds_by_key = ds.drop_duplicates("nkey").set_index("nkey")[[c for c in DS_EXTRA if c in ds.columns]]

def attach_external(df, pos):
    df = df[df.yr <= 2023].copy().reset_index(drop=True)
    # Match combine by pfr_id first, then name|yr|pos
    cp = comb[comb.pfr_id.notna()].drop_duplicates("pfr_id").set_index("pfr_id")[COMB_COLS]
    cn = comb[comb.pos.str.upper().isin([pos, "FB" if pos == "RB" else pos])].drop_duplicates("nkey").set_index("nkey")[COMB_COLS]
    df["nkey"] = df.name.map(norm) + "|" + df.yr.astype(int).astype(str) + "|" + pos
    for c in COMB_COLS:
        v_pfr = df["pfr"].map(cp[c]) if "pfr" in df.columns else pd.Series(np.nan, index=df.index)
        v_nm = df["nkey"].map(cn[c])
        df[c] = v_pfr.where(v_pfr.notna(), v_nm)
    # Also attach predraft_dataset extras
    for c in DS_EXTRA:
        if c in ds_by_key.columns:
            df[f"ds_{c}"] = df["nkey"].map(ds_by_key[c])
    # Fallback ht/wt/forty from df itself if present
    for sc, cc in [("wt", "wt_c"), ("forty", "forty_c"), ("ht", "ht_in")]:
        if sc in df.columns:
            vals = pd.to_numeric(df[sc], errors="coerce")
            if sc == "ht":
                vals = df[sc].map(parse_ht)
            df[cc] = df[cc].where(df[cc].notna(), vals)
    # Derived combine raw metrics (unstandardized; z-scored strictly inside each fold!)
    df["comb_speed_wt"] = np.where((df.wt_c > 0) & (df.forty_c > 0), df.wt_c * 200.0 / (df.forty_c ** 4), np.nan)
    df["comb_bmi"] = np.where((df.wt_c > 0) & (df.ht_in > 0), df.wt_c * 703.0 / (df.ht_in ** 2), np.nan)
    df["comb_burst_raw"] = np.nan  # computed per-fold from z(vert), z(broad)
    df["comb_agil_raw"] = np.nan
    df["comb_has_jump"] = (df.vert_c.notna() | df.broad_c.notna()).astype(float)
    df["comb_has_agil"] = (df.cone_c.notna() | df.shut_c.notna()).astype(float)
    return df

def add_fold_combine_composites(tr, te, cols):
    """Build position-standardized burst, agility, ras_proxy, wt_x_burst strictly from tr stats (zero leakage!)."""
    need = {"burst", "agility", "ras_proxy", "wt_x_burst", "speed_wt", "wt_c_z"} & set(cols)
    if not need:
        return tr, te
    traits = [("ht_in", 1), ("wt_c", 1), ("forty_c", -1), ("vert_c", 1), ("broad_c", 1), ("cone_c", -1), ("shut_c", -1), ("bench_c", 1)]
    st = {}
    for tc, sgn in traits:
        vals = tr[tc].values.astype(float)
        st[tc] = (np.nanmean(vals), np.nanstd(vals) + 1e-9, sgn)
    def build_df(df):
        out = {}
        z = {}
        for tc, (mu, sd, sgn) in st.items():
            z[tc] = sgn * (df[tc].values.astype(float) - mu) / sd
        b_mat = np.column_stack([z["vert_c"], z["broad_c"]])
        out["burst"] = np.nanmean(b_mat, axis=1)
        a_mat = np.column_stack([z["cone_c"], z["shut_c"]])
        out["agility"] = np.nanmean(a_mat, axis=1)
        r_mat = np.column_stack([z[tc] for tc, _ in traits])
        out["ras_proxy"] = np.nanmean(r_mat, axis=1)
        # wt_x_burst: interaction of size (wt z) and explosion (burst)
        out["wt_x_burst"] = z["wt_c"] + out["burst"]  # additive big-and-explosive score (more stable than product)
        out["speed_wt"] = df["comb_speed_wt"].values.astype(float)
        out["wt_c_z"] = z["wt_c"]
        res = df.copy()
        for k, v in out.items():
            if k in cols:
                res[k] = v
        return res
    return build_df(tr), build_df(te)

# Print combine coverage
print("=== DATA & COMBINE COVERAGE (yr <= 2023, Dec 25 2026) ===")
DATA = {}
for pos in ["WR", "RB", "TE", "QB"]:
    d = attach_external(pd.read_csv(f"{DIR}/{pos.lower()}_inputs.csv"), pos)
    d11 = d[d.yr.between(2011, 2023)]
    d05 = d[d.yr.between(2005, 2010)]
    cov = lambda sub, c: f"{100*sub[c].notna().mean():.0f}%"
    print(f"  {pos}: 11-23 n={len(d11):3d} (forty {cov(d11,'forty_c')}, vert {cov(d11,'vert_c')}, broad {cov(d11,'broad_c')}, cone {cov(d11,'cone_c')}, shut {cov(d11,'shut_c')}) | 05-10 n={len(d05):3d} (vert {cov(d05,'vert_c')}, broad {cov(d05,'broad_c')}, cone {cov(d05,'cone_c')})")
    DATA[pos] = d

# Shared scaling/modeling helpers (exact live rbte_model.py zfit/zapp/calibrated)
def zfit(X):
    med = np.nanmedian(X, 0)
    med = np.where(np.isfinite(med), med, 0.0)
    Xf = np.where(np.isnan(X), med, X)
    mu, sd = Xf.mean(0), Xf.std(0) + 1e-9
    return med, mu, sd

def zapp(X, s):
    med, mu, sd = s
    return (np.where(np.isnan(X), med, X) - mu) / sd

def get_matrix(tr, te, cols):
    tr2, te2 = add_fold_combine_composites(tr, te, cols)
    # Build any dynamic derived cols
    X = np.column_stack([tr2[c].values.astype(float) for c in cols])
    Y = np.column_stack([te2[c].values.astype(float) for c in cols])
    return X, Y

def fit_binary(tr, te, cols, marks, C=0.2, te_mask_ms_le12=False):
    X, Y = get_matrix(tr, te, cols)
    b = tr["best_two"].values.astype(float)
    P = []
    for k in marks:
        y = (b >= k - 1e-9).astype(int)
        if y.sum() < 2:
            P.append(np.full(len(te), max(y.sum(), 0.5) / (len(y) + 1)))
            continue
        if te_mask_ms_le12 and k <= 12 and "ms_cap" in cols:
            c_idx = [i for i, cn in enumerate(cols) if cn != "ms_cap"]
        else:
            c_idx = list(range(len(cols)))
        s = zfit(X[:, c_idx])
        lr = LogisticRegression(C=C, max_iter=2000).fit(zapp(X[:, c_idx], s), y)
        P.append(lr.predict_proba(zapp(Y[:, c_idx], s))[:, 1])
    return np.minimum.accumulate(np.column_stack(P), 1)

def fit_cont_b2s(tr, te, cols, marks, alpha=5.0, C_cal=1.0):
    """Exact rbte_model.py calibrated() architecture: Ridge on log1p(B2S) -> inner LOCO -> 1D logistic calibration."""
    X, Y = get_matrix(tr, te, cols)
    b = tr["best_two"].values.astype(float)
    t = np.log1p(np.maximum(b, 0.0))
    yrs = tr["yr"].values
    inner = np.full(len(tr), np.nan)
    for y2 in np.unique(yrs):
        m_te = yrs == y2
        m_tr = ~m_te
        s = zfit(X[m_tr])
        rg = Ridge(alpha=alpha).fit(zapp(X[m_tr], s), t[m_tr])
        inner[m_te] = rg.predict(zapp(X[m_te], s))
    s_full = zfit(X)
    rg_full = Ridge(alpha=alpha).fit(zapp(X, s_full), t)
    st = rg_full.predict(zapp(Y, s_full))
    P = []
    for k in marks:
        y = (b >= k - 1e-9).astype(int)
        if y.sum() < 2:
            P.append(np.full(len(te), max(y.sum(), 0.5) / (len(y) + 1)))
            continue
        lr = LogisticRegression(C=C_cal, max_iter=1000).fit(inner.reshape(-1, 1), y)
        P.append(lr.predict_proba(st.reshape(-1, 1))[:, 1])
    return np.minimum.accumulate(np.column_stack(P), 1)

def ll_vec(y, p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def class_boot_ci(d, yrs, nboot=3000, seed=42):
    rng = np.random.default_rng(seed)
    u = np.unique(yrs)
    sums = np.array([d[yrs == c].sum() for c in u])
    cnts = np.array([(yrs == c).sum() for c in u])
    ix = rng.integers(0, len(u), (nboot, len(u)))
    b = sums[ix].sum(1) / cnts[ix].sum(1)
    return np.percentile(b, [5, 95])

# Prepare exact position-specific derived features matching live_on_b2s.py
def prep_features(pos, d):
    d = d.copy()
    d["lp"] = np.log(d["pick"])
    d["sq"] = np.sqrt(d["pick"])
    d["invp"] = d["pick"] ** (-0.4)  # Fitzgerald-Spielberger-style draft value curve
    d["lr"] = np.log(d["rank"].fillna(d.groupby("yr").pick.rank(method="min")) + 2.0)
    # 2-way / 3-way draft score (computed statelessly from pick/rank scaling; note exact z done inside fold via raw cols)
    if pos == "WR":
        d["ed"] = d["site_early_declare"].where(d["site_early_declare"].notna(), d["flag_early_declare"]).astype(float)
        d["eb"] = d["site_breakout"].where(d["site_breakout"].notna(), d["flag_breakout"]).astype(float)
        d["boa_cont"] = d["breakout_age"].fillna(22.5).clip(18.0, 22.5)
        d["boa_inv"] = 22.5 - d["boa_cont"]  # higher = earlier breakout
        d["prod"] = pd.to_numeric(d["production"], errors="coerce")
        d["ypta_best"] = d["ds_best_ypta"]
        d["ypta_fin"] = d["ds_final_ypta"]
        d["ypta_age"] = d["ds_best_ypta"] * np.clip(24.0 - d["ds_draft_age"].fillna(22.0), 0.5, 5.0)
        d["ys_best"] = d["ds_best_yard_share"]
        d["ys_fin"] = d["ds_final_yard_share"]
        d["tm_dc"] = d["ds_teammate_dc"].fillna(0.0)
        d["ys_plus_tm"] = d["ys_best"].fillna(0.25) + 0.12 * d["tm_dc"]
        d["dc_x_eb"] = d["lp"] * d["eb"].fillna(0.5)
        d["dc_x_boa"] = d["lp"] * d["boa_inv"]
        d["age"] = d["age"].fillna(d["ds_draft_age"])
    elif pos == "RB":
        d["rs"] = d["site_rs"].where(d["site_rs"].notna() | (d["yr"] >= 2011), d["rs6"]).astype(float)
        d["nf_d3"] = d["no_forty"].fillna(0.3) * (d["pick"] > 105).astype(float)
        d["rec_adj_c"] = pd.to_numeric(d["rec_adj"], errors="coerce")
        d["wyd_adj_c"] = pd.to_numeric(d["wyd_adj"], errors="coerce")
        d["yds_adj_c"] = pd.to_numeric(d["yds_adj"], errors="coerce")
        d["rec_pg_c"] = pd.to_numeric(d["rec_pg"], errors="coerce")
        d["yptp_ds"] = d["ds_best_yds_per_team_play"]
        d["ypta_ds"] = d["ds_best_ypta"]
        d["ed3_c"] = pd.to_numeric(d["ed3"], errors="coerce")
        d["age"] = pd.to_numeric(d["age"], errors="coerce").fillna(d["ds_draft_age"])
        d["touches_c"] = np.log1p(pd.to_numeric(d["touches"], errors="coerce").clip(lower=0))
        d["wt_205"] = (d["wt_c"] >= 205).astype(float)
    elif pos == "TE":
        d["heavy"] = (pd.to_numeric(d["wt"], errors="coerce").fillna(d["wt_c"]) - 258.0).clip(lower=0.0)
        d["ms"] = d["site_ms"].where(d["site_ms"].notna() | (d["yr"] >= 2011), d["ys6"]).astype(float)
        d["ms_cap"] = d["ms"].clip(upper=0.22)
        d["rec_pg_c"] = pd.to_numeric(d["rec_pg"], errors="coerce")
        d["best_ypg_c"] = pd.to_numeric(d["best_ypg"], errors="coerce")
        d["ryd_adj_c"] = pd.to_numeric(d["ryd_adj"], errors="coerce")
        d["pts_adj_c"] = pd.to_numeric(d["pts_adj"], errors="coerce")
        d["boa_inv"] = 23.0 - pd.to_numeric(d["breakout_age"], errors="coerce").fillna(23.0).clip(18.0, 23.0)
        d["age"] = pd.to_numeric(d["age"], errors="coerce").fillna(d["ds_draft_age"])
        d["ed3_c"] = pd.to_numeric(d["ed3"], errors="coerce")
    elif pos == "QB":
        d["rsh"] = d["rush_share"].astype(float)
        d["rush_pg_c"] = np.log1p(pd.to_numeric(d["rush_pg"], errors="coerce").clip(lower=0))
        d["aya_b"] = pd.to_numeric(d["aya_best"], errors="coerce")
        d["aya_f"] = pd.to_numeric(d["aya_final"], errors="coerce")
        d["cmp_f"] = pd.to_numeric(d["cmp_final"], errors="coerce")
        d["td_int"] = pd.to_numeric(d["td_final"], errors="coerce") / (pd.to_numeric(d["int_final"], errors="coerce").clip(lower=0) + 1.0)
        d["lstarts"] = pd.to_numeric(d["log_starts"], errors="coerce")
        d["age"] = pd.to_numeric(d["age"], errors="coerce").fillna(d["ds_draft_age"])
        d["ed3_c"] = pd.to_numeric(d["ed3"], errors="coerce")
    return d

def eval_position(pos, marks, head, candidates, base_name):
    d = prep_features(pos, DATA[pos])
    A = d[d.yr.between(2011, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
    O = d[d.yr.between(2005, 2010)].sort_values(["yr", "pick"]).reset_index(drop=True)
    jh = marks.index(head)
    yA = (A["best_two"].values >= head - 1e-9).astype(int)
    yO = (O["best_two"].values >= head - 1e-9).astype(int)
    yA_all = np.column_stack([(A["best_two"].values >= k - 1e-9).astype(int) for k in marks])
    rd13_A = A["rd"].values <= 3
    n_hits_A = int(yA.sum())
    n_hits_O = int(yO.sum())

    def run_fn(fn):
        # 2011-2023 LOCO
        pA = np.zeros((len(A), len(marks)))
        for yr in sorted(A.yr.unique()):
            m = (A.yr == yr).values
            pA[m] = fn(A[~m], A[m])
        # 2016-2023 Walk-Forward
        wf_yrs = [y for y in sorted(A.yr.unique()) if y >= 2016]
        pW = np.zeros((len(A), len(marks)))
        mW = A.yr.isin(wf_yrs).values
        for yr in wf_yrs:
            pW[(A.yr == yr).values] = fn(A[A.yr < yr], A[A.yr == yr])
        # 2005-2010 Cross-Era (train 2011-2023)
        pO = fn(A, O)
        return pA, pW, mW, pO

    base_pA, base_pW, mW, base_pO = run_fn(candidates[base_name])
    b_llA = ll_vec(yA, base_pA[:, jh])
    b_llA_all = np.mean([ll_vec(yA_all[:, j], base_pA[:, j]) for j in range(len(marks))], axis=0)
    b_llW = ll_vec(yA[mW], base_pW[mW, jh])
    b_llO = ll_vec(yO, base_pO[:, jh])
    b_aucA = roc_auc_score(yA, base_pA[:, jh])
    b_auc3 = roc_auc_score(yA[rd13_A], base_pA[rd13_A, jh])
    b_aucO = roc_auc_score(yO, base_pO[:, jh])
    b_topA = int(yA[np.argsort(-base_pA[:, jh])[:n_hits_A]].sum())
    b_topO = int(yO[np.argsort(-base_pO[:, jh])[:n_hits_O]].sum())

    print(f"\n{'='*130}")
    print(f"{pos} (headline {head}+, marks {marks}) | 11-23 n={len(A)} ({n_hits_A} hits) | 05-10 n={len(O)} ({n_hits_O} hits) | Dec 25 2026")
    print(f"  BASE ({base_name}): 11-23 LL={b_llA.mean():.4f} all={b_llA_all.mean():.4f} AUC={b_aucA:.3f} Rd1-3={b_auc3:.3f} Top{n_hits_A}={b_topA} | 05-10 LL={b_llO.mean():.4f} AUC={b_aucO:.3f} Top{n_hits_O}={b_topO}")
    print(f"{'='*130}")
    print(f"{'Candidate':24s} | {'11-23 dLL':>9s} {'[90% CI]':>17s} {'w/13':>4s} {'all':>7s} {'AUC':>5s} {'R13':>5s} {'TopK':>4s} {'no1':>7s} | {'WF dLL':>7s} {'w/8':>3s} | {'05-10 dLL':>9s} {'AUC':>5s} {'TopK':>4s}")
    winners = []
    for nm, fn in candidates.items():
        if nm == base_name:
            continue
        pA, pW, _, pO = run_fn(fn)
        llA = ll_vec(yA, pA[:, jh])
        dA = llA - b_llA
        ci = class_boot_ci(dA, A.yr.values)
        w13 = sum(dA[(A.yr == yr).values].mean() < 0 for yr in sorted(A.yr.unique()))
        llA_all = np.mean([ll_vec(yA_all[:, j], pA[:, j]) for j in range(len(marks))], axis=0)
        dAll = (llA_all - b_llA_all).mean()
        aucA = roc_auc_score(yA, pA[:, jh])
        auc3 = roc_auc_score(yA[rd13_A], pA[rd13_A, jh])
        topA = int(yA[np.argsort(-pA[:, jh])[:n_hits_A]].sum())
        # Drop single most helpful player (most negative dA)
        d_no1 = np.delete(dA, np.argmin(dA)).mean()
        # Walk-forward 2016-2023
        dW = ll_vec(yA[mW], pW[mW, jh]) - b_llW
        w8 = sum((ll_vec(yA[(A.yr == yr).values], pW[(A.yr == yr).values, jh]) - ll_vec(yA[(A.yr == yr).values], base_pW[(A.yr == yr).values, jh])).mean() < 0 for yr in range(2016, 2024))
        # Cross-era 2005-2010
        dO = (ll_vec(yO, pO[:, jh]) - b_llO).mean()
        aucO = roc_auc_score(yO, pO[:, jh])
        topO = int(yO[np.argsort(-pO[:, jh])[:n_hits_O]].sum())
        flag = ""
        if dA.mean() < -0.002 and dO < 0 and aucO >= b_aucO - 0.005 and d_no1 < 0 and dW.mean() < 0:
            flag = " ★"
            winners.append(nm)
        print(f"{nm:24s} | {dA.mean():+9.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] {w13:4d} {dAll:+7.4f} {aucA:.3f} {auc3:.3f} {topA:4d} {d_no1:+7.4f} | {dW.mean():+7.4f} {w8:3d} | {dO:+9.4f} {aucO:.3f} {topO:4d}{flag}")
    return winners

# ===== WR (live: [lr, ed, eb], binary L2 C=0.2) =====
WR_BASE = ["lr", "ed", "eb"]
wr_cands = {
    "LIVE_WR":               lambda tr, te: fit_binary(tr, te, WR_BASE, [12,14,16], C=0.2),
    "A0_cont_b2s":           lambda tr, te: fit_cont_b2s(tr, te, WR_BASE, [12,14,16]),
    "A0_blend_50_50":        lambda tr, te: 0.5*fit_binary(tr, te, WR_BASE, [12,14,16], C=0.2) + 0.5*fit_cont_b2s(tr, te, WR_BASE, [12,14,16]),
    "A1_invp":               lambda tr, te: fit_binary(tr, te, ["invp", "ed", "eb"], [12,14,16], C=0.2),
    "A1_lp":                 lambda tr, te: fit_binary(tr, te, ["lp", "ed", "eb"], [12,14,16], C=0.2),
    "A1_lp_sq":              lambda tr, te: fit_binary(tr, te, ["lp", "sq", "ed", "eb"], [12,14,16], C=0.2),
    "W1_boa_cont":           lambda tr, te: fit_binary(tr, te, ["lr", "ed", "boa_inv"], [12,14,16], C=0.2),
    "W1_ypta_best":          lambda tr, te: fit_binary(tr, te, WR_BASE + ["ypta_best"], [12,14,16], C=0.2),
    "W1_ypta_age":           lambda tr, te: fit_binary(tr, te, ["lr", "ed", "ypta_age"], [12,14,16], C=0.2),
    "W1_zap_cont":           lambda tr, te: fit_cont_b2s(tr, te, WR_BASE + ["ypta_best"], [12,14,16]),
    "W2_tm_dc":              lambda tr, te: fit_binary(tr, te, WR_BASE + ["tm_dc"], [12,14,16], C=0.2),
    "W2_ys_plus_tm":         lambda tr, te: fit_binary(tr, te, ["lr", "ed", "eb", "ys_plus_tm"], [12,14,16], C=0.2),
    "W3_dc_x_eb":            lambda tr, te: fit_binary(tr, te, WR_BASE + ["dc_x_eb"], [12,14,16], C=0.2),
    "W4_burst":              lambda tr, te: fit_binary(tr, te, WR_BASE + ["burst"], [12,14,16], C=0.2),
    "W4_agility":            lambda tr, te: fit_binary(tr, te, WR_BASE + ["agility"], [12,14,16], C=0.2),
    "W4_ras_proxy":          lambda tr, te: fit_binary(tr, te, WR_BASE + ["ras_proxy"], [12,14,16], C=0.2),
    "W4_speed_wt":           lambda tr, te: fit_binary(tr, te, WR_BASE + ["speed_wt"], [12,14,16], C=0.2),
    "W4_ras_cont":           lambda tr, te: fit_cont_b2s(tr, te, WR_BASE + ["ras_proxy"], [12,14,16]),
}
w_win = eval_position("WR", [12, 14, 16], 14, wr_cands, "LIVE_WR")

# ===== RB (live: [lp, rs, nf_d3], Ridge log1p(B2S) -> 1D logistic) =====
RB_BASE = ["lp", "rs", "nf_d3"]
rb_cands = {
    "LIVE_RB":               lambda tr, te: fit_cont_b2s(tr, te, RB_BASE, [12,14,16]),
    "A0_binary_C03":         lambda tr, te: fit_binary(tr, te, RB_BASE, [12,14,16], C=0.3),
    "A0_blend_50_50":        lambda tr, te: 0.5*fit_cont_b2s(tr, te, RB_BASE, [12,14,16]) + 0.5*fit_binary(tr, te, RB_BASE, [12,14,16], C=0.3),
    "A1_invp":               lambda tr, te: fit_cont_b2s(tr, te, ["invp", "rs", "nf_d3"], [12,14,16]),
    "A1_sq":                 lambda tr, te: fit_cont_b2s(tr, te, ["sq", "rs", "nf_d3"], [12,14,16]),
    "A1_lp_sq_lr":           lambda tr, te: fit_cont_b2s(tr, te, ["lp", "sq", "lr", "rs", "nf_d3"], [12,14,16]),
    "A1_lp_sq":              lambda tr, te: fit_cont_b2s(tr, te, ["lp", "sq", "rs", "nf_d3"], [12,14,16]),
    "R1_rec_adj":            lambda tr, te: fit_cont_b2s(tr, te, ["lp", "rec_adj_c", "nf_d3"], [12,14,16]),
    "R1_rec_pg":             lambda tr, te: fit_cont_b2s(tr, te, ["lp", "rec_pg_c", "nf_d3"], [12,14,16]),
    "R1_rs+yptp":            lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["yptp_ds"], [12,14,16]),
    "R1_rs+wyd_adj":         lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["wyd_adj_c"], [12,14,16]),
    "R2_burst":              lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["burst"], [12,14,16]),
    "R2_agility":            lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["agility"], [12,14,16]),
    "R2_ras_proxy":          lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["ras_proxy"], [12,14,16]),
    "R2_speed_wt":           lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["speed_wt"], [12,14,16]),
    "R2_wt_205":             lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["wt_205"], [12,14,16]),
    "R3_ed3":                lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["ed3_c"], [12,14,16]),
    "R3_age":                lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["age"], [12,14,16]),
    "R3_touches":            lambda tr, te: fit_cont_b2s(tr, te, RB_BASE + ["touches_c"], [12,14,16]),
    "R4_dc+speed_wt":        lambda tr, te: fit_cont_b2s(tr, te, ["lp", "sq", "rs", "nf_d3", "speed_wt"], [12,14,16]),
}
r_win = eval_position("RB", [12, 14, 16], 14, rb_cands, "LIVE_RB")

# ===== TE (live: [lp, heavy, ms_cap], binary L2 C=0.3, ms_cap dropped for k<=12) =====
TE_BASE = ["lp", "heavy", "ms_cap"]
te_cands = {
    "LIVE_TE":               lambda tr, te: fit_binary(tr, te, TE_BASE, [10,12,14], C=0.3, te_mask_ms_le12=True),
    "A0_cont_b2s":           lambda tr, te: fit_cont_b2s(tr, te, TE_BASE, [10,12,14]),
    "A0_cont_no_ms":         lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy"], [10,12,14]),
    "A0_blend_50_50":        lambda tr, te: 0.5*fit_binary(tr, te, TE_BASE, [10,12,14], C=0.3, te_mask_ms_le12=True) + 0.5*fit_cont_b2s(tr, te, TE_BASE, [10,12,14]),
    "A1_invp":               lambda tr, te: fit_binary(tr, te, ["invp", "heavy", "ms_cap"], [10,12,14], C=0.3, te_mask_ms_le12=True),
    "A1_lp_sq":              lambda tr, te: fit_cont_b2s(tr, te, ["lp", "sq", "heavy"], [10,12,14]),
    "T1_burst":              lambda tr, te: fit_binary(tr, te, TE_BASE + ["burst"], [10,12,14], C=0.3, te_mask_ms_le12=True),
    "T1_burst_cont":         lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "burst"], [10,12,14]),
    "T1_agility":            lambda tr, te: fit_binary(tr, te, TE_BASE + ["agility"], [10,12,14], C=0.3, te_mask_ms_le12=True),
    "T1_ras_proxy":          lambda tr, te: fit_binary(tr, te, TE_BASE + ["ras_proxy"], [10,12,14], C=0.3, te_mask_ms_le12=True),
    "T1_ras_cont":           lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "ras_proxy"], [10,12,14]),
    "T1_speed_wt_cont":      lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "speed_wt"], [10,12,14]),
    "T1_wt_x_burst_cont":    lambda tr, te: fit_cont_b2s(tr, te, ["lp", "wt_x_burst"], [10,12,14]),
    "T2_rec_pg_cont":        lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "rec_pg_c"], [10,12,14]),
    "T2_ypg_cont":           lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "best_ypg_c"], [10,12,14]),
    "T2_ryd_adj_cont":       lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "ryd_adj_c"], [10,12,14]),
    "T2_boa_cont":           lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "boa_inv"], [10,12,14]),
    "T2_age_cont":           lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "age"], [10,12,14]),
    "T4_lp_hvy_ras_ypg":     lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "ras_proxy", "best_ypg_c"], [10,12,14]),
    "T4_lp_hvy_burst_ypg":   lambda tr, te: fit_cont_b2s(tr, te, ["lp", "heavy", "burst", "best_ypg_c"], [10,12,14]),
}
t_win = eval_position("TE", [10, 12, 14], 12, te_cands, "LIVE_TE")

# ===== QB (live: [lp, rsh], binary L2 C=0.3; target = best single season Years 1-3) =====
QB_BASE = ["lp", "rsh"]
qb_cands = {
    "LIVE_QB":               lambda tr, te: fit_binary(tr, te, QB_BASE, [16,20], C=0.3),
    "A0_cont_b1s":           lambda tr, te: fit_cont_b2s(tr, te, QB_BASE, [16,20]),
    "A0_blend_50_50":        lambda tr, te: 0.5*fit_binary(tr, te, QB_BASE, [16,20], C=0.3) + 0.5*fit_cont_b2s(tr, te, QB_BASE, [16,20]),
    "A1_invp":               lambda tr, te: fit_binary(tr, te, ["invp", "rsh"], [16,20], C=0.3),
    "A1_lp_sq":              lambda tr, te: fit_binary(tr, te, ["lp", "sq", "rsh"], [16,20], C=0.3),
    "Q1_rush_pg":            lambda tr, te: fit_binary(tr, te, ["lp", "rush_pg_c"], [16,20], C=0.3),
    "Q1_rsh+rush_pg":        lambda tr, te: fit_binary(tr, te, ["lp", "rsh", "rush_pg_c"], [16,20], C=0.3),
    "Q1_rush_pg_cont":       lambda tr, te: fit_cont_b2s(tr, te, ["lp", "rush_pg_c"], [16,20]),
    "Q2_aya_best":           lambda tr, te: fit_binary(tr, te, QB_BASE + ["aya_b"], [16,20], C=0.3),
    "Q2_aya_final":          lambda tr, te: fit_binary(tr, te, QB_BASE + ["aya_f"], [16,20], C=0.3),
    "Q2_cmp_final":          lambda tr, te: fit_binary(tr, te, QB_BASE + ["cmp_f"], [16,20], C=0.3),
    "Q2_td_int":             lambda tr, te: fit_binary(tr, te, QB_BASE + ["td_int"], [16,20], C=0.3),
    "Q2_aya_b_cont":         lambda tr, te: fit_cont_b2s(tr, te, QB_BASE + ["aya_b"], [16,20]),
    "Q3_lstarts":            lambda tr, te: fit_binary(tr, te, QB_BASE + ["lstarts"], [16,20], C=0.3),
    "Q3_age":                lambda tr, te: fit_binary(tr, te, QB_BASE + ["age"], [16,20], C=0.3),
    "Q3_ed3":                lambda tr, te: fit_binary(tr, te, QB_BASE + ["ed3_c"], [16,20], C=0.3),
    "Q4_forty":              lambda tr, te: fit_binary(tr, te, QB_BASE + ["forty_c"], [16,20], C=0.3),
    "Q4_ras_proxy":          lambda tr, te: fit_binary(tr, te, QB_BASE + ["ras_proxy"], [16,20], C=0.3),
    "Q5_rushpg_aya_cont":    lambda tr, te: fit_cont_b2s(tr, te, ["lp", "rush_pg_c", "aya_b"], [16,20]),
    "Q5_rsh_starts_cont":    lambda tr, te: fit_cont_b2s(tr, te, ["lp", "rsh", "lstarts"], [16,20]),
}
q_win = eval_position("QB", [16, 20], 20, qb_cands, "LIVE_QB")

print(f"\n=== CANDIDATES CLEARING INITIAL CROSS-ERA + OUTLIER + WF FILTER (★) ===")
print(f"  WR: {w_win}")
print(f"  RB: {r_win}")
print(f"  TE: {t_win}")
print(f"  QB: {q_win}")
