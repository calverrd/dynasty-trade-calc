#!/usr/bin/env python3
"""Would more draft classes help? (PLAN.md; a reading, no rule, picks nothing.) Each class is scored by the page's own fits learned on all the other classes, and on half and three quarters of them picked at random.
A fit's error falls with the classes it learns from about as 1 / (how many), so the step from half to all is about what endless classes would still bring.
usage: python3 read.py {prospects|rookies} [DRAWS] >> read.txt"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "own_ideas")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import lab as X; sys.argv = ARGS
from stamp import stamp                     # noqa: E402
from nextup import pairs                    # noqa: E402
L, A, F, G = X.L, X.A, X.F, X.G; SHARE = (.5, .75, 1.)


def line(name, T, n):
    """T: one row a man and draw: pos, yr, share, error, his score, his result"""
    base = T[T.share == 1.].groupby("yr").err.mean(); rng = np.random.default_rng(3); c = np.array(sorted(T.yr.unique())); ix = rng.integers(0, len(c), (20000, len(c)))
    for s in SHARE[:-1]:
        d = T[T.share == s].groupby("yr").err.agg(["sum", "size"]); a = T[T.share == 1.].groupby("yr").err.agg(["sum", "size"]); g = d["sum"] / d["size"] - a["sum"] / a["size"]; w = a["size"].values; z = (g.values[ix] * w[ix]).sum(1) / w[ix].sum(1); print(f"  {name:10s} {s:.0%} of the classes: error {(g.values * w).sum() / w.sum():+.4f} against all of them [95% {np.quantile(z, .025):+.4f}, {np.quantile(z, .975):+.4f}]")
def order(T):
    o = {}
    for s in SHARE:
        q = [pairs(x.score.values.astype(float), x.y.values.astype(float), x.yr.values, np.ones(len(x), bool)) for _, x in T[T.share == s].groupby(["pos", "draw"])]; o[s] = 100 * sum(a for r in q for a, _ in r.values()) / sum(b for r in q for _, b in r.values())
    return ", ".join(f"{s:.0%} {v:.2f}" for s, v in o.items())


def prospects(N):
    rng = np.random.default_rng(138); D = X.prospects(); O = []
    for p, B in D.items():
        m = L.SIX[p]; yr = B.yr.values; c_ = np.unique(yr); Y = (B.best_two.values[:, None] >= np.array(m) - 1e-9) * 1.; w = np.r_[m[0], np.diff(m)]
        for c in c_:
            oth = c_[c_ != c]; q = yr == c
            for s in SHARE:
                for j in range(1 if s == 1 else N):
                    while True:      # a half without one hit at the top mark can't be fitted: drawn again
                        a = np.isin(yr, oth if s == 1 else rng.choice(oth, int(round(s * len(oth))), replace=False))
                        if Y[a].any(0).all(): break
                    P = L.odds(p, B[a], B[q], "two", m); O.append(pd.DataFrame(dict(pos=p, yr=c, share=s, draw=j, err=X.ll(Y[q], P).mean(1), score=P @ w, y=B.best_two.values[q])))
    return pd.concat(O)


def job(a):
    p, c, s, drop, j = a; Z = K[p]; R, W, S, yr = Z["R"], Z["W"], Z["S"], Z["yr"]; u = Z["v"]; D, var, pr = Z["D"], Z["var"], Z["prior"]; f, *_ = A.blend(D, pr[c], var, u, yr, S, (c, *drop), p); q = D[(D.k == F.FINAL) & (yr[D.i.values] == c)]; P = f(q, pr[c]); m = np.array(S["rungs"]); y = u[q.i.values]
    return pd.DataFrame(dict(pos=p, yr=c, share=s, draw=j, err=X.ll((y[:, None] >= m - 1e-9) * 1., P).mean(1), score=P @ np.r_[m[0], np.diff(m)], y=y))
def start(x): K.update(x)
K = {}
def rookies(N):
    from concurrent.futures import ProcessPoolExecutor
    rng = np.random.default_rng(138); J = []; Q = X.rookies()
    for p, Z in Q.items():
        Z["D"] = A.season(Z["R"], Z["W"], Z["S"], [0, 4, 8, 12, F.FINAL]); Z["var"] = A.spread(Z["W"], Z["R"], Z["S"]); Z["prior"] = A.draft_day(p, Z["R"]); c_ = np.unique(Z["yr"])
        for c in c_:
            oth = c_[c_ != c]; J += [(p, c, s, tuple(rng.choice(oth, len(oth) - int(round(s * len(oth))), replace=False)) if s < 1 else (), j) for s in SHARE for j in range(1 if s == 1 else N)]
    with ProcessPoolExecutor(3, initializer=start, initargs=(Q,)) as ex: return pd.concat(list(ex.map(job, J, chunksize=4)))


if __name__ == "__main__":
    what, N = ARGS[1], int(ARGS[2]) if len(ARGS) > 2 else 20; print(stamp(__file__)); T = (prospects if what == "prospects" else rookies)(N)
    print(f"{'Prospects 2.0, classes 2011-2023' if what == 'prospects' else 'Rookies 2.0 at the end of the rookie year, classes 2011-2022'}; {len(T[T.share == 1])} men, {N} random halves a class; error = log loss over the six marks, {T[T.share == 1].err.mean():.4f} with all the other classes"); line("all four", T, N)
    for p in F.SPEC: line(p, T[T.pos == p], N)
    print("  pairs in the right order, in 100: " + order(T) + "\n")
