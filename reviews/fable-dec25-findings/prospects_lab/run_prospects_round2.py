#!/usr/bin/env python3
"""Prospects 2.0 — Round 2: era-neutral (within-class z) features, pedigree/competition (log_hs, prog, mates),
efficiency/trajectory, interactions, low-df composites, and exact QB accuracy breakdown for lstarts & cmp_final.
STRICTLY yr <= 2023 (2024-2026 UNTOUCHED)."""
import os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score, brier_score_loss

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

def z_within_yr(df, col):
    """Within-draft-class z-score (strictly uses ONLY that draft class's pre-draft values — zero future leakage!)."""
    s = pd.to_numeric(df[col], errors="coerce")
    g = s.groupby(df["yr"])
    mu = g.transform("mean")
    sd = g.transform("std").replace(0, np.nan)
    z = (s - mu) / sd
    return z

comb = pd.read_csv(COMB_PATH)
comb = comb[comb.season <= 2023].copy()
comb["ht_in"] = comb.ht.map(parse_ht)
comb["wt_c"] = pd.to_numeric(comb.wt, errors="coerce")
comb["forty_c"] = pd.to_numeric(comb.forty, errors="coerce")
comb["nkey"] = comb.player_name.map(norm) + "|" + comb.season.astype(int).astype(str) + "|" + comb.pos.astype(str).str.upper()

ds = pd.read_csv(f"{DIR}/predraft_dataset.csv")
ds = ds[ds.yr <= 2023].copy()
ds["nkey"] = ds.name.map(norm) + "|" + ds.yr.astype(int).astype(str) + "|" + ds.pos.astype(str).str.upper()
ds_cols = ["best_target_share", "best_rec_share", "best_yard_share", "final_yard_share", "best_ypta", "final_ypta", "hass", "bmi", "best_scrim_pg", "draft_age"]
ds_by = ds.drop_duplicates("nkey").set_index("nkey")[[c for c in ds_cols if c in ds.columns]]

def load_pos(pos):
    d = pd.read_csv(f"{DIR}/{pos.lower()}_inputs.csv")
    d = d[d.yr <= 2023].copy().reset_index(drop=True)
    d["nkey"] = d.name.map(norm) + "|" + d.yr.astype(int).astype(str) + "|" + pos
    for c in ds_cols:
        if c in ds_by.columns:
            d[f"ds_{c}"] = d["nkey"].map(ds_by[c])
    cp = comb[comb.pfr_id.notna()].drop_duplicates("pfr_id").set_index("pfr_id")[["ht_in", "wt_c", "forty_c"]]
    cn = comb[comb.pos.str.upper().isin([pos, "FB" if pos == "RB" else pos])].drop_duplicates("nkey").set_index("nkey")[["ht_in", "wt_c", "forty_c"]]
    for c in ["ht_in", "wt_c", "forty_c"]:
        vp = d["pfr"].map(cp[c]) if "pfr" in d.columns else pd.Series(np.nan, index=d.index)
        d[c] = vp.where(vp.notna(), d["nkey"].map(cn[c]))
    if "wt" in d.columns: d["wt_c"] = d["wt_c"].where(d["wt_c"].notna(), pd.to_numeric(d["wt"], errors="coerce"))
    if "forty" in d.columns: d["forty_c"] = d["forty_c"].where(d["forty_c"].notna(), pd.to_numeric(d["forty"], errors="coerce"))
    if "ht" in d.columns: d["ht_in"] = d["ht_in"].where(d["ht_in"].notna(), d["ht"].map(parse_ht))
    d["lp"] = np.log(d["pick"])
    d["lr"] = np.log(d["rank"].fillna(d.groupby("yr").pick.rank(method="min")) + 2.0)
    # Within-class draft-order rank (relative strength within class)
    d["pos_rk_yr"] = d.groupby("yr")["pick"].rank(method="min")
    d["log_pos_rk"] = np.log(d["pos_rk_yr"])
    d["n_in_yr"] = d.groupby("yr")["pick"].transform("size")
    d["pick_pct_yr"] = d["pos_rk_yr"] / d["n_in_yr"]
    d["hs_num"] = pd.to_numeric(d["hs"], errors="coerce")
    d["log_hs_c"] = np.log1p(d["hs_num"].clip(lower=0)) if "hs" in d.columns else np.nan
    return d

