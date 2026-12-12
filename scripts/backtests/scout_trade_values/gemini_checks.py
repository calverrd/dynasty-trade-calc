"""Checks of Gemini's Dec 5 review of the signal audit (run after sig_backtest.py and legacy_signals.py). Read-only.
1. Cluster bootstrap: resample player-seasons, not rows (Weeks 5 / 9 / 12 of one season share most of their outcome).
2. vs_control with 3+ unflagged players in the PPG bin (was 1+).
3. Y2 JUMPED TE with +0.5 TE premium; WR BUY / Y2 JUMPED hit windows: Years 1-3 (2-3), Years 1-4, career best.
4. Rebuilder BUY gate split: rookie season vs Year 2.
"""
import json, numpy as np, pandas as pd
REPO = '/home/claude/rbrepo'
rng = np.random.default_rng(11)
M = pd.read_pickle('/home/claude/sigbt/market.pkl'); S = pd.read_pickle('/home/claude/sigbt/snap.pkl')
R = pd.read_pickle('/home/claude/sigbt/legacy_rows.pkl')
M['okx'] = M.okx.fillna(False).astype(bool); M['okr'] = M.okr.fillna(False).astype(bool)

def cboot(e, cl, stat, B=2000):
    """90% interval of stat(e), resampling clusters (player-seasons) with replacement"""
    idx = pd.Series(np.arange(len(e))).groupby(np.asarray(cl)).apply(list).tolist()
    out = []
    for _ in range(B):
        pick = rng.integers(0, len(idx), len(idx))
        out.append(stat(e[np.concatenate([idx[i] for i in pick])]))
    return np.percentile(out, 5), np.percentile(out, 95)

def mkt(mask, side, peer=True, label=''):
    e, cl = [], []
    for key, g in M[mask].groupby(['pos', 'season', 'week', 'band']):
        P_ = M[(M.pos == key[0]) & (M.season == key[1]) & (M.week == key[2]) & (M.band == key[3]) & ~mask & peer]
        if len(P_) >= 3:
            e += list(g.v12 - P_.v12.median()); cl += [f'{a}|{b}' for a, b in zip(g.gsis, g.season)]
    e = np.array(e)
    if not len(e): return f'{label:46s} n 0'
    lo, hi = cboot(e, cl, np.median)
    right = (e > 0).mean() if side == 'buy' else (e < 0).mean()
    return f"{label:46s} n {len(e):3d} rows, {len(set(cl)):3d} player-seasons, {len({c.split('|')[0] for c in cl}):3d} players | right {100 * right:3.0f}% | median {100 * np.median(e):+5.1f}% (clustered 90% {100 * lo:+.1f} to {100 * hi:+.1f})"

def ros(D, fcol, okcol, f, minct, label):
    D = D[D[okcol] & D.ros.notna()].copy(); D['chg'] = D.ros - D.ppg; D['band'] = np.floor(D.ppg)
    e, cl = [], []
    for key, g in D.groupby(['pos', 'season', 'week', 'band']):
        fl, ct = g[g[fcol] == f], g[g[fcol] == '']
        if len(fl) and len(ct) >= minct:
            e += list(fl.chg - ct.chg.median()); cl += [f'{a}|{b}' for a, b in zip(fl.gid, fl.season)]
    e = np.array(e)
    if not len(e): return f'{label:22s} n 0'
    lo, hi = cboot(e, cl, np.mean)
    right = (e > 0).mean() if f == 'under' else (e < 0).mean()
    return f"{label:22s} n {len(e):3d} ({len(set(cl)):3d} player-seasons) | edge {e.mean():+.2f} PPG (clustered 90% {lo:+.2f} to {hi:+.2f}) | flag's direction {100 * right:.0f}%"

out = ['== 1-2. Rest-of-season points (A), clustered bootstrap; control bin needs 1+ (as run) vs 3+ unflagged players ==']
for fcol, okcol, lab, poss in (('fx', 'okx', 'xFP', ('ALL', 'QB', 'RB', 'WR', 'TE')), ('fr', 'okr', 'Role', ('ALL', 'RB', 'WR', 'TE'))):
    for pos in poss:
        D = S if pos == 'ALL' else S[S.pos == pos]
        for f in ('under', 'over'):
            for mc in (1, 3):
                out.append(ros(D, fcol, okcol, f, mc, f'{lab} {pos} {f} ct{mc}+'))
out.append('\n== 1. Dynasty value 12 months later (D / E / extra checks), clustered bootstrap ==')
for col, lab in (('fx', 'xFP'), ('fr', 'Role')):
    out.append(mkt(M[col] == 'under', 'buy', label=f'{lab} under as BUY'))
    out.append(mkt(M[col] == 'over', 'sell', label=f'{lab} over as SELL'))
out.append(mkt(M.flag == 'now', 'sell', label='AGE SELL NOW'))
out.append(mkt(M.flag == 'window', 'sell', label='AGE SELL WINDOW'))
for k in ('Age cliff', 'Older win-now gap', 'Failed quality gate'):
    out.append(mkt(M.whyR == k, 'sell', label=f'R tag: {k}'))
