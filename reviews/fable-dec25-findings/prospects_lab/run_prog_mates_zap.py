#!/usr/bin/env python3
"""Prospects 2.0 — Round 3: Strictly-causal Program Strength, Teammate Scores, Power-5,
ZAP-style Breakout proxies, and explicit head-to-head vs DRAFT-CAPITAL-ONLY and LIVE models.
STRICTLY yr <= 2023 (2024-2026 outcomes UNTOUCHED)."""
import os, re, warnings
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score, brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
DP_PATH = "/home/antigravity/dec22_raw/draft_picks.csv"

def norm_col(s):
    if pd.isna(s):
        return ""
    s = str(s).lower().strip()
    s = re.sub(r"\bst\.?\b", "state", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    return s

def norm_name(s):
    s = str(s).lower().strip()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)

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
        ii = np.concatenate([idx[j] for j in pick])
        stats[b] = dl[ii].mean()
    return np.percentile(stats, [5, 95])

def fit_bin(tr, te, cols, thr, C=0.3):
    Xtr = tr[cols].copy().astype(float)
    Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    Xtr = (Xtr - mu) / sd; Xte = (Xte - mu) / sd
    ytr = (tr["best_two"].values >= thr - 1e-9).astype(int)
    clf = LogisticRegression(C=C, max_iter=1000)
    clf.fit(Xtr, ytr)
    return clf.predict_proba(Xte)[:, 1]

# Load exact fit_rb_cont from run_prospects_round2.py so RB baseline matches LIVE_RB exactly
_r2src = open(os.path.join(DIR, "run_prospects_round2.py")).read().split("# ==================== 1. QB ROUND 2")[0]
_ns = {"__file__": os.path.join(DIR, "run_prospects_round2.py")}
exec(_r2src, _ns)
fit_rb_cont = _ns["fit_rb_cont"]

# Build strictly causal program-strength & teammate-capital lookup from draft_picks.csv (1995-2023)
print("Building strictly-causal program & teammate features from draft_picks.csv (<=2023)...")
dp = pd.read_csv(DP_PATH)
dp = dp[(dp["season"] >= 1995) & (dp["season"] <= 2023) & dp["college"].notna()].copy()
dp["ckey"] = dp["college"].map(norm_col)
dp["nkey"] = dp["pfr_player_name"].map(norm_name)
dp["dc"] = np.exp(-(dp["pick"].astype(float) - 1.0) / 60.0)
dp["dc_jj"] = np.exp(-(dp["pick"].astype(float) - 1.0) / 40.0)  # sharper top-pick weight
dp["is_off"] = dp["side"].eq("O")
dp["is_ol"] = dp["position"].isin(["T", "G", "C", "OT", "OG", "OL"])
dp["is_skill"] = dp["position"].isin(["RB", "WR", "TE"])
dp["is_wr"] = dp["position"].eq("WR")
dp["is_qb"] = dp["position"].eq("QB")
dp["is_rb"] = dp["position"].eq("RB")
dp["is_te"] = dp["position"].eq("TE")
dp["is_def"] = dp["side"].eq("D")

# Pre-index by college key
by_ckey = {k: g for k, g in dp.groupby("ckey")}

P5_NORMS = {
    norm_col(x) for x in [
        # SEC
        "Alabama","Arkansas","Auburn","Florida","Georgia","Kentucky","LSU","Mississippi","Ole Miss",
        "Mississippi State","Missouri","South Carolina","Tennessee","Texas A&M","Vanderbilt","Texas","Oklahoma",
        # Big Ten
        "Illinois","Indiana","Iowa","Maryland","Michigan","Michigan State","Minnesota","Nebraska",
        "Northwestern","Ohio State","Penn State","Purdue","Rutgers","Wisconsin","USC","UCLA","Oregon","Washington",
        # ACC
        "Boston College","Clemson","Duke","Florida State","Georgia Tech","Louisville","Miami (FL)","Miami",
        "North Carolina","North Carolina State","NC State","Pittsburgh","Syracuse","Virginia","Virginia Tech",
        "Wake Forest","California","Stanford","SMU",
        # Big 12
        "Baylor","Iowa State","Kansas","Kansas State","Oklahoma State","TCU","Texas Tech","West Virginia",
        "BYU","Cincinnati","Houston","UCF","Arizona","Arizona State","Colorado","Utah",
        # Pac-12 / Independent bluebloods
        "Oregon State","Washington State","Notre Dame",
    ]
}

