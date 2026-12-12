import json, statistics as stt
exec(open('fit_age.py').read().split("res = {}")[0])
def pava(pts):   # [(age, value, weight)] -> non-increasing
    bl = [[v, w, [a]] for a, v, w in pts]
    i = 0
    while i < len(bl) - 1:
        if bl[i+1][0] > bl[i][0] + 1e-9:
            v = (bl[i][0]*bl[i][1] + bl[i+1][0]*bl[i+1][1]) / (bl[i][1] + bl[i+1][1])
            bl[i] = [v, bl[i][1] + bl[i+1][1], bl[i][2] + bl[i+1][2]]; del bl[i+1]; i = max(0, i-1)
        else: i += 1
    return {a: v for v, w, ages in bl for a in ages}
OUT = {}
for pos in ('QB','RB','WR','TE'):
    base = stt.median([x for a in (21,22,23) for x in cells.get((pos,a), [])])
    young = {a: min(1.04, max(1.00, stt.median(cells[(pos,a)]) / base)) if len(cells.get((pos,a),[])) >= 8 else 1.02 for a in (21,22,23)}
    pts = []
    for a in range(24, 36):
        xs = cells.get((pos, a), [])
        if xs: pts.append((a, stt.median(xs) / base, len(xs)))
    # pool the sparse tail (n<8) into one point at the first sparse age so it can't swing the fit
    tail = [p for p in pts if p[2] < 8 and p[0] > 28]
    if tail:
        first = tail[0][0]; allx = [x for a in range(first, 36) for x in cells.get((pos, a), [])]
        pts = [p for p in pts if p[0] < first] + [(first, stt.median(allx) / base, len(allx))]
    fit = pava(pts)
    last = max(fit); tbl = {**young, **{a: round(min(1.0, fit[a]) if a >= 24 else fit[a], 2) for a in fit}}
    for a in range(last + 1, 36): tbl[a] = tbl[last]
    OUT[pos] = tbl
    print(pos, ' '.join(f'{a}:{tbl[a]:.2f}' for a in range(21, 36)))
json.dump(OUT, open('age1y_fit.json', 'w'))
