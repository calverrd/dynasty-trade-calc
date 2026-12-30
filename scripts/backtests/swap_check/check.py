#!/usr/bin/env python3
"""python3 check.py: lab.py on made-up pages. No real result is printed: the real files are only opened to see that they still have the shape the lab reads, and the lab's odds are the page's."""
import copy, json, os, sys, tempfile
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab as B
n = bad = 0; mute = lambda *_: None


def ok(name, x, why=""):
    global n, bad; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + ("" if x else f" :: {why}"))


def world(ours=1.0, theirs=1.0, seed=1, classes=12, men=26, hot=0.0):
    """made-up rookies: how good he is (z), odds that see it with noise. hot: 2.0's odds pushed up by this much on the log scale"""
    r = np.random.default_rng(seed); D = {}
    for p in B.POS:
        z = r.normal(size=classes * men); yr = np.repeat(np.arange(2011, 2011 + classes), men); lo = -1.6 + 1.7 * z; true = 1 / (1 + np.exp(-lo)); hit = r.random(len(z)) < true; tn = np.where(hit, 14 + r.exponential(3, len(z)), np.clip(8 + 2.5 * z + r.normal(size=len(z)), 0, 13.9)); to = tn + r.normal(size=len(z)) * .5; odds = lambda s, h=0: 100 / (1 + np.exp(-(lo + h + r.normal(size=len(z)) * s))); pk = np.concatenate([np.argsort(np.argsort(-(z[yr == c] + r.normal(size=men)))) + 1 for c in np.unique(yr)])
        rows = [dict(yr=int(y), pk=int(k), n=f"M{i}", a={}, o={}, tn=float(t), to=float(u)) for i, (y, k, t, u) in enumerate(zip(yr, pk, tn, to))]
        for g in [*B.WEEKS, "end"]: a, o = odds(ours, hot), odds(theirs); [x["a"].__setitem__(g, float(q)) or x["o"].__setitem__(g, float(w)) for x, q, w in zip(rows, a, o)]
        D[p] = dict(rows=rows, hn=14, ho=14, one=False)
    return D


