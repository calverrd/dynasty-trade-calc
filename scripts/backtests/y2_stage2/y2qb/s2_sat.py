"""Gemini check 2: the real F + N structure for QB, with vs without the sat input; and the N part on its own (held out by class)."""
import json, numpy as np, pandas as pd, importlib.util, warnings
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
spec = importlib.util.spec_from_file_location('s2', '/tmp/y2run/s2/stage2_new.py'); S2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S2)
Y = json.load(open('/tmp/y2run/new/data/rookie-y2.json')); tw, done, started, cur, weekly = S2.load_inputs('/tmp/qbraw')
S2.POS = ('QB',)
D0 = S2.feats(S2.build_panel(Y, tw, done, started, weekly)); D0 = D0[(D0.pos == 'QB') & (D0.live == 0) & D0.done].reset_index(drop=True)
cls = sorted(D0.yr.unique())
def held(with_sat):
    S2.FXP['QB'] = S2.FX + (['sat'] if with_sat else []); S2.NXP['QB'] = S2.NX + (['sat'] if with_sat else [])
    p = np.full(len(D0), np.nan); f = p.copy(); nx = p.copy()
    for c in cls:
        M = S2.fit_models(D0[D0.yr != c]); te = (D0.yr == c).values
        if te.any(): p[te], f[te], nx[te] = S2.apply_models(M, D0[te])
    return p, nx
pS, nS = held(True); pN, nN = held(False)
E_ = D0.assign(pS=pS, pN=pN, nS=nS, nN=nN)
E_ = E_[(E_.end == 0) & E_.k.isin([4, 8, 12]) & ((E_.si == 2) | (E_.hit_prev == 0))].copy()
E_['y'] = np.where(E_.si == 2, ((E_.hit2 == 1) | (E_.hit3 == 1)).astype(int), E_.hit_s); y = E_.y.values; pS, pN = E_.pS.values, E_.pN.values
rng = np.random.default_rng(4); ci = {c: np.where(E_.yr.values == c)[0] for c in cls}
boots = [np.concatenate([ci[c] for c in rng.choice(cls, len(cls))]) for _ in range(2000)]
def cmp(a, b, yy, m, B):
    w = [0, 0]; n = 0
    for ii in B:
        jj = ii[m[ii]]
        if yy[jj].min() == yy[jj].max(): continue
        n += 1; w[0] += np.mean((a[jj]-yy[jj])**2) < np.mean((b[jj]-yy[jj])**2); w[1] += roc_auc_score(yy[jj], a[jj]) > roc_auc_score(yy[jj], b[jj])
    return f'{100*w[0]/n:.0f}% / {100*w[1]/n:.0f}%'
br = lambda q, m: np.mean((q[m]-y[m])**2)
for lab, m in [('Y2 k4', (E_.si == 2) & (E_.k == 4)), ('Y2 k8', (E_.si == 2) & (E_.k == 8)), ('Y3 k8', (E_.si == 3) & (E_.k == 8)), ('Y2 k8 sitters', (E_.si == 2) & (E_.k == 8) & (E_.sat == 1))]:
    m = m.values
    print(f'  {lab:14s} Brier frozen {br(E_.p0.values, m):.4f} | with sat {br(pS, m):.4f} | without {br(pN, m):.4f}   with-sat beats without: {cmp(pS, pN, y, m, boots)}')
mh = E_.n.values == 'Patrick Mahomes'
print('  Mahomes Year 2:', ', '.join(f'k{k}: with {100*a:.0f}% / without {100*b:.0f}%' for k, a, b in zip(E_.k[mh & (E_.si.values == 2)], pS[mh & (E_.si.values == 2)], pN[mh & (E_.si.values == 2)])))
# N on its own: players who missed in Year 2, scored at the end of Year 2 (held out): hits in Year 3 vs the frozen number
Nr = D0.assign(nS=nS, nN=nN)
Nr = Nr[(Nr.si == 2) & (Nr.end == 1) & (Nr.hit2 == 0) & Nr.hit3.notna()].drop_duplicates('gid')
yn = Nr.hit3.astype(int).values
ci2 = {c: np.where(Nr.yr.values == c)[0] for c in cls}; B2 = [np.concatenate([ci2[c] for c in rng.choice(cls, len(cls))]) for _ in range(2000)]
al = np.ones(len(Nr), bool)
print(f'  N (missed Year 2, scored at its end -> Year 3 hit): {len(Nr)} QBs, {yn.sum()} hits ({", ".join(Nr.n[yn == 1])}); sitters {int(Nr.sat.sum())}, sitter hits {int(yn[Nr.sat.values == 1].sum())}')
for nm, q in [('frozen', Nr.p0.values), ('N with sat', Nr.nS.values), ('N without sat', Nr.nN.values)]:
    print(f'    {nm:14s} AUC {roc_auc_score(yn, q):.3f} Brier {np.mean((q-yn)**2):.4f}  mean {100*q.mean():.1f}% vs hit rate {100*yn.mean():.1f}%')
print(f'    N with sat beats frozen: {cmp(Nr.nS.values, Nr.p0.values, yn, al, B2)}; without sat beats frozen: {cmp(Nr.nN.values, Nr.p0.values, yn, al, B2)}; with vs without: {cmp(Nr.nS.values, Nr.nN.values, yn, al, B2)}')
