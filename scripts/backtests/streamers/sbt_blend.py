"""Brief 21 part B again, on the real blend (Dec 10, after data/archive/sleeper-proj-<season>.csv.gz landed on main).
Blend = Sleeper + w x (ours - Sleeper), w = QB 0.6, RB 0.25, WR 0.3, TE 0.45; ours = the walk-forward lab projection
(fit only on earlier seasons); Sleeper = the archived weekly number. PPR, 4-point passing TDs. 2022-2025.
Also checks WHEN Sleeper's archived number was set (does it already know Sunday's inactives?).
Usage: python3 sbt_blend.py PROJ_LAB_DIR REPO_DIR PBP_DIR FLAGS_PKL
"""
import sys, pickle, warnings, re, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
LAB, REPO, PBP, FLAGS = sys.argv[1:5]; RAW = LAB + '/raw'
BAND = {"QB": (13, 28), "RB": (25, 45), "WR": (30, 55), "TE": (10, 20)}; W = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}
USE_LINE = {"QB": 17.0, "RB": 12.0, "WR": 11.0, "TE": 8.0}; LINE = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}
KEY_POS = {"usage": {"QB", "RB", "WR"}, "usage_up": {"QB", "WR"}, "matchup": {"QB", "WR"}, "total": {"QB", "WR", "TE"}, "legs": {"QB"}, "i10": {"RB"}}
POS = list(BAND); SEASONS = [2022, 2023, 2024, 2025]; rng = np.random.default_rng(7)

D = pd.read_pickle(LAB + '/D.pkl').copy(); P = pickle.load(open(LAB + '/preds.pkl', 'rb'))
D['ours'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0)
D = D[D.season.isin(SEASONS) & D.position.isin(POS) & D.ours.notna()].copy().sort_values(['player_id', 'season', 'week'])
g = D.groupby(['player_id', 'season'])
D['x3'] = g.xfp.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean()); D['xs'] = g.xfp.transform(lambda s: s.shift(1).expanding().mean()); D['gp'] = g.cumcount()
D['qr'] = D.rush_yd * .1 + D.rush_td * 6; D['qrs'] = D.groupby(['player_id', 'season']).qr.transform(lambda s: s.shift(1).expanding().mean())
ids = pd.read_csv(RAW + '/db_playerids.csv', low_memory=False)[['gsis_id', 'sleeper_id']].dropna(); ids['sleeper_id'] = pd.to_numeric(ids.sleeper_id, errors='coerce'); ids = ids[ids.sleeper_id.notna()]
s2g = dict(zip(ids.sleeper_id.astype(int).astype(str), ids.gsis_id.astype(str)))
A = pd.concat([pd.read_csv(f'{REPO}/data/archive/sleeper-proj-{y}.csv.gz').assign(season=y) for y in SEASONS]); A = A[A.pos.isin(POS)].copy()
A['player_id'] = A.sleeper_id.astype(str).map(s2g); print(f"archive rows QB/RB/WR/TE {len(A)}, with an nflverse id {A.player_id.notna().sum()}")
A = A.dropna(subset=['player_id']).drop_duplicates(['season', 'week', 'player_id'])
ST = pd.concat([pd.read_csv(f'{RAW}/stats_{y}.csv', low_memory=False) for y in SEASONS]); ST = ST[(ST.season_type == 'REG') & ST.position.isin(POS)]
ST['fin'] = ST.groupby(['season', 'week', 'position']).fantasy_points_ppr.rank(ascending=False, method='first'); fin = ST.set_index(['season', 'week', 'player_id']).fin
played = set(zip(ST.season, ST.week, ST.player_id))
INJ = pd.concat([pd.read_csv(f'{RAW}/inj_{y}.csv', low_memory=False) for y in SEASONS]); INJ = INJ[(INJ.game_type == 'REG') & INJ.position.isin(POS)]
rep = INJ.dropna(subset=['report_status']).drop_duplicates(['season', 'week', 'gsis_id'], keep='last').set_index(['season', 'week', 'gsis_id']).report_status
gm = pd.read_pickle(LAB + '/games.pkl'); gm = gm[gm.game_type == 'REG']; opp_of, imp = {}, {}
for r in gm.itertuples():
    opp_of[(r.season, r.week, r.home_team)] = r.away_team; opp_of[(r.season, r.week, r.away_team)] = r.home_team
    if pd.notna(r.spread_line) and pd.notna(r.total_line): imp[(r.season, r.week, r.home_team)] = (r.total_line + r.spread_line) / 2; imp[(r.season, r.week, r.away_team)] = (r.total_line - r.spread_line) / 2

