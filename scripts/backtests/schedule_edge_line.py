#!/usr/bin/env python3
"""Schedule Edge lab, part 2 (Fable, Dec 9 2026): the betting line for the coming game, cross-position help, the
last-season prior by part of the season. Reads part 1's pickles from the current folder (see schedule_edge_lab.py).
The coefficients the site uses (SE_LINE) are this script's "fpa + line" fit without the home term, on all seasons:
QB 0.118 / 0.469, RB 0.225 / 0.273, WR 0.162 / 0.617, TE 0.180 / 0.265 (points allowed vs league average, implied
points vs own average); printed at the end."""
import numpy as np, pandas as pd, warnings
from scipy.stats import spearmanr
warnings.filterwarnings('ignore'); rng = np.random.default_rng(3)
O1 = pd.read_pickle('o1.pkl'); OW = pd.read_pickle('ow.pkl'); R = pd.read_pickle('ratings.pkl'); POS = ['QB', 'RB', 'WR', 'TE']
def rc(df, c):
    v = {}
    for key, g in df.groupby(['yr', 't', 'pos']):
        if len(g) >= 20 and g[c].std() > 0: v[key] = spearmanr(g[c], g.res)[0]
    return pd.Series(v)
def cmp(df, a, b, label):
    sa, sb = rc(df, a), rc(df, b); j = sa.index.intersection(sb.index); d = (sb[j] - sa[j]); blk = d.groupby(level=[0, 1]).mean()
    bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(800)]
    yrs = d.groupby(level=0).mean(); bp = sb.groupby(level=2).mean()
    print(f'{label:34s} {sa[j].mean():.3f} -> {sb[j].mean():.3f}  diff {d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}]  seasons better {int((yrs>0).sum())}/{len(yrs)}  ' + ' '.join(f'{p} {bp[p]:.3f}' for p in POS if p in bp.index))
# 1. betting line for the coming game
O1 = O1.dropna(subset=['dimp']).copy()
print('NEXT GAME'); cmp(O1, 'fpa_s', 'dimp', 'implied total vs own average')
# leave-one-season-out fit of res ~ fpa_s + dimp (+ home) per position
for name, cols in [('fpa + line', ['fpa_s', 'dimp']), ('fpa + line + home', ['fpa_s', 'dimp', 'home']), ('pri6 + line', ['pri6', 'dimp'])]:
    O1[name] = np.nan
    for p in POS:
        for yr in range(2016, 2026):
            tr = O1[(O1.pos == p) & (O1.yr != yr)]; te = (O1.pos == p) & (O1.yr == yr)
            X = np.c_[np.ones(len(tr)), tr[cols].values]; b = np.linalg.lstsq(X, tr.res.values, rcond=None)[0]
            O1.loc[te, name] = np.c_[np.ones(te.sum()), O1.loc[te, cols].values] @ b
    cmp(O1, 'fpa_s', name, name)
for p in POS:
    tr = O1[O1.pos == p]; X = np.c_[np.ones(len(tr)), tr[['fpa_s', 'dimp', 'home']].values]; b = np.linalg.lstsq(X, tr.res.values, rcond=None)[0]
    print('  coef', p, 'fpa %.2f  per implied point %.2f  home %.2f' % (b[1], b[2], b[3]))
# MAE of predicting the position group's points: own average; + shrunk fpa; + line
def loso_mae(cols, p):
    e = []
    for yr in range(2016, 2026):
        tr = O1[(O1.pos == p) & (O1.yr != yr)]; te = O1[(O1.pos == p) & (O1.yr == yr)]
        if cols:
            X = np.c_[np.ones(len(tr)), tr[cols].values]; b = np.linalg.lstsq(X, tr.res.values, rcond=None)[0]; pr = np.c_[np.ones(len(te)), te[cols].values] @ b
        else: pr = np.zeros(len(te))
        e.append(np.abs(te.res.values - pr))
    return np.concatenate(e).mean()
print('MAE position-group points, next game:'); 
for p in POS: print(' ', p, 'own avg %.2f | + fpa %.2f | + fpa + line %.2f | + pri6 + line + home %.2f' % (loso_mae([], p), loso_mae(['fpa_s'], p), loso_mae(['fpa_s', 'dimp'], p), loso_mae(['pri6', 'dimp', 'home'], p)))
# 2. early vs late season value of the last-season prior
for lo, hi, lab in [(5, 7, 'weeks 5-7'), (8, 11, 'weeks 8-11'), (12, 17, 'weeks 12-17')]:
    cmp(OW[(OW.t >= lo) & (OW.t <= hi)], 'fpa_s', 'pri6', f'NEXT 4, prior blend, {lab}')
# 3. cross-position help: add the defense's QB rating to WR / TE ratings (ratings as of t)
W = R.pivot_table(index=['yr', 't', 'd'], columns='pos', values='fpa_s').reset_index()
G = pd.read_pickle('games.pkl')
# rebuild next-4 windows for TE and WR with blended ratings
res = []
for (yr, t), rr in W.groupby(['yr', 't']):
    if t < 5: continue
    rate = rr.set_index('d')
    for p in ['WR', 'TE']:
        past = G[(G.yr == yr) & (G.pos == p) & (G.w < t)]; b = past.groupby('tm').fp.mean()
        fut = G[(G.yr == yr) & (G.pos == p) & (G.w >= t) & (G.w < t + 4)]; fut = fut[fut.tm.isin(b.index) & fut.opp.isin(rate.index)]
        f = fut.assign(res=fut.fp - fut.tm.map(b), own=fut.opp.map(rate[p]), qb=fut.opp.map(rate['QB']), wr=fut.opp.map(rate['WR']), te=fut.opp.map(rate['TE']))
        w = f.groupby('tm')[['res', 'own', 'qb', 'wr', 'te']].mean(); w['ng'] = f.groupby('tm').size(); res.append(w[w.ng >= 3].assign(yr=yr, t=t, pos=p).reset_index())
X = pd.concat(res)
for a in (0.15, 0.3, 0.5): X[f'own+{a}qb'] = X.own + a * X.qb
X['passD'] = X.wr + X.te
print('NEXT 4, cross-position'); 
for c in ['own+0.15qb', 'own+0.3qb', 'own+0.5qb', 'passD']: cmp(X, 'own', c, c)

# the coefficients the site uses: res ~ fpa_s + dimp, all seasons, no home term (intercept dropped on the page: it is the
# same for every team at a position, so it doesn't change the order, and the page shows the edge vs an average matchup)
for p in POS:
    t = O1[O1.pos == p]; X = np.c_[np.ones(len(t)), t[['fpa_s', 'dimp']].values]; b = np.linalg.lstsq(X, t.res.values, rcond=None)[0]
    X1 = np.c_[np.ones(len(t)), t[['fpa_s']].values]; b1 = np.linalg.lstsq(X1, t.res.values, rcond=None)[0]
    print(f'SE_LINE {p}: [{b[1]:.3f}, {b[2]:.3f}]   SE_SLOPE {p}: {b1[1]:.3f}')
