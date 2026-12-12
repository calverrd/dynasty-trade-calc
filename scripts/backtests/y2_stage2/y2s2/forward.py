"""Time-ordered check: for each class from 2017 on, fit only on EARLIER classes (as the live model would have been), then score.
Compare with the leave-one-class-out numbers. Base = site odds (note: the site odds themselves are leave-one-class-out)."""
import sys, numpy as np, pandas as pd, io, contextlib
sys.argv = ['model.py', '0.3']
buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(open('model.py').read().split("# ---------- live read")[0])
F2 = D[(D.live == 0) & D.done & (D.yr <= 2023)].copy(); F2 = F2[F2.hit3.notna() | (F2.si == 2)]; F2['s2'] = np.nan
for cls in range(2017, 2024):
    M = models(F2[F2.yr < cls]); te = (F2.yr == cls).values; F2.loc[te, 's2'] = apply(M, F2[te])[0]
F2 = F2[F2.yr >= 2017]; F2['hit23'] = ((F2.hit2 == 1) | (F2.hit3 == 1)).astype(int); out = ['TIME-ORDERED CHECK: classes 2017-2023, each fit only on earlier classes']
for pos in ('WR', 'RB', 'TE'):
    E0 = F2[F2.pos == pos]; Hc = H[(H.pos == pos) & (H.yr >= 2017)]
    for lbl, sel, tgt in (('Year 2, after game 8', lambda X: X[(X.si == 2) & (X.k == 8) & (X.end == 0)], 'hit23'), ('Year 2, after game 12', lambda X: X[(X.si == 2) & (X.k == 12) & (X.end == 0)], 'hit23'), ('Year 2 finished', lambda X: X[(X.si == 2) & (X.end == 1)], 'hit23'),
                          ('Year 3, after game 8', lambda X: X[(X.si == 3) & (X.k == 8) & (X.end == 0) & (X.hit_prev == 0)], 'hit3')):
        E = sel(E0); L = sel(Hc); y = E[tgt].astype(int).values; c = E.yr.values
        out.append(f"  {pos} {lbl:22s} n {len(E):3d} hits {int(y.sum()):2d} | site {wauc(E.p0.values, y, c):.3f} | earlier classes only {wauc(E.s2.values, y, c):.3f} (leave-one-out {wauc(L.s2.values, L[tgt].astype(int).values, L.yr.values):.3f}) | log loss {ll(y, E.p0.values):.3f} -> {ll(y, E.s2.values):.3f} | odds add up {E.p0.sum():.1f} -> {E.s2.sum():.1f} vs {int(y.sum())}")
print('\n'.join(out)); open('out_forward.txt', 'w').write('\n'.join(out))
