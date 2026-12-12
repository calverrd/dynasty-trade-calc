"""Gemini's Dec 5 checks of usage_value*.py. Read-only.
1. Value-source seam: DynastyProcess files used for the 12-month value list fewer players on some dates (2025-09-26: 333,
   2025-10-24: 349, 2026-09-25: 346 vs 430-640 elsewhere); players missing from that file were scored -100%.
   Re-run the two headline signals (a) as run, (b) without the short-list snapshots (2024 W5 / W9, 2025 W5),
   (c) with every drop-off (v12 = -100%) removed. Season by season for each.
2. Fading role, PPG not: positions, seasons, injury / already-fading checks, 20 rows, stricter versions.
"""
import json, numpy as np, pandas as pd, os
src = open('/home/claude/sigbt/usage_value.py').read()
exec(src.split("K = []")[0]); exec(src[src.index('S = pd.read_pickle'):src.index("out = ['== 1.")])
K2 = pd.read_pickle('/home/claude/sigbt/k2.pkl')
if os.path.exists('/home/claude/sigbt/k3.pkl'): K3 = pd.read_pickle('/home/claude/sigbt/k3.pkl')
else:
    K3 = []
    for s in range(2020, 2026):
        df = load(s)
        for W in (9, 12):
            b = df[df.w < W]
            for gid, g in b.groupby('gid'):
                l4 = g[g.w >= W - 4]
                if len(g) < 4 or len(l4) < 2: continue
                K3.append(dict(gid=gid, season=s, week=W, sn_s=g.snpp.fillna(0).mean(), sn_l4=l4.snpp.fillna(0).mean(),
                               ts_s=g.tsh.fillna(0).mean() * 100, ts_l4=l4.tsh.fillna(0).mean() * 100, rs_s=g.rsh.mean() * 100, rs_l4=l4.rsh.mean() * 100,
                               lastw=int(g.w.max())))
    K3 = pd.DataFrame(K3); K3.to_pickle('/home/claude/sigbt/k3.pkl')
M = M.merge(K2[['gid', 'season', 'week', 'pp_s', 'pp_l4', 'xf_l4', 'xf_s', 'ro_l4', 'ro_s', 'g_l4']], on=['gid', 'season', 'week'], how='left')
M = M.merge(S[['gid', 'season', 'week', 'ros_g']], on=['gid', 'season', 'week'], how='left').merge(K3, on=['gid', 'season', 'week'], how='left')
M['short'] = ((M.season == 2024) & M.week.isin([5, 9])) | ((M.season == 2025) & (M.week == 5))
M['dropoff'] = M.v12 <= -0.999
out = ['== 1. Value-source seam ==']
out.append('12-month drop-off rate (v12 = -100%) by snapshot: ' + ', '.join(f"{s} W{w} {100 * g.dropoff.mean():.0f}%" for (s, w), g in M.groupby(['season', 'week'])))
def flags(Q, col, tag, lo=True):
    Q[tag] = False
    for key, g in Q[Q[col].notna()].groupby(['pos', 'season', 'week']):
        if len(g) < 10: continue
        pr = g[col].rank(pct=True); Q.loc[g.index, tag] = (pr <= 0.2) if lo else (pr >= 0.8)
    return Q
# cheap for the role (Role Fcst), 27 or younger
Q = M[M.okr & M.role.notna() & M.v.notna()].copy(); Q['res'] = np.nan
for key, g in Q.groupby(['pos', 'season', 'week']):
    if len(g) < 10: continue
    b1, b0 = np.polyfit(g.role, g.v, 1); Q.loc[g.index, 'res'] = g.v - (b0 + b1 * g.role)
Q = flags(Q, 'res', 'cheap'); Q = Q[Q.age <= 27.99]
# fading role, PPG not (value pool, Role gates, Weeks 9 / 12)
F = M[M.week.isin([9, 12]) & M.okr & M.ro_l4.notna() & M.pp_l4.notna()].copy()
F['m_r'] = F.ro_l4 - F.ro_s; F['m_p'] = F.pp_l4 - F.pp_s
F = flags(F, 'm_r', 'fr'); F = flags(F, 'm_p', 'fp'); F['fade'] = F.fr & ~F.fp
def seasons(D, f, side):
    return ' | '.join(f"{s}: " + (lambda r: r.split('|', 1)[1].split(' (90%')[0].strip() if '|' in r else r.strip())(mkt(D[D.season == s], f, side, '', age=True)) for s in range(2020, 2026))