def add_prog_mates(df, pos):
    df = df.copy()
    ckeys = df["college"].map(norm_col)
    if "last_college" in df.columns:
        # fallback only if college missing
        missing = ckeys == ""
        ckeys = ckeys.where(~missing, df["last_college"].map(norm_col))
    rows = []
    for yr, pk, nm, ck in zip(df["yr"].astype(int), df["pick"].astype(float), df["name"].map(norm_name), ckeys):
        g = by_ckey.get(ck)
        if g is None or len(g) == 0:
            rows.append({})
            continue
        # Prior program windows (strictly < yr!)
        p10 = g[(g["season"] >= yr - 10) & (g["season"] < yr)]
        p5  = g[(g["season"] >= yr - 5)  & (g["season"] < yr)]
        # Teammate windows (strictly <= yr, excluding self!)
        is_self = (g["season"] == yr) & ((g["pick"] == pk) | (g["nkey"] == nm))
        m_same = g[(g["season"] == yr) & (~is_self)]
        m_2yr  = g[(g["season"] >= yr - 1) & (g["season"] <= yr) & (~is_self)]
        m_3yr  = g[(g["season"] >= yr - 2) & (g["season"] <= yr) & (~is_self)]
        rows.append({
            "is_p5": float(ck in P5_NORMS),
            "prog_all_10y":   np.log(0.1 + p10["dc"].sum()),
            "prog_all_5y":    np.log(0.1 + p5["dc"].sum()),
            "prog_off_10y":   np.log(0.1 + p10.loc[p10["is_off"], "dc"].sum()),
            "prog_ol_10y":    np.log(0.1 + p10.loc[p10["is_ol"], "dc"].sum()),
            "prog_skill_10y": np.log(0.1 + p10.loc[p10["is_skill"], "dc"].sum()),
            "prog_pos_10y":   np.log(0.1 + p10.loc[p10["position"] == pos, "dc"].sum()),
            "prog_pos_n10":   float((p10["position"] == pos).sum()),
            "prog_all_n5":    float(len(p5)),
            "prog_qb_10y":    np.log(0.1 + p10.loc[p10["is_qb"], "dc"].sum()),
            "prog_wr_10y":    np.log(0.1 + p10.loc[p10["is_wr"], "dc"].sum()),
            "prog_def_10y":   np.log(0.1 + p10.loc[p10["is_def"], "dc"].sum()),
            # Strictly causal teammates (drafted in same or prior 1-2 drafts, never future!)
            "tm_same_all":    np.log(0.1 + m_same["dc"].sum()),
            "tm_same_off":    np.log(0.1 + m_same.loc[m_same["is_off"], "dc"].sum()),
            "tm_same_n_all":  float(len(m_same)),
            "tm_3yr_all":     np.log(0.1 + m_3yr["dc"].sum()),
            "tm_3yr_off":     np.log(0.1 + m_3yr.loc[m_3yr["is_off"], "dc"].sum()),
            "tm_3yr_ol":      np.log(0.1 + m_3yr.loc[m_3yr["is_ol"], "dc"].sum()),
            "tm_3yr_wr":      np.log(0.1 + m_3yr.loc[m_3yr["is_wr"], "dc"].sum()),
            "tm_3yr_qb":      np.log(0.1 + m_3yr.loc[m_3yr["is_qb"], "dc"].sum()),
            "tm_3yr_rb":      np.log(0.1 + m_3yr.loc[m_3yr["is_rb"], "dc"].sum()),
            "tm_3yr_te":      np.log(0.1 + m_3yr.loc[m_3yr["is_te"], "dc"].sum()),
            "tm_3yr_skill":   np.log(0.1 + m_3yr.loc[m_3yr["is_skill"], "dc"].sum()),
            "tm_3yr_pos":     np.log(0.1 + m_3yr.loc[m_3yr["position"] == pos, "dc"].sum()),
            "tm_2yr_off":     np.log(0.1 + m_2yr.loc[m_2yr["is_off"], "dc"].sum()),
            "tm_2yr_pos":     np.log(0.1 + m_2yr.loc[m_2yr["position"] == pos, "dc"].sum()),
            # Raw max teammate DC (was there a Round 1 star on his team?)
            "tm_3yr_max_wr":  float(m_3yr.loc[m_3yr["is_wr"], "dc"].max()) if m_3yr["is_wr"].any() else 0.0,
            "tm_3yr_max_off": float(m_3yr.loc[m_3yr["is_off"], "dc"].max()) if m_3yr["is_off"].any() else 0.0,
            # Count of Day 1/2 offensive teammates drafted [y-2, y]
            "tm_3yr_top100_off": float(((m_3yr["is_off"]) & (m_3yr["pick"] <= 100)).sum()),
        })
    feat = pd.DataFrame(rows, index=df.index)
    # Fill unmatched colleges with 0 for counts/log(0.1) only if college string was matched; leave NaN if no college
    return pd.concat([df, feat], axis=1)

