"""Buy / sell signal backtest (Dec 2026 audit). Read-only; nothing here touches the repo.

Signals tested, with the site's own rules where one exists:
  XFP   Stats ▲ Over / ▼ Under: season to date before the snapshot week, standard PPR parity (PPR, 4-pt pass TD,
        -2 INT on both sides), 4+ games with xFP, 40%+ snaps, 5+ xFP/G, |PPG - xFP/G| >= 3 and >= 20% of xFP/G.
  ROLE  Role Forecast gap (no site flag yet): PPR PPG - usageScore().proj (index.html UTIL_W), same gates and
        thresholds as XFP (RB / WR / TE only).
  Y2R   Year 2 model priced low / high, rookie season (the site's O1 rule): current-class rookies, non-QB, 6+ games,
        held-out Year 2 odds after k team games (data/rookie-y2.json v[k-4]) vs dynasty value, percentile gap >= 35
        within position at that snapshot; high also needs value 2,500+.
  Y2N   Same rule in Year 2 (no site rule yet): second-year players, end-of-rookie-season odds ('now') vs value.
  AGE   SELL NOW / WINDOW (sellInfo, data/age-curves.json), from the earlier tag backtest (/tmp/bt/ctags_trim.pkl).
  C / R the Trade Finder tags (rules v2, frozen until Jan 11), same file.

Snapshots: Weeks 5, 9, 12 of 2016-2025 for production outcomes; 2020-2025 for market outcomes (the DynastyProcess
value history in ctags_trim.pkl: value at the last scrape before kickoff, mapped onto today's KTC superflex curve).
Outcomes:
  ros   rest-of-season PPR PPG (Week W-17, 2+ games) minus PPG to date; compared with unflagged players at the same
        position, snapshot and PPG-to-date band (1-PPG bins), so it measures what the flag adds beyond his PPG.
  next  next-season PPR PPG (6+ games) minus this season's, for flags on the full season.
  v12   dynasty value 12 months later / now - 1, compared with unflagged players at the same position, value band
        and snapshot (the median), as in the tag backtest: % right = buys above / sells below that median.
"""
import json, sys, re, unicodedata
from collections import defaultdict
import numpy as np, pandas as pd

