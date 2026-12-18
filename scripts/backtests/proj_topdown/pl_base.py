"""Weekly projection model lab: walk-forward by season (test 2022-2026, train on earlier seasons from 2020), the site's
own features and fit (ridge + boosting 50/50), then one change at a time. Miss = mean absolute error, PPR points."""
import pickle, warnings, sys, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore'); rng = np.random.default_rng(12)
F = pickle.load(open('F.pkl', 'rb')); D = pd.read_pickle('train.pkl').reset_index(drop=True); G = pd.read_pickle('games.pkl'); OUT = pd.read_pickle('out.pkl')
POS = ['QB', 'RB', 'WR', 'TE']
# ---- extra inputs (all known before kickoff)
G = G[G.game_type == 'REG']
rest = pd.concat([G[['season', 'week', 'home_team', 'home_rest', 'wind', 'temp', 'roof']].rename(columns={'home_team': 'team', 'home_rest': 'rest'}),
                  G[['season', 'week', 'away_team', 'away_rest', 'wind', 'temp', 'roof']].rename(columns={'away_team': 'team', 'away_rest': 'rest'})])
rest['team'] = rest.team.replace({'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'})
D = D.merge(rest, on=['season', 'week', 'team'], how='left')
D['short_week'] = (D.rest <= 5).astype(float); D['long_rest'] = (D.rest >= 10).astype(float)
outdoor = ~D.roof.isin(['dome', 'closed']); D['wind_o'] = np.where(outdoor, D.wind, 0.0); D['cold'] = np.where(outdoor & (D.temp < 35), 1.0, 0.0)
D = D.sort_values(['player_id', 'season', 'week']); g = D.groupby(['player_id', 'season'], sort=False)
D['snap_last'] = g.snap.shift(1); D['snap_last_vs_l4'] = D.snap_last - D.snap_l4
D['tgt_last'] = g.targets.shift(1); D['car_last'] = g.carries.shift(1); D['xfp_last'] = g.xfp.shift(1)
D['ppr_sd'] = g.ppr.transform(lambda s: s.shift(1).expanding().std())
# team's QB from its previous game, and whether he is ruled out this week
qb = D[D.position == 'QB'].sort_values(['season', 'week']); top = qb.loc[qb.groupby(['season', 'week', 'team']).attempts.idxmax(), ['season', 'week', 'team', 'player_id', 'ppr_std']]
top = top.sort_values(['team', 'season', 'week']); top['prev_qb'] = top.groupby(['team', 'season']).player_id.shift(1); top['prev_qb_ppg'] = top.groupby(['team', 'season']).ppr_std.shift(1)
outset = set(zip(OUT.season, OUT.week, OUT.player_id))
allw = D[['season', 'week', 'team']].drop_duplicates().merge(top[['season', 'week', 'team', 'prev_qb', 'prev_qb_ppg', 'player_id']].rename(columns={'player_id': 'qb_now'}), how='left')
allw['qb_out'] = [1.0 if (s, w, q) in outset else 0.0 for s, w, q in zip(allw.season, allw.week, allw.prev_qb)]
allw['qb_out_x'] = allw.qb_out * allw.prev_qb_ppg.fillna(15)
D = D.merge(allw[['season', 'week', 'team', 'qb_out', 'qb_out_x']], on=['season', 'week', 'team'], how='left').reset_index(drop=True)
print('qb_out player-weeks', int(D.qb_out.sum()), 'short weeks', int(D.short_week.sum()))
ISP = ['isQB', 'isRB', 'isWR']
def fit(tr, te, feats, y='ppr', rw=0.5, loss='squared_error', sw=None, hp=None):
    r = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), Ridge(alpha=50.0))
    kw = dict(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42); kw.update(hp or {})
    h = HistGradientBoostingRegressor(loss=loss, **kw)
    r.fit(tr[feats], tr[y], ridge__sample_weight=sw); h.fit(tr[feats], tr[y], sample_weight=sw)
    return r.predict(te[feats]), h.predict(te[feats])
import os; SEASONS = [int(x) for x in os.environ.get('PL_SEASONS', '2022,2023,2024,2025,2026').split(',')]; P = {}   # (Dec 17) PL_SEASONS: the weather lab scores 2021 too; default unchanged
def run(name, feats_extra=(), allpos=('TE',), loss='squared_error', recency=False, hp=None):
    pr, ph = pd.Series(np.nan, D.index), pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr_all = D[D.season < S]; sw_all = (0.7 ** (S - 1 - tr_all.season)).values if recency else None
        for p in POS:
            te = D[(D.season == S) & (D.position == p)]
            if p in allpos: tr, feats, sw = tr_all, F + ISP + list(feats_extra), sw_all
            else: m = (tr_all.position == p).values; tr, feats, sw = tr_all[m], F + list(feats_extra), (sw_all[m] if recency else None)
            a, b = fit(tr, te, feats, loss=loss, sw=sw, hp=hp); pr[te.index] = a; ph[te.index] = b
    P[name] = (pr, ph); return pr, ph
T = D[D.season.isin(SEASONS)]; wk = T.season * 100 + T.week
def score(name, rw=0.5, base='base', brw=0.5, show=True):
    pr, ph = P[name]; pred = (rw * pr + (1 - rw) * ph)[T.index].clip(lower=0); b = (brw * P[base][0] + (1 - brw) * P[base][1])[T.index].clip(lower=0)
    e, eb = (T.ppr - pred).abs(), (T.ppr - b).abs(); out = [name if rw == 0.5 else f'{name} ridge {rw}']
    for p in POS + ['ALL']:
        m = (T.position == p) if p != 'ALL' else pd.Series(True, T.index); d = (e - eb)[m]; blk = d.groupby(wk[m]).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(400)]
        seas = d.groupby(T.season[m]).mean(); out.append(f'{p} {e[m].mean():.3f} ({d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}] {int((seas<0).sum())}/{len(seas)})')
    st = T.baseline_ppr >= 8; out.append(f'starters {e[st].mean():.3f} ({(e-eb)[st].mean():+.3f})')
    if show: print(' | '.join(out), flush=True)
run('base'); score('base')
pickle.dump({k: (v[0], v[1]) for k, v in P.items()}, open('preds.pkl', 'wb')); D.to_pickle('D.pkl')
