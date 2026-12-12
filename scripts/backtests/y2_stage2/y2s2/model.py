"""Year 2 model, stage 2 (offline rework, Dec 6). Updates a player's hit odds after his rookie season with what he has done since.
Two small models, fit by position, held out by draft class:
  F  "finishes THIS season at the mark" from games banked, PPG so far, PPG needed over the games left, availability, time, prior.
     Rows: Year 2 seasons (everyone) and Year 3 seasons (players who missed in Year 2), after team games 4, 8, 12.
     Impossible cases are 0 by rule (cannot reach 8 games). After the last game the result is known (1 or 0).
  N  "hits NEXT season" for players who miss this one: fit ONLY on players who missed in Year 2 (flaw 2), from the prior and
     the Year 2 state at that checkpoint.
Year 2, in season:  odds = F + (1 - F) x N.      After Year 2: 1 if he hit, else N at season end.
Year 3 (missed Year 2): odds = F, a this-season number (flaw 3).   Team-game denominators (flaw 4). Each player-season's rows
weigh 1 in total (flaw 4: repeated rows).  Base for every comparison: the site's frozen end-of-rookie-year odds."""
import numpy as np, pandas as pd, warnings, sys
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, '/home/claude/y2lab'); from lab import _pairs
T = pd.read_pickle('panel.pkl'); rng = np.random.default_rng(17); C = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3; PRIOR_G = 3
def feats(D):
    D = D.copy(); rem = (D.total - D.k).clip(lower=0)
    D['sp'] = (D.pts + PRIOR_G * D.prev_ppg) / (D.g + PRIOR_G)                 # PPG so far, pulled toward last season's with 3 games of weight
    D['m'] = D.sp - D.mark
    need = np.where(rem > 0, (D.mark * (D.g + rem) - D.pts) / rem.replace(0, np.nan), np.nan)   # PPG needed over the games left, if he plays them all
    D['cush'] = (D.sp - pd.Series(need, index=D.index).clip(-30, 40)).fillna(0).clip(-40, 40)
    D['avail'] = D.g / D.k; D['t'] = D.k / D.total; D['y3'] = (D.si == 3).astype(int)
    D['clinch'] = ((D.g >= 8) & (D.ppg >= D.mark)).astype(int)                 # 8+ games banked at or above the mark
    D['imposs'] = (D.g + rem < 8).astype(int)
    for c in ('m', 'cush', 'avail', 'l0'): D[c + '_t'] = D[c] * D.t   # the prior counts for less as the season goes on
    D['cl_m'] = D.clinch * (D.ppg - D.mark).clip(0, 6)
    return D
FX = ['l0', 'l0_t', 'm', 'cush', 'avail', 't', 'm_t', 'cush_t', 'avail_t', 'y3', 'clinch', 'cl_m']
NX = ['l0', 'l0_t', 'sp', 'avail', 't', 'sp_t', 'avail_t']
def fit(X, y, w):
    mu, sd = X.mean(0), X.std(0) + 1e-9; m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y, sample_weight=w)
    return lambda Z: m.predict_proba((np.asarray(Z, float) - mu) / sd)[:, 1]
D = feats(T); D['sp_t'] = D.sp * D.t
def models(train):
    """train = rows of finished seasons from the classes allowed in training"""
    out = {}
    for pos in ('WR', 'RB', 'TE'):
        P = train[train.pos == pos]
        Fr = P[(P.end == 0) & (P.live == 0) & P.done & ((P.si == 2) | (P.hit_prev == 0)) & (P.imposs == 0)]
        w = 1 / Fr.groupby(['gid', 'si']).k.transform('size')
        Nr = P[(P.si == 2) & (P.live == 0) & P.done & (P.hit2 == 0) & P.hit3.notna()]
        wn = 1 / Nr.groupby('gid').k.transform('size')
        out[pos] = (fit(Fr[FX].values, Fr.hit_s.values, w.values), fit(Nr[NX].values, Nr.hit3.astype(int).values, wn.values))
    return out
def apply(M, R):
    """stage-2 odds for rows R (one position at a time inside)"""
    p = np.full(len(R), np.nan); f = np.full(len(R), np.nan); nx = np.full(len(R), np.nan)
    for pos in ('WR', 'RB', 'TE'):
        i = (R.pos == pos).values
        if not i.any(): continue
        Fm, Nm = M[pos]; S = R[i]
        F = np.where(S.imposs == 1, 0.0, Fm(S[FX].values)); F = np.where((S.end == 1) & S.done, S.hit_s, F)
        Nn = Nm(S[NX].values)
        f[i] = F; nx[i] = Nn
        p[i] = np.where(S.si == 2, F + (1 - F) * Nn, F)
    return p, f, nx
