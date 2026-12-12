"""Gemini's check: should the Weekly Report's riser detector move to Role Forecast v2, or stay on the pure window?
L1 (today): v1 role score over his last 3 games (inside the last 4 weeks) minus v1 over his earlier games; 8+; top 15 a week.
L2 (v2 detector): v2 forecast as of the recap week minus v2 forecast as of the game before his 3-game window started
   (v2 = c + a*v1(last 4 games) + b*v1(season to date), ~/v2/blend_w.json); the same number of players a week as L1.
Same eligibility as the report (2+ of the last 4 weeks incl. one of the last 2, 3+ earlier games, a score of 35+).
Points: next 2-3 games vs his season PPG through the recap week. Value: DynastyProcess, same method as patch 60 / 61."""
import sys, os, json, datetime as dt, statistics as st, numpy as np, pandas as pd
os.chdir('/home/claude/rptaudit'); sys.path.insert(0, '/home/claude/rptaudit'); sys.argv = [sys.argv[0], '/home/claude/rbrepo']
exec(open('regrade.py').read().split('R = dict(hot=[]')[0])
import t4_helpers as H; H.DP = '/tmp/dp'
BW = json.load(open('/home/claude/v2/blend_w.json'))
rows = []
for season in range(2016, 2026):
    PL = load(season); tcar = {}
    for q in PL:
        for r in q['rows']: tcar[(r['w'], r['tm'])] = tcar.get((r['w'], r['tm']), 0) + r['car']
    def pred1(pos, rs):
        M = UTIL_W[pos]; m = lambda k: sum(float(r[k] or 0) for r in rs) / len(rs)
        rsh = sum((r['car'] / tcar[(r['w'], r['tm'])]) if tcar.get((r['w'], r['tm'])) else 0 for r in rs) / len(rs)
        return M['b0'] + sum(w * v for w, v in zip(M['w'], [m('snpp'), rsh, m('tsh'), m('aysh'), m('pp')]))
    sc1 = lambda pos, rs: max(0, min(100, 100 * pred1(pos, rs) / UTIL_W[pos]['top']))
    def sc2(pos, rs):
        b = BW[pos]; return max(0, min(100, 100 * (b['c'] + b['a'] * pred1(pos, rs[-4:]) + b['b'] * pred1(pos, rs)) / b['top']))
    for W in range(5, 14):
        m1, m2 = [], []
        for p in PL:
            g = [r for r in p['rows'] if r['w'] <= W]; now = [r for r in g if W - 3 <= r['w']][-3:]
            if len(now) < 2 or now[-1]['w'] < W - 1: continue
            before = [r for r in g if r['w'] < now[0]['w']]
            if len(before) < 3: continue
            a1, b1 = sc1(p['pos'], now), sc1(p['pos'], before); a2, b2 = sc2(p['pos'], g), sc2(p['pos'], before)
            nx = [r for r in p['rows'] if W < r['w'] <= W + 4][:3]
            base = dict(season=season, W=W, n=p['n'], pos=p['pos'], id=p['id'], sea=st.mean(r['pp'] for r in g), nx=st.mean(r['pp'] for r in nx) if len(nx) >= 2 else np.nan,
                        last3=st.mean(r['pp'] for r in now), v2now=a2)
            if max(a1, b1) >= 35: m1.append(dict(base, d=a1 - b1))
            if max(a2, b2) >= 35: m2.append(dict(base, d=a2 - b2))
        L1 = sorted([m for m in m1 if m['d'] >= 8], key=lambda m: -m['d'])[:15]
        L2 = sorted(m2, key=lambda m: -m['d'])[:len(L1)]
        for lab, L in (('v1', L1), ('v2', L2)):
            for m in L: rows.append(dict(m, list=lab))
