"""Lab 44, N3 variations V1-V4 (Gemini's list, filed before any run: see the README / results log). The shipped RB
fit (rbte_model.calibrated, unchanged); each variation adds one column (V2 replaces rs). Bar: 15+ held-out log loss
better with the 98.75th percentile of 5,000 class resamples below zero, better walk-forward 2016+, not worse at 12+."""
import os, pickle
import numpy as np, pandas as pd
import l44_common as C

B5 = 5000
RNG = np.random.default_rng(4401)
HERE = os.path.dirname(os.path.abspath(__file__))
w = C.frames()["RB"]
S = pickle.load(open(os.path.join(HERE, "seasons44.pkl"), "rb"))
age = w.draft_age.astype(float).values
young23 = np.maximum(0, 23.0 - age)


def v3col():
    out = []
    for r in w.itertuples():
        ss = [s for s in S.get((r.name, int(r.yr)), []) if s["games"] >= 6 and s.get("age") is not None and np.isfinite(s["age"])]
        out.append(max(s["rshare"] * max(0.0, 22.0 - s["age"]) for s in ss) if ss else np.nan)
    return np.array(out)


VARS = {
    "V1": ("youth x best reception share, added", lambda: young23 * w.best_rec_share.astype(float).values, False),
    "V2": ("age-weighted best reception share, replacing rs", lambda: w.best_rec_share.astype(float).values * (1 + 0.5 * young23), True),
    "V3": ("peak young-season reception share (age at that season), added", v3col, False),
    "V4": ("youth x best receiving-yard share, added", lambda: young23 * w.best_yard_share.astype(float).values, False),
}


def odds(cols, tr, te):
    X = np.column_stack(cols).astype(float)
    b2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan)
    ys = [w.up.astype(float).values, w.safe.astype(float).values]
    (a, b), _, _, _ = C.RB.calibrated(X, b2, w.yr.values.astype(int), ys, tr, te)
    return a, b


def held(cols, walk_from=None):
    yrs = w.yr.values.astype(int)
    h, s = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        if walk_from is not None and yr < walk_from:
            continue
        te = yrs == yr
        tr = (yrs < yr) if walk_from is not None else (yrs != yr)
        h[te], s[te] = odds(cols, tr, te)
    return h, s


def cmp(base, new, ycol):
    y = w[ycol].astype(float).values
    k = ~np.isnan(base) & ~np.isnan(new)
    d = pd.DataFrame({"yr": w.yr.values[k], "b": C.ll(base[k], y[k]), "n": C.ll(new[k], y[k])})
    per, cnt = d.groupby("yr")[["b", "n"]].sum(), d.groupby("yr").size()
    yrs = per.index.values
    draws = np.array([(lambda p: (per.loc[p, "n"].sum() - per.loc[p, "b"].sum()) / cnt.loc[p].sum())(RNG.choice(yrs, len(yrs), replace=True)) for _ in range(B5)])
    return ((per.n.sum() - per.b.sum()) / cnt.sum(), np.percentile(draws, 1.25), np.percentile(draws, 98.75),
            int((per.n < per.b - 1e-12).sum()), len(yrs), per.b.sum() / cnt.sum())


base_cols = [w.log_pick.values, w.rs.values, w.nf_d3.values]
print(f"missing: best_rec_share {int(w.best_rec_share.isna().sum())} of {len(w)}; rs (rb-rs.csv) {int(w.rs.isna().sum())}; "
      f"draft_age {int(w.draft_age.isna().sum())}; best_yard_share {int(w.best_yard_share.isna().sum())}; V3 {int(np.isnan(v3col()).sum())}")
BH, BS = held(base_cols); WH, WS = held(base_cols, 2016)
for name, (label, mk, swap) in VARS.items():
    col = mk()
    cols = [w.log_pick.values, col, w.nf_d3.values] if swap else base_cols + [col]
    nh, ns = held(cols); wh, ws = held(cols, 2016)
    full = np.ones(len(w), bool)
    # the fitted direction on all settled classes (ridge coefficient on the new column, standardised)
    X = np.column_stack(cols).astype(float); st = C.RB.zfit(X)
    from sklearn.linear_model import Ridge
    b2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan); k = ~np.isnan(b2)
    coef = Ridge(alpha=5).fit(C.RB.zapp(X[k], C.RB.zfit(X[k])), b2[k]).coef_[1 if swap else 3]
    print(f"\n=== {name}: {label}  (ridge coefficient on it, all settled classes: {coef:+.3f}) ===")
    r = {}
    for view, b, n, yc, lab in (("held out", BH, nh, "up", "15+"), ("held out", BS, ns, "safe", "12+"),
                                ("walk-forward 2016+", WH, wh, "up", "15+"), ("walk-forward 2016+", WS, ws, "safe", "12+")):
        d, lo, hi, better, nc, b0 = cmp(b, n, yc)
        y = w[yc].astype(float).values
        r[(view, lab)] = (d, hi)
        print(f"{view:>18} {lab}: log loss {b0:.4f} -> {b0 + d:.4f}  change {d:+.4f} (97.5% {lo:+.4f} to {hi:+.4f}), "
              f"better in {better} of {nc}; AUC {C.auc(b, y):.3f} -> {C.auc(n, y):.3f}")
    ok = r[("held out", "15+")][1] < 0 and r[("walk-forward 2016+", "15+")][0] < 0 and r[("held out", "12+")][0] <= 0
    print(f"BAR (15+ held out 98.75th pct < 0, walk-forward better, 12+ not worse): {'PASS (a lead: February confirms)' if ok else 'not shown better'}")
