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


def fake(gain, partner=0., worth=1., noise=.5, seed=0, h="now", fair=None, base=1., price=0., types={}):
    """made-up graded leagues: the new list beats today's by `gain` in every summer (or one a summer; `types`: another one for a league type), the partner gets `partner`; fair: its lead with no price edge; base: what today's list brings; price: the lead of the list by price alone"""
    r = np.random.default_rng(seed); R = []
    for k in "ABCD":
        for j, y in enumerate(Z.YEARS):
            x = r.normal(0, noise); L = {"now": [base + x, 0., .6, 12, 0., 0., 0., base + x, 1.], "any": [x, 0., .5, 12, 0., 0., 0., base + x, 0.]}; lead = types.get(k, gain if np.isscalar(gain) else gain[j])
            for q in Z.KNOBS:
                extra = (.2 if q == (.1, 1.15, 1.) else 0) + (5 if q[2] == 0. else 0)
                for w in [None, "fair", "price"] + Z.far(y): L[(w, *q)] = [base + x + (fair if w == "fair" and fair is not None else price if w == "price" else lead) + extra + r.normal(0, noise / 50), partner - (5 if q[2] == 0. else 0), .7, 12, 0., 1., 0., base + x, worth]
            R.append(dict(k=k, y=y, seed=0, me=0, h=h, lists=L, gate=.4, same={}, cards=[]))
    return R
only = lambda g, n: [q.split()[0] for q, v in g["rule"].items() if not v] == n.split()
g = Z.judge(fake(2.), "now"); ok(g["passes"], "a list that is really better passes"); ok(all(tuple(v) == (.1, 1.15, 1.) for v in g["walk"].values()), "the walk finds the better knobs, each time on the summers that share no season with the one it is scored on, and passes over those that gain by robbing the partner")
ok(not Z.judge(fake(-.2), "now")["passes"], "a list that is no better fails"); ok(only(Z.judge(fake(2., partner=-3.), "now"), "6"), "a list that robs the partner fails on that alone")
ok(only(Z.judge(fake([3, 3, 3, 3, 3, 3, -.5, -.6, -.5]), "now"), "2 3"), "one that lost its touch in 2021-2023 fails on that and on its count of summers")
ok(only(Z.judge(fake([.5, 5, .5, 5, .5, 5, -.4, 5, -.4, ]), "now"), "") and only(Z.judge(fake([5, 5, -.4, 5, -.4, 5, -.4, 5, 5]), "now"), "2"), "better in 7 of 9 passes, in 6 of 9 fails on that alone")
ok(only(Z.judge(fake(2., types={"B": -.5}), "now"), "4") and only(Z.judge(fake(2., types={"C": -.5}), "now"), "4"), "one league type that goes the other way fails it on that alone, the 24-team type too")
g = Z.judge(fake(1., types={"B": 20.}), "now"); ok(not Z.judge(fake(-.5, types={"B": 20.}), "now")["passes"] and abs(np.mean(g["lead"]) - 1.2) < .1, "the 24-team type can't carry the others: it isn't in the average"); ok(only(Z.judge(fake(2., base=-4.), "now"), "5"), "a list that beats today's and is still worse than no trade fails on that alone"); g = Z.judge(fake(2., base=-1.9, noise=3., seed=4), "now"); ok(np.mean(g["new"]) > 0 and only(g, "5"), "and so does one that is better than no trade only on average")
ok(only(Z.judge(fake(2., fair=-.3), "now"), "7"), "one that wins on price alone fails on that alone"); ok(only(Z.judge(fake([6, .4, 6, .4, 6, .4, 6, .4, 6], h="long"), "long"), "") and only(Z.judge(fake([20, 6, .5, 6, .5, 6, .5, 6, .5], h="long"), "long"), "8"), "the long run has its eighth point, and it can fail alone"); ok(Z.judge(fake([6, -5, 6, 1, 6, 1, 6, -5, 6], h="long"), "long")["rule"]["8 summers that share no season"], "and it reads the five summers that share no season, not all nine")
ok(only(Z.judge(fake(2., worth=-1., h="long"), "long"), "9"), "a rebuilder's list that leaves him poorer two summers later fails on that alone"); ok(only(Z.judge(fake(2., price=2.5, h="long"), "long"), "10") and Z.judge(fake(2., price=2.5), "now")["passes"], "one that is under the list by price alone fails on that alone, for a rebuilder only")


def deck(w_card, w_ours, parts, seed=3, w_price=0.):
    r = np.random.default_rng(seed); R = []
    for k in "ABCD":
        for y in Z.YEARS:
            for h, j in (("now", 0), ("long", 1)):
                n = 400; P = r.normal(0, 1, (n, len(Z.PARTS))); P[:, 8] = 0; real = P @ parts + r.normal(0, 1, n); c, o, f = (w * real + r.normal(0, 1, n) for w in (w_card, w_ours, w_price)); R.append(dict(k=k, y=y, h=h, cards=np.column_stack([np.full(n, j), np.arange(n) % 2, c, o, real, r.integers(-2, 3, n), o, real, f, P]).tolist()))
    return R
