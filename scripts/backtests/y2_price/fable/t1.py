"""Independent rebuild of Test 1 from rows_disagreement_test.csv. Classes 2018-2023 only (the file holds no later class)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import t as T_
d = pd.read_csv(sys.argv[1]); assert d.yr.max() <= 2023
POS = ["QB", "RB", "WR", "TE"]; C = sorted(d.yr.unique())
print("rows", len(d), "classes", C, "by pos", d.pos.value_counts().to_dict(), "hits", int(d.hit.sum()))
print("blank value_1yr:", int(d.value_1yr.isna().sum()), " blank value_2yr:", int(d.value_2yr.isna().sum()))
clip = lambda p: np.clip(p, .005, .995); lgt = lambda p: np.log(clip(p) / (1 - clip(p))); ll = lambda y, p: -(y * np.log(clip(p)) + (1 - y) * np.log(1 - clip(p)))
def tr(v): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return f"{v.mean():+.1f} [{v.mean()-h:+.1f}, {v.mean()+h:+.1f}] {int((v>0).sum())}/{len(v)}"
def design(d, extra=None):
    x = np.column_stack([np.ones(len(d)), np.log(d.value_feb) - 7] + [(d.pos == p) * 1.0 for p in POS[1:]]); return x if extra is None else np.column_stack([x, extra])
def ridge_logit(X, y, C=1.0):
    # my own L2 logistic (penalty on slopes, not the intercept), Newton steps; C as sklearn's
    b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) / C; P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b)); g = X.T @ (p - y) + P @ b; H = (X * (p * (1 - p))[:, None]).T @ X + P; s = np.linalg.solve(H, g); b -= s
        if np.abs(s).max() < 1e-10: break
    return b
def held(d, X, C=1.0):
    p = np.zeros(len(d))
    for c in C_:
        m = (d.yr == c).values; b = ridge_logit(X[~m], d.hit.values[~m], C); p[m] = 1 / (1 + np.exp(-X[m] @ b))
    return p
C_ = C
price = held(d, design(d)); print("my price odds v the file's: max abs diff", np.abs(price - d.price_odds).max().round(4))
ours = d.ours_raw / 100; gap = 100 * (ours - price); print("my gap v the file's: max abs diff", np.abs(gap - d.gap).max().round(3))
both = held(d, design(d, lgt(ours)))
a = 1000 * (ll(d.hit, price) - ll(d.hit, both)); print("MAIN A rebuilt:", tr(a.groupby(d.yr).mean().values), " by class", a.groupby(d.yr).mean().round(1).to_dict())
def expected(d, y):
    X = design(d); e = np.zeros(len(d))
    for c in C:
        m = (d.yr == c).values; r = sm.GLM(y[~m] / 1000, X[~m], family=sm.families.Poisson()).fit(); e[m] = np.exp(X[m] @ r.params) * 1000
    return e
z = d.value_1yr.fillna(0).values; e = expected(d, z); print("my expected v the file's: max rel diff", np.abs(e / d.expected - 1).max().round(4))
def B(gap, z, e, cut=10, d=d):
    out = []
    for c in C:
        a, b = ((d.yr == c) & (gap >= cut)).values, ((d.yr == c) & (gap <= -cut)).values
        if a.any() and b.any(): out.append((100 * (z[a].sum() / e[a].sum() - 1), 100 * (z[b].sum() / e[b].sum() - 1), a.sum(), b.sum()))
    return np.array(out)
b = B(gap, z, e); print("MAIN B rebuilt:", tr(b[:, 0] - b[:, 1]), " MORE", b[:, 0].round(0), "LESS", b[:, 1].round(0), "n", b[:, 2:].astype(int).tolist())
print("   by class diff:", (b[:, 0] - b[:, 1]).round(0))
d["price"], d["ours"], d["gapm"], d["e"], d["z"] = price, ours, gap, e, z
d.to_pickle(sys.argv[2])
