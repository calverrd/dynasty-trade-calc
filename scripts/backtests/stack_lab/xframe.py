#!/usr/bin/env python3
"""Extended frame: the live builder's inputs for EVERY game a player was on the field (1+ offensive snap) or had a stat
row, not only games with a stat row. As-of construction: the state after each stat row (rolling / expanding / weighted,
including that row) is carried to any later target week by merge_asof on strictly earlier weeks, so a game never sees
itself. On stat rows it must equal the builder's own inputs (checked below, every input). Writes xframe.pkl."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, numpy as np, pandas as pd, warnings
sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]; warnings.filterwarnings('ignore')
from plib import frame, POS
RAW = RAW_
d = frame(); D = d['df']; D = D.loc[:, ~D.columns.duplicated()].copy()
D['player_id'] = D.player_id.astype(object); D = D.sort_values(['player_id', 'season', 'week']).reset_index(drop=True)
F = d['F']; FC = d['F_COMP']
LAG = ["ppr", "xfp", "targets", "target_share", "carries", "carry_share", "attempts", "air_yards", "wopr", "qb6", "snap", "ay_share"]
g = D.groupby(['player_id', 'season'], sort=False); key = [D.player_id, D.season]
P = D[['player_id', 'season', 'week', 'team', 'position']].copy()
for c in LAG:
    P[f'{c}_l4'] = g[c].transform(lambda x: x.rolling(4, min_periods=1).mean())
    P[f'{c}_std'] = g[c].transform(lambda x: x.expanding(min_periods=1).mean())
    P[f'{c}_l3'] = g[c].transform(lambda x: x.rolling(3, min_periods=1).mean())
    P[f'{c}_ew'] = D.groupby('player_id')[c].transform(lambda x: x.ewm(halflife=4, min_periods=1).mean())
for c in ['c_rec', 'c_rush', 'c_rest']:
    P[f'{c}_l4'] = g[c].transform(lambda x: x.rolling(4, min_periods=1).mean()); P[f'{c}_std'] = g[c].transform(lambda x: x.expanding(min_periods=1).mean())
P['ppr_career_l6'] = D.groupby('player_id')['ppr'].transform(lambda x: x.rolling(6, min_periods=1).mean())
P['xfp_career_l6'] = D.groupby('player_id')['xfp'].transform(lambda x: x.rolling(6, min_periods=1).mean())
P['last_ppr'] = D.ppr; P['games_played_std'] = g.cumcount() + 1
P['ppr_sd'] = g['ppr'].transform(lambda x: x.expanding().std())
WITHIN = [f'{c}_{h}' for c in LAG for h in ('l4', 'std', 'l3')] + [f'{c}_{h}' for c in ('c_rec', 'c_rush', 'c_rest') for h in ('l4', 'std')] + ['last_ppr', 'games_played_std', 'ppr_sd']
CROSS = [f'{c}_ew' for c in LAG] + ['ppr_career_l6', 'xfp_career_l6']
P['t'] = P.season * 100 + P.week
# --- target rows: stat rows + snap-only rows
ids = pd.read_csv(f'{RAW}/db_playerids.csv', low_memory=False).dropna(subset=['pfr_id', 'gsis_id']).drop_duplicates('pfr_id')
pl = pd.read_csv(f'{RAW}/players.csv', low_memory=False).dropna(subset=['pfr_id', 'gsis_id']).drop_duplicates('pfr_id')
m = {**dict(zip(pl.pfr_id, pl.gsis_id)), **dict(zip(ids.pfr_id, ids.gsis_id))}
sn = pd.concat([pd.read_csv(f'{RAW}/snaps_{y}.csv', low_memory=False) for y in range(2013, 2027)])
sn = sn[(sn.game_type == 'REG') & (sn.offense_snaps > 0)].copy(); sn['player_id'] = sn.pfr_player_id.map(m).astype(object)
ps = D.groupby(['player_id', 'season']).position.last().to_dict(); pa = D.groupby('player_id').position.last().to_dict()
sn['position'] = [ps.get((a, y)) or pa.get(a) for a, y in zip(sn.player_id, sn.season)]
sn = sn.dropna(subset=['player_id', 'position']).drop_duplicates(['player_id', 'season', 'week'])[['player_id', 'season', 'week', 'team', 'position', 'offense_pct', 'offense_snaps']]
FIX = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}
stat = D[['player_id', 'season', 'week', 'team', 'position', 'ppr', 'attempts', 'carries', 'targets']].assign(has_stat=1)
X = stat.merge(sn.rename(columns={'team': 'tm2', 'position': 'pos2'}), on=['player_id', 'season', 'week'], how='outer')
X['has_stat'] = X.has_stat.fillna(0).astype(int); X['team'] = X.team.fillna(X.tm2.replace(FIX)); X['position'] = X.position.fillna(X.pos2)
X['touch'] = (X.attempts.fillna(0) + X.carries.fillna(0) + X.targets.fillna(0) > 0) | (X.ppr.fillna(0) != 0)
X['onfield'] = (X.offense_snaps.fillna(0) > 0) | X.touch          # a game played: 1+ offensive snap, or a touch / points
X['ppr'] = X.ppr.fillna(0.0); X = X[X.season >= 2013].drop(columns=['tm2', 'pos2', 'attempts', 'carries', 'targets'])
# the builder's team codes come from the stats file; check they agree where both exist
X['t'] = X.season * 100 + X.week
X['player_id'] = X.player_id.astype(object); X = X.sort_values('t').reset_index(drop=True)
A = P.sort_values('t')
W = pd.merge_asof(X[['player_id', 'season', 't']], A[['player_id', 'season', 't'] + WITHIN].assign(lw=A.week), on='t', by=['player_id', 'season'], allow_exact_matches=False)
C = pd.merge_asof(X[['player_id', 't']], A[['player_id', 't'] + CROSS].assign(lt=A.t), on='t', by='player_id', allow_exact_matches=False)
for c in WITHIN + ['lw']: X[c] = W[c].values
for c in CROSS + ['lt']: X[c] = C[c].values
X['games_played_std'] = X.games_played_std.fillna(0)
py = D.groupby(['player_id', 'season'], as_index=False).agg(prior_yr_ppr=('ppr', 'mean'), prior_yr_xfp=('xfp', 'mean'), prior_yr_games=('week', 'count')); py['season'] += 1
X = X.merge(py, on=['player_id', 'season'], how='left')
PRIOR = {"QB": 15.5, "RB": 8.5, "WR": 8.5, "TE": 6.5}
an = X.prior_yr_ppr.fillna(X.position.map(PRIOR)); w = X.games_played_std / (X.games_played_std + 4.0); X['baseline_ppr'] = w * X.ppr_std.fillna(an) + (1 - w) * an
# team-week inputs from the builder's rows; schedule for teams with none
gm = pd.read_csv(f'{RAW}/games.csv', low_memory=False); gm = gm[(gm.game_type == 'REG') & (gm.season >= 2013)]
h = pd.DataFrame(dict(season=gm.season, week=gm.week, team=gm.home_team, opp=gm.away_team, is_home=1.0, team_spread=gm.spread_line, total_line=gm.total_line, roof=gm.roof))
a = pd.DataFrame(dict(season=gm.season, week=gm.week, team=gm.away_team, opp=gm.home_team, is_home=0.0, team_spread=-gm.spread_line, total_line=gm.total_line, roof=gm.roof))
ts = pd.concat([h, a]).drop_duplicates(['season', 'week', 'team']); ts['is_dome'] = ts.roof.isin(['dome', 'closed']).astype(float)
ts['implied_team_total'] = (ts.total_line + ts.team_spread) / 2; ts['opp_implied'] = ts.total_line - ts.implied_team_total
X = X.merge(ts.drop(columns='roof'), on=['season', 'week', 'team'], how='left')
se = D.groupby(['season', 'week', 'opp', 'position'], as_index=False).sched_edge.first(); X = X.merge(se, on=['season', 'week', 'opp', 'position'], how='left')
va = D.groupby(['season', 'week', 'team'], as_index=False)[['vacated_target_share', 'vacated_carry_share']].first(); X = X.merge(va, on=['season', 'week', 'team'], how='left')
inj = pd.concat([pd.read_csv(f'{RAW}/inj_{y}.csv', low_memory=False) for y in range(2013, 2027)]); inj = inj.dropna(subset=['gsis_id'])
q = inj.assign(questionable=(inj.report_status == 'Questionable').astype(float), rout=inj.report_status.isin(['Out', 'Doubtful']).astype(float)).groupby(['season', 'week', 'gsis_id'], as_index=False)[['questionable', 'rout']].max().rename(columns={'gsis_id': 'player_id'})
X = X.merge(q, on=['season', 'week', 'player_id'], how='left')
for c in ['sched_edge', 'vacated_target_share', 'vacated_carry_share', 'questionable', 'rout']: X[c] = X[c].fillna(0.0)
# RB depth tier: the builder's own value on stat rows; an added row ranks against that team's stat rows
b = D[['player_id', 'season', 'week', 'tier_t', 'tier_c']]; X = X.merge(b, on=['player_id', 'season', 'week'], how='left')
pl_ = D[(D.attempts + D.carries + D.targets > 0) | (D.ppr.fillna(0) != 0)]
pool = {k: (np.asarray(v.target_share_l4.dropna()), np.asarray(v.carry_share_l4.dropna())) for k, v in pl_.groupby(['season', 'week', 'team'])}
need = X.tier_t.isna()
def rk(r, i, c):
    v = getattr(r, c); k = (r.season, r.week, r.team)
    return 99 if (v is None or not np.isfinite(v) or k not in pool) else 1 + int((pool[k][i] > v).sum())
nn = X[need]
X.loc[need, 'tier_t'] = [float(rk(r, 0, 'target_share_l4') <= 2) for r in nn.itertuples()]; X.loc[need, 'tier_c'] = [float(rk(r, 1, 'carry_share_l4') <= 1) for r in nn.itertuples()]
X['vts_x_tier'] = X.vacated_target_share * X.tier_t; X['vcs_x_tier'] = X.vacated_carry_share * X.tier_c
for p in ['QB', 'RB', 'WR']: X[f'is{p}'] = (X.position == p).astype(float)
# in the live pool: a stat row in the last 4 weeks, or (Weeks 1-2) any row last season
X['inpool'] = ((X.lw >= X.week - 4) | ((X.week <= 2) & X.prior_yr_games.notna()))
# --- parity with the builder on stat rows
Z = X[X.has_stat == 1].merge(D[['player_id', 'season', 'week'] + F + FC + d['F_TIER']], on=['player_id', 'season', 'week'], suffixes=('', '__b'), how='inner'); Z = Z[Z.season >= 2014]
bad = {}
for c in F + FC + d['F_TIER']:
    x, y = Z[c].astype(float), Z[c + '__b'].astype(float); diff = (x - y).abs(); mis = ((diff > 1e-6) | (x.isna() != y.isna())); bad[c] = int(mis.sum())
print('parity on', len(Z), 'stat rows; inputs that differ anywhere:', {k: v for k, v in bad.items() if v})
print('rows', len(X), 'stat', int(X.has_stat.sum()), 'snap-only', int((X.has_stat == 0).sum())); print(X[X.onfield].groupby(['season', 'position']).size().unstack())
X.to_pickle((LAB+'/xframe.pkl'))