def zfit(X):
    med = np.nanmedian(X, 0); med = np.where(np.isfinite(med), med, 0.0)
    Xf = np.where(np.isnan(X), med, X)
    return med, Xf.mean(0), Xf.std(0) + 1e-9

def zapp(X, s):
    med, mu, sd = s
    return (np.where(np.isnan(X), med, X) - mu) / sd

def ll(y, p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def class_ci(d, yrs, nboot=3000, seed=42):
    rng = np.random.default_rng(seed)
    u = np.unique(yrs)
    s = np.array([d[yrs == c].sum() for c in u]); n = np.array([(yrs == c).sum() for c in u])
    ix = rng.integers(0, len(u), (nboot, len(u)))
    return np.percentile(s[ix].sum(1) / n[ix].sum(1), [5, 95])

def fit_bin(tr, te, cols, mark, C=0.2, drop_ms_col=False):
    cc = [c for c in cols if not (drop_ms_col and c == "ms_cap")]
    X, Y = tr[cc].values.astype(float), te[cc].values.astype(float)
    s = zfit(X)
    y = (tr["best_two"].values >= mark - 1e-9).astype(int)
    m = LogisticRegression(C=C, max_iter=2000).fit(zapp(X, s), y)
    return m.predict_proba(zapp(Y, s))[:, 1]

def fit_rb_cont(tr, te, cols, mark, alpha=5.0):
    X, Y = tr[cols].values.astype(float), te[cols].values.astype(float)
    b = tr["best_two"].values.astype(float); t = np.log1p(np.maximum(b, 0.0))
    yrs = tr["yr"].values; inner = np.zeros(len(tr))
    for y2 in np.unique(yrs):
        mt = yrs == y2; s = zfit(X[~mt])
        inner[mt] = Ridge(alpha=alpha).fit(zapp(X[~mt], s), t[~mt]).predict(zapp(X[mt], s))
    sf = zfit(X); st = Ridge(alpha=alpha).fit(zapp(X, sf), t).predict(zapp(Y, sf))
    lr = LogisticRegression(C=1.0).fit(inner.reshape(-1, 1), (b >= mark - 1e-9).astype(int))
    return lr.predict_proba(st.reshape(-1, 1))[:, 1]

def eval_pos(pos, d, head, cands, base_nm, sec_mark=None):
    A = d[d.yr.between(2011, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
    O = d[d.yr.between(2005, 2010)].sort_values(["yr", "pick"]).reset_index(drop=True)
    yA = (A.best_two.values >= head - 1e-9).astype(int)
    yO = (O.best_two.values >= head - 1e-9).astype(int)
    nA, nO = int(yA.sum()), int(yO.sum())
    r13 = A.rd.values <= 3
    wf_yrs = list(range(2016, 2024))
    mW = A.yr.isin(wf_yrs).values

    def run(fn):
        pA = np.zeros(len(A))
        for y in sorted(A.yr.unique()):
            m = (A.yr == y).values; pA[m] = fn(A[~m], A[m])
        pW = np.zeros(len(A))
        for y in wf_yrs:
            pW[(A.yr == y).values] = fn(A[A.yr < y], A[A.yr == y])
        pO = fn(A, O)
        return pA, pW, pO

    bpA, bpW, bpO = run(cands[base_nm])
    bllA = ll(yA, bpA); bllW = ll(yA[mW], bpW[mW]); bllO = ll(yO, bpO)
    baucA, bauc3, baucO = roc_auc_score(yA, bpA), roc_auc_score(yA[r13], bpA[r13]), roc_auc_score(yO, bpO)
    btopA = int(yA[np.argsort(-bpA)[:nA]].sum()); btopO = int(yO[np.argsort(-bpO)[:nO]].sum())
    bbrier = brier_score_loss(yA, bpA)

    print(f"\n{'='*130}")
    print(f"{pos} ROUND 2 ({head}+) | 11-23 n={len(A)} ({nA} hits) | 05-10 n={len(O)} ({nO} hits) | Dec 25 2026")
    print(f"  BASE: 11-23 LL={bllA.mean():.4f} Brier={bbrier:.4f} AUC={baucA:.3f} R1-3={bauc3:.3f} Top{nA}={btopA} | WF={bllW.mean():.4f} | 05-10 LL={bllO.mean():.4f} AUC={baucO:.3f} Top{nO}={btopO}")
    print(f"{'='*130}")
    print(f"{'Candidate':26s} | {'11-23 dLL':>9s} {'[90% CI]':>17s} {'w/13':>4s} {'dBr':>7s} {'AUC':>5s} {'R13':>5s} {'TopK':>4s} {'no1':>7s} | {'WF dLL':>7s} {'w/8':>3s} | {'05-10 dLL':>9s} {'AUC':>5s} {'TopK':>4s}")
    wins = []
    for nm, fn in cands.items():
        if nm == base_nm: continue
        pA, pW, pO = run(fn)
        dA = ll(yA, pA) - bllA; ci = class_ci(dA, A.yr.values)
        w13 = sum(dA[(A.yr == y).values].mean() < 0 for y in sorted(A.yr.unique()))
        dbr = brier_score_loss(yA, pA) - bbrier
        aucA, auc3 = roc_auc_score(yA, pA), roc_auc_score(yA[r13], pA[r13])
        topA = int(yA[np.argsort(-pA)[:nA]].sum())
        no1 = np.delete(dA, np.argmin(dA)).mean()
        dW = ll(yA[mW], pW[mW]) - bllW
        w8 = sum((ll(yA[(A.yr == y).values], pW[(A.yr == y).values]) - ll(yA[(A.yr == y).values], bpW[(A.yr == y).values])).mean() < 0 for y in wf_yrs)
        dO = (ll(yO, pO) - bllO).mean(); aucO = roc_auc_score(yO, pO); topO = int(yO[np.argsort(-pO)[:nO]].sum())
        flag = ""
        if dA.mean() < -0.002 and dO < 0 and aucO >= baucO - 0.005 and no1 < 0 and dW.mean() < 0:
            flag = " ★"; wins.append(nm)
        print(f"{nm:26s} | {dA.mean():+9.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] {w13:4d} {dbr:+7.4f} {aucA:.3f} {auc3:.3f} {topA:4d} {no1:+7.4f} | {dW.mean():+7.4f} {w8:3d} | {dO:+9.4f} {aucO:.3f} {topO:4d}{flag}")
    return A, O, bpA, wins

# ==================== 1. QB (Exact Round 1 Impact + Round 2 Era-Neutral Ideas) ====================
qb = load_pos("QB")
qb["rsh"] = qb["rush_share"].astype(float)
qb["lstarts"] = pd.to_numeric(qb["log_starts"], errors="coerce")
qb["cmp_f"] = pd.to_numeric(qb["cmp_final"], errors="coerce")
qb["aya_b"] = pd.to_numeric(qb["aya_best"], errors="coerce")
qb["aya_f"] = pd.to_numeric(qb["aya_final"], errors="coerce")
qb["td_f"] = pd.to_numeric(qb["td_final"], errors="coerce")
qb["int_f"] = pd.to_numeric(qb["int_final"], errors="coerce")
qb["td_int"] = qb["td_f"] / (qb["int_f"].clip(lower=0) + 1.0)
qb["att_pg_c"] = pd.to_numeric(qb["att_pg"], errors="coerce")
qb["log_hs_q"] = pd.to_numeric(qb["log_hs"], errors="coerce")
qb["ed3_c"] = pd.to_numeric(qb["ed3"], errors="coerce")
qb["seasons_c"] = pd.to_numeric(qb["seasons_seen"], errors="coerce")
qb["rush_pg_c"] = np.log1p(pd.to_numeric(qb["rush_pg"], errors="coerce").clip(lower=0))
# Within-class z-scores (era-neutral! removes post-2015 completion % & scoring inflation!)
qb["cmp_z"] = z_within_yr(qb, "cmp_f")
qb["aya_b_z"] = z_within_yr(qb, "aya_b")
qb["aya_f_z"] = z_within_yr(qb, "aya_f")
qb["tdint_z"] = z_within_yr(qb, "td_int")
qb["rsh_z"] = z_within_yr(qb, "rsh")
qb["lst_z"] = z_within_yr(qb, "lstarts")
qb["pass_idx_z"] = qb[["cmp_z", "aya_b_z", "tdint_z"]].mean(axis=1)
qb["rsh_x_lp"] = qb["rsh"].fillna(0) * qb["lp"]
qb["cmp_z_raw_int"] = qb["cmp_z"].fillna(0) * qb["lp"]
qb["att_z"] = z_within_yr(qb, "att_pg_c")
qb["td_rate"] = qb["td_f"] / np.maximum(qb["att_pg_c"], 1.0)
qb["td_minus_int"] = qb["td_f"] - qb["int_f"]

# First: check era inflation in QB cmp_final & aya_best!
print("=== QB ERA INFLATION CHECK (2005-2010 vs 2011-2017 vs 2018-2023) ===")
for lab, m in [("2005-2010", qb.yr.between(2005,2010)), ("2011-2017", qb.yr.between(2011,2017)), ("2018-2023", qb.yr.between(2018,2023))]:
    s = qb[m]
    print(f"  {lab} (n={len(s):2d}): cmp_f={s.cmp_f.mean():.3f} | aya_b={s.aya_b.mean():.2f} | td_int={s.td_int.mean():.2f} | rsh={s.rsh.mean():.3f} | starts={np.expm1(s.lstarts.mean()):.1f}")

qb_base = ["lp", "rsh"]
qb_cands = {
    "LIVE_QB":                lambda tr, te: fit_bin(tr, te, qb_base, 20, 0.3),
    "C02_only":               lambda tr, te: fit_bin(tr, te, qb_base, 20, 0.2),
    "Q_lstarts":              lambda tr, te: fit_bin(tr, te, qb_base + ["lstarts"], 20, 0.3),
    "Q_lstarts_z":            lambda tr, te: fit_bin(tr, te, qb_base + ["lst_z"], 20, 0.3),
    "Q_cmp_z_yr":             lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z"], 20, 0.3),
    "Q_cmp_z_C02":            lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z"], 20, 0.2),
    "Q_cmp_z+lstarts":        lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts"], 20, 0.3),
    "Q_cmp_z+lstarts_C02":    lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts"], 20, 0.2),
    "Q_aya_b_z":              lambda tr, te: fit_bin(tr, te, qb_base + ["aya_b_z"], 20, 0.3),
    "Q_aya_f_z":              lambda tr, te: fit_bin(tr, te, qb_base + ["aya_f_z"], 20, 0.3),
    "Q_tdint_z":              lambda tr, te: fit_bin(tr, te, qb_base + ["tdint_z"], 20, 0.3),
    "Q_pass_idx_z":           lambda tr, te: fit_bin(tr, te, qb_base + ["pass_idx_z"], 20, 0.3),
    "Q_pass_idx+lstarts":     lambda tr, te: fit_bin(tr, te, qb_base + ["pass_idx_z", "lstarts"], 20, 0.3),
    "Q_att_pg":               lambda tr, te: fit_bin(tr, te, qb_base + ["att_pg_c"], 20, 0.3),
    "Q_att_z":                lambda tr, te: fit_bin(tr, te, qb_base + ["att_z"], 20, 0.3),
    "Q_td_minus_int":         lambda tr, te: fit_bin(tr, te, qb_base + ["td_minus_int"], 20, 0.3),
    "Q_log_hs":               lambda tr, te: fit_bin(tr, te, qb_base + ["log_hs_q"], 20, 0.3),
    "Q_seasons":              lambda tr, te: fit_bin(tr, te, qb_base + ["seasons_c"], 20, 0.3),
    "Q_rsh_z_yr":             lambda tr, te: fit_bin(tr, te, ["lp", "rsh_z"], 20, 0.3),
    "Q_rsh_x_lp":             lambda tr, te: fit_bin(tr, te, qb_base + ["rsh_x_lp"], 20, 0.3),
    "Q_pos_rk_yr":            lambda tr, te: fit_bin(tr, te, ["lp", "rsh", "log_pos_rk"], 20, 0.3),
    "Q_lp_cmpz_rshz_lst":     lambda tr, te: fit_bin(tr, te, ["lp", "rsh_z", "cmp_z", "lstarts"], 20, 0.3),
}
qA, qO, qbpA, qw = eval_pos("QB", qb, 20, qb_cands, "LIVE_QB")

# Print concrete QB accuracy comparison: LIVE vs +lstarts vs +cmp_z+lstarts!
print("\n=== CONCRETE QB ACCURACY DETAIL (2011-2023 LOCO, n=150, 30 hits at 20+ PPG, + 2005-2010 16+/20+) ===")
for nm, cols in [("LIVE_QB", ["lp", "rsh"]), ("+ lstarts", ["lp", "rsh", "lstarts"]), ("+ cmp_z (era-neutral)", ["lp", "rsh", "cmp_z"]), ("+ cmp_z + lstarts", ["lp", "rsh", "cmp_z", "lstarts"])]:
    pA = np.zeros(len(qA))
    for y in sorted(qA.yr.unique()):
        m = (qA.yr == y).values; pA[m] = fit_bin(qA[~m], qA[m], cols, 20, 0.3)
    yA = (qA.best_two.values >= 20 - 1e-9).astype(int)
    pO20 = fit_bin(qA, qO, cols, 20, 0.3); yO20 = (qO.best_two.values >= 20 - 1e-9).astype(int)
    pO16 = fit_bin(qA, qO, cols, 16, 0.3); yO16 = (qO.best_two.values >= 16 - 1e-9).astype(int)
    top15 = int(yA[np.argsort(-pA)[:15]].sum())
    top30 = int(yA[np.argsort(-pA)[:30]].sum())
    top45 = int(yA[np.argsort(-pA)[:45]].sum())
    print(f"  {nm:22s}: 11-23 LL={ll(yA,pA).mean():.4f} Brier={brier_score_loss(yA,pA):.4f} AUC={roc_auc_score(yA,pA):.3f} | Hits Top15={top15}/15 Top30={top30}/30 Top45={top45}/30 | 05-10 16+ LL={ll(yO16,pO16).mean():.4f} AUC={roc_auc_score(yO16,pO16):.3f} | 20+ LL={ll(yO20,pO20).mean():.4f} AUC={roc_auc_score(yO20,pO20):.3f}")
    if nm == "+ cmp_z + lstarts":
        qA_cmp = qA[["name", "yr", "pick", "best_two", "rsh", "lstarts", "cmp_f", "cmp_z"]].copy()
        qA_cmp["live"] = qbpA * 100
        qA_cmp["new"] = pA * 100
        qA_cmp["diff"] = qA_cmp["new"] - qA_cmp["live"]
        print("  Biggest QB movers (+cmp_z+lstarts vs live, 2011-2023 LOCO):")
        hits_up = qA_cmp[qA_cmp.best_two >= 20].sort_values("diff", ascending=False).head(5)
        bust_dn = qA_cmp[qA_cmp.best_two < 16].sort_values("diff").head(5)
        print("    HITS moved UP:")
        for _, r in hits_up.iterrows():
            print(f"      {r['name']:22s} ({int(r.yr)} pk {int(r.pick):3d}, B2S {r.best_two:4.1f}): {r['live']:4.1f}% -> {r['new']:4.1f}% ({r['diff']:+5.1f}pp) | cmp={r['cmp_f']:.3f} (z={r['cmp_z']:+.2f}), starts={np.expm1(r['lstarts']):.0f}")
        print("    MISSES moved DOWN:")
        for _, r in bust_dn.iterrows():
            print(f"      {r['name']:22s} ({int(r.yr)} pk {int(r.pick):3d}, B2S {r.best_two:4.1f}): {r['live']:4.1f}% -> {r['new']:4.1f}% ({r['diff']:+5.1f}pp) | cmp={r['cmp_f']:.3f} (z={r['cmp_z']:+.2f}), starts={np.expm1(r['lstarts']):.0f}")

# ==================== 2. WR ROUND 2 ====================
wr = load_pos("WR")
wr["ed"] = wr["site_early_declare"].where(wr["site_early_declare"].notna(), wr["flag_early_declare"]).astype(float)
wr["eb"] = wr["site_breakout"].where(wr["site_breakout"].notna(), wr["flag_breakout"]).astype(float)
wr["prod_c"] = pd.to_numeric(wr["production"], errors="coerce")
wr["prod_z"] = z_within_yr(wr, "prod_c")
wr["ys_b_z"] = z_within_yr(wr, "ds_best_yard_share")
wr["ys_f_z"] = z_within_yr(wr, "ds_final_yard_share")
wr["ypta_b_z"] = z_within_yr(wr, "ds_best_ypta")
wr["ypta_f_z"] = z_within_yr(wr, "ds_final_ypta")
wr["tgt_sh_z"] = z_within_yr(wr, "ds_best_target_share")
wr["rec_sh_z"] = z_within_yr(wr, "ds_best_rec_share")
wr["ys_traj"] = pd.to_numeric(wr["ds_final_yard_share"], errors="coerce") - pd.to_numeric(wr["ds_best_yard_share"], errors="coerce")
wr["seasons_c"] = pd.to_numeric(wr["seasons_seen"], errors="coerce")
wr["ed_x_eb"] = wr["ed"].fillna(0) * wr["eb"].fillna(0)
wr["hass_c"] = pd.to_numeric(wr["ds_hass"], errors="coerce")
wr["bmi_c"] = pd.to_numeric(wr["ds_bmi"], errors="coerce")

wr_base = ["lr", "ed", "eb"]
wr_cands = {
    "LIVE_WR":             lambda tr, te: fit_bin(tr, te, wr_base, 14, 0.2),
    "C005":                lambda tr, te: fit_bin(tr, te, wr_base, 14, 0.05),
    "C010":                lambda tr, te: fit_bin(tr, te, wr_base, 14, 0.1),
    "C050":                lambda tr, te: fit_bin(tr, te, wr_base, 14, 0.5),
    "W_log_hs":            lambda tr, te: fit_bin(tr, te, wr_base + ["log_hs_c"], 14, 0.2),
    "W_prod_z":            lambda tr, te: fit_bin(tr, te, wr_base + ["prod_z"], 14, 0.2),
    "W_ys_b_z":            lambda tr, te: fit_bin(tr, te, wr_base + ["ys_b_z"], 14, 0.2),
    "W_ys_f_z":            lambda tr, te: fit_bin(tr, te, wr_base + ["ys_f_z"], 14, 0.2),
    "W_ypta_b_z":          lambda tr, te: fit_bin(tr, te, wr_base + ["ypta_b_z"], 14, 0.2),
    "W_ypta_f_z":          lambda tr, te: fit_bin(tr, te, wr_base + ["ypta_f_z"], 14, 0.2),
    "W_tgt_sh_z":          lambda tr, te: fit_bin(tr, te, wr_base + ["tgt_sh_z"], 14, 0.2),
    "W_rec_sh_z":          lambda tr, te: fit_bin(tr, te, wr_base + ["rec_sh_z"], 14, 0.2),
    "W_ys_traj":           lambda tr, te: fit_bin(tr, te, wr_base + ["ys_traj"], 14, 0.2),
    "W_seasons":           lambda tr, te: fit_bin(tr, te, wr_base + ["seasons_c"], 14, 0.2),
    "W_ed_x_eb":           lambda tr, te: fit_bin(tr, te, ["lr", "ed", "eb", "ed_x_eb"], 14, 0.2),
    "W_hass":              lambda tr, te: fit_bin(tr, te, wr_base + ["hass_c"], 14, 0.2),
    "W_bmi":               lambda tr, te: fit_bin(tr, te, wr_base + ["bmi_c"], 14, 0.2),
    "W_pos_rk_yr":         lambda tr, te: fit_bin(tr, te, wr_base + ["log_pos_rk"], 14, 0.2),
    "W_pick_pct_yr":       lambda tr, te: fit_bin(tr, te, wr_base + ["pick_pct_yr"], 14, 0.2),
    "W_drop_ed":           lambda tr, te: fit_bin(tr, te, ["lr", "eb"], 14, 0.2),
    "W_drop_eb":           lambda tr, te: fit_bin(tr, te, ["lr", "ed"], 14, 0.2),
}
_, _, _, ww = eval_pos("WR", wr, 14, wr_cands, "LIVE_WR")

# ==================== 3. RB ROUND 2 ====================
rb = load_pos("RB")
rb["rs"] = rb["site_rs"].where(rb["site_rs"].notna() | (rb["yr"] >= 2011), rb["rs6"]).astype(float)
rb["nf_d3"] = rb["no_forty"].fillna(0.3) * (rb["pick"] > 105).astype(float)
rb["prog_c"] = pd.to_numeric(rb["prog"], errors="coerce")
rb["mates_c"] = pd.to_numeric(rb["mates"], errors="coerce")
rb["log_hs_r"] = pd.to_numeric(rb["log_hs"], errors="coerce")
rb["wyd_car_c"] = pd.to_numeric(rb["wyd_car"], errors="coerce")
rb["tds_b"] = pd.to_numeric(rb["tds_best"], errors="coerce")
rb["td_pg_c"] = pd.to_numeric(rb["td_pg"], errors="coerce")
rb["rs_z"] = z_within_yr(rb, "rs")
rb["rs_traj"] = pd.to_numeric(rb["rs_final"], errors="coerce") - pd.to_numeric(rb["rs_best"], errors="coerce")
rb["pick_x_rs"] = rb["lp"] * rb["rs"].fillna(0)
rb["rb_forty_all"] = rb["forty_c"]
rb["rb_ys_b"] = pd.to_numeric(rb["ys_best"], errors="coerce")
rb["rb_ys_f"] = pd.to_numeric(rb["ys_final"], errors="coerce")
rb["rb_alpha1"] = 0.0

rb_base = ["lp", "rs", "nf_d3"]
rb_cands = {
    "LIVE_RB":             lambda tr, te: fit_rb_cont(tr, te, rb_base, 14, 5.0),
    "alpha_15":            lambda tr, te: fit_rb_cont(tr, te, rb_base, 14, 15.0),
    "alpha_30":            lambda tr, te: fit_rb_cont(tr, te, rb_base, 14, 30.0),
    "R_prog":              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_c"], 14, 5.0),
    "R_mates":             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["mates_c"], 14, 5.0),
    "R_log_hs":            lambda tr, te: fit_rb_cont(tr, te, rb_base + ["log_hs_r"], 14, 5.0),
    "R_wyd_car":           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c"], 14, 5.0),
    "R_tds_best":          lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tds_b"], 14, 5.0),
    "R_td_pg":             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["td_pg_c"], 14, 5.0),
    "R_rs_z_yr":           lambda tr, te: fit_rb_cont(tr, te, ["lp", "rs_z", "nf_d3"], 14, 5.0),
    "R_rs_traj":           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["rs_traj"], 14, 5.0),
    "R_pick_x_rs":         lambda tr, te: fit_rb_cont(tr, te, rb_base + ["pick_x_rs"], 14, 5.0),
    "R_forty_all":         lambda tr, te: fit_rb_cont(tr, te, rb_base + ["rb_forty_all"], 14, 5.0),
    "R_ys_best":           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["rb_ys_b"], 14, 5.0),
    "R_ys_final":          lambda tr, te: fit_rb_cont(tr, te, rb_base + ["rb_ys_f"], 14, 5.0),
    "R_pos_rk_yr":         lambda tr, te: fit_rb_cont(tr, te, rb_base + ["log_pos_rk"], 14, 5.0),
    "R_drop_nf_d3":        lambda tr, te: fit_rb_cont(tr, te, ["lp", "rs"], 14, 5.0),
    "R_lp_only":           lambda tr, te: fit_rb_cont(tr, te, ["lp"], 14, 5.0),
}
_, _, _, rw = eval_pos("RB", rb, 14, rb_cands, "LIVE_RB")

