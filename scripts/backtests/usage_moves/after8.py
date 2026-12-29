"""J70, after look 13: the mended list E beside the live Movers list, for the page's sentences. python3 -W ignore after8.py REPO DP_GIT_CLONE"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, "lab8.py"); exec(compile(open(__file__).read(), __file__, "exec"))
A = []
for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
    for sg in (1, -1): A.append(g[g.floorA & (g.d * sg >= 8)].assign(k=lambda t: t.d * sg).nlargest(15, "k").assign(sg=sg))
A = pd.concat(A); N = L["N"]
for nm, c in (("expected", "bx"), ("real", "bp")):
    d = (gain(N, c) - gain(A, c)).groupby(level="y").mean(); b = d.values[rng.integers(0, len(d), (10000, len(d)))].mean(1); lo, hi = np.percentile(b, [5 / 13, 100 - 5 / 13]); print(f"{nm} points a game the listed way, {SCORE}-{LAST}: Movers {gain(A, c).mean():+.2f} (risers {gain(A, c, 1).mean():+.2f}, fallers {gain(A, c, -1).mean():+.2f}), mended list E {gain(N, c).mean():+.2f} (risers {gain(N, c, 1).mean():+.2f}, fallers {gain(N, c, -1).mean():+.2f}); gap {d.mean():+.2f} (seasons resampled, k=13 range {lo:+.2f} to {hi:+.2f}), better in {(d > 0).sum()} of {len(d)} seasons")
print(f"places: Movers {len(A)}, mended list E {len(N)}")
