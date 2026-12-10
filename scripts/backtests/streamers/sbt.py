"""Brief 21 part B: backtest of the Streamers pick rule, its reason keys and the "If he sits" plays.
Walk-forward: every projection for season S comes from models fit on seasons before S (proj_lab, the site's recipe,
"base"). Ours alone (no archived Sleeper projections here), PPR with 4-point passing TDs. 2022-2025.
Usage: python3 sbt.py PROJ_LAB_DIR PBP_DIR FLAGS_PKL
"""
import sys, pickle, warnings, re, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
LAB, PBP, FLAGS = sys.argv[1], sys.argv[2], sys.argv[3]
RAW = LAB + '/raw'
BAND = {"QB": (13, 28), "RB": (25, 45), "WR": (30, 55), "TE": (10, 20)}
USE_LINE = {"QB": 17.0, "RB": 12.0, "WR": 11.0, "TE": 8.0}
FLOOR = {"QB": 10.0, "RB": 6.0, "WR": 5.0, "TE": 5.0}
LINE = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}
POS = list(BAND); SEASONS = [2022, 2023, 2024, 2025]
rng = np.random.default_rng(7)

D = pd.read_pickle(LAB + '/D.pkl').copy(); P = pickle.load(open(LAB + '/preds.pkl', 'rb'))
D['pred'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0)
D = D[D.season.isin(SEASONS) & D.position.isin(POS) & D.pred.notna()].copy()
D = D.sort_values(['player_id', 'season', 'week'])
g = D.groupby(['player_id', 'season'])
D['x3'] = g.xfp.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
D['xs'] = g.xfp.transform(lambda s: s.shift(1).expanding().mean())
D['gp'] = g.cumcount()
D['qr'] = (D.rush_yd * .1 + D.rush_td * 6); D['qrs'] = D.groupby(['player_id', 'season']).qr.transform(lambda s: s.shift(1).expanding().mean())

# box scores: every player at the position (for finishing ranks and points allowed)
ST = pd.concat([pd.read_csv(f'{RAW}/stats_{y}.csv', low_memory=False) for y in SEASONS])
ST = ST[(ST.season_type == 'REG') & ST.position.isin(POS)]
ST['fin'] = ST.groupby(['season', 'week', 'position']).fantasy_points_ppr.rank(ascending=False, method='first')
fin = ST.set_index(['season', 'week', 'player_id']).fin
played = set(zip(ST.season, ST.week, ST.player_id))
team_weeks = set(zip(ST.season, ST.week, ST.team))
al = ST.groupby(['season', 'position', 'opponent_team', 'week']).fantasy_points_ppr.sum().reset_index().sort_values('week')
al['mu'] = al.groupby(['season', 'position', 'opponent_team']).fantasy_points_ppr.transform(lambda s: s.shift(1).expanding().mean())
# a defense's rank before week w = rank of its mean over its games so far, among every defense, as of that week
mu_rows = []
for (s, p), a in al.groupby(['season', 'position']):
    for w in range(2, 19):
        m = a[a.week < w].groupby('opponent_team').fantasy_points_ppr.mean()
        if len(m): 
            r = m.rank(ascending=False, method='first')
            mu_rows += [(s, p, t, w, m[t], r[t]) for t in m.index]
MU = pd.DataFrame(mu_rows, columns=['season', 'position', 'opp', 'week', 'mu', 'mu_rk']).set_index(['season', 'position', 'opp', 'week'])

# injury report (final status of the week)
INJ = pd.concat([pd.read_csv(f'{RAW}/inj_{y}.csv', low_memory=False) for y in SEASONS])
INJ = INJ[(INJ.game_type == 'REG') & INJ.position.isin(POS)]
rep = INJ.dropna(subset=['report_status']).drop_duplicates(['season', 'week', 'gsis_id'], keep='last').set_index(['season', 'week', 'gsis_id']).report_status
D['rep'] = [rep.get((s, w, p), '') for s, w, p in zip(D.season, D.week, D.player_id)]

