"""VERSUS.md: our number, Sleeper's and the experts' against what managers of public leagues started, where they disagree. usage: python3 versus.py > out/versus.txt        python3 versus.py 14 > out/versus_14.txt (weeks 1 to 14 only)"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from stamp import stamp; print(stamp(__file__, "VERSUS.md"))
R = pd.read_pickle(os.path.expanduser("~/proj_lab/crowd/R.pkl")); R = R[R.sh.between(.05, .95)]; rows = []
if sys.argv[1:]: R = R[R.week <= int(sys.argv[1])]; print(f"Weeks 1 to {sys.argv[1]} only")
for (y, w, p), g in R.groupby(["season", "week", "position"]):
    a, b = np.triu_indices(len(g), 1); sh, pts = g.sh.values, g.ppr.values; m = np.abs(sh[a] - sh[b]) >= .10; a, b = a[m], b[m]; s = np.sign(sh[a] - sh[b]); won = .5 + .5 * np.sign(pts[a] - pts[b]) * s      # the managers' man did better: 1
    for nm, c in (("ours", "now"), ("Sleeper's", "sl"), ("the experts'", "ep")):
        v = g[c].values; d = np.sign(v[a] - v[b]); k = (d * s < 0) & ~np.isnan(v[a] - v[b]); rows.append((y, w, p, nm, int(k.sum()), float((1 - won[k]).sum()), float(-((pts[a] - pts[b]) * s)[k].sum()), len(a), float(won.sum())))
T = pd.DataFrame(rows, columns=["season", "week", "position", "who", "n", "right", "points", "all", "crowd"]); rng = np.random.default_rng(11)
q = T[T.who == "ours"]; print(f"{len(R)} player-weeks started in 5% to 95% of leagues; {q['all'].sum()} pairs the managers lean on, and their man did better in {100 * q.crowd.sum() / q['all'].sum():.1f} of 100\n")
def line(d, lab):
    W = d.groupby(["season", "week"])[["n", "right", "points"]].sum().values; i = rng.integers(0, len(W), (4000, len(W))); z = W[i].sum(1); r = np.quantile(100 * z[:, 1] / z[:, 0], [.025, .975]); e = np.quantile(z[:, 2] / z[:, 0], [.025, .975]); t = W.sum(0)
    print(f"  {lab}: {int(t[0])} pairs; right {100 * t[1] / t[0]:.1f} of 100 [95% {r[0]:.1f}, {r[1]:.1f}]; {t[2] / t[0]:+.2f} points a pair [{e[0]:+.2f}, {e[1]:+.2f}]")
for nm in ("ours", "Sleeper's", "the experts'"):
    print(f"{nm} number the other way round from the managers"); line(T[T.who == nm], "all four"); [line(T[(T.who == nm) & (T.position == p)], p) for p in ("QB", "RB", "WR", "TE")]; [line(T[(T.who == nm) & (T.season == y)], str(y)) for y in sorted(T.season.unique())] if nm == "ours" else None
