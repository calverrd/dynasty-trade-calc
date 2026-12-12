"""Lab 45: four one-column swaps for early_breakout in the WR prospect model (Gemini's list; plan filed before any run).
Step 0 reproduces data/predraft-wr.json; then V1-V4 against the shipped fit. Needs seasons45_wr.pkl (l45_seasons_wr.py)."""
import json, os, pickle, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import wr_model as WR  # noqa: E402

RNG = np.random.default_rng(4501)
B5 = 5000
ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
w = ds[(ds.pos == "WR") & ds.pick.notna() & ds.up.notna()].copy().reset_index(drop=True)
w["eb"] = (w.breakout_age.fillna(21.5) <= 20.0).astype(float)
yrs = w.yr.values.astype(int)
S = pickle.load(open(os.path.join(HERE, "seasons45_wr.pkl"), "rb"))
SEAS = [[s for s in S.get((r.name, int(r.yr)), []) if s["games"] >= 6 and s.get("age") is not None and np.isfinite(s["age"])] for r in w.itertuples()]


def fitpred(X, y, tr, te):
    med = np.nanmedian(X[tr], 0)
    Xf = np.where(np.isnan(X), med, X)
    m, mu, sd = WR.fit(Xf[tr], y[tr].astype(int))
    return m.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100


def col_v1v2(key_num, key_den):
    def f(tr):
        xs, ys = [], []
        for ss, t in zip(SEAS, tr):
            if t:
                for s in ss:
                    if s[key_den] > 0:
                        xs.append(s["age"]); ys.append(s[key_num] / s[key_den])
        b, a = np.polyfit(xs, ys, 1)
        return np.array([max([s[key_num] / s[key_den] - (a + b * s["age"]) for s in ss if s[key_den] > 0] or [np.nan]) for ss in SEAS])
    return f


def col_v3(tr):
    ba = w.breakout_age.astype(float).values
    found = ~np.isnan(ba) & (ba < 23.9)
    a = np.clip(ba, 18.5, 22.5)
    mu = a[found & tr].mean()
    return np.where(found, mu - a, 0.0)


def col_v4(tr):
    return -w.draft_age.astype(float).values


VARS = {"V1": ("peak age-adjusted rec yards per team pass attempt", col_v1v2("rec", "tpa")),
        "V2": ("peak age-adjusted receiving-yard share", col_v1v2("rec", "trec")),
        "V3": ("continuous breakout age, neutral for none found / no data", col_v3),
        "V4": ("-draft age", col_v4)}


def held(extra=None, base=("log_rank", "early_declare", "eb"), walk_from=None):
    """extra: f(train_mask) -> column replacing eb (fold-specific); base: the columns kept."""
    p14, p12 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        if walk_from is not None and yr < walk_from:
            continue
        te = yrs == yr
        tr = (yrs < yr) if walk_from is not None else (yrs != yr)
        cols = [w[c].astype(float).values for c in base] + ([extra(tr)] if extra else [])
        X = np.column_stack(cols)
        p14[te] = fitpred(X, w.up.values, tr, te)
        p12[te] = fitpred(X, w.safe.values, tr, te)
    return np.minimum(p14, p12), p12