# ---- when was Sleeper's archived number set? ----
print("\n=== 0. Does the archived Sleeper number already know who sat? ===")
sl = A.set_index(['season', 'week', 'player_id']).pts_ppr
prev = {}   # each player's archived number the week before, for scale
for stt in ['Out', 'Doubtful', 'Questionable']:
    k = [(s, w, p) for (s, w, p), v in rep.items() if v == stt]
    sat = [x for x in k if x not in played]; pl = [x for x in k if x in played]
    f = lambda xs: (np.mean([x in sl.index for x in xs]) * 100 if xs else np.nan, np.mean([sl.get(x, 0.0) for x in xs]) if xs else np.nan)
    a, b = f(sat), f(pl)
    # the same players' archived number in their last game played that season
    base = []
    for (s, w, p) in sat:
        h = A[(A.player_id == p) & (A.season == s) & (A.week < w)]
        h = h[[(s, ww, p) in played for ww in h.week]]
        if len(h): base.append(h.sort_values('week').pts_ppr.iloc[-1])
    print(f"{stt:12s} and did not play: {len(sat):4d}; Sleeper has a number above 0 for {a[0]:.0f}%, average {a[1]:.1f} (their last played week averaged {np.mean(base) if base else float('nan'):.1f}) | played: {len(pl):4d}; has a number {b[0]:.0f}%, average {b[1]:.1f}")
nostat = A[[(s, w, p) not in played for s, w, p in zip(A.season, A.week, A.player_id)]]
print(f"archive rows for players with no stat line that week: {len(nostat)} of {len(A)} ({100 * len(nostat) / len(A):.1f}%), average projection {nostat.pts_ppr.mean():.1f}; of those projected 8+: {int((nostat.pts_ppr >= 8).sum())}")

# ---- candidates: everyone who played (not Out / Doubtful) + everyone Sleeper projected who had no stat line ----
C = D[[rep.get((s, w, p), '') not in ('Out', 'Doubtful') for s, w, p in zip(D.season, D.week, D.player_id)]][['season', 'week', 'player_id', 'player_display_name', 'position', 'team', 'opp', 'ours', 'ppr', 'x3', 'xs', 'gp', 'qrs']].copy()
C['sat'] = False; C['sl'] = [sl.get(k, np.nan) for k in zip(C.season, C.week, C.player_id)]
last = D[['season', 'week', 'player_id', 'player_display_name', 'position', 'team', 'ours', 'xfp', 'qr']]
byp = {k: v for k, v in last.groupby(['player_id', 'season'])}
ex = []
for r in nostat.itertuples():
    if rep.get((r.season, r.week, r.player_id), '') in ('Out', 'Doubtful'): continue
    h = byp.get((r.player_id, r.season)); hs = h[h.week < r.week] if h is not None else None
    rec = hs[hs.week >= r.week - 4] if hs is not None else None
    tm = {'LAR': 'LA'}.get(r.team, r.team)
    ex.append(dict(season=r.season, week=r.week, player_id=r.player_id, player_display_name=(hs.player_display_name.iloc[-1] if hs is not None and len(hs) else str(r.sleeper_id)), position=r.pos, team=tm,
                   opp=opp_of.get((r.season, r.week, tm)), ours=(rec.ours.iloc[-1] if rec is not None and len(rec) else np.nan), ppr=0.0, x3=(hs.xfp.tail(3).mean() if hs is not None and len(hs) else np.nan),
                   xs=(hs.xfp.mean() if hs is not None and len(hs) else np.nan), gp=(len(hs) if hs is not None else 0), qrs=(hs.qr.mean() if hs is not None and len(hs) else np.nan), sat=True, sl=r.pts_ppr))
