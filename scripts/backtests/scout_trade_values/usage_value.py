"""Usage-based dynasty signals (Dec 5 follow-up). Read-only.
1. CHEAP FOR THE ROLE: within position and snapshot, value vs usage (xFP/G at every position; Role Forecast at RB / WR / TE),
   least-squares line like the Usage Chart's 'Dynasty value vs opportunity' view. Bottom 20% of the residual = cheap (BUY),
   top 20% = pricey (SELL). Qualified = the ± xFP gates (4+ games with xFP, 40%+ snaps, 5+ xFP/G; Role: 5+ forecast).
2. RISING ROLE: last-4-games usage minus season-to-date usage (Weeks 9 and 12; 2+ games in the last 4 weeks).
   Top 20% within position and snapshot = rising (BUY), bottom 20% = fading (SELL).
Outcomes: rest-of-season PPR PPG vs unflagged players at the same PPG (3+ in the bin; 2016-2025), and dynasty value
12 months later vs unflagged players in the same value band (2020-2025, DynastyProcess ECR mapped to the KTC SF curve),
also with the same age group (24-, 25-27, 28+). 90% intervals resample player-seasons.
"""
import json, numpy as np, pandas as pd
REPO = '/home/claude/rbrepo'
rng = np.random.default_rng(17)
STD = dict(py=.04, ptd=4, int=-2, p2=2, ry=.1, rtd=6, r2=2, rec=1, cy=.1, ctd=6, c2=2, fl=-2)
UTIL_W = {'RB': (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]),
          'WR': (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
          'TE': (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}

def load(season):
    d = json.load(open(f'{REPO}/data/stats/{season}.json')); C = d['cols']
    df = pd.DataFrame([dict(zip(C, r), gid=g, pos=pl['pos']) for g, pl in d['players'].items() for r in pl['rows']])
    for c in C:
        if c not in ('tm', 'opp'): df[c] = pd.to_numeric(df[c], errors='coerce')
    df['ppr'] = sum(df[k].fillna(0) * v for k, v in STD.items())
    tc = df.groupby(['tm', 'w']).car.transform('sum'); df['rsh'] = np.where(tc > 0, df.car.fillna(0) / tc, 0)
    return df[df.pos.isin(['QB', 'RB', 'WR', 'TE'])]

def use(g, pos):
    xr = g[g.xfp.notna()]
    xf = xr.xfp.mean() if len(xr) else np.nan
    ro = np.nan
    if pos in UTIL_W:
        b0, w = UTIL_W[pos]
        x = [g.snpp.fillna(0).mean(), g.rsh.mean(), g.tsh.fillna(0).mean(), g.aysh.fillna(0).mean(), g.ppr.mean()]
        ro = max(0.0, b0 + sum(a * b for a, b in zip(w, x)))
    return xf, ro

K = []
for s in range(2016, 2026):
    df = load(s)
    for W in (9, 12):
        b = df[df.w < W]
        for gid, g in b.groupby('gid'):
            l4 = g[g.w >= W - 4]
            if len(l4) < 2 or len(g) < 4: continue
            xs, rs = use(g, g.pos.iloc[0]); xl, rl = use(l4, g.pos.iloc[0])
            K.append(dict(gid=gid, season=s, week=W, xf_l4=xl, ro_l4=rl, g_l4=len(l4), xf_s=xs, ro_s=rs))
K = pd.DataFrame(K)
S = pd.read_pickle('/home/claude/sigbt/snap.pkl'); M = pd.read_pickle('/home/claude/sigbt/market.pkl')
M['okx'] = M.okx.fillna(False).astype(bool); M['okr'] = M.okr.fillna(False).astype(bool)
M['ageb'] = pd.cut(M.age, [0, 24.99, 27.99, 99], labels=['24-', '25-27', '28+']).astype(str)

def cboot(e, cl, stat, B=2000):
    idx = pd.Series(np.arange(len(e))).groupby(np.asarray(cl)).apply(list).tolist()
    o = [stat(e[np.concatenate([idx[i] for i in rng.integers(0, len(idx), len(idx))])]) for _ in range(B)]
    return np.percentile(o, 5), np.percentile(o, 95)

def mkt(D, flag, side, label, age=False):
    e, cl = [], []
    keys = ['pos', 'season', 'week', 'band'] + (['ageb'] if age else [])
    for key, g in D[D[flag]].groupby(keys):
        P_ = D[~D[flag]]
        for k, v in zip(keys, key): P_ = P_[P_[k] == v]
        if len(P_) >= 3:
            e += list(g.v12 - P_.v12.median()); cl += [f'{a}|{b}' for a, b in zip(g.gsis, g.season)]
    e = np.array(e)
    if len(e) < 5: return f'{label:52s} n {len(e)}'
    lo, hi = cboot(e, cl, np.median); right = (e > 0).mean() if side == 'buy' else (e < 0).mean()
    return f"{label:52s} n {len(e):3d} ({len({c.split('|')[0] for c in cl}):3d} players) | right {100 * right:3.0f}% | median {100 * np.median(e):+5.1f}% (90% {100 * lo:+.1f} to {100 * hi:+.1f})"

def ros(D, flag, side, label):
    D = D[D.ros.notna()].copy(); D['chg'] = D.ros - D.ppg; D['bandp'] = np.floor(D.ppg)
    e, cl = [], []
    for key, g in D.groupby(['pos', 'season', 'week', 'bandp']):
        fl, ct = g[g[flag]], g[~g[flag]]
        if len(fl) and len(ct) >= 3:
            e += list(fl.chg - ct.chg.median()); cl += [f'{a}|{b}' for a, b in zip(fl.gid, fl.season)]
    e = np.array(e)
    if len(e) < 5: return f'{label:52s} n {len(e)}'
    lo, hi = cboot(e, cl, np.mean); right = (e > 0).mean() if side == 'buy' else (e < 0).mean()
    return f"{label:52s} n {len(e):3d} | edge {e.mean():+.2f} PPG (90% {lo:+.2f} to {hi:+.2f}) | flag's direction {100 * right:.0f}%"

out = ['== 1. CHEAP FOR THE ROLE: value vs usage, bottom / top 20% of the residual within position and snapshot ==']
for u, ok, lab in (('xfpg', 'okx', 'xFP/G'), ('role', 'okr', 'Role Fcst')):
    Q = M[M[ok] & M[u].notna() & M.v.notna()].copy(); Q['cheap'] = False; Q['pricey'] = False; Q['res'] = np.nan
    for key, g in Q.groupby(['pos', 'season', 'week']):
        if len(g) < 10: continue
        b1, b0 = np.polyfit(g[u], g.v, 1); r = g.v - (b0 + b1 * g[u]); pr = r.rank(pct=True)
        Q.loc[g.index, 'res'] = r; Q.loc[g.index, 'cheap'] = pr <= 0.2; Q.loc[g.index, 'pricey'] = pr >= 0.8
    out.append(f'-- {lab} ({len(Q)} player-snapshots; cheap {int(Q.cheap.sum())}, pricey {int(Q.pricey.sum())}) --')
    out.append(f"   median age: cheap {Q[Q.cheap].age.median():.1f}, pricey {Q[Q.pricey].age.median():.1f}, all {Q.age.median():.1f}")
    for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
        if lab == 'Role Fcst' and pos == 'QB': continue
        D = Q if pos == 'ALL' else Q[Q.pos == pos]
        out.append(mkt(D, 'cheap', 'buy', f'{lab} cheap as BUY {pos}'))
        out.append(mkt(D, 'pricey', 'sell', f'{lab} pricey as SELL {pos}'))
    out.append(mkt(Q, 'cheap', 'buy', f'{lab} cheap as BUY, same age group', age=True))
    out.append(mkt(Q, 'pricey', 'sell', f'{lab} pricey as SELL, same age group', age=True))
    for ab in ('24-', '25-27', '28+'):
        out.append(mkt(Q[Q.ageb == ab], 'cheap', 'buy', f'{lab} cheap as BUY, age {ab}'))

out.append('\n== 2. RISING ROLE: last 4 games vs season to date (Weeks 9 and 12), top / bottom 20% within position and snapshot ==')
for u, s_, l_, ok, lab in (('xf', 'xf_s', 'xf_l4', 'okx', 'xFP/G'), ('ro', 'ro_s', 'ro_l4', 'okr', 'Role Fcst')):
    SS = S[S.week.isin([9, 12])].merge(K, on=['gid', 'season', 'week'], how='inner')
    SS = SS[SS[ok] & SS[l_].notna() & SS[s_].notna()].copy(); SS['mom'] = SS[l_] - SS[s_]
    SS['rise'] = False; SS['fade'] = False
    for key, g in SS.groupby(['pos', 'season', 'week']):
        if len(g) < 10: continue
        pr = g.mom.rank(pct=True); SS.loc[g.index, 'rise'] = pr >= 0.8; SS.loc[g.index, 'fade'] = pr <= 0.2
    out.append(f'-- {lab}: rest-of-season points (2016-2025, {len(SS)} player-snapshots) --')
    for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
        if lab == 'Role Fcst' and pos == 'QB': continue
        D = SS if pos == 'ALL' else SS[SS.pos == pos]
        out.append(ros(D, 'rise', 'buy', f'{lab} rising {pos}')); out.append(ros(D, 'fade', 'sell', f'{lab} fading {pos}'))
    MM = M[M.week.isin([9, 12])].merge(SS[['gid', 'season', 'week', 'rise', 'fade', 'mom']], on=['gid', 'season', 'week'], how='inner')
    out.append(f'-- {lab}: dynasty value 12 months later (2020-2025, {len(MM)} player-snapshots) --')
    for pos in ('ALL', 'QB', 'RB', 'WR', 'TE'):
        if lab == 'Role Fcst' and pos == 'QB': continue
        D = MM if pos == 'ALL' else MM[MM.pos == pos]
        out.append(mkt(D, 'rise', 'buy', f'{lab} rising as BUY {pos}')); out.append(mkt(D, 'fade', 'sell', f'{lab} fading as SELL {pos}'))
    MM['ageb'] = pd.cut(MM.age, [0, 24.99, 27.99, 99], labels=['24-', '25-27', '28+']).astype(str)
    out.append(mkt(MM, 'rise', 'buy', f'{lab} rising as BUY, same age group', age=True))
    out.append(mkt(MM, 'fade', 'sell', f'{lab} fading as SELL, same age group', age=True))
print('\n'.join(out)); open('/home/claude/sigbt/usage_value.txt', 'w').write('\n'.join(out))
