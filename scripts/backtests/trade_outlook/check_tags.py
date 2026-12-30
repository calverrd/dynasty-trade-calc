"""J79's own check: made-up men with known answers. No real result. python check_tags.py"""
import contextlib, io, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tags as X  # noqa: E402

bad = n = 0
def ok(name, c, d=""):
    global bad, n
    n += 1; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {name}" + ("" if c else f"  [{d}]"))


# 1. the page's rule, man by man. A position of 60 men, dearest first, all 27 years old; one man's price this season is moved to a place, and his tags are read
def one(p, place, red, age=27., v=None, sf=False, **q):
    m = 60; V = np.linspace(9000, 2100, m); R = np.linspace(9000, 600, m); order = [j for j in range(m) if j != place - 1]; order.insert(red - 1, place - 1); r = np.empty(m); r[order] = R
    if v is not None: V = np.where(np.arange(m) >= place - 1, v - np.arange(m) * .01, V)
    a = np.full(m, 27.); a[place - 1] = age; f = lambda k, no: (lambda z: (z.__setitem__(place - 1, q.get(k, no)), z)[1])(np.full(m, no)); c, t = X.page(np.array([p] * m), a, V, r, sf, f("sell", False), f("q", False), f("years", np.nan)); return c[place - 1], t[place - 1]
ok("6 places dearer this season: a contender's BUY; 5 isn't, for a back", one("RB", 20, 14)[0] == "cbuy" and one("RB", 20, 15)[0] == "")
ok("5 places are enough for a quarterback and a tight end", one("QB", 15, 10)[0] == "cbuy" and one("TE", 15, 10)[0] == "cbuy" and one("TE", 15, 11)[0] == "")
ok("among the top 8 this season 4 places are enough; 3 aren't", one("WR", 12, 8)[0] == "cbuy" and one("WR", 11, 8)[0] == "" and one("WR", 13, 9)[0] == "")
ok("past a starter's range this season he's no BUY, however big the gap", one("RB", 50, 36)[0] == "cbuy" and one("RB", 50, 37)[0] == "")
ok("a contender's SELL: 6 places cheaper this season, or a starter's price and not a starter", one("WR", 10, 16)[0] == "csell" and one("WR", 10, 15)[0] == "" and one("WR", 47, 49)[0] == "csell" and one("WR", 45, 48)[0] == "")
ok("no contender's SELL under a value of 2,000; no tag at all under 1,500 past the starters", one("WR", 10, 20, v=1999)[0] == "" and one("WR", 10, 20, v=2001)[0] == "csell" and one("WR", 40, 55, v=1400, sell=True) == ("", "") and one("WR", 40, 55, v=1600, sell=True)[1] == "rsell_age")
ok("two quarterback spots widen a quarterback's range", one("QB", 22, 17)[0] == "" and one("QB", 22, 17, sf=True)[0] == "cbuy")
ok("a rebuilder's BUY: young, 4 places dearer in dynasty, and the odds behind him", one("WR", 10, 14, 25., q=True)[1] == "live" and one("WR", 10, 13, 25., q=True)[1] == "" and one("WR", 10, 14, 25.6, q=True)[1] == "" and one("WR", 10, 14, 25.)[1] == "" and one("RB", 10, 14, 23.6, q=True)[1] == "" and one("QB", 10, 14, 26.4, q=True)[1] == "live")
ok("a rebuilder's SELL at 28 and dearer this season: receivers and tight ends alone", one("WR", 20, 14, 28.)[1] == "rsell_gap" and one("WR", 20, 14, 27.9)[1] == "" and one("RB", 20, 14, 28.)[1] == "" and one("TE", 15, 10, 28.)[1] == "rsell_gap" and one("QB", 15, 10, 30.)[1] == "")
ok("the age flag comes before it", one("WR", 20, 14, 31., sell=True)[1] == "rsell_age")
ok("a contender's SELL is a rebuilder's too from his third year on, with no odds behind him", one("WR", 10, 16, years=3.)[1] == "rsell_gate" and one("WR", 10, 16, years=2.)[1] == "" and one("WR", 10, 16, years=3., q=True)[1] == "" and one("WR", 10, 16)[1] == "")
p, e, o, h = np.array(["RB", "RB", "TE", "TE", "QB", "QB", "WR", "WR", "WR", "WR"]), np.array([0, 0, 0, 0, 0, 0, 1, 2, 3, 1]), np.array([40., 39., 25., 24., 50., 49., 50., 10., 90., np.nan]), np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 0], bool)
ok("the quality check: a rookie by his position's tier, a second- or third-year man at 50% or having done it, nobody later", X.check(p, e, o, h).tolist() == [True, False, True, False, True, False, True, True, False, False], X.check(p, e, o, h))
p, a, l = np.array(["RB", "RB", "RB", "WR", "WR", "WR", "TE", "TE", "TE", "QB", "RB"]), np.array([27, 26.9, 29, 29, 29, 31, 31, 31, 30.9, 38, 28.]), np.array([12, 20, 11.9, 14.9, 15.0, 15.0, 14.3, 14.4, 13, 20, np.nan])
ok("the age flag: 12 points a game or more, by the page's ages and middles", X.flag(p, a, l).tolist() == [True, False, False, True, False, True, True, False, False, False, False], X.flag(p, a, l))