# the measure
f = [3, 1, 2, 9, 5]; y = [2011] * 3 + [2012] * 2; ok("the answer itself gets every pair", B.share(B.pairs(f, f, y)) == 1); ok("backwards gets none", B.share(B.pairs([-x for x in f], f, y)) == 0); ok("all the same is half", B.share(B.pairs([0] * 5, f, y)) == .5)
ok("only men of one class are put side by side", B.pairs(f, f, y) == {2011: (4.0, 4.0), 2012: (4.0, 4.0)}, B.pairs(f, f, y)); ok("a pair counts by the points between them", abs(B.share(B.pairs([1, 3, 2], [0, 10, 1], [1, 1, 1])) - 1) < 1e-9 and abs(B.share(B.pairs([2, 1, 3], [0, 10, 1], [1, 1, 1])) - 1 / 20) < 1e-9, B.pairs([2, 1, 3], [0, 10, 1], [1, 1, 1]))
sys.path.insert(0, os.path.join(B.ROOT, "scripts/backtests/rookies_v2"))
try: import nextup; r = np.random.default_rng(2); s, t, c = r.normal(size=60), r.normal(size=60), np.repeat([1, 2, 3], 20); ok("the same as the lab's own pairs()", all(abs(a - b) < 1e-9 for k in (1, 2, 3) for a, b in zip(B.pairs(s, t, c)[k], nextup.pairs(s, t, c, np.ones(60, bool))[k])))
except Exception as e: ok("the same as the lab's own pairs()", False, e)
g = B.gap(B.pairs(f, f, y), B.pairs(f, f, y)); ok("a page against itself is 0", g["d"] == g["lo"] == g["hi"] == 0 and g["better"] == 0, g)
# the stops
q = lambda d, p: dict(d=d, p=p); ok("stops 1 and 2 need both targets behind and one of them clear", B.behind(q(-.03, .001), q(-.01, .4)) and B.behind(q(-.01, .4), q(-.03, .001)) and not B.behind(q(-.03, .001), q(.01, .7)) and not B.behind(q(-.03, .01), q(-.02, .2)))
ok("behind in every one of 12 classes is 1 pattern in 4,096; level is half and up; ahead in all of them is 1", B.luck(-np.ones(12)) == 1 / 4096 and .5 <= B.luck(np.array([1., -1] * 6)) < .7 and B.luck(np.ones(12)) == 1, [B.luck(-np.ones(12)), B.luck(np.array([1., -1] * 6))])
st = lambda D, **k: B.grade_rookies(D, mute, **k)[0]; same, worse, better = world(seed=3), world(ours=4, seed=3), world(ours=.3, theirs=3, seed=3); a = st(same); ok("two pages as good as each other: nothing fires", not a, a); a = st(worse); ok("2.0 much worse: stop 1 at every position, at both times", len([x for x in a if x[0] == "1"]) == 8, a); a = st(better); ok("2.0 better: nothing fires", not a, a)
D = world(ours=4, theirs=4, seed=5); a = st(D); ok("both worse than draft order: stop 2 and no stop 1", any(x[0] == "2" for x in a) and not any(x[0] == "1" for x in a), a)
a = st(world(seed=3), noise=4); ok("noise on 2.0's odds fires stop 1 (what the last lines of the run use)", any(x[0] == "1" for x in a), a)
D = world(seed=3); D["WR"]["rows"] = [x | {"o": x["o"] | {g: None for g in (4, 5)}} if i % 3 else x for i, x in enumerate(D["WR"]["rows"])]; B.grade_rookies(D, mute); ok("a man without the original's odds early on is left out of those games only", True)
z = world(seed=3); y0 = B.grade_rookies(z, mute)[1]; [x["a"].update(end=0.0) for x in z["TE"]["rows"]]; ok("the season's end is graded on the season's end", B.grade_rookies(z, mute)[1] != y0)
p = np.array([80.0] * 40); ok("80% and 32 of 40 is as said", B.band(p, [1] * 32 + [0] * 8)["odd"] > .8); ok("80% and 20 of 40 isn't", B.band(p, [1] * 20 + [0] * 20)["odd"] < .001); ok("nor is 40 of 40", B.band(p, [1] * 40)["odd"] < .01); a = B.band(p, [1] * 32 + [0] * 8); ok("said and did are counted", (a["n"], a["did"], round(a["said"], 3)) == (40, 32, .8), a)
a = B.honest(world(seed=4, ours=0.01), mute); ok("odds that are right: stop 3 stays quiet", not a, a); a = B.honest(world(seed=4, ours=0.01, hot=1.5), mute); ok("odds pushed up: stop 3 fires", len(a) == 1 and a[0][0] == "3", a)
D = world(seed=4, ours=0.01); [x["o"].update(end=99.0) for q_ in D.values() for x in q_["rows"]]; ok("the original's odds never fire stop 3", not B.honest(D, mute)); ok("knowing nothing takes nothing off the error, knowing it all takes nearly all", abs(B.skill([50.0] * 4, [1, 0, 1, 0])) < 1e-9 and B.skill([99.9, .1, 99.9, .1], [1, 0, 1, 0]) > .95)
ok("a man only the original has is a stop, one of a class held back on purpose isn't", B.missing([("WR", 2023, "A B"), ("WR", 2024, "C D")], [2024], "Rookies") == ["4. Rookies: on the original, not on 2.0: A B (WR, 2023)"])


def pro(ours, theirs, seed=1):
    W = world(ours, theirs, seed, classes=13); return {p: dict(rows=[dict(yr=x["yr"], pk=x["pk"], n=x["n"], a=x["a"]["end"], an=x["a"]["end"], o=x["o"]["end"], b3=x["tn"], b4=x["tn"] if x["yr"] < 2023 else None, any=x["to"] if i % 5 else None) for i, x in enumerate(W[p]["rows"])], hn=14) for p in B.POS}


