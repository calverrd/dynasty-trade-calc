"""Lab 44 shared code: the shipped RB and TE prospect fits (scripts/predraft/rbte_model.py, reused), held-out scoring,
and class resampling. See lab44_plan (written before any run) for the tests and the pass rule."""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import rbte_model as RB  # noqa: E402

RNG = np.random.default_rng(44)
B = 2000


def frames():
    ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
    out = {}
    for pos in ("RB", "TE"):
        w = ds[(ds.pos == pos) & ds.pick.notna() & ds.up.notna()].copy().reset_index(drop=True)
        w["ep"] = w.pick
        w["log_pick"] = np.log(w.pick.astype(float))
        key = w.name.map(RB.norm) + "|" + w.yr.astype(int).astype(str)
        if pos == "RB":
            rsh = pd.read_csv(os.path.join(ROOT, "data", "rb-rs.csv"))
            w["rs"] = key.map(dict(zip(rsh.name.map(RB.norm) + "|" + rsh.yr.astype(str), rsh.rs)))
            w["nf_d3"] = w.no_forty.astype(float) * (w.pick.astype(float) > RB.D3_FROM).astype(float)
        else:
            msh = pd.read_csv(os.path.join(ROOT, "data", "te-ms.csv"))
            w["ms"] = key.map(dict(zip(msh.name.map(RB.norm) + "|" + msh.yr.astype(str), msh.ms)))
        out[pos] = w
    return out


# ---------------------------------------------------------------- RB: the shipped ridge + calibration, extra columns allowed
def rb_odds(w, extra=(), train_mask=None, test_mask=None):
    """P(15+), P(12+) for test rows from a fit on train rows (RB.calibrated, unchanged). extra: callables
    f(w, train_mask) -> column (thresholds from the training rows only)."""
    cols = [w.log_pick.values, w.rs.values, w.nf_d3.values] + [f(w, train_mask) for f in extra]
    X = np.column_stack(cols).astype(float)
    # as shipped: rows from a class newer than the newest class with a best-two value stay out of the ridge (NaN)
    b2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan)
    yrs = w.yr.values.astype(int)
    ys = [w.up.astype(float).values, w.safe.astype(float).values]
    (a, b), _, _, _ = RB.calibrated(X, b2, yrs, ys, train_mask, test_mask)
    return a, b


# ---------------------------------------------------------------- TE: the shipped direct logistic, extra columns allowed
def te_fitp(X, y, tr, te):
    med = np.nanmedian(X[tr], 0)
    Xf = np.where(np.isnan(X), med, X)
    mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
    lr = LogisticRegression(C=RB.TE_C, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int))
    return lr.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100


def te_odds(w, extra=(), train_mask=None, test_mask=None):
    heavy = (w.wt.astype(float) - RB.TE_HEAVY).clip(lower=0).values
    cap = w.ms.astype(float).clip(upper=RB.TE_CAP).values
    ex = [f(w, train_mask) for f in extra]
    X12 = np.column_stack([w.log_pick.values, heavy] + ex)
    X17 = np.column_stack([w.log_pick.values, heavy, cap] + ex)
    p12 = te_fitp(X12, w.safe.astype(float).values, train_mask, test_mask)
    p17 = te_fitp(X17, w.up.astype(float).values, train_mask, test_mask)
    return p12, np.minimum(p17, p12)   # the shipped clamp: 17+ can't be likelier than 12+


def held_out(w, fn, extra=(), walk_from=None):
    """Each class held out (walk_from=None) or walk-forward from that class on (train on earlier classes only).
    Returns (headline odds, second odds) arrays (NaN where not scored)."""
    yrs = w.yr.values.astype(int)
    h, s = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        if walk_from is not None and yr < walk_from:
            continue
        te = yrs == yr
        tr = (yrs < yr) if walk_from is not None else (yrs != yr)
        a, b = fn(w, extra, tr, te)
        h[te], s[te] = a, b
    return h, s


def ll(p, y):
    p = np.clip(p / 100, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def compare(w, base, new, ycol):
    """Log loss change new - base (negative = better), 90% range by resampling classes, classes better."""
    y = w[ycol].astype(float).values
    k = ~np.isnan(base) & ~np.isnan(new)
    d = pd.DataFrame({"yr": w.yr.values[k], "b": ll(base[k], y[k]), "n": ll(new[k], y[k])})
    per = d.groupby("yr")[["b", "n"]].sum()
    cnt = d.groupby("yr").size()
    yrs = per.index.values
    draws = []
    for _ in range(B):
        pick = RNG.choice(yrs, len(yrs), replace=True)
        draws.append((per.loc[pick, "n"].sum() - per.loc[pick, "b"].sum()) / cnt.loc[pick].sum())
    delta = (per.n.sum() - per.b.sum()) / cnt.sum()
    better = int((per.n < per.b - 1e-12).sum())
    return delta, np.percentile(draws, 5), np.percentile(draws, 95), better, len(yrs), per.b.sum() / cnt.sum()


def auc(p, y):
    k = ~np.isnan(p)
    p, y = p[k], y[k]
    pos, neg = p[y == 1], p[y == 0]
    if not len(pos) or not len(neg):
        return np.nan
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())
