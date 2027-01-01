#!/usr/bin/env python3
"""J150 (PLAN.md): the redraft power rankings: the projected lineup alone, or the playoff odds' formula? usage: python3 lab.py ROWS.jsonl --selftest | --run      (ROWS: move_worth/rows.mjs on J149's leagues)"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
PAST, NOW, PULL = .5, .57, 4      # the site's STRENGTH.past, STRENGTH.now, MEAN_PULL_GAMES
NAMES = dict(A="the lineup alone (today)", B="the playoff odds' formula", C="points so far alone")


def scores(d): now = d.old + d.move; return d.assign(A=now, B=PAST * d.past * d.k / (d.k + PULL) + NOW * now, C=d.past)


def pairs(d):
    """one row for two teams of a league at one week: 1, 0.5 or 0 for each ranking"""
    out = []
    for (lg, k), g in d.groupby(["lg", "k"], sort=False):
        i, j = np.triu_indices(len(g), 1); y = g.next.values; s = np.sign(y[i] - y[j]); o = dict(lg=lg, k=k, s=g.s.iloc[0], n=(s != 0).sum())
        for c in "ABC": v = g[c].values; t = np.sign(v[i] - v[j]); o[c] = ((t == s) + .5 * (t == 0))[s != 0].sum()
        out.append(o)
    return pd.DataFrame(out)


def gap(p, a, b, draws=2000):
    L = p.groupby("lg")[["n", a, b]].sum(); r = np.random.default_rng(7).integers(0, len(L), (draws, len(L))); n, x = L.n.values, (L[a] - L[b]).values
    return 100 * x.sum() / n.sum(), *np.percentile(100 * x[r].sum(1) / n[r].sum(1), [2.5, 97.5])


def look(d):
    p = pairs(scores(d)); sh = lambda q, c: 100 * q[c].sum() / q.n.sum(); m, lo, hi = gap(p, "B", "A"); by = {s: sh(q, "B") - sh(q, "A") for s, q in p.groupby("s")}; wk = {k: (sh(q, "A"), sh(q, "B"), sh(q, "C")) for k, q in p.groupby("k")}; c = gap(p, "B", "C")
    rules = [lo > 0, all(v > 0 for v in by.values()), all(v[1] > v[0] for v in wk.values()), c[0] > 0]; return dict(p=p, share={x: sh(p, x) for x in "ABC"}, g=(m, lo, hi), by=by, wk=wk, c=c, rules=[bool(x) for x in rules])


def tell(d, o):
    print(f"{len(d)} team-weeks of {d.lg.nunique()} leagues, {int(o['p'].n.sum())} pairs, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in d.groupby("s")) + ", after Weeks " + " ".join(map(str, sorted(d.k.unique()))))
    print("which team scores more the rest of the way, called right in 100: " + ", ".join(f"{NAMES[c]} {v:.1f}" for c, v in o["share"].items()))
    print("B over A {:+.2f} [{:+.2f}, {:+.2f}]; B over C {:+.2f} [{:+.2f}, {:+.2f}]".format(*o["g"], *o["c"])); print("B over A by season: " + " ".join(f"{s} {v:+.2f}" for s, v in o["by"].items())); print("by week, A / B / C: " + "; ".join(f"{k}: {a:.1f} / {b:.1f} / {c:.1f}" for k, (a, b, c) in o["wk"].items()))
    print("(a) range above 0, (b) every season, (c) every week, (d) over points so far:", o["rules"], "->", "PASSES" if all(o["rules"]) else "no pass")


def selftest(d):
    bad = 0
    def ok(m, c): nonlocal bad; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {m}")
    r = np.random.default_rng(3); s = scores(d); sd = np.hypot(25 / np.sqrt(d.left), 8)      # made-up results on the real rows: J148's noise
    f = lambda y: look(d.assign(next=y)); a = [f(s.A * .8 + r.normal(0, sd)) for _ in range(5)]; ok(f"only the lineup matters: no pass ({[round(x['g'][0], 2) for x in a]})", not any(all(x["rules"]) for x in a))
    b = [f(s.B + r.normal(0, sd)) for _ in range(5)]; ok(f"the formula is true: passes ({[round(x['g'][0], 2) for x in b]})", all(all(x["rules"]) for x in b)); c = [f(s.C * .9 + r.normal(0, sd)) for _ in range(5)]; ok(f"only points so far matter: no pass, C is better ({[round(x['c'][0], 2) for x in c]})", not any(all(x["rules"]) for x in c))
    t = pairs(scores(pd.DataFrame(dict(lg=[1, 1, 1], k=6, s=2021, past=[3., 1., 1.], old=[1., 2., 2.], move=0., next=[5., 1., 1.])))).iloc[0]; ok("by hand: two pairs (the tied result is left out); the lineup calls neither right, points so far both", t.n == 2 and t.A == 0 and t.C == 2)
    print("all passed" if not bad else f"{bad} failed"); return bad


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--selftest", "--run"): sys.exit(__doc__)
    d = pd.read_json(sys.argv[1], lines=True)
    if sys.argv[2] == "--selftest": sys.exit(1 if selftest(d) else 0)
    with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); tell(d, look(d))