# candidates: everyone who played and was not listed Out / Doubtful, plus Questionable players who then sat (scored 0);
# a sitter's projection = his own most recent walk-forward projection that season (last 4 weeks), same team
C = D[~D.rep.isin(['Out', 'Doubtful'])][['season', 'week', 'player_id', 'player_display_name', 'position', 'team', 'opp', 'pred', 'ppr', 'x3', 'xs', 'gp', 'qrs', 'implied_team_total', 'rep']].copy()
C['sat'] = False
last = D[['season', 'week', 'player_id', 'player_display_name', 'position', 'team', 'pred', 'xfp', 'gp', 'qr']].copy()
sit = []
gm = pd.read_pickle(LAB + '/games.pkl'); gm = gm[gm.game_type == 'REG']
opp_of = {}
imp = {}
for r in gm.itertuples():
    opp_of[(r.season, r.week, r.home_team)] = r.away_team; opp_of[(r.season, r.week, r.away_team)] = r.home_team
    if pd.notna(r.spread_line) and pd.notna(r.total_line):
        imp[(r.season, r.week, r.home_team)] = (r.total_line + r.spread_line) / 2; imp[(r.season, r.week, r.away_team)] = (r.total_line - r.spread_line) / 2
for (s, w, pid), stt in rep.items():
    if stt != 'Questionable' or (s, w, pid) in played: continue
    h = last[(last.player_id == pid) & (last.season == s) & (last.week < w) & (last.week >= w - 4)]
    if not len(h): continue
    h0 = h.iloc[-1]; hs = last[(last.player_id == pid) & (last.season == s) & (last.week < w)]
    if (s, w, h0.team) not in opp_of: continue
    sit.append(dict(season=s, week=w, player_id=pid, player_display_name=h0.player_display_name, position=h0.position, team=h0.team, opp=opp_of[(s, w, h0.team)],
                    pred=h0.pred, ppr=0.0, x3=hs.xfp.tail(3).mean(), xs=hs.xfp.mean(), gp=len(hs), qrs=hs.qr.mean(), implied_team_total=imp.get((s, w, h0.team)), rep='Questionable', sat=True))
C = pd.concat([C, pd.DataFrame(sit)], ignore_index=True)
C['rk'] = C.groupby(['season', 'week', 'position']).pred.rank(ascending=False, method='first')
C['fin'] = [fin.get((s, w, p), np.nan) for s, w, p in zip(C.season, C.week, C.player_id)]
C['usable'] = (C.fin <= C.position.map(LINE)) & ~C.sat
C['beat'] = C.ppr >= C.pred.round(1)
C['wk'] = C.season * 100 + C.week
C['inband'] = [BAND[p][0] <= r <= BAND[p][1] for p, r in zip(C.position, C.rk)]
print(f"candidates {len(C)} player-weeks ({int(C.sat.sum())} Questionable players who sat, counted as 0), {C.wk.nunique()} weeks, seasons {SEASONS}")

def line(d):
    return f"n {len(d):5d}  usable {100 * d.usable.mean():5.1f}%  scored {d.ppr.mean():5.2f} vs projected {d.pred.mean():5.2f}  beat projection {100 * d.beat.mean():4.1f}%  sat {100 * d.sat.mean():4.1f}%"

print("\n=== 1. The pick rule: usable rate by projected rank slice (the listed band is marked) ===")
SL = {"QB": [(1, 6), (7, 12), (13, 18), (19, 23), (24, 28), (29, 34)], "RB": [(1, 12), (13, 24), (25, 31), (32, 38), (39, 45), (46, 55), (56, 66)],
      "WR": [(1, 12), (13, 24), (25, 29), (30, 38), (39, 47), (48, 55), (56, 65), (66, 80)], "TE": [(1, 5), (6, 9), (10, 13), (14, 17), (18, 20), (21, 26), (27, 32)]}
for p in POS:
    c = C[C.position == p]
    print(f"{p}: usable = top {LINE[p]} finish; band {BAND[p][0]}-{BAND[p][1]}")
    for lo, hi in SL[p]:
        d = c[(c.rk >= lo) & (c.rk <= hi)]; mark = '  <- listed' if BAND[p][0] <= lo and hi <= BAND[p][1] else ''
        print(f"   {p}{lo:>2}-{hi:<2}  {line(d)}{mark}")
    b = c[c.inband]; ab = c[c.rk < BAND[p][0]]; w = BAND[p][1] - BAND[p][0] + 1; be = c[(c.rk > BAND[p][1]) & (c.rk <= BAND[p][1] + w)]
    print(f"   band     {line(b)}\n   above    {line(ab)}\n   below    {line(be)}  (next {w} ranks)")
    print("   band by season: " + "  ".join(f"{s}: {100 * b[b.season == s].usable.mean():.0f}% of {len(b[b.season == s])}" for s in SEASONS))
L = C[C.inband].copy()
print("all listed:", line(L)); print("all listed, players who played only:", line(L[~L.sat]))