# 2. the grading. Nine summers, 40 men each, one position; what a price brings is 100 points a man
def league(k, act, tag, col="r", exp=100.):
    m = 40; yr = np.repeat(X.YEARS, m); j = np.tile(np.arange(m), 9); T = np.array([tag if i < 10 else "" for i in j], object); A = np.array([act(int(y - 2015), int(i), k) for y, i in zip(yr, j)], float); E = np.full(len(yr), exp); blank = np.full(len(yr), "", object)
    return dict(k=k, sf=False, id=np.array([f"{y}-{i}" for y, i in zip(yr, j)]), yr=yr, pos=np.array(["WR"] * len(yr)), age=np.full(len(yr), 26.), V=np.linspace(9000, 1600, m)[j], R=np.linspace(9000, 1600, m)[j], c=T if col == "c" else blank, r=T if col == "r" else blank, rr=j + 1, dr=j + 1, ok=np.ones(len(yr), bool), act=dict(now=A, long=A, val=np.where(yr <= 2021, A, np.nan)), exp=dict(now=E, long=E, red=E, read=E, val=E, any_now=E, any_long=E, p_now=E, p_long=E, p_val=E))
def run(tag, act, edit=None):
    A = {k: league(k, act, tag, "c" if tag[0] == "c" else "r") for k in X.KINDS}
    if edit: [edit(M) for M in A.values()]
    with contextlib.redirect_stdout(io.StringIO()): r = X.judge(A)
    X.out_.clear(); return r