C = pd.concat([C, pd.DataFrame(ex)], ignore_index=True)
w = C.position.map(W)
C['blend'] = np.where(C.ours.notna() & C.sl.notna(), C.sl + w * (C.ours - C.sl), np.where(C.sl.notna(), C.sl, C.ours))
C['wk'] = C.season * 100 + C.week
C['fin'] = [fin.get(k, np.nan) for k in zip(C.season, C.week, C.player_id)]; C['usable'] = (C.fin <= C.position.map(LINE)) & ~C.sat
print(f"\ncandidates {len(C)} ({int(C.sat.sum())} projected by Sleeper with no stat line, counted as 0); Sleeper number missing for {100 * C.sl.isna().mean():.1f}% of players who played")
pl = C[~C.sat & C.sl.notna() & C.ours.notna()]
print("accuracy on players who played and have both numbers (MAE / correlation with points):", {k: (round((pl.ppr - pl[k]).abs().mean(), 2), round(np.corrcoef(pl.ppr, pl[k])[0, 1], 3)) for k in ['ours', 'sl', 'blend']}, 'n', len(pl))

def run(col, label):
    c = C[C[col].notna()].copy(); c['pred'] = c[col]; c['rk'] = c.groupby(['season', 'week', 'position']).pred.rank(ascending=False, method='first')
    c['inband'] = [BAND[p][0] <= r <= BAND[p][1] for p, r in zip(c.position, c.rk)]; c['beat'] = c.ppr >= c.pred.round(1)
    print(f"\n=== {label} ===")
    for p in POS:
        d = c[c.position == p]; b = d[d.inband]; ab = d[d.rk < BAND[p][0]]; wd = BAND[p][1] - BAND[p][0] + 1; be = d[(d.rk > BAND[p][1]) & (d.rk <= BAND[p][1] + wd)]
        third = np.array_split(np.arange(BAND[p][0], BAND[p][1] + 1), 3)
        th = "  thirds: " + " / ".join(f"{p}{t[0]}-{t[-1]} {100 * d[d.rk.isin(t)].usable.mean():.0f}%" for t in third)
        print(f"{p}: band usable {100 * b.usable.mean():5.1f}% (n {len(b)}, scored {b.ppr.mean():.2f} vs {b.pred.mean():.2f}, sat {100 * b.sat.mean():.1f}%) | above {100 * ab.usable.mean():.0f}% | below {100 * be.usable.mean():.0f}% |{th} | by season " + " ".join(f"{100 * b[b.season == s].usable.mean():.0f}" for s in SEASONS))
    L = c[c.inband].copy(); print(f"all listed: n {len(L)} usable {100 * L.usable.mean():.1f}%  scored {L.ppr.mean():.2f} vs projected {L.pred.mean():.2f}  beat {100 * L.beat.mean():.0f}%  no stat line {100 * L.sat.mean():.1f}%")
    return c, L
c1, L1 = run('ours', '1a. ours alone, same candidate pool (for comparison)')
c2, L2 = run('sl', '1b. Sleeper alone')
c3, L = run('blend', '1c. THE BLEND (what the live list ranks on)')
q = L[[rep.get(k, '') == 'Questionable' for k in zip(L.season, L.week, L.player_id)]]; nq = L.drop(q.index)
print(f"listed and Questionable: n {len(q)} usable {100 * q.usable.mean():.1f}% (no stat line {100 * q.sat.mean():.0f}%) vs the rest {100 * nq.usable.mean():.1f}% -> ratio {q.usable.mean() / nq.usable.mean():.2f}")

# ---- reasons on the blend list ----
al = ST.groupby(['season', 'position', 'opponent_team', 'week']).fantasy_points_ppr.sum().reset_index(); mu = {}
for (s, p), a in al.groupby(['season', 'position']):
    for wk in range(2, 19):
        m = a[a.week < wk].groupby('opponent_team').fantasy_points_ppr.mean()
        if len(m):
            r = m.rank(ascending=False, method='first')
            for t in m.index: mu[(s, p, t, wk)] = r[t]
