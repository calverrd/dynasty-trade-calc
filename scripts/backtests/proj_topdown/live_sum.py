"""How far the live projected set (everyone who played for the team in its last 4 weeks, minus Out / Doubtful) differs
from the players who actually played, and what that does to the top-down step. Uses pl_base.py's D.pkl / preds.pkl."""
import pickle, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); rng = np.random.default_rng(31)
D = pd.read_pickle('D.pkl'); P = pickle.load(open('preds.pkl', 'rb')); OUT = pd.read_pickle('out.pkl')
D['pred'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0)
outset = set(zip(OUT.season, OUT.week, OUT.player_id)); key = ['season', 'week', 'team']
T = D[D.season.isin(range(2022, 2027)) & D.pred.notna()].copy()
# phantoms: on the team in its previous 4 weeks (latest row for that team), didn't play this week, not Out / Doubtful
rows = D[['season', 'week', 'team', 'player_id', 'pred', 'position']].copy()
weeks = T[key].drop_duplicates()
ph = []
byst = {k: g for k, g in rows.groupby(['season', 'team'])}
for s, w, t in weeks.itertuples(index=False):
    g = byst.get((s, t)); 
    if g is None: continue
    prev = g[(g.week < w) & (g.week >= w - 4)]
    if prev.empty: continue
    last = prev.sort_values('week').groupby('player_id').tail(1)
    now = set(g[g.week == w].player_id)
    for r in last.itertuples(index=False):
        if r.player_id in now or (s, w, r.player_id) in outset: continue
        # moved to another team since? skip if he played for another team this week
        ph.append((s, w, t, r.player_id, r.pred, r.position))
PH = pd.DataFrame(ph, columns=['season', 'week', 'team', 'player_id', 'pred_last', 'position'])
# a phantom only counts if he isn't on another team's played rows this week
other = set(zip(D.season, D.week, D.player_id)); PH = PH[[(a, b, c) not in other for a, b, c in zip(PH.season, PH.week, PH.player_id)]]
phs = PH.groupby(key).pred_last.agg(['sum', 'size']).reset_index().rename(columns={'sum': 'ph_sum', 'size': 'ph_n'})
tm = T.groupby(key).agg(sp=('pred', 'sum'), imp=('implied_team_total', 'first'), act=('ppr', 'sum')).reset_index().merge(phs, on=key, how='left').fillna({'ph_sum': 0, 'ph_n': 0})
print(f'team-weeks {len(tm)} | phantoms a team-week: {tm.ph_n.mean():.2f} players, {tm.ph_sum.mean():.2f} projected points (sum of played players {tm.sp.mean():.1f}) | share with 5+ phantom points {np.mean(tm.ph_sum >= 5):.0%}')
print('phantom points by position:', PH.groupby('position').pred_last.sum().div(len(tm)).round(2).to_dict())
allt = D.groupby(key).agg(act=('ppr', 'sum'), imp=('implied_team_total', 'first')).reset_index()
tm['t_line'] = np.nan
for S in range(2022, 2027):
    tr = allt[allt.season < S]; b = np.polyfit(tr.imp, tr.act, 1); m = tm.season == S; tm.loc[m, 't_line'] = np.polyval(b, tm.imp[m])
T = T.merge(tm[key + ['sp', 'ph_sum', 't_line']], on=key, how='left'); wk = T.season * 100 + T.week
def score(nm, pred):
    e = (T.ppr - pred).abs(); d = e - (T.ppr - T.pred).abs(); blk = d.groupby(wk).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(400)]
    ys = d.groupby(T.season).mean()
    print(f'{nm:58s} miss {e.mean():.3f} ({d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}] better {int((ys<0).sum())}/5) bias {np.mean(pred - T.ppr):+.2f}')
score('lab: sum over players who played', T.pred * (T.t_line / T.sp) ** 0.5)
score('live-like: sum includes the phantoms', T.pred * (T.t_line / (T.sp + T.ph_sum)) ** 0.5)
# fix 1: only players projected 4+ count toward the sum and get scaled? (the sum still sees the phantoms above 4)
# fix 2: refit the target on the live-like sum: target relationship act ~ line, ratio vs live sum scaled by the typical live/played ratio
k = (T.sp / (T.sp + T.ph_sum)); kk = {S: np.median(k[T.season < S]) if (T.season < S).any() else np.median(k) for S in range(2022, 2027)}
T['kfix'] = T.season.map(kk)
score('live-like, phantom share corrected by its typical size', T.pred * (T.t_line / ((T.sp + T.ph_sum) * T.kfix)) ** 0.5)
print('k by season (played share of the live-like sum, median):', {S: round(float(np.median(k[T.season == S])), 3) for S in range(2022, 2027)}, 'all', round(float(np.median(k)), 3))
# k-corrected at a fixed k (pooled 2022-25) for 2026, and fixed for all
kf = float(np.median(k[T.season < 2026]))
score(f'live-like, fixed k = {kf:.3f}', T.pred * (T.t_line / ((T.sp + T.ph_sum) * kf)) ** 0.5)