# ---------- held out by class ----------
H = D[(D.live == 0) & D.done & (D.yr <= 2023)].copy(); H = H[H.hit3.notna() | (H.si == 2)]
for c in ('s2', 'F', 'N'): H[c] = np.nan
for cls in sorted(H.yr.unique()):
    M = models(H[H.yr != cls]); te = (H.yr == cls).values; p, f, nx = apply(M, H[te]); H.loc[te, 's2'] = p; H.loc[te, 'F'] = f; H.loc[te, 'N'] = nx
H['hit23'] = ((H.hit2 == 1) | (H.hit3 == 1)).astype(int)
def wauc(s, y, c):
    num = den = 0
    for cl in np.unique(c): a, b = _pairs(s[c == cl], y[c == cl]); num += a; den += b
    return num / den if den else np.nan
def boot(base, cand, y, c, B=2000):
    U = np.unique(c); per = {cl: (_pairs(base[c == cl], y[c == cl]), _pairs(cand[c == cl], y[c == cl])) for cl in U}; g = []
    for _ in range(B):
        pk = rng.choice(U, len(U)); d = sum(per[k][0][1] for k in pk)
        if d: g.append((sum(per[k][1][0] for k in pk) - sum(per[k][0][0] for k in pk)) / d)
    return 100 * np.percentile(g, 5), 100 * np.percentile(g, 95)
ll = lambda y, q: float(-np.mean(y * np.log(np.clip(q, 1e-3, 1 - 1e-3)) + (1 - y) * np.log(np.clip(1 - q, 1e-3, 1 - 1e-3))))
O = []
def P(s=''): O.append(s); print(s)
def line(lbl, E, y, cand='s2'):
    yy, c, b, q = y.values.astype(int), E.yr.values, E.p0.values, E[cand].values
    if yy.sum() < 3 or yy.sum() == len(yy): P(f"     {lbl:26s} n {len(E):3d} hits {int(yy.sum()):3d} (too few to rank)"); return
    lo, hi = boot(b, q, yy, c); old, new = c <= 2017, c > 2017
    P(f"     {lbl:26s} n {len(E):3d} hits {int(yy.sum()):3d} | within-class AUC {wauc(b, yy, c):.3f} -> {wauc(q, yy, c):.3f} ({100 * (wauc(q, yy, c) - wauc(b, yy, c)):+5.1f}; 90% {lo:+5.1f} to {hi:+5.1f}; older {100 * (wauc(q[old], yy[old], c[old]) - wauc(b[old], yy[old], c[old])):+5.1f} newer {100 * (wauc(q[new], yy[new], c[new]) - wauc(b[new], yy[new], c[new])):+5.1f})"
      f" | log loss {ll(yy, b):.3f} -> {ll(yy, q):.3f} | Brier {np.mean((b - yy) ** 2):.4f} -> {np.mean((q - yy) ** 2):.4f} | odds add up {b.sum():5.1f} -> {q.sum():5.1f} vs {int(yy.sum())}")
