import statistics as stt, json, math
from collections import defaultdict
exec(open('dp_hist.py').read().split("out = {}\nfor fmt in")[0])
exec(open('shape.py').read().split("OUT = {}")[0].split("exec(open('fit_age.py')")[0] + "\n" + open('shape.py').read().split("def pava")[1].join(["def pava",""]) if False else "")
def pava(pts):
    bl = [[v, w, [a]] for a, v, w in pts]; i = 0
    while i < len(bl) - 1:
        if bl[i+1][0] > bl[i][0] + 1e-9:
            v = (bl[i][0]*bl[i][1] + bl[i+1][0]*bl[i+1][1]) / (bl[i][1] + bl[i+1][1]); bl[i] = [v, bl[i][1]+bl[i+1][1], bl[i][2]+bl[i+1][2]]; del bl[i+1]; i = max(0, i-1)
        else: i += 1
    return {a: v for v, w, ages in bl for a in ages}
cells = defaultdict(list)
for fmt in ('2qb', '1qb'):
    floor = KCURVE[fmt][399]
    for Y in range(2020, 2025):
        a = snap(f'{Y}-11-28', fmt)['P']; b = {r['player']: r.get('_kv') or floor for r in snap(f'{Y+2}-11-28', fmt)['P']}
        for r in a:
            v, age = r.get('_kv'), num(r['age'])
            if not v or v < 3000 or not age or r['pos'] not in ('QB','RB','WR','TE'): continue
            if fmt == '1qb' and r['pos'] == 'QB': continue
            cells[(r['pos'], age)].append(b.get(r['player'], floor) / v)
# common baseline: all positions, ages 21-23.99
base = stt.median([x for (p, a), xs in cells.items() if 21 <= a < 24 for x in xs])
print(f'common 2-yr baseline (all positions, 21-23): {base:.3f}')
OUT = {}
for pos in ('QB','RB','WR','TE'):
    by = defaultdict(list)
    for (p, a), xs in cells.items():
        if p == pos: by[int(a)] += xs
    pts = [(a, stt.median(by[a]) / base, len(by[a])) for a in range(21, 36) if by.get(a)]
    tail = [p for p in pts if p[2] < 8 and p[0] > 28]
    if tail:
        first = tail[0][0]; allx = [x for a in range(first, 36) for x in by.get(a, [])]
        pts = [p for p in pts if p[0] < first] + [(first, stt.median(allx) / base, len(allx))]
    fit = pava([p for p in pts if p[0] >= 23])
    two = {a: min(1.0, fit[a]) for a in fit}
    last = max(two)
    for a in range(last + 1, 37): two[a] = two[last]
    two[21], two[22] = 1.03, 1.01
    two[23] = min(1.0, two.get(23, 1.0))
    # 1-year table whose product m(a) m(a+1) reproduces the 2-year value at age a: m(a) = sqrt(two[a]) as a start, then
    # solve sequentially from 23 so m(a+1) = two[a] / m(a), keeping it flat-or-falling
    m = {21: 1.02, 22: 1.01, 23: 1.00}
    for a in range(23, 35):
        nxt = two[a] / m[a]
        m[a + 1] = min(m[a], max(0.5, nxt))
    OUT[pos] = [round(two[a], 2) for a in range(21, 36)]
    print(pos, '2yr target', ' '.join(f'{a}:{two[a]:.2f}' for a in range(23, 34)), '\n    1yr', ' '.join(f'{a}:{m[a]:.2f}' for a in range(21, 36)),
          '\n    check m(a)m(a+1)', ' '.join(f'{a}:{m[a]*m[a+1]:.2f}' for a in range(23, 33)))
json.dump(OUT, open('age1y_v2.json', 'w'))
