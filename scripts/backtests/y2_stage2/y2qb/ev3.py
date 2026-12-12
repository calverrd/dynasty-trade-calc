import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
src = open('ev.py').read().split("M = {")[0].replace("MARK = float(sys.argv[1]) if len(sys.argv) > 1 else 20", "MARK = 20")
exec(src)
H['ppgA'] = H.ppg * H.A; H['sppgS'] = H.sppg * H.S; H['logA'] = np.log(H.A.clip(lower=.05))
cands = {'pre+ppg+A': ['pdl', 'ppg', 'A'], 'pre+ppg+A+ppgxA': ['pdl', 'ppg', 'A', 'ppgA'], 'pre+ppg+logA': ['pdl', 'ppg', 'logA'], 'pre+sppg+A': ['pdl', 'sppg', 'A']}
fin = (H.k == H.groupby('gid').k.transform('max')).values; k8 = (H.k == 8).values
for MARK in (20, 16):
    y = (H.best >= MARK).astype(int).values
    def loco(cols, C=0.3):
        p = np.full(len(H), np.nan)
        for c in sorted(H.yr.unique()):
            tr, te = (H.yr != c).values, (H.yr == c).values
            X = X_(H[tr], cols); mu, sd = X.mean(0), X.std(0) + 1e-9
            m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y[tr])
            p[te] = m.predict_proba((X_(H[te], cols) - mu) / sd)[:, 1]
        return p
    P = {k: loco(v) for k, v in cands.items()}
    rng = np.random.default_rng(5); cls = sorted(H.yr.unique()); idx = {c: np.where(H.yr.values == c)[0] for c in cls}
    for nm, p in P.items():
        s = f'{MARK} {nm:18s} fin AUC {roc_auc_score(y[fin], p[fin]):.3f} Brier {np.mean((p[fin]-y[fin])**2):.4f} | k8 AUC {roc_auc_score(y[k8], p[k8]):.3f} Brier {np.mean((p[k8]-y[k8])**2):.4f}'
        if nm != 'pre+ppg+A':
            w = [0, 0]; n = 0
            for b in range(1500):
                ii = np.concatenate([idx[c] for c in rng.choice(cls, len(cls))])
                for m in (fin, k8):
                    jj = ii[m[ii]]
                    if y[jj].min() == y[jj].max(): continue
                    n += 1; w[0] += np.mean((p[jj]-y[jj])**2) < np.mean((P['pre+ppg+A'][jj]-y[jj])**2); w[1] += roc_auc_score(y[jj], p[jj]) > roc_auc_score(y[jj], P['pre+ppg+A'][jj])
            s += f'  | beats pre+ppg+A: Brier {100*w[0]/n:.0f}% AUC {100*w[1]/n:.0f}% (fin+k8 pooled)'
        wat = (H.n == 'Deshaun Watson').values & fin; s += f'  Watson {100*p[wat][0]:.0f}%'
        print(s)
