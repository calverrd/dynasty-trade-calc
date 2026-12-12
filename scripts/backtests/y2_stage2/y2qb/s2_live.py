"""QB stage 2 in the live structure (scripts/y2/y2_stage2.py: F + (1 - F) x N, sitters from pre-draft odds), held out by class.
Base: the frozen number the site shows today (rookie-end Year 2 odds; sitters: their pre-draft odds)."""
import sys, json, numpy as np, pandas as pd, importlib.util, warnings
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
spec = importlib.util.spec_from_file_location('s2', '/tmp/y2run/s2/stage2_new.py'); S2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S2)
Y = json.load(open('/tmp/y2run/new/data/rookie-y2.json'))
tw, done, started, cur, weekly = S2.load_inputs('/tmp/qbraw')
S2.POS = ('QB',)
D = S2.feats(S2.build_panel(Y, tw, done, started, weekly))
D = D[(D.pos == 'QB') & (D.live == 0) & D.done]
p = np.full(len(D), np.nan)
for c in sorted(D.yr.unique()):
    M = S2.fit_models(D[D.yr != c]); te = (D.yr == c).values
    if te.any(): p[te] = S2.apply_models(M, D[te])[0]
D = D.assign(p=p)
E_ = D[(D.end == 0) & D.k.isin([4, 8, 12]) & D.yr.between(2011, 2023)].copy()
E_['y'] = np.where(E_.si == 2, ((E_.hit2 == 1) | (E_.hit3 == 1)).astype(int), E_.hit_s)
E_ = E_[(E_.si == 2) | (E_.hit_prev == 0)]
print(f'QBs {E_.gid.nunique()} (sat {E_[E_.sat == 1].gid.nunique()}), classes {E_.yr.min()}-{E_.yr.max()}')
br = lambda q, m: np.mean((q[m] - y[m]) ** 2)
y = E_.y.values; P1, P0 = E_.p.values, E_.p0.values
for lab, m in [('Y2 k4', (E_.si == 2) & (E_.k == 4)), ('Y2 k8', (E_.si == 2) & (E_.k == 8)), ('Y2 k12', (E_.si == 2) & (E_.k == 12)),
               ('Y3 k8', (E_.si == 3) & (E_.k == 8)), ('Y2 k8 played', (E_.si == 2) & (E_.k == 8) & (E_.sat == 0)), ('Y2 k8 sat', (E_.si == 2) & (E_.k == 8) & (E_.sat == 1))]:
    m = m.values
    s = f'  {lab:13s} n {m.sum():3d} hits {y[m].sum():2d}  Brier {br(P0, m):.4f} -> {br(P1, m):.4f}'
    if 0 < y[m].sum() < m.sum(): s += f'  AUC {roc_auc_score(y[m], P0[m]):.3f} -> {roc_auc_score(y[m], P1[m]):.3f}'
    print(s)
rng = np.random.default_rng(9); cls = sorted(E_.yr.unique()); idx = {c: np.where(E_.yr.values == c)[0] for c in cls}
for lab, m in [('Y2 k4', ((E_.si == 2) & (E_.k == 4)).values), ('Y2 k8', ((E_.si == 2) & (E_.k == 8)).values), ('Y3 k8', ((E_.si == 3) & (E_.k == 8)).values)]:
    w = [0, 0]; n = 0
    for b in range(2000):
        ii = np.concatenate([idx[c] for c in rng.choice(cls, len(cls))]); ii = ii[m[ii]]
        if y[ii].min() == y[ii].max(): continue
        n += 1; w[0] += np.mean((P1[ii] - y[ii]) ** 2) < np.mean((P0[ii] - y[ii]) ** 2); w[1] += roc_auc_score(y[ii], P1[ii]) > roc_auc_score(y[ii], P0[ii])
    print(f'  {lab}: beats the frozen number in {100*w[0]/n:.0f}% (Brier) / {100*w[1]/n:.0f}% (AUC) of class bootstraps')
x = E_[(E_.si == 2) & (E_.k == 8) & (E_.sat == 1) & (E_.g >= 3)].sort_values('p', ascending=False)
print('  sitters playing in Year 2, Game 8:', '; '.join(f"{a} '{str(b)[2:]} {100*c:.0f}%->{100*d:.0f}% ({'hit' if e else 'miss'})" for a, b, c, d, e in zip(x.n, x.yr, x.p0, x.p, x.y)))
x = E_[(E_.si == 2) & (E_.k == 8) & (E_.sat == 0)].assign(d=lambda z: z.p - z.p0).sort_values('d')
print('  biggest drops, Game 8:', '; '.join(f"{a} '{str(b)[2:]} {100*c:.0f}%->{100*d:.0f}% ({'hit' if e else 'miss'})" for a, b, c, d, e in zip(x.n.head(5), x.yr.head(5), x.p0.head(5), x.p.head(5), x.y.head(5))))
print('  biggest rises, Game 8:', '; '.join(f"{a} '{str(b)[2:]} {100*c:.0f}%->{100*d:.0f}% ({'hit' if e else 'miss'})" for a, b, c, d, e in zip(x.n.tail(5), x.yr.tail(5), x.p0.tail(5), x.p.tail(5), x.y.tail(5))))
