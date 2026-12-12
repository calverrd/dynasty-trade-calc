"""Year 2 model audit, part 2: undrafted rookies, forward check on the 2024 class, stability, caps, projected PPG, top-band misses."""
import json, sys, numpy as np, pandas as pd, glob, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/mdl'); from ctx import auc, auc_w
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json')); F = pd.read_pickle('F_site.pkl'); R = pd.read_pickle('R_site.pkl')
HIT = {'WR': 14, 'RB': 15, 'TE': 12}; ST = {'WR': 12, 'RB': 12, 'TE': 10}
wk = pd.concat([pd.read_csv(f, usecols=['player_id', 'player_display_name', 'position', 'season', 'week', 'season_type', 'team', 'receptions', 'fantasy_points_ppr'], low_memory=False) for f in sorted(glob.glob('/tmp/y2raw2/stats_20*.csv'))])
wk = wk[wk.season_type == 'REG']; wk['tep'] = wk.fantasy_points_ppr + 0.5 * wk.receptions.fillna(0)
S = wk.groupby(['player_id', 'season']).agg(g=('week', 'nunique'), ppr=('fantasy_points_ppr', 'sum'), tep=('tep', 'sum')).reset_index(); S['ppr'] /= S.g; S['tep'] /= S.g
SS = {(a, b): (g, p, t) for a, b, g, p, t in zip(S.player_id, S.season, S.g, S.ppr, S.tep)}
pl = pd.read_csv('/tmp/nfl/players.csv', low_memory=False)
rc = 'rookie_season' if 'rookie_season' in pl.columns else 'rookie_year'
print('== 5. Undrafted rookies (never scored by this model), classes 2011-2023 ==')
dp = pd.read_csv('/tmp/y2raw2/draft_picks.csv', low_memory=False); drafted = set(dp.gsis_id.dropna())
u = pl[pl.gsis_id.notna() & ~pl.gsis_id.isin(drafted) & pl[rc].between(2011, 2023) & pl.position.isin(['WR', 'RB', 'TE'])]
for pos in ('WR', 'RB', 'TE'):
    res = []; n8 = 0
    for r in u[u.position == pos].itertuples():
        y0 = int(getattr(r, rc)); g = r.gsis_id
        if (g, y0) in SS and SS[(g, y0)][0] >= 2: n8 += 1
        v = [SS[(g, yy)][2 if pos == 'TE' else 1] for yy in (y0 + 1, y0 + 2) if (g, yy) in SS and SS[(g, yy)][0] >= 8]
        if v and max(v) >= HIT[pos]: res.append(f'{r.display_name} {y0} ({max(v):.1f})')
    dh = int((R[(R.pos == pos) & R['last']].hit).sum())
    print(f'  {pos}: {n8} undrafted rookies played 2+ games; {len(res)} then hit in Year 2-3 (drafted hitters in the model: {dh}): {", ".join(res)}')
print('\n== 6. Forward check: the 2024 class (never in any fit). Season-end 2024 odds vs what they did in Year 2 (2025). Year 3 is still being played. ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['yr'] == 2024 and p['now'] is not None]
    y = np.array([int((p['y2'] or 0) >= HIT[pos]) for p in P]); pr = np.array([p['now'] / 100 for p in P]); y12 = np.array([int((p['y2'] or 0) >= ST[pos]) for p in P]); p12 = np.array([p['now12'] / 100 for p in P])
    top = sorted(P, key=lambda p: -p['now'])[:8]
    print(f"  {pos}: {len(P)} rookies; hit in 2025: {y.sum()} (odds add up to {pr.sum():.1f} for Years 2-3 combined), AUC {auc(pr, y):.3f}; starter in 2025: {y12.sum()} (odds add up to {p12.sum():.1f}), AUC {auc(p12, y12):.3f}")
    print('      top 8 by odds: ' + ', '.join(f"{p['n']} {p['now']:.0f}% -> {p['y2'] if p['y2'] is not None else 'under 8 g'}" for p in top))
    miss = [f"{p['n']} {p['now']:.0f}% -> {p['y2']}" for p in P if (p['y2'] or 0) >= HIT[pos] and p['now'] < 25]
    print('      hit in 2025 with odds under 25%:', miss or 'none')
print('\n== 7. Week-to-week stability (held-out classes) ==')
for pos in ('WR', 'RB', 'TE'):
    jumps = []; big = []
    for p in Y['pos'][pos]['players']:
        if not p['settled']: continue
        v = [x for x in p['v'] if x is not None]
        for a, b in zip(v, v[1:]):
            jumps.append(abs(b - a))
            if abs(b - a) >= 25: big.append((p['n'], p['yr'], a, b))
    j = np.array(jumps)
    print(f'  {pos}: median weekly move {np.median(j):.1f} pts, 90th pct {np.percentile(j, 90):.1f}, max {j.max():.1f}; moves of 25+ pts in one game: {len(big)} of {len(j)} {big[:4]}')
print('\n== 8. Hit odds capped at starter odds (a hit season is a starter season) ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['now'] is not None]
    eq = [p for p in P if abs(p['now'] - p['now12']) < 0.051]
    print(f'  {pos}: {len(eq)} of {len(P)} players show hit odds = starter odds (cap active on the last line); current class: {sum(1 for p in eq if p["yr"] == 2026)}')
print('\n== 9. Projected PPG (median best Year 2-3 season; 0 if never 8 games), held out, season end ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['settled'] and p['fin'] and p['gp'] > 5]
    pr = np.array([p['proj'] for p in P]); b = np.array([p['best'] for p in P])
    print(f'  {pos}: n {len(P)}; mean abs miss {np.mean(np.abs(pr - b)):.2f}; actual above the projection {100 * np.mean(b > pr):.0f}% (a median should be ~50%); projection 0-1 PPG for {int((pr < 1).sum())} players, of whom {int(((pr < 1) & (b >= ST[pos])).sum())} reached starter level')
    hi = [(p['n'], p['yr'], p['proj'], p['best']) for p in sorted(P, key=lambda p: -p['proj'])[:5]]; print('      highest projections:', hi)
print('\n== 10. Season-end odds of 75%+ and what happened (held out) ==')
for pos in ('WR', 'RB', 'TE'):
    E = R[(R.pos == pos) & R['last'] & (R.p >= .75)].sort_values('p', ascending=False)
    print(f'  {pos}: ' + ', '.join(f"{r.n} {r.yr} {100*r.p:.0f}% -> {r.best:.1f}{'' if r.hit else ' MISS'}" for r in E.itertuples()))
print('\n== 11. Availability input before snap counts (2011-12): a game only counts as played with a target or carry ==')
for pos in ('WR', 'RB'):
    E = F[(F.pos == pos) & F.scored & F.fin]
    for era, m in [('2011-2012', E.yr <= 2012), ('2013-2023', (E.yr >= 2013) & (E.yr <= 2023))]:
        b = E[m]; print(f'  {pos} {era}: n {len(b)}, mean share of games played {b.A.mean():.3f}, rookies under 50%: {100 * (b.A < .5).mean():.0f}%')
print('\n== 12. Rookies who changed teams mid-season (weeks are read from the team he played for most) ==')
tm = wk.groupby(['player_id', 'season']).team.nunique()
for pos in ('WR', 'RB', 'TE'):
    ids = F[(F.pos == pos) & F.scored].drop_duplicates('gid')
    n = sum(1 for r in ids.itertuples() if tm.get((r.gid, r.yr), 1) > 1)
    print(f'  {pos}: {n} of {len(ids)} scored rookies played for 2+ teams as rookies')