# ---- reason keys ----
L['usage'] = L.x3 >= L.position.map(USE_LINE)
L['usage_up'] = (L.gp >= 5) & (L['x3'] - L['xs'] >= 3)
mk = [MU.mu_rk.get((s, p, o, w), np.nan) for s, p, o, w in zip(L.season, L.position, L.opp, L.week)]
L['mu_rk'] = mk; L['matchup'] = L.mu_rk <= 8
ir = pd.Series(imp).rename('imp').reset_index(); ir.columns = ['season', 'week', 'team', 'imp']; ir['imp_rk'] = ir.groupby(['season', 'week']).imp.rank(ascending=False, method='first')
irk = ir.set_index(['season', 'week', 'team']).imp_rk
L['imp_rk'] = [irk.get((s, w, t), np.nan) for s, w, t in zip(L.season, L.week, L.team)]; L['total'] = L.imp_rk <= 8
L['legs'] = (L.position == 'QB') & (L.qrs >= 4)
# i10: RB carries inside the 10 over the three weeks before, 3+ and on the report's top-15 board
use = ["season", "season_type", "week", "posteam", "play_type", "yardline_100", "rusher_player_id", "qb_kneel", "qb_scramble", "two_point_attempt"]
posmap = ST.drop_duplicates('player_id').set_index('player_id').position
i10 = set()
for y in SEASONS:
    q = pd.read_csv(f'{PBP}/pbp_{y}.csv.gz', usecols=use, low_memory=False)
    q = q[(q.season_type == 'REG') & q.posteam.notna() & (q.two_point_attempt != 1) & (q.play_type == 'run') & q.rusher_player_id.notna() & (q.qb_kneel != 1) & (q.qb_scramble != 1) & (q.yardline_100 <= 10)]
    q = q[q.rusher_player_id.map(posmap) == 'RB']
    for w in range(2, 19):
        rec = q[(q.week < w) & (q.week >= w - 3)].groupby('rusher_player_id').size().rename('r').to_frame()
        rec['s'] = q[q.week < w].groupby('rusher_player_id').size()
        top = rec.sort_values(['r', 's'], ascending=False).head(15)
        i10 |= {(y, w, pid) for pid, r in top.r.items() if r >= 3}
L['i10'] = [(s, w, p) in i10 for s, w, p in zip(L.season, L.week, L.player_id)]
# riser: the report's role-riser list (rebuilt in the Scout / Weekly Report lab: role score up 8+, top 15 of the week), report weeks 7-14
fl = pd.read_pickle(FLAGS); fl = fl[fl.yr.isin(SEASONS) & (fl.d >= 8)].copy()
fl['r'] = fl.groupby(['yr', 'W']).d.rank(ascending=False, method='first'); fl = fl[fl.r <= 15]
norm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(s).lower()))
ris = {(y, W + 1, norm(n), p) for y, W, n, p in zip(fl.yr, fl.W, fl.n, fl.pos)}
L['riser'] = [(s, w, norm(n), p) in ris for s, w, n, p in zip(L.season, L.week, L.player_display_name, L.position)]
L['riser_ok'] = L.week.between(7, 14)

# expected usable rate from the projection alone (per position, logistic on projection, fit on the listed players)
from sklearn.linear_model import LogisticRegression
L['exp'] = np.nan
for p in POS:
    c = C[(C.position == p) & C.inband]
    m = LogisticRegression(C=1e6, max_iter=1000).fit(c[['pred']], c.usable)
    L.loc[L.position == p, 'exp'] = m.predict_proba(L.loc[L.position == p, ['pred']])[:, 1]
L['res'] = L.usable.astype(float) - L.exp; L['dpt'] = L.ppr - L.pred
def boot(d, col, n=1000):
    wk = d.groupby('wk')[col].agg(['sum', 'count']); idx = rng.integers(0, len(wk), (n, len(wk)))
    v = wk['sum'].values[idx].sum(1) / np.maximum(1, wk['count'].values[idx].sum(1)); return np.percentile(v, [5, 95])
