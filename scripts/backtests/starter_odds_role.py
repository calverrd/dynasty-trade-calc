#!/usr/bin/env python3
"""Weekly Report starter odds: does the current role score add to Expect next + season PPG? Rows as bt_odds.py builds
them; tested (a) on bt_odds's split (fit 2016-21, test 2022-25) and (b) walk-forward, each season 2019-25 from the
seasons before it, with the season-by-season count. Shipped Dec 10 for TE only (bt_odds.py ROLE).
Usage: python3 scripts/backtests/starter_odds_role.py <repo root>"""
import sys, math, collections, numpy as np
ROOT = sys.argv[1]; sys.path.insert(0, ROOT + '/scripts/report'); import build_report as br
from sklearn.linear_model import LogisticRegression
H = 5; K = {'RB': 24, 'WR': 24, 'TE': 12}
def cut(vals, k): vals = sorted(vals, reverse=True); return vals[k - 1] if len(vals) >= k else None
rows = []
for season in range(2016, 2026):
    d, P = br.load_stats(ROOT, season); SK = [p for p in P.values() if p['pos'] in K]; tcar = br.team_carries(P); by = collections.defaultdict(list)
    for p in SK: by[(p['n'], p['pos'])].append(p)
    for W in range(5, 14):
        mg = max(3, math.ceil(W / 2)); now, fut = {}, {}
        for pos, k in K.items():
            a, b = [], []
            for p in SK:
                if p['pos'] != pos: continue
                g = [r for r in p['rows'] if r['w'] <= W]; f = [r for r in p['rows'] if W < r['w'] <= W + H]
                if len(g) >= mg: a.append(sum(r['fp'] for r in g) / len(g))
                if len(f) >= 2: b.append(sum(r['fp'] for r in f) / len(f))
            now[pos], fut[pos] = cut(a, k), cut(b, k)
        for m in br.movers(SK, W, tcar):
            if abs(m['d']) < 8 or now[m['pos']] is None or fut[m['pos']] is None: continue
            cand = [p for p in by[(m['n'], m['pos'])] if any(r['w'] <= W and r['tm'] == m['tm'] for r in p['rows'])]
            if len(cand) != 1: continue
            p = cand[0]; f = [r for r in p['rows'] if W < r['w'] <= W + H]
            if len(f) < 2: continue
            g = [r for r in p['rows'] if r['w'] <= W]
            rows.append(dict(s=season, pos=m['pos'], x1=m['exp'] - now[m['pos']], x2=sum(r['fp'] for r in g) / len(g) - now[m['pos']], x6=(m['now'] - 50) / 10,
                             y=int(sum(r['fp'] for r in f) / len(f) >= fut[m['pos']])))
import pandas as pd; R = pd.DataFrame(rows)
A, B = ['x1', 'x2'], ['x1', 'x2', 'x6']
def fitp(tr, te, c): return LogisticRegression(C=1.0).fit(tr[c], tr.y).predict_proba(te[c])[:, 1]
for pos in K:
    D = R[R.pos == pos]; tr, te = D[D.s <= 2021], D[D.s >= 2022]; b0 = np.mean((te.y.mean() - te.y) ** 2)
    sa, sb = [100 * (1 - np.mean((fitp(tr, te, c) - te.y) ** 2) / b0) for c in (A, B)]
    pa, pb, yy, ss = [], [], [], []
    for S in range(2019, 2026):
        t1, t2 = D[D.s < S], D[D.s == S]
        if len(t2) < 10: continue
        pa += list(fitp(t1, t2, A)); pb += list(fitp(t1, t2, B)); yy += list(t2.y); ss += [S] * len(t2)
    pa, pb, yy, ss = map(np.array, (pa, pb, yy, ss)); base = np.mean((yy.mean() - yy) ** 2)
    wa, wb = 100 * (1 - np.mean((pa - yy) ** 2) / base), 100 * (1 - np.mean((pb - yy) ** 2) / base)
    better = sum(np.mean((pb[ss == S] - yy[ss == S]) ** 2) < np.mean((pa[ss == S] - yy[ss == S]) ** 2) for S in np.unique(ss))
    rng = np.random.default_rng(3); us = np.unique(ss); bs = []
    for _ in range(1000):
        pick = rng.choice(us, len(us)); ii = np.concatenate([np.where(ss == u)[0] for u in pick]); bb = np.mean((yy[ii].mean() - yy[ii]) ** 2)
        bs.append(100 * (np.mean((pa[ii] - yy[ii]) ** 2) - np.mean((pb[ii] - yy[ii]) ** 2)) / bb)
    print(f"{pos}: split 2016-21 -> 2022-25 skill {sa:.1f}% -> {sb:.1f}% | walk-forward 2019-25 (n {len(yy)}) {wa:.1f}% -> {wb:.1f}%, gain 90% range {np.percentile(bs, 5):+.1f}..{np.percentile(bs, 95):+.1f}, better in {better} of {len(us)} seasons")
