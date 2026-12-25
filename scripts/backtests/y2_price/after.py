"""After the run, with its result known (so none of this can change the verdict): python3 -I after.py DP -> out/after.txt. Where the two halves part, and whether the trade half stands up."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, pandas as pd, lab as Q
from stamp import stamp
L = []
def say(s): print(s, flush=True); L.append(s)
say(stamp(__file__)); D = Q.rows(Q.Values(sys.argv[1])); d = Q.prep(D, "feb"); o = Q.lgt(d.ours); p2 = Q.held(d, Q.X_(d, "feb", o)); g = 1000 * (Q.ll(d.hit, d.price) - Q.ll(d.hit, p2))
say("1. A by class (x 1000): " + ", ".join(f"{c} {v:+.0f}" for c, v in g.groupby(d.yr).mean().items()) + "; the five men who cost it most: " + ", ".join(f"{d.name[i]} {d.yr[i]} {g[i] / 1:+.0f}" for i in g.sort_values().index[:5]))
q = d[~((d.name == "Saquon Barkley"))].drop(columns=["price", "ours", "gap"]).reset_index(drop=True); q = Q.prep(q, "feb"); say("   without Saquon Barkley (our 97%, hurt in both years): A " + Q.txt(1000 * Q.A(q, "feb", Q.lgt(q.ours)))); b, n = Q.B(q, "feb", "feb1", q.gap); say("   and B " + Q.txt(b[:, 0] - b[:, 1], 0, " points"))
b, _ = Q.B(d, "feb", "feb1", d.gap); say("2. B by class, MORE / LESS against expected: " + ", ".join(f"{c} {x:+.0f}% / {y:+.0f}%" for c, (x, y) in zip(Q.CLASSES, b)))
# another way to say what a price should become: the ten nearest prices at any position, other classes
z = d.feb1.fillna(0).values; e = np.zeros(len(d)); v = np.log(d.feb.values)
for i in range(len(d)): k = np.flatnonzero(d.yr.values != d.yr.values[i]); k = k[np.argsort(np.abs(v[k] - v[i]))[:20]]; e[i] = d.feb.values[i] * z[k].sum() / d.feb.values[k].sum()
r = [100 * (z[(d.yr == c) & (d.gap >= Q.GAP)].sum() / e[(d.yr == c) & (d.gap >= Q.GAP)].sum() - z[(d.yr == c) & (d.gap <= -Q.GAP)].sum() / e[(d.yr == c) & (d.gap <= -Q.GAP)].sum()) for c in Q.CLASSES]; say("3. B with the 20 nearest prices of other classes as the yardstick: " + Q.txt(r, 0, " points"))
m = lambda s: (z[s] > e[s]).mean() * 100; say(f"   share of men who beat that yardstick: MORE {m(d.gap >= Q.GAP):.0f}% of {int((d.gap >= Q.GAP).sum())}, LESS {m(d.gap <= -Q.GAP):.0f}% of {int((d.gap <= -Q.GAP).sum())}, the rest {m(d.gap.abs() < Q.GAP):.0f}%")
for G in (5, 15): Q.GAP, k = G, Q.GAP; b, n = Q.B(d, "feb", "feb1", d.gap); say(f"4. B at a {G}-point gap: {Q.txt(b[:, 0] - b[:, 1], 0, ' points')} ({n[0]} MORE, {n[1]} LESS)"); Q.GAP = k
pp = np.column_stack([d.ppg * (d.pos == x) for x in Q.POS]) / 10; w = Q.held(d, np.column_stack([pp, np.log(d.pick) - 4] + [(d.pos == x) * 1.0 for x in Q.POS[1:]])); b, n = Q.B(d, "feb", "feb1", 100 * (w - d.price)); say(f"5. The box score instead of the model (rookie points a game and NFL pick, class left out): B {Q.txt(b[:, 0] - b[:, 1], 0, ' points')} ({n[0]} MORE, {n[1]} LESS)")
rng = np.random.default_rng(1); real = np.mean(r); hit = 0      # shuffle our disagreements among the men of one class and price third
t = d.groupby("yr").feb.rank(pct=True).mul(3).clip(upper=2.999).astype(int).values; N = 2000
for _ in range(N):
    s = d.gap.values.copy()
    for c in Q.CLASSES:
        for h in (0, 1, 2): i = np.flatnonzero((d.yr.values == c) & (t == h)); s[i] = s[rng.permutation(i)]
    x = [z[(d.yr == c) & (s >= Q.GAP)].sum() / e[(d.yr == c) & (s >= Q.GAP)].sum() - z[(d.yr == c) & (s <= -Q.GAP)].sum() / e[(d.yr == c) & (s <= -Q.GAP)].sum() for c in Q.CLASSES]; hit += 100 * np.mean(x) >= real
say(f"6. Disagreements dealt at random among men of the same class and price third: as big a gap {hit} times in {N}")
open(os.path.join(HERE, "out", "after.txt"), "w").write("\n".join(L) + "\n")
