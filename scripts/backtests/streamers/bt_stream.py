"""Streamers backtest (Dec 10 2026). The live pick rule replayed on 2022-2025 (+ 2026 Weeks 1-13) with the site's own
weekly model fit walk-forward (each season's projections come from a model fit only on earlier seasons; td_lab, pl_base.py
'base' = ridge + boosting 50/50, PPR, QBs on 4-pt passing TDs). Ours only: no archived Sleeper projections, so this is
not the exact blend the live list ranks on.
Limits: only player-weeks that were played are in the lab file, so a listed player who sat is missing (live he'd count as
a miss); owned % tiers can't be tested (no history); riser and i10 need the report's inputs and aren't replayed.
"""
import sys, numpy as np, pandas as pd
D = pd.read_pickle('/home/claude/td_lab/D.pkl'); T = pd.read_pickle('/home/claude/td_lab/td_preds.pkl')
D = D.loc[T.index].copy(); D['proj'] = T['base']
D = D[D.position.isin(['QB', 'RB', 'WR', 'TE']) & D.proj.notna()].copy()
BAND = {'QB': (13, 28), 'RB': (25, 45), 'WR': (30, 55), 'TE': (10, 20)}
LINE = {'QB': 12, 'RB': 24, 'WR': 36, 'TE': 12}
USE = {'QB': 17, 'RB': 12, 'WR': 11, 'TE': 8}
FLOOR = {'QB': 10, 'RB': 6, 'WR': 5, 'TE': 5}
k = ['season', 'week', 'position']
D['rk'] = D.groupby(k).proj.rank(ascending=False, method='first')
D['fin'] = D.groupby(k).ppr.rank(ascending=False, method='first')
D['usable'] = D.fin <= D.position.map(LINE)
D['beat'] = D.ppr >= D.proj
# --- reason keys, all from information before kickoff
D['k_usage'] = D.xfp_l3 >= D.position.map(USE)
D['k_usage_up'] = (D.xfp_l3 - D.xfp_std >= 3) & (D.games_played_std >= 5)
# opponent's PPR allowed per game to the position this season, before this week; rank 1 = most
A = D.groupby(['season', 'week', 'opponent_team', 'position']).ppr.sum().rename('pts').reset_index()
A = A.sort_values(['season', 'opponent_team', 'position', 'week'])
A['allowed'] = A.groupby(['season', 'opponent_team', 'position']).pts.transform(lambda s: s.shift(1).expanding().mean())
# the rank must use every defense's number as of this week: carry each defense's last value forward to the week
weeks = D[['season', 'week']].drop_duplicates()
rows = []
for (s, w) in weeks.itertuples(index=False):
    a = A[(A.season == s) & (A.week < w)]
    if a.empty: continue
    per = a.groupby(['opponent_team', 'position']).pts.mean().reset_index()
    per['mu_rk'] = per.groupby('position').pts.rank(ascending=False, method='min')
    per['season'], per['week'] = s, w
    rows.append(per)
M = pd.concat(rows)[['season', 'week', 'opponent_team', 'position', 'mu_rk']]
D = D.merge(M, on=['season', 'week', 'opponent_team', 'position'], how='left').set_axis(D.index)
D['k_matchup'] = D.mu_rk <= 8
it = D.groupby(['season', 'week', 'team']).implied_team_total.first().reset_index()
it['imp_rk'] = it.groupby(['season', 'week']).implied_team_total.rank(ascending=False, method='min')
D = D.merge(it[['season', 'week', 'team', 'imp_rk']], on=['season', 'week', 'team'], how='left').set_axis(D.index)
D['k_total'] = D.imp_rk <= 8
D = D.sort_values(['player_id', 'season', 'week'])
D['rushpts'] = D.rushing_yards.fillna(0) * 0.1 + D.rushing_tds.fillna(0) * 6
D['qrush'] = D.groupby(['player_id', 'season']).rushpts.transform(lambda s: s.shift(1).expanding().mean())
D['k_legs'] = (D.position == 'QB') & (D.qrush >= 4)
KEYS = ['k_usage', 'k_usage_up', 'k_matchup', 'k_total', 'k_legs']
D['band'] = [BAND[p][0] <= r <= BAND[p][1] for p, r in zip(D.position, D.rk)]
H = D[D.season <= 2025]; L = D[D.season == 2026]