out.append(mkt(M.pt_rookie == 'low', 'buy', label='Y2R priced LOW'))
out.append(mkt(M.pt_rookie == 'high', 'sell', label='Y2R priced HIGH'))
YOUNG = {'WR': 25.5, 'TE': 25.5, 'QB': 26.5, 'RB': 23.5}
young = M.age.notna() & (M.age <= M.pos.map(YOUNG)); hold = (M.r == 'HOLD'); base = young & (M.gap <= -4)
out.append('\n== 4. Rebuilder BUY gate (Year 2 odds 50%+) vs HOLD peers, split by season ==')
for col, lab in (('o_rookie', 'rookie season'), ('o_year2', 'Year 2')):
    out.append(mkt(base & (M[col] >= 50), 'buy', hold, f'{lab}: odds 50%+ (passes)'))
    out.append(mkt(base & M[col].notna() & (M[col] < 50), 'buy', hold, f'{lab}: odds under 50% (kept out)'))
# fixed nanmean: share of snapshots with a positive Spearman, NaN snapshots dropped
cs = []
for key, g in M[M.o_rookie.notna()].groupby(['pos', 'season', 'week']):
    if len(g) >= 6:
        gap = g.o_rookie.rank(pct=True) - g.v.rank(pct=True)
        cs.append(pd.Series(gap.values).corr(pd.Series(g.v12.values), method='spearman'))
cs = np.array(cs); cs = cs[~np.isnan(cs)]
out.append(f"\nY2R odds-minus-price gap Spearman (NaN dropped): {cs.mean():+.3f}, {int((cs > 0).sum())} of {len(cs)} positive ({100 * (cs > 0).mean():.0f}%)")

# ---------- 3. hit windows and TE premium ----------
STD = dict(py=.04, ptd=4, int=-2, p2=2, ry=.1, rtd=6, r2=2, rec=1, cy=.1, ctd=6, c2=2, fl=-2)
PPG = {}
for s in range(2016, 2026):
    d = json.load(open(f'{REPO}/data/stats/{s}.json')); C = d['cols']
    df = pd.DataFrame([dict(zip(C, r), gid=g, pos=pl['pos']) for g, pl in d['players'].items() for r in pl['rows']])
    for c in C:
        if c not in ('tm', 'opp'): df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
    df['ppr'] = sum(df[k] * v for k, v in STD.items()); df['tep'] = df.ppr + np.where(df.pos == 'TE', 0.5 * df.rec, 0)
    g = df.groupby('gid').agg(n=('w', 'size'), ppr=('ppr', 'mean'), tep=('tep', 'mean'))
    PPG[s] = g[g.n >= 8]
def best(gid, years, col):
    v = [PPG[s].loc[gid, col] for s in years if s in PPG and gid in PPG[s].index]
    return max(v) if v else 0
out.append('\n== 3. Hit windows (12+ PPG season, 8+ games) and TE premium ==')
W = {'Years 1-3': (0, 3, 2023), 'Years 1-4': (0, 4, 2022), 'career through 2025': (0, 99, 2023)}
for wl, (a, b, last) in W.items():
    rows = R[(R.pos == 'WR') & (R.yr <= last)]
    hit = rows.apply(lambda r: best(r.gid, range(r.yr + a, min(r.yr + b, 2026)), 'ppr') >= 12, axis=1)
    fb, cb = rows.buy, (~rows.buy) & (rows.g1 >= 2) & (rows.ppg4 < 10)
    out.append(f"WR BUY, {wl} (classes {rows.yr.min()}-{last}): {int(hit[fb].sum())} of {int(fb.sum())} ({100 * hit[fb].mean():.0f}%) vs unflagged same early PPG {int(hit[cb].sum())} of {int(cb.sum())} ({100 * hit[cb].mean():.0f}%)")
    if wl != 'Years 1-3':
        newh = rows[fb & hit].n.tolist(); old = set(R[R.buy & R.hit13].n)
        out.append(f"   hits added vs Years 1-3: {', '.join(n for n in newh if n not in old) or 'none'}")
for pos in ('RB', 'WR', 'TE'):
    for col in (('ppr', 'tep') if pos == 'TE' else ('ppr',)):
        for wl, (a, b, last) in (('Years 2-3', (1, 3, 2023)), ('career through 2025', (1, 99, 2023))):
            rows = R[(R.pos == pos) & (R.yr <= last) & (R.yr + 1 <= 2025)]
            hit = rows.apply(lambda r: best(r.gid, range(r.yr + a, min(r.yr + b, 2026)), col) >= 12, axis=1)
            fj, cj = rows.jump, (~rows.jump) & (rows.g2 >= 2)
            out.append(f"Y2 JUMPED {pos} {'1.5 TEP' if col == 'tep' else '1.0 PPR'}, {wl}: {int(hit[fj].sum())} of {int(fj.sum())} ({100 * hit[fj].mean():.0f}%) vs other second-year {pos}s {int(hit[cj].sum())} of {int(cj.sum())} ({100 * hit[cj].mean():.0f}%)")
            if pos == 'TE': out.append('   flagged hits: ' + (', '.join(rows[fj & hit].n) or 'none'))
print('\n'.join(out)); open('/home/claude/sigbt/gemini_checks.txt', 'w').write('\n'.join(out))
