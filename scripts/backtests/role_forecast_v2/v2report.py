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
D = pd.read_csv('/home/claude/v2/flags_v1v2.csv'); M = pd.read_csv('/home/claude/v2/value_v1v2.csv')
k1 = set(map(tuple, D[D.list == 'v1'][['season', 'W', 'id']].values)); k2 = set(map(tuple, D[D.list == 'v2'][['season', 'W', 'id']].values))
print('flags', D.groupby('list').size().to_dict(), '| overlap', len(k1 & k2), 'of', len(k1))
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
