"""Brief 22 3b: the Matchups start / sit odds (normal CDF of projected gap / 10.5 same position, / 9.75 RB-WR-TE mixed,
/ 9.25 QB vs another position; "fit on 71,977 past pairs", no script in the repo). Re-derived here on walk-forward
projections (ours alone, PPR, 2022-2025): every same-week pair of players projected 6+ (QB 12+), capped per week."""
import sys, pickle, numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import minimize_scalar
LAB = sys.argv[1]; rng = np.random.default_rng(11)
D = pd.read_pickle(LAB + '/D.pkl'); P = pickle.load(open(LAB + '/preds.pkl', 'rb')); D['pred'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0)
D = D[D.season.between(2022, 2025) & D.pred.notna() & D.position.isin(['QB', 'RB', 'WR', 'TE'])]
D = D[D.pred >= np.where(D.position == 'QB', 12, 6)][['season', 'week', 'position', 'pred', 'ppr']]
rows = []
for (s, w), g in D.groupby(['season', 'week']):
    a = g.to_numpy(); n = len(a); i, j = np.triu_indices(n, 1); pick = rng.choice(len(i), min(len(i), 6000), replace=False)
    for x, y in zip(i[pick], j[pick]):
        hi, lo = (a[x], a[y]) if a[x][3] >= a[y][3] else (a[y], a[x])
        if hi[4] == lo[4]: continue
        kind = 'same' if hi[2] == lo[2] else 'qb' if 'QB' in (hi[2], lo[2]) else 'mixed'
        rows.append((s, kind, hi[3] - lo[3], int(hi[4] > lo[4])))
R = pd.DataFrame(rows, columns=['s', 'kind', 'gap', 'win']); print('pairs', len(R), R.kind.value_counts().to_dict())
for kind, site in [('same', 10.5), ('mixed', 9.75), ('qb', 9.25)]:
    d = R[R.kind == kind]
    nll = lambda sg, d=d: -np.sum(np.log(np.clip(np.where(d.win == 1, norm.cdf(d.gap / sg), 1 - norm.cdf(d.gap / sg)), 1e-9, 1)))
    best = minimize_scalar(nll, bounds=(4, 25), method='bounded').x
    per = [minimize_scalar(lambda sg, e=d[d.s == s]: -np.sum(np.log(np.clip(np.where(e.win == 1, norm.cdf(e.gap / sg), 1 - norm.cdf(e.gap / sg)), 1e-9, 1))), bounds=(4, 25), method='bounded').x for s in sorted(d.s.unique())]
    print(f"{kind:5s} n {len(d):6d}: best divisor {best:.2f} (by season {', '.join(f'{x:.1f}' for x in per)}) | site uses {site}")
    for lo, hi in [(0, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 30)]:
        e = d[(d.gap >= lo) & (d.gap < hi)]
        if len(e) > 200: print(f"        gap {lo}-{hi}: higher projection scored more {100 * e.win.mean():.1f}% of {len(e)}; site's formula says {100 * norm.cdf(e.gap / site).mean():.1f}%")