for lab, D, f, side in (('Cheap for Role Fcst, 27 or younger, BUY', Q, 'cheap', 'buy'), ('Role fading, PPG not, SELL', F, 'fade', 'sell')):
    out.append(f'\n-- {lab} --')
    for vl, DD in (('as run', D), ('without short-list snapshots', D[~D.short]), ('drop-offs removed', D[~D.dropoff])):
        out.append(mkt(DD, f, side, vl, age=True))
        out.append('   ' + seasons(DD, f, side))
    out.append(f"   drop-off rate: flagged {100 * D[D[f]].dropoff.mean():.1f}%, unflagged {100 * D[~D[f]].dropoff.mean():.1f}%")

out.append('\n== 2. Role fading, PPG not: what is in it ==')
fl = F[F.fade]
out.append(f"n {len(fl)} | by position: " + ', '.join(f"{p} {n}" for p, n in fl.pos.value_counts().items()))
for pos in ('RB', 'WR', 'TE'):
    out.append(mkt(F[F.pos == pos], 'fade', 'sell', f'{pos}', age=True))
out.append(f"played under 2 games rest of season: {int((fl.ros_g.fillna(0) < 2).sum())} of {len(fl)}; under 4: {int((fl.ros_g.fillna(0) < 4).sum())}")
out.append(f"PPG already down 2+ in the last 4 (pp_l4 < pp_s - 2): {int((fl.pp_l4 < fl.pp_s - 2).sum())}; PPG down at all: {int((fl.pp_l4 < fl.pp_s).sum())}")
out.append(f"missed a game in the last 4 (g_l4 < 3 allowing a bye): {int((fl.g_l4 < 3).sum())}; last game before the snapshot not in the week just before it (W-1, or W-2 for a bye): {int((fl.lastw < fl.week - 2).sum())}")
out.append(f"median change, last 4 vs season: snaps {fl.sn_l4.sub(fl.sn_s).median():+.1f} pts, target share {fl.ts_l4.sub(fl.ts_s).median():+.1f} pts, RB rush share {fl[fl.pos == 'RB'].rs_l4.sub(fl[fl.pos == 'RB'].rs_s).median():+.1f} pts, PPG {fl.m_p.median():+.1f}")
for vl, cond in (('healthy: 4+ games rest of season and 3+ of the last 4', (F.ros_g.fillna(0) >= 4) & (F.g_l4 >= 3)),
                 ('PPG flat or up in the last 4 (pp_l4 >= pp_s)', F.pp_l4 >= F.pp_s),
                 ('both', (F.ros_g.fillna(0) >= 4) & (F.g_l4 >= 3) & (F.pp_l4 >= F.pp_s))):
    G = F.copy(); G['fade2'] = G.fade & cond
    out.append(mkt(G[~G.fade | cond], 'fade2', 'sell', f'stricter, {vl}', age=True))
    out.append(mkt(G[(~G.fade | cond) & ~G.short], 'fade2', 'sell', f'   same, without short-list snapshots', age=True))
# Gemini's code note: rank on every qualified player (usage_value.py) instead of the 1,500+ value pool
SS = S[S.week.isin([9, 12])].merge(K2[['gid', 'season', 'week', 'ro_l4', 'ro_s', 'pp_l4', 'pp_s']], on=['gid', 'season', 'week'])
SS = SS[SS.okr & SS.ro_l4.notna() & SS.pp_l4.notna()].copy(); SS['m_r'] = SS.ro_l4 - SS.ro_s; SS['m_p'] = SS.pp_l4 - SS.pp_s
SS = flags(SS, 'm_r', 'fr'); SS = flags(SS, 'm_p', 'fp'); SS['fadeA'] = SS.fr & ~SS.fp
G = F.drop(columns=['fade']).merge(SS[['gid', 'season', 'week', 'fadeA']], on=['gid', 'season', 'week'], how='left'); G['fadeA'] = G.fadeA.fillna(False).astype(bool)
out.append(mkt(G, 'fadeA', 'sell', 'ranked on every qualified player (not just 1,500+)', age=True))
out.append(mkt(G[~G.short], 'fadeA', 'sell', '   same, without short-list snapshots', age=True))
cols = ['name', 'pos', 'season', 'week', 'age', 'v', 'v12', 'ro_s', 'ro_l4', 'pp_s', 'pp_l4', 'sn_s', 'sn_l4', 'g_l4', 'ros_g']
sample = fl.sample(min(20, len(fl)), random_state=4).sort_values(['season', 'week'])[cols]
out.append('\n20 random flagged rows (v12 = value 12 months later / now - 1; sn = snap %):')
out.append(sample.to_string(index=False, float_format=lambda x: f'{x:.2f}'))
print('\n'.join(out)); open('/home/claude/sigbt/gemini_checks2.txt', 'w').write('\n'.join(out))
