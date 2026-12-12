"""Track 5 read-only: DynastyProcess history (2019-2026) of future-pick values and of what rookies became.
ECR ranks -> values via each snapshot's own player curve (log value vs ECR, fitted on that day's players)."""
import subprocess, io, csv, math, json, bisect, statistics as stt
from collections import defaultdict
DP = '/home/claude/dpdata'
def log(f):
    out = []
    for ln in open(f'/home/claude/t5/log-{f}.txt'):
        h, d = ln.split(); out.append((d, h))
    return sorted(out)
LP, LK = log('values-players.csv'), log('values-picks.csv')
def at(L, date):
    i = bisect.bisect_right([d for d, h in L], date) - 1
    return L[max(i, 0)]
CACHE = {}
def rows(h, f):
    k = (h, f)
    if k not in CACHE:
        txt = subprocess.run(['git', '-C', DP, 'show', f'{h}:files/{f}'], capture_output=True, text=True).stdout
        CACHE[k] = list(csv.DictReader(io.StringIO(txt)))
    return CACHE[k]
def num(x):
    try: return float(x)
    except: return None
def curve(prow, fmt):
    """piecewise-linear interpolation of log(value) over ECR from that day's players"""
    pts = sorted((num(r[f'ecr_{fmt}']), num(r[f'value_{fmt}'])) for r in prow if num(r[f'ecr_{fmt}']) and num(r[f'value_{fmt}']))
    xs = [p[0] for p in pts]; ys = [math.log(max(1, p[1])) for p in pts]
    def f(e):
        if e is None: return None
        i = bisect.bisect_left(xs, e)
        if i <= 0: return math.exp(ys[0])
        if i >= len(xs): return math.exp(ys[-1])
        t = (e - xs[i-1]) / (xs[i] - xs[i-1] or 1); return math.exp(ys[i-1] + t * (ys[i] - ys[i-1]))
    return f
def snap(date, fmt):
    dp, hp = at(LP, date); dk, hk = at(LK, date)
    P = rows(hp, 'values-players.csv'); K = rows(hk, 'values-picks.csv')
    if not P or f'value_{fmt}' not in P[0] or not K or f'ecr_{fmt}' not in K[0]: return dict(date=dp, P=[], picks={}, v=lambda e: None)
    f = curve(P, fmt)
    picks = {r['player']: kv(fmt, num(r[f'ecr_{fmt}'])) for r in K}
    for r in P: r['_kv'] = kv(fmt, num(r[f'ecr_{fmt}']))
    return dict(date=dp, P=P, picks=picks, v=f)

KT = json.load(open('/home/claude/t5/ktc.json')); KT = KT if isinstance(KT, list) else KT['players']
KCURVE = {f: sorted([(x.get('superflexValues' if f == '2qb' else 'oneQBValues') or {}).get('value', 0) for x in KT if x.get('position') not in ('RDP', 'PICK')], reverse=True) for f in ('2qb', '1qb')}
def kv(fmt, ecr):
    if ecr is None: return None
    c = KCURVE[fmt]; i = max(0.0, ecr - 1); lo = int(i)
    if lo >= len(c) - 1: return c[-1]
    return c[lo] + (c[lo + 1] - c[lo]) * (i - lo)
