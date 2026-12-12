"""Year 2 model audit, part 1: targets, coverage, held-out accuracy, calibration, forward check. Read-only."""
import json, sys, numpy as np, pandas as pd, glob, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/mdl'); from ctx import auc, auc_w
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json')); F = pd.read_pickle('F_site.pkl')
HIT = {'WR': 14, 'RB': 15, 'TE': 12}; ST = {'WR': 12, 'RB': 12, 'TE': 10}
# ---- 1. targets, recomputed on my own from the weekly files ----
wk = pd.concat([pd.read_csv(f, usecols=['player_id', 'player_display_name', 'position', 'season', 'week', 'season_type', 'team', 'receptions', 'fantasy_points_ppr'], low_memory=False) for f in sorted(glob.glob('/tmp/y2raw2/stats_20*.csv'))])
wk = wk[wk.season_type == 'REG']; wk['tep'] = wk.fantasy_points_ppr + 0.5 * wk.receptions.fillna(0)
S = wk.groupby(['player_id', 'season']).agg(g=('week', 'nunique'), ppr=('fantasy_points_ppr', 'sum'), tep=('tep', 'sum')).reset_index()
S['ppr'] /= S.g; S['tep'] /= S.g; SS = {(a, b): (g, p, t) for a, b, g, p, t in zip(S.player_id, S.season, S.g, S.ppr, S.tep)}
print('== 1. Targets (best Year 2-3 PPG, 8+ games) recomputed from the weekly files ==')
for pos in ('WR', 'RB', 'TE'):
    bad = n = edge = 0; ex = []
    for p in Y['pos'][pos]['players']:
        if not p['settled']: continue
        n += 1; v = []
        for yy in (p['yr'] + 1, p['yr'] + 2):
            s = SS.get((p['gid'], yy))
            if s and s[0] >= 8: v.append(s[2] if pos == 'TE' else s[1])
        best = round(max(v or [0]), 1)
        if abs(best - p['best']) > 0.051: bad += 1; ex.append((p['n'], p['yr'], p['best'], best))
        if abs(max(v or [0]) - HIT[pos]) < 0.25: edge += 1
    print(f'  {pos}: {n} settled players, best-season mismatches {bad} {ex[:3]}; within 0.25 PPG of the {HIT[pos]}+ mark: {edge}')
# ---- 2. coverage ----
print('\n== 2. Who gets odds ==')
dp = pd.read_csv('/tmp/y2raw2/draft_picks.csv', low_memory=False); dp = dp[(dp.season >= 2011) & dp.position.isin(['WR', 'RB', 'TE'])]
for pos in ('WR', 'RB', 'TE'):
    d = dp[dp.position == pos]; infile = {p['gid'] for p in Y['pos'][pos]['players']}
    first = 2013 if pos == 'TE' else 2011
    d = d[d.season >= first]
    nog = d[d.gsis_id.isna()]; d2 = d[d.gsis_id.notna()]
    out = d2[~d2.gsis_id.isin(infile)]
    Fp = F[F.pos == pos].drop_duplicates('gid').set_index('gid')
    nopd = out[out.gsis_id.map(lambda g: g in Fp.index and pd.isna(Fp.loc[g, 'pd']))]
    def bestof(g, y):
        v = [SS[(g, yy)][2 if pos == 'TE' else 1] for yy in (y + 1, y + 2) if (g, yy) in SS and SS[(g, yy)][0] >= 8]; return max(v or [0])
    miss_hit = [(r.pfr_player_name, int(r.season), int(r.pick), round(bestof(r.gsis_id, int(r.season)), 1)) for r in out.itertuples() if int(r.season) <= 2023 and bestof(r.gsis_id, int(r.season)) >= HIT[pos]]
    nopd_names = [(r.pfr_player_name, int(r.season), int(r.pick)) for r in nopd.itertuples()]
    print(f'  {pos}: drafted {first}-2026: {len(d)}; no nflverse id (never played): {len(nog)}; in the file: {len(infile)}; drafted with an id but not in the file: {len(out)}')
    print(f'      of those, no prospect-model odds (dropped even though WR / TE fits do not use them): {len(nopd)} {nopd_names[:8]}')
    print(f'      left out (under 2 games or under 4 team games as a rookie, or no odds) and then HIT in Year 2-3: {miss_hit}')
