import statistics as stt, json, math
from collections import defaultdict
exec(open('fit2.py').read().split("# common baseline")[0])
base = stt.median([x for (p, a), xs in cells.items() if 21 <= a < 24 for x in xs])
cur = json.load(open('age1y_v2.json'))
res = {}
for pos in ('QB','RB','WR','TE'):
    by = defaultdict(list)
    for (p, a), xs in cells.items():
        if p == pos: by[int(a)] += xs
    raw = {a: (stt.median(by[a]) / base, len(by[a])) for a in range(21, 36) if by.get(a)}
    # parametric tail: 1.0 up to a peak age, then constant yearly decay r: value(a) = r^(a - peak); weighted LS on log,
    # cells with n >= 5, choose peak in 23..29 by best weighted fit
    best = None
    for peak in range(23, 30):
        pts = [(a, v, n) for a, (v, n) in raw.items() if a > peak and n >= 5]
        pre = [(a, v, n) for a, (v, n) in raw.items() if a <= peak and n >= 5]
        if len(pts) < 2: continue
        num_ = sum(n * (a - peak) * math.log(max(v, 0.05)) for a, v, n in pts); den = sum(n * (a - peak) ** 2 for a, v, n in pts)
        lr = min(0.0, num_ / den); r = math.exp(lr)
        sse = sum(n * (math.log(max(v, .05)) - lr * (a - peak)) ** 2 for a, v, n in pts) + sum(n * math.log(max(v, .05)) ** 2 for a, v, n in pre if v < 1)
        if best is None or sse < best[0]: best = (sse, peak, r)
    _, peak, r = best
    sm = {a: (1.03 if a == 21 else 1.01 if a == 22 else 1.0) if a <= peak else round(r ** (a - peak), 2) for a in range(21, 36)}
    res[pos] = [sm[a] for a in range(21, 36)]
    print(f'{pos}: peak {peak}, then x{r:.3f} per year')
    print('  age   ' + ' '.join(f'{a:>5}' for a in range(21, 36)))
    print('  n     ' + ' '.join(f'{raw.get(a, (0, 0))[1]:>5}' for a in range(21, 36)))
    print('  raw   ' + ' '.join(f'{raw[a][0]:5.2f}' if a in raw else '    -' for a in range(21, 36)))
    print('  shelf ' + ' '.join(f'{v:5.2f}' for v in cur[pos]))
    print('  smooth' + ' '.join(f'{sm[a]:5.2f}' for a in range(21, 36)))
json.dump(res, open('age2y_smooth.json', 'w'))

print('\n==== blend: raw weighted n/(n+20), smooth curve the rest; flat-or-falling after the peak ====')
def pava(pts):
    bl = [[v, w, [a]] for a, v, w in pts]; i = 0
    while i < len(bl) - 1:
        if bl[i+1][0] > bl[i][0] + 1e-9:
            v = (bl[i][0]*bl[i][1] + bl[i+1][0]*bl[i+1][1]) / (bl[i][1] + bl[i+1][1]); bl[i] = [v, bl[i][1]+bl[i+1][1], bl[i][2]+bl[i+1][2]]; del bl[i+1]; i = max(0, i-1)
        else: i += 1
    return {a: v for v, w, ages in bl for a in ages}
FINAL = {}
for pos in ('QB','RB','WR','TE'):
    by = defaultdict(list)
    for (p, a), xs in cells.items():
        if p == pos: by[int(a)] += xs
    sm = dict(zip(range(21, 36), res[pos]))
    bl = []
    for a in range(23, 36):
        xs = by.get(a, []); n = len(xs); w = n / (n + 20)
        v = (w * stt.median(xs) / base + (1 - w) * sm[a]) if n else sm[a]
        bl.append((a, min(1.0, v), n + 20))
    fit = pava(bl)
    row = [1.03, 1.01] + [round(fit[a], 2) for a in range(23, 36)]
    FINAL[pos] = row
    print(f'{pos:3} ' + ' '.join(f'{v:5.2f}' for v in row))
json.dump(FINAL, open('age2y_final.json', 'w'))
def h(pos, age):
    t = FINAL[pos]; x = max(0, min(14, age - 21.5)); i = min(13, int(x)); f = x - i
    return (t[i] + (t[i+1] - t[i]) * f) * (0.85 ** (age - 35) if age > 35 else 1)
def h_shelf(pos, age):
    t = cur[pos]; x = max(0, min(14, age - 21.5)); i = min(13, int(x)); f = x - i
    return t[i] + (t[i+1] - t[i]) * f
def old(pos, a):
    def m(a):
        if pos == 'QB': return 1.05 if a <= 26 else 1.0 if a <= 31 else .93 if a <= 33 else .85 if a <= 35 else .75
        if pos == 'RB': return 1.08 if a <= 22.5 else 1.0 if a <= 24.5 else .92 if a <= 25.5 else .84 if a <= 26.5 else .74 if a <= 27.5 else .64
        if pos == 'WR': return 1.08 if a <= 23 else 1.03 if a <= 25 else 1.0 if a <= 27.5 else .93 if a <= 28.5 else .86 if a <= 29.5 else .79 if a <= 30.5 else .7
        if pos == 'TE': return 1.08 if a <= 24 else 1.03 if a <= 27 else 1.0 if a <= 29.5 else .92 if a <= 30.5 else .84 if a <= 31.5 else .74
    return m(a) * m(a + 1)
print('\nhelper at exact ages (old / shelf as built / blended):')
for pos, a in (('RB', 29), ('WR', 30), ('TE', 30), ('QB', 33), ('WR', 27), ('WR', 26), ('RB', 26), ('RB', 27), ('QB', 28), ('QB', 30), ('TE', 27)):
    print(f'  {a}yo {pos}: {old(pos, a):.2f} / {h_shelf(pos, a):.2f} / {h(pos, a):.2f}')

print('\n==== final rule: n >= 15 -> blend (raw weight n/(n+20)); n < 15 -> smooth curve; then flat-or-falling ====')
FINAL = {}
for pos in ('QB','RB','WR','TE'):
    by = defaultdict(list)
    for (p, a), xs in cells.items():
        if p == pos: by[int(a)] += xs
    sm = dict(zip(range(21, 36), res[pos])); bl = []
    for a in range(23, 36):
        xs = by.get(a, []); n = len(xs)
        v = (n / (n + 20)) * stt.median(xs) / base + (20 / (n + 20)) * sm[a] if n >= 15 else sm[a]
        bl.append((a, min(1.0, v), max(n, 15) + 20))
    fit = pava(bl); FINAL[pos] = [1.03, 1.01] + [round(fit[a], 2) for a in range(23, 36)]
    print(f'{pos:3} ' + ' '.join(f'{v:5.2f}' for v in FINAL[pos]))
json.dump(FINAL, open('age2y_final.json', 'w'))
print('\nhelper at exact ages (old / shelf as built / final):')
for pos, a in (('RB', 29), ('WR', 30), ('TE', 30), ('QB', 33), ('WR', 26), ('WR', 27), ('WR', 28), ('RB', 26), ('RB', 27), ('QB', 28), ('QB', 30), ('TE', 27), ('TE', 32)):
    print(f'  {a}yo {pos}: {old(pos, a):.2f} / {h_shelf(pos, a):.2f} / {h(pos, a):.2f}')