out = {}
for fmt in ('2qb', '1qb'):
    print(f'\n===== {fmt.upper()} =====')
    # (a) same-day year-over-year discount, late November each year
    print('Same-day discounts (late Nov): next-draft 1st Mid vs 2-out 1st vs 3-out 1st (generic "YYYY 1st")')
    disc = defaultdict(list)
    for Y in range(2020, 2027):
        s = snap(f'{Y}-11-28', fmt); pk = s['picks']
        n1 = pk.get(f'{Y+1} Mid 1st') or pk.get(f'{Y+1} 1st'); n1g = pk.get(f'{Y+1} 1st') or n1
        n2 = pk.get(f'{Y+2} 1st'); n3 = pk.get(f'{Y+3} 1st')
        n1_2 = pk.get(f'{Y+1} Mid 2nd') or pk.get(f'{Y+1} 2nd'); n2_2 = pk.get(f'{Y+2} 2nd')
        line = f'  {s["date"]}: {Y+1} Mid 1st {n1 or 0:6.0f} | {Y+2} 1st {n2 or 0:6.0f}' + (f' ({n2/n1g:.2f}x next 1st)' if n2 and n1g else '') + \
               (f' | {Y+3} 1st {n3:6.0f} ({n3/n2:.2f}x)' if n3 and n2 else '') + (f' | 2nds: {Y+2}/{Y+1} {n2_2/n1_2:.2f}x' if n2_2 and n1_2 else '')
        print(line)
        if n2 and n1g: disc['2out/next'].append(n2 / n1g)
        if n3 and n2: disc['3out/2out'].append(n3 / n2)
    for k, v in disc.items(): print(f'  avg {k}: {stt.mean(v):.2f} (n={len(v)}, range {min(v):.2f}-{max(v):.2f})')
    # (b) a pick 3 drafts out, 2 years later (when it is the next-draft pick): appreciation
    print('Pick 3 drafts out in late Nov Y (e.g. Nov 2022 -> "2025 1st") vs the same pick 2 years later (Nov Y+2, next-draft Mid 1st)')
    app = []
    for Y in range(2020, 2025):
        a = snap(f'{Y}-11-28', fmt)['picks'].get(f'{Y+3} 1st'); b = snap(f'{Y+2}-11-28', fmt)['picks']
        bb = b.get(f'{Y+3} Mid 1st') or b.get(f'{Y+3} 1st')
        if a and bb: app.append(bb / a); print(f'  {Y+3} 1st: {a:6.0f} -> {bb:6.0f} ({bb/a:.2f}x)')
    if app: print(f'  avg {stt.mean(app):.2f}x')
    # (c) pick -> player: rookies of class C ranked 1-4 / 5-8 / 9-12 by value just before rookie drafts (May 20, C)
    print('What a 1st became: value of rookie-pick tiers (rank in class by value in late May), vs the pick earlier')
    traj = defaultdict(list)
    for C in range(2021, 2026):
        may = snap(f'{C}-05-20', fmt)
        rk = []
        for dd in (f'{C}-05-20', f'{C}-06-15', f'{C}-07-15'):
            may = snap(dd, fmt)
            rk = sorted([r for r in may['P'] if r.get('draft_year') == str(C) and r.get('_kv')], key=lambda r: -r['_kv'])
            if len(rk) >= 12: break
        if len(rk) < 12: print(f'  class {C}: only {len(rk)} rookies valued on {may["date"]}'); continue
        tiers = {'Early': rk[0:4], 'Mid': rk[4:8], 'Late': rk[8:12]}
        for tier, grp in tiers.items():
            names = {r['player'] for r in grp}
            def val_at(date):
                s = snap(date, fmt); m = {r['player']: r.get('_kv') for r in s['P']}
                vs = [m.get(n) or KCURVE[fmt][min(len(KCURVE[fmt]) - 1, 399)] for n in names]; return stt.mean(vs) if (m and vs) else None
            p2 = snap(f'{C-2}-11-28', fmt)['picks'].get(f'{C} 1st')            # 2 drafts out (generic 1st)
            p1s = snap(f'{C-1}-11-28', fmt)['picks']; p1 = p1s.get(f'{C} {tier} 1st') or p1s.get(f'{C} 1st')   # next-draft pick
            atd = stt.mean(r['_kv'] for r in grp) if grp else 0               # at the rookie draft
            y1, y2 = val_at(f'{C}-11-28'), val_at(f'{C+1}-11-28')
            traj[tier].append((C, p2, p1, atd, y1, y2))
    for tier in ('Early', 'Mid', 'Late'):
        print(f'  {tier} 1st (class rank {"1-4" if tier=="Early" else "5-8" if tier=="Mid" else "9-12"}):')
        r2, r1 = [], []
        for C, p2, p1, atd, y1, y2 in traj[tier]:
            print(f'    {C}: pick 2-out {p2 or 0:6.0f} | next-draft {p1 or 0:6.0f} | at draft {atd:6.0f} | Nov yr1 {y1 or 0:6.0f} | Nov yr2 {y2 or 0:6.0f}')
            if p1 and y2: r2.append(y2 / p1)
            if p2 and y1: r1.append(y1 / p2)
        if r2: print(f'    next-draft pick (Nov C-1) -> rookie Nov C+1 (2 yrs): avg {stt.mean(r2):.2f}x, median {stt.median(r2):.2f}x')
        if r1: print(f'    2-out pick (Nov C-2) -> rookie Nov C (2 yrs): avg {stt.mean(r1):.2f}x, median {stt.median(r1):.2f}x')
    # (d) veteran aging on market value: players by pos/age in late Nov Y, value 2 years later
    print('Veteran 2-year value change on the KTC scale (DP rank -> today\'s KTC value at that rank), Nov Y -> Nov Y+2, KTC-scale value >= 3000, 2019-2024 starts; median ratio [current ageMult x ageMult]')
    def am(pos, a):
        if pos == 'QB': return 1.05 if a <= 26 else 1.0 if a <= 31 else .93 if a <= 33 else .85 if a <= 35 else .75
        if pos == 'RB': return 1.08 if a <= 22.5 else 1.0 if a <= 24.5 else .92 if a <= 25.5 else .84 if a <= 26.5 else .74 if a <= 27.5 else .64
        if pos == 'WR': return 1.08 if a <= 23 else 1.03 if a <= 25 else 1.0 if a <= 27.5 else .93 if a <= 28.5 else .86 if a <= 29.5 else .79 if a <= 30.5 else .7
        if pos == 'TE': return 1.08 if a <= 24 else 1.03 if a <= 27 else 1.0 if a <= 29.5 else .92 if a <= 30.5 else .84 if a <= 31.5 else .74
        return 1
    ag = defaultdict(list)
    for Y in range(2020, 2025):
        a = snap(f'{Y}-11-28', fmt)['P']; floor = KCURVE[fmt][399]; b = {r['player']: r.get('_kv') or floor for r in snap(f'{Y+2}-11-28', fmt)['P']}
        for r in a:
            v, age = r.get('_kv'), num(r['age'])
            if not v or v < 3000 or not age or r['pos'] not in ('QB', 'RB', 'WR', 'TE'): continue
            ag[(r['pos'], int(age))].append((b.get(r['player'], floor) / v, am(r['pos'], age) * am(r['pos'], age + 1)))
    for pos in ('QB', 'RB', 'WR', 'TE'):
        cells = []
        for age in range(21, 35):
            xs = ag.get((pos, age), [])
            if len(xs) >= 6: cells.append(f'{age}: {stt.median(x for x, _ in xs):.2f} [{stt.mean(m for _, m in xs):.2f}] n{len(xs)}')
        print(f'  {pos}: ' + ' | '.join(cells))