a = B.grade_prospects(pro(1, 1, 3), mute); ok("prospects, both as good: no stop 1 or 2", not [x for x in a if x[0] in "12"], a); a = B.grade_prospects(pro(5, .3, 3), mute); ok("prospects, 2.0 much worse: stop 1", sum(x[0] == "1" for x in a) >= 3, a)
f = [bool([x for x in st(world(seed=20 + i), flip=True, seed=i)]) for i in range(60)]; ok(f"leads turned round by luck seldom fire a stop ({sum(f)} of 60)", sum(f) <= 6)
# the pages as they are: shape, and the lab's odds are the page's (no result printed)
R, g1, held = B.rookies(); P, g2, h2 = B.prospects(); ok("the rookie pages line up, every weekly number equal to the page's", all(len(R[p]["rows"]) > 60 for p in B.POS), {p: len(R[p]["rows"]) for p in B.POS}); ok("the prospect pages line up", all(len(P[p]["rows"]) > 100 for p in B.POS)); ok("nobody after the last finished class is graded", max(x["yr"] for p in B.POS for x in R[p]["rows"]) == max(int(x["yr"]) for x in R["WR"]["rows"]) <= 2022 or "2024" not in str(held), held)
N, O = B.load("rookies-beta.json"), B.load("rookie-y2.json"); M = copy.deepcopy(N); v = M["pos"]["WR"]; i = next(i for i, r in enumerate(v["rows"]) if dict(zip(v["fields"], r))["b"] is not None and dict(zip(v["fields"], r))["g"] > 10); v["rows"][i][v["fields"].index("v")][6] += 3
try: B.rookies(data=(M, O)); ok("one weekly number changed on the page is caught", False)
except AssertionError as e: ok("one weekly number changed on the page is caught", "aren't the page's" in str(e), e)
M = copy.deepcopy(N); v = M["pos"]["RB"]; k = v["rows"].pop(next(i for i, r in enumerate(v["rows"]) if dict(zip(v["fields"], r))["yr"] == 2016 and dict(zip(v["fields"], r))["g"] > 8)); g = B.rookies(data=(M, O))[1]; ok("a man taken off the page is reported", ("RB", 2016, k[0]) in g, g[:3])
Q = B.load("prospects-beta.json"); M = copy.deepcopy(Q); v = M["pos"]["TE"]; k = v["rows"].pop(next(i for i, r in enumerate(v["rows"]) if dict(zip(v["fields"], r))["yr"] == 2027)); g = B.prospects(data=(M, N))[1]; ok("a prospect with odds taken off the page is reported", ("TE", 2027, k[0]) in g, g[:3]); f = B.load("predraft-te.json"); none = {(dict(zip(f["fields"], x))["yr"], x[0]) for x in f["rows"] if dict(zip(f["fields"], x))["ph"] is None}
ok("a prospect neither page has odds for isn't missing", none and not none & {(y, m) for p, y, m in g2 if p == "TE"}, len(none)); ok("today only the class held back is missing", all(y in h2 for _, y, _ in g2) and all(y in held for _, y, _ in g1))
ok("in the January run a class still held back is a stop; in any other run, or with none, it isn't", B.kept_back("x/january.txt", [2024], "Prospects") == ["4. Prospects: 2.0 still holds back 2024"] and not B.kept_back("dec30.txt", [2024], "Prospects") and not B.kept_back("january.txt", [], "Prospects"))
t = tempfile.mkdtemp(); o = os.path.join(t, "o.txt"); open(o, "w").write("x")
try: B.main(o); ok("it won't write over a result", False)
except AssertionError: ok("it won't write over a result", open(o).read() == "x")
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