def ll(p, y):
    p = np.clip(p / 100, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def cmp(base, new, ycol, lo_q=1.25, hi_q=98.75):
    y = w[ycol].astype(float).values
    k = ~np.isnan(base) & ~np.isnan(new)
    d = pd.DataFrame({"yr": yrs[k], "b": ll(base[k], y[k]), "n": ll(new[k], y[k])})
    per, cnt = d.groupby("yr")[["b", "n"]].sum(), d.groupby("yr").size()
    cl = per.index.values
    dr = np.array([(per.loc[p, "n"].sum() - per.loc[p, "b"].sum()) / cnt.loc[p].sum() for p in (RNG.choice(cl, len(cl), replace=True) for _ in range(B5))])
    return ((per.n.sum() - per.b.sum()) / cnt.sum(), np.percentile(dr, lo_q), np.percentile(dr, hi_q), int((per.n < per.b - 1e-12).sum()), len(cl), per.b.sum() / cnt.sum())


def auc(p, y):
    k = ~np.isnan(p); p, y = p[k], y[k]; pos, neg = p[y == 1], p[y == 0]
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


if __name__ == "__main__":
    # step 0: reproduce the shipped held-out odds
    b14, b12 = held()
    d = json.load(open(os.path.join(ROOT, "data", "predraft-wr.json"))); fi = d["fields"]
    J = {(WR.norm(r[fi.index("n")]), int(r[fi.index("yr")])): r for r in d["rows"] if r[fi.index("oof")] == 1}
    diffs = [abs(round(v, 1) - J[(WR.norm(r.name), int(r.yr))][fi.index(k)]) for i, r in enumerate(w.itertuples())
             for v, k in ((b14[i], "p14"), (b12[i], "p12")) if (WR.norm(r.name), int(r.yr)) in J]
    print(f"step 0: {len(w)} settled drafted WRs, {len(diffs) // 2} matched; max |diff| {max(diffs):.2f}; within 0.1: {np.mean(np.array(diffs) <= 0.1001):.1%}")
    if max(diffs) > 0.11:
        sys.exit("step 0 failed: the replica does not reproduce the file; stopping before any test")
    print(f"seasons: {sum(1 for s in SEAS if s)} of {len(w)} WRs have a 6+ game season with a known age")
    wb14, wb12 = held(walk_from=2016)
    two14, _ = held(base=("log_rank", "early_declare"), walk_from=2016)
    y14 = w.up.astype(float).values
    for name, (label, f) in VARS.items():
        n14, n12 = held(f, base=("log_rank", "early_declare"))
        w14, w12 = held(f, base=("log_rank", "early_declare"), walk_from=2016)
        full = f(np.ones(len(w), bool))
        cov = np.corrcoef(np.nan_to_num(full, nan=np.nanmedian(full)), w.eb.values)[0, 1]
        print(f"\n=== {name}: {label} (in place of early_breakout; correlation with the cutoff flag {cov:+.2f}) ===")
        r = {}
        for view, b, n, yc, lab in (("held out", b14, n14, "up", "14+"), ("held out", b12, n12, "safe", "12+"),
                                    ("walk-forward 2016+", wb14, w14, "up", "14+"), ("walk-forward 2016+", wb12, w12, "safe", "12+")):
            dd, lo, hi, better, nc, b0 = cmp(b, n, yc)
            r[(view, lab)] = (dd, hi)
            print(f"{view:>18} {lab}: log loss {b0:.4f} -> {b0 + dd:.4f}  change {dd:+.4f} (97.5% {lo:+.4f} to {hi:+.4f}), better in {better} of {nc}; "
                  f"AUC {auc(b, w[yc].astype(float).values):.3f} -> {auc(n, w[yc].astype(float).values):.3f}")
        dd, lo, hi, better, nc, b0 = cmp(two14, w14, "up", 5, 95)
        print(f"  diagnostic: walk-forward 14+ against log_rank + early_declare alone: {b0:.4f} -> {b0 + dd:.4f}  change {dd:+.4f} (90% {lo:+.4f} to {hi:+.4f}), better in {better} of {nc}")
        ok = r[("held out", "14+")][1] < 0 and r[("walk-forward 2016+", "14+")][0] < 0 and r[("held out", "12+")][0] <= 0
        print(f"BAR (14+ held out 98.75th pct < 0, walk-forward better, 12+ not worse): {'PASS (a lead: February confirms)' if ok else 'not shown better'}")
    dd, lo, hi, better, nc, b0 = cmp(two14, wb14, "up", 5, 95)
    print(f"\nfor reference: the shipped cutoff against log_rank + early_declare alone, walk-forward 14+: change {dd:+.4f} (90% {lo:+.4f} to {hi:+.4f})")
