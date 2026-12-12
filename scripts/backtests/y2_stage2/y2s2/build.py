"""Year 2 model, stage 2 (offline rework, Dec 6): panel of every player in the site's Year 2 file through his Year 2 and Year 3.
One row per player x season (2 = Year 2, 3 = Year 3) x checkpoint (after his team's 4th, 8th, 12th and last game).
Team-game denominators from the NFL schedule (16-game seasons count 16). Marks: WR 14, RB 15 PPR; TE 12 at 1.5 TEP. A season
counts with 8+ games. Writes panel.pkl."""
import json, numpy as np, pandas as pd
HIT = {'WR': 14, 'RB': 15, 'TE': 12}
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json'))
G = pd.read_csv('/tmp/nfl/games.csv', low_memory=False); G = G[(G.game_type == 'REG') & G.result.notna()]
TMF = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}; tk = lambda t: TMF.get(t, t)
TW = {}
for r in G.itertuples():
    for t in (r.home_team, r.away_team): TW.setdefault((r.season, tk(t)), []).append(r.week)
TW = {k: sorted(v) for k, v in TW.items()}
SEASON_DONE = {s: G[G.season == s].week.max() >= 17 for s in G.season.unique()}
W = {}
for s in range(2011, 2027):
    d = pd.read_csv(f'/tmp/nfl/stats_player_week_{s}.csv', low_memory=False, usecols=['player_id', 'season', 'week', 'season_type', 'team', 'receptions', 'fantasy_points_ppr'])
    d = d[d.season_type == 'REG']; d['tep'] = d.fantasy_points_ppr + .5 * d.receptions.fillna(0); d['team'] = d.team.map(tk)
    for gid, x in d.groupby('player_id'): W[(gid, s)] = x.sort_values('week')
lg = lambda p: float(np.log(np.clip(p, .005, .995) / (1 - np.clip(p, .005, .995))))
rows = []
for pos in ('WR', 'RB', 'TE'):
    col = 'tep' if pos == 'TE' else 'fantasy_points_ppr'
    for p in Y['pos'][pos]['players']:
        if p['now'] is None: continue
        team = None; prev_ppg = p['ppg'] or 0.0; hit_prev = 0
        d0 = W.get((p['gid'], p['yr']));  team = d0.team.iloc[-1] if d0 is not None and len(d0) else None
        for si, season in ((2, p['yr'] + 1), (3, p['yr'] + 2)):
            if season > 2026: break
            d = W.get((p['gid'], season)); has = d is not None and len(d) > 0
            if has: team = d.team.mode().iloc[0]
            weeks = TW.get((season, team), []) if team else []
            if not weeks: weeks = sorted(G[G.season == season].week.unique())[:16 if season <= 2020 else 17]
            total = 16 if season <= 2020 else 17; done = bool(SEASON_DONE.get(season, False))
            fin_g = len(d) if has else 0; fin_ppg = float(d[col].mean()) if has else 0.0
            hit_s = int(done and fin_g >= 8 and fin_ppg >= HIT[pos])
            for k in (4, 8, 12, total):
                if k > len(weeks): continue          # the season has not reached this checkpoint yet
                wk = weeks[k - 1]; x = d[d.week <= wk] if has else None
                g = len(x) if x is not None else 0; pts = float(x[col].sum()) if g else 0.0
                rows.append(dict(pos=pos, gid=p['gid'], n=p['n'], yr=p['yr'], si=si, season=season, k=k, total=total, end=int(k == total), done=done,
                                 p0=p['now'] / 100, l0=lg(p['now'] / 100), rook_ppg=p['ppg'] or 0.0, prev_ppg=prev_ppg, hit_prev=hit_prev,
                                 g=g, pts=pts, ppg=pts / g if g else 0.0, fin_g=fin_g, fin_ppg=fin_ppg, hit_s=hit_s, mark=HIT[pos]))
            # latest state for a season in progress (live read)
            if not done and weeks:
                k = len(weeks); wk = weeks[-1]; x = d[d.week <= wk] if has else None; g = len(x) if x is not None else 0; pts = float(x[col].sum()) if g else 0.0
                rows.append(dict(pos=pos, gid=p['gid'], n=p['n'], yr=p['yr'], si=si, season=season, k=k, total=total, end=0, done=False, live=1, p0=p['now'] / 100, l0=lg(p['now'] / 100),
                                 rook_ppg=p['ppg'] or 0.0, prev_ppg=prev_ppg, hit_prev=hit_prev, g=g, pts=pts, ppg=pts / g if g else 0.0, fin_g=fin_g, fin_ppg=fin_ppg, hit_s=0, mark=HIT[pos]))
            prev_ppg = fin_ppg if fin_g >= 4 else prev_ppg; hit_prev = hit_s
T = pd.DataFrame(rows); T['live'] = T.get('live', 0).fillna(0).astype(int)
h2 = T[(T.si == 2) & (T.end == 1)].set_index('gid').hit_s; h3 = T[(T.si == 3) & (T.end == 1)].set_index('gid').hit_s
T['hit2'] = T.gid.map(h2); T['hit3'] = T.gid.map(h3)
y2 = T[(T.si == 2) & (T.end == 1)].set_index('gid'); T['y2ppg'] = T.gid.map(y2.fin_ppg); T['y2sh'] = T.gid.map(y2.fin_g / y2.total)
T.to_pickle('panel.pkl')
S = T[(T.si == 2) & (T.end == 1) & (T.yr <= 2023)]
print('players with a finished Year 2 and Year 3 (classes <= 2023):', S.groupby('pos').gid.nunique().to_dict())
print('hit in Year 2:', S.groupby('pos').hit2.sum().to_dict(), '| hit in Year 3 among those who missed Year 2:', S[S.hit2 == 0].groupby('pos').hit3.sum().to_dict())
print('rows', len(T), '| live rows', int(T.live.sum()), T[T.live == 1].groupby(['pos', 'si']).size().to_dict())