# undrafted
print('  Undrafted players are never scored. Undrafted rookies 2011-2023 who then hit in Year 2-3:')
drafted = set(dp.gsis_id.dropna()); first_season = wk.groupby('player_id').season.min()
for pos in ('WR', 'RB', 'TE'):
    cand = wk[(wk.position == pos) & ~wk.player_id.isin(drafted)].drop_duplicates('player_id')
    res = []
    for r in cand.itertuples():
        y0 = int(first_season[r.player_id])
        if not 2011 <= y0 <= 2023: continue
        v = [SS[(r.player_id, yy)][2 if pos == 'TE' else 1] for yy in (y0 + 1, y0 + 2) if (r.player_id, yy) in SS and SS[(r.player_id, yy)][0] >= 8]
        if v and max(v) >= HIT[pos]: res.append(f'{r.player_display_name} {y0} ({max(v):.1f})')
    print(f'      {pos}: {len(res)}: {", ".join(res[:14])}')
# ---- 3. held-out accuracy ----
print('\n== 3. Held-out accuracy (classes 2011-2023; each class scored by a fit that never saw it) ==')
ll = lambda y, p: float(-np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1))))
rows = []
for pos in ('WR', 'RB', 'TE'):
    for p in Y['pos'][pos]['players']:
        if not p['settled'] or p['now'] is None: continue
        f = F[(F.gid == p['gid'])].sort_values('k')
        for k in range(4, 18):
            v = p['v'][k - 4]
            if v is None: continue
            fr = f[f.k == k].iloc[0]
            rows.append(dict(pos=pos, gid=p['gid'], n=p['n'], yr=p['yr'], k=k, p=v / 100, best=p['best'], pd=p['pd'], pk=p['pk'], ppg=fr.ppg, gp=fr.gp, last=k == p['k'], fin=p['fin'], thin=p.get('thin', False)))
R = pd.DataFrame(rows); R['best'] = R.gid.map(F.drop_duplicates('gid').set_index('gid').best)   # unrounded, as the site's fit uses (the file rounds to 0.1: Freiermuth 11.96 prints as 12.0)
R['hit'] = [int(b >= HIT[p]) for b, p in zip(R.best, R.pos)]; R.to_pickle('R_site.pkl')
for pos in ('WR', 'RB', 'TE'):
    print(f'  {pos} (hit = {HIT[pos]}+):')
    for lab, E in [('game 4', R[(R.pos == pos) & (R.k == 4)]), ('game 8', R[(R.pos == pos) & (R.k == 8)]), ('game 12', R[(R.pos == pos) & (R.k == 12)]), ('season end', R[(R.pos == pos) & R['last']])]:
        y, p, c = E.hit.values, E.p.values, E.yr.values
        base = y.mean()
        print(f'    {lab:10s} n {len(E):3d} hits {y.sum():2d} | within-class AUC: model {auc_w(p, y, c):.3f}, pre-draft odds alone {auc_w(E.pd.values, y, c):.3f}, rookie PPG alone {auc_w(E.ppg.values, y, c):.3f}, draft pick alone {auc_w(-E.pk.values, y, c):.3f}'
              f' | log loss {ll(y, p):.3f} (base rate {ll(y, np.full(len(y), base)):.3f}) | Brier {np.mean((p - y) ** 2):.4f} | odds add up to {p.sum():.1f} hits vs {y.sum()} actual')
# ---- 4. calibration ----
print('\n== 4. Calibration at season end (held out). Band = the odds shown; actual = share who hit ==')
for pos in ('WR', 'RB', 'TE'):
    E = R[(R.pos == pos) & R['last']]; s = []
    for lo, hi in [(0, 5), (5, 10), (10, 25), (25, 50), (50, 75), (75, 101)]:
        b = E[(E.p * 100 >= lo) & (E.p * 100 < hi)]
        if len(b): s.append(f'{lo}-{min(hi, 100)}%: {b.hit.sum()}/{len(b)} = {100 * b.hit.mean():.0f}% (avg odds {100 * b.p.mean():.0f}%)')
    print(f'  {pos}: ' + ' | '.join(s))
    E2 = E[E.fin & (E.gp > 5)]
    print('     site tiers (season end, 6+ games): ' + ' | '.join(f"{t} {lo}-{min(hi,100)}%: {b.hit.sum()}/{len(b)} = {100*b.hit.mean():.0f}%" for t, lo, hi in [('A', 50, 101), ('B', 25, 50), ('C', 10, 25), ('D', 0, 10)] for b in [E2[(E2.p * 100 >= lo) & (E2.p * 100 < hi)]] if len(b)))
    for era, m in [('2011-2017', E.yr <= 2017), ('2018-2023', E.yr >= 2018)]:
        b = E[m]; print(f'     {era}: n {len(b)}, hits {b.hit.sum()}, odds add up to {b.p.sum():.1f}, within-class AUC {auc_w(b.p.values, b.hit.values, b.yr.values):.3f}')
R.to_pickle('R_site.pkl')
