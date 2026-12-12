import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression, QuantileRegressor
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
exec(open('build.py').read().split("dp = pd.read_csv")[0])
D = pd.read_pickle('qb_rows.pkl')
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))
D['pdl'] = lg(D.ph.astype(float)); kk = D.k.clip(lower=1); D['A'] = D.gp / kk; D['t'] = D.k / 17; D['ppg'] = D.pts / D.gp.clip(lower=1)
def X_(d, cols):
    X = d[cols].astype(float).copy(); t = d.t.values
    for c in cols: X[c + '_t'] = X[c] * t
    X['t'], X['t2'] = t, t * t
    return X.values
cols = ['pdl', 'ppg', 'A']
H = D[D.done & (D.gp >= 2) & D.ph.notna()].reset_index(drop=True)
N = D[(D.yr >= 2024) & (D.gp >= 2) & D.ph.notna()].reset_index(drop=True)
X = X_(H, cols); mu, sd = X.mean(0), X.std(0) + 1e-9
res = {}
for mark in (20, 16):
    m = LogisticRegression(C=0.3, max_iter=5000).fit((X - mu) / sd, (H.best >= mark).astype(int))
    res[mark] = m.predict_proba((X_(N, cols) - mu) / sd)[:, 1]
N['p20'], N['p16'] = 100 * np.minimum(res[20], res[16]), 100 * res[16]
# projected best Year 2-3 PPG (median), held out by class, vs pre-draft-only median
def lq(cols_):
    p = np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        tr, te = (H.yr != c).values, (H.yr == c).values
        Xa = X_(H[tr], cols_); mu_, sd_ = Xa.mean(0), Xa.std(0) + 1e-9
        q = QuantileRegressor(quantile=.5, alpha=.01, solver='highs').fit((Xa - mu_) / sd_, H.best[tr])
        p[te] = np.clip(q.predict((X_(H[te], cols_) - mu_) / sd_), 0, None)
    return p
fin = (H.k == H.groupby('gid').k.transform('max')).values
pa, pp = lq(cols), lq(['pdl'])
print(f'projected best Y2-3 PPG, season end, held out ({fin.sum()} QBs): MAE {np.mean(np.abs(pa[fin]-H.best[fin])):.2f} vs pre-draft only {np.mean(np.abs(pp[fin]-H.best[fin])):.2f}; median-only {np.mean(np.abs(H.best[fin].median()-H.best[fin])):.2f}')
L = N.sort_values('k').groupby('gid').tail(1).sort_values(['yr', 'p20'], ascending=[False, False])
print(L[['n', 'yr', 'pk', 'k', 'gp', 'ppg', 'ph', 'p20', 'p16', 'y1', 'y2']].round(1).to_string(index=False))