def z_within_yr(df, col):
    s = pd.to_numeric(df[col], errors="coerce")
    def fn(g):
        sd = g.std()
        return pd.Series(0.0, index=g.index) if (pd.isna(sd) or sd < 1e-9) else (g - g.mean()) / sd
    return s.groupby(df["yr"]).transform(fn)

# Also merge predraft_dataset.csv for WR/RB/TE college stats (best_ypta, best_yard_share, teammate_dc, etc.)
pd_all = pd.read_csv(os.path.join(DIR, "predraft_dataset.csv"))
pd_all = pd_all[(pd_all["yr"] >= 2005) & (pd_all["yr"] <= 2023)].copy()
pd_all["nkey"] = pd_all["name"].map(norm_name)

def eval_suite(pos, df, thr, dc_fn, live_fn, cands):
    A = df[df["yr"] >= 2011].copy().reset_index(drop=True)
    O = df[df["yr"] <= 2010].copy().reset_index(drop=True)
    yA = (A["best_two"].values >= thr - 1e-9).astype(int)
    yO = (O["best_two"].values >= thr - 1e-9).astype(int)
    K_A = int(yA.sum()); K_O = int(yO.sum())
    m1 = (A["yr"] <= 2017).values
    m2 = (A["yr"] >= 2018).values

    def run_loco(fn):
        p = np.zeros(len(A))
        for y in sorted(A["yr"].unique()):
            m = (A["yr"] == y).values
            p[m] = fn(A[~m], A[m])
        return p

    def run_wf(fn):
        ys, ps = [], []
        for y in range(2016, 2024):
            tr, te = A[A["yr"] < y], A[A["yr"] == y]
            ys.append((te["best_two"].values >= thr - 1e-9).astype(int))
            ps.append(fn(tr, te))
        return np.concatenate(ys), np.concatenate(ps)

    p_dc = run_loco(dc_fn); l_dc = ll(yA, p_dc)
    p_lv = run_loco(live_fn); l_lv = ll(yA, p_lv)
    y_wf, p_lv_wf = run_wf(live_fn); l_lv_wf = ll(y_wf, p_lv_wf)
    _, p_dc_wf = run_wf(dc_fn)
    pO_dc = dc_fn(A, O); lO_dc = ll(yO, pO_dc)
    pO_lv = live_fn(A, O); lO_lv = ll(yO, pO_lv)

    print(f"\n{'='*138}")
    print(f"{pos} ({thr}+ PPG) | 11-23 n={len(A)} ({K_A} hits) | 05-10 n={len(O)} ({K_O} hits) | P5 share 11-23: {A['is_p5'].mean():.0%}, tm_3yr_off non-empty: {(A['tm_3yr_off']>-2).mean():.0%}")
    print(f"  DC_ONLY: 11-23 LL={l_dc.mean():.4f} Brier={brier_score_loss(yA,p_dc):.4f} AUC={roc_auc_score(yA,p_dc):.3f} T{K_A}={int(yA[np.argsort(-p_dc)[:K_A]].sum())} | WF={ll(y_wf,p_dc_wf).mean():.4f} | 05-10 LL={lO_dc.mean():.4f} AUC={roc_auc_score(yO,pO_dc):.3f}")
    print(f"  LIVE:    11-23 LL={l_lv.mean():.4f} (vs DC {(l_lv-l_dc).mean():+.4f}) Brier={brier_score_loss(yA,p_lv):.4f} AUC={roc_auc_score(yA,p_lv):.3f} T{K_A}={int(yA[np.argsort(-p_lv)[:K_A]].sum())} | WF={l_lv_wf.mean():.4f} | 05-10 LL={lO_lv.mean():.4f} AUC={roc_auc_score(yO,pO_lv):.3f}")
    print(f"{'='*138}")
    print(f"  {'Candidate':24s} | {'vs LIVE':>7s} {'vs DC':>7s} {'[90% CI vs LV]':>17s} {'w/13':>4s} {'11-17':>7s} {'18-23':>7s} {'no1':>7s} {'AUC':>5s} {'TK':>3s} | {'WF dLV':>7s} | {'05-10 dLV':>9s} {'05-10 dDC':>9s} {'AUC05':>5s}")

    winners = []
    for nm, fn in cands:
        p = run_loco(fn); l = ll(yA, p)
        dl = l - l_lv
        dd = l - l_dc
        ci = boot_ci(dl, A["yr"].values)
        w13 = sum(dl[(A["yr"] == y).values].mean() < 0 for y in sorted(A["yr"].unique()))
        no1 = np.sort(dl)[1:].mean()
        _, pwf = run_wf(fn)
        wf_d = (ll(y_wf, pwf) - l_lv_wf).mean()
        pO = fn(A, O); lO = ll(yO, pO)
        dO_lv = (lO - lO_lv).mean()
        dO_dc = (lO - lO_dc).mean()
        tk = int(yA[np.argsort(-p)[:K_A]].sum())
        star = ""
        if dl.mean() < -0.002 and no1 < 0 and wf_d < 0 and dO_lv < 0:
            star = " ★"
            winners.append(nm)
        elif dl.mean() < -0.003 and no1 < 0 and wf_d < 0 and m1.sum() > 0 and dl[m1].mean() < 0 and dl[m2].mean() < 0:
            star = " ◆"  # beats LIVE in BOTH modern halves + WF + no1, fails 05-10
        print(f"  {nm:24s} | {dl.mean():+7.4f} {dd.mean():+7.4f} [{ci[0]:+7.4f},{ci[1]:+7.4f}] {w13:4d} {dl[m1].mean():+7.4f} {dl[m2].mean():+7.4f} {no1:+7.4f} {roc_auc_score(yA,p):.3f} {tk:3d} | {wf_d:+7.4f} | {dO_lv:+9.4f} {dO_dc:+9.4f} {roc_auc_score(yO,pO):.3f}{star}")
    return winners