# ==================== 4. TE ROUND 2 ====================
te = load_pos("TE")
te["heavy"] = (pd.to_numeric(te["wt"], errors="coerce").fillna(te["wt_c"]) - 258.0).clip(lower=0.0)
te["ms"] = te["site_ms"].where(te["site_ms"].notna() | (te["yr"] >= 2011), te["ys6"]).astype(float)
te["ms_cap"] = te["ms"].clip(upper=0.22)
te["ms_log"] = np.log1p(te["ms"].clip(lower=0) * 100.0)
te["prog_c"] = pd.to_numeric(te["prog"], errors="coerce")
te["mates_c"] = pd.to_numeric(te["mates"], errors="coerce")
te["log_hs_t"] = pd.to_numeric(te["log_hs"], errors="coerce")
te["tds_b"] = pd.to_numeric(te["tds_best"], errors="coerce")
te["td_pg_c"] = pd.to_numeric(te["td_pg"], errors="coerce")
te["ryd_car_c"] = pd.to_numeric(te["ryd_car"], errors="coerce")
te["ed3_c"] = pd.to_numeric(te["ed3"], errors="coerce")
te["seasons_c"] = pd.to_numeric(te["seasons_seen"], errors="coerce")
te["ys_b_z"] = z_within_yr(te, "ys_best")
te["ys_f"] = pd.to_numeric(te["ys_final"], errors="coerce")

