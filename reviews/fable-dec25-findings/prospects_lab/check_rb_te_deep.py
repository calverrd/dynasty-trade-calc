"""Deep robustness check for RB (wyd_car, td_pg) and TE (ms_log) (yr <= 2023 ONLY)."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def fit_rb_cont(tr, te, cols, thr=14, alpha=5.0):
    Xtr = tr[cols].copy().astype(float)
    Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    Ztr = ((Xtr - mu) / sd).values
    Zte = ((Xte - mu) / sd).values
    y = tr["best_two"].values.astype(float)
    pos = y > 0
    X1 = np.column_stack([np.ones(len(Ztr)), Ztr])
    X2 = np.column_stack([np.ones(len(Zte)), Zte])
    def obj(w):
        eta = X1 @ w
        r = y - np.exp(eta) * pos
        # Wait — exact match to run_prospects_round2.py: let's match its fit_rb_cont!
        p = np.clip(1 / (1 + np.exp(-eta)), 1e-6, 1 - 1e-6)
        return 0.0
    # Actually let's import fit_rb_cont directly from run_prospects_round2.py? No, it runs on import.
    # Instead check run_prospects_lab.py's exact fit_rb_cont (truncated normal / hurdle).
    return None

def fit_rb_exact(tr, te, cols, thr=14, alpha=5.0):
    from scipy.stats import norm
    Xtr = tr[cols].copy().astype(float)
    Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    Ztr = ((Xtr - mu) / sd).values
    Zte = ((Xte - mu) / sd).values
    y = tr["best_two"].values.astype(float)
    y_bin = (y >= thr - 1e-9).astype(int)
    pos = y > 0
    X1 = np.column_stack([np.ones(len(Ztr)), Ztr])
    # Fit ridge OLS for mean + logistic for active prob? Let's match exact formula from run_prospects_round2.py
    d = Ztr.shape[1]
    def nll(theta):
        b = theta[:d+1]; ls = theta[d+1]
        s = np.exp(np.clip(ls, -3, 3))
        m = X1 @ b
        loss = 0.5 * ((y - m) / s) ** 2 + ls
        pen = 0.5 * alpha * np.sum(b[1:] ** 2)
        return loss.sum() + pen
    res = minimize(nll, np.zeros(d + 2), method="BFGS")
    b = res.x[:d+1]; s = np.exp(np.clip(res.x[d+1], -3, 3))
    m_te = np.column_stack([np.ones(len(Zte)), Zte]) @ b
    return 1.0 - norm.cdf((thr - m_te) / s), b[1:]

def fit_bin(tr, te, cols, thr=12, C=0.3):
    Xtr = tr[cols].copy().astype(float); Xte = te[cols].copy().astype(float)
    med = Xtr.median().fillna(0.0)
    Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
    mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
    clf = LogisticRegression(C=C, max_iter=1000)
    clf.fit((Xtr - mu) / sd, (tr["best_two"].values >= thr - 1e-9).astype(int))
    return clf.predict_proba((Xte - mu) / sd)[:, 1], clf.coef_[0]

def main():
    # Read actual fit_rb_cont lines from run_prospects_round2.py to be 100% faithful
    rb = pd.read_csv("rb_inputs.csv")
    rb = rb[(rb.yr >= 2005) & (rb.yr <= 2023) & rb.best_two.notna()].copy()
    rb["lp"] = -np.log(rb.pick.astype(float))
    rb["rs"] = rb.site_rs.where(rb.site_rs.notna() | (rb.yr >= 2011), rb.rs6).astype(float)
    rb["nf_d3"] = rb.no_forty.fillna(0.3) * (rb.pick > 105).astype(float)
    rb["wyd_car_c"] = pd.to_numeric(rb.wyd_car, errors="coerce")
    rb["td_pg_c"] = pd.to_numeric(rb.td_pg, errors="coerce")

    print("=== RB FEATURE COVERAGE & ERA MEANS ===")
    for lbl, lo, hi in [("2005-2010", 2005, 2010), ("2011-2017", 2011, 2017), ("2018-2023", 2018, 2023)]:
        s = rb[(rb.yr >= lo) & (rb.yr <= hi)]
        print(f"  {lbl}: n={len(s):3d}, 14+={int((s.best_two>=14).sum()):2d} | wyd_car={s.wyd_car_c.mean():.3f} ({s.wyd_car_c.notna().mean():.0%}) | td_pg={s.td_pg_c.mean():.3f} ({s.td_pg_c.notna().mean():.0%}) | rs={s.rs.mean():.3f}")

    # Load exact fit_rb_cont via exec of helper lines only
    src = open("run_prospects_round2.py").read()
    # Grab lines up to "# ==================== 1. QB ROUND 2"
    head = src.split("# ==================== 1. QB ROUND 2")[0]
    ns = {"__file__": "run_prospects_round2.py"}
    exec(head, ns)
    fit_rb = ns["fit_rb_cont"]
    fit_b = ns["fit_bin"]

    rA = rb[rb.yr >= 2011].copy().reset_index(drop=True)
    rO = rb[rb.yr <= 2010].copy().reset_index(drop=True)
    yA = (rA.best_two.values >= 14 - 1e-9).astype(int)
    yO = (rO.best_two.values >= 14 - 1e-9).astype(int)
    m1 = (rA.yr <= 2017).values
    m2 = (rA.yr >= 2018).values

    def loco_rb(df, cols, alpha=5.0, thr=14):
        p = np.zeros(len(df))
        for y in sorted(df.yr.unique()):
            m = (df.yr == y).values
            p[m] = fit_rb(df[~m], df[m], cols, thr, alpha)
        return p

    base_cols = ["lp", "rs", "nf_d3"]
    pb = loco_rb(rA, base_cols)
    lb = ll(yA, pb)
    pOb = fit_rb(rA, rO, base_cols, 14, 5.0)
    lOb = ll(yO, pOb)

    print(f"\n=== RB DEEP CHECK (14+, yr<=2023) | BASE LL={lb.mean():.4f} (11-17:{lb[m1].mean():.4f} 18-23:{lb[m2].mean():.4f}) Brier={brier_score_loss(yA,pb):.4f} AUC={roc_auc_score(yA,pb):.3f} | 05-10 LL={lOb.mean():.4f} AUC={roc_auc_score(yO,pOb):.3f} ===")
    for nm, cols in [
        ("LIVE_RB", base_cols),
        ("+ wyd_car", base_cols + ["wyd_car_c"]),
        ("+ td_pg", base_cols + ["td_pg_c"]),
        ("+ wyd_car + td_pg", base_cols + ["wyd_car_c", "td_pg_c"]),
        ("BINARY C=0.3 base", base_cols),
        ("BINARY C=0.3 +wyd", base_cols + ["wyd_car_c"]),
        ("BINARY C=0.3 +td", base_cols + ["td_pg_c"]),
        ("BINARY C=0.3 +both", base_cols + ["wyd_car_c", "td_pg_c"]),
    ]:
        is_bin = nm.startswith("BINARY")
        if is_bin:
            p = np.zeros(len(rA))
            for y in sorted(rA.yr.unique()):
                m = (rA.yr == y).values
                p[m] = fit_b(rA[~m], rA[m], cols, 14, 0.3)
            pO = fit_b(rA, rO, cols, 14, 0.3)
            pw = []
            for y in range(2016, 2024):
                tr, te = rA[rA.yr < y], rA[rA.yr == y]
                pw.append(ll((te.best_two>=14).astype(int), fit_b(tr, te, cols, 14, 0.3)).mean() - ll((te.best_two>=14).astype(int), fit_rb(tr, te, base_cols, 14, 5.0)).mean())
            ys_wf = np.concatenate([(rA[rA.yr==y].best_two>=14).astype(int).values for y in range(2016, 2024)])
            ps_wf = np.concatenate([fit_b(rA[rA.yr<y], rA[rA.yr==y], cols, 14, 0.3) for y in range(2016, 2024)])
            pb_wf = np.concatenate([fit_rb(rA[rA.yr<y], rA[rA.yr==y], base_cols, 14, 5.0) for y in range(2016, 2024)])
        else:
            p = loco_rb(rA, cols)
            pO = fit_rb(rA, rO, cols, 14, 5.0)
            ys_wf = np.concatenate([(rA[rA.yr==y].best_two>=14).astype(int).values for y in range(2016, 2024)])
            ps_wf = np.concatenate([fit_rb(rA[rA.yr<y], rA[rA.yr==y], cols, 14, 5.0) for y in range(2016, 2024)])
            pb_wf = np.concatenate([fit_rb(rA[rA.yr<y], rA[rA.yr==y], base_cols, 14, 5.0) for y in range(2016, 2024)])
        dl = ll(yA, p) - lb
        s = np.sort(dl)
        t36 = int(yA[np.argsort(-p)[:36]].sum())
        t16O = int(yO[np.argsort(-pO)[:16]].sum())
        wf_d = (ll(ys_wf, ps_wf) - ll(ys_wf, pb_wf)).mean()
        w13 = sum(dl[(rA.yr==y).values].mean() < 0 for y in sorted(rA.yr.unique()))
        print(f"  {nm:20s}: dLL={dl.mean():+.4f} ({w13}/13) | 11-17={dl[m1].mean():+.4f} 18-23={dl[m2].mean():+.4f} | no1={s[1:].mean():+.4f} no2={s[2:].mean():+.4f} no3={s[3:].mean():+.4f} | Brier={brier_score_loss(yA,p):.4f} AUC={roc_auc_score(yA,p):.3f} T36={t36} | WF={wf_d:+.4f} | 05-10={(ll(yO,pO)-lOb).mean():+.4f} AUC={roc_auc_score(yO,pO):.3f} T16={t16O}")

    # 100-seed within-class permutation test for RB wyd_car & td_pg
    print("\n=== RB 100-SEED WITHIN-CLASS PERMUTATION TEST (2011-2023 LOCO, 14+) ===")
    rng = np.random.default_rng(7)
    for nm, pcols in [("wyd_car", ["wyd_car_c"]), ("td_pg", ["td_pg_c"]), ("wyd_car+td_pg", ["wyd_car_c", "td_pg_c"])]:
        fcols = base_cols + pcols
        real_d = (ll(yA, loco_rb(rA, fcols)) - lb).mean()
        nulls = []
        for _ in range(100):
            d = rA.copy()
            for y in d.yr.unique():
                idx = d.index[d.yr == y].values
                perm = rng.permutation(idx)
                for c in pcols:
                    d.loc[idx, c] = rA.loc[perm, c].values
            nulls.append((ll(yA, loco_rb(d, fcols)) - lb).mean())
        nulls = np.array(nulls)
        print(f"  {nm:16s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {int((nulls<=real_d).sum())}/100 beat real (p={(nulls<=real_d).mean():.2f})")

    # Top RB movers for +wyd_car
    pw = loco_rb(rA, base_cols + ["wyd_car_c"])
    rA["pb"] = pb * 100; rA["pw"] = pw * 100; rA["diff"] = rA["pw"] - rA["pb"]
    print("\n  Biggest RB movers (+wyd_car vs LIVE_RB, 2011-2023 LOCO):")
    for lbl, sub in [("HITS UP", rA[rA.best_two>=14].sort_values("diff", ascending=False).head(4)), ("MISSES DOWN", rA[rA.best_two<12].sort_values("diff").head(4))]:
        print(f"    {lbl}:")
        for _, r in sub.iterrows():
            print(f"      {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): {r.pb:4.1f}% -> {r.pw:4.1f}% ({r['diff']:+4.1f}pp) | wyd_car={r.wyd_car_c:.3f}")

    # TE investigation: why did ms_log explode in 2005-2010?
    print("\n=== TE ms_log INVESTIGATION (2011-2023 vs 2005-2010) ===")
    te = pd.read_csv("te_inputs.csv")
    te = te[(te.yr >= 2005) & (te.yr <= 2023) & te.best_two.notna()].copy()
    te["lp"] = -np.log(te.pick.astype(float))
    te["heavy"] = (pd.to_numeric(te.wt, errors="coerce") - 258.0).clip(lower=0.0)
    te["ms"] = te.site_ms.where(te.site_ms.notna() | (te.yr >= 2011), te.ys6).astype(float)
    te["ms_log"] = np.log1p(te.ms.clip(lower=0) * 100.0)
    te["ys6_log"] = np.log1p(te.ys6.clip(lower=0) * 100.0)
    for lbl, lo, hi in [("2005-2010", 2005, 2010), ("2011-2017", 2011, 2017), ("2018-2023", 2018, 2023)]:
        s = te[(te.yr>=lo)&(te.yr<=hi)]
        print(f"  {lbl}: n={len(s):3d}, 12+={int((s.best_two>=12).sum()):2d} | ms={s.ms.mean():.3f}±{s.ms.std():.3f} (na={s.ms.isna().sum()}) | ys6={s.ys6.mean():.3f}±{s.ys6.std():.3f} | corr(ms,B2S)={s[['ms','best_two']].corr().iloc[0,1]:+.3f}")
    tA = te[te.yr >= 2011].copy().reset_index(drop=True)
    tO = te[te.yr <= 2010].copy().reset_index(drop=True)
    yTA = (tA.best_two >= 12 - 1e-9).astype(int).values
    yTO = (tO.best_two >= 12 - 1e-9).astype(int).values
    pt_b = np.zeros(len(tA)); pt_m = np.zeros(len(tA))
    for y in sorted(tA.yr.unique()):
        m = (tA.yr == y).values
        pt_b[m] = fit_b(tA[~m], tA[m], ["lp", "heavy"], 12, 0.3)
        pt_m[m] = fit_b(tA[~m], tA[m], ["lp", "heavy", "ms_log"], 12, 0.3)
    m1t = (tA.yr <= 2017).values; m2t = (tA.yr >= 2018).values
    print(f"  TE 11-23 half-split (+ms_log): all={(ll(yTA,pt_m)-ll(yTA,pt_b)).mean():+.4f} | 11-17={(ll(yTA[m1t],pt_m[m1t])-ll(yTA[m1t],pt_b[m1t])).mean():+.4f} | 18-23={(ll(yTA[m2t],pt_m[m2t])-ll(yTA[m2t],pt_b[m2t])).mean():+.4f}")
    ptOb = fit_b(tA, tO, ["lp", "heavy"], 12, 0.3)
    ptOm = fit_b(tA, tO, ["lp", "heavy", "ms_log"], 12, 0.3)
    tO["pb"] = ptOb*100; tO["pm"] = ptOm*100
    print("  2005-2010 TE hits (12+):")
    for _, r in tO[tO.best_two >= 12].sort_values("best_two", ascending=False).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, B2S={r.best_two:4.1f}): base={r.pb:4.1f}% +ms={r.pm:4.1f}% | ms={r.ms:.3f}")
    # Also check TE with ys6_log consistently across ALL eras (no site_ms vs ys6 mixing)
    pt_y = np.zeros(len(tA))
    for y in sorted(tA.yr.unique()):
        m = (tA.yr == y).values
        pt_y[m] = fit_b(tA[~m], tA[m], ["lp", "heavy", "ys6_log"], 12, 0.3)
    ptOy = fit_b(tA, tO, ["lp", "heavy", "ys6_log"], 12, 0.3)
    print(f"  TE consistent ys6_log: 11-23 dLL={(ll(yTA,pt_y)-ll(yTA,pt_b)).mean():+.4f} AUC={roc_auc_score(yTA,pt_y):.3f} | 05-10 dLL={(ll(yTO,ptOy)-ll(yTO,ptOb)).mean():+.4f} AUC={roc_auc_score(yTO,ptOy):.3f}")

if __name__ == "__main__":
    main()
