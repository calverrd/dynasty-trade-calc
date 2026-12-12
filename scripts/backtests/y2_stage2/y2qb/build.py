"""QB Year 2-3 research table: one row per drafted QB (2011-2026) per team game k (4..17) of his rookie season.
Outcome: best Year 2-3 season PPG (8+ games), PPR + 2 x passing TDs (6-pt passing TDs, the QB prospect model's scoring).
Hit 20+, starter 16+ (the prospect model's head / second marks)."""
import json, numpy as np, pandas as pd
RAW = '/tmp/y2raw2'
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
FIRST = 2011
games = pd.read_csv(f'{RAW}/games.csv', low_memory=False)
games = games[(games.game_type == 'REG') & (games.season >= FIRST)].copy()
for c in ('home_team', 'away_team'): games[c] = games[c].replace(TEAM)
played = games[games.home_score.notna()]
CUR = int(games.season.max())
done = games.groupby('season').home_score.apply(lambda s: s.notna().all()); LAST_DONE = int(max(s for s, ok in done.items() if ok))
g2 = pd.concat([played[['season', 'week', 'home_team']].rename(columns={'home_team': 'team'}), played[['season', 'week', 'away_team']].rename(columns={'away_team': 'team'})]).sort_values(['season', 'team', 'week'])
TW = {k: list(d.week) for k, d in g2.groupby(['season', 'team'])}
cols = ['player_id', 'season', 'week', 'season_type', 'team', 'position', 'attempts', 'completions', 'passing_yards', 'passing_tds', 'passing_interceptions', 'carries', 'rushing_yards', 'rushing_tds', 'fantasy_points_ppr', 'sacks_suffered']
wk = []
for y in range(FIRST, CUR + 1):
    d = pd.read_csv(f'{RAW}/stats_{y}.csv', low_memory=False)
    d = d[[c for c in cols if c in d.columns]]
    wk.append(d)
wk = pd.concat(wk); wk = wk[wk.season_type == 'REG'].copy(); wk['team'] = wk.team.replace(TEAM)
for c in ['attempts', 'completions', 'passing_yards', 'passing_tds', 'passing_interceptions', 'carries', 'rushing_yards', 'rushing_tds', 'fantasy_points_ppr', 'sacks_suffered']:
    if c in wk: wk[c] = wk[c].fillna(0)
wk['qbp'] = wk.fantasy_points_ppr + 2 * wk.passing_tds
ss = wk.groupby(['player_id', 'season']).agg(gp=('week', 'count'), p=('qbp', 'sum')).reset_index(); ss = ss[ss.gp >= 8]; ss['p'] /= ss.gp
SS = {(a, b): c for a, b, c in zip(ss.player_id, ss.season, ss.p)}
dp = pd.read_csv(f'{RAW}/draft_picks.csv', low_memory=False)
dp = dp[(dp.season >= FIRST) & (dp.position == 'QB') & dp.gsis_id.notna()]
pq = json.load(open('/home/claude/rbrepo/data/predraft-qb.json')); F = pq['fields']
PD = {}
for r in pq['rows']:
    o = dict(zip(F, r))
    if o.get('pk'): PD[(o['yr'], o['pk'])] = (o['ph'], o['p2'], o['tier'], o['cs'], o['st'])
W = {g: d for g, d in wk.groupby('player_id')}
rows = []
for r in dp.itertuples():
    y, gid, pk = int(r.season), r.gsis_id, int(r.pick)
    me = W.get(gid); me = me[me.season == y] if me is not None else wk.iloc[0:0]
    tm = me.team.mode().iloc[0] if len(me) else TEAM.get(r.team, r.team)
    weeks = TW.get((y, tm), []); byw = {int(x.week): x for x in me.itertuples()}
    y2, y3 = SS.get((gid, y + 1)), SS.get((gid, y + 2))
    best = max([v for v in (y2, y3) if v is not None] or [0])
    ph, p2, tier, cs, st = PD.get((y, pk), (None, None, None, None, None))
    base = dict(yr=y, gid=gid, n=r.pfr_player_name, pk=pk, ph=ph, p2=p2, tier=tier, cs=cs, pst=st, best=best, y2=y2, y3=y3,
                done=y + 2 <= LAST_DONE, y1=SS.get((gid, y)))
    for k in range(4, min(17, len(weeks)) + 1):
        ws = weeks[:k]
        R = [byw[w] for w in ws if w in byw and (byw[w].attempts + byw[w].carries > 0)]
        S = [x for x in R if x.attempts >= 15]   # a start-like game: 15+ pass attempts
        sm = lambda L, c: float(sum(getattr(x, c) for x in L))
        R5 = [byw[w] for w in ws if w in byw and byw[w].attempts >= 5]                      # floor: 5+ pass attempts
        R5c = [byw[w] for w in ws if w in byw and (byw[w].attempts >= 5 or byw[w].carries >= 3)]   # or 3+ carries (runners)
        rows.append(dict(base, gp5=len(R5), pts5=float(sum(x.qbp for x in R5)), gp5c=len(R5c), pts5c=float(sum(x.qbp for x in R5c)),
                         k=k, gp=len(R), gs=len(S), att=sm(R, 'attempts'), py=sm(R, 'passing_yards'), ptd=sm(R, 'passing_tds'), it=sm(R, 'passing_interceptions'),
                         car=sm(R, 'carries'), ry=sm(R, 'rushing_yards'), rtd=sm(R, 'rushing_tds'), pts=sm(R, 'qbp'), spts=sm(S, 'qbp'), sry=sm(S, 'rushing_yards'), satt=sm(S, 'attempts'),
                         sack=sm(R, 'sacks_suffered') if 'sacks_suffered' in wk else 0))
D = pd.DataFrame(rows)
D.to_pickle('/home/claude/y2qb/qb_rows.pkl')
print('LAST_DONE', LAST_DONE, 'CUR', CUR, 'rows', len(D), 'QBs', D.gid.nunique())
fin = D.sort_values('k').groupby('gid').tail(1)
H = fin[fin.done]
print('settled QBs', len(H), 'with 2+ games by season end', int((H.gp >= 2).sum()), 'hits 20+', int((H.best >= 20).sum()), 'starter 16+', int((H.best >= 16).sum()))
print(H[H.best >= 20][['n', 'yr', 'pk', 'gp', 'gs', 'best', 'ph']].sort_values('yr').to_string())
