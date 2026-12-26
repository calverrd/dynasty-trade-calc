#!/usr/bin/env python3
"""Focused permutation + mover + era verification for Round 2 & 3 candidate winners (yr <= 2023 ONLY)."""
import os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score, brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
DP_PATH = "/home/antigravity/dec22_raw/draft_picks.csv"

def norm_col(s):
    if pd.isna(s): return ""
    s = str(s).lower().strip()
    s = re.sub(r"\bst\.?\b", "state", s)
    return re.sub(r"[^a-z0-9]", "", s)

def norm_name(s):
    s = str(s).lower().strip()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)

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
    resid = y[pos] - reg.predict(Ztr[pos])
    sig = max(np.std(resid, ddof=1), 1.0)
    return p_act * (1.0 - norm.cdf((thr - pred) / sig))

def add_prog_mates(df, pos, by_ckey):
    df = df.copy()
    ckeys = df["college"].map(norm_col)
    if "last_college" in df.columns:
        ckeys = ckeys.where(ckeys != "", df["last_college"].map(norm_col))
    rows = []
    for yr, pk, nm, ck in zip(df["yr"].astype(int), df["pick"].astype(float), df["name"].map(norm_name), ckeys):
        g = by_ckey.get(ck)
        if g is None or len(g) == 0:
            rows.append({}); continue
        p10 = g[(g["season"] >= yr - 10) & (g["season"] < yr)]
        is_self = (g["season"] == yr) & ((g["pick"] == pk) | (g["nkey"] == nm))
        m2 = g[(g["season"] >= yr - 1) & (g["season"] <= yr) & (~is_self)]
        rows.append({
            "prog_pos_10y": np.log(0.1 + p10.loc[p10["position"] == pos, "dc"].sum()),
            "tm_2yr_pos":   np.log(0.1 + m2.loc[m2["position"] == pos, "dc"].sum()),
        })
    return pd.concat([df, pd.DataFrame(rows, index=df.index)], axis=1)

dp = pd.read_csv(DP_PATH)
dp = dp[(dp["season"] >= 1995) & (dp["season"] <= 2023) & dp["college"].notna()].copy()
dp["ckey"] = dp["college"].map(norm_col)
dp["nkey"] = dp["pfr_player_name"].map(norm_name)
dp["dc"] = np.exp(-(dp["pick"].astype(float) - 1.0) / 60.0)
by_ckey = {k: g for k, g in dp.groupby("ckey")}

def loco(df, cols, thr, fn):
    p = np.zeros(len(df))
    for y in sorted(df.yr.unique()):
        m = (df.yr == y).values
        p[m] = fn(df[~m], df[m], cols, thr)
    return p

def perm_test(df, base_cols, add_cols, thr, fn, label, n_perm=100, seed=42):
    rng = np.random.default_rng(seed)
    y = (df["best_two"].values >= thr - 1e-9).astype(int)
    pb = loco(df, base_cols, thr, fn); lb = ll(y, pb)
    pf = loco(df, base_cols + add_cols, thr, fn); lf = ll(y, pf)
    real_d = (lf - lb).mean()
    nulls = []
    for _ in range(n_perm):
        d = df.copy()
        for yr in d.yr.unique():
            idx = d.index[d.yr == yr].values
            perm = rng.permutation(idx)
            for c in add_cols:
                d.loc[idx, c] = df.loc[perm, c].values
        pp = loco(d, base_cols + add_cols, thr, fn)
        nulls.append((ll(y, pp) - lb).mean())
    nulls = np.array(nulls)
    beat = int((nulls <= real_d).sum())
    print(f"  {label:28s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {beat}/{n_perm} beat real (p={beat/n_perm:.2f})")

def show_movers(df, base_cols, add_cols, thr, fn, label, extra_col):
    y = (df["best_two"].values >= thr - 1e-9).astype(int)
    pb = loco(df, base_cols, thr, fn)
    pf = loco(df, base_cols + add_cols, thr, fn)
    t = df[["name", "yr", "pick", "college", "best_two", extra_col]].copy()
    t["pb"] = pb * 100; t["pf"] = pf * 100; t["dl"] = ll(y, pf) - ll(y, pb)
    print(f"  Top 5 helped ({label}):")
    for _, r in t.sort_values("dl").head(5).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} {str(r.college)[:12]:12s} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): {r.pb:4.1f}% -> {r.pf:4.1f}% | dLL={r.dl:+.3f} | {extra_col}={r[extra_col]:.3f}")
    print(f"  Top 3 hurt ({label}):")
    for _, r in t.sort_values("dl", ascending=False).head(3).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} {str(r.college)[:12]:12s} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): {r.pb:4.1f}% -> {r.pf:4.1f}% | dLL={r.dl:+.3f} | {extra_col}={r[extra_col]:.3f}")

