#!/usr/bin/env python3
"""Schedule Edge lab, part 1 (Claude Fable 5.2's lab, Dec 9 2026; re-run on the repo's data Dec 10 with the same results).
Does a defense's rating predict what the offenses it faces next score at a position, relative to their own average?
Repo data (data/stats 2016-2025, PPR) + nflverse's games.csv for betting lines. Ratings are frozen at the start of
week t from games before t, as on the site. Targets: the next game, and the next 4 weeks. Writes ratings.pkl,
games.pkl, o1.pkl and ow.pkl to the current folder for part 2 (schedule_edge_line.py), so run both from a scratch folder:
  python3 <repo>/scripts/backtests/schedule_edge_lab.py <repo> [games.csv]
  python3 <repo>/scripts/backtests/schedule_edge_line.py
Without a games.csv path it downloads nflverse's (the same file scripts/proj/build_proj.py uses).
What shipped (index.html SE_LINE / SE_SLOPE): season raw points allowed stays the rating; for a game with a posted
line, the offense's implied total minus its own average implied total is added (part 2: rank correlation 0.098 ->
0.141, better in 10 of 10 seasons); the coefficients are part 2's fit of res ~ fpa_s + dimp per position (no home term).
"""
import json, sys, warnings, numpy as np, pandas as pd
from scipy.stats import spearmanr
warnings.filterwarnings('ignore'); rng = np.random.default_rng(11)
ROOT = sys.argv[1]
GAMES = sys.argv[2] if len(sys.argv) > 2 else 'https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv'
POS = ['QB', 'RB', 'WR', 'TE']; rows = []
for yr in range(2016, 2026):
    d = json.load(open(f'{ROOT}/data/stats/{yr}.json')); C = d['cols']
    for pid, p in d['players'].items():
        if p['pos'] not in POS: continue
        for r in p['rows']:
            o = dict(zip(C, [0 if v is None else v for v in r])); o.update(pos=p['pos'], yr=yr); rows.append(o)
D = pd.DataFrame(rows)
D['fp'] = D.rec + 0.1 * (D.ry + D.cy) + 6 * (D.rtd + D.ctd) + 2 * (D.r2 + D.c2) - 2 * D.fl + 0.04 * D.py + 4 * D.ptd - 2 * D['int'] + 2 * D.p2
D['yds'] = D.ry + D.cy + 0.4 * D.py; D['opps'] = D.car + D.tgt + D.att
D = D[D.w <= 18]
G = D.groupby(['yr', 'w', 'tm', 'opp', 'pos'], as_index=False)[['fp', 'xfp', 'yds', 'opps']].sum()
# every team-game gets all four positions (0 if nobody scored)
tg = G[['yr', 'w', 'tm', 'opp']].drop_duplicates(); full = tg.merge(pd.DataFrame({'pos': POS}), how='cross')
G = full.merge(G, how='left').fillna(0)
gm = pd.read_csv(GAMES); gm = gm[(gm.season >= 2016) & (gm.game_type == 'REG')]
fix = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}
L = []
for _, r in gm.iterrows():
    if pd.isna(r.total_line) or pd.isna(r.spread_line): continue
    h, a = fix.get(r.home_team, r.home_team), fix.get(r.away_team, r.away_team)
    L.append((r.season, r.week, h, r.total_line / 2 + r.spread_line / 2, 1)); L.append((r.season, r.week, a, r.total_line / 2 - r.spread_line / 2, 0))
L = pd.DataFrame(L, columns=['yr', 'w', 'tm', 'imp', 'home'])
G['tm'] = G.tm.replace(fix); G['opp'] = G.opp.replace(fix)
G = G.merge(L, how='left', on=['yr', 'w', 'tm'])
print('team-games', len(tg), 'lines matched %.3f' % G.imp.notna().mean(), 'xfp>0 share by year', G[G.pos == 'WR'].groupby('yr').xfp.apply(lambda s: (s > 0).mean()).round(2).to_dict())
SCHED = {(r.yr, r.w, r.tm): r.opp for r in tg.assign(tm=tg.tm.replace(fix), opp=tg.opp.replace(fix)).itertuples()}