print("\n=== 2. Reason keys among listed players: with the key vs the same projection without it ===")
print("usable minus expected = usable rate minus what his projection alone predicts (logistic per position); 90% range from resampling weeks")
for k in ['riser', 'usage', 'usage_up', 'matchup', 'total', 'legs', 'i10']:
    base = L[L.riser_ok] if k == 'riser' else L[L.week >= 2] if k in ('matchup',) else L
    if k == 'legs': base = base[base.position == 'QB']
    if k == 'i10': base = base[base.position == 'RB']
    a, b = base[base[k]], base[~base[k]]
    wkk = sorted(base.wk.unique()); ga = a.groupby('wk').res.agg(['sum', 'count']).reindex(wkk).fillna(0); gb = b.groupby('wk').res.agg(['sum', 'count']).reindex(wkk).fillna(0)
    ix = rng.integers(0, len(wkk), (1000, len(wkk))); dv = ga['sum'].values[ix].sum(1) / np.maximum(1, ga['count'].values[ix].sum(1)) - gb['sum'].values[ix].sum(1) / np.maximum(1, gb['count'].values[ix].sum(1))
    dlo, dhi = np.percentile(dv, [5, 95]); sd = sum(1 for s in SEASONS if len(a[a.season == s]) and a[a.season == s].res.mean() > b[b.season == s].res.mean())
    print(f"{k:9s} WITH minus WITHOUT at the same projection: {100 * (a.res.mean() - b.res.mean()):+.1f} points of usable rate [{100 * dlo:+.1f}, {100 * dhi:+.1f}], ahead in {sd} of {len(SEASONS)} seasons; fantasy points {a.dpt.mean() - b.dpt.mean():+.2f}")
    lo, hi = boot(a, 'res'); seas = sum(1 for s in SEASONS if len(a[a.season == s]) and a[a.season == s].res.mean() > 0)
    print(f"{k:9s} with: n {len(a):5d} ({100 * len(a) / max(1, len(base)):4.1f}% of listed) usable {100 * a.usable.mean():5.1f}% (expected {100 * a.exp.mean():5.1f}%)  usable minus expected {100 * a.res.mean():+5.1f} pts [{100 * lo:+.1f}, {100 * hi:+.1f}]  points vs projection {a.dpt.mean():+.2f}  better than expected in {seas} of {len(SEASONS)} seasons"
          f" | without: n {len(b):5d} usable {100 * b.usable.mean():5.1f}% (expected {100 * b.exp.mean():5.1f}%) {100 * b.res.mean():+5.1f} pts, points vs projection {b.dpt.mean():+.2f}")
    for p in POS:
        ap = a[a.position == p]
        if len(ap) >= 40: print(f"            {p}: n {len(ap):4d} usable {100 * ap.usable.mean():5.1f}% vs expected {100 * ap.exp.mean():5.1f}%  ({100 * ap.res.mean():+.1f})  points vs projection {ap.dpt.mean():+.2f}")
L['nkeys'] = L[['usage', 'usage_up', 'matchup', 'total', 'legs', 'i10']].sum(1)
for n in [0, 1, 2, 3]:
    d = L[L.nkeys == n] if n < 3 else L[L.nkeys >= 3]
    print(f"   {n}{'+' if n == 3 else ' '} keys (riser left out): n {len(d):5d} usable {100 * d.usable.mean():5.1f}% expected {100 * d.exp.mean():5.1f}%  ({100 * d.res.mean():+.1f})")
L.to_pickle('listed.pkl'); C.to_pickle('cands.pkl')

# ---- 3. If he sits ----
print("\n=== 3. If he sits: backups behind a Questionable / Doubtful / Out starter (final injury report) ===")
# team depth before the week: each player's most recent projection in the last 4 weeks, by team and position
rows = []
Dk = D[['season', 'week', 'player_id', 'player_display_name', 'position', 'team', 'pred', 'ppr', 'xfp', 'rep']]
bykey = {k: v for k, v in Dk.groupby(['season', 'team', 'position'])}
allrep = rep
for (s, t, p), h in bykey.items():
    for w in sorted(h.week.unique()):
        if w < 3: continue
        prev = h[(h.week < w) & (h.week >= w - 4)]
        if not len(prev): continue
        depth = prev.sort_values('week').groupby('player_id').tail(1).sort_values('pred', ascending=False)
        nst = 3 if p == 'WR' else 1
        starters = depth.head(nst); bench = depth.iloc[nst:]
        cur = h[h.week == w].set_index('player_id')
        for stp in starters.itertuples():
            stt = allrep.get((s, w, stp.player_id), '')
            if stt not in ('Questionable', 'Doubtful', 'Out'): continue
            # the next man up: first bench player who is not Out / Doubtful himself
            bk = next((b for b in bench.itertuples() if allrep.get((s, w, b.player_id), '') not in ('Out', 'Doubtful')), None)
            if bk is None: continue
            sweeks = set(Dk[(Dk.player_id == stp.player_id) & (Dk.season == s)].week) | {ww for (ss, ww, pp) in [(s, x, stp.player_id) for x in range(1, w)] if (ss, ww, pp) in played}
            bprev = Dk[(Dk.player_id == bk.player_id) & (Dk.season == s) & (Dk.week < w)]
            wo = bprev[~bprev.week.isin(sweeks)]
            if bk.player_id in cur.index:
                bp, ba = float(cur.loc[bk.player_id, 'pred']), float(cur.loc[bk.player_id, 'ppr'])
            elif (s, w, bk.player_id) in played or (s, w, t) not in team_weeks: continue
            else: bp, ba = float(bk.pred), 0.0   # active on paper, no stat line: 0 and a miss, his last projection
            f = fin.get((s, w, bk.player_id), np.nan)
            rows.append(dict(season=s, week=w, wk=s * 100 + w, pos=p, team=t, starter=stp.player_display_name, st=stt, sat=(s, w, stp.player_id) not in played, backup=bk.player_display_name,
                             pred=bp, ppr=ba, usable=bool(f <= LINE[p]), n_wo=len(wo), xfp_wo=wo.xfp.mean() if len(wo) else np.nan, starter_pred=stp.pred))