# ==================== WR ====================
wr = pd.read_csv(os.path.join(DIR, "wr_inputs.csv"))
wr = wr[(wr["yr"] >= 2005) & (wr["yr"] <= 2023) & wr["best_two"].notna()].copy()
wr["lr"] = -np.log(wr["rank"].astype(float) + 2.0)
wr["lp"] = -np.log(wr["pick"].astype(float))
wr["ed"] = wr["site_early_declare"].where(wr["site_early_declare"].notna(), wr["flag_early_declare"]).astype(float)
wr["eb"] = wr["site_breakout"].where(wr["site_breakout"].notna(), wr["flag_breakout"]).astype(float)
wr["nkey"] = wr["name"].map(norm_name)
wr = wr.merge(pd_all[pd_all["pos"]=="WR"][["yr","nkey","best_ypta","best_yard_share","final_ypta","best_target_share","draft_age","teammate_dc","early_declare"]].drop_duplicates(["yr","nkey"]), on=["yr","nkey"], how="left")
wr = add_prog_mates(wr, "WR")
# ZAP-style WR Breakout Score proxy: age- & program-adjusted best YPTA (standardized!)
wr["ypta_b"] = pd.to_numeric(wr["best_ypta"], errors="coerce")
wr["age_c"] = pd.to_numeric(wr["age"], errors="coerce").fillna(pd.to_numeric(wr["draft_age"], errors="coerce"))
wr["ypta_x_prog"] = wr["ypta_b"] * (1.0 + 0.10 * wr["prog_all_10y"].fillna(0).clip(-2, 4))
wr["zap_proxy_wr"] = (wr["ypta_b"].fillna(wr["ypta_b"].median()) * (23.0 - wr["age_c"].fillna(22.0).clip(19, 25)) / 2.0) * (1.0 + 0.10 * wr["prog_all_10y"].fillna(0).clip(-2, 4))
wr["zap_tm_wr"] = wr["ypta_b"] + 0.25 * wr["tm_3yr_wr"].fillna(wr["tm_3yr_wr"].median())