D = pd.DataFrame(rows); D.to_csv('/home/claude/v2/flags_v1v2.csv', index=False)
print('flags', D.groupby('list').size().to_dict(), '| v2 d at the cut (median of each week\'s last):', round(float(D[D.list == 'v2'].groupby(['season', 'W']).d.min().median()), 1))
k1 = set(map(tuple, D[D.list == 'v1'][['season', 'W', 'id']].values)); k2 = set(map(tuple, D[D.list == 'v2'][['season', 'W', 'id']].values))
print(f'overlap: {len(k1 & k2)} of {len(k1)} ({100 * len(k1 & k2) / len(k1):.0f}%) flags on both lists')
# value
F = D[D.season >= 2020].copy(); F['key'] = F.n.map(H.norm); out = []
for (season, W), grp in F.groupby(['season', 'W']):
    d0 = H.week_date(season, W); v0, w0 = H.snapshot(d0 + dt.timedelta(days=7))
    if v0 is None or v0.empty or pd.Timestamp(w0).date() < d0: continue
    d0 = pd.Timestamp(w0).date()
    for h, days in (('6w', 42), ('6m', 182)):
        v1, w1 = H.snapshot(d0 + dt.timedelta(days=days))
        if v1 is None or v1.empty or pd.Timestamp(w1).date() < d0 + dt.timedelta(days=days - 14): continue
        a = v0[['key', 'pos', 'age', 'value_2qb']].merge(v1[['key', 'pos', 'value_2qb']], on=['key', 'pos'], suffixes=('0', '1'))
        a = a[a.value_2qb0 > 0]; a['lr'] = np.log(a.value_2qb1.clip(lower=1) / a.value_2qb0)
        on = set(grp.key)                  # peers exclude anyone flagged on either list that week
        for r in grp.itertuples():
            me = a[(a.key == r.key) & (a.pos == r.pos)]
            if me.empty: continue
            v, ag = me.value_2qb0.iloc[0], me.age.iloc[0]
            pe = a[(a.pos == r.pos) & ~a.key.isin(on) & a.value_2qb0.between(0.75 * v, 1.25 * v) & ((a.age - ag).abs() <= 2)]
            if len(pe) < 3: continue
            out.append(dict(list=r.list, h=h, season=season, W=W, id=r.id, ex=me.lr.iloc[0] - pe.lr.median()))
M = pd.DataFrame(out); M.to_csv('/home/claude/v2/value_v1v2.csv', index=False)
D['both'] = [((s, w, i) in k1 and (s, w, i) in k2) for s, w, i in zip(D.season, D.W, D.id)]
def show(lab, g, mv):
    g = g.dropna(subset=['nx']); f = lambda h, lo=2016, hi=2025: mv[(mv.h == h) & (mv.season >= lo) & (mv.season <= hi)].ex
    v = lambda x: f"{np.expm1(x.median()) * 100:+.0f}% (n {len(x)})" if len(x) else 'n/a'
    print(f"  {lab:28} flags {len(g):4} | next 2-3 games minus season PPG {(g.nx - g.sea).mean():+.2f}, beat own avg {100 * (g.nx > g.sea).mean():.0f}% "
          f"(halves {(g[g.season <= 2020].nx - g[g.season <= 2020].sea).mean():+.2f} / {(g[g.season >= 2021].nx - g[g.season >= 2021].sea).mean():+.2f}) | "
          f"value 6w {v(f('6w'))} [2020-22 {v(f('6w', 2020, 2022))}, 2023-25 {v(f('6w', 2023, 2025))}] 6m {v(f('6m'))} | beat peers 6w {100 * (f('6w') > 0).mean():.0f}%")
for lab in ('v1', 'v2'):
    g = D[D.list == lab]; mv = M[M.list == lab]; show(f'{lab} list', g, mv)
for lab, other in (('v1', 'v2'), ('v2', 'v1')):
    g = D[(D.list == lab) & ~D.both]; ids = set(map(tuple, g[['season', 'W', 'id']].values))
    mv = M[(M.list == lab) & np.array([((s, w, i) in ids) for s, w, i in zip(M.season, M.W, M.id)])]
    show(f'only on {lab} (not {other})', g, mv)
g = D[(D.list == 'v1') & D.both]; ids = set(map(tuple, g[['season', 'W', 'id']].values))
show('on both', g, M[(M.list == 'v1') & np.array([((s, w, i) in ids) for s, w, i in zip(M.season, M.W, M.id)])])
