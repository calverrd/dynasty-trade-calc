"""Deep robustness check for QB Prospects 2.0 candidates (yr <= 2023 ONLY)."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def fit_bin(tr, te, cols, thr, C=0.3):
    ytr = (tr["best_two"].values >= thr - 1e-9).astype(int)
    Xtr = tr[cols].copy().astype(float)
    Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med)
    Xte = Xte.fillna(med)
    mu = Xtr.mean()
    sd = Xtr.std().replace(0, 1.0)
    Xtr = (Xtr - mu) / sd
    Xte = (Xte - mu) / sd
    clf = LogisticRegression(C=C, max_iter=1000)
    clf.fit(Xtr, ytr)
    return clf.predict_proba(Xte)[:, 1], clf.coef_[0]

def z_within_yr(df, col):
    s = pd.to_numeric(df[col], errors="coerce")
    def fn(g):
        sd = g.std()
        if pd.isna(sd) or sd < 1e-9:
            return pd.Series(0.0, index=g.index)
        return (g - g.mean()) / sd
    return s.groupby(df["yr"]).transform(fn)

def z_prior_k(df, col, k=3):
    """Strictly causal rolling prior-k-year z-score (uses yr-k .. yr-1 only; falls back to self mean if none)."""
    s = pd.to_numeric(df[col], errors="coerce")
    out = pd.Series(np.nan, index=df.index)
    yrs = sorted(df["yr"].unique())
    for y in yrs:
        hist = s[(df["yr"] >= y - k) & (df["yr"] < y)].dropna()
        cur = df["yr"] == y
        if len(hist) >= 15:
            out.loc[cur] = (s.loc[cur] - hist.mean()) / (hist.std() if hist.std() > 1e-9 else 1.0)
        else:
            out.loc[cur] = s.loc[cur]
    return out

def main():
    qb = pd.read_csv("qb_inputs.csv")
    qb = qb[(qb["yr"] >= 2005) & (qb["yr"] <= 2023) & qb["best_two"].notna()].copy()
    qb["lp"] = -np.log(qb["pick"].astype(float))
    qb["rsh"] = qb["rush_share"].astype(float)
    qb["lstarts"] = pd.to_numeric(qb["log_starts"], errors="coerce")
    qb["cmp_f"] = pd.to_numeric(qb["cmp_final"], errors="coerce")
    qb["att_pg_c"] = pd.to_numeric(qb["att_pg"], errors="coerce")
    qb["seasons_c"] = pd.to_numeric(qb["seasons"], errors="coerce")
    qb["td_f"] = pd.to_numeric(qb["td_final"], errors="coerce")
    qb["int_f"] = pd.to_numeric(qb["int_final"], errors="coerce")
    qb["td_minus_int"] = qb["td_f"] - qb["int_f"]
    qb["log_hs_c"] = pd.to_numeric(qb["log_hs"], errors="coerce")

    # Era-normalization variants
    qb["cmp_z_yr"] = z_within_yr(qb, "cmp_f")
    qb["cmp_z_p3"] = z_prior_k(qb, "cmp_f", k=3)
    qb["cmp_z_p5"] = z_prior_k(qb, "cmp_f", k=5)
    qb["cmp_c_yr"] = qb["cmp_f"] - qb.groupby("yr")["cmp_f"].transform("mean")
    qb["cmp_c_p3"] = qb["cmp_f"] - qb.apply(lambda r: qb.loc[(qb.yr >= r.yr - 3) & (qb.yr < r.yr), "cmp_f"].mean(), axis=1)
    qb["cmp_c_p3"] = qb["cmp_c_p3"].fillna(qb["cmp_c_yr"])
    qb["cmp_win"] = qb["cmp_f"].clip(lower=0.52, upper=0.74)
    qb["lstarts_z"] = z_within_yr(qb, "lstarts")
    qb["att_z"] = z_within_yr(qb, "att_pg_c")
    qb["cmp_ok"] = qb["cmp_f"].notna().astype(float)

    qA = qb[qb["yr"] >= 2011].copy().reset_index(drop=True)
    qO = qb[qb["yr"] <= 2010].copy().reset_index(drop=True)

    print("=== QB CORRELATIONS (2011-2023, n=%d) ===" % len(qA))
    ccols = ["best_two", "lp", "rsh", "lstarts", "cmp_f", "cmp_z_yr", "cmp_z_p3", "att_z", "seasons_c", "td_minus_int", "log_hs_c"]
    print(qA[ccols].corr().round(3).to_string())

    print("\n=== BY-ERA FEATURE MEANS (raw cmp_f & rsh & starts) ===")
    for lbl, lo, hi in [("2005-2010", 2005, 2010), ("2011-2017", 2011, 2017), ("2018-2023", 2018, 2023)]:
        s = qb[(qb.yr >= lo) & (qb.yr <= hi)]
        print(f"  {lbl}: n={len(s):3d}, 20+={int((s.best_two>=20).sum()):2d}, 18+={int((s.best_two>=18).sum()):2d}, 16+={int((s.best_two>=16).sum()):2d} | cmp={s.cmp_f.mean():.3f}±{s.cmp_f.std():.3f} | starts={np.expm1(s.lstarts).mean():.1f} | rsh={s.rsh.mean():.3f} | B2S={s.best_two.mean():.2f}")

    # Check candidates
    cands = [
        ("LIVE_QB",         ["lp", "rsh"]),
        ("+ lstarts",       ["lp", "rsh", "lstarts"]),
        ("+ lstarts_z",     ["lp", "rsh", "lstarts_z"]),
        ("+ cmp_f (raw)",   ["lp", "rsh", "cmp_f"]),
        ("+ cmp_win",       ["lp", "rsh", "cmp_win"]),
        ("+ cmp_c_yr",      ["lp", "rsh", "cmp_c_yr"]),
        ("+ cmp_c_p3",      ["lp", "rsh", "cmp_c_p3"]),
        ("+ cmp_z_yr",      ["lp", "rsh", "cmp_z_yr"]),
        ("+ cmp_z_p3",      ["lp", "rsh", "cmp_z_p3"]),
        ("+ cmp_z_p5",      ["lp", "rsh", "cmp_z_p5"]),
        ("+ cmp_f+lst",     ["lp", "rsh", "cmp_f", "lstarts"]),
        ("+ cmp_cp3+lst",   ["lp", "rsh", "cmp_c_p3", "lstarts"]),
        ("+ cmp_zp3+lst",   ["lp", "rsh", "cmp_z_p3", "lstarts"]),
        ("+ cmp_zyr+lst",   ["lp", "rsh", "cmp_z_yr", "lstarts"]),
        ("+ att_z",         ["lp", "rsh", "att_z"]),
        ("+ seasons",       ["lp", "rsh", "seasons_c"]),
        ("+ log_hs",        ["lp", "rsh", "log_hs_c"]),
        ("+ lst+att_z",     ["lp", "rsh", "lstarts", "att_z"]),
        ("+ lst+cmp+att",   ["lp", "rsh", "lstarts", "cmp_z_yr", "att_z"]),
        ("NO_RSH+cmp_z",    ["lp", "cmp_z_yr"]),
    ]

    # LOCO base
    def loco(df, cols, thr=20, C=0.3):
        p = np.zeros(len(df))
        coefs = []
        for y in sorted(df.yr.unique()):
            m = (df.yr == y).values
            py, cf = fit_bin(df[~m], df[m], cols, thr, C)
            p[m] = py
            coefs.append(cf)
        return p, np.array(coefs)

    p_base, _ = loco(qA, ["lp", "rsh"], 20, 0.3)
    yA = (qA.best_two.values >= 20 - 1e-9).astype(int)
    ll_b = ll(yA, p_base)
    m1 = (qA.yr <= 2017).values
    m2 = (qA.yr >= 2018).values
    print(f"\n=== MODERN HALF-SPLIT + CROSS-ERA + DROP-TOP-3 (headline 20+, C=0.3, yr<=2023) ===")
    print(f"  BASE LIVE_QB: 11-23 LL={ll_b.mean():.4f} (11-17: {ll_b[m1].mean():.4f}, 18-23: {ll_b[m2].mean():.4f}) Brier={brier_score_loss(yA,p_base):.4f} AUC={roc_auc_score(yA,p_base):.3f}")
    print(f"  {'Candidate':16s} | {'dLL':>7s} {'11-17':>7s} {'18-23':>7s} {'no1':>7s} {'no2':>7s} {'no3':>7s} {'Brier':>6s} {'AUC':>5s} {'T15':>3s} {'T30':>3s} | {'18+dLL':>7s} {'16+dLL':>7s} | {'05-10(16+)':>10s} {'05-10(20+)':>10s}")
    p_b18, _ = loco(qA, ["lp", "rsh"], 18, 0.3)
    y18 = (qA.best_two.values >= 18 - 1e-9).astype(int)
    p_b16, _ = loco(qA, ["lp", "rsh"], 16, 0.3)
    y16 = (qA.best_two.values >= 16 - 1e-9).astype(int)
    pO_b16, _ = fit_bin(qA, qO, ["lp", "rsh"], 16, 0.3)
    yO16 = (qO.best_two.values >= 16 - 1e-9).astype(int)
    pO_b20, _ = fit_bin(qA, qO, ["lp", "rsh"], 20, 0.3)
    yO20 = (qO.best_two.values >= 20 - 1e-9).astype(int)

    for nm, cols in cands:
        p, cf = loco(qA, cols, 20, 0.3)
        l = ll(yA, p)
        dl = l - ll_b
        s = np.sort(dl)  # most negative first (best improvements)
        no1 = s[1:].mean()
        no2 = s[2:].mean()
        no3 = s[3:].mean()
        t15 = int(yA[np.argsort(-p)[:15]].sum())
        t30 = int(yA[np.argsort(-p)[:30]].sum())
        p18, _ = loco(qA, cols, 18, 0.3)
        p16, _ = loco(qA, cols, 16, 0.3)
        pO16, _ = fit_bin(qA, qO, cols, 16, 0.3)
        pO20, _ = fit_bin(qA, qO, cols, 20, 0.3)
        print(f"  {nm:16s} | {dl.mean():+7.4f} {dl[m1].mean():+7.4f} {dl[m2].mean():+7.4f} {no1:+7.4f} {no2:+7.4f} {no3:+7.4f} {brier_score_loss(yA,p):.4f} {roc_auc_score(yA,p):.3f} {t15:3d} {t30:3d} | {(ll(y18,p18)-ll(y18,p_b18)).mean():+7.4f} {(ll(y16,p16)-ll(y16,p_b16)).mean():+7.4f} | {(ll(yO16,pO16)-ll(yO16,pO_b16)).mean():+10.4f} {(ll(yO20,pO20)-ll(yO20,pO_b20)).mean():+10.4f}")

    # Inspect standardized coefficients + individual biggest drivers for cmp_z_yr & lstarts
    print("\n=== STANDARDIZED COEFFICIENTS (2011-2023 LOCO mean [min, max]) ===")
    for nm, cols in [("+ lstarts", ["lp", "rsh", "lstarts"]), ("+ cmp_z_yr", ["lp", "rsh", "cmp_z_yr"]), ("+ cmp_z_p3", ["lp", "rsh", "cmp_z_p3"]), ("+ cmp_zyr+lst", ["lp", "rsh", "cmp_z_yr", "lstarts"])]:
        _, cf = loco(qA, cols, 20, 0.3)
        parts = [f"{c}={cf[:,i].mean():+.3f}[{cf[:,i].min():+.3f},{cf[:,i].max():+.3f}]" for i, c in enumerate(cols)]
        print(f"  {nm:14s}: " + "  ".join(parts))

    print("\n=== 5 MOST INFLUENTIAL QBs FOR +cmp_z_yr vs LIVE_QB ===")
    p_cz, _ = loco(qA, ["lp", "rsh", "cmp_z_yr"], 20, 0.3)
    dl_cz = ll(yA, p_cz) - ll_b
    qA["dl_cz"] = dl_cz
    qA["p_base"] = p_base * 100
    qA["p_cz"] = p_cz * 100
    print("  HELPED MOST:")
    for _, r in qA.sort_values("dl_cz").head(6).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}, hit={int(r.best_two>=20)}): {r.p_base:4.1f}% -> {r.p_cz:4.1f}% | dLL={r.dl_cz:+.3f} | cmp={r.cmp_f:.3f} (z={r.cmp_z_yr:+.2f})")
    print("  HURT MOST:")
    for _, r in qA.sort_values("dl_cz", ascending=False).head(6).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}, hit={int(r.best_two>=20)}): {r.p_base:4.1f}% -> {r.p_cz:4.1f}% | dLL={r.dl_cz:+.3f} | cmp={r.cmp_f:.3f} (z={r.cmp_z_yr:+.2f})")

    # Check 2011-2023 class-by-class dLL for +lstarts, +cmp_z_yr, +cmp_z_p3, +cmp_zyr+lst
    print("\n=== YEAR-BY-YEAR dLL vs LIVE_QB (2011-2023) ===")
    models = {
        "lstarts": ["lp", "rsh", "lstarts"],
        "cmp_f": ["lp", "rsh", "cmp_f"],
        "cmp_z_yr": ["lp", "rsh", "cmp_z_yr"],
        "cmp_z_p3": ["lp", "rsh", "cmp_z_p3"],
        "cmp_zyr+lst": ["lp", "rsh", "cmp_z_yr", "lstarts"],
    }
    preds = {k: loco(qA, v, 20, 0.3)[0] for k, v in models.items()}
    print(f"  {'yr':>4s} {'n':>3s} {'h':>2s} | " + " ".join(f"{k:>11s}" for k in models))
    for y in sorted(qA.yr.unique()):
        m = (qA.yr == y).values
        row = f"  {int(y):4d} {m.sum():3d} {yA[m].sum():2d} | "
        row += " ".join(f"{(ll(yA[m], preds[k][m]) - ll_b[m]).mean():+11.4f}" for k in models)
        print(row)

    # Check if missing cmp_f is driving anything (fit on complete-case only!)
    qAc = qA[qA.cmp_f.notna()].copy().reset_index(drop=True)
    yAc = (qAc.best_two.values >= 20 - 1e-9).astype(int)
    pb_c, _ = loco(qAc, ["lp", "rsh"], 20, 0.3)
    pc_raw, _ = loco(qAc, ["lp", "rsh", "cmp_f"], 20, 0.3)
    pc_zyr, _ = loco(qAc, ["lp", "rsh", "cmp_z_yr"], 20, 0.3)
    pc_zp3, _ = loco(qAc, ["lp", "rsh", "cmp_z_p3"], 20, 0.3)
    pc_both, _ = loco(qAc, ["lp", "rsh", "cmp_z_yr", "lstarts"], 20, 0.3)
    print(f"\n=== COMPLETE-CASE ONLY CHECK (cmp_f notna, n={len(qAc)}, hits={yAc.sum()}) ===")
    print(f"  BASE:       LL={ll(yAc,pb_c).mean():.4f} AUC={roc_auc_score(yAc,pb_c):.3f}")
    print(f"  +cmp_f:     dLL={(ll(yAc,pc_raw)-ll(yAc,pb_c)).mean():+.4f} AUC={roc_auc_score(yAc,pc_raw):.3f}")
    print(f"  +cmp_z_yr:  dLL={(ll(yAc,pc_zyr)-ll(yAc,pb_c)).mean():+.4f} AUC={roc_auc_score(yAc,pc_zyr):.3f}")
    print(f"  +cmp_z_p3:  dLL={(ll(yAc,pc_zp3)-ll(yAc,pb_c)).mean():+.4f} AUC={roc_auc_score(yAc,pc_zp3):.3f}")
    print(f"  +cmp+lst:   dLL={(ll(yAc,pc_both)-ll(yAc,pb_c)).mean():+.4f} AUC={roc_auc_score(yAc,pc_both):.3f}")

    # 200-seed within-class permutation test for cmp_z_yr, lstarts, cmp_z_p3, cmp_z_yr+lstarts
    print("\n=== 100-SEED WITHIN-CLASS PERMUTATION TEST (2011-2023 LOCO, 20+) ===")
    rng = np.random.default_rng(42)
    for nm, perm_cols, full_cols in [
        ("lstarts", ["lstarts"], ["lp", "rsh", "lstarts"]),
        ("cmp_z_yr", ["cmp_z_yr"], ["lp", "rsh", "cmp_z_yr"]),
        ("cmp_z_p3", ["cmp_z_p3"], ["lp", "rsh", "cmp_z_p3"]),
        ("cmp_zyr+lst", ["cmp_z_yr", "lstarts"], ["lp", "rsh", "cmp_z_yr", "lstarts"]),
        ("att_z", ["att_z"], ["lp", "rsh", "att_z"]),
    ]:
        p_real, _ = loco(qA, full_cols, 20, 0.3)
        real_d = (ll(yA, p_real) - ll_b).mean()
        nulls = []
        for _ in range(100):
            d = qA.copy()
            for y in d.yr.unique():
                idx = d.index[d.yr == y].values
                perm = rng.permutation(idx)
                for c in perm_cols:
                    d.loc[idx, c] = qA.loc[perm, c].values
            pp, _ = loco(d, full_cols, 20, 0.3)
            nulls.append((ll(yA, pp) - ll_b).mean())
        nulls = np.array(nulls)
        p_emp = (nulls <= real_d).mean()
        print(f"  {nm:14s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {int((nulls<=real_d).sum())}/100 beat real (p={p_emp:.2f})")

    # Also check WF 2016-2023 with cmp_z_yr vs cmp_z_p3 vs cmp_f vs lstarts
    print("\n=== STRICT WALK-FORWARD 2016-2023 (n=%d, hits=%d) ===" % ((qA.yr>=2016).sum(), yA[(qA.yr>=2016).values].sum()))
    def wf(cols, thr=20, C=0.3):
        ys, ps, pbs = [], [], []
        w = 0
        for y in range(2016, 2024):
            tr = qA[qA.yr < y]
            te = qA[qA.yr == y]
            yy = (te.best_two.values >= thr - 1e-9).astype(int)
            p1, _ = fit_bin(tr, te, cols, thr, C)
            p0, _ = fit_bin(tr, te, ["lp", "rsh"], thr, C)
            if ll(yy, p1).mean() < ll(yy, p0).mean():
                w += 1
            ys.append(yy); ps.append(p1); pbs.append(p0)
        ys = np.concatenate(ys); ps = np.concatenate(ps); pbs = np.concatenate(pbs)
        return (ll(ys, ps) - ll(ys, pbs)).mean(), w, roc_auc_score(ys, ps), brier_score_loss(ys, ps)
    for nm, cols in [("LIVE_QB", ["lp","rsh"]), ("+lstarts", ["lp","rsh","lstarts"]), ("+cmp_f", ["lp","rsh","cmp_f"]), ("+cmp_z_yr", ["lp","rsh","cmp_z_yr"]), ("+cmp_z_p3", ["lp","rsh","cmp_z_p3"]), ("+cmp_c_p3", ["lp","rsh","cmp_c_p3"]), ("+cmp_zyr+lst", ["lp","rsh","cmp_z_yr","lstarts"]), ("+cmp_zp3+lst", ["lp","rsh","cmp_z_p3","lstarts"]), ("+att_z", ["lp","rsh","att_z"])]:
        dl, w, auc, br = wf(cols)
        print(f"  {nm:14s}: WF dLL={dl:+.4f} ({w}/8 yrs) Brier={br:.4f} AUC={auc:.3f}")

    # Finally check what happened in 2005-2010: who are the 2 hits at 20+ and top misses?
    print("\n=== 2005-2010 CHECK (explaining why cmp_z_yr hurt 05-10) ===")
    pO_b, _ = fit_bin(qA, qO, ["lp", "rsh"], 20, 0.3)
    pO_cz, _ = fit_bin(qA, qO, ["lp", "rsh", "cmp_z_yr"], 20, 0.3)
    pO_ls, _ = fit_bin(qA, qO, ["lp", "rsh", "lstarts"], 20, 0.3)
    qO["pb"] = pO_b * 100
    qO["pcz"] = pO_cz * 100
    qO["pls"] = pO_ls * 100
    qO["dl_cz"] = ll(yO20, pO_cz) - ll(yO20, pO_b)
    qO["dl_ls"] = ll(yO20, pO_ls) - ll(yO20, pO_b)
    print("  2005-2010 QBs with best_two >= 16:")
    for _, r in qO[qO.best_two >= 16].sort_values("best_two", ascending=False).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): base={r.pb:4.1f}% cmp_z={r.pcz:4.1f}% lst={r.pls:4.1f}% | cmp={r.cmp_f:.3f} (z={r.cmp_z_yr:+.2f}), starts={np.expm1(r.lstarts):.0f}")
    print("  Top 4 WORST dLL in 2005-2010 for cmp_z_yr:")
    for _, r in qO.sort_values("dl_cz", ascending=False).head(4).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): base={r.pb:4.1f}% cmp_z={r.pcz:4.1f}% lst={r.pls:4.1f}% | dLL_cz={r.dl_cz:+.3f} | cmp={r.cmp_f:.3f} (z={r.cmp_z_yr:+.2f})")

if __name__ == "__main__":
    main()
