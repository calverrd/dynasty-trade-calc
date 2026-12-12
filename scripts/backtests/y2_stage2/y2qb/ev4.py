import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
D = pd.read_pickle('qb_rows.pkl')
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))
D['pdl'] = lg(D.ph.astype(float)); kk = D.k.clip(lower=1); D['t'] = D.k / 17
D['A'] = D.gp / kk; D['ppg'] = D.pts / D.gp.clip(lower=1)
D['A5'] = D.gp5 / kk; D['ppg5'] = np.where(D.gp5 > 0, D.pts5 / D.gp5.clip(lower=1), 0)
D['A5c'] = D.gp5c / kk; D['ppg5c'] = np.where(D.gp5c > 0, D.pts5c / D.gp5c.clip(lower=1), 0)
H = D[D.done & (D.gp >= 2) & D.ph.notna()].reset_index(drop=True)          # same 84 QBs as before
def X_(d, cols):
    X = d[cols].astype(float).copy(); t = d.t.values
    for c in cols: X[c + '_t'] = X[c] * t
    X['t'], X['t2'] = t, t * t
    return X.values
fin = (H.k == H.groupby('gid').k.transform('max')).values; k8 = (H.k == 8).values
rng0 = np.random.default_rng(21); cls = sorted(H.yr.unique()); idx = {c: np.where(H.yr.values == c)[0] for c in cls}
boots = [np.concatenate([idx[c] for c in rng0.choice(cls, len(cls))]) for _ in range(2000)]
def wins(a, b, y, m):
    w = [0, 0]; n = 0
    for ii in boots:
        jj = ii[m[ii]]
        if y[jj].min() == y[jj].max(): continue
        n += 1; w[0] += np.mean((a[jj]-y[jj])**2) < np.mean((b[jj]-y[jj])**2); w[1] += roc_auc_score(y[jj], a[jj]) > roc_auc_score(y[jj], b[jj])
    return f'{100*w[0]/n:.0f}% / {100*w[1]/n:.0f}%'
for MARK in (20, 16):
    y = (H.best >= MARK).astype(int).values
    def loco(cols, C=0.3):
        p = np.full(len(H), np.nan)
        for c in cls:
            tr, te = (H.yr != c).values, (H.yr == c).values
            X = X_(H[tr], cols); mu, sd = X.mean(0), X.std(0) + 1e-9
            m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y[tr])
            p[te] = m.predict_proba((X_(H[te], cols) - mu) / sd)[:, 1]
        return p
    base = loco(['pdl', 'ppg', 'A']); f5 = loco(['pdl', 'ppg5', 'A5']); f5c = loco(['pdl', 'ppg5c', 'A5c'])
    raw = (H.ph if MARK == 20 else H.p2).astype(float).values / 100
    pre = loco(['pdl'])
    # pre-draft refit with no time terms (one logistic on pdl, season-end rows only)
    pfx = np.full(len(H), np.nan)
    for c in cls:
        tr, te = (H.yr != c).values & fin, (H.yr == c).values & fin
        m = LogisticRegression(C=0.3, max_iter=5000).fit(H.pdl.values[tr, None], y[tr]); pfx[te] = m.predict_proba(H.pdl.values[te, None])[:, 1]
    met = lambda p, m: f'AUC {roc_auc_score(y[m], p[m]):.3f} Brier {np.mean((p[m]-y[m])**2):.4f}'
    print(f'--- {MARK}+  (84 QBs, {y[fin].sum()} hits)')
    for nm, p in [('raw pre-draft odds', raw), ('pre refit (time terms)', pre), ('pre refit, season-end only', pfx), ('model: any attempt/carry', base), ('model: 5+ attempts', f5), ('model: 5+ att or 3+ car', f5c)]:
        print(f'  {nm:28s} fin {met(p, fin)}' + ('' if nm.startswith('pre refit, season') else f' | k8 {met(p, k8)}'))
    print(f'  model vs raw pre-draft, season end: Brier / AUC wins {wins(base, raw, y, fin)}; at Game 8 {wins(base, raw, y, k8)}')
    print(f'  5+ attempts vs any attempt: season end {wins(f5, base, y, fin)}; Game 8 {wins(f5, base, y, k8)}')
    print(f'  5+ att or 3+ car vs any attempt: season end {wins(f5c, base, y, fin)}; Game 8 {wins(f5c, base, y, k8)}')
    for nm in ['Jalen Hurts', 'Deshaun Watson', 'Jared Goff', 'Joe Burrow', 'Brock Purdy']:
        i = np.where(fin & (H.n == nm).values)[0]
        if len(i): i = i[0]; print(f'    {nm}: any {100*base[i]:.0f}% ({H.ppg[i]:.1f} PPG in {H.gp[i]}) | 5+ att {100*f5[i]:.0f}% ({H.ppg5[i]:.1f} in {H.gp5[i]}) | +3 car {100*f5c[i]:.0f}% ({H.ppg5c[i]:.1f} in {H.gp5c[i]})')
