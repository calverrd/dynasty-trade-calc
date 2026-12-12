"""Round 1: input candidates, pooled weekly fit, one change at a time. Control = the site's own inputs refit here
(must match the site's published odds: gain 0)."""
from lab import *
SETS = {
 'WR': [('control: site inputs refit', ['lp', 'U', 'A']), ('prospect odds instead of pick', ['pdl', 'U', 'A']), ('+ prospect odds', ['lp', 'pdl', 'U', 'A']),
        ('+ PPG', ['lp', 'U', 'A', 'ppg']), ('+ last-4-games usage', ['lp', 'U', 'A', 'last4_U']), ('+ best 4-game stretch', ['lp', 'U', 'A', 'best4']),
        ('+ target share, air-yard share', ['lp', 'U', 'A', 'tsh', 'aysh']), ('+ yards per target', ['lp', 'U', 'A', 'ypt']), ('+ age', ['lp', 'U', 'A', 'age']),
        ('+ second half minus first half', ['lp', 'U', 'A', 'trend']), ('+ top-3 games', ['lp', 'U', 'A', 'top3']), ('+ share of games at 15+', ['lp', 'U', 'A', 'g15']),
        ('+ team pass attempts', ['lp', 'U', 'A', 'tm_att_pg']), ('+ first downs per game', ['lp', 'U', 'A', 'fd_pg']),
        ('prospect odds + usage + PPG + age', ['pdl', 'U', 'A', 'ppg', 'age'])],
 'RB': [('control: site inputs refit', ['pdl', 'ppg', 'A']), ('+ weighted opportunities (carries + 2 x targets)', ['pdl', 'ppg', 'A', 'wopp_pg']), ('+ targets per game', ['pdl', 'ppg', 'A', 'tgt_pg']),
        ('+ rush share', ['pdl', 'ppg', 'A', 'rsh']), ('+ touches per game', ['pdl', 'ppg', 'A', 'touch_pg']), ('+ last-4-games PPG', ['pdl', 'ppg', 'A', 'last4_ppg']),
        ('+ best 4-game stretch', ['pdl', 'ppg', 'A', 'best4']), ('+ age', ['pdl', 'ppg', 'A', 'age']), ('+ pick', ['pdl', 'ppg', 'A', 'lp']),
        ('+ second half minus first half', ['pdl', 'ppg', 'A', 'trend']), ('+ TDs per game', ['pdl', 'ppg', 'A', 'td_pg']), ('+ yards per carry', ['pdl', 'ppg', 'A', 'ypc']),
        ('+ first downs per game', ['pdl', 'ppg', 'A', 'fd_pg']), ('+ 12+ prospect odds', ['pdl', 'ppg', 'A', 'pd2l']), ('opportunities instead of PPG', ['pdl', 'wopp_pg', 'A']),
        ('+ share of games at 15+', ['pdl', 'ppg', 'A', 'g15']), ('+ top-3 games', ['pdl', 'ppg', 'A', 'top3']), ('+ team plays', ['pdl', 'ppg', 'A', 'tm_plays_pg']),
        ('prospect odds + PPG + opportunities + targets + age', ['pdl', 'ppg', 'A', 'wopp_pg', 'tgt_pg', 'age'])],
 'TE': [('control: site inputs refit', ['lp', 'U', 'A']), ('prospect odds instead of pick', ['pdl', 'U', 'A']), ('+ prospect odds', ['lp', 'pdl', 'U', 'A']),
        ('+ PPG', ['lp', 'U', 'A', 'ppg']), ('+ targets per game', ['lp', 'U', 'A', 'tgt_pg']), ('+ receiving yards per game', ['lp', 'U', 'A', 'ryd_pg']),
        ('+ last-4-games PPG', ['lp', 'U', 'A', 'last4_ppg']), ('+ best 4-game stretch', ['lp', 'U', 'A', 'best4']), ('+ age', ['lp', 'U', 'A', 'age']),
        ('+ 17+ prospect odds', ['lp', 'U', 'A', 'pd2l']), ('+ target share', ['lp', 'U', 'A', 'tsh']), ('+ yards per target', ['lp', 'U', 'A', 'ypt']),
        ('prospect odds + usage + PPG', ['pdl', 'U', 'A', 'ppg']), ('prospect odds + 17+ odds + usage', ['pdl', 'pd2l', 'U', 'A'])]}
out = []
for pos in ('WR', 'RB', 'TE'):
    H = frame(pos); E = rows_at(H, pos, 'end')
    out.append(f"\n== {pos}: {E.gid.nunique()} rookies, {int(E.hit.sum())} hits (best Year 2-3 season {HIT[pos]}+), classes {H.yr.min()}-{H.yr.max()}. Gains are within-class AUC points vs the site's published odds ==")
    res = []
    for name, cols in SETS[pos]:
        o = score(H, pos, odds(H, pos, cols), name); res.append(o)
        if name.startswith('control'): out.append(f"   site at season end: within-class AUC {o['base_end']:.3f}")
    for o in res[:1] + sorted(res[1:], key=lambda o: -o['gain']): out.append('  ' + line(o))
print('\n'.join(out)); open('ev1.txt', 'w').write('\n'.join(out))