w = np.array([0, .5, -.4, 0, 0, 0, 0, 0, 0]); g = Z.cards(deck(.2, 1., w), "long"); ok(g["passes"] and g["tags"]["now"] == "right way" and g["tags"]["fut"] == "wrong way" and "picks" not in g["tags"] and sum(v == "no sign either way" for v in g["tags"].values()) >= 5, "a better order passes; a part that helps, one that hurts and the rest are told apart; one never scored is left out")
ok(not Z.cards(deck(1., 1., w), "now")["passes"], "an order as good as the card's doesn't pass"); g = Z.cards(deck(.2, 1., w, w_price=3.), "long"); ok([q for q, v in g["rule"].items() if not v] == ["not under price alone"] and Z.cards(deck(.2, 1., w, w_price=3.), "now")["passes"], "a rebuilder's reading that orders worse than the price alone fails on that alone")


# one made-up league, graded by hand: four teams of five, points that simply add up, so what a trade did is what came less what went (and less the man cut, or plus the man picked up)
r = np.random.default_rng(5); n = 26; pos = np.array([i % 4 for i in range(n)], np.int32); PT = np.column_stack([10. + np.arange(n) * 1.7, 200. - np.arange(n) * 3.1]); val = 1000. + 10 * np.arange(n); tm = [list(range(i * 5, i * 5 + 5)) for i in range(4)]; free = list(range(20, 26)); sl = np.array([1, 1, 1, 1, 1, 0], np.int32)
raws = [[1, [0], [5], 5., 1., 0], [2, [1], [10, 11], 4., -2., 0], [3, [2, 3], [15], 3., 0., 1], [1, [4], [6], 2., 3., 0], [2, [0, 1], [12], 1., -1., 1], [3, [4], [16, 17], 0., 2., 0]]; pt = dict(s=1., s0=2., c=dict(value=1., now=.5))
def side(me): return [[(o + me) % 4, [i + 5 * me for i in a], [(i + 5 * me) % 20 for i in b], *z] for o, a, b, *z in raws]
F = dict(kinds=["rebuild", "contender", "retool", "rebuild"], teams=[dict(me=me, kind=kd, raw=side(me), shown=[dict(them=q[0], send=q[1], get=q[2]) for q in side(me)[:3]], cards=[[i, pt, pt] for i in range(6)]) for me, kd in ((0, "rebuild"), (1, "contender"))])
E = {q: r.gamma(2., 40, (n, 2)) for q in (None, "price", 2019)}; got = Z.grade(F, tm, free, val, pos, E, sl, lambda t: tuple(PT[list(t)].sum(0)), lambda a, b: float(val[b].sum() - val[a].sum()), 2016)
def hand(me, q):
    """by hand: my gain and the partner's, in % of each team's points, this season and later"""
    o, a, b = q[:3]; z = []
    for t, out, in_ in ((me, a, b), (o, b, a)):
        x = [i for i in tm[t] if i not in out] + in_
        while len(x) > 5: x.remove(min(x))      # the cheapest: here the lowest number
        z.append(100 * (PT[x + [25, 24, 23][:5 - len(x)]].sum(0) / PT[tm[t]].sum(0) - 1))
    return z
for t, me, j in ((got[0], 0, 1), (got[1], 1, 0)):
    H = [hand(me, q) for q in side(me)]; kd = lambda o: dict(rebuild=[1], contender=[0], retool=[0, 1])[F["kinds"][o]]; now = t["lists"]["now"]
    ok(np.allclose(now[:3], [np.mean([H[i][0][j] for i in range(3)]), np.mean([H[i][1][kd(side(me)[i][0])].mean() for i in range(3)]), np.mean([H[i][0][j] > 0 for i in range(3)])]) and np.isclose(now[4], np.mean([H[i][0][1 - j] for i in range(3)])), f"team {me}: today's list by hand: what came less what went, mine and the partner's, each in its own horizon")
    ok(np.allclose([now[3], now[5], now[6], now[8]], [3, np.mean([q[4] for q in raws[:3]]), 0, np.mean([val[q[2]].sum() - val[q[1]].sum() for q in side(me)[:3]])]), f"team {me}: how many trades, the market's gap, men got less men sent, and the market later")
    k = [v for q, v in t["lists"].items() if q[0] in (None, "fair", "price", 2019) and isinstance(q, tuple)]; ok(all(np.isclose(v[7], np.mean([H[i][0][j] for i in range(3)][:v[3]] or [H[i][0][j] for i in range(3)])) for v in k) and len({v[3] for v in k}) > 1, f"team {me}: today's list is cut to as many trades as the list beside it"); c = np.array(t["cards"], float); m = c[c[:, 1] == 0]; ok(np.allclose(m[:, 4], [h[0][j] for h in H]) and np.allclose(m[:, 5], [len(q[2]) - len(q[1]) for q in raws]) and set(c[:, 0]) <= {0., 1.}, f"team {me}: the cards' real gains by hand")
