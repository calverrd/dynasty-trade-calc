"""Tables for the C: / R: backtest (reads /tmp/bt/ctags.pkl from ctags_backtest.py)."""
import numpy as np
import pandas as pd

d = pd.read_pickle('/tmp/bt/ctags.pkl')
rng = np.random.default_rng(5)
CAP = {'QB': 24, 'RB': 36, 'WR': 48, 'TE': 18}

# baselines: HOLD players at the same position, value band and snapshot week (all six seasons)
def base(col, holdcol):
    h = d[d[holdcol] == 'HOLD'].groupby(['pos', 'band', 'week'])[col].median()
    return d.set_index(['pos', 'band', 'week']).index.map(lambda k: h.get(k, np.nan))
for col in ('ros_ptg', 'po_ptg'):
    d['x_' + col] = d[col] - np.asarray(base(col, 'c'))
for col in ('v6', 'v12'):
    d['x_' + col] = d[col] - np.asarray(base(col, 'r'))
d['lost25'] = d.v12 <= -0.25

def ci(x, ids, n=1000):
    """mean with a 90% interval, resampling players (a player appears in several snapshots)"""
    x = pd.Series(x).reset_index(drop=True); ids = pd.Series(ids).reset_index(drop=True)
    ok = x.notna(); x, ids = x[ok], ids[ok]
    if len(x) < 5: return f'{x.mean():+.2f}' if len(x) else '—'
    g = x.groupby(ids).agg(['sum', 'count']); s, c = g['sum'].values, g['count'].values
    k = len(g); bs = []
    for _ in range(n):
        i = rng.integers(0, k, k); bs.append(s[i].sum() / c[i].sum())
    lo, hi = np.percentile(bs, [5, 95])
    return f'{x.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]'
def pct(x): return '—' if x != x else f'{x:+.0%}'
def cip(x, ids):
    s = ci(x * 100, ids)
    return s.replace('.00', '').replace(' [', '% [').replace(', ', '%, ').replace(']', '%]') if '[' in s else s

GROUPS = {
    'C:BUY': d.c == 'BUY', 'C:HOLD': d.c == 'HOLD', 'C:SELL': d.c == 'SELL',
    'R:BUY': d.r == 'BUY', 'R:HOLD': d.r == 'HOLD', 'R:SELL': d.r == 'SELL',
    'C:BUY + R:SELL': (d.c == 'BUY') & (d.r == 'SELL'), 'Double sell': (d.c == 'SELL') & (d.r == 'SELL'),
}
def row(lab, m):
    x = d[m]
    return dict(group=lab, n=len(x), players=x.fid.nunique(),
                ros_ppg=f'{x.ros_ppg.median():.1f}', ros_ptg=f'{x.ros_ptg.mean():.1f}', x_ros=ci(x.x_ros_ptg, x.fid),
                po_ptg=f'{x.po_ptg.mean():.1f}', x_po=ci(x.x_po_ptg, x.fid),
                v6_med=pct(x.v6.median()), v6_mean=pct(x.v6.mean()), v12_med=pct(x.v12.median()), v12_mean=pct(x.v12.mean()),
                x_v12=cip(x.x_v12, x.fid), x_v12_med=pct(x.x_v12.median()), lost25=f'{x.lost25.mean():.0%}')
def show(rows, cols=None):
    t = pd.DataFrame(rows)
    print(t[cols].to_string(index=False) if cols else t.to_string(index=False))

print('Snapshots: 2020-2025 seasons x Weeks 5 / 9 / 12 (18), superflex. n = player-snapshots.')
print('ros_ptg / po_ptg = PPR points per TEAM game, Weeks W-17 / 15-17 (missed games = 0). ros_ppg = median PPG in games played.')
print('x_ = excess over HOLD players at the same position, value band and week (C: tags vs C:HOLD, R: tags vs R:HOLD); mean [90% interval].')
print('v6 / v12 = dynasty value change to mid-May / +12 months; lost25 = share that lost 25%+ of value in 12 months.\n')
print('=== 1. Overall ===')
show([row(k, m) for k, m in GROUPS.items()])
print('\n--- by snapshot week (excess ROS pts/team game for C: tags, excess 12-month value change for R: tags) ---')
wk = []
for k, m in GROUPS.items():
    r = {'group': k}
    for w in (5, 9, 12):
        x = d[m & (d.week == w)]
        r[f'W{w} n'] = len(x)
        r[f'W{w}'] = f'{x.x_ros_ptg.mean():+.2f} pts' if k.startswith('C') else f'{x.x_v12.mean():+.0%}' if len(x) else '—'
    wk.append(r)
show(wk)

