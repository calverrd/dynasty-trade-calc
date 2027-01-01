#!/usr/bin/env python3
"""J148 (PLAN.md): a lineup made better by a move: how many points a week does it bring for each point projected? usage: python3 lab.py ROWS.jsonl {--trial|--run}      (after rows.mjs)"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
DRAWS, FULL, NOW, CUT = 1000, 1.0, .57, [-99, -8, -3, -.5, .5, 3, 8, 99]      # N336; .57 = the redraft site's STRENGTH.now


def fit(d, c, y="next", w=None):
    X = np.c_[np.ones(len(d)), d[["past", "old", c]].values]; w = d.left.values * (1.0 if w is None else w); return np.linalg.lstsq(X * np.sqrt(w)[:, None], d[y].values * np.sqrt(w), rcond=None)[0]


def ranged(d, c, y="next", draws=DRAWS):
    g = pd.factorize(d.lg)[0]; n = g.max() + 1; r = np.random.default_rng(5); return fit(d, c, y), np.percentile([fit(d, c, y, np.bincount(r.integers(0, n, n), minlength=n)[g])[3] for _ in range(draws)], [2.5, 97.5])


def call(lo, hi): return "counts in full" if lo <= FULL <= hi and not lo <= NOW <= hi else "counts as the redraft site has it" if lo <= NOW <= hi and not lo <= FULL <= hi else "can't say" if lo <= NOW <= hi else "neither"


def main(f, real):
    d = pd.read_json(f, lines=True); print(f"{len(d)} team-weeks of {d.lg.nunique()} leagues, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in d.groupby("s")) + f"; lineup moved by half a point or more in {(d.move.abs() >= .5).sum()}, by a trade in {((d.trade.abs() >= .5) & (d.swap == 1)).sum()}")
    if not real:
        sd = np.hypot(25 / np.sqrt(d.left.values), 8); r = np.random.default_rng(1)
        for c in ("move", "trade"):
            for t in (FULL, NOW): v = [ranged(d.assign(y=.5 * d.past + .57 * d.old + t * d[c] + r.normal(0, sd)), c, "y", 200)[1] for _ in range(10)]; print(f"trial, {c}, a point worth {t}: range on average [{np.mean([x[0] for x in v]):.2f}, {np.mean([x[1] for x in v]):.2f}]; called right {sum(call(*x) == call(t - .01, t + .01) for x in v)} of 10")
        return
    for c, nm in (("move", "every move (trades, waivers, drops)"), ("trade", "men who went from one team to another only")):
        b, ci = ranged(d, c); print(f"\n{nm}: a projected point a week brought {b[3]:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] -> {call(*ci)}; beside it the points so far {b[1]:.2f}, the lineup held before {b[2]:.2f}; by season " + " ".join(f"{s}:{fit(x, c)[3]:.2f}" for s, x in d.groupby("s")))
        q = d.assign(rest=d.next - b[0] - b[1] * d.past - b[2] * d.old); up, dn = q[q[c] > 0], q[q[c] < 0]; print("  better lineups only {:.2f}, worse only {:.2f}".format(*((x.rest * x[c] * x.left).sum() / (x[c] ** 2 * x.left).sum() for x in (up, dn))))
        g = q.groupby(pd.cut(q[c], CUT), observed=True).apply(lambda x: pd.Series(dict(said=np.average(x[c], weights=x.left), did=np.average(x.rest, weights=x.left), n=len(x))), include_groups=False); print("  projected / brought, points a week (team-weeks): " + "; ".join(f"{x.said:+.1f} / {x.did:+.1f} ({x.n:.0f})" for x in g.itertuples()))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--trial", "--run"): sys.exit(__doc__)
    if sys.argv[2] == "--trial": print(stamp(__file__)); main(sys.argv[1], False)
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(sys.argv[1], True)
