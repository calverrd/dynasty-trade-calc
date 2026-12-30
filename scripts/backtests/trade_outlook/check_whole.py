"""Checks of whole.py on made-up numbers; no result is read: ~/draft_lab/venv/bin/python check_whole.py [TRADE_LAB]"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; import whole as Z; bad = 0; Z.say = lambda s="": None
def ok(c, t): global bad; bad += not c; print(("ok   " if c else "FAIL ") + t)
def stops(f, t):
    try: f(); ok(False, t)
    except (ValueError, AssertionError, KeyError): ok(True, t)


rows = [[1, [0], [10]], [1, [0], [11]], [1, [0], [12]], [1, [1], [13]], [2, [0], [20]], [3, [2], [30]]]; s = np.array([9, 8, 7, 6, 5, 4.])
ok(Z.pick(rows, s, np.ones(6, bool)) == [0, 1, 4, 5], "two trades a partner, best first"); ok(Z.pick(rows, s, np.array([0, 1, 1, 1, 1, 0], bool)) == [1, 2, 4], "a trade that isn't allowed is left out")
many = [[o, [0], [o * 10 + j]] for o in range(1, 12) for j in range(3)]; ok(len(Z.pick(many, -np.arange(33.), np.ones(33, bool))) == 12, "twelve trades and no more")
e = np.random.default_rng(1).gamma(.7, 60, (300, 2)); b = Z.stars(e, 1.3); t = lambda x: np.sort(x, 0)[-100:].sum(0); ok(np.allclose(t(b), t(e)) and (b[e.argmax(0), [0, 1]] > e.max(0)).all() and np.allclose(Z.stars(e, 1.), e), "the bonus lifts the best man, leaves the first 100 together where they were, and 1 is no bonus")
i = np.argsort(e[:, 0]); ok((np.diff(b[i, 0]) >= 0).all(), "the bonus never turns two men around")


def fake(gain, partner=0., worth=1., noise=.5, seed=0, h="now", years=1.):
    """made-up graded leagues: the new list beats today's by `gain` in every summer (times `years` for one or more), the partner gets `partner`"""
    r = np.random.default_rng(seed); R = []
    for k in "ABCD":
        for j, y in enumerate(Z.YEARS):
            x = r.normal(0, noise); L = {"now": [1 + x, 0., .6, 12, 0., 0., 0.], "any": [x, 0., .5, 12, 0., 0., 0., 1 + x, 0.]}; L["now"] += [1 + x, 1.]
            for q in Z.KNOBS:
                up = (gain if np.isscalar(gain) else gain[j]) + (.2 if q == (.1, 1.15, 1.) else 0) + (5 if q[2] == 0. else 0)
                for w in [None, "fair"] + [z for z in Z.YEARS if z != y]: L[(w, *q)] = [1 + x + up + r.normal(0, noise / 50), partner - (5 if q[2] == 0. else 0), .7, 12, 0., 1., 0., 1 + x, worth]
            R.append(dict(k=k, y=y, seed=0, me=0, h=h, lists=L, gate=.4, same={}, cards=[]))
    return R
g = Z.judge(fake(2.), "now"); ok(g["passes"], "a list that is really better passes"); ok(all(tuple(v) == (.1, 1.15, 1.) for v in g["walk"].values()), "the walk finds the better knobs, each time without the summer it is scored on, and passes over those that gain by robbing the partner")
g = Z.judge(fake(-.2), "now"); ok(not g["passes"], "a list that is no better fails"); g = Z.judge(fake(2., partner=-3.), "now"); ok(not g["passes"] and [q for q, v in g["rule"].items() if not v] == ["6 the partner"], "a list that robs the partner fails on that alone")
g = Z.judge(fake([3, 3, 3, 3, 3, 3, -.5, -.6, -.5]), "now"); ok(not g["rule"]["3 2021-2023"], "one that lost its touch in 2021-2023 fails"); g = Z.judge(fake([6, 0, 6, 0, 6, 0, 6, 0, 6], h="long"), "long"); ok(g["rule"]["8 summers that share no season"], "the long run has its eighth point"); g = Z.judge(fake(2., worth=-1., h="long"), "long"); ok([q for q, v in g["rule"].items() if not v] == ["9 still worth it"], "a rebuilder's list that leaves him poorer two summers later fails on that alone")


def deck(w_card, w_ours, parts, seed=3):
    r = np.random.default_rng(seed); R = []
    for k in "ABCD":
        for y in Z.YEARS:
            for h, j in (("now", 0), ("long", 1)):
                n = 400; P = r.normal(0, 1, (n, len(Z.PARTS))); P[:, 8] = 0; real = P @ parts + r.normal(0, 1, n); c = w_card * real + r.normal(0, 1, n); o = w_ours * real + r.normal(0, 1, n); R.append(dict(k=k, y=y, h=h, cards=np.column_stack([np.full(n, j), np.arange(n) % 2, c, o, real, r.integers(-2, 3, n), o, real, P]).tolist()))
    return R
w = np.array([0, .5, -.4, 0, 0, 0, 0, 0, 0]); g = Z.cards(deck(.2, 1., w), "long"); ok(g["passes"] and g["tags"]["now"] == "right way" and g["tags"]["fut"] == "wrong way" and "picks" not in g["tags"] and sum(v == "no sign either way" for v in g["tags"].values()) >= 5, "a better order passes; a part that helps, one that hurts and the rest are told apart; one never scored is left out")
ok(not Z.cards(deck(1., 1., w), "now")["passes"], "an order as good as the card's doesn't pass")
lab = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/trade_lab"); f = sorted(os.listdir(f"{lab}/finds"))[0]; L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds"))
row, teams, free, val = Z.league(L, F); ok(len(row) == len(val) == len(free) + sum(map(len, teams)), f"a real pair of files reads ({f})")
def broke(g):
    q = copy.deepcopy(F); g(q); return lambda: Z.league(L, q)
stops(broke(lambda q: q["teams"].pop()), "a file with a team missing stops it"); stops(broke(lambda q: q["rosters"][0].__setitem__(0, q["rosters"][1][0])), "a man on two teams stops it"); stops(broke(lambda q: q["val"].pop("0")), "a man without a value stops it"); stops(broke(lambda q: q["teams"][2].__setitem__("shown", [])), "an empty list stops it")
def swap(q): a = q["rosters"]; a[0][0], a[1][0] = a[1][0], a[0][0]
stops(broke(swap), "rosters that aren't the league's stop it")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
