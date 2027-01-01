"""How much room is left in the order? (Dec 31 2026; a reading, no rule, picks nothing.) If a model's odds were exactly right, luck would still put some pairs the wrong way round. Results are drawn from our own held-out odds 400 times and put in order by those same odds: that is the
most a model knowing what ours knows could get. Beside it, what ours really got, and draft order. Well under it: our odds are off somewhere. At it: only new information helps.

    python3 read.py > read.txt
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "b2s_forms"), os.path.join(BT, "rookies_v2"), os.path.join(BT, "rookie_qb_two"), os.path.join(BT, "prospects_v3")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import live_on_b2s as L, ahead as A, forms as F, grade as G; from nextup import LEARN, future, pairs; sys.argv = ARGS
from stamp import stamp
rng = np.random.default_rng(1); DRAWS = 400


def drawn(P, marks):
    """one result a man from his chances at the marks (the first: a season that counts)"""
    x = np.array([0., *marks[1:], marks[-1] + 2]); u = rng.random(len(P)); j = (P > u[:, None]).sum(1); lo = np.where(j > 0, x[np.clip(j - 1, 0, len(x) - 2)], 0); return np.where(j > 0, lo + (x[np.clip(j, 1, len(x) - 1)] - lo) * rng.random(len(P)), 0)


def share(s, y, yr): o = pairs(np.asarray(s, float), np.asarray(y, float), yr, np.ones(len(yr), bool)); return sum(a for a, _ in o.values()), sum(b for _, b in o.values())


def line(name, sets):
    """sets: [(pos, his score, his draft place, result, class, curve, marks)]"""
    real, dr, top = ([share(s, y, yr) for s, pk, y, yr, P, m in sets], [share(-pk, y, yr) for s, pk, y, yr, P, m in sets], [[share(s, drawn(P, m), yr) for s, pk, y, yr, P, m in sets] for _ in range(DRAWS)]); f = lambda q: 100 * sum(a for a, _ in q) / sum(b for _, b in q); t = [f(q) for q in top]
    print(f"  {name:28s} draft order {f(dr):.1f}, ours {f(real):.1f}, the most our own odds allow {np.mean(t):.1f} (luck alone moves it {np.quantile(t, .05):.1f} to {np.quantile(t, .95):.1f})", flush=True)


if __name__ == "__main__":
    print("\n".join([stamp(__file__, os.path.basename(__file__)), "Pairs of one class and position in the right order, in 100, counted by the points between them. Every class by fits that never saw it", "", "Prospects 2.0, classes 2011-2023, best two of Years 1-3 (QB best one)"]))
    S_ = []
    for pos in ("QB", "RB", "WR", "TE"):
        D, _ = L.frame(pos); B = D[D.yr.between(2011, 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); six = L.SIX[pos]; ks = [k for k in L.CURVE if (B.best_two >= k - 1e-9).sum() >= 4]; P, Q = (L.held(B, lambda T, U: L.odds(pos, T, U, "two", m)) for m in (ks, six)); row = (Q @ np.diff([0, *six]), B.pick.values.astype(float), B.best_two.values, B.yr.values, P, ks); line(pos, [row]); S_.append(row)
    line("all four", S_); S_ = []; print(f"\nRookies 2.0 at the end of the rookie year, classes 2011-{LEARN}, best two of Years 2-4 (QB best one)")
    for pos, S in F.SPEC.items():
        R, W = G.load(pos); D0, _ = L.frame(pos); keep = pd.MultiIndex.from_frame(D0[["yr", "pick"]]); R, W = (x[(x.yr <= G.LAST) & pd.MultiIndex.from_frame(x[["yr", "pick"]]).isin(keep)].reset_index(drop=True) for x in (R, W)); know = future(pos, R)[1]; pr = A.draft_day(pos, R); D = A.season(R, W, S, [0, 4, 8, 12, F.FINAL]); var = A.spread(W, R, S); yr = R.yr.values; A.GRID = [.01, *[float(x) for x in range(2, 31, 2)]]; keepm = A.middle; A.middle = lambda P, g: P.copy(); C = np.full((len(R), len(A.GRID)), np.nan); O = np.full((len(R), 6), np.nan)
        for c in np.unique(yr[~np.isnan(know)]): f, *_ = A.blend(D, pr[c], var, know, yr, S, (c,), pos); q = D[(D.k == F.FINAL) & (yr[D.i.values] == c)]; p, z = f(q, pr[c], True); O[q.i.values], C[q.i.values] = p, np.minimum.accumulate(z, 1)
        A.middle = keepm; g = ~np.isnan(know); o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; row = (O[g] @ o, R.pick.values.astype(float)[g], know[g], yr[g], C[g], A.GRID); line(pos, [row]); S_.append(row)
    line("all four", S_)
