"""Re-check of the legacy rookie-tracker signals with today's data (Dec 2026 audit). Read-only.

WR BUY     rookie WR, Weeks 1-4: 2+ games, usage u = 2.2*tgt + rec + 0.12*yds + 0.5*TD per game >= 15, PPR PPG < 10 and
           PPG <= 0.477*u - 1.135 (refresh_rookies.py wr_update). Site quote: 13 of 21 reached 12+ PPG.
Y2 JUMPED  second-year player: rookie Weeks 1-4 usage < lo and Year 2 first-4-game usage >= hi, 2+ Year 2 games
           (WR u as above, lo 15 / hi 15; RB carries + 2.5*targets, 14 / 20; TE targets + 10*snap share, 6 / 9).
           Site quote: 79% RB, 31% WR, 33% TE went on to a 12+ season.
Hit = a 12+ PPR PPG season (8+ games) in Years 1-3 (WR BUY) or Years 2-3 (Y2 JUMPED); classes with all of those
seasons played (through 2025). Drafted players from data/rookie-y2.json (WR / RB / TE).
Market: dynasty value 12 months after the Week 5 snapshot vs same position / value band peers (2020-2025), as in
sig_backtest.py.
"""
import json, numpy as np, pandas as pd
REPO = '/home/claude/rbrepo'
STD = dict(py=.04, ptd=4, int=-2, p2=2, ry=.1, rtd=6, r2=2, rec=1, cy=.1, ctd=6, c2=2, fl=-2)
ST = {}
for s in range(2016, 2026):
    d = json.load(open(f'{REPO}/data/stats/{s}.json')); C = d['cols']
    rows = [dict(zip(C, r), gid=g, pos=pl['pos']) for g, pl in d['players'].items() for r in pl['rows']]
    df = pd.DataFrame(rows)
    for c in C:
        if c not in ('tm', 'opp'): df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
    df['ppr'] = sum(df[k] * v for k, v in STD.items())
    ST[s] = df
def season_ppg(gid, s):
    if s not in ST: return None
    g = ST[s][ST[s].gid == gid]
    return g.ppr.mean() if len(g) >= 8 else None
def first4(gid, s, pos):
    if s not in ST: return None, 0
    g = ST[s][(ST[s].gid == gid) & (ST[s].w <= 4)]
    if not len(g): return 0.0, 0
    if pos == 'WR': u = 2.2 * g.tgt + g.rec + 0.12 * g.cy + 0.5 * g.ctd
    elif pos == 'RB': u = g.car + 2.5 * g.tgt
    else: u = g.tgt + 10 * g.snpp / 100
    return float(u.mean()), len(g)
Y = json.load(open(f'{REPO}/data/rookie-y2.json'))
CUT = {'WR': (15, 15), 'RB': (14, 20), 'TE': (6, 9)}
rows = []
for pos in ('WR', 'RB', 'TE'):
    for p in Y['pos'][pos]['players']:
        c = p['yr']
        if c < 2016 or c > 2025: continue
        u1, g1 = first4(p['gid'], c, pos)
        f4 = ST[c][(ST[c].gid == p['gid']) & (ST[c].w <= 4)]
        ppg4 = f4.ppr.mean() if len(f4) else 0.0
        buy = pos == 'WR' and g1 >= 2 and u1 >= 15 and ppg4 < 10 and ppg4 <= 0.477 * u1 - 0.26 - 0.875
        u2, g2 = first4(p['gid'], c + 1, pos)
        jump = c + 1 <= 2025 and g2 >= 2 and u1 < CUT[pos][0] and u2 >= CUT[pos][1]
        best13 = max([v for v in (season_ppg(p['gid'], c + i) for i in range(3)) if v is not None] or [0])
        best23 = max([v for v in (season_ppg(p['gid'], c + i) for i in (1, 2)) if v is not None] or [0])
        rows.append(dict(pos=pos, gid=p['gid'], n=p['n'], yr=c, pk=p['pk'], u1=u1, g1=g1, ppg4=ppg4, buy=buy, u2=u2, g2=g2, jump=jump,
                         hit13=best13 >= 12, hit23=best23 >= 12, done13=c + 2 <= 2025, done23=c + 2 <= 2025))
R = pd.DataFrame(rows)
out = []
b = R[R.buy & R.done13]
ctl = R[(R.pos == 'WR') & R.done13 & ~R.buy & (R.g1 >= 2)]
ctl_same = ctl[(ctl.ppg4 < 10)]
out.append(f"WR BUY (classes 2016-2023): {int(b.hit13.sum())} of {len(b)} hit 12+ in Years 1-3 ({100 * b.hit13.mean():.0f}%); "
           f"unflagged rookie WRs with PPG under 10 in Weeks 1-4: {int(ctl_same.hit13.sum())} of {len(ctl_same)} ({100 * ctl_same.hit13.mean():.0f}%). Site quote: 13 of 21.")
out.append('   flagged: ' + ', '.join(f"{r.n} {r.yr} (pick {r.pk}{', hit' if r.hit13 else ''})" for r in b.sort_values('yr').itertuples()))
for pos in ('RB', 'WR', 'TE'):
    j = R[(R.pos == pos) & R.jump & R.done23]
    c2 = R[(R.pos == pos) & ~R.jump & R.done23 & (R.g2 >= 2)]
    out.append(f"Y2 JUMPED {pos} (classes 2016-2023): {int(j.hit23.sum())} of {len(j)} hit 12+ in Years 2-3 ({100 * j.hit23.mean():.0f}%) vs "
               f"{int(c2.hit23.sum())} of {len(c2)} other second-year {pos}s with 2+ early games ({100 * c2.hit23.mean():.0f}%). Site quote: {dict(RB='79%', WR='31%', TE='33%')[pos]}")
    out.append('   flagged: ' + ', '.join(f"{r.n} {r.yr}{' hit' if r.hit23 else ''}" for r in j.sort_values('yr').itertuples()))
# market: Week 5 snapshot
M = pd.read_pickle('/home/claude/sigbt/market.pkl')
rng = np.random.default_rng(3)
def vs_peers(mask, side, label):
    edges = []
    for key, g in M[mask].groupby(['pos', 'season', 'week', 'band']):
        P_ = M[(M.pos == key[0]) & (M.season == key[1]) & (M.week == key[2]) & (M.band == key[3]) & ~mask]
        if len(P_) >= 3: edges += list(g.v12 - P_.v12.median())
    if not edges: return f'{label}: no rows in the 2020-2025 value history'
    e = np.array(edges); right = (e > 0).mean() if side == 'buy' else (e < 0).mean()
    return f"{label:40s} n {len(e):3d} | right {100 * right:3.0f}% | median edge {100 * np.median(e):+5.1f}% | mean {100 * e.mean():+5.1f}%"
key = set(zip(R[R.buy].gid, R[R.buy].yr)); keyj = set(zip(R[R.jump].gid, R[R.jump].yr + 1))
mb = np.array([(g, s) in key for g, s in zip(M.gsis, M.season)]) & (M.week == 5).values
mj = np.array([(g, s) in keyj for g, s in zip(M.gsis, M.season)]) & (M.week == 5).values
out.append(vs_peers(pd.Series(mb, index=M.index), 'buy', 'WR BUY at Week 5, 12-month value'))
out.append(vs_peers(pd.Series(mj, index=M.index), 'buy', 'Y2 JUMPED at Week 5, 12-month value'))
R.to_pickle('/home/claude/sigbt/legacy_rows.pkl')
print('\n'.join(out)); open('/home/claude/sigbt/legacy_report.txt', 'w').write('\n'.join(out))
