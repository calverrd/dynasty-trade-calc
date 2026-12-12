"""Task #3, part 3: sensitivity checks on the Hold result."""
import numpy as np, pandas as pd, importlib.util, io, contextlib
M = pd.read_pickle('M.pkl'); rng = np.random.default_rng(32)
def ols(X, y): X1 = np.column_stack([np.ones(len(X)), X]); return np.linalg.lstsq(X1, y, rcond=None)[0]
def sim(S, n, r12c, r24c):
    v, a2 = S.v.values, S.a2.values; f12, f24 = v * (1 + S[r12c].values), v * (1 + S[r24c].values); pos = S.pos.values; rows = []; N = len(S); t = 0
    while len(rows) < n and t < n * 60:
        t += 1; ka, kb = rng.integers(1, 4), rng.integers(1, 4); idx = rng.choice(N, ka + kb, replace=False); A, B = idx[:ka], idx[ka:]; VA, VB = v[A].sum(), v[B].sum(); mx = max(VA, VB)
        if abs(VA - VB) / mx > 0.15: continue
        e = lambda x, y: (y - x) / max(x, y); m = e(VA, VB)
        rows.append(dict(m=m, h=e((v * a2)[A].sum(), (v * a2)[B].sum()) - m, r12=(f12[B].sum() - f12[A].sum()) / mx, r24=(f24[B].sum() - f24[A].sum()) / mx, top=v[B].max() / VB - v[A].max() / VA, dk=ka - kb,
                         qb=int((pos[B] == 'QB').sum() - (pos[A] == 'QB').sum()), rb=int((pos[B] == 'RB').sum() - (pos[A] == 'RB').sum()), minv=min(v[A].min(), v[B].min())))
    return pd.DataFrame(rows)
def run(M2, label, r12c='v12', r24c='v24', filt=None):
    T = pd.concat([sim(S.reset_index(drop=True), 3000, r12c, r24c).assign(season=s) for (s, w), S in M2.groupby(['season', 'week'])], ignore_index=True)
    if filt is not None: T = filt(T)
    out = [f"{label}: {len(T)} trades"]
    for res in ('r12', 'r24'):
        D = T[T[res].notna()]; b = ols(D[['m', 'h']].values, D[res].values); b2 = ols(D[['m', 'h', 'top', 'dk', 'qb', 'rb']].values, D[res].values)
        ws = [ols(G[['m', 'h']].values, G[res].values)[2] for _, G in D.groupby('season')]
        E = D[(D.m.abs() < 0.05) & (D.h.abs() > 0.05)]; side = np.sign(D.m + 0.25 * D.h); base = np.sign(D.m)
        out.append(f"   {res}: Hold weight {b[2]:+.2f} (by season {' '.join(f'{x:+.2f}' for x in ws)}); with package shape and position counts held fixed {b2[2]:+.2f} | near-even trades, Hold side ahead {100 * (np.sign(E.h) == np.sign(E[res])).mean():.0f}% | call right: Market only {100 * (base * D[res] > 0).mean():.1f}% -> with 0.25 x Hold {100 * (side * D[res] > 0).mean():.1f}%")
    print('\n'.join(out), flush=True)
run(M, "1. Base (as in part 2)")
M2 = M.copy()
for c in ('v12', 'v24'): M2[c] = np.maximum(M2[c], 600 / M2.v - 1)
run(M2, "2. A player who fell off the list is worth 600, not 0")
run(M[M.v >= 2500], "3. Only players worth 2,500+ today")
run(M[M.pos != 'QB'], "4. No QBs")
run(M[M.pos != 'RB'], "5. No RBs")
run(M[M.how24.isin(['direct', 'chain', ''])], "6. 24-month value measured, not held at the 12-month figure (drops players under the floor a year on)")
M3 = M.copy(); M3['a2'] = M3.c24 / M3.groupby(['season', 'week']).c24.transform('mean')
run(M3, "7. Hold from a curve refit on the OTHER seasons' 24-month changes (no AGE_2Y)")
M4 = M.copy(); M4['a2'] = rng.permutation(M4.a2.values)
run(M4, "8. Placebo: AGE_2Y factors shuffled across players (should show nothing)")
