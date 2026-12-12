"""Follow-up checks behind SIGNAL_AUDIT.md (run after sig_backtest.py and legacy_signals.py; reads their pickles)."""
import json, pandas as pd, numpy as np
M = pd.read_pickle('/home/claude/sigbt/market.pkl'); rng = np.random.default_rng(9)
M['okx'] = M.okx.fillna(False).astype(bool); M['okr'] = M.okr.fillna(False).astype(bool)
def vs(mask, side, peer=True):
    e = []
    for key, g in M[mask].groupby(['pos', 'season', 'week', 'band']):
        P_ = M[(M.pos == key[0]) & (M.season == key[1]) & (M.week == key[2]) & (M.band == key[3]) & ~mask & peer]
        if len(P_) >= 3: e += list(g.v12 - P_.v12.median())
    e = np.array(e)
    if not len(e): return 'n 0'
    bs = [np.median(e[rng.integers(0, len(e), len(e))]) for _ in range(2000)]
    return f"n {len(e):3d} | right {100 * ((e > 0).mean() if side == 'buy' else (e < 0).mean()):3.0f}% | median edge {100 * np.median(e):+5.1f}% (90% {100 * np.percentile(bs, 5):+.1f} to {100 * np.percentile(bs, 95):+.1f})"
print('== Market check with gated peers (unflagged players who meet the same gates) ==')
for col, ok, lab in (('fx', 'okx', 'xFP'), ('fr', 'okr', 'Role')):
    for f, side in (('under', 'buy'), ('over', 'sell')):
        print(f"{lab} {f} as {side.upper()}:", vs(M[col] == f, side, M[ok]))
YOUNG = {'WR': 25.5, 'TE': 25.5, 'QB': 26.5, 'RB': 23.5}
odds = M.o_rookie.fillna(M.o_year2); young = M.age.notna() & (M.age <= M.pos.map(YOUNG)); hold = (M.r == 'HOLD')
print("\n== Rebuilder BUY gate (Dec 4 model gate, Year 2 odds part) vs HOLD peers ==")
print("young, gap <= -4, Year 2 odds 50%+ (passes):", vs(young & (M.gap <= -4) & (odds >= 50), 'buy', hold))
print("young, gap <= -4, Year 2 odds under 50% (kept out):", vs(young & (M.gap <= -4) & odds.notna() & (odds < 50), 'buy', hold))
for col, lab in (('o_rookie', 'rookie season'), ('o_year2', 'Year 2')):
    cs, cs2 = [], []
    for key, g in M[M[col].notna()].groupby(['pos', 'season', 'week']):
        if len(g) >= 6:
            gap = g[col].rank(pct=True) - g.v.rank(pct=True)
            cs.append(pd.Series(gap.values).corr(pd.Series(g.v12.values), method='spearman')); cs2.append(pd.Series(g[col].values).corr(pd.Series(g.v12.values), method='spearman'))
    cs, cs2 = np.array(cs), np.array(cs2)
    print(f"\nYear 2 odds, {lab}: odds alone vs 12-month value change Spearman {np.nanmean(cs2):+.3f}; odds-minus-price percentile gap {np.nanmean(cs):+.3f} ({np.sum(~np.isnan(cs))} position-snapshots, {100 * (cs[~np.isnan(cs)] > 0).mean():.0f}% positive)")
print('\n== Year 2 price rule (O1 cut) by snapshot week, rookie season ==')
for w in (9, 12):
    for t, side in (('low', 'buy'), ('high', 'sell')):
        print(f"week {w} priced {t}:", vs((M.pt_rookie == t) & (M.week == w), side))
print('\n== Y2 JUMPED 12-month value by position (Week 5 of Year 2) ==')
R = pd.read_pickle('/home/claude/sigbt/legacy_rows.pkl')
for pos in ('RB', 'WR', 'TE'):
    k = set(zip(R[R.jump & (R.pos == pos)].gid, R[R.jump & (R.pos == pos)].yr + 1))
    mj = pd.Series(np.array([(g, s) in k for g, s in zip(M.gsis, M.season)]) & (M.week == 5).values, index=M.index)
    print(f"Y2 JUMPED {pos}:", vs(mj, 'buy'))
