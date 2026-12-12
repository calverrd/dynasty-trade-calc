"""Round 3: (a) more RB ideas, the weak position; (b) is the ladder gain tied to one choice of PPG marks?"""
from lab import *
out = []
H = frame('RB'); H = H.copy()
H['pp'] = H.pdl * H.ppg; H['ppg2'] = H.ppg ** 2; H['ppt'] = H.ppg * H.A; H['recsh'] = (H.rec_pg + .1 * H.ryd_pg + 6 * H.rtd_pg) / H.ppg.clip(lower=1); H['wtf'] = H.wt.astype(float).fillna(H.wt.astype(float).median())
H['lppg'] = np.log1p(H.ppg.clip(lower=0)); H['ruyd'] = H.ruyd_pg; H['car'] = H.car_pg
S = ['pdl', 'ppg', 'A']
T = [('control', S), ('+ weight', S + ['wtf']), ('+ prospect odds x PPG', S + ['pp']), ('+ PPG squared', S + ['ppg2']), ('points per team game instead of PPG', ['pdl', 'ppt', 'A']),
     ('+ receiving share of his points', S + ['recsh']), ('log PPG instead of PPG', ['pdl', 'lppg', 'A']), ('+ carries per game', S + ['car']), ('+ rushing yards per game', S + ['ruyd']),
     ('+ yards per carry', S + ['ypc']), ('+ yards per carry + carries', S + ['ypc', 'car']), ('+ median game', S + ['med']), ('median game instead of PPG', ['pdl', 'med', 'A'])]
out.append('\n== RB: more inputs (pooled weekly fit) =='); res = [score(H, 'RB', odds(H, 'RB', c), n) for n, c in T]
for o in res[:1] + sorted(res[1:], key=lambda o: -o['gain']): out.append('  ' + line(o))
out.append('\n== RB: same ideas inside the ladder fit =='); res = [score(H, 'RB', ladder(H, 'RB', c), 'ladder: ' + n) for n, c in T[:1] + [T[1], T[5], T[9], T[11], T[12]]]
for o in res[:1] + sorted(res[1:], key=lambda o: -o['gain']): out.append('  ' + line(o))
# snap share needs 2013+
H13 = frame('RB', first=2013); out.append('\n== RB 2013-2023 only (snap counts exist) ==')
for n, c in [('control (2013+ refit)', S), ('+ snap share in games played', S + ['snp_played'])]: out.append('  ' + line(score(H13, 'RB', odds(H13, 'RB', c), n)))
H13 = frame('WR', first=2013); out.append('\n== WR 2013-2023 only ==')
for n, c in [('control (2013+ refit)', ['lp', 'U', 'A']), ('+ snap share in games played', ['lp', 'U', 'A', 'snp_played']), ('prospect odds for pick (2013+)', ['pdl', 'U', 'A'])]: out.append('  ' + line(score(H13, 'WR', odds(H13, 'WR', c), n)))
out.append('\n== Ladder with prospect odds: does the gain depend on which PPG marks are stacked? ==')
for pos, cols, sets in [('WR', ['pdl', 'U', 'A'], [[8, 10, 12, 14, 16, 18], [10, 12, 14, 16], [12, 14], [6, 8, 10, 12, 14, 16, 18, 20], [12, 14, 16]]),
                        ('TE', ['pdl', 'U', 'A'], [[6, 8, 10, 12, 14, 16], [8, 10, 12, 14], [10, 12], [4, 6, 8, 10, 12, 14, 16, 18], [10, 12, 14]]),
                        ('RB', ['pdl', 'ppg', 'A'], [[8, 10, 12, 15, 18, 20], [10, 12, 15, 18], [12, 15], [6, 8, 10, 12, 15, 18, 20, 22], [12, 15, 18]])]:
    H = frame(pos)
    for m in sets: out.append('  ' + line(score(H, pos, ladder(H, pos, cols, marks=m), f'{pos} marks {m}')))
print('\n'.join(out)); open('ev3.txt', 'w').write('\n'.join(out))
