"""Strategy tags, trimmed rules, 2020-2025 Weeks 5/9/12 superflex (the backtest behind STRAT_TRACK): where each rule is
weak. Right = beat (buys) / trailed (sells) the median same-position, value-band, week Hold player. 90% intervals by
player bootstrap. Also: each player counted once (first snapshot with that tag) as a check on repeat snapshots."""
import numpy as np, pandas as pd
d = pd.read_pickle('/tmp/bt/ctags_trim.pkl'); rng = np.random.default_rng(3)
def med(col, hc):
    h = d[d[hc] == 'HOLD'].groupby(['pos', 'band', 'week'])[col].median()
    return np.asarray(d.set_index(['pos', 'band', 'week']).index.map(lambda k: h.get(k, np.nan)))
d['b_ros'] = med('ros_ptg', 'c'); d['b_po'] = med('po_ptg', 'c'); d['b_v6'] = med('v6', 'r'); d['b_v12'] = med('v12', 'r')
def ci(x, ids, n=1000):
    x = pd.Series(np.asarray(x, float)); ids = pd.Series(np.asarray(ids)); ok = x.notna(); x, ids = x[ok], ids[ok]
    g = x.groupby(ids).agg(['sum', 'count']); s, c = g['sum'].values, g['count'].values; k = len(g)
    if k < 3: return (np.nan, np.nan)
    return np.percentile([s[i].sum() / c[i].sum() for i in (rng.integers(0, k, k) for _ in range(n))], [5, 95])
def show(lab, m, met, sgn):
    x = d[m]; col, b = {'ros': ('ros_ptg', 'b_ros'), 'po': ('po_ptg', 'b_po'), 'v6': ('v6', 'b_v6'), 'v12': ('v12', 'b_v12')}[met]
    x = x[x[b].notna()]
    if not len(x): print(f"{lab:52s} n 0"); return
    e = x[col] - x[b]; right = (e > 0) if sgn > 0 else (e < 0); lo, hi = ci(e, x.fid); s = 1 if met in ('ros', 'po') else 100
    f = x.sort_values('date').drop_duplicates('fid'); ef = f[col] - f[b]; rf = (ef > 0) if sgn > 0 else (ef < 0)
    print(f"{lab:52s} {met:4s} n {len(x):5d} ({x.fid.nunique():3d} players) right {right.mean():4.0%} edge {e.mean()*s:+6.2f} [{lo*s:+.2f}, {hi*s:+.2f}] | once each: right {rf.mean():4.0%} edge {ef.mean()*s:+6.2f}")
R = {'cbuy_gap': ('c', 'BUY', 'Gap at threshold'), 'cbuy_top8': ('c', 'BUY', 'Top-8 redraft, gap 4-5'), 'cbuy_top12': ('c', 'BUY', 'Top-12 redraft, dynasty 16+'),
     'csell_ir': ('c', 'SELL', 'IR / out long-term'), 'csell_gap': ('c', 'SELL', 'Healthy, dynasty ahead of redraft'),
     'rbuy_ir': ('r', 'BUY', 'IR star dip'), 'rsell_age': ('r', 'SELL', 'Age cliff'), 'rsell_gap': ('r', 'SELL', 'Older win-now gap'), 'rsell_gate': ('r', 'SELL', 'Failed quality gate')}
M = {k: (d[a] == t) & (d['why' + a.upper()] == w) for k, (a, t, w) in R.items()}
print("=== each rule at its own horizon, and the other horizons ===")
for k in ('cbuy_gap', 'cbuy_top8', 'cbuy_top12', 'csell_gap'):
    sg = 1 if 'buy' in k else -1
    show(k, M[k], 'ros', sg); show(k + ' (playoff weeks)', M[k], 'po', sg)
for k in ('rbuy_ir', 'rsell_age', 'rsell_gap', 'rsell_gate'):
    sg = 1 if 'buy' in k else -1
    show(k, M[k], 'v6', sg); show(k, M[k], 'v12', sg)
show('dsell', (d.c == 'SELL') & (d.r == 'SELL'), 'v12', -1)
print("\n=== rsell_gap (WR / TE 26+, QB 29+ ranked well above in redraft) cut by position, age, value ===")
m = M['rsell_gap']
for p in ('QB', 'WR', 'TE'): show(f"  {p}", m & (d.pos == p), 'v12', -1)
for lo, hi in ((26, 28), (28, 30), (30, 40)): show(f"  age {lo}-{hi}", m & d.age.between(lo, hi - 1e-9), 'v12', -1)
for bd in ('1500-2499', '2500-3999', '4000-5999', '6000+'): show(f"  value {bd}", m & (d.band == bd), 'v12', -1)
for lo, hi in ((6, 10), (10, 20), (20, 999)): show(f"  gap {lo}-{hi - 1}", m & d.gap.between(lo, hi - 1), 'v12', -1)
print("\n=== rbuy_ir cut by age / years in league / value ===")
m = M['rbuy_ir']
print(d[m].drop_duplicates('fid')[['season', 'week', 'name', 'pos', 'age', 'yrs', 'v']].sort_values(['season', 'week']).to_string(index=False))
for y0, y1 in ((0, 3), (4, 30)): show(f"  Years {y0}-{y1} in league", m & d.yrs.between(y0, y1), 'v6', 1); show(f"  Years {y0}-{y1} in league", m & d.yrs.between(y0, y1), 'v12', 1)
print("\n=== csell_gap by years in league (the young-star case) ===")
m = M['csell_gap']
for y0, y1 in ((0, 1), (2, 3), (4, 30)): show(f"  Years {y0}-{y1}", m & d.yrs.between(y0, y1), 'ros', -1)
print("\n=== by snapshot week, C: tags (rest of season) ===")
for k in ('cbuy_gap', 'csell_gap'):
    for wk in (5, 9, 12): show(f"  {k} W{wk}", M[k] & (d.week == wk), 'ros', 1 if 'buy' in k else -1)
