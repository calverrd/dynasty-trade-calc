"""Check of Gemini's two main points on ev5 (Dec 5). (1) Right after Year 2, among players who missed in Year 2: the
Stage A odds vs a fit made only on those players. (2) In-season clinching: what a player at or above the mark with 8+
games needs from here. Offline; nothing built for the site."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from lab import _pairs
T = pd.read_pickle('T_update.pkl'); HIT = {'WR': 14, 'RB': 15, 'TE': 12}
ll = lambda y, q: float(-np.mean(y * np.log(np.clip(q, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(np.clip(1 - q, 1e-4, 1 - 1e-4))))
def wauc(s, y, c):
    num = den = 0
    for cl in np.unique(c): a, b = _pairs(s[c == cl], y[c == cl]); num += a; den += b
    return num / den if den else np.nan
def loco(E, y, cols, C=0.3):
    X = E[cols].astype(float).values; out = np.full(len(E), np.nan)
    for c in np.unique(E.yr):
        tr, te = (E.yr != c).values, (E.yr == c).values
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        out[te] = LogisticRegression(C=C, max_iter=4000).fit((X[tr] - mu) / sd, y[tr]).predict_proba((X[te] - mu) / sd)[:, 1]
    return out
print('== (1) After Year 2, players who did not hit in Year 2. Target: hit in Year 3 ==')
for pos in ('WR', 'RB', 'TE'):
    E = T[(T.pos == pos) & T.settled & (T.w == 18) & (T.hit2 == 0)].reset_index(drop=True); y = E.hit3.values; c = E.yr.values
    E['tg'] = np.where(E.yr + 1 <= 2020, 16, 17); E['y2sh'] = E.y2n / E.tg
    p = loco(E, y, ['l0', 'y2ppg', 'y2sh'])
    print(f"  {pos}: n {len(E)}, hit in Year 3: {int(y.sum())} | odds add up: site {E.p0.sum():.1f}, fit on these players only {p.sum():.1f} | within-class AUC {wauc(E.p0.values, y, c):.3f} -> {wauc(p, y, c):.3f} | log loss {ll(y, E.p0.values):.3f} -> {ll(y, p):.3f}")
    s = []
    for lo, hi in [(0, 10), (10, 25), (25, 50), (50, 101)]:
        b = E[(p * 100 >= lo) & (p * 100 < hi)]
        if len(b): s.append(f"{lo}-{min(hi, 100)}%: {int(b.hit3.sum())}/{len(b)}")
    print('      by updated band: ' + ' | '.join(s))
print('\n== (2) Clinching arithmetic: a season counts with 8+ games, on PPG over games played ==')
for n, pos, ppg, g, left in [('Bucky Irving', 'RB', 18.9, 11, 6), ('Matthew Golden', 'WR', 16.4, 11, 5), ('Ashton Jeanty', 'RB', 16.0, 12, 5), ('Tetairoa McMillan', 'WR', 14.9, 11, 5), ('Marvin Harrison Jr.', 'WR', 6.7, 8, 5)]:
    need = (HIT[pos] * (g + left) - ppg * g) / left
    print(f"  {n}: {ppg} PPG in {g} games, mark {HIT[pos]}: needs {need:.1f} PPG over {left} more games" + ('; already has 8 games, so sitting out the rest finishes him above the mark' if ppg >= HIT[pos] and g >= 8 else ''))
# how often a player at the mark after 8+ games through week 12 finished the season at the mark (finished classes)
print('\n== (3) History: at the mark with 8+ games through Week 12 of Year 2 -> finished Year 2 at the mark ==')
for pos in ('WR', 'RB', 'TE'):
    E = T[(T.pos == pos) & T.settled & (T.w == 12) & (T.g2 >= 8) & (T.ppg2 >= HIT[pos])]
    E1 = E[E.ppg2 >= HIT[pos] + 1.5]
    print(f"  {pos}: {int(E.hit2.sum())} of {len(E)} finished at the mark; of those 1.5+ PPG above it: {int(E1.hit2.sum())} of {len(E1)}")
