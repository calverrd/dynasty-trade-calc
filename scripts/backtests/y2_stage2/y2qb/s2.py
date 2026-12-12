"""QB stage 2 research: after the rookie year, update the odds with what he does in Year 2 (and Year 3 if Year 2 missed).
l0 = his end-of-rookie-year odds: the held-out stage-1 model (pre + PPG + games share) if he played 2+ rookie games, else his
pre-draft odds (sitters), with a 'sat' flag so the fit can price sitters differently. Rows at team games 4 / 8 / 12.
Target: Year 2 rows -> 20+ (or 16+) in Year 2 or Year 3; Year 3 rows (missed Year 2) -> 20+ in Year 3."""
import numpy as np, pandas as pd, warnings, sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
MARK = float(sys.argv[1]) if len(sys.argv) > 1 else 20
exec(open('build.py').read().split("dp = pd.read_csv")[0])          # games, TW, wk (QB scoring 'qbp'), SS, LAST_DONE
D = pd.read_pickle('qb_rows.pkl'); H = pd.read_pickle('H.pkl'); A = np.load('A20.npy' if MARK == 20 else 'A16.npy')
fin = (H.k == H.groupby('gid').k.transform('max')).values
l0_played = dict(zip(H.gid[fin], A[fin]))
lg = lambda p: np.log(np.clip(p, .005, .995) / (1 - np.clip(p, .005, .995)))
last = D.sort_values('k').groupby('gid').tail(1)
P = last[last.done & last.ph.notna()].copy()           # settled classes 2011-2023
W = {g: d for g, d in wk.groupby('player_id')}
rows = []
for r in P.itertuples():
    sat = r.gp < 2
    p0 = l0_played.get(r.gid) if not sat else (r.ph if MARK == 20 else r.p2) / 100
    if p0 is None: continue
    me = W.get(r.gid)
    for si, season in ((1, r.yr + 1), (2, r.yr + 2)):
        if si == 2 and (r.y2 or 0) >= MARK: break        # hit in Year 2: settled
        s = me[me.season == season] if me is not None else wk.iloc[0:0]
        tm = s.team.mode().iloc[0] if len(s) else None
        weeks = TW.get((season, tm), []) if tm else []
        byw = {int(x.week): x for x in s.itertuples()}
        tgt = int(max([v for v in ((r.y2, r.y3) if si == 1 else (r.y3,)) if v is not None] or [0]) >= MARK)
        for k in (4, 8, 12):
            if tm is None:   # no games at all that season: he never played; rows with 0 games
                gp, pts = 0, 0.0
            else:
                ws = weeks[:k]; R = [byw[w] for w in ws if w in byw and byw[w].attempts + byw[w].carries > 0]
                gp, pts = len(R), float(sum(x.qbp for x in R))
            rows.append(dict(gid=r.gid, n=r.n, yr=r.yr, si=si, k=k, sat=int(sat), l0=lg(p0), p0=p0, gp=gp, ppg=pts / gp if gp else 0.0, y=tgt))
S = pd.DataFrame(rows)
S['t'] = S.k / 17; S['avail'] = S.gp / S.k
S['m'] = (S.ppg * S.gp + 12 * 3) / (S.gp + 3)            # PPG so far pulled toward 12 with 3 games of weight
S['y3'] = (S.si == 2).astype(int)
for c in ('l0', 'm', 'avail'): S[c + '_t'] = S[c] * S.t
FX = ['l0', 'l0_t', 'm', 'm_t', 'avail', 'avail_t', 't', 'y3', 'sat']
def loco(cols, C=0.3):
    p = np.full(len(S), np.nan)
    for c in sorted(S.yr.unique()):
        tr, te = (S.yr != c).values, (S.yr == c).values
        X = S.loc[tr, cols].values.astype(float); mu, sd = X.mean(0), X.std(0) + 1e-9
        m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, S.y.values[tr])
        p[te] = m.predict_proba((S.loc[te, cols].values.astype(float) - mu) / sd)[:, 1]
    return p
pm = loco(FX); pb = loco(['l0', 'y3', 'sat'])          # baseline: the frozen rookie-end odds, recalibrated per stage
S['pm'], S['pb'] = pm, pb
y = S.y.values
print(f'mark {MARK}: QBs {S.gid.nunique()} (sat {S[S.sat==1].gid.nunique()}), rows {len(S)}, Year 2 rows hit {S[S.si==1].y.mean():.3f}, Year 3 rows hit {S[S.si==2].y.mean():.3f}')
br = lambda p, m: np.mean((p[m] - y[m]) ** 2)
for lab, m in [('Y2 k4', (S.si == 1) & (S.k == 4)), ('Y2 k8', (S.si == 1) & (S.k == 8)), ('Y2 k12', (S.si == 1) & (S.k == 12)), ('Y3 k8', (S.si == 2) & (S.k == 8)),
               ('sitters Y2 k8', (S.si == 1) & (S.k == 8) & (S.sat == 1)), ('played Y2 k8', (S.si == 1) & (S.k == 8) & (S.sat == 0))]:
    m = m.values
    if y[m].min() == y[m].max(): print(f'  {lab}: n {m.sum()} hits {y[m].sum()}'); continue
    print(f'  {lab:14s} n {m.sum():3d} hits {y[m].sum():2d}  AUC frozen {roc_auc_score(y[m], pb[m]):.3f} -> {roc_auc_score(y[m], pm[m]):.3f}   Brier {br(pb, m):.4f} -> {br(pm, m):.4f}')
rng = np.random.default_rng(3); cls = sorted(S.yr.unique()); idx = {c: np.where(S.yr.values == c)[0] for c in cls}
for lab, m in [('Y2 k8', ((S.si == 1) & (S.k == 8)).values), ('Y2 k12', ((S.si == 1) & (S.k == 12)).values), ('Y3 k8', ((S.si == 2) & (S.k == 8)).values)]:
    w = [0, 0]; n = 0
    for b in range(2000):
        ii = np.concatenate([idx[c] for c in rng.choice(cls, len(cls))]); ii = ii[m[ii]]
        if y[ii].min() == y[ii].max(): continue
        n += 1; w[0] += np.mean((pm[ii] - y[ii]) ** 2) < np.mean((pb[ii] - y[ii]) ** 2); w[1] += roc_auc_score(y[ii], pm[ii]) > roc_auc_score(y[ii], pb[ii])
    print(f'  {lab}: in-season beats frozen in {100*w[0]/n:.0f}% (Brier) / {100*w[1]/n:.0f}% (AUC) of class bootstraps')
ex = S[(S.si == 1) & (S.k == 8) & (S.sat == 1) & (S.gp >= 3)].sort_values('pm', ascending=False).head(8)
print('  sitters who played in Year 2 (after team game 8):', '; '.join(f"{a} '{str(b)[2:]} {100*c:.0f}%->{100*d:.0f}% ({'hit' if e else 'miss'})" for a, b, c, d, e in zip(ex.n, ex.yr, ex.pb, ex.pm, ex.y)))
S.to_pickle(f'S_{int(MARK)}.pkl')
