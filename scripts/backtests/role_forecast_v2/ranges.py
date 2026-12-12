"""Rest-of-season finish ranges ("RB1 55% of the time"), from Role Forecast v2 comps, graded out of sample.
Population: every RB / WR / TE player-week, recap weeks 4 to (last week - 2), 2016-2025, with 3+ games so far and one in his
team's last 2 weeks. Forecast = Role Forecast v2 (~/v2/blend_w.json on the site's v1 weights). Outcome: his rest-of-season PPR
PPG rank at his position among players who played at least half the remaining weeks (min 2), in tiers
  1-6 · 7-12 · 13-24 · 25-36 · 37+ · "missed half the rest" (injury, benching: counted, not dropped).
Comps: same position, same weeks-left band (10+, 6-9, 2-5), the 60 nearest forecasts from the training seasons.
Graded on held-out seasons (earlier seasons only; other seasons): multi-class Brier vs the band's base rates, against comps on
season PPG so far, and calibration of P(top 12) and P(top 24) in 10-point bins; both halves."""
import json, math, numpy as np, pandas as pd
BW = json.load(open('/home/claude/v2/blend_w.json'))
V1 = {"RB": dict(b0=1.6999, w=[0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": dict(b0=0.6621, w=[0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
      "TE": dict(b0=0.4853, w=[0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}
TIERS = ['1-6', '7-12', '13-24', '25-36', '37+', 'missed']
rows = []
for y in range(2016, 2026):
    d = json.load(open(f'/home/claude/rbrepo/data/stats/{y}.json')); C = d['cols']; LW = int(d['weeks'])
    P = []
    for pid, p in d['players'].items():
        if p['pos'] not in ('RB', 'WR', 'TE'): continue
        rs = sorted([dict(zip(C, [0 if v is None else v for v in r])) for r in p['rows']], key=lambda r: r['w'])
        for r in rs: r['pp'] = (0.1 * (r['ry'] + r['cy']) + 6 * (r['rtd'] + r['ctd'] + r['sttd']) + r['rec'] + 2 * (r['p2'] + r['r2'] + r['c2']) - 2 * r['fl'] + 0.04 * r['py'] + 4 * r['ptd'] - 2 * r['int'])
        P.append((pid, p['pos'], rs))
    tcar, tw = {}, {}
    for _, _, rs in P:
        for r in rs: tcar[(r['w'], r['tm'])] = tcar.get((r['w'], r['tm']), 0) + r['car']; tw.setdefault(r['tm'], set()).add(r['w'])
    def pred1(pos, rs):
        v = V1[pos]; m = lambda k: sum(float(r[k]) for r in rs) / len(rs)
        rsh = sum((r['car'] / tcar[(r['w'], r['tm'])]) if tcar.get((r['w'], r['tm'])) else 0 for r in rs) / len(rs)
        return v['b0'] + sum(w * x for w, x in zip(v['w'], [m('snpp'), rsh, m('tsh'), m('aysh'), m('pp')]))
    for W in range(4, LW - 1):
        left = LW - W; need = max(2, math.ceil(left / 2))
        ros = {}
        for pid, pos, rs in P:
            a = [r for r in rs if r['w'] > W]
            if len(a) >= need: ros[pid] = (pos, sum(r['pp'] for r in a) / len(a))
        rank = {}
        for pos in ('RB', 'WR', 'TE'):
            for k, (pid, _) in enumerate(sorted([(i, v[1]) for i, v in ros.items() if v[0] == pos], key=lambda t: -t[1])): rank[pid] = k + 1
        for pid, pos, rs in P:
            g = [r for r in rs if r['w'] <= W]
            if len(g) < 3: continue
            last2 = sorted(w for w in tw[g[-1]['tm']] if w <= W)[-2:]
            if g[-1]['w'] not in last2: continue
            b = BW[pos]; f2 = b['c'] + b['a'] * pred1(pos, g[-4:]) + b['b'] * pred1(pos, g)
            rk = rank.get(pid); t = 'missed' if rk is None else '1-6' if rk <= 6 else '7-12' if rk <= 12 else '13-24' if rk <= 24 else '25-36' if rk <= 36 else '37+'
            rows.append(dict(yr=y, W=W, pid=pid, pos=pos, left=left, band='10+' if left >= 10 else '6-9' if left >= 6 else '2-5', f2=f2, sea=sum(r['pp'] for r in g) / len(g), tier=t))
    print(y, len(rows), flush=True)
D = pd.DataFrame(rows); D.to_pickle('/home/claude/v2/ranges_rows.pkl')
Y = np.stack([(D.tier == t).values.astype(float) for t in TIERS], 1)
def comps(key, mode, k=60):
    Pr = np.full((len(D), len(TIERS)), np.nan); yrs = D.yr.values
    for s in sorted(D.yr.unique()):
        tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
        if tr.sum() < 3000: continue
        for (pos, band), idx in D[te].groupby(['pos', 'band']).groups.items():
            T = D[tr & (D.pos == pos).values & (D.band == band).values]; tv = T[key].values; o = np.argsort(tv); tv = tv[o]; TY = Y[T.index.values][o]
            for i in idx:
                j = np.searchsorted(tv, D.at[i, key]); lo = max(0, min(j - k // 2, len(tv) - k)); Pr[i] = TY[lo:lo + k].mean(0)
    return Pr
def base(mode):
    Pr = np.full((len(D), len(TIERS)), np.nan); yrs = D.yr.values
    for s in sorted(D.yr.unique()):
        tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
        if tr.sum() < 3000: continue
        for (pos, band), idx in D[te].groupby(['pos', 'band']).groups.items():
            Pr[idx] = Y[(tr & (D.pos == pos).values & (D.band == band).values)].mean(0)
    return Pr
brier = lambda Pr, m: float(np.mean(((Pr[m] - Y[m]) ** 2).sum(1)))
for mode, lab in (('fwd', 'earlier seasons only'), ('loso', 'other seasons')):
    Pv, Ps, Pb = comps('f2', mode), comps('sea', mode), base(mode)
    ok = ~np.isnan(Pv[:, 0])
    print(f"\n=== fit on {lab}: n {ok.sum()} player-weeks, seasons {D.yr[ok].min()}-{D.yr[ok].max()} ===")
    for pos in ('RB', 'WR', 'TE', 'all'):
        m = ok & ((D.pos == pos).values if pos != 'all' else True)
        bb = brier(Pb, m); sv = 1 - brier(Pv, m) / bb; ss = 1 - brier(Ps, m) / bb
        h1, h2 = m & (D.yr <= 2020).values, m & (D.yr >= 2021).values
        yrs = sorted(D.yr[m].unique()); better = sum(brier(Pv, m & (D.yr == s).values) < brier(Ps, m & (D.yr == s).values) for s in yrs)
        print(f"  {pos:3} n {m.sum():6} | Brier skill vs base rates: v2 comps {100 * sv:.1f}% · season-PPG comps {100 * ss:.1f}% | v2 beats PPG comps in {better} of {len(yrs)} seasons | "
              f"halves v2 {100 * (1 - brier(Pv, h1) / brier(Pb, h1)):.1f}% / {100 * (1 - brier(Pv, h2) / brier(Pb, h2)):.1f}%")
    for name, cols in (('top 12', [0, 1]), ('top 24', [0, 1, 2]), ('missed half', [5])):
        p = Pv[ok][:, cols].sum(1); o = Y[ok][:, cols].sum(1); bins = np.clip((p * 10).astype(int), 0, 9)
        tab = [(f"{10 * b}-{10 * b + 10}%", int((bins == b).sum()), 100 * p[bins == b].mean(), 100 * o[bins == b].mean()) for b in range(10) if (bins == b).sum() >= 50]
        worst = max(abs(a - c) for _, _, a, c in tab)
        print(f"  calibration P({name}), v2 comps: " + " | ".join(f"{r} said {a:.0f} got {c:.0f} (n {n})" for r, n, a, c in tab) + f"  -> worst bin off by {worst:.0f} pts")