def pct(x): return f"{100 * x:.0f}%"
print("1) USABLE RATE BY PROJECTED RANK (2022-2025; 2026 Weeks 1-13 in brackets). Usable = QB1 / RB2 / WR3 / TE1 finish.")
CUTS = {'QB': [1, 7, 13, 19, 25, 29, 37], 'RB': [1, 13, 25, 33, 41, 46, 61], 'WR': [1, 19, 30, 38, 46, 56, 71], 'TE': [1, 6, 10, 14, 18, 21, 31]}
for p, c in CUTS.items():
    out = []
    for lo, hi in zip(c[:-1], c[1:]):
        g = H[(H.position == p) & (H.rk >= lo) & (H.rk < hi)]; g2 = L[(L.position == p) & (L.rk >= lo) & (L.rk < hi)]
        tag = '*' if BAND[p][0] <= lo <= BAND[p][1] else ' '
        out.append(f"{tag}{p}{lo}-{hi - 1}: {pct(g.usable.mean())} [{pct(g2.usable.mean())}] proj {g.proj.mean():.1f} act {g.ppr.mean():.1f}")
    print('   ' + ' | '.join(out))
print("   (* = inside the live band)")

B = H[H.band]; B2 = L[L.band]
print(f"\n2) THE LIST ITSELF (players inside the band): 2022-25 {len(B)} player-weeks, usable {pct(B.usable.mean())}, "
      f"points {B.ppr.mean():.2f} vs projected {B.proj.mean():.2f}, beat projection {pct(B.beat.mean())}; "
      f"2026 W1-13 {len(B2)}: usable {pct(B2.usable.mean())}, {B2.ppr.mean():.2f} vs {B2.proj.mean():.2f}")
for p in BAND:
    g = B[B.position == p]; g2 = B2[B2.position == p]
    print(f"   {p}: usable {pct(g.usable.mean())} [{pct(g2.usable.mean())}], {g.ppr.mean():.1f} vs {g.proj.mean():.1f} proj")