B = pd.DataFrame(rows)
B['by_proj'] = B.pred >= B.pos.map(FLOOR); B['by_hist'] = (B.n_wo >= 2) & (B.xfp_wo >= 1.5 * B.pos.map(FLOOR)); B['listed'] = B.by_proj | B.by_hist
def bl(d): return f"n {len(d):4d}  usable {100 * d.usable.mean():5.1f}%  scored {d.ppr.mean():5.2f} vs projected {d.pred.mean():5.2f}" if len(d) else "n    0"
print("pairs:", len(B), "| starter sat in", f"{100 * B.sat.mean():.0f}%", "| by status:", {k: f"{100 * v:.0f}% sat" for k, v in B.groupby('st').sat.mean().items()})
for nm, d in [('listed by the rule', B[B.listed]), ('  of those: projects the floor', B[B.by_proj]), ('  of those: only the 1.5x-in-2-games clause', B[~B.by_proj & B.by_hist]), ('left off by the rule', B[~B.listed])]:
    print(f"{nm:45s} all: {bl(d)} | starter sat: {bl(d[d.sat])} | starter played: {bl(d[~d.sat])}")
for stt in ['Questionable', 'Doubtful', 'Out']:
    d = B[B.listed & (B.st == stt)]; print(f"   listed, starter {stt:12s} all: {bl(d)} | sat: {bl(d[d.sat])} | played: {bl(d[~d.sat])}")
for p in POS:
    d = B[B.listed & (B.pos == p)]; e = B[~B.listed & (B.pos == p)]
    print(f"   {p}: listed, starter sat: {bl(d[d.sat])} | starter played: {bl(d[~d.sat])} || left off, starter sat: {bl(e[e.sat])}")
for stt in ['Questionable', 'Out']:
    for p in ['RB', 'TE', 'WR']:
        d = B[(B.pos == p) & (B.st == stt)]; print(f"   {p} behind a starter listed {stt}: listed {bl(d[d.listed & d.sat])} when he sat, {bl(d[d.listed & ~d.sat])} when he played | left off {bl(d[~d.listed & d.sat])} when he sat")
# the handcuff question: left off (projects under the floor, no 2 games without him) and the starter sat
e = B[~B.listed & B.sat]; print("left off and the starter sat, by position:", {p: f"{len(e[e.pos == p])}: {100 * e[e.pos == p].usable.mean():.0f}% usable, {e[e.pos == p].ppr.mean():.1f} pts" for p in POS if len(e[e.pos == p])})
big = B[B.sat & (B.starter_pred >= B.pos.map({'QB': 16, 'RB': 13, 'WR': 12, 'TE': 9}))]
print("starter was a real starter (projected QB 16+, RB 13+, WR 12+, TE 9+) and sat:", "listed", bl(big[big.listed]), "| left off", bl(big[~big.listed]))
# alternative floors for the history clause
for mult in [1.0, 1.5, 2.0]:
    d = B[~B.by_proj & (B.n_wo >= 2) & (B.xfp_wo >= mult * B.pos.map(FLOOR))]; print(f"   history clause at {mult}x the floor (2+ games): all {bl(d)} | starter sat {bl(d[d.sat])}")
for n in [1, 2, 3]:
    d = B[~B.by_proj & (B.n_wo >= n) & (B.xfp_wo >= 1.5 * B.pos.map(FLOOR))]; print(f"   history clause, {n}+ games at 1.5x: all {bl(d)} | starter sat {bl(d[d.sat])}")
B.to_pickle('sits.pkl')
