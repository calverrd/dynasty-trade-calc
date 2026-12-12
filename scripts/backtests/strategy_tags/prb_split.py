"""Split the old 'productive RB' R:SELL (redraft RB top-24 and (age 25+ or no quality signal)) into its parts."""
import numpy as np, pandas as pd
d = pd.read_pickle('/tmp/bt/ctags_trim.pkl')
rng = np.random.default_rng(9)
def med(col):
    h = d[d.r == 'HOLD'].groupby(['pos', 'band', 'week'])[col].median()
    return np.asarray(d.set_index(['pos', 'band', 'week']).index.map(lambda k: h.get(k, np.nan)))
for c in ('v6', 'v12'): d['x_' + c] = d[c] - med(c)
hr = d[d.c == 'HOLD'].groupby(['pos', 'band', 'week']).ros_ptg.median()
d['x_ros'] = d.ros_ptg - np.asarray(d.set_index(['pos', 'band', 'week']).index.map(lambda k: hr.get(k, np.nan)))
def ci(x, ids, n=2000):
    x = pd.Series(np.asarray(x, float)); ids = pd.Series(np.asarray(ids)); ok = x.notna(); x, ids = x[ok], ids[ok]
    g = x.groupby(ids).agg(['sum', 'count']); s, c = g['sum'].values, g['count'].values; k = len(g)
    if k < 3: return (np.nan, np.nan)
    bs = [s[i].sum() / c[i].sum() for i in (rng.integers(0, k, k) for _ in range(n))]
    return np.percentile(bs, [5, 95])
rb = d[(d.pos == 'RB') & (d.rr <= 24)]
G = [
  ('Old rule, all (top-24 RB, 25+ or no signal)', rb[(rb.age >= 25) | (~rb.q)]),
  ('  A. age 25+', rb[rb.age >= 25]),
  ('  B. under 25, low-hit bucket (Coleman type)', rb[(rb.age < 25) & (rb.tier == 'low')]),
  ('  C. under 25, mid bucket', rb[(rb.age < 25) & (rb.tier == 'mid') & ~rb.q]),
  ('  D. under 25, no named bucket', rb[(rb.age < 25) & rb.tier.isna() & ~rb.q]),
  ('  (ref) under 25, high bucket', rb[(rb.age < 25) & (rb.tier == 'high')]),
]
rows = []
for lab, x in G:
    lo, hi = ci(x.x_v12, x.fid)
    right = (x.x_v12 < 0).mean()
    rows.append(dict(group=lab, n=len(x), players=x.fid.nunique(), lost_vs_hold=f'{right:.0%}',
                     x_v12=f'{x.x_v12.mean()*100:+.1f}%', x_v12_90=f'[{lo*100:+.1f}%, {hi*100:+.1f}%]' if lo == lo else '—',
                     x_v12_med=f'{x.x_v12.median()*100:+.1f}%', x_v6=f'{x.x_v6.mean()*100:+.1f}%', x_ros=f'{x.x_ros.mean():+.2f}', lost25=f'{(x.v12 <= -0.25).mean():.0%}'))
print('RBs ranked top-24 in redraft at Week 5/9/12, 2020-2025, superflex. Excess vs R:HOLD (value) / C:HOLD (ROS points),')
print('same position, value band and week. lost_vs_hold = share that did worse than the median Hold (what a sell wants).\n')
print(pd.DataFrame(rows).to_string(index=False))
b = rb[(rb.age < 25) & (rb.tier == 'low')].sort_values('v12')
print('\nGroup B, every player-snapshot (low-hit bucket, under 25, top-24 redraft):')
for p in b.itertuples():
    print(f'   {p.season} Wk{p.week:<2} {p.name[:22]:23} age {p.age:4.1f}  value {p.v:5.0f}  redraft RB{p.rr:<3} dyn RB{p.dr:<3}  12 mo {p.v12:+.0%}  6 mo {p.v6:+.0%}')