print('\n=== 2. By reason ===')
rs = []
for lab, m in [('C:BUY  gap at threshold (6 RB/WR, 5 QB/TE)', (d.c == 'BUY') & (d.whyC == 'Gap at threshold')),
               ('C:BUY  top-8 redraft, gap 4-5', (d.c == 'BUY') & (d.whyC == 'Top-8 redraft, gap 4-5')),
               ('C:BUY  top-12 redraft, dynasty 16+', (d.c == 'BUY') & (d.whyC == 'Top-12 redraft, dynasty 16+')),
               ('C:SELL out long-term', (d.c == 'SELL') & (d.whyC == 'IR / out long-term')),
               ('C:SELL healthy, dynasty ahead', (d.c == 'SELL') & (d.whyC == 'Healthy, dynasty ahead of redraft')),
               ('R:BUY  IR star dip', (d.r == 'BUY') & (d.whyR == 'IR star dip')),
               ('R:BUY  youth gap, bucket (Yr 1-2)', (d.r == 'BUY') & (d.whyR == 'Youth gap (bucket)')),
               ('R:BUY  youth gap, value pass', (d.r == 'BUY') & (d.whyR == 'Youth gap (value pass)')),
               ('R:SELL age cliff', (d.r == 'SELL') & (d.whyR == 'Age cliff')),
               ('R:SELL productive RB', (d.r == 'SELL') & (d.whyR == 'Productive RB')),
               ('R:SELL older win-now gap', (d.r == 'SELL') & (d.whyR == 'Older win-now gap')),
               ('R:SELL failed quality gate', (d.r == 'SELL') & (d.whyR == 'Failed quality gate'))]:
    rs.append(row(lab, m))
show(rs, ['group', 'n', 'players', 'ros_ptg', 'x_ros', 'x_po', 'v6_med', 'v12_med', 'v12_mean', 'x_v12', 'lost25'])
print('\n--- Double sell, Year 1-2 vs Year 3+ ---')
ds = (d.c == 'SELL') & (d.r == 'SELL')
show([row('Double sell, Year 1-2', ds & (d.yrs <= 2)), row('Double sell, Year 3+', ds & (d.yrs >= 3))],
     ['group', 'n', 'players', 'x_ros', 'v12_med', 'v12_mean', 'x_v12', 'lost25'])

print('\n=== 3. By position ===')
ps = []
for pos in ('QB', 'RB', 'WR', 'TE'):
    for k in ('C:BUY', 'C:SELL', 'R:BUY', 'R:SELL'):
        ps.append(row(f'{pos} {k}', GROUPS[k] & (d.pos == pos)))
show(ps, ['group', 'n', 'players', 'x_ros', 'x_po', 'v12_med', 'x_v12', 'lost25'])

print('\n=== 4. Gap threshold sweep (other rule parts held fixed; baseline = today\'s HOLD groups) ===')
sw = []
for pos in ('QB', 'RB', 'WR', 'TE'):
    P = d[d.pos == pos]
    for t in (3, 4, 5, 6, 8, 10):
        cb = P[(~P.lo) & (P.rr <= CAP[pos]) & (P.gap >= t)]
        cs = P[(~P.lo) & (P.v >= 2000) & (P.gap <= -t)]
        rb = P[P.young & P.q & (P.gap <= -t)]
        old = (P.age >= 29) if pos == 'QB' else (P.age >= 0) if pos == 'RB' else (P.age >= 26)
        rsx = P[(P.gap >= t) & old]
        sw.append({'pos': pos, 'gap': t,
                   'C:BUY n': len(cb), 'C:BUY x_ros': f'{cb.x_ros_ptg.mean():+.2f}' if len(cb) else '—',
                   'C:SELL n': len(cs), 'C:SELL x_ros': f'{cs.x_ros_ptg.mean():+.2f}' if len(cs) else '—',
                   'R:BUY n': len(rb), 'R:BUY x_v12': pct(rb.x_v12.mean()) if len(rb) else '—',
                   'R:SELL n': len(rsx), 'R:SELL x_v12': pct(rsx.x_v12.mean()) if len(rsx) else '—'})
show(sw)

print('\n=== Examples ===')
def ex(lab, m, key, asc):
    x = d[m].sort_values(key, ascending=asc).drop_duplicates('fid').head(6)
    print(f'{lab}:')
    for p in x.itertuples():
        print(f'   {p.season} Wk{p.week} {p.name} ({p.pos}, {p.age:.1f}) value {p.v:,.0f}, dyn {p.pos}{p.dr} vs redraft {p.pos}{p.rr} -> '
              f'ROS {p.ros_ptg:.1f} pts/team game, 12 mo {p.v12:+.0%}  [{p.whyC or "C:HOLD"} / {p.whyR}]')
ex('R:BUY biggest hits (12-month value)', d.r == 'BUY', 'v12', False)
ex('R:BUY biggest misses', d.r == 'BUY', 'v12', True)
ex('R:SELL best sells (value collapsed)', d.r == 'SELL', 'v12', True)
ex('R:SELL worst sells (value kept rising)', d.r == 'SELL', 'v12', False)
ex('Double sell, correct (collapsed)', ds, 'v12', True)
ex('Double sell, wrong (bounced back)', ds, 'v12', False)