REPO = '/home/claude/rbrepo'
rng = np.random.default_rng(5)
STD = dict(py=.04, ptd=4, int=-2, p2=2, ry=.1, rtd=6, r2=2, rec=1, cy=.1, ctd=6, c2=2, fl=-2)
UTIL_W = {'RB': (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]),
          'WR': (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
          'TE': (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}
OU = dict(minG=4, snp=40, xfp=5, gap=3, rel=0.2)
WEEKS = (5, 9, 12)

def load(season):
    d = json.load(open(f'{REPO}/data/stats/{season}.json')); C = d['cols']
    rows = []
    for gid, pl in d['players'].items():
        for r in pl['rows']:
            o = dict(zip(C, r)); o['gid'] = gid; o['pos'] = pl['pos']; o['n'] = pl['n']; rows.append(o)
    df = pd.DataFrame(rows)
    for c in C:
        if c not in ('tm', 'opp'): df[c] = pd.to_numeric(df[c], errors='coerce')
    df['ppr'] = sum(df[k].fillna(0) * v for k, v in STD.items())
    tc = df.groupby(['tm', 'w']).car.transform('sum')
    df['rsh'] = np.where(tc > 0, df.car.fillna(0) / tc, 0)
    return df[df.pos.isin(['QB', 'RB', 'WR', 'TE'])]

def agg(g):
    pos = g.pos.iloc[0]; xr = g[g.xfp.notna()]
    a = dict(gid=g.gid.iloc[0], n=g.n.iloc[0], pos=pos, g=len(g), xg=len(xr), snpp=g.snpp.fillna(0).mean(),
             ppg=g.ppr.mean(), xfpg=xr.xfp.mean() if len(xr) else np.nan, ppgx=xr.ppr.mean() if len(xr) else np.nan)
    a['dxp'] = a['ppgx'] - a['xfpg']
    if pos in UTIL_W:
        b0, w = UTIL_W[pos]
        x = [g.snpp.fillna(0).mean(), g.rsh.mean(), g.tsh.fillna(0).mean(), g.aysh.fillna(0).mean(), a['ppg']]
        a['role'] = max(0.0, b0 + sum(wi * xi for wi, xi in zip(w, x)))
        a['dro'] = a['ppg'] - a['role']
    return a

def flag(gap, base, ok):
    if not ok or gap != gap or base != base: return ''
    return 'over' if gap >= OU['gap'] and gap >= OU['rel'] * base else 'under' if -gap >= OU['gap'] and -gap >= OU['rel'] * base else ''

SNAP = []          # one row per player-snapshot
NEXT = []          # full-season flags with next-season PPG
cache = {}
for s in range(2016, 2026):
    cache[s] = load(s)
for s in range(2016, 2026):
    df = cache[s]
    for W in WEEKS + (99,):
        before = df[df.w < W] if W < 99 else df
        after = dict(tuple(df[(df.w >= W) & (df.w <= 17)].groupby('gid'))) if W < 99 else {}
        nxg = dict(tuple(cache[s + 1].groupby('gid'))) if W == 99 and s + 1 <= 2025 else {}
        for gid, g in before.groupby('gid'):
            a = agg(g)
            okx = a['xg'] >= OU['minG'] and a['snpp'] >= OU['snp'] and a['xfpg'] >= OU['xfp']
            a['fx'] = flag(a['dxp'], a['xfpg'], okx)
            okr = 'role' in a and a['g'] >= OU['minG'] and a['snpp'] >= OU['snp'] and a['role'] >= OU['xfp']
            a['fr'] = flag(a.get('dro', np.nan), a.get('role', np.nan), okr)
            a['okx'], a['okr'] = okx, okr
            a['season'], a['week'] = s, W
            if W < 99:
                ar = after.get(gid)
                a['ros'] = ar.ppr.mean() if ar is not None and len(ar) >= 2 else np.nan
                a['ros_g'] = 0 if ar is None else len(ar)
                SNAP.append(a)
            elif s + 1 <= 2025:
                nx = nxg.get(gid)
                a['nxt'] = nx.ppr.mean() if nx is not None and len(nx) >= 6 else np.nan
                NEXT.append(a)
S = pd.DataFrame(SNAP); N = pd.DataFrame(NEXT)
S.to_pickle('/home/claude/sigbt/snap.pkl'); N.to_pickle('/home/claude/sigbt/next.pkl')

def vs_control(D, fcol, okcol, ycol, base='ppg', label=''):
    """flagged vs unflagged (gates met) at the same position, snapshot and PPG band: mean outcome change"""
    D = D[D[okcol] & D[ycol].notna()].copy()
    D['chg'] = D[ycol] - D[base]; D['band'] = np.floor(D[base])
    out = []
    for f in ('under', 'over'):
        rows = []
        for key, g in D.groupby(['pos', 'season', 'week', 'band'] if 'week' in D else ['pos', 'season', 'band']):
            fl, ct = g[g[fcol] == f], g[g[fcol] == '']
            if len(fl) and len(ct): rows += [(x, ct.chg.median()) for x in fl.chg]
        if not rows: continue
        a = np.array(rows); edge = a[:, 0] - a[:, 1]
        right = (edge > 0).mean() if f == 'under' else (edge < 0).mean()
        bs = [edge[rng.integers(0, len(edge), len(edge))].mean() for _ in range(2000)]
        out.append(f"{label} {f:5s} n {len(edge):4d} | mean change {a[:, 0].mean():+.2f} PPG vs control {a[:, 1].mean():+.2f} | edge {edge.mean():+.2f} (90% {np.percentile(bs, 5):+.2f} to {np.percentile(bs, 95):+.2f}) | in the flag's direction {100 * right:.0f}%")
    return out

rep = []
rep.append('== A. Production after a flag: rest of season (Weeks W-17) vs unflagged players with the same PPG to date ==')
for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
    D = S if pos == 'ALL' else S[S.pos == pos]
    rep += vs_control(D, 'fx', 'okx', 'ros', label=f'xFP  {pos:3s}')
for pos in ('ALL', 'RB', 'WR', 'TE'):
    D = S if pos == 'ALL' else S[S.pos == pos]
    rep += vs_control(D, 'fr', 'okr', 'ros', label=f'Role {pos:3s}')
rep.append('\n== B. Next season after a full-season flag (6+ games next season) vs unflagged at the same PPG ==')
for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
    D = N if pos == 'ALL' else N[N.pos == pos]
    rep += vs_control(D, 'fx', 'okx', 'nxt', label=f'xFP  {pos:3s}')
for pos in ('ALL', 'RB', 'WR', 'TE'):
    D = N if pos == 'ALL' else N[N.pos == pos]
    rep += vs_control(D, 'fr', 'okr', 'nxt', label=f'Role {pos:3s}')
# what predicts rest-of-season PPG best: PPG to date, xFP/G, Role Fcst (players meeting the xFP gates)
rep.append('\n== C. Rest-of-season PPG on PPG to date, xFP/G and Role Fcst (OLS, players with 4+ xFP games, 40%+ snaps) ==')
for pos in ('QB', 'RB', 'WR', 'TE'):
    D = S[(S.pos == pos) & S.okx & S.ros.notna()]
    if pos != 'QB': D = D[D.role.notna()]
    cols = ['ppg', 'xfpg'] + (['role'] if pos != 'QB' else [])
    X = np.column_stack([np.ones(len(D))] + [D[c] for c in cols]); y = D.ros.values
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = lambda c: np.corrcoef(D[c], y)[0, 1]
    rep.append(f"{pos}: n {len(D)} | r with ROS PPG: PPG {r('ppg'):.3f}, xFP/G {r('xfpg'):.3f}" + (f", Role {r('role'):.3f}" if pos != 'QB' else '') +
               f" | joint weights: " + ', '.join(f"{c} {v:+.2f}" for c, v in zip(cols, b[1:])))

# ---------------- market (v12) ----------------
T = pd.read_pickle('/tmp/bt/ctags_trim.pkl')
M = T.merge(S[['gid', 'season', 'week', 'fx', 'fr', 'okx', 'okr', 'dxp', 'dro', 'ppg', 'xfpg', 'role']], left_on=['gsis', 'season', 'week'], right_on=['gid', 'season', 'week'], how='left')
M['fx'] = M.fx.fillna(''); M['fr'] = M.fr.fillna('')
def vs_peers(M, mask, side, label, metric='v12', peer=None):
    out = []
    F = M[mask]
    edges = []
    for key, g in F.groupby(['pos', 'season', 'week', 'band']):
        P_ = M[(M.pos == key[0]) & (M.season == key[1]) & (M.week == key[2]) & (M.band == key[3]) & ~mask & (peer if peer is not None else True)]
        if len(P_) < 3: continue
        med = P_[metric].median(); edges += list(g[metric] - med)
    if not edges: return [f'{label}: no peers']
    e = np.array(edges); right = (e > 0).mean() if side == 'buy' else (e < 0).mean()
    bs = [np.median(e[rng.integers(0, len(e), len(e))]) for _ in range(2000)]
    return [f"{label:44s} n {len(e):4d} | right {100 * right:3.0f}% | median edge {100 * np.median(e):+5.1f}% (90% {100 * np.percentile(bs, 5):+.1f} to {100 * np.percentile(bs, 95):+.1f}) | mean {100 * e.mean():+5.1f}%"]
rep.append('\n== D. Dynasty value 12 months later vs same position / value band / snapshot peers (2020-2025, superflex) ==')
for f, side in (('under', 'buy'), ('over', 'sell')):
    for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
        mk = (M.fx == f) & (True if pos == 'ALL' else M.pos == pos)
        rep += vs_peers(M, mk, side, f'xFP {f} as {side.upper()} {pos}')
for f, side in (('under', 'buy'), ('over', 'sell')):
    for pos in ('ALL', 'RB', 'WR', 'TE'):
        mk = (M.fr == f) & (True if pos == 'ALL' else M.pos == pos)
        rep += vs_peers(M, mk, side, f'Role {f} as {side.upper()} {pos}')
# age cliff and the frozen tags, same metric (sanity check against STRAT_TRACK)
rep.append('\n-- same metric, existing signals --')
rep += vs_peers(M, M.flag == 'now', 'sell', 'AGE SELL NOW (all)')
rep += vs_peers(M, M.flag == 'window', 'sell', 'AGE SELL WINDOW (all)')
for k in ('Age cliff', 'Older win-now gap', 'Failed quality gate', 'IR star dip'):
    rep += vs_peers(M, M.whyR == k, 'buy' if k == 'IR star dip' else 'sell', f'R tag: {k}', metric='v6' if k == 'IR star dip' else 'v12')

# ---------------- Year 2 model priced low / high ----------------
Y = json.load(open(f'{REPO}/data/rookie-y2.json'))
games = pd.read_csv('/tmp/nfl/games.csv', low_memory=False); games = games[games.game_type == 'REG']
TF = {'LAR': 'LA', 'LVR': 'LV', 'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'JAC': 'JAX', 'WSH': 'WAS'}
def tgames(season, team, week):
    t = TF.get(team, team); g = games[(games.season == season) & (games.week < week) & ((games.home_team == t) | (games.away_team == t))]
    return len(g)
yrows = []
for pos in ('WR', 'RB', 'TE'):
    for p in Y['pos'][pos]['players']:
        yrows.append(dict(pos=pos, gid=p['gid'], yr=p['yr'], v=p['v'], now=p['now'], thin=p.get('thin')))
YD = pd.DataFrame(yrows)
def y2odds(r, mode):
    y = YD[(YD.gid == r.gsis)]
    if not len(y): return np.nan, None
    y = y.iloc[0]
    if mode == 'rookie':
        if y.yr != r.season: return np.nan, None
        k = tgames(r.season, r.team, r.week)
        gp = int(cache[r.season][(cache[r.season].gid == r.gsis) & (cache[r.season].w < r.week)].shape[0]) if r.season in cache else 0
        if k < 4 or gp < 6: return np.nan, None
        v = y.v[min(k, 17) - 4]
        return (np.nan if v is None else v), gp
    if y.yr != r.season - 1 or y.now is None: return np.nan, None
    return y.now, None
for mode, lab in (('rookie', 'Y2R (rookie season, O1 rule)'), ('year2', 'Y2N (Year 2, end-of-rookie odds)')):
    M[f'o_{mode}'] = [y2odds(r, mode)[0] for r in M.itertuples()]
    M[f'pt_{mode}'] = ''
    for key, g in M[M[f'o_{mode}'].notna() & (M.pos != 'QB')].groupby(['pos', 'season', 'week']):
        if len(g) < 5: continue
        vp = g.v.rank(pct=True) * 100; op = g[f'o_{mode}'].rank(pct=True) * 100
        M.loc[g.index[(vp - op >= 35).values & (g.v >= 2500).values], f'pt_{mode}'] = 'high'
        M.loc[g.index[(op - vp >= 35).values], f'pt_{mode}'] = 'low'
    pool = M[f'o_{mode}'].notna()
    rep.append(f'\n== E. {lab}: n with odds {int(pool.sum())}, flagged low {int((M[f"pt_{mode}"] == "low").sum())}, high {int((M[f"pt_{mode}"] == "high").sum())} ==')
    rep += vs_peers(M, M[f'pt_{mode}'] == 'low', 'buy', f'{lab.split(" ")[0]} priced LOW as BUY (vs all peers)')
    rep += vs_peers(M, M[f'pt_{mode}'] == 'high', 'sell', f'{lab.split(" ")[0]} priced HIGH as SELL (vs all peers)')
    rep += vs_peers(M, M[f'pt_{mode}'] == 'low', 'buy', f'{lab.split(" ")[0]} priced LOW vs same-year players', peer=pool)
    rep += vs_peers(M, M[f'pt_{mode}'] == 'high', 'sell', f'{lab.split(" ")[0]} priced HIGH vs same-year players', peer=pool)
    # does the odds level alone sort value change among same-year players (rank correlation within snapshot)
    cs = []
    for key, g in M[pool].groupby(['pos', 'season', 'week']):
        if len(g) >= 6: cs.append(pd.Series(g[f'o_{mode}'].values).corr(pd.Series(g.v12.values), method='spearman'))
    cs = np.array([c for c in cs if c == c])
    rep.append(f"  odds vs 12-month value change, Spearman within snapshot: mean {cs.mean():+.3f} over {len(cs)} snapshots ({100 * (cs > 0).mean():.0f}% positive)")
print('\n'.join(rep))
open('/home/claude/sigbt/report.txt', 'w').write('\n'.join(rep))
M.to_pickle('/home/claude/sigbt/market.pkl')
