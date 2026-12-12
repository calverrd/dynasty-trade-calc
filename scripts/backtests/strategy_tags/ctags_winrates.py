"""Win rate per trigger on the trimmed rules (reads /tmp/bt/ctags_trim.pkl)."""
import json
import numpy as np
import pandas as pd
d = pd.read_pickle('/tmp/bt/ctags_trim.pkl')
rng = np.random.default_rng(3)
def med(col, holdcol):
    h = d[d[holdcol] == 'HOLD'].groupby(['pos', 'band', 'week'])[col].median()
    return np.asarray(d.set_index(['pos', 'band', 'week']).index.map(lambda k: h.get(k, np.nan)))
d['b_ros'] = med('ros_ptg', 'c'); d['b_v6'] = med('v6', 'r'); d['b_v12'] = med('v12', 'r')
def ci(x, ids, n=1000):
    x = pd.Series(np.asarray(x, float)); ids = pd.Series(np.asarray(ids)); ok = x.notna(); x, ids = x[ok], ids[ok]
    g = x.groupby(ids).agg(['sum', 'count']); s, c = g['sum'].values, g['count'].values; k = len(g)
    bs = [s[i].sum() / c[i].sum() for i in (rng.integers(0, k, k) for _ in range(n))]
    return np.percentile(bs, [5, 95])
T = [  # key, label, mask, metric, direction (+1 = right if above the Hold median)
 ('cbuy_gap', 'C:BUY  gap at threshold', (d.c == 'BUY') & (d.whyC == 'Gap at threshold'), 'ros', +1),
 ('cbuy_top8', 'C:BUY  top-8 redraft, gap 4-5', (d.c == 'BUY') & (d.whyC == 'Top-8 redraft, gap 4-5'), 'ros', +1),
 ('cbuy_top12', 'C:BUY  top-12 redraft, dynasty 16+', (d.c == 'BUY') & (d.whyC == 'Top-12 redraft, dynasty 16+'), 'ros', +1),
 ('csell_ir', 'C:SELL out long-term', (d.c == 'SELL') & (d.whyC == 'IR / out long-term'), 'ros', -1),
 ('csell_gap', 'C:SELL healthy, dynasty ahead', (d.c == 'SELL') & (d.whyC == 'Healthy, dynasty ahead of redraft'), 'ros', -1),
 ('rbuy_ir', 'R:BUY  IR star dip (6 months)', (d.r == 'BUY') & (d.whyR == 'IR star dip'), 'v6', +1),
 ('rbuy_bucket', 'R:BUY  youth gap, Yr 1-2 bucket', (d.r == 'BUY') & (d.whyR == 'Youth gap (bucket)'), 'v12', +1),
 ('rsell_age', 'R:SELL age cliff', (d.r == 'SELL') & (d.whyR == 'Age cliff'), 'v12', -1),
 ('rsell_gap', 'R:SELL older win-now gap (WR/TE/QB)', (d.r == 'SELL') & (d.whyR == 'Older win-now gap'), 'v12', -1),
 ('rsell_gate', 'R:SELL Year 3+, failed quality check', (d.r == 'SELL') & (d.whyR == 'Failed quality gate'), 'v12', -1),
 ('dsell', 'Double sell (C+R)', (d.c == 'SELL') & (d.r == 'SELL'), 'v12', -1),
 ('chold', 'C:HOLD (reference)', d.c == 'HOLD', 'ros', +1),
 ('rhold', 'R:HOLD (reference)', d.r == 'HOLD', 'v12', +1),
]
rows, out = [], {}
for key, lab, m, met, sgn in T:
    x = d[m]; col, b = {'ros': ('ros_ptg', 'b_ros'), 'v6': ('v6', 'b_v6'), 'v12': ('v12', 'b_v12')}[met]
    ok = x[b].notna(); x = x[ok]
    exc = x[col] - x[b]
    right = (exc > 0) if sgn > 0 else (exc < 0)
    lo, hi = ci(exc, x.fid)
    unit = 'pts/g' if met == 'ros' else '%'
    e = exc.mean() if met == 'ros' else exc.mean() * 100
    rows.append(dict(trigger=lab, n=len(x), players=x.fid.nunique(), right=f'{right.mean():.0%}',
                     edge=f'{e:+.2f} {unit}' if met == 'ros' else f'{e:+.1f}% ({met})',
                     edge90=f'[{lo:+.2f}, {hi:+.2f}]' if met == 'ros' else f'[{lo*100:+.1f}%, {hi*100:+.1f}%]'))
    out[key] = dict(n=int(len(x)), players=int(x.fid.nunique()), right=round(float(right.mean()) * 100), edge=round(float(e), 1 if met != 'ros' else 1), met=met)
print('Trimmed rules, 2020-2025, Weeks 5/9/12, superflex. "Right" = beat (buys) or trailed (sells) the median Hold player')
print('at the same position, value band and week: C: tags on ROS points per team game, R: tags on dynasty value change.\n')
print(pd.DataFrame(rows).to_string(index=False))
json.dump(out, open('/tmp/bt/winrates.json', 'w'), indent=1)
