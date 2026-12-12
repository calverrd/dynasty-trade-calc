import json, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json'))
HIT = {'WR': 14, 'RB': 15, 'TE': 12}; ST = {'WR': 12, 'RB': 12, 'TE': 10}
w = pd.read_csv('/tmp/y2raw2/stats_2026.csv', usecols=['player_id', 'week', 'season_type', 'receptions', 'fantasy_points_ppr'], low_memory=False); w = w[w.season_type == 'REG']; w['tep'] = w.fantasy_points_ppr + .5 * w.receptions.fillna(0)
g = w.groupby('player_id').agg(g=('week', 'nunique'), ppr=('fantasy_points_ppr', 'mean'), tep=('tep', 'mean'))
print('== 13. 2024 class, Year 3 so far (2026, through Week 12 plus one Week 13 game): the target is Year 2 OR Year 3 ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['yr'] == 2024 and p['now'] is not None]; s = []; on = 0; exp = sum(p['now'] for p in P) / 100
    for p in sorted(P, key=lambda p: -p['now']):
        y3 = g.loc[p['gid']] if p['gid'] in g.index else None
        v3 = None if y3 is None else float(y3.tep if pos == 'TE' else y3.ppr); g3 = 0 if y3 is None else int(y3.g)
        hit2 = (p['y2'] or 0) >= HIT[pos]; pace = v3 is not None and g3 >= 6 and v3 >= HIT[pos]
        on += int(hit2 or pace)
        if p['now'] >= 10 or hit2 or pace: s.append(f"{p['n']} {p['now']:.0f}%: Y2 {p['y2'] if p['y2'] is not None else '<8g'}, Y3 {('%.1f in %dg' % (v3, g3)) if v3 is not None else 'no games'}{' HIT' if hit2 else ' on pace' if pace else ''}")
    print(f'  {pos}: odds add up to {exp:.1f} hits; hit in Year 2 or on pace in Year 3 (6+ games at the mark): {on} of {len(P)}'); [print('      ' + x) for x in s]
print('\n== 14. Where the hit-odds cap bites ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['now'] is not None]; eq = [p for p in P if abs(p['now'] - p['now12']) < 0.051]
    print(f"  {pos}: capped rows {len(eq)}; of those with odds 5%+: {sum(1 for p in eq if p['now'] >= 5)}, 25%+: {sum(1 for p in eq if p['now'] >= 25)}; examples 25%+: {[(p['n'], p['yr'], p['now']) for p in eq if p['now'] >= 25][:8]}")
print('\n== 15. This season\'s rookies (2026), extremes on the page today ==')
for pos in ('WR', 'RB', 'TE'):
    P = [p for p in Y['pos'][pos]['players'] if p['yr'] == 2026 and p['now'] is not None]
    print(f"  {pos}: {len(P)} with odds; highest odds {max(P, key=lambda p: p['now'])['n']} {max(p['now'] for p in P)}%; odds 99.5%+: {[p['n'] for p in P if p['now'] >= 99.5]}; highest projected PPG: {[(p['n'], p['proj'], p['ppg']) for p in sorted(P, key=lambda p: -p['proj'])[:3]]}; thin (2-5 games): {sum(1 for p in P if p.get('thin'))}")
allp = [p for pos in Y['pos'] for p in Y['pos'][pos]['players'] if p['now'] is not None]
print('  any class: odds printed as 100.0:', [(p['n'], p['yr']) for p in allp if p['now'] >= 99.95], '| projections above 25 PPG:', [(p['n'], p['yr'], p['proj']) for p in allp if p['proj'] and p['proj'] > 25])
