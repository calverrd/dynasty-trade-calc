"""Pace and pass-rate test (the Thorman / Establish the Run idea): tell the model how many plays each team runs and
allows, and how pass-heavy each side is, as of before the game. Same walk-forward as pl.py."""
import pickle, warnings, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore'); rng = np.random.default_rng(41)
F = pickle.load(open('F.pkl', 'rb')); D = pd.read_pickle('D.pkl'); P = pickle.load(open('preds.pkl', 'rb')); G = pd.read_pickle('games.pkl'); POS = ['QB', 'RB', 'WR', 'TE']; ISP = ['isQB', 'isRB', 'isWR']
print('inputs the model already has that touch pace or pass rate:', [f for f in F if any(k in f.lower() for k in ('play', 'pace', 'pass_rate', 'proe', 'att', 'total', 'spread', 'implied'))])
fix = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}; G = G[G.game_type == 'REG']
opp = pd.concat([G[['season', 'week', 'home_team', 'away_team']].rename(columns={'home_team': 'team', 'away_team': 'opp'}), G[['season', 'week', 'away_team', 'home_team']].rename(columns={'away_team': 'team', 'home_team': 'opp'})])
opp['team'] = opp.team.replace(fix); opp['opp'] = opp.opp.replace(fix)
tg = D.groupby(['season', 'week', 'team']).agg(patt=('attempts', 'sum'), car=('carries', 'sum')).reset_index().merge(opp, on=['season', 'week', 'team'], how='left')
tg['plays'] = tg.patt + tg.car; tg['prate'] = tg.patt / tg.plays.clip(lower=1); tg = tg.sort_values(['season', 'week'])
def lag(df, by, col, name):
    g = df.groupby(by)[col]; df[name + '_s'] = g.transform(lambda s: s.shift(1).expanding().mean()); df[name + '_l4'] = g.transform(lambda s: s.shift(1).rolling(4, min_periods=2).mean()); return df
tg = lag(tg, ['season', 'team'], 'plays', 'tm_plays'); tg = lag(tg, ['season', 'team'], 'prate', 'tm_prate')
dv = tg[['season', 'week', 'opp', 'plays', 'prate']].rename(columns={'opp': 'dteam', 'plays': 'dplays', 'prate': 'dprate'}).sort_values(['season', 'week'])
dv = lag(dv, ['season', 'dteam'], 'dplays', 'opp_plays_allowed'); dv = lag(dv, ['season', 'dteam'], 'dprate', 'opp_prate_faced')
tg = tg.merge(dv.drop(columns=['dplays', 'dprate']).rename(columns={'dteam': 'opp'}), on=['season', 'week', 'opp'], how='left')
tg['exp_plays'] = 0.5 * (tg.tm_plays_s + tg.opp_plays_allowed_s); tg['exp_prate'] = 0.5 * (tg.tm_prate_s + tg.opp_prate_faced_s); tg['exp_plays_l4'] = 0.5 * (tg.tm_plays_l4 + tg.opp_plays_allowed_l4)
NEW = ['tm_plays_s', 'tm_plays_l4', 'tm_prate_s', 'tm_prate_l4', 'opp_plays_allowed_s', 'opp_plays_allowed_l4', 'opp_prate_faced_s', 'opp_prate_faced_l4', 'exp_plays', 'exp_prate', 'exp_plays_l4']
D = D.merge(tg[['season', 'week', 'team'] + NEW], on=['season', 'week', 'team'], how='left')
# how well do these foresee the team's actual plays and pass rate?
chk = tg.dropna(subset=['exp_plays', 'plays']); print('team plays: corr of expected with actual %.2f | pass rate: %.2f | (n %d)' % (np.corrcoef(chk.exp_plays, chk.plays)[0, 1], np.corrcoef(chk.exp_prate, chk.prate)[0, 1], len(chk)))
def fit(tr, te, feats):
    r = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), Ridge(alpha=50.0)); h = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42)
    r.fit(tr[feats], tr.ppr); h.fit(tr[feats], tr.ppr); return 0.5 * r.predict(te[feats]) + 0.5 * h.predict(te[feats])
def run(extra):
    out = pd.Series(np.nan, D.index)
    for S in range(2022, 2027):
        tr_all = D[D.season < S]
        for p in POS:
            te = D[(D.season == S) & (D.position == p)]
            if p == 'TE': out[te.index] = fit(tr_all, te, F + ISP + extra)
            else: out[te.index] = fit(tr_all[tr_all.position == p], te, F + extra)
    return out.clip(lower=0)
D['base'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0).reindex(D.index) if False else run([])
D['pace'] = run(NEW); D['pace_small'] = run(['exp_plays', 'exp_prate', 'exp_plays_l4'])
key = ['season', 'week', 'team']; allt = D.groupby(key).agg(act=('ppr', 'sum'), imp=('implied_team_total', 'first')).reset_index(); T = D[D.season.isin(range(2022, 2027))].copy()
line = {S: np.polyfit(allt[allt.season < S].imp, allt[allt.season < S].act, 1) for S in range(2022, 2027)}; T['t_line'] = [np.polyval(line[s], i) for s, i in zip(T.season, T.implied_team_total)]
for c in ('base', 'pace'): T[c + '_td'] = T[c] * (T.t_line / T.groupby(key)[c].transform('sum')) ** 0.5
wk = T.season * 100 + T.week; st = T.baseline_ppr >= 8
def rep(nm, c):
    e = (T.ppr - T[c]).abs(); d = e - (T.ppr - T.base).abs(); blk = d.groupby(wk).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(500)]; ys = d.groupby(T.season).mean()
    rc = [spearmanr(g[c], g.ppr)[0] for _, g in T[st].groupby([wk[st], T.position[st]]) if len(g) >= 8]
    print(f'{nm:40s} miss {e.mean():.3f} ({d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}] better {int((ys<0).sum())}/5) | ' + ' '.join(f'{p} {d[T.position==p].mean():+.3f}' for p in POS) + f' | rank match, starters {np.mean(rc):.3f}')
rep('live recipe', 'base'); rep('+ all 11 pace / pass-rate inputs', 'pace'); rep('+ 3 combined inputs only', 'pace_small'); rep('live + top-down', 'base_td'); rep('pace inputs + top-down', 'pace_td')
