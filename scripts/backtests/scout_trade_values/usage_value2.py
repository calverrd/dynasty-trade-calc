"""Controls for usage_value.py: is it usage, or just points? (cheap for the role vs cheap for his PPG; rising usage vs rising PPG),
plus season-by-season consistency. Same outcome and peers as usage_value.py."""
import json, numpy as np, pandas as pd, os
exec(open('/home/claude/sigbt/usage_value.py').read().split("K = []")[0])   # load(), use(), constants
if os.path.exists('/home/claude/sigbt/k2.pkl'): K = pd.read_pickle('/home/claude/sigbt/k2.pkl')
else:
    K = []
    for s in range(2016, 2026):
        df = load(s)
        for W in (5, 9, 12):
            b = df[df.w < W]
            for gid, g in b.groupby('gid'):
                l4 = g[g.w >= W - 4]
                if len(g) < 4: continue
                xs, rs = use(g, g.pos.iloc[0]); xl, rl = use(l4, g.pos.iloc[0]) if len(l4) >= 2 else (np.nan, np.nan)
                K.append(dict(gid=gid, season=s, week=W, xf_l4=xl, ro_l4=rl, g_l4=len(l4), xf_s=xs, ro_s=rs, pp_s=g.ppr.mean(), pp_l4=l4.ppr.mean() if len(l4) >= 2 else np.nan))
    K = pd.DataFrame(K); K.to_pickle('/home/claude/sigbt/k2.pkl')
src = open('/home/claude/sigbt/usage_value.py').read()
exec(src[src.index('S = pd.read_pickle'):src.index("out = ['== 1.")])   # S, M, cboot, mkt, ros
M = M.merge(K[['gid', 'season', 'week', 'pp_s', 'pp_l4', 'xf_l4', 'xf_s', 'ro_l4', 'ro_s']], on=['gid', 'season', 'week'], how='left')
out = []
def resid_flags(Q, u, tag):
    Q[f'c_{tag}'] = False; Q[f'p_{tag}'] = False
    for key, g in Q.groupby(['pos', 'season', 'week']):
        if len(g) < 10: continue
        b1, b0 = np.polyfit(g[u], g.v, 1); pr = (g.v - (b0 + b1 * g[u])).rank(pct=True)
        Q.loc[g.index, f'c_{tag}'] = pr <= 0.2; Q.loc[g.index, f'p_{tag}'] = pr >= 0.8
    return Q
out.append('== A. Cheap for the role vs cheap for his points (same qualified pool, value-band and age-group peers) ==')
for u, ok, lab in (('xfpg', 'okx', 'xFP/G'), ('role', 'okr', 'Role Fcst')):
    Q = M[M[ok] & M[u].notna() & M.v.notna() & M.pp_s.notna()].copy()
    Q = resid_flags(Q, u, 'u'); Q = resid_flags(Q, 'pp_s', 'p')
    Q['only_u'] = Q.c_u & ~Q.c_p; Q['only_p'] = Q.c_p & ~Q.c_u; Q['both'] = Q.c_u & Q.c_p
    Q['young'] = Q.age <= 27.99
    out.append(f'-- {lab} pool {len(Q)}; cheap on usage {int(Q.c_u.sum())}, cheap on PPG {int(Q.c_p.sum())}, overlap {int(Q.both.sum())} --')
    for f, l in (('c_u', f'cheap for {lab}'), ('c_p', 'cheap for PPG'), ('only_u', f'cheap for {lab}, not for PPG'), ('only_p', f'cheap for PPG, not for {lab}'), ('both', 'cheap for both')):
        out.append(mkt(Q, f, 'buy', f'{l}', age=True))
        out.append(mkt(Q[Q.young], f, 'buy', f'{l}, age 27 or younger', age=True))
    # season by season, young cheap-for-usage
    out.append('   by season (cheap for ' + lab + ', 27 or younger): ' + ' | '.join(
        f"{s}: " + mkt(Q[Q.young & (Q.season == s)], 'c_u', 'buy', '', age=True).split('|', 1)[-1].strip().split(' (90%')[0] for s in range(2020, 2026)))
out.append('\n== B. Rising usage vs rising points (Weeks 9 and 12, 2+ games in the last 4) ==')
MM = M[M.week.isin([9, 12]) & M.okx & M.xf_l4.notna() & M.pp_l4.notna()].copy()
for col, a, b in (('m_x', 'xf_l4', 'xf_s'), ('m_r', 'ro_l4', 'ro_s'), ('m_p', 'pp_l4', 'pp_s')):
    MM[col] = MM[a] - MM[b]
for col in ('m_x', 'm_r', 'm_p'):
    MM[f'up_{col}'] = False; MM[f'dn_{col}'] = False
    for key, g in MM[MM[col].notna()].groupby(['pos', 'season', 'week']):
        if len(g) < 10: continue
        pr = g[col].rank(pct=True); MM.loc[g.index, f'up_{col}'] = pr >= 0.8; MM.loc[g.index, f'dn_{col}'] = pr <= 0.2
MM['up_x_only'] = MM.up_m_x & ~MM.up_m_p; MM['dn_x_only'] = MM.dn_m_x & ~MM.dn_m_p
MM['up_r_only'] = MM.up_m_r & ~MM.up_m_p; MM['dn_r_only'] = MM.dn_m_r & ~MM.dn_m_p
MM['up_p_only'] = MM.up_m_p & ~MM.up_m_x; MM['dn_p_only'] = MM.dn_m_p & ~MM.dn_m_x
for f, side, l in (('up_m_p', 'buy', 'PPG rising'), ('dn_m_p', 'sell', 'PPG fading'), ('up_x_only', 'buy', 'xFP/G rising, PPG not'), ('dn_x_only', 'sell', 'xFP/G fading, PPG not'),
                   ('up_r_only', 'buy', 'Role rising, PPG not'), ('dn_r_only', 'sell', 'Role fading, PPG not'), ('up_p_only', 'buy', 'PPG rising, xFP/G not'), ('dn_p_only', 'sell', 'PPG fading, xFP/G not')):
    out.append(mkt(MM, f, side, l, age=True))
print('\n'.join(out)); open('/home/claude/sigbt/usage_value2.txt', 'w').write('\n'.join(out))
