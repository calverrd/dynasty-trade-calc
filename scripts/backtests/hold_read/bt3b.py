"""Task #3, part 2: what the Hold and Hit reads add to the Market read, season by season."""
import numpy as np, pandas as pd
T = pd.read_pickle('T.pkl'); P = lambda s='': print(s, flush=True)
def ols(X, y): X1 = np.column_stack([np.ones(len(X)), X]); return np.linalg.lstsq(X1, y, rcond=None)[0]
P("A. NEAR-EVEN TRADES (Market within 5 points): does the side the read favours end up ahead?")
for res, lab in (('r12', '12 months'), ('r24', '24 months')):
    E = T[(T.m.abs() < 0.05) & T[res].notna()]
    P(f"  {lab}: {len(E)} trades")
    for nm, col, cuts, sc in (('Hold', 'h', [-1, -.15, -.05, .05, .15, 1], 100), ('Hit', 'd', [-9, -.5, -.15, .15, .5, 9], 1)):
        D = E if col == 'h' else E[E.anyodds]; b = pd.cut(D[col], cuts)
        g = D.groupby(b, observed=True)[res].agg(n='size', avg=lambda s: 100 * s.mean(), win=lambda s: 100 * (s > 0).mean())
        P(f"   by {nm} read: " + ' | '.join(f"{i.left * sc:+.0f} to {i.right * sc:+.0f}: n {int(r.n)}, avg result {r.avg:+.1f} pts, ahead {r.win:.0f}%" if sc == 100 else f"{i.left:+.2f} to {i.right:+.2f}: n {int(r.n)}, avg {r.avg:+.1f} pts, ahead {r.win:.0f}%" for i, r in g.iterrows()))
        by = [(s, 100 * (np.sign(G[col]) == np.sign(G[res])).mean()) for s, G in D[D[col].abs() > (0.05 if col == 'h' else 0.15)].groupby('season')]
        P(f"      read and result agree, by season: " + ', '.join(f"{s} {a:.0f}%" for s, a in by))
P("\nB. HOW MUCH OF THE RESULT EACH READ EXPLAINS (result = a + b1 Market + b2 Hold + b3 Hit; fit on the other seasons, scored on the held-out season)")
for res in ('r12', 'r24'):
    D = T[T[res].notna()].copy(); D['dz'] = np.where(D.anyodds, D.d, 0.0)
    for nm, cols in (('Market only', ['m']), ('Market + Hold', ['m', 'h']), ('Market + Hit', ['m', 'dz']), ('Market + Hold + Hit', ['m', 'h', 'dz']), ('Market + Hold refit from other seasons (control)', ['m', 'hc' + res[1:]])):
        r2 = []; acc = []; coefs = []
        for s in sorted(D.season.unique()):
            tr, te = D[D.season != s], D[D.season == s]; b = ols(tr[cols].values, tr[res].values); p = b[0] + te[cols].values @ b[1:]
            r2.append(1 - ((te[res] - p) ** 2).sum() / ((te[res] - te[res].mean()) ** 2).sum()); acc.append(100 * (np.sign(p) == np.sign(te[res])).mean()); coefs.append(b[1:])
        c = np.mean(coefs, 0)
        P(f"  {res} {nm:48s} held-out R2 {np.mean(r2) * 100:5.1f}% (by season {' '.join(f'{x * 100:.0f}' for x in r2)}) | right side called {np.mean(acc):.1f}% ({' '.join(f'{x:.0f}' for x in acc)}) | weights {' '.join(f'{x:+.2f}' for x in c)}")
P("\nC. PER-SEASON WEIGHTS (fit inside each season alone): is the Hold weight stable?")
for res in ('r12', 'r24'):
    D = T[T[res].notna()].copy(); D['dz'] = np.where(D.anyodds, D.d, 0.0)
    P(f"  {res}: " + ' | '.join(f"{s}: Market {b[1]:+.2f} Hold {b[2]:+.2f} Hit {b[3]:+.2f}" for s, b in ((s, ols(G[['m', 'h', 'dz']].values, G[res].values)) for s, G in D.groupby('season'))))
P("\nD. THE CALL. 'Take it' when the score is above 0. Score = Market + w x Hold (+ u x Hit). Share of trades where the taken side ends up ahead, and its average result.")
for res in ('r12', 'r24'):
    D = T[T[res].notna()].copy(); D['dz'] = np.where(D.anyodds, D.d, 0.0)
    for w, u in ((0, 0), (0.1, 0), (0.25, 0), (0.5, 0), (1, 0), (0, 0.05), (0, 0.1), (0.25, 0.05), (0.5, 0.1)):
        sc = D.m + w * D.h + u * D.dz; side = np.sign(sc); res_s = side * D[res]
        bys = [100 * (res_s[D.season == s] > 0).mean() for s in sorted(D.season.unique())]
        flip = (np.sign(D.m) != side); 
        P(f"  {res} w {w:<4} u {u:<4}: taken side ahead {100 * (res_s > 0).mean():.1f}% (by season {' '.join(f'{x:.0f}' for x in bys)}) | avg result {100 * res_s.mean():+.1f} pts | calls that differ from Market-only {100 * flip.mean():.0f}%" + (f", and on those the new call is right {100 * (res_s[flip] > 0).mean():.0f}%" if flip.any() else ''))
P("\nE. CHECKS")
D = T[T.r24.notna()]
P(f"  More players for fewer (k is the same both ways here, so use value concentration): corr of Hold with Market {np.corrcoef(T.m, T.h)[0, 1]:+.2f}; Hold with Hit {np.corrcoef(T[T.anyodds].h, T[T.anyodds].d)[0, 1]:+.2f}")
E = D[(D.m.abs() < 0.05)]
P(f"  24-month result, near-even trades, by how the 24-month value was measured is in the player table (bt3_a.txt): direct / chained / held at 12 months.")
for s, G in E.groupby('season'): P(f"   {s}: Hold favours a side by 5+ pts in {100 * (G.h.abs() > 0.05).mean():.0f}% of near-even trades; that side ahead after 24 months {100 * (np.sign(G.h) == np.sign(G.r24))[G.h.abs() > 0.05].mean():.0f}%, average result {100 * (np.sign(G.h) * G.r24)[G.h.abs() > 0.05].mean():+.1f} pts")
