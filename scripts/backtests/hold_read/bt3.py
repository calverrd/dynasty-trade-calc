"""Task #3 (offline): do the trade card's Hold and Hit reads predict how a trade actually turns out, beyond today's price?
Panel: sigbt/market.pkl, 18 snapshots (Weeks 5 / 9 / 12, 2020-2025), dynasty value >= 1,231, with each player's value 12 months
later (v12; -1 = off the list). 24 months = the same player two seasons on (chained through v12 when he fell under the floor).
Simulated trades: random 1-3 for 1-3 player packages inside one snapshot, sums within 15% of each other.
  Market  m = (get - give) / bigger side, today's values           (what the card scores)
  Hold    h = the same edge on values x AGE_2Y(pos, age) minus m   (the card's Hold read; AGE_2Y copied from index.html)
  Hit     d = expected hits you get - give (Year 2 odds / 100; WR, RB, TE in Years 1-2 only, the players the panel has odds for)
  Result  r12, r24 = (get - give) / bigger side today, on values 12 / 24 months later;  x = r - m (what price did not see)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(31)
AGE_2Y = {'QB': [1.03, 1.01, 1.00, 0.99, 0.99, 0.99, 0.99, 0.99, 0.99, 0.93, 0.86, 0.80, 0.74, 0.69, 0.64], 'RB': [1.03, 1.01, 0.95, 0.88, 0.84, 0.74, 0.71, 0.56, 0.56, 0.51, 0.46, 0.42, 0.38, 0.35, 0.31],
          'WR': [1.03, 1.01, 1.00, 1.00, 1.00, 0.95, 0.81, 0.79, 0.78, 0.75, 0.72, 0.62, 0.58, 0.55, 0.51], 'TE': [1.03, 1.01, 1.00, 1.00, 0.99, 0.91, 0.88, 0.88, 0.88, 0.82, 0.77, 0.72, 0.67, 0.63, 0.59]}
def age2y(pos, a):
    if not a or a != a: return 1.0
    t = AGE_2Y[pos]; x = max(0, min(14, a - 21.5)); i = min(13, int(x)); f = x - i
    return (t[i] + (t[i + 1] - t[i]) * f) * (0.85 ** (a - 35) if a > 35 else 1)
M = pd.read_pickle('/home/claude/sigbt/market.pkl').reset_index(drop=True)
M['a2'] = [age2y(p, a) for p, a in zip(M.pos, M.age)]
M['odds'] = M.o_rookie.fillna(M.o_year2)
# 24 months
key = {(r.fid, r.season, r.week): r for r in M.itertuples()}; v24 = []; how = []
for r in M.itertuples():
    b = key.get((r.fid, r.season + 2, r.week)); n1 = key.get((r.fid, r.season + 1, r.week))
    if r.season > 2024: v24.append(np.nan); how.append('')
    elif r.season == 2024 or b is None:   # 2024: chain through next year's 12-month change (2026 values are in v12 of 2025)
        if n1 is not None: v24.append((1 + r.v12) * (1 + n1.v12) - 1); how.append('chain')
        else: v24.append(r.v12); how.append('held at 12m')      # under the floor a year on: no later reading, kept at the 12-month change
    else: v24.append(b.v / r.v - 1); how.append('direct')
M['v24'] = v24; M['how24'] = how
print(f"Players x snapshots: {len(M)}; 24-month result for {M.v24.notna().sum()} ({pd.Series(how).value_counts().to_dict()}); with hit odds {M.odds.notna().sum()}")
# leave-season-out refit of a 2-year curve from the panel itself (control: AGE_2Y may have been tuned on these same values)
M['ab'] = M.age.fillna(26).round().clip(21, 34).astype(int)
def loo_curve(te_season, col):
    T = M[(M.season != te_season) & M[col].notna()]; g = T.groupby(['pos', 'ab'])[col].agg(['mean', 'size']); pm = T.groupby('pos')[col].mean()
    return {k: (1 + (r['mean'] * r['size'] + pm[k[0]] * 20) / (r['size'] + 20)) for k, r in g.iterrows()}, pm
for col in ('v12', 'v24'):
    out = np.full(len(M), np.nan)
    for s in M.season.unique():
        C, pm = loo_curve(s, col); m = (M.season == s).values
        out[m] = [C.get((p, a), 1 + pm[p]) for p, a in zip(M.pos[m], M.ab[m])]
    M['c' + col[1:]] = out
M.to_pickle('M.pkl')
# ---- player level ----
print("\nPLAYER LEVEL: rank correlation inside each snapshot x position (mean over groups; share of groups positive)")
def sp(a, b, d):
    cs = [g[a].corr(g[b], method='spearman') for _, g in d.groupby(['season', 'week', 'pos']) if len(g) >= 8 and g[a].nunique() > 2]
    cs = np.array([c for c in cs if c == c]); return f"{cs.mean():+.3f} ({100 * (cs > 0).mean():.0f}% of {len(cs)})"
for res in ('v12', 'v24'):
    d = M[M[res].notna()]
    print(f"   {res}: AGE_2Y factor {sp('a2', res, d)} | value today {sp('v', res, d)} | age (older = lower) {sp('age', res, d)} | hit odds, players with odds {sp('odds', res, d[d.odds.notna()])}")
# ---- trades ----
def sim(S, n=6000):
    v, a2, od, r12, r24, c12, c24 = S.v.values, S.a2.values, (S.odds.fillna(0) / 100).values, S.v.values * (1 + S.v12.values), S.v.values * (1 + S.v24.values), S.c12.values, S.c24.values
    has = S.odds.notna().values; rows = []; N = len(S); tries = 0
    while len(rows) < n and tries < n * 60:
        tries += 1; ka, kb = rng.integers(1, 4), rng.integers(1, 4); idx = rng.choice(N, ka + kb, replace=False); A, B = idx[:ka], idx[ka:]
        VA, VB = v[A].sum(), v[B].sum(); mx = max(VA, VB)
        if abs(VA - VB) / mx > 0.15: continue
        e = lambda x, y: (y - x) / max(x, y)
        m = e(VA, VB); rows.append(dict(m=m, h=e((v * a2)[A].sum(), (v * a2)[B].sum()) - m, hc12=e((v * c12)[A].sum(), (v * c12)[B].sum()) - m, hc24=e((v * c24)[A].sum(), (v * c24)[B].sum()) - m,
                                         d=od[B].sum() - od[A].sum(), anyodds=bool(has[A].any() or has[B].any()), r12=(r12[B].sum() - r12[A].sum()) / mx, r24=(r24[B].sum() - r24[A].sum()) / mx, k=ka + kb))
    return pd.DataFrame(rows)
T = []
for (s, w), S in M.groupby(['season', 'week']):
    t = sim(S.reset_index(drop=True)); t['season'] = s; t['week'] = w; T.append(t)
T = pd.concat(T, ignore_index=True); T['x12'] = T.r12 - T.m; T['x24'] = T.r24 - T.m; T.to_pickle('T.pkl')
print(f"\nTRADES: {len(T)} simulated ({T.groupby('season').size().to_dict()}); with a hit-odds player on either side {T.anyodds.sum()}")
print(f"   spread of the reads: Market sd {T.m.std() * 100:.1f} pts, Hold sd {T.h.std() * 100:.1f} pts, Hit sd {T[T.anyodds].d.std():.2f} hits; realized 12-month edge sd {T.r12.std() * 100:.0f} pts, 24-month {T.r24.std() * 100:.0f} pts")
