#!/usr/bin/env python3
"""J143 (PLAN.md): the League tab's playoff odds against the redraft site's, on the same public leagues. usage: python3 lab.py ODDS.jsonl {--trial|--run}      (after collect.py, prep.py, odds.mjs)
--trial: outcomes drawn from either formula's own chances: how often the look passes. --run: what really happened, once; out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
FLOOR, NEED, BAND, FAR, DRAWS = .01, 4, 500, .04, 4000      # N331
CUT = [-.01, .02, .1, .25, .5, .75, .9, .98, 1]


def gap(d, a, b, draws=DRAWS):
    """Brier of a less Brier of b, and its 95% range drawing leagues"""
    x = ((d[a] - d.made) ** 2 - (d[b] - d.made) ** 2).groupby(d.lg).agg(["sum", "count"]).values; v = x[np.random.default_rng(7).integers(0, len(x), (draws, len(x)))].sum(1); return x[:, 0].sum() / x[:, 1].sum(), *np.percentile(v[:, 0] / v[:, 1], [2.5, 97.5])


def bands(d, c):
    return d.assign(b=pd.cut(d[c], CUT)).groupby("b", observed=True).agg(said=(c, "mean"), did=("made", "mean"), n=("made", "size"))


def look(d, draws=DRAWS):
    g, g0 = gap(d, "N", "D", draws), gap(d, "N", "D0", draws); base = ((d.D - d.made) ** 2).mean(); s = d.groupby("s").apply(lambda x: ((x.N - x.made) ** 2 - (x.D - x.made) ** 2).mean(), include_groups=False); b = bands(d, "N"); far = (b.said - b.did).abs()[b.n >= BAND].max()
    rules = [g[0] <= -FLOOR * base and g[2] < 0, int((s < 0).sum()) >= NEED, far <= FAR, g0[2] < 0]; return dict(g=g, g0=g0, s=s, far=far, rules=rules, ok=all(rules))


def main(f, real):
    d = pd.read_json(f, lines=True); print(f"{len(d)} team-weeks of {d.lg.nunique()} leagues, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in d.groupby("s")) + ", after Weeks " + " ".join(map(str, sorted(d.k.unique()))))
    if not real:
        r = np.random.default_rng(1)
        for c in ("N", "D"): print(f"trial, outcomes drawn from {c}'s own chances: passes {sum(look(d.assign(made=(r.random(len(d)) < d[c]).astype(int)), 400)['ok'] for _ in range(40))} of 40")
        return
    B = lambda c, x=d: ((x[c] - x.made) ** 2).mean(); print("Brier score of making the playoffs: " + ", ".join(f"{n} {B(c):.4f}" for c, n in (("R", "records alone"), ("D0", "League tab without the lineup"), ("D", "League tab"), ("P", "redraft without the lineup"), ("N", "redraft"))))
    o = look(d); t = o["s"].std(ddof=1) / np.sqrt(5) * 2.776; print(f"N against D: {o['g'][0]:+.4f} [95% {o['g'][1]:+.4f}, {o['g'][2]:+.4f}] | by season " + " ".join(f"{k} {v:+.4f}" for k, v in o["s"].items()) + f" | the five seasons alone [{o['s'].mean() - t:+.4f}, {o['s'].mean() + t:+.4f}] | N against D0 {o['g0'][0]:+.4f} [{o['g0'][1]:+.4f}, {o['g0'][2]:+.4f}]"); print("  after Week: " + "; ".join(f"{k} D {B('D', x):.4f} N {B('N', x):.4f}" for k, x in d.groupby("k")))
    for c, n in (("D", "League tab"), ("N", "redraft")): print(f"  {n}, said / did (team-weeks): " + "; ".join(f"{100 * x.said:.0f} / {100 * x.did:.0f} ({x.n})" for x in bands(d, c).itertuples()))
    print(f"  (a) 1% and its range under 0: {o['rules'][0]} | (b) {int((o['s'] < 0).sum())} of 5 seasons: {o['rules'][1]} | (c) furthest band {100 * o['far']:.1f} points: {o['rules'][2]} | (d) better than D0: {o['rules'][3]} -> {'PASSES' if o['ok'] else 'no pass'}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--trial", "--run"): sys.exit(__doc__)
    if sys.argv[2] == "--trial": print(stamp(__file__)); main(sys.argv[1], False)
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(sys.argv[1], True)