def ridge_fx(g, col, lam):
    teams = sorted(set(g.tm) | set(g.opp)); ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    X = np.zeros((len(g), 2 * n)); y = g[col].values - g[col].mean()
    for k, (a, b) in enumerate(zip(g.tm, g.opp)): X[k, ix[a]] = 1; X[k, n + ix[b]] = 1
    beta = np.linalg.solve(X.T @ X + lam * np.eye(2 * n), X.T @ y)
    return {t: beta[ix[t]] for t in teams}, {t: beta[n + ix[t]] for t in teams}

recs = []   # one row per (yr, t, pos, defense): ratings as of week t
prev_final = {}
for yr in range(2016, 2026):
    for pos in POS:
        S = G[(G.yr == yr) & (G.pos == pos)]
        for t in range(3, 18):
            past = S[S.w < t]
            if past.w.nunique() < 2: continue
            lg = past.fp.mean(); lgx = past.xfp.mean()
            offavg = past.groupby('tm').fp.mean(); offn = past.groupby('tm').fp.size()
            # PAE as the site does it, but with only games before t: opp's points minus that offense's average in its other games
            tot = past.groupby('tm').fp.transform('sum'); cnt = past.groupby('tm').fp.transform('size')
            other = np.where(cnt > 1, (tot - past.fp) / (cnt - 1).clip(lower=1), lg); pae = past.fp - other
            P = past.assign(pae=pae).sort_values('w')
            _, dfx = ridge_fx(past, 'fp', 4.0); _, dfx8 = ridge_fx(past, 'fp', 8.0); _, dxx = ridge_fx(past, 'xfp', 4.0); _, dyy = ridge_fx(past, 'yds', 4.0)
            for dteam, g in P.groupby('opp'):
                n = len(g); l4 = g.tail(4); wts = 0.85 ** (np.arange(n)[::-1])
                recs.append(dict(yr=yr, t=t, pos=pos, d=dteam, n=n, fpa_s=g.fp.mean() - lg, fpa_l4=l4.fp.mean() - lg, pae_s=g.pae.mean(), pae_l4=l4.pae.mean(),
                                 fpa_med=g.fp.median() - past.fp.median(), fpa_dec=np.average(g.fp, weights=wts) - lg, xfp_s=g.xfp.mean() - lgx,
                                 rdg=dfx.get(dteam, 0), rdg8=dfx8.get(dteam, 0), rdgx=dxx.get(dteam, 0), rdgy=dyy.get(dteam, 0) / 10,
                                 prev=prev_final.get((yr - 1, pos, dteam), 0.0)))
        fin = S.groupby('opp').fp.mean() - S.fp.mean()
        for dteam, v in fin.items(): prev_final[(yr, pos, dteam)] = v
R = pd.DataFrame(recs)
for k in (2, 4, 6): R[f'shr{k}'] = R.fpa_s * R.n / (R.n + k)
for k in (3, 6): R[f'pri{k}'] = (R.fpa_s * R.n + 0.35 * R.prev * k) / (R.n + k)
R['mix'] = 0.5 * R.fpa_s + 0.5 * R.pae_s; R['fx_mix'] = 0.5 * R.rdg + 0.5 * R.rdgx * 1.0; R['fpa_xfp'] = 0.5 * R.fpa_s + 0.5 * R.xfp_s
CAND = ['fpa_s', 'pae_s', 'fpa_l4', 'pae_l4', 'fpa_med', 'fpa_dec', 'mix', 'xfp_s', 'fpa_xfp', 'rdg', 'rdg8', 'rdgx', 'fx_mix', 'rdgy', 'pri3', 'pri6', 'prev']
R.to_pickle('ratings.pkl'); G.to_pickle('games.pkl')