# the same league with 300 trades: which ones are on each new list, worked out apart from the code
r = np.random.default_rng(8); raws = []; seen = set()
while len(raws) < 300:
    o = int(r.integers(1, 4)); a = sorted(int(i) for i in r.choice(5, r.integers(1, 4), replace=False)); b = sorted(int(i) + 5 * o for i in r.choice(5, r.integers(1, 4), replace=False))
    if (o, tuple(a), tuple(b)) not in seen: seen.add((o, tuple(a), tuple(b))); raws.append([o, a, b, 0., float(r.normal(0, 3)), 0])
F = dict(kinds=["rebuild", "contender", "retool", "rebuild"], teams=[dict(me=0, kind="rebuild", raw=raws, shown=[dict(them=q[0], send=q[1], get=q[2]) for q in raws[:12]], cards=[[0, pt, pt]])]); L_ = Z.grade(F, tm, free, val, pos, E, sl, lambda t: tuple(PT[list(t)].sum(0)), lambda a, b: 0., 2016)[0]["lists"]; H = [hand(0, q) for q in raws]; exp = lambda t, e: Z.M.expect(t, e, pos, sl); sizes = set()
def by_hand(e, v, fair=False):
    """the new list for a least gain of the partner v: his reading and mine from the lineups themselves, one trade at a time"""
    mine, ok_ = [], []
    for q, h_ in zip(raws, range(300)):
        o, a, b = q[:3]; kd = dict(rebuild=[1], contender=[0], retool=[0, 1])[F["kinds"][o]]; m, p = (Z.M.settle(tm[t], x, y, 5, val, free) for t, x, y in ((0, a, b), (o, b, a))); g1 = exp(m, e[:, 1]) - exp(tm[0], e[:, 1]); g2 = np.mean([100 * (exp(p, e[:, j]) - exp(tm[o], e[:, j])) / exp(tm[o], E[None][:, j]) for j in kd]); mine.append(g1); ok_.append(g1 > 0 and g2 >= v and (not fair or q[4] <= 0))
    used, per, out = {}, {}, []
    for i in np.argsort(-np.array(mine), kind="stable"):
        o, a, b = raws[i][:3]
        if ok_[i] and per.get(o, 0) < 2 and all(used.get((o, m), 0) < 2 for m in a + b): out.append(i); per[o] = per.get(o, 0) + 1; used.update({(o, m): used.get((o, m), 0) + 1 for m in a + b})
    return out[:12]
same = []
for q, e, fair in ((None, E[None], False), ("fair", E[None], True), ("price", E["price"], False), (2019, E[2019], False)):
    for v in Z.LEAVE: k = by_hand(e, v, fair); sizes.add(len(k)); got = L_[(q, 0., 1., v)]; same.append(got[3] == len(k) and np.allclose(got[:2], [np.mean([H[i][0][1] for i in k]), np.mean([H[i][1][dict(rebuild=[1], contender=[0], retool=[0, 1])[F["kinds"][raws[i][0]]]].mean() for i in k])] if k else [0, 0]))
ok(all(same) and len({tuple(np.round(L_[(q, 0., 1., v)][:2], 6)) for q in (None, "price", 2019) for v in Z.LEAVE}) >= 6, "which trades are on a list, worked out by hand: what I gain by the reading of that list, what the partner has to gain, no price edge")
men = [(y, p, i) for y in Z.YEARS for p in Z.J.POS for i in range(16)]; deal = Z.dealt(__import__("pandas").DataFrame(dict(id=range(len(men)), yr=[m[0] for m in men], pos=[m[1] for m in men], p1=[m[2] for m in men])), np.array([m[2] % 8 * 10. + m[2] // 8 for m in men]), True); q = [[deal(i, j) for i in range(len(men))] for j in (0, 1)]
ok(all(sorted(v) == list(range(len(men))) and all(men[i][:2] == men[a][:2] for i, a in enumerate(v)) for v in q) and all(men[i][2] // 8 == men[a][2] // 8 for i, a in enumerate(q[1])) and all(men[i][2] % 8 // 4 == men[a][2] % 8 // 4 for i, a in enumerate(q[0])) and q[1] != list(range(len(men))), "shuffled, every man's results go to one man of his position and summer at nearly his price: this season's by this season's price, later ones by the dynasty price")
lab = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/trade_lab"); f = sorted(os.listdir(f"{lab}/finds"))[0]; L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds"))
row, teams, free, val = Z.league(L, F); ok(len(row) == len(val) == len(free) + sum(map(len, teams)), f"a real pair of files reads ({f})")
def broke(g):
    q = copy.deepcopy(F); g(q); return lambda: Z.league(L, q)
stops(broke(lambda q: q["teams"].pop()), "a file with a team missing stops it"); stops(broke(lambda q: q["rosters"][0].__setitem__(0, q["rosters"][1][0])), "a man on two teams stops it"); stops(broke(lambda q: q["val"].pop("0")), "a man without a value stops it"); stops(broke(lambda q: q["teams"][2].__setitem__("shown", [])), "an empty list stops it")
def swap(q): a = q["rosters"]; a[0][0], a[1][0] = a[1][0], a[0][0]
stops(broke(swap), "rosters that aren't the league's stop it")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
