import os, pickle, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from stamp import stamp; print(stamp(__file__))
R = pickle.load(open(os.path.expanduser("~/proj_lab/where/R.pkl"), "rb")); R = R[(R.S4 >= 5) & R.position.isin(["QB", "RB", "WR", "TE"]) & R.season.between(2022, 2025)].copy(); R["e"] = R.ppr - R.S4
print(f"{len(R)} player-games with 5+ points projected, seasons {sorted(R.season.unique())}")
var = lambda g: float((g.e ** 2).mean())
print("\n1. spread (root of the mean squared error) by position and projection")
R["band"] = pd.cut(R.S4, [5, 8, 11, 14, 17, 40], right=False); print(R.groupby(["position", "band"], observed=True).apply(var).pow(.5).unstack().round(1).to_string())
print("\n2. same position and projection, split by how wild his season was so far (ppr_sd, 4+ games)")
Q = R[(R.games_played_std >= 4) & R.ppr_sd.notna()].copy(); Q["b2"] = Q.groupby("position").S4.transform(lambda s: pd.qcut(s, 8, labels=False)); Q["third"] = Q.groupby(["position", "b2"]).ppr_sd.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=False))
T = {}
for p, g in Q.groupby("position"):
    v = [var(g[g.third == k]) for k in (0, 1, 2)]; T[p] = v[2] - v[0]; print(f"{p}: n {len(g)}, mean projection {[round(g[g.third == k].S4.mean(), 1) for k in (0, 1, 2)]}, mean error {[round(g[g.third == k].e.mean(), 2) for k in (0, 1, 2)]}, spread calm {v[0] ** .5:.2f} middle {v[1] ** .5:.2f} wild {v[2] ** .5:.2f}, extra variance {v[2] - v[0]:+.1f}")
print("\n3. errors that go together (mean product of the two errors, and the correlation)")
first = R.sort_values("S4", ascending=False).drop_duplicates(["season", "week", "team", "position"]); W = first.pivot(index=["season", "week", "team"], columns="position", values="e")
opp = None
for c in ("opponent_team", "opp", "opponent"):
    if c in R.columns: opp = c; break
C = {}
for p in ("WR", "TE", "RB"):
    a = W[["QB", p]].dropna(); C[p] = float((a.QB * a[p]).mean()); print(f"QB with his own first {p}: {C[p]:+.1f}, r {a.QB.corr(a[p]):+.2f}, {len(a)} games")
if opp:
    m = first.set_index(["season", "week", "team"])[opp]; m = m[~m.index.duplicated()]; O = W.join(m.rename("o")).reset_index(); X = O.merge(O, left_on=["season", "week", "o"], right_on=["season", "week", "team"], suffixes=("", "_x"))
    for p in ("QB", "WR", "RB"): a = X[["QB", p + "_x"]].dropna(); print(f"QB with the other team's first {p}: {(a.QB * a[p + '_x']).mean():+.1f}, r {a.QB.corr(a[p + '_x']):+.2f}, {len(a)} games")
print("\n4. the sum")
U = R[R.S4 >= 8]; V = {p: var(U[U.position == p]) for p in ("QB", "RB", "WR", "TE")}; side = V["QB"] + 2 * V["RB"] + 3 * V["WR"] + V["TE"] + 4.7 ** 2 + 6.5 ** 2; s = (2 * side) ** .5
print(f"spread of a whole game: {s:.1f} points")
worth = lambda v, b: b / s * v / (2 * s)
for name, v in [(f"{p}: the wild third instead of the calm third", T[p]) for p in T] + [("a receiver instead of a back at the same projection", V["WR"] - V["RB"]), ("his own quarterback's first receiver, at the same projection as another (twice the product)", 2 * C["WR"])]:
    print(f"{name}: " + ", ".join(f"{b} behind {worth(v, b):+.2f}" for b in (10, 20, 30)) + " projected points")