P(f"YEAR 2 MODEL, STAGE 2: held out by draft class, classes 2011-2023 (C = {C}). Base = the site's frozen end-of-rookie-year odds.")
for pos in ('WR', 'RB', 'TE'):
    E0 = H[H.pos == pos]
    P(f"\n== {pos} ==\n  (1) During Year 2. Target: a hit season in Year 2 or Year 3.")
    for k, lbl in ((4, 'after team game 4'), (8, 'after team game 8'), (12, 'after team game 12')): E = E0[(E0.si == 2) & (E0.k == k) & (E0.end == 0)]; line(lbl, E, E.hit23)
    E = E0[(E0.si == 2) & (E0.end == 1)]; line('Year 2 finished', E, E.hit23)
    Em = E[(E.hit2 == 0) & E.hit3.notna()]; P(f"  (2) Offseason after Year 2, players who missed in Year 2. Target: a hit in Year 3."); line('missed Year 2', Em, Em.hit3)
    P(f"  (3) During Year 3, players who missed in Year 2. Target: a hit THIS season (Year 3).")
    for k, lbl in ((4, 'after team game 4'), (8, 'after team game 8'), (12, 'after team game 12')): E = E0[(E0.si == 3) & (E0.k == k) & (E0.end == 0) & (E0.hit_prev == 0)]; line(lbl, E, E.hit3)
    P("  (4) Clinching (flaw 1): Year 2 or 3, after team game 12, 8+ games played. F = this-season odds.")
    Ck = E0[(E0.k == 12) & (E0.end == 0) & (E0.g >= 8) & ((E0.si == 2) | (E0.hit_prev == 0))]
    for lbl, m in (('1.5+ PPG above the mark', Ck.ppg >= Ck.mark + 1.5), ('0 to 1.5 above', (Ck.ppg >= Ck.mark) & (Ck.ppg < Ck.mark + 1.5)), ('0 to 2 below', (Ck.ppg < Ck.mark) & (Ck.ppg >= Ck.mark - 2)), ('2 to 5 below', (Ck.ppg < Ck.mark - 2) & (Ck.ppg >= Ck.mark - 5)), ('5+ below', Ck.ppg < Ck.mark - 5)):
        S = Ck[m]
        if len(S): P(f"     {lbl:26s} n {len(S):3d} | finished at the mark {int(S.hit_s.sum()):3d} ({100 * S.hit_s.mean():3.0f}%) | F average {100 * S.F.mean():3.0f}% | site odds average {100 * S.p0.mean():3.0f}%")
    P("  (5) Calibration of the stage-2 number, every Year 2 checkpoint together (odds band: hits / players = actual %, average odds):")
    E = E0[E0.si == 2]; s = []
    for lo_, hi_ in ((0, 5), (5, 15), (15, 35), (35, 65), (65, 90), (90, 101)):
        b = E[(E.s2 * 100 >= lo_) & (E.s2 * 100 < hi_)]
        if len(b): s.append(f"{lo_}-{min(hi_, 100)}%: {int(b.hit23.sum())}/{len(b)} = {100 * b.hit23.mean():.0f}% (avg {100 * b.s2.mean():.0f}%; {b.gid.nunique()} players)")
    P('     ' + ' | '.join(s))
    miss = E[(E.s2 >= .9) & (E.hit23 == 0)]
    if len(miss): P('     at 90%+ and missed: ' + '; '.join(f"{n} {int(y)} ({len(g)} checkpoint{'s' if len(g) > 1 else ''})" for (n, y), g in miss.groupby(['n', 'yr'])))
H.to_pickle('heldout.pkl')
# ---------- live read: fit on every finished season, apply to the latest state of the 2024 and 2025 classes ----------
A = D[(D.live == 0) & D.done]; M = models(A[A.hit3.notna() | (A.si == 2)])
L = D[D.live == 1].copy(); L['s2'], L['F'], L['N'] = apply(M, L)
# a Year 3 player who already hit in Year 2 is settled
hit2 = D[(D.si == 2) & (D.end == 1)].set_index('gid').hit_s; L['hit2b'] = L.gid.map(hit2).fillna(0)
L.loc[(L.si == 3) & (L.hit2b == 1), 's2'] = 1.0
L.to_pickle('live.pkl')
P("\n== LIVE READ, 2026 season in progress (fit on every finished season) ==")
for si, lbl in ((2, 'Year 2 players (2025 class): odds of a hit in Year 2 or 3'), (3, 'Year 3 players (2024 class): odds of a hit THIS season; 100% = already hit in Year 2')):
    S = L[L.si == si].assign(d=lambda d: (d.s2 - d.p0) * 100); P(f"  {lbl}. {len(S)} players; site odds add up to {S.p0.sum():.1f}, stage 2 to {S.s2.sum():.1f}.")
    S = S.reindex(S.d.abs().sort_values(ascending=False).index).head(14)
    for r in S.itertuples(): P(f"     {r.n:22s} {r.pos}  {r.g:2d} games of {r.k:2d}, {r.ppg:4.1f} PPG (mark {r.mark})  site {100 * r.p0:3.0f}% -> {100 * r.s2:3.0f}%" + (f"   [this season {100 * r.F:3.0f}%, next season if he misses {100 * r.N:3.0f}%]" if si == 2 else ''))
open(f"out_model_C{C}.txt", 'w').write('\n'.join(O))
