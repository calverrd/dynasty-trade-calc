"""Brief 21 A1/A2: recompute six streamers by an independent path (nflverse CSVs + the raw snapshot)."""
import json, sys, pandas as pd, numpy as np
RAW, DATA = sys.argv[1], sys.argv[2]
S = json.load(open(DATA + '/streamers.json')); C = S['cols']
rows = {r[1]: dict(zip(C, r)) for r in S['rows']}
log = json.load(open(DATA + '/projlog/2026-w14.json')); snap = sorted(log['snaps'], key=lambda s: s['run'])[-1]; B = log['blend']
HURT = ("Out", "Doubtful", "IR", "PUP", "Sus", "NA", "COV", "NFI")
# 1. blend and rank, from the snapshot alone
P = {}
for sid, r in snap['p'].items():
    ours, o6, sl, s6, stt, tm, pos = r
    if pos not in B or not tm or tm not in snap['teams'] or str(stt or '').startswith(HURT): continue
    v = sl + B[pos] * (ours - sl) if ours is not None and sl is not None else sl if sl is not None else ours
    if v is None: continue
    P[sid] = (pos, v, ours, sl, stt)
rk = {}
for pos in B:
    for i, s in enumerate(sorted([s for s in P if P[s][0] == pos], key=lambda s: -P[s][1])): rk[s] = i + 1
st = pd.read_csv(RAW + '/stats_2026.csv', low_memory=False); st = st[(st.season_type == 'REG') & (st.week < 14)]
ids = pd.read_csv(RAW + '/db_playerids.csv', low_memory=False)[['gsis_id', 'sleeper_id']].dropna()
ids['sleeper_id'] = pd.to_numeric(ids.sleeper_id, errors='coerce'); ids = ids[ids.sleeper_id.notna()]
s2g = dict(zip(ids.sleeper_id.astype(int).astype(str), ids.gsis_id.astype(str)))
# 2. PPR allowed per game to each position, from nflverse box scores (every player at the position)
al = st[st.position.isin(['QB', 'RB', 'WR', 'TE'])].groupby(['position', 'opponent_team', 'week']).fantasy_points_ppr.sum().reset_index()
mu = al.groupby(['position', 'opponent_team']).fantasy_points_ppr.mean()
murk = mu.groupby(level=0).rank(ascending=False, method='first')
# script's own table, to compare every defense
J = json.load(open(DATA + '/stats/2026.json')); ci = {c: i for i, c in enumerate(J['cols'])}
def ppr(r):
    g = lambda k: float(r[ci[k]] or 0) if k in ci else 0.0
    return (g("py") * .04 + g("ptd") * 4 - g("int") * 2 + g("p2") * 2 + g("ry") * .1 + g("rtd") * 6 + g("r2") * 2 + g("rec") + g("cy") * .1 + g("ctd") * 6 + g("c2") * 2 - g("fl") * 2 + g("sttd") * 6)
A = {}
npl = 0
for gid, pl in J['players'].items():
    if pl.get('pos') not in B: continue
    npl += 1
    for r in pl['rows']:
        if r[ci['w']] < 14:
            A.setdefault((pl['pos'], r[ci['opp']]), {}).setdefault(r[ci['w']], 0.0); A[(pl['pos'], r[ci['opp']])][r[ci['w']]] += ppr(r)
smu = pd.Series({k: sum(v.values()) / len(v) for k, v in A.items()})
srk = smu.groupby(level=0).rank(ascending=False, method='first')
cmp = pd.DataFrame({'mine': mu, 'script': smu, 'rk_mine': murk, 'rk_script': srk}).dropna()
cmp['d'] = cmp.script - cmp.mine
print('players at QB/RB/WR/TE: stats json', npl, '| nflverse csv', st[st.position.isin(list(B))].player_id.nunique())
print('PPR allowed, script minus my box-score count: mean %.2f, max abs %.2f; rank differs for %d of %d; top-8 membership differs for %d' % (cmp.d.mean(), cmp.d.abs().max(), (cmp.rk_mine != cmp.rk_script).sum(), len(cmp), ((cmp.rk_mine <= 8) != (cmp.rk_script <= 8)).sum()))
print(cmp[cmp.rk_mine != cmp.rk_script].round(2).to_string())
lines = json.load(open(DATA + '/lines.json')); lc = {c: i for i, c in enumerate(lines['cols'])}
imp = {}
for g in lines['g']:
    if g[lc['w']] != 14: continue
    h, a, sp, tot = g[lc['home']], g[lc['away']], g[lc['spread']], g[lc['total']]
    if sp is not None and tot is not None: imp[h], imp[a] = (tot + sp) / 2, (tot - sp) / 2
irk = {t: i + 1 for i, (t, _) in enumerate(sorted(imp.items(), key=lambda kv: -kv[1]))}
print('week 14 games with a line:', len(imp) // 2, 'teams in snapshot:', len(snap['teams']))
tc = st.groupby(['team', 'week']).carries.sum()
tt = st.groupby(['team', 'week']).targets.sum()
for nm in sys.argv[3:]:
    x = rows[nm]; sid = x['sid']; pos, v, ours, sl, stt = P[sid]
    g = st[st.player_id == s2g[sid]].sort_values('week'); l3 = g.tail(3)
    ppg3 = l3.fantasy_points_ppr.mean()
    rsh = np.mean([c / tc[(t, w)] for c, t, w in zip(l3.carries, l3.team, l3.week)]) * 100
    tsh = np.mean([c / tt[(t, w)] for c, t, w in zip(l3.targets, l3.team, l3.week)]) * 100
    qr = (g.rushing_yards * .1 + g.rushing_tds * 6).mean()
    opp = x['opp']
    print(f"\n{nm} ({pos}, {x['tm']} vs {opp})")
    print(f"  blend: Sleeper {sl} + {B[pos]} x (ours {ours} - Sleeper) = {v:.2f} | file {x['proj']}   rank {rk[sid]} | file {x['rk']}   status {stt!r} | file {x['st']!r}")
    print(f"  owned {x['own']} tier {x['tier']}   team total {imp.get(x['tm'])} rank {irk.get(x['tm'])} | file {x['imp']} {x['imp_rk']}")
    print(f"  opp allows {mu.get((pos, opp)):.1f} rank {int(murk.get((pos, opp)))} (box scores) | file {x['mu']} {x['mu_rk']}")
    print(f"  games {len(g)} | file {x['g']}   last3 PPR {ppg3:.1f} | file {x['ppg3']}   carry share {rsh:.1f} | file {x['rsh3']}   target share {tsh:.1f} | file {x['tsh3']}   QB rush pts {qr:.1f} | file {x['qrush']}")
    print(f"  xFP last 3 / season (stats json only): file {x['xfp3']} / {x['xfps']}   snaps% file {x['snp3']}   keys {x['keys']}")