wr_base = ["lr", "ed", "eb"]
wr_cands = [
    ("is_p5",                  lambda tr, te: fit_bin(tr, te, wr_base + ["is_p5"], 14, 0.2)),
    ("prog_all_10y",           lambda tr, te: fit_bin(tr, te, wr_base + ["prog_all_10y"], 14, 0.2)),
    ("prog_all_5y",            lambda tr, te: fit_bin(tr, te, wr_base + ["prog_all_5y"], 14, 0.2)),
    ("prog_off_10y",           lambda tr, te: fit_bin(tr, te, wr_base + ["prog_off_10y"], 14, 0.2)),
    ("prog_wr_10y (WR-U)",     lambda tr, te: fit_bin(tr, te, wr_base + ["prog_wr_10y"], 14, 0.2)),
    ("prog_qb_10y (QB-U)",     lambda tr, te: fit_bin(tr, te, wr_base + ["prog_qb_10y"], 14, 0.2)),
    ("tm_same_off",            lambda tr, te: fit_bin(tr, te, wr_base + ["tm_same_off"], 14, 0.2)),
    ("tm_same_all",            lambda tr, te: fit_bin(tr, te, wr_base + ["tm_same_all"], 14, 0.2)),
    ("tm_3yr_all",             lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_all"], 14, 0.2)),
    ("tm_3yr_off",             lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_off"], 14, 0.2)),
    ("tm_3yr_wr",              lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_wr"], 14, 0.2)),
    ("tm_3yr_qb",              lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_qb"], 14, 0.2)),
    ("tm_3yr_max_wr",          lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_max_wr"], 14, 0.2)),
    ("tm_2yr_pos (WR)",        lambda tr, te: fit_bin(tr, te, wr_base + ["tm_2yr_pos"], 14, 0.2)),
    ("tm_3yr_top100_off",      lambda tr, te: fit_bin(tr, te, wr_base + ["tm_3yr_top100_off"], 14, 0.2)),
    ("ypta_b + tm_3yr_wr",     lambda tr, te: fit_bin(tr, te, wr_base + ["ypta_b", "tm_3yr_wr"], 14, 0.2)),
    ("ypta_x_prog",            lambda tr, te: fit_bin(tr, te, wr_base + ["ypta_x_prog"], 14, 0.2)),
    ("ZAP_proxy (lr+ed+zap)",  lambda tr, te: fit_bin(tr, te, ["lr", "ed", "zap_proxy_wr"], 14, 0.2)),
    ("ZAP_proxy + eb",         lambda tr, te: fit_bin(tr, te, wr_base + ["zap_proxy_wr"], 14, 0.2)),
    ("ZAP_DC_lp+ed+zap+tm_wr", lambda tr, te: fit_bin(tr, te, ["lp", "ed", "zap_proxy_wr", "tm_3yr_wr"], 14, 0.2)),
]
wr_win = eval_suite("WR", wr, 14, lambda tr, te: fit_bin(tr, te, ["lp"], 14, 0.2), lambda tr, te: fit_bin(tr, te, wr_base, 14, 0.2), wr_cands)

# ==================== RB ====================
rb = pd.read_csv(os.path.join(DIR, "rb_inputs.csv"))
rb = rb[(rb["yr"] >= 2005) & (rb["yr"] <= 2023) & rb["best_two"].notna()].copy()
rb["lp"] = -np.log(rb["pick"].astype(float))
rb["rs"] = rb["site_rs"].where(rb["site_rs"].notna() | (rb["yr"] >= 2011), rb["rs6"]).astype(float)
rb["nf_d3"] = rb["no_forty"].fillna(0.3) * (rb["pick"] > 105).astype(float)
rb["wyd_car_c"] = pd.to_numeric(rb["wyd_car"], errors="coerce")
rb["td_pg_c"] = pd.to_numeric(rb["td_pg"], errors="coerce")
rb["rec_adj_c"] = pd.to_numeric(rb["rec_adj"], errors="coerce")
rb["nkey"] = rb["name"].map(norm_name)
rb = rb.merge(pd_all[pd_all["pos"]=="RB"][["yr","nkey","best_ypta","best_rec_share","draft_age"]].drop_duplicates(["yr","nkey"]), on=["yr","nkey"], how="left")
rb = add_prog_mates(rb, "RB")
rb["ryd_ypta"] = pd.to_numeric(rb["best_ypta"], errors="coerce")
rb["age_r"] = pd.to_numeric(rb["age"], errors="coerce").fillna(pd.to_numeric(rb["draft_age"], errors="coerce"))
rb["zap_rb_bo"] = rb["rec_adj_c"] * (23.0 - rb["age_r"].fillna(22.0).clip(19, 25)) / 2.0

rb_base = ["lp", "rs", "nf_d3"]
rb_cands = [
    ("is_p5",                  lambda tr, te: fit_rb_cont(tr, te, rb_base + ["is_p5"], 14, 5.0)),
    ("prog_all_10y",           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_all_10y"], 14, 5.0)),
    ("prog_all_5y",            lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_all_5y"], 14, 5.0)),
    ("prog_ol_10y (OL-U)",     lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_ol_10y"], 14, 5.0)),
    ("prog_off_10y",           lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_off_10y"], 14, 5.0)),
    ("prog_rb_10y (RB-U)",     lambda tr, te: fit_rb_cont(tr, te, rb_base + ["prog_pos_10y"], 14, 5.0)),
    ("tm_same_off",            lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_same_off"], 14, 5.0)),
    ("tm_3yr_all",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_all"], 14, 5.0)),
    ("tm_3yr_off",             lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_off"], 14, 5.0)),
    ("tm_3yr_ol",              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_ol"], 14, 5.0)),
    ("tm_3yr_qb",              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_qb"], 14, 5.0)),
    ("tm_3yr_rb",              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_rb"], 14, 5.0)),
    ("tm_3yr_wr",              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["tm_3yr_wr"], 14, 5.0)),
    ("ZAP_RB (lp+rs+rec_adj)", lambda tr, te: fit_rb_cont(tr, te, ["lp", "rs", "rec_adj_c"], 14, 5.0)),
    ("ZAP_RB (lp+rs+bo)",      lambda tr, te: fit_rb_cont(tr, te, ["lp", "rs", "zap_rb_bo"], 14, 5.0)),
    ("+ wyd_car",              lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c"], 14, 5.0)),
    ("+ wyd_car + td_pg",      lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c", "td_pg_c"], 14, 5.0)),
    ("+ wyd_car + prog_ol",    lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c", "prog_ol_10y"], 14, 5.0)),
    ("+ wyd_car + tm_3yr_ol",  lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c", "tm_3yr_ol"], 14, 5.0)),
    ("+ wyd_car + tm_3yr_rb",  lambda tr, te: fit_rb_cont(tr, te, rb_base + ["wyd_car_c", "tm_3yr_rb"], 14, 5.0)),
]
rb_win = eval_suite("RB", rb, 14, lambda tr, te: fit_rb_cont(tr, te, ["lp"], 14, 5.0), lambda tr, te: fit_rb_cont(tr, te, rb_base, 14, 5.0), rb_cands)

# ==================== TE ====================
te = pd.read_csv(os.path.join(DIR, "te_inputs.csv"))
te = te[(te["yr"] >= 2005) & (te["yr"] <= 2023) & te["best_two"].notna()].copy()
te["lp"] = -np.log(te["pick"].astype(float))
te["heavy"] = (pd.to_numeric(te["wt"], errors="coerce") - 258.0).clip(lower=0.0)
te = add_prog_mates(te, "TE")

te_base = ["lp", "heavy"]
te_cands = [
    ("is_p5",                  lambda tr, te_: fit_bin(tr, te_, te_base + ["is_p5"], 12, 0.3)),
    ("prog_all_10y",           lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_all_10y"], 12, 0.3)),
    ("prog_all_5y",            lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_all_5y"], 12, 0.3)),
    ("prog_off_10y",           lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_off_10y"], 12, 0.3)),
    ("prog_te_10y (TE-U)",     lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_pos_10y"], 12, 0.3)),
    ("prog_qb_10y",            lambda tr, te_: fit_bin(tr, te_, te_base + ["prog_qb_10y"], 12, 0.3)),
    ("tm_same_off",            lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_same_off"], 12, 0.3)),
    ("tm_3yr_all",             lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_all"], 12, 0.3)),
    ("tm_3yr_off",             lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_off"], 12, 0.3)),
    ("tm_3yr_wr",              lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_wr"], 12, 0.3)),
    ("tm_3yr_qb",              lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_qb"], 12, 0.3)),
    ("tm_3yr_skill",           lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_skill"], 12, 0.3)),
    ("tm_3yr_pos (TE)",        lambda tr, te_: fit_bin(tr, te_, te_base + ["tm_3yr_pos"], 12, 0.3)),
]
te_win = eval_suite("TE", te, 12, lambda tr, te_: fit_bin(tr, te_, ["lp"], 12, 0.3), lambda tr, te_: fit_bin(tr, te_, te_base, 12, 0.3), te_cands)

# ==================== QB ====================
qb = pd.read_csv(os.path.join(DIR, "qb_inputs.csv"))
qb = qb[(qb["yr"] >= 2005) & (qb["yr"] <= 2023) & qb["best_two"].notna()].copy()
qb["lp"] = -np.log(qb["pick"].astype(float))
qb["rsh"] = qb["rush_share"].astype(float)
qb["lstarts"] = pd.to_numeric(qb["log_starts"], errors="coerce")
qb["cmp_f"] = pd.to_numeric(qb["cmp_final"], errors="coerce")
qb["cmp_z"] = z_within_yr(qb, "cmp_f")
qb = add_prog_mates(qb, "QB")

qb_base = ["lp", "rsh"]
qb_cands = [
    ("is_p5",                  lambda tr, te: fit_bin(tr, te, qb_base + ["is_p5"], 20, 0.3)),
    ("prog_all_10y",           lambda tr, te: fit_bin(tr, te, qb_base + ["prog_all_10y"], 20, 0.3)),
    ("prog_all_5y",            lambda tr, te: fit_bin(tr, te, qb_base + ["prog_all_5y"], 20, 0.3)),
    ("prog_off_10y",           lambda tr, te: fit_bin(tr, te, qb_base + ["prog_off_10y"], 20, 0.3)),
    ("prog_ol_10y (OL-U)",     lambda tr, te: fit_bin(tr, te, qb_base + ["prog_ol_10y"], 20, 0.3)),
    ("prog_wr_10y (WR-U)",     lambda tr, te: fit_bin(tr, te, qb_base + ["prog_wr_10y"], 20, 0.3)),
    ("prog_qb_10y (QB-U)",     lambda tr, te: fit_bin(tr, te, qb_base + ["prog_qb_10y"], 20, 0.3)),
    ("prog_skill_10y",         lambda tr, te: fit_bin(tr, te, qb_base + ["prog_skill_10y"], 20, 0.3)),
    ("prog_def_10y",           lambda tr, te: fit_bin(tr, te, qb_base + ["prog_def_10y"], 20, 0.3)),
    ("tm_same_all",            lambda tr, te: fit_bin(tr, te, qb_base + ["tm_same_all"], 20, 0.3)),
    ("tm_same_off",            lambda tr, te: fit_bin(tr, te, qb_base + ["tm_same_off"], 20, 0.3)),
    ("tm_3yr_all",             lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_all"], 20, 0.3)),
    ("tm_3yr_off",             lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_off"], 20, 0.3)),
    ("tm_3yr_ol",              lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_ol"], 20, 0.3)),
    ("tm_3yr_wr",              lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_wr"], 20, 0.3)),
    ("tm_3yr_skill",           lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_skill"], 20, 0.3)),
    ("tm_3yr_top100_off",      lambda tr, te: fit_bin(tr, te, qb_base + ["tm_3yr_top100_off"], 20, 0.3)),
    ("lstarts + prog_all_10y", lambda tr, te: fit_bin(tr, te, qb_base + ["lstarts", "prog_all_10y"], 20, 0.3)),
    ("lstarts + tm_3yr_off",   lambda tr, te: fit_bin(tr, te, qb_base + ["lstarts", "tm_3yr_off"], 20, 0.3)),
    ("cmp_z+lst+prog_all_10y", lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts", "prog_all_10y"], 20, 0.3)),
    ("cmp_z+lst+tm_3yr_wr",    lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts", "tm_3yr_wr"], 20, 0.3)),
    ("cmp_z+lst+tm_3yr_off",   lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts", "tm_3yr_off"], 20, 0.3)),
    ("cmp_z+lst+is_p5",        lambda tr, te: fit_bin(tr, te, qb_base + ["cmp_z", "lstarts", "is_p5"], 20, 0.3)),
]
qb_win = eval_suite("QB", qb, 20, lambda tr, te: fit_bin(tr, te, ["lp"], 20, 0.3), lambda tr, te: fit_bin(tr, te, qb_base, 20, 0.3), qb_cands)

print("\n=== ROUND 3 SUMMARY (★ = beats LIVE on 11-23, no1, WF, AND 05-10) ===")
print(f"  WR: {wr_win}")
print(f"  RB: {rb_win}")
print(f"  TE: {te_win}")
print(f"  QB: {qb_win}")
