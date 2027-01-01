#!/usr/bin/env python3
"""J152 (PLAN.md): a team's next first by its chance at every slot, the 1.01 at its own price. usage: python3 lab.py PLACES.jsonl[,...] {--trial|--run}      (after places.mjs; --trial reads made-up finishes only)"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
NEED, CLOSER, LEAST, DRAWS = 4, 5, 400, 4000; LOOKS = {"after Weeks 4 to 12": (4, 99), "after Weeks 1 to 3": (1, 3)}      # N339
rms = lambda d, c: float(np.sqrt(((d[c] - d["T"]) ** 2).mean()))


def gap(d, a, b, draws=DRAWS):
    """squared error of a less that of b and its 95% range, drawing leagues"""
    x = ((d[a] - d["T"]) ** 2 - (d[b] - d["T"]) ** 2).groupby(d.lg).agg(["sum", "count"]).values; v = x[np.random.default_rng(7).integers(0, len(x), (draws, len(x)))].sum(1); return x[:, 0].sum() / x[:, 1].sum(), *np.percentile(v[:, 0] / v[:, 1], [2.5, 97.5])


def look(d, draws=DRAWS):
    by = lambda c: d.assign(x=(d.E - d["T"]) ** 2 - (d.S - d["T"]) ** 2).groupby(c).x.mean(); g, a, l, s, k, near = gap(d, "E", "S", draws), gap(d, "E", "A", draws), gap(d, "E", "L", draws), by("s"), by("k"), 100 * (1 - rms(d, "E") / rms(d, "S"))
    rules = [bool(g[2] < 0), int((s < 0).sum()) >= NEED, bool(a[2] < 0 and l[2] < 0), bool((k < 0).all()), near >= CLOSER]; return dict(g=g, a=a, l=l, s=s, k=k, near=near, rules=rules, ok=all(rules))


def trial(D):
    W = D.groupby(["lg", "n", "fin"])["T"].first().groupby(["n", "fin"]).first(); r = np.random.default_rng(1); worth = lambda d, f: d.assign(fin=f, T=[W[n, x] for n, x in zip(d.n, f)])
    def order(d, key): return (d.assign(z=key).groupby(["lg", "k"]).z.rank(method="first")).astype(int).values
    for nm, (a, b) in LOOKS.items():
        d = D[D.k.between(a, b)].copy(); q = np.cumsum(np.stack([np.pad(x, (0, 14 - len(x))) for x in d["at"]]), 1)
        like = [look(worth(d, np.minimum((r.random((len(d), 1)) * q[:, -1:] > q).sum(1) + 1, d.n.values)), 400) for _ in range(5)]; lot = [look(worth(d, order(d, r.random(len(d)))), 400)["ok"] for _ in range(20)]
        near = ", ".join(f"{x['near']:.0f}%" for x in like); print(f"{nm}: a finish drawn from the played-out seasons passes {sum(x['ok'] for x in like)} of 5 ({near} closer); a finish equal to the standings passes {look(worth(d, d.now.values), 400)['ok']}; one drawn by lot {sum(lot)} of 20")


def tell(D):
    assert D.lg.nunique() >= LEAST, "too few leagues"; print(f"{D.lg.nunique()} leagues, {len(D)} team-weeks, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in D.groupby("s")) + f"; KTC's superflex prices for 2027 firsts of Dec 24 2026, a finished 1.01 at {D['T'].max():,.0f}")
    for nm, (a, b) in LOOKS.items():
        d = D[D.k.between(a, b)]; o = look(d); print(f"\nLOOK {nm}. Off by, root mean squared points: today {rms(d, 'S'):.0f}, the standings with the 1.01 at its own price {rms(d, 'L'):.0f}, the played-out place {rms(d, 'A'):.0f}, by the chances {rms(d, 'E'):.0f} ({o['near']:.1f}% closer than today)")
        print("  against today {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["g"]) + "; against the standings with the 1.01 at its own price {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["l"]) + "; against the played-out place {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["a"])); print("  by season " + " ".join(f"{k} {v:+,.0f}" for k, v in o["s"].items()) + " | by week, today / chances: " + "; ".join(f"{k}: {rms(x, 'S'):.0f} / {rms(x, 'E'):.0f}" for k, x in d.groupby("k")))
        print(f"  (a) range under 0, (b) {NEED} of 5 seasons, (c) under both of those, (d) every week, (e) {CLOSER}% closer: {o['rules']} -> {'PASSES' if o['ok'] else 'no pass'}"); p = d["at"].str[0]
        print("  chance of finishing last, said / happened (rows): " + "; ".join(f"{100 * p[m].mean():.0f} / {100 * (d.fin[m] == 1).mean():.0f} ({m.sum()})" for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, .75), (.75, 1.01)) for m in [(p >= lo) & (p < hi)] if m.any()))
        e = pd.qcut(d.E, 5, labels=False, duplicates="drop"); print("  by fifths of the new price, said / worth: " + "; ".join(f"{d.E[e == i].mean():,.0f} / {d['T'][e == i].mean():,.0f}" for i in sorted(e.unique())))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--trial", "--run"): sys.exit(__doc__)
    D = pd.concat([pd.read_json(x, lines=True).assign(f=i) for i, x in enumerate(sys.argv[1].split(","))], ignore_index=True); D["L"] = D.S.where(D.now > 1, D["T"].max())      # L: today's price, but the last-placed team's first at the final price of a 1.01
    if sys.argv[2] == "--trial": trial(D); sys.exit()
    with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); tell(D)