ir = pd.Series(imp).rename('imp').reset_index(); ir.columns = ['season', 'week', 'team', 'imp']; ir['rk'] = ir.groupby(['season', 'week']).imp.rank(ascending=False, method='first'); irk = ir.set_index(['season', 'week', 'team']).rk
L['usage'] = L.x3 >= L.position.map(USE_LINE); L['usage_up'] = (L.gp >= 5) & (L['x3'] - L['xs'] >= 3)
L['matchup'] = [mu.get((s, p, o, wk), 99) <= 8 for s, p, o, wk in zip(L.season, L.position, L.opp, L.week)]; L['total'] = [irk.get((s, wk, t), 99) <= 8 for s, wk, t in zip(L.season, L.week, L.team)]
L['legs'] = (L.position == 'QB') & (L.qrs >= 4)
use = ["season", "season_type", "week", "posteam", "play_type", "yardline_100", "rusher_player_id", "qb_kneel", "qb_scramble", "two_point_attempt"]; posmap = ST.drop_duplicates('player_id').set_index('player_id').position; i10 = set()
for y in SEASONS:
    qd = pd.read_csv(f'{PBP}/pbp_{y}.csv.gz', usecols=use, low_memory=False)
    qd = qd[(qd.season_type == 'REG') & qd.posteam.notna() & (qd.two_point_attempt != 1) & (qd.play_type == 'run') & qd.rusher_player_id.notna() & (qd.qb_kneel != 1) & (qd.qb_scramble != 1) & (qd.yardline_100 <= 10)]; qd = qd[qd.rusher_player_id.map(posmap) == 'RB']
    for wk in range(2, 19):
        rec = qd[(qd.week < wk) & (qd.week >= wk - 3)].groupby('rusher_player_id').size().rename('r').to_frame(); rec['s'] = qd[qd.week < wk].groupby('rusher_player_id').size()
        i10 |= {(y, wk, pid) for pid, r in rec.sort_values(['r', 's'], ascending=False).head(15).r.items() if r >= 3}
L['i10'] = [(s, wk, p) in i10 for s, wk, p in zip(L.season, L.week, L.player_id)]
from sklearn.linear_model import LogisticRegression
L['exp'] = np.nan
for p in POS:
    m = LogisticRegression(C=1e6, max_iter=1000).fit(L.loc[L.position == p, ['pred']], L.loc[L.position == p, 'usable']); L.loc[L.position == p, 'exp'] = m.predict_proba(L.loc[L.position == p, ['pred']])[:, 1]
L['res'] = L.usable.astype(float) - L.exp; L['dpt'] = L.ppr - L.pred
print("\n=== 2. Reasons on the blend list: with minus without at the same blend projection (points of usable rate; 90% range, weeks resampled) ===")
def diff(base, k):
    a, b = base[base[k]], base[~base[k]]; wkk = sorted(base.wk.unique()); ga = a.groupby('wk').res.agg(['sum', 'count']).reindex(wkk).fillna(0); gb = b.groupby('wk').res.agg(['sum', 'count']).reindex(wkk).fillna(0)
    ix = rng.integers(0, len(wkk), (1000, len(wkk))); dv = ga['sum'].values[ix].sum(1) / np.maximum(1, ga['count'].values[ix].sum(1)) - gb['sum'].values[ix].sum(1) / np.maximum(1, gb['count'].values[ix].sum(1))
    lo, hi = np.percentile(dv, [5, 95]); sd = sum(1 for s in SEASONS if len(a[a.season == s]) and a[a.season == s].res.mean() > b[b.season == s].res.mean())
    return f"n {len(a):5d}  usable {100 * a.usable.mean():5.1f}% (projection says {100 * a.exp.mean():5.1f}%)  gain {100 * (a.res.mean() - b.res.mean()):+5.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]  ahead in {sd} of 4 seasons  points {a.dpt.mean() - b.dpt.mean():+.2f}"
for k in ['usage', 'usage_up', 'matchup', 'total', 'legs', 'i10']:
    base = L[L.position == 'QB'] if k == 'legs' else L[L.position == 'RB'] if k == 'i10' else L
    print(f"{k:9s} every position:     {diff(base, k)}")
    kp = base[base.position.isin(KEY_POS[k])]; rest = base[~base.position.isin(KEY_POS[k])]
    if len(rest): print(f"{'':9s} kept positions ({'/'.join(sorted(KEY_POS[k]))}): {diff(kp, k)}\n{'':9s} trimmed positions:   {diff(rest, k)}")
L['n_all'] = L[['usage', 'usage_up', 'matchup', 'total', 'legs', 'i10']].sum(1)
L['n_trim'] = sum((L[k] & L.position.isin(KEY_POS[k])).astype(int) for k in KEY_POS)
for col, lab in [('n_all', 'old rule (every position)'), ('n_trim', 'trimmed rule (Patch 103)')]:
    print(f"reasons counted, {lab}: " + " | ".join(f"{n}{'+' if n == 3 else ''}: {100 * d.usable.mean():.1f}% of {len(d)} (projection says {100 * d.exp.mean():.1f}%)" for n, d in [(n, L[L[col] == n] if n < 3 else L[L[col] >= 3]) for n in [0, 1, 2, 3]]))
L.to_pickle('listed_blend.pkl')
