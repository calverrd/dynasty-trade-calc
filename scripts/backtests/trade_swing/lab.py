#!/usr/bin/env python3
"""J147 (PLAN.md): how far a better lineup moves the playoff odds, against what happened. usage: python3 lab.py ODDS.jsonl {--trial|--run}      (J143's rows, one_odds/odds.mjs)"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
DRAWS, HOLD, CUT = 1000, .01, [-1, -.15, -.08, -.03, .03, .08, .15, 1]      # N335
lo = lambda p: np.log(p / (1 - p))


def fit(X, y, w):
    b = np.zeros(X.shape[1])
    for _ in range(12):
        p = 1 / (1 + np.exp(-X @ b)); b = b + np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X + 1e-9 * np.eye(len(b)), X.T @ (w * (y - p)))
    return b


def size(d, a, b, y, draws=DRAWS):
    """the weight on the move (a less b in log odds) beside the odds without it, and its 95% range drawing leagues"""
    q, p = lo(d[a].clip(HOLD, 1 - HOLD).values), lo(d[b].clip(HOLD, 1 - HOLD).values); X = np.c_[np.ones(len(d)), p, q - p]; g = pd.factorize(d.lg)[0]; n = g.max() + 1; r = np.random.default_rng(3)
    one = fit(X, y, np.ones(len(d))); more = [fit(X, y, np.bincount(r.integers(0, n, n), minlength=n)[g].astype(float))[2] for _ in range(draws)]; return one, (np.percentile(more, [2.5, 97.5]) if draws else None)


def main(f, real):
    d = pd.concat([pd.read_json(x, lines=True) for x in f.split(",")], ignore_index=True); print(f"{len(d)} team-weeks of {d.lg.nunique()} leagues, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in d.groupby("s")) + ", after Weeks " + " ".join(map(str, sorted(d.k.unique()))))
    for nm, a, b in (("League tab", "D", "D0"), ("redraft formula", "N", "P")):
        if not real:
            r = np.random.default_rng(1); q, p = (lo(d[c].clip(HOLD, 1 - HOLD)) for c in (a, b)); half = 1 / (1 + np.exp(-(p + .5 * (q - p)))); draw = lambda x: np.mean([size(d, a, b, (r.random(len(d)) < x).astype(float), 0)[0][2] for _ in range(20)])
            print(f"trial, {nm}: outcomes by its own odds give a weight of {draw(d[a].clip(HOLD, 1 - HOLD)):.2f}, with the lineup counting half {draw(half):.2f}"); continue
        y = d.made.values.astype(float); w, ci = size(d, a, b, y); print(f"\n{nm}: the weight on the lineup's move {w[2]:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] (1 = the right size); on the odds without it {w[1]:.2f}; by season " + " ".join(f"{s}:{size(x, a, b, x.made.values.astype(float), 0)[0][2]:.2f}" for s, x in d.groupby("s")))
        g = d.assign(m=pd.cut(d[a] - d[b], CUT)).groupby("m", observed=True).agg(was=(b, "mean"), said=(a, "mean"), did=("made", "mean"), n=("made", "size")); print("  moved by (points): without / with / did (team-weeks)")
        for m, x in g.iterrows(): print(f"  {100 * m.left:+.0f} to {100 * m.right:+.0f}: {100 * x.was:.0f} / {100 * x.said:.0f} / {100 * x.did:.0f} ({x.n:.0f})")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--trial", "--run"): sys.exit(__doc__)
    if sys.argv[2] == "--trial": print(stamp(__file__)); main(sys.argv[1], False)
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(sys.argv[1], True)
