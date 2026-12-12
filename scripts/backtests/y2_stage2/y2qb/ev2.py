import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
exec(open('ev.py').read().split("M = {")[0].replace("MARK = float(sys.argv[1]) if len(sys.argv) > 1 else 20", "MARK = 20"))
out = {}
for MARK in (20, 16):
    y = (H.best >= MARK).astype(int).values
    def loco(cols, C=0.3, era=None):
        p = np.full(len(H), np.nan)
        for c in sorted(H.yr.unique()):
            tr, te = (H.yr != c).values, (H.yr == c).values
            X = X_(H[tr], cols); mu, sd = X.mean(0), X.std(0) + 1e-9
            m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y[tr])
            p[te] = m.predict_proba((X_(H[te], cols) - mu) / sd)[:, 1]
        return p
    fin = (H.k == H.groupby('gid').k.transform('max')).values
    k8 = (H.k == 8).values
    A = loco(['pdl', 'ppg', 'A']); B = loco(['ppg', 'A']); Pre = loco(['pdl'])
    br = lambda p, m: np.mean((p[m] - y[m]) ** 2)
    print(f'--- mark {MARK}')
    for C in (0.1, 0.3, 1.0):
        p = loco(['pdl', 'ppg', 'A'], C)
        print(f'  C={C}: fin AUC {roc_auc_score(y[fin], p[fin]):.3f} Brier {br(p, fin):.4f} | k8 AUC {roc_auc_score(y[k8], p[k8]):.3f} Brier {br(p, k8):.4f}')
    # head to head: with vs without pre-draft odds; and eras
    rng = np.random.default_rng(11); cls = sorted(H.yr.unique()); idx = {c: np.where(H.yr.values == c)[0] for c in cls}
    for lab, m in [('k8', k8), ('fin', fin)]:
        w = [0, 0]; n = 0
        for b in range(2000):
            ii = np.concatenate([idx[c] for c in rng.choice(cls, len(cls))]); ii = ii[m[ii]]
            if y[ii].min() == y[ii].max(): continue
            n += 1; w[0] += np.mean((A[ii] - y[ii]) ** 2) < np.mean((B[ii] - y[ii]) ** 2); w[1] += roc_auc_score(y[ii], A[ii]) > roc_auc_score(y[ii], B[ii])
        print(f'  pre+ppg+A beats ppg+A at {lab}: Brier {100*w[0]/n:.0f}%  AUC {100*w[1]/n:.0f}%')
    for era, sel in [('2011-16', H.yr <= 2016), ('2017-23', H.yr >= 2017)]:
        m = fin & sel.values
        print(f'  era {era} fin: n {m.sum()} hits {y[m].sum()}  AUC pre {roc_auc_score(y[m], Pre[m]):.3f} -> model {roc_auc_score(y[m], A[m]):.3f}; Brier {br(Pre, m):.4f} -> {br(A, m):.4f}')
    # what the site shows today for these QBs: the raw pre-draft odds (20+ / 16+ in Years 1-3), against the Year 2-3 outcome
    raw = (H.ph if MARK == 20 else H.p2).astype(float).values / 100
    print(f'  site today (raw pre-draft odds) fin: AUC {roc_auc_score(y[fin], raw[fin]):.3f} Brier {br(raw, fin):.4f}; mean odds {raw[fin].mean():.3f} vs hit rate {y[fin].mean():.3f}')
    # calibration of the final odds (season end)
    E = pd.DataFrame({'p': A[fin], 'y': y[fin], 'n': H.n[fin].values, 'yr': H.yr[fin].values, 'gp': H.gp[fin].values})
    E = E[E.gp > 5]
    for lo, hi in [(50, 101), (25, 50), (10, 25), (0, 10)]:
        s = E[(100 * E.p >= lo) & (100 * E.p < hi)]
        print(f'   tier {lo}-{hi}: n {len(s)}  hit {100*s.y.mean() if len(s) else float("nan"):.0f}%  mean odds {100*s.p.mean() if len(s) else float("nan"):.0f}%')
    out[MARK] = (A, fin)
np.save('A20.npy', out[20][0]); np.save('A16.npy', out[16][0]); H.to_pickle('H.pkl')
# QBs who sat (0-1 rookie games): how their pre-draft odds did on the Year 2-3 outcome
Dall = D.sort_values('k').groupby('gid').tail(1)
Sit = Dall[Dall.done & (Dall.gp < 2) & Dall.ph.notna()]
print(f'--- sitters (0-1 rookie games), settled: {len(Sit)} QBs; 20+ in Y2-3: {int((Sit.best >= 20).sum())} ({", ".join(Sit[Sit.best >= 20].n)}); 16+: {int((Sit.best >= 16).sum())} ({", ".join(Sit[Sit.best >= 16].n)})')
print(f'    mean pre-draft 20+ odds {Sit.ph.mean():.1f}%; round 1 sitters: {len(Sit[Sit.pk <= 32])} ({", ".join(f"{a} {b:.0f}%" for a, b in zip(Sit[Sit.pk <= 32].n, Sit[Sit.pk <= 32].ph))})')