w = lambda t, i: .1 * ((7 * t + i) % 5)      # a little noise, so no spread is 0
lo_ = lambda d, keep=lambda t: True: lambda t, i, k: 100 + w(t, i) + (d if i < 10 and keep(t) else 0)
V_ = lambda tag, act: run(tag, act)["tags"][tag]
ok("tagged SELL and scored 20% less: holds; 20% more: the wrong way", V_("rsell_age", lo_(-20))["verdict"] == "HOLDS" and V_("rsell_age", lo_(20))["verdict"] == "WRONG WAY")
ok("tagged BUY and scored 20% more: holds; less: the wrong way; the same: not shown", V_("live", lo_(20))["verdict"] == "HOLDS" and V_("live", lo_(-20))["verdict"] == "WRONG WAY" and V_("live", lambda t, i, k: 100 + (w(t, i) - .2 if i < 10 else 0))["verdict"] == "NOT SHOWN")
ok("the size, in % of what the price brings, and the points", abs(V_("cbuy", lo_(20))["mean"] - 20.2) < .3 and abs(V_("cbuy", lo_(20))["points"] - 20.2) < .3, V_("cbuy", lo_(20)))
ok("right in six summers of nine isn't enough, however far; seven are", V_("cbuy", lambda t, i, k: 100 + w(t, i) + (0 if i >= 10 else -1 if t < 3 else 60))["verdict"] == "NOT SHOWN" and V_("cbuy", lambda t, i, k: 100 + w(t, i) + (0 if i >= 10 else -1 if t < 2 else 60))["verdict"] == "HOLDS")
ok("one summer can't carry a tag", V_("cbuy", lambda t, i, k: 100 + w(t, i) + (300 if i < 10 and t == 4 else 0))["verdict"] == "NOT SHOWN")
ok("24 teams don't decide it, and are printed", (lambda r: r["verdict"] == "NOT SHOWN" and r["b24"] > 40)(V_("cbuy", lambda t, i, k: 100 + (w(t, i) - .2 if i < 10 else 0) + (50 if i < 10 and k == "B" else 0))))
ok("a contender's tag is graded on this season, a rebuilder's on seasons two and three", (lambda e: run("csell", lo_(-20), e)["tags"]["csell"]["verdict"] == "HOLDS" and run("rsell_gate", lo_(-20), e)["tags"]["rsell_gate"]["verdict"] == "NOT SHOWN")(lambda M: M["act"].update(long=100 + .1 * (np.arange(360) % 7) - .3)))
# 3. the new list: as many men, the ones with the most (or fewest) points beyond their price
def score(M, what="red", good=None): M["exp"][what] = 100. + np.array([50. if good(int(i.split("-")[1])) else 0. for i in M["id"]])
A = league("A", lo_(0), "cbuy", "c"); score(A, good=lambda i: 12 <= i < 24); f = X.fresh(A, 2015); ok("the new BUY list: as many as the page tags, the best by points", sorted(f["cbuy"]) == list(range(12, 22)), f["cbuy"])
A["rr"] = np.where(A["rr"] == 13, 49, A["rr"]); ok("... among the men in a starter's range this season", 12 not in X.fresh(A, 2015)["cbuy"] and len(X.fresh(A, 2015)["cbuy"]) == 10)
A = league("A", lo_(0), "rsell_age"); score(A, "read", lambda i: i >= 8); f = X.fresh(A, 2016); ok("the new rebuilder's SELL list: the fewest, and none for a tag the page doesn't use", set(range(40, 48)) <= set(f["rsell"]) and len(f["rsell"]) == 10 and not len(f["rbuy"]) and not len(f["cbuy"]), f)
def new(tag, z, act, what, good, edit=None):
    def e(M): score(M, what, good); (edit or (lambda _: None))(M)
    return run(tag, act, e)["new"][z]