# 1. RB
rb = pd.read_csv(os.path.join(DIR, "rb_inputs.csv"))
rb = rb[(rb.yr >= 2005) & (rb.yr <= 2023) & rb.best_two.notna()].copy()
rb["lp"] = -np.log(rb.pick.astype(float))
rb["rs"] = rb.site_rs.where(rb.site_rs.notna() | (rb.yr >= 2011), rb.rs6).astype(float)
rb["nf_d3"] = rb.no_forty.fillna(0.3) * (rb.pick > 105).astype(float)
rb["wyd_car_c"] = pd.to_numeric(rb.wyd_car, errors="coerce")
rb["td_pg_c"] = pd.to_numeric(rb.td_pg, errors="coerce")
rA = rb[rb.yr >= 2011].copy().reset_index(drop=True)
print("=== 100-SEED WITHIN-CLASS PERMUTATION TESTS (yr<=2023) ===")
perm_test(rA, ["lp","rs","nf_d3"], ["wyd_car_c"], 14, lambda tr,te,c,t: fit_rb_cont(tr,te,c,t,5.0), "RB cont + wyd_car")
perm_test(rA, ["lp","rs","nf_d3"], ["td_pg_c"],   14, lambda tr,te,c,t: fit_rb_cont(tr,te,c,t,5.0), "RB cont + td_pg")
perm_test(rA, ["lp","rs","nf_d3"], ["wyd_car_c"], 14, lambda tr,te,c,t: fit_bin(tr,te,c,t,0.3),     "RB bin(C=0.3) + wyd_car")

# 2. TE
te = pd.read_csv(os.path.join(DIR, "te_inputs.csv"))
te = te[(te.yr >= 2005) & (te.yr <= 2023) & te.best_two.notna()].copy()
te["lp"] = -np.log(te.pick.astype(float))
te["heavy"] = (pd.to_numeric(te.wt, errors="coerce") - 258.0).clip(lower=0.0)
te["ms"] = te.site_ms.where(te.site_ms.notna() | (te.yr >= 2011), te.ys6).astype(float)
te["ys6_log"] = np.log1p(pd.to_numeric(te.ys6, errors="coerce").clip(lower=0) * 100.0)
te = add_prog_mates(te, "TE", by_ckey)
tA = te[te.yr >= 2011].copy().reset_index(drop=True)
tO = te[te.yr <= 2010].copy().reset_index(drop=True)
perm_test(tA, ["lp","heavy"], ["prog_pos_10y"], 12, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.3), "TE + prog_te_10y (TE-U)")
perm_test(tA, ["lp","heavy"], ["ys6_log"],      12, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.3), "TE + ys6_log")
# Check TE consistent ys6_log 05-10
yTA = (tA.best_two >= 12 - 1e-9).astype(int).values; yTO = (tO.best_two >= 12 - 1e-9).astype(int).values
ptOb = fit_bin(tA, tO, ["lp","heavy"], 12, 0.3)
ptOy = fit_bin(tA, tO, ["lp","heavy","ys6_log"], 12, 0.3)
ptAb = loco(tA, ["lp","heavy"], 12, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.3))
ptAy = loco(tA, ["lp","heavy","ys6_log"], 12, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.3))
print(f"  TE ys6_log consistent: 11-23 dLL={(ll(yTA,ptAy)-ll(yTA,ptAb)).mean():+.4f} AUC={roc_auc_score(yTA,ptAy):.3f} | 05-10 dLL={(ll(yTO,ptOy)-ll(yTO,ptOb)).mean():+.4f} AUC={roc_auc_score(yTO,ptOy):.3f}")

# 3. WR
wr = pd.read_csv(os.path.join(DIR, "wr_inputs.csv"))
wr = wr[(wr.yr >= 2005) & (wr.yr <= 2023) & wr.best_two.notna()].copy()
wr["lr"] = -np.log(wr["rank"].astype(float) + 2.0)
wr["ed"] = wr["site_early_declare"].where(wr["site_early_declare"].notna(), wr["flag_early_declare"]).astype(float)
wr["eb"] = wr["site_breakout"].where(wr["site_breakout"].notna(), wr["flag_breakout"]).astype(float)
wr = add_prog_mates(wr, "WR", by_ckey)
wA = wr[wr.yr >= 2011].copy().reset_index(drop=True)
perm_test(wA, ["lr","ed","eb"], ["tm_2yr_pos"], 14, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.2), "WR + tm_2yr_pos (WR)")

print("\n=== TOP MOVERS ===")
show_movers(rA, ["lp","rs","nf_d3"], ["wyd_car_c"], 14, lambda tr,te_,c,t: fit_rb_cont(tr,te_,c,t,5.0), "RB + wyd_car", "wyd_car_c")
show_movers(tA, ["lp","heavy"], ["prog_pos_10y"], 12, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.3), "TE + prog_te_10y", "prog_pos_10y")
show_movers(wA, ["lr","ed","eb"], ["tm_2yr_pos"], 14, lambda tr,te_,c,t: fit_bin(tr,te_,c,t,0.2), "WR + tm_2yr_pos", "tm_2yr_pos")
