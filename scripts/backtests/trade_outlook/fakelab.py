"""A made-up league on disk and made-up seasons, to run mix.one and partner.one whole (check_mix.py, check_partner.py). A man's points: a number of his own times 1 in this season, 10 in the next and 100 in the one after, so a result read from the wrong season can't come out right by luck."""
import json, os, types
import numpy as np, pandas as pd
import whole as H

Y, K = 2016, next(k for k in H.J.LG if H.J.LG[k]["teams"] < 20); SIZE, TEAMS = 4, 10; WORTH = np.random.default_rng(3).uniform(5, 50, (SIZE * TEAMS, 3)); TIMES = (1., 10., 100.)


def lay(lab, raw):
    """raw: per team of the Finder's (me, kind) its trades as finder.mjs writes them. Ten teams of four, no free agents"""
    n = SIZE * TEAMS; name = f"{K}_{Y}_0.json"; rost = [list(range(i * SIZE, (i + 1) * SIZE)) for i in range(TEAMS)]; kinds = ["contender", "rebuild", "contender", "rebuild"] + ["contender"] * 3 + ["rebuild"] * 3
    F = dict(kinds=kinds, rosters=rost, val={str(i): [float(i)] for i in range(n)}, teams=[dict(me=m, kind=kinds[m], goal="", raw=r, cards=[1], shown=[dict(them=q[0], send=q[1], get=q[2]) for q in r[:3]]) for m, r in raw])
    L = dict(yr=Y, row={str(9000000 + i): i for i in range(n)}, body={"/league/1/rosters": [dict(players=[str(9000000 + i) for i in t]) for t in rost]})
    for q, x in (("leagues", L), ("finds", F)): os.makedirs(f"{lab}/{q}", exist_ok=True); json.dump(x, open(f"{lab}/{q}/{name}", "w"))
    return name, F


def put(lab, q, name, x): os.makedirs(f"{lab}/{q}", exist_ok=True); json.dump(x, open(f"{lab}/{q}/{name}", "w"))


def points(men, s): return float(sum(WORTH[i, s] for i in men) * TIMES[s])


def seasons():
    """stands in for the results: H.expected, H.dealt, the season files and the lineup"""
    n = SIZE * TEAMS; d = pd.DataFrame(dict(id=range(n), yr=Y, v=1000., pos=["QB", "RB", "WR", "TE"] * TEAMS)); d2 = pd.concat([d, d.assign(yr=Y + 2, v=np.arange(n) * 10. + 1)])
    H.expected = lambda k, raw, lab, shuffle: ("league", d2, None, np.zeros(len(d2))); H.dealt = lambda d_, m, shuffle: (lambda i, later: i); H.J.Seasons = lambda raw: None
    H.M.Weekly = lambda s, l: types.SimpleNamespace(points=lambda men, z: points([i for i, _ in men], z - Y))


def by_hand(F, me, o, a, b):
    """my gain and the partner's, each in his own horizon, worked out apart from the lab's code"""
    def side(t, out, in_):
        new = [i for i in F["rosters"][t] if i not in out] + list(in_); now = F["kinds"][t] == "contender"; s = (0,) if now else (1, 2); x = lambda men: sum(points(men, z) for z in s); return 100 * (x(new) / x(F["rosters"][t]) - 1)
    return side(me, a, b), side(o, b, a)
