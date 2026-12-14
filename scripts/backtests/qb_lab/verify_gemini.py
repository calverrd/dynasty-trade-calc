"""Reproduce Gemini's runnable QB results (Dec 14) on data/predraft-qb.json with qb_model.py's own fit (fitp), leave one class out.
Usage: python3 scripts/backtests/qb_lab/verify_gemini.py (from the repo root; output: verify_gemini_out.txt beside it)"""
import json, numpy as np, random, sys
from sklearn.linear_model import LogisticRegression
d = json.load(open('data/predraft-qb.json')); F = d['fields']
W = [dict(zip(F, a)) for a in d['rows']]
S = [r for r in W if r['up'] is not None]
print('settled rows:', len(S), '| st oof:', sum(r['st'] == 'oof' for r in S), '| ep == pk:', sum(r['ep'] == r['pk'] for r in S), '| cs missing:', sum(r['cs'] is None for r in S))
yrs = np.array([r['yr'] for r in S]); up = np.array([r['up'] for r in S], float); sf = np.array([r['safe'] for r in S], float)
lp = np.log(np.array([r['ep'] for r in S], float)); cs = np.array([np.nan if r['cs'] is None else r['cs'] for r in S], float)
pk = np.array([r['pk'] for r in S], float)
def loso(X, y, C=0.3):
    p = np.full(len(y), np.nan)
    for yr in sorted(set(yrs)):
        te = yrs == yr; tr = ~te
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        lr = LogisticRegression(C=C, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int)); p[te] = lr.predict_proba((Xf[te] - mu) / sd)[:, 1]
    return p
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(p, y, m=None):
    m = np.ones(len(y), bool) if m is None else m; P, N = p[m & (y == 1)], p[m & (y == 0)]
    return np.mean([(a > b) + 0.5 * (a == b) for a in P for b in N])
base = np.c_[lp, cs]; pb = loso(base, up)
ph = np.array([r['ph'] for r in S]) / 100
print(f'baseline replica vs shipped ph: max abs diff {100 * np.max(np.abs(pb - ph)):.3f} pts')
rd1 = pk <= 32; top = ph >= 0.40
print(f'baseline: LL {ll(pb, up):.4f}  AUC {auc(pb, up):.3f}  Rd1 AUC {auc(pb, up, rd1):.3f} (n={rd1.sum()})  top-27 AUC {auc(pb, up, top):.3f} (n={top.sum()}, top set from shipped ph)')
pb16 = loso(base, sf); print(f'baseline 16+: LL {ll(pb16, sf):.4f}')
csf = np.where(np.isnan(cs), np.nan, cs)
V = {'log(pk) x cs': np.c_[lp, cs, lp * cs], 'I(pk<=12) x cs': np.c_[lp, cs, (pk <= 12) * cs], 'I(pk<=32) x cs': np.c_[lp, cs, (pk <= 32) * cs],
     'log(pk+10) + cs': np.c_[np.log(pk + 10), cs], 'C=1.0': None, 'pick only': lp[:, None]}
cls = sorted(set(yrs)); rng = random.Random(7)
boots = [[rng.choice(cls) for _ in cls] for _ in range(3000)]
idx = {c: np.where(yrs == c)[0] for c in cls}
for k, X in V.items():
    p = loso(base, up, 1.0) if X is None else loso(X, up); p16 = loso(base, sf, 1.0) if X is None else loso(X, sf)
    lb, lv = -(up * np.log(np.clip(pb, 1e-6, 1)) + (1 - up) * np.log(np.clip(1 - pb, 1e-6, 1))), -(up * np.log(np.clip(p, 1e-6, 1)) + (1 - up) * np.log(np.clip(1 - p, 1e-6, 1)))
    D = sorted(np.mean(np.concatenate([lv[idx[c]] - lb[idx[c]] for c in b])) for b in boots)
    print(f'{k:<16} LL {ll(p, up):.4f} d {ll(p, up) - ll(pb, up):+.4f} [90% {D[150]:+.4f}, {D[2849]:+.4f}] beats base {100 * np.mean(np.array(D) < 0):.1f}%  AUC {auc(p, up):.3f} Rd1 {auc(p, up, rd1):.3f} top {auc(p, up, top):.3f}  16+ d {ll(p16, sf) - ll(pb16, sf):+.4f}')
# tiers 50 / 25 / 10 on the shipped held-out ph
def tier(v, cuts): return next(i for i, c in enumerate(cuts) if v >= c)
for cuts in [(0.70, 0.40, 0.20, 0.10, 0), (0.50, 0.25, 0.10, 0)]:
    print('cuts', cuts)
    for i in range(len(cuts)):
        m = np.array([tier(v, cuts) == i for v in ph]); n = m.sum()
        print(f'   tier {i}: n {n:>3}  mean odds {100 * ph[m].mean():5.1f}%  20+ {int(up[m].sum())}/{n} {100 * up[m].mean():5.1f}%  16+ {100 * sf[m].mean():5.1f}%')
    a = np.where(np.array([tier(v, cuts) == 0 for v in ph]))[0]; b = np.where(np.array([tier(v, cuts) == 1 for v in ph]))[0]
    rr = random.Random(7); w = 0
    for _ in range(5000):
        x = [rr.choice(a) for _ in a]; y = [rr.choice(b) for _ in b]; w += up[x].mean() > up[y].mean()
    print(f'   top tier ahead of the second in {100 * w / 5000:.1f}% of 5,000 player resamples (strictly ahead)')
te = json.load(open('data/predraft-te.json')); tF = te['fields']; T = [dict(zip(tF, a)) for a in te['rows']]
print('TE settled (oof):', sum(1 for r in T if r.get('st') == 'oof'), '| TE page population (yr <= lcs-2, oof, tier):', sum(1 for r in T if r.get('st') == 'oof' and r.get('tier') and r['yr'] <= te['lcs'] - 2))