print("\n3) DOES EACH REASON ADD ANYTHING BEYOND THE PROJECTION? (inside the band, 2022-2025)")
print("   Expected usable rate for each player = the usable rate of band players at the same position and projected rank")
print("   (rank buckets of 4, fit on the other seasons). Excess = actual - expected, with the season-by-season signs.")
def expected(df):
    df = df.copy(); df['rb'] = (df.rk // 4).astype(int); e = pd.Series(index=df.index, dtype=float)
    for s in df.season.unique():
        tr = df[df.season != s]; te = df[df.season == s]
        m = tr.groupby(['position', 'rb']).usable.mean()
        e.loc[te.index] = [m.get((p, r), np.nan) for p, r in zip(te.position, te.rb)]
    return e
B = B.copy(); B['exp'] = expected(B); B['res'] = B.ppr - B.proj
for kk in KEYS + ['none']:
    m = ~B[KEYS].any(axis=1) if kk == 'none' else B[kk]
    g = B[m]
    if len(g) < 30: print(f"   {kk:11s} n {len(g)} (too few)"); continue
    ex = (g.usable - g.exp).mean(); res_k = g.res.mean(); res_o = B[~m].res.mean()
    signs = ''.join('+' if (B[m & (B.season == s)].usable - B[m & (B.season == s)].exp).mean() > 0 else '-' for s in range(2022, 2026))
    # bootstrap over weeks for the excess usable rate
    wk = g.groupby(['season', 'week']); keys_ = list(wk.groups); rng = np.random.default_rng(7); bs = []
    arr = {kw: (grp.usable - grp.exp).values for kw, grp in wk}
    for _ in range(1000):
        pick = rng.integers(0, len(keys_), len(keys_)); v = np.concatenate([arr[keys_[i]] for i in pick]); bs.append(v.mean())
    lo, hi = np.percentile(bs, [5, 95])
    print(f"   {kk:11s} n {len(g):5d}  usable {pct(g.usable.mean())} vs expected {pct(g.exp.mean())}: excess {100 * ex:+.1f} pts [{100 * lo:+.1f}, {100 * hi:+.1f}]"
          f"  seasons {signs}  points vs proj {res_k:+.2f} (others {res_o:+.2f})")
# by position for the keys that matter
print("   by position (excess usable, n):")
for kk in KEYS:
    s = []
    for p in BAND:
        g = B[B[kk] & (B.position == p)]
        if len(g) >= 30: s.append(f"{p} {100 * (g.usable - g.exp).mean():+.1f} ({len(g)})")
    print(f"     {kk:11s} " + ' | '.join(s))

# --- "If he sits": starter = most snaps over his last 3 games at the position (QB/RB/TE 1st, WR top 3); backup = next
print("\n4) IF HE SITS (2022-2025): starter on the final injury report as Questionable / Doubtful / Out; his backup")
inj = pd.concat([pd.read_csv(f'/tmp/sct/rawtbd/inj_{y}.csv', low_memory=False) for y in range(2022, 2026)])
inj = inj[inj.game_type == 'REG'][['season', 'week', 'gsis_id', 'report_status']].dropna()
inj = inj[inj.report_status.isin(['Questionable', 'Doubtful', 'Out'])]
st = {(s, w, g): r for s, w, g, r in inj.itertuples(index=False)}
# roles from the PREVIOUS week's played rows (who was the starter coming in)
Dall = pd.read_pickle('/home/claude/td_lab/D.pkl'); Dall = Dall[Dall.position.isin(['QB', 'RB', 'WR', 'TE'])]
played = set(zip(Dall.season, Dall.week, Dall.player_id))
Dall = Dall.sort_values(['player_id', 'season', 'week'])
res = []
for (s, w), g in Dall[(Dall.season >= 2022) & (Dall.season <= 2025)].groupby(['season', 'week']):
    prev = Dall[(Dall.season == s) & (Dall.week < w) & (Dall.week >= w - 3)]
    if prev.empty: continue
    sn = prev.groupby(['team', 'position', 'player_id']).offense_pct.mean().reset_index().sort_values('offense_pct', ascending=False)
    for (tm, pos), q in sn.groupby(['team', 'position']):
        ids = list(q.player_id)
        n_st = 3 if pos == 'WR' else 1
        if len(ids) <= n_st: continue
        starters, backup = ids[:n_st], ids[n_st]
        hurt = [x for x in starters if st.get((s, w, x))]
        if not hurt: continue
        sid = hurt[0]
        b = D[(D.season == s) & (D.week == w) & (D.player_id == backup)]
        sat = (s, w, sid) not in played
        if b.empty:
            res.append(dict(season=s, pos=pos, status=st[(s, w, sid)], sat=sat, played=False, usable=False, proj=np.nan, ppr=0.0, listed=None)); continue
        r = b.iloc[0]
        res.append(dict(season=s, pos=pos, status=st[(s, w, sid)], sat=sat, played=True, usable=bool(r.usable), proj=r.proj, ppr=r.ppr, listed=r.proj >= FLOOR[pos]))
R = pd.DataFrame(res)
print(f"   {len(R)} starter-weeks flagged; the backup played in {pct(R.played.mean())} (sat: {pct(R[R.sat].played.mean())}, played: {pct(R[~R.sat].played.mean())})")
for lab, m in (('starter sat', R.sat), ('starter played', ~R.sat)):
    g = R[m & R.played]; gl = g[g.listed == True]
    print(f"   {lab:15s}: backups who played {len(g)}, usable {pct(g.usable.mean())}; over the projection floor (listed) {len(gl)}: usable {pct(gl.usable.mean())}, {gl.ppr.mean():.1f} vs {gl.proj.mean():.1f} proj")
for st_ in ['Out', 'Doubtful', 'Questionable']:
    g = R[(R.status == st_) & R.played & (R.listed == True)]
    print(f"   starter {st_:12s}: listed backups {len(g)}, starter sat {pct(R[(R.status == st_)].sat.mean())}, usable {pct(g.usable.mean())}")
for p in BAND:
    g = R[(R.pos == p) & R.played & (R.listed == True) & R.sat]
    if len(g): print(f"   {p} listed backups, starter sat: {len(g)}, usable {pct(g.usable.mean())}")
