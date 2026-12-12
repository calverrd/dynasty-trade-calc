import numpy as np, pandas as pd, warnings, sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
D = pd.read_pickle('qb_rows.pkl')
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))
D['pdl'] = lg(D.ph.astype(float)); D['lp'] = np.log(D.pk.clip(upper=262))
kk = D.k.clip(lower=1); gp = D.gp.clip(lower=1); gs = D.gs.clip(lower=1)
D['A'] = D.gp / kk; D['S'] = D.gs / kk; D['t'] = D.k / 17
D['ppg'] = D.pts / gp; D['sppg'] = np.where(D.gs > 0, D.spts / gs, D.pts / gp)
D['ryg'] = D.ry / gp; D['U'] = (D.att + D.car) / kk; D['ptk'] = D.pts / kk   # points per TEAM game
D['ypa'] = np.where(D.att > 0, D.py / D.att.clip(lower=1), 0)
H = D[D.done & (D.gp >= 2) & D.ph.notna()].reset_index(drop=True)
MARK = float(sys.argv[1]) if len(sys.argv) > 1 else 20
y = (H.best >= MARK).astype(int).values
print(f'mark {MARK}: rows {len(H)}, QBs {H.gid.nunique()}, hit QBs {H[y==1].gid.nunique()}, classes {H.yr.nunique()}')
def X_(d, cols):
    X = d[cols].astype(float).copy(); t = d.t.values
    for c in cols: X[c + '_t'] = X[c] * t
    X['t'], X['t2'] = t, t * t
    return X.values
def loco(cols, C=0.3):
    p = np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        tr, te = (H.yr != c).values, (H.yr == c).values
        X = X_(H[tr], cols); mu, sd = X.mean(0), X.std(0) + 1e-9
        m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y[tr])
        p[te] = m.predict_proba((X_(H[te], cols) - mu) / sd)[:, 1]
    return p
M = {'pre': ['pdl'], 'lp': ['lp'], 'pre+ppg+A': ['pdl', 'ppg', 'A'], 'pre+ppg+S': ['pdl', 'ppg', 'S'], 'pre+sppg+S': ['pdl', 'sppg', 'S'],
     'pre+ptk': ['pdl', 'ptk'], 'pre+ptk+A': ['pdl', 'ptk', 'A'], 'lp+ppg+A': ['lp', 'ppg', 'A'], 'pre+ppg+A+ryg': ['pdl', 'ppg', 'A', 'ryg'],
     'pre+U+A': ['pdl', 'U', 'A'], 'pre+sppg+S+ryg': ['pdl', 'sppg', 'S', 'ryg'], 'ppg+A': ['ppg', 'A'], 'pre+ppg': ['pdl', 'ppg']}
P = {k: loco(v) for k, v in M.items()}
fin = (H.k == H.groupby('gid').k.transform('max')).values
def met(p, m):
    yy, pp = y[m], p[m]
    ll = -np.mean(yy * np.log(np.clip(pp, 1e-4, 1)) + (1 - yy) * np.log(np.clip(1 - pp, 1e-4, 1)))
    return roc_auc_score(yy, pp), np.mean((pp - yy) ** 2), ll
for nm, p in P.items():
    s = []
    for lab, m in [('k4', (H.k == 4).values), ('k8', (H.k == 8).values), ('k12', (H.k == 12).values), ('fin', fin), ('all', np.ones(len(H), bool))]:
        a, b, l = met(p, m); s.append(f'{lab} {a:.3f}/{b:.4f}')
    print(f'{nm:16s}', '  '.join(s))
# bootstrap by class: share of resamples where model beats 'pre' on Brier and AUC (final + k8)
rng = np.random.default_rng(7); cls = sorted(H.yr.unique())
idx = {c: np.where(H.yr.values == c)[0] for c in cls}
for nm in M:
    if nm == 'pre': continue
    wb = {'k8': [0, 0], 'fin': [0, 0]}
    for b in range(2000):
        pick = np.concatenate([idx[c] for c in rng.choice(cls, len(cls))])
        for lab, m in [('k8', (H.k == 8).values), ('fin', fin)]:
            ii = pick[m[pick]]
            yy = y[ii]
            if yy.min() == yy.max(): continue
            bp = np.mean((P['pre'][ii] - yy) ** 2); bm = np.mean((P[nm][ii] - yy) ** 2)
            wb[lab][0] += bm < bp
            wb[lab][1] += roc_auc_score(yy, P[nm][ii]) > roc_auc_score(yy, P['pre'][ii])
    print(f'{nm:16s} vs pre: Brier k8 {wb["k8"][0]/20:.0f}%  AUC k8 {wb["k8"][1]/20:.0f}%   Brier fin {wb["fin"][0]/20:.0f}%  AUC fin {wb["fin"][1]/20:.0f}%')
np.save(f'P_{int(MARK)}.npy', np.vstack([P[k] for k in M])); H.assign(y=y).to_pickle(f'H_{int(MARK)}.pkl')
