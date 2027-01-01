#!/usr/bin/env python3
"""J151 (PLAN.md): the schedule left, opponents by points so far or by the playoff odds' number. usage: python3 lab.py LEAGUES.json.gz ROWS.jsonl --selftest | --run      (LEAGUES, ROWS: J149's)"""
import gzip, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, "..", *d)) for d in ((), ("power_rank",))]; from stamp import stamp; from season_final import once
import importlib.util
_s = importlib.util.spec_from_file_location("power", os.path.join(HERE, "..", "power_rank", "lab.py")); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)


def rows(L, d):
    """one row a team and week: its opponents' A and B, and what they scored against it, above the league's average of the week"""
    d = P.scores(d); d["tm"] = d.groupby(["lg", "k"]).cumcount(); out = []
    for (lg, k), g in d.groupby(["lg", "k"], sort=False):
        W = L[lg]["weeks"]; ids = [t[0] for t in W[0]]; a, b = (dict(zip(ids, g[c].values)) for c in "AB"); opp = {r: [] for r in ids}
        assert len(ids) == len(g)
        for w in W[k:]:
            m = np.mean([t[2] for t in w]); by = {}
            for t in w: by.setdefault(t[1], []).append((t[0], t[2] - m))
            for p in by.values():
                if len(p) == 2 and p[0][0] != p[1][0]: (x, sx), (y, sy) = p; opp[x].append((y, sy)); opp[y].append((x, sx))
        for r in ids:
            if opp[r]: q = [o for o, _ in opp[r]]; out.append(dict(lg=lg, k=k, s=L[lg]["season"], n=len(q), C=np.mean([g.C.values[ids.index(o)] for o in q]), B=np.mean([b[o] for o in q]), A=np.mean([a[o] for o in q]), next=np.mean([z for _, z in opp[r]])))
    return pd.DataFrame(out)      # A: the lineup alone, kept for the printout; C: points so far, the page's


def look(t):
    p = P.pairs(t); sh = lambda q, c: 100 * q[c].sum() / q.n.sum(); g = P.gap(p, "B", "C"); by = {s: sh(q, "B") - sh(q, "C") for s, q in p.groupby("s")}; miss = {c: float((t[c] - t.next).abs().mean()) for c in "CBA"}
    return dict(p=p, share={c: sh(p, c) for c in "CBA"}, g=g, by=by, miss=miss, zero=float(t.next.abs().mean()), rules=[bool(g[1] > 0), sum(v > 0 for v in by.values()) >= 4, miss["B"] < miss["C"]])


def tell(t, o):
    print(f"{len(t)} team-weeks of {t.lg.nunique()} leagues, {int(o['p'].n.sum())} pairs, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in t.groupby("s")) + f", after Weeks {' '.join(map(str, sorted(t.k.unique())))}, {t.n.mean():.1f} games left on average")
    print("harder schedule called right in 100: points so far (today) {C:.1f}, the odds' number {B:.1f}, the lineup alone {A:.1f}".format(**o["share"])); print("B over today {:+.2f} [{:+.2f}, {:+.2f}]; by season ".format(*o["g"]) + " ".join(f"{s} {v:+.2f}" for s, v in o["by"].items()))
    print("off by, points a game: today {C:.2f}, the odds' number {B:.2f}, the lineup alone {A:.2f}".format(**o["miss"]) + f", every schedule alike {o['zero']:.2f}"); print("(a) range above 0, (b) 4 of 5 seasons, (c) off by less:", o["rules"], "->", "PASSES" if all(o["rules"]) else "no pass")


def selftest(L, d):
    bad = 0
    def ok(m, c): nonlocal bad; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {m}")
    t = rows(L, d); r = np.random.default_rng(5); f = lambda y: look(t.assign(next=y)); sd = 25 / np.sqrt(t.n)
    a = [f(t.C + r.normal(0, sd)) for _ in range(5)]; ok(f"points so far are the truth: no pass ({[round(float(x['g'][0]), 2) for x in a]})", not any(all(x["rules"]) for x in a)); b = [f(t.B + r.normal(0, sd)) for _ in range(5)]; ok(f"the odds' number is the truth: passes ({[round(float(x['g'][0]), 2) for x in b]})", all(all(x["rules"]) for x in b))
    Z = [dict(season=2021, weeks=[[[0, 1, 10, []], [1, 1, 20, []], [2, 2, 30, []], [3, 2, 40, []]], [[0, 1, 10, []], [2, 1, 30, []], [1, 2, 20, []], [3, 2, 40, []]]])]; z = rows(Z, pd.DataFrame(dict(lg=0, k=1, s=2021, left=1, past=[1., 2., 3., 4.], old=[5., 6., 7., 8.], move=0., next=0.)))
    ok("by hand: team 0 meets team 2, 1 meets 3; what they scored is above that week's 25", list(z.C) == [3, 4, 1, 2] and list(z.A) == [7, 8, 5, 6] and list(z.next) == [5, 15, -15, -5]); print("all passed" if not bad else f"{bad} failed"); return bad


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in ("--selftest", "--run"): sys.exit(__doc__)
    L, d = json.load(gzip.open(sys.argv[1])), pd.read_json(sys.argv[2], lines=True)
    if sys.argv[3] == "--selftest": sys.exit(1 if selftest(L, d) else 0)
    with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); t = rows(L, d); tell(t, look(t))
