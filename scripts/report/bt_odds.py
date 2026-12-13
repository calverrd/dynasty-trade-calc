"""Chance of a starter-level finish over the next 5 weeks (RB/WR top 24, TE top 12, PPR PPG among players with 2+ games),
from Expect next and season PPG relative to this week's cut line; for TEs also his current role score (Dec 10, Fable's
lab, checked here walk-forward 2019-25: TE skill 21.6% -> 24.0%, 90% range +1.3..+3.3, better in 6 of 7 seasons; RB
+0.9 with a range crossing zero and WR +0.1, so they keep two inputs). Fit 2016-2021, test 2022-2025; then refit on all."""
import sys, math, collections, json
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import build_report as br
import numpy as np
from sklearn.linear_model import LogisticRegression
# starter level = RB / WR top 24, TE top 12 over 5 weeks: NUMBERS.md N43, the definition has no written reason (R23)
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'; H = 5; K = {'RB': 24, 'WR': 24, 'TE': 12}
ROLE = {'TE'}   # positions whose odds also take the role score ((score - 50) / 10)
def cut(vals, k): vals = sorted(vals, reverse=True); return vals[k - 1] if len(vals) >= k else None
rows = []
for season in range(2016, 2026):
    d, P = br.load_stats(ROOT, season); SK = [p for p in P.values() if p['pos'] in K]; tcar = br.team_carries(P)
    by = collections.defaultdict(list)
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
            rows.append(dict(s=season, pos=m['pos'], x1=m['exp'] - now[m['pos']], x2=sum(r['fp'] for r in g) / len(g) - now[m['pos']],
                             x6=(m['now'] - 50) / 10, y=int(sum(r['fp'] for r in f) / len(f) >= fut[m['pos']])))
out = {}
for pos in K:
    tr = [r for r in rows if r['pos'] == pos and r['s'] <= 2021]; te = [r for r in rows if r['pos'] == pos and r['s'] >= 2022]
    X = lambda R: np.array([[r['x1'], r['x2']] + ([r['x6']] if pos in ROLE else []) for r in R]); Y = lambda R: np.array([r['y'] for r in R])
    m = LogisticRegression(C=1.0).fit(X(tr), Y(tr)); pr = m.predict_proba(X(te))[:, 1]; yt = Y(te)
    b, b0 = np.mean((pr - yt) ** 2), np.mean((yt.mean() - yt) ** 2)
    m1 = LogisticRegression(C=1.0).fit(X(tr)[:, 1:2], Y(tr)); b1 = np.mean((m1.predict_proba(X(te)[:, 1:2])[:, 1] - yt) ** 2)
    print(f"{pos} top-{K[pos]} next {H} wks: test 2022-25 n={len(te)}  Brier {b:.4f}  season-PPG-only {b1:.4f}  no-skill {b0:.4f}  (skill {100*(1-b/b0):.1f}% vs {100*(1-b1/b0):.1f}%)")
    bins = [(0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, .75), (.75, .9), (.9, 1.01)]
    print("   calibration (test): " + "  ".join(f"{lo:.0%}-{min(hi,1):.0%}: said {pr[(pr>=lo)&(pr<hi)].mean():.0%} got {yt[(pr>=lo)&(pr<hi)].mean():.0%} (n={((pr>=lo)&(pr<hi)).sum()})" for lo, hi in bins if ((pr >= lo) & (pr < hi)).sum() >= 15))
    full = LogisticRegression(C=1.0).fit(X([r for r in rows if r['pos'] == pos]), Y([r for r in rows if r['pos'] == pos]))
    out[pos] = dict(k=K[pos], b0=round(float(full.intercept_[0]), 4), w=[round(float(v), 4) for v in full.coef_[0]], n=int(sum(r['pos'] == pos for r in rows)))
print(json.dumps(out)); pass