te_base = ["lp", "heavy"]
te_cands = {
    "LIVE_TE":             lambda tr, te_: fit_bin(tr, te_, te_base, 12, 0.3),
    "C010":                lambda tr, te_: fit_bin(tr, te_, te_base, 12, 0.1),
    "C005":                lambda tr, te_: fit_bin(tr, te_, te_base, 12, 0.05),
    "T_lp_only":           lambda tr, te_: fit_bin(tr, te_, ["lp"], 12, 0.3),
    "T_lp_ms_cap":         lambda tr, te_: fit_bin(tr, te_, ["lp", "ms_cap"], 12, 0.3),
    "T_hvy_ms_cap":        lambda tr, te_: fit_bin(tr, te_, ["lp", "heavy", "ms_cap"], 12, 0.3),
    "T_hvy_ms_log":        lambda tr, te_: fit_bin(tr, te_, ["lp", "heavy", "ms_log"], 12, 0.3),
    "T_prog":              lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_c"], 12, 0.3),
    "T_mates":             lambda tr, te_: fit_bin(tr, te_, te_base + ["mates_c"], 12, 0.3),
    "T_log_hs":            lambda tr, te_: fit_bin(tr, te_, te_base + ["log_hs_t"], 12, 0.3),
    "T_tds_best":          lambda tr, te_: fit_bin(tr, te_, te_base + ["tds_b"], 12, 0.3),
    "T_td_pg":             lambda tr, te_: fit_bin(tr, te_, te_base + ["td_pg_c"], 12, 0.3),
    "T_ryd_car":           lambda tr, te_: fit_bin(tr, te_, te_base + ["ryd_car_c"], 12, 0.3),
    "T_ed3":               lambda tr, te_: fit_bin(tr, te_, te_base + ["ed3_c"], 12, 0.3),
    "T_seasons":           lambda tr, te_: fit_bin(tr, te_, te_base + ["seasons_c"], 12, 0.3),
    "T_wt_raw":            lambda tr, te_: fit_bin(tr, te_, ["lp", "wt_c"], 12, 0.3),
    "T_ht_raw":            lambda tr, te_: fit_bin(tr, te_, te_base + ["ht_in"], 12, 0.3),
    "T_forty_raw":         lambda tr, te_: fit_bin(tr, te_, te_base + ["forty_c"], 12, 0.3),
    "T_ys_b_z":            lambda tr, te_: fit_bin(tr, te_, te_base + ["ys_b_z"], 12, 0.3),
    "T_pos_rk_yr":         lambda tr, te_: fit_bin(tr, te_, te_base + ["log_pos_rk"], 12, 0.3),
}
_, _, _, tw = eval_pos("TE", te, 12, te_cands, "LIVE_TE")

print(f"\n=== ROUND 2 WINNERS CLEARING CROSS-ERA + WF + DROP-BEST-1 (★) ===")
print(f"  QB: {qw}")
print(f"  WR: {ww}")
print(f"  RB: {rw}")
print(f"  TE: {tw}")