# --- targets
G2 = G.copy()
def base_asof(yr, t, pos):
    past = G2[(G2.yr == yr) & (G2.pos == pos) & (G2.w < t)]; return past.groupby('tm').fp.mean(), past.groupby('tm').imp.mean()
out1, outw = [], []
for (yr, t, pos), rr in R.groupby(['yr', 't', 'pos']):
    if t < 5: continue
    rate = rr.set_index('d'); b, bi = base_asof(yr, t, pos)
    fut = G2[(G2.yr == yr) & (G2.pos == pos) & (G2.w >= t) & (G2.w < t + 4)]
    fut = fut[fut.tm.isin(b.index) & fut.opp.isin(rate.index)]
    if fut.empty: continue
    f = fut.assign(res=fut.fp - fut.tm.map(b), dimp=fut.imp - fut.tm.map(bi))
    for c in CAND: f[c] = f.opp.map(rate[c])
    f['yr'] = yr; f['t'] = t; f['pos'] = pos
    out1.append(f[f.w == t])
    w = f.groupby('tm')[['res'] + CAND].mean(); w['ng'] = f.groupby('tm').size(); w = w[w.ng >= 3].assign(yr=yr, t=t, pos=pos); outw.append(w.reset_index())
O1 = pd.concat(out1); OW = pd.concat(outw); O1.to_pickle('o1.pkl'); OW.to_pickle('ow.pkl')
print('single games', len(O1), 'windows', len(OW))

def rankcorr(df, c):
    v = []
    for key, g in df.groupby(['yr', 't', 'pos']):
        if len(g) >= 20 and g[c].std() > 0: v.append((key, spearmanr(g[c], g.res)[0]))
    return pd.Series(dict(v))
def table(df, label):
    print(f'\n== {label}: mean Spearman (teams within a week) between schedule rating and points vs own average; diff vs fpa_s with 90% range (bootstrap over season-weeks)')
    base = rankcorr(df, 'fpa_s')
    for c in CAND:
        s = rankcorr(df, c); j = base.index.intersection(s.index); dlt = (s[j] - base[j])
        # bootstrap over (yr, t) blocks
        blk = dlt.groupby(level=[0, 1]).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(600)]
        bypos = s.groupby(level=2).mean()
        print(f'{c:8s} all {s.mean():.3f}  QB {bypos.QB:.3f} RB {bypos.RB:.3f} WR {bypos.WR:.3f} TE {bypos.TE:.3f}   diff {dlt.mean():+.3f} [{np.percentile(bs, 5):+.3f}, {np.percentile(bs, 95):+.3f}]')
table(O1, 'NEXT GAME'); table(OW, 'NEXT 4 WEEKS (3+ games)')
# how much of the rating shows up: slope of residual on rating, by position
print('\n== slope: points vs own average per 1 point of rating (next game / next-4 average)')
for c in ['fpa_s', 'pae_s', 'rdg', 'pri6']:
    print(c, {p: (round(np.polyfit(O1[O1.pos == p][c], O1[O1.pos == p].res, 1)[0], 2), round(np.polyfit(OW[OW.pos == p][c], OW[OW.pos == p].res, 1)[0], 2)) for p in POS})
# top-8 vs bottom-8 schedules, next 4 weeks: actual gap in points per game vs own average
print('\n== easiest 8 minus hardest 8 schedules (next 4 weeks), actual points per game vs own average')
for c in ['fpa_s', 'pae_s', 'rdg', 'rdg8', 'pri6', 'fpa_l4']:
    gaps = {}
    for p in POS:
        v = []
        for key, g in OW[OW.pos == p].groupby(['yr', 't']):
            if len(g) < 24: continue
            s = g.sort_values(c); v.append(s.tail(8).res.mean() - s.head(8).res.mean())
        gaps[p] = round(float(np.mean(v)), 2)
    print(c, gaps)
