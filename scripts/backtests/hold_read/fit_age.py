import statistics as stt, json, math
from collections import defaultdict
exec(open('dp_hist.py').read().split("out = {}\nfor fmt in")[0])   # helpers + KTC curve
cells = defaultdict(list)
for fmt in ('2qb', '1qb'):
    floor = KCURVE[fmt][399]
    for Y in range(2020, 2026):
        a = snap(f'{Y}-11-28', fmt)['P']; b = {r['player']: r.get('_kv') or floor for r in snap(f'{Y+1}-11-28', fmt)['P']}
        if not a or not b: continue
        for r in a:
            v, age = r.get('_kv'), num(r['age'])
            if not v or v < 3000 or not age or r['pos'] not in ('QB','RB','WR','TE'): continue
            if fmt == '1qb' and r['pos'] == 'QB': continue   # 1QB QBs: thin sample; superflex QBs carry the QB curve
            cells[(r['pos'], int(age))].append(b.get(r['player'], floor) / v)
res = {}
for pos in ('QB','RB','WR','TE'):
    base = stt.median([x for a in (21,22,23) for x in cells.get((pos,a), [])])
    row = []
    for age in range(21, 36):
        xs = cells.get((pos, age), [])
        row.append((age, len(xs), stt.median(xs) / base if len(xs) >= 8 else None))
    res[pos] = (base, row)
    print(pos, f'baseline(21-23) {base:.3f}', ' '.join(f'{a}:{m:.2f}(n{n})' if m else f'{a}:-(n{n})' for a, n, m in row))
json.dump({p: [base, row] for p, (base, row) in res.items()}, open('age1y.json', 'w'))