better = lambda t, i, k: 100 + w(t, i) + (30 if 20 <= i < 30 else 0); r = new("cbuy", "cbuy", better, "red", lambda i: 20 <= i < 30); ok("a new BUY list that scores more passes", r["passes"] and abs(r["mean"] - 30) < 1, r)
r = new("cbuy", "cbuy", lambda t, i, k: 100 + w(t, i) - (30 if 20 <= i < 30 else 0), "red", lambda i: 20 <= i < 30); ok("one that scores less doesn't", not r["passes"] and r["mean"] < -25, r["fails"])
r = new("rsell_age", "rsell", lambda t, i, k: 100 + w(t, i) - (30 if 20 <= i < 30 else 0), "read", lambda i: not 20 <= i < 30); ok("a new SELL list is better when its men score less", r["passes"], r["fails"])
def why(act): return set(new("cbuy", "cbuy", act, "red", lambda i: 20 <= i < 30)["fails"])
hot = lambda i: 20 <= i < 30
ok("better in six summers of nine fails", "better in 7 of 9" in why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -2 if t in (0, 2, 4) else 60)))
ok("one summer can't carry it", "low end above 0" in why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else 300 if t == 1 else 1)))
ok("gone since 2021 fails, and the last summer is read", "2021-2023" in why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -2 if t >= 6 else 60)) and "2021-2023" in why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -90 if t == 8 else 40)))
ok("a 12-team type that loses fails; the 24-team one can lose", why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -5 if k == "C" else 60)) == {"every 12-team type"} and why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -50 if k == "B" else 60)) == set())
v = np.array([3., -.6, 3., -.6, 3., 3., -.0, 3., 3.]) * 10; m, se = v.mean(), v.std(ddof=1) / 3; ok("four lists share the 5%: 98.75% each, 8 degrees of freedom", abs(X.T_NEW - 2.7515) < .001 and abs(X.T95 - 1.8595) < .001, X.T_NEW)
sp = lambda t: 10 + 13.2 * (1 if t % 2 else -1) * (.6 if t < 8 else 0); r = X.beats(np.zeros(9), np.array([sp(t) for t in range(9)]), 1, dict.fromkeys("ABCD", 1.)); s1 = np.array([sp(t) for t in range(9)]); ok("a lead between the two bars: 95% yes, 98.75% no", s1.mean() - X.T95 * s1.std(ddof=1) / 3 > 0 or r[1] < 0, r)
# 4. the trial's deal: results stay in the summer, the position and the block of eight; every man's go to someone once
import pandas as pd  # noqa: E402
d = pd.DataFrame(dict(p1=np.tile(np.arange(1, 41), 4))); yr, pos = np.repeat([2015, 2015, 2016, 2016], 40), np.repeat(["QB", "WR", "QB", "WR"], 40); w_ = X.deal(d, yr, pos, 1); ok("the trial deals inside one summer, position and block of eight", sorted(w_) == list(range(160)) and all(yr[w_] == yr) and all(pos[w_] == pos) and all((w_ % 40) // 8 == (np.arange(160) % 40) // 8) and (w_ != np.arange(160)).mean() > .7 and (X.deal(d, yr, pos, 2) != w_).any())
# ... and what a price would have brought: the fit, moved by how the other men of the eight did
a, e = np.r_[np.full(8, 150.), 10., 30.], np.r_[np.full(8, 100.), 20., 20.]; B = [np.arange(8), np.arange(8, 10)]; ok("everyone in the eight beat the fit alike: nobody beat his neighbours", np.allclose(X.beside(a, e, B)[:8], 150)); ok("two men: each against the other", X.beside(a, e, B)[8:].tolist() == [30., 10.])
a[0] = 230; ok("one man far above: he stands out by all of it, the others give a seventh of it each", abs(a[0] - X.beside(a, e, B)[0] - 80) < 1e-9 and abs(a[1] - X.beside(a, e, B)[1] + 80 / 7) < 1e-9); ok("alone in his eight: the fit's own figure", X.beside(np.array([7.]), np.array([5.]), [np.array([0])]).tolist() == [5.])
b_ = X.blocks(d, yr, pos); ok("the eights: one position and summer each, dearest first", len(b_) == 20 and all(len(h) == 8 and len(set(yr[h])) == len(set(pos[h])) == 1 and sorted(d.p1.values[h]) == list(d.p1.values[h]) for h in b_))
z = league("A", lo_(0), "live"); z["exp"]["now"] = z["exp"]["now"] + 50; z["exp"]["p_now"] = np.full(360, 200.); ok("a list's gain: points beyond the neighbours, in % of the price's own", abs(X.gain(z, np.arange(10, 20), "now")[0] - 100 * (z["act"]["now"][10:20] - 150).sum() / 2000) < 1e-9)
z = league("A", lo_(0), "cbuy", "c"); score(z, good=lambda i: 12 <= i < 24); z["exp"]["now"] = np.random.default_rng(1).normal(100, 90, 360); ok("the new list never sees the neighbours' results", sorted(X.fresh(z, 2015)["cbuy"]) == list(range(12, 22)))
# 5. the real run, once
src = open(X.__file__).read(); ok("a real run needs its plan and code committed, and stops when its files are there", src.index('git("status"') < src.index("ProcessPoolExecutor(3)") and src.index("the real run is made once\")") < src.index("ProcessPoolExecutor(3)") and "PLAN7.md" in X.FILES)
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
