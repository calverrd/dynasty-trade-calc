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
ok("... and never without the contender's SELL", one("WR", 10, 15, years=3.) == ("", "") and one("WR", 10, 10, years=5.) == ("", ""))
p, e, o, h = np.array(["RB", "RB", "TE", "TE", "QB", "QB", "WR", "WR", "WR", "WR"]), np.array([0, 0, 0, 0, 0, 0, 1, 2, 3, 1]), np.array([40., 39., 25., 24., 50., 49., 50., 10., 90., np.nan]), np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 0], bool)
ok("the quality check: a rookie by his position's tier, a second- or third-year man at 50% or having done it, nobody later", X.check(p, e, o, h).tolist() == [True, False, True, False, True, False, True, True, False, False], X.check(p, e, o, h))
p, a, l = np.array(["RB", "RB", "RB", "WR", "WR", "WR", "TE", "TE", "TE", "QB", "RB"]), np.array([27, 26.9, 29, 29, 29, 31, 31, 31, 30.9, 38, 28.]), np.array([12, 20, 11.9, 14.9, 15.0, 15.0, 14.3, 14.4, 13, 20, np.nan])
ok("the age flag: 12 points a game or more, by the page's ages and middles", X.flag(p, a, l).tolist() == [True, False, False, True, False, True, True, False, False, False, False], X.flag(p, a, l))

# ... and what it knows of a man in August: ppg.json's season (the latest of 8 games or more, one or two back), its scoring and its one decimal
import pandas as pd  # noqa: E402
def look(rows, men):
    S = X.J.Seasons.__new__(X.J.Seasons); w = [dict(player_id=i, position=p, season=y, receiving_yards=10. * pts, receptions=float(rec)) for i, p, y, g, pts, rec in rows for _ in range(g)]; S.w = pd.DataFrame(w); S._s, S._f = {}, {}
    for c in ("passing_yards", "passing_tds", "passing_interceptions", "rushing_yards", "rushing_tds", "receiving_tds", "special_teams_tds", "sack_fumbles_lost", "rushing_fumbles_lost", "receiving_fumbles_lost", "passing_2pt_conversions", "rushing_2pt_conversions", "receiving_2pt_conversions"): S.w[c] = 0.
    return X.past(S, pd.DataFrame(men, columns=["id", "yr", "pos", "exp"]))
rows = [("a", "RB", 2014, 16, 15., 2), ("a", "RB", 2015, 3, 5., 1), ("a", "RB", 2016, 16, 9., 1), ("t", "TE", 2015, 16, 8., 4), ("w", "WR", 2015, 8, 10.04, 2), ("v", "WR", 2015, 7, 20., 2), ("k", "TE", 2016, 10, 7.5, 3)]
last, hit = look(rows, [("a", 2015, "RB", 5), ("a", 2016, "RB", 6), ("a", 2017, "RB", 7), ("a", 2018, "RB", 8), ("a", 2019, "RB", 9), ("t", 2016, "TE", 6), ("w", 2016, "WR", 1), ("v", 2016, "WR", 1), ("k", 2017, "TE", 1), ("k", 2018, "TE", 2), ("k", 2019, "TE", 3)]); nan = np.nan
ok("last season's points; after a lost season (3 games) the one before it, two back and no further", np.allclose(last[:5], [17., 17., 10., 10., nan], equal_nan=True), last[:5])
ok("a tight end's catch is worth 1.5, a receiver's 1; one decimal; 7 games are no season", last[5] == 14. and last[6] == 12. and np.isnan(last[7]), last[5:8])
ok("already at his mark: a tight end with the 1.5, in his first two years, not in his fourth", hit[8:].tolist() == [True, True, False], hit[8:])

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
def spread(m, k): x = np.array([1, -1, 1, -1, 1, -1, 1, -1, 0.]); return m + x * k      # nine summers around a mean, all on its side while k < m; the low end is m - t x 0.354 x k
ok("the tag's bar is 95%: a mean that clears 90% and not 95% isn't enough, one that clears 95% is", X.holds(spread(10, 9.99) * 1.0, 1)[0] == "HOLDS" and (lambda v: v.mean() - 1.397 * v.std(ddof=1) / 3 > 0 > v.mean() - 1.86 * v.std(ddof=1) / 3 and X.holds(v, 1)[0] == "NOT SHOWN")(np.array([1., 1, 1, 1, 1, 1, 1, 9, -1])))
ok("the wrong way needs its range past 0 too: a mean a little on the wrong side isn't", X.holds(np.array([5., -9, 5, -9, 5, -9, 5, -9, 0]), 1)[0] == "NOT SHOWN" and X.holds(spread(-10, 5), 1)[0] == "WRONG WAY")
v = np.array([-1., 30, -1, 30, 6, 30, 6, 30, -11]); ok("a rebuilder's tag must point the same way over the five summers that share no season; a contender's needn't", v[::2].mean() < 0 and X.holds(np.abs(v) * np.where(np.arange(9) % 2, 1, 1), 1, True)[0] == "HOLDS" and X.apart(v) == v[::2].mean())
v = np.array([-9., 30, 1, 30, 1, 30, 1, 30, 1]); ok("... the same nine figures: yes for a contender, no for a rebuilder", X.apart(v) < 0 and X.holds(v, 1)[0] == "HOLDS" and X.holds(v, 1, True)[0] == "NOT SHOWN" and X.holds(-v, 1)[0] == "WRONG WAY" and X.holds(-v, 1, True)[0] == "NOT SHOWN" and X.holds(-v, -1, True)[0] == "NOT SHOWN", (X.holds(v, 1), X.holds(-v, 1)))
odd = lambda t: -9 if t == 0 else 30 if t % 2 else 1; f_ = lambda t, i, k: 100 + (w(t, i) - .2) * .1 + (odd(t) if i < 10 else 0)
ok("... and the judge asks it of a rebuilder's tags alone", V_("live", f_)["verdict"] == "NOT SHOWN" and V_("cbuy", f_)["verdict"] == "HOLDS", (V_("live", f_)["verdict"], V_("cbuy", f_)["verdict"]))
ok("one summer can't carry a tag", V_("cbuy", lambda t, i, k: 100 + w(t, i) + (300 if i < 10 and t == 4 else 0))["verdict"] == "NOT SHOWN")
ok("24 teams don't decide it, and are printed", (lambda r: r["verdict"] == "NOT SHOWN" and r["b24"] > 40)(V_("cbuy", lambda t, i, k: 100 + (w(t, i) - .2 if i < 10 else 0) + (50 if i < 10 and k == "B" else 0))))
ok("each tag at its own horizon", X.OWN == dict(cbuy="now", csell="now", live="long", rsell_age="long", rsell_gap="long", rsell_gate="long") and X.SIDE == dict(cbuy=1, csell=-1, live=1, rsell_age=-1, rsell_gap=-1, rsell_gate=-1))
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
ok("... and 2021-2023 is three summers, no fewer: lost in 2021, a little up in the next two", "2021-2023" in why(lambda t, i, k: 100 + w(t, i) + (0 if not hot(i) else -50 if t == 6 else 5 if t > 6 else 40)))
ok("four lists share the 5%: 98.75% each, 8 degrees of freedom", abs(X.T_NEW - 2.7515) < .001 and abs(X.T95 - 1.8595) < .001, X.T_NEW)
v = np.array([1., 1, 1, 1, 1, 1, 1, 12, -1]) * 1.; v = np.where(np.arange(9) == 7, 4.2, v); m, h95, h98 = v.mean(), X.T95 * v.std(ddof=1) / 3, X.T_NEW * v.std(ddof=1) / 3; r = X.beats(np.zeros(9), v, 1, dict.fromkeys("ABCD", 1.)); ok("a lead between the two bars: over 95%, under 98.75%, so it fails on that alone", h95 < m < h98 and r[5] == ["low end above 0"], (m, h95, h98, r[5]))
v = np.array([-9., 30, 1, 30, 1, 30, 1, 30, 1]) + 5 * (np.arange(9) > 5); v[0] = -30; one4 = dict.fromkeys("ABCD", 1.); ok("a rebuilder's new list must lead over the five summers apart too", "the five summers apart" in X.beats(np.zeros(9), v, 1, one4, True)[5] and "the five summers apart" not in X.beats(np.zeros(9), v, 1, one4)[5], X.apart(v))
def bad5(z, tag, what): r = new(tag, z, lambda t, i, k: 100 + w(t, i) + X.PSIDE[z] * (0 if not hot(i) else -30 if t == 0 else 30 if t % 2 else 1), what, (lambda i: hot(i)) if X.PSIDE[z] > 0 else (lambda i: not hot(i))); return "the five summers apart" in r["fails"]
ok("... and the judge asks it of a rebuilder's lists alone", bad5("rsell", "rsell_age", "read") and bad5("rbuy", "live", "read") and not bad5("cbuy", "cbuy", "red"))
A = league("A", lo_(0), "csell", "c"); score(A, good=lambda i: i < 26 or i >= 36); ok("the new contender's SELL list: the fewest points for their price", sorted(X.fresh(A, 2015)["csell"]) == list(range(26, 36)), X.fresh(A, 2015)["csell"])
# 4. the trial's deal: results stay in the summer, the position and the block of eight; every man's go to someone once
d = pd.DataFrame(dict(p1=np.tile(np.arange(1, 41), 4))); yr, pos = np.repeat([2015, 2015, 2016, 2016], 40), np.repeat(["QB", "WR", "QB", "WR"], 40); w_ = X.deal(d, yr, pos, 1); ok("the trial deals inside one summer, position and block of eight", sorted(w_) == list(range(160)) and all(yr[w_] == yr) and all(pos[w_] == pos) and all((w_ % 40) // 8 == (np.arange(160) % 40) // 8) and (w_ != np.arange(160)).mean() > .7 and (X.deal(d, yr, pos, 2) != w_).any())
# ... and what a price would have brought: the fit, moved by how the other men of the eight did
a, e = np.r_[np.full(8, 150.), 10., 30.], np.r_[np.full(8, 100.), 20., 20.]; B = [np.arange(8), np.arange(8, 10)]; ok("everyone in the eight beat the fit alike: nobody beat his neighbours", np.allclose(X.beside(a, e, B)[:8], 150)); ok("two men: each against the other", X.beside(a, e, B)[8:].tolist() == [30., 10.])
a[0] = 230; ok("one man far above: he stands out by all of it, the others give a seventh of it each", abs(a[0] - X.beside(a, e, B)[0] - 80) < 1e-9 and abs(a[1] - X.beside(a, e, B)[1] + 80 / 7) < 1e-9); ok("alone in his eight: the fit's own figure", X.beside(np.array([7.]), np.array([5.]), [np.array([0])]).tolist() == [5.])
b_ = X.blocks(d, yr, pos); ok("the eights: one position and summer each, dearest first", len(b_) == 20 and all(len(h) == 8 and len(set(yr[h])) == len(set(pos[h])) == 1 and sorted(d.p1.values[h]) == list(d.p1.values[h]) for h in b_))
z = league("A", lo_(0), "live"); z["exp"]["now"] = z["exp"]["now"] + 50; z["exp"]["p_now"] = np.full(360, 200.); ok("a list's gain: points beyond the neighbours, in % of the price's own", abs(X.gain(z, np.arange(10, 20), "now")[0] - 100 * (z["act"]["now"][10:20] - 150).sum() / 2000) < 1e-9)
z = league("A", lo_(0), "cbuy", "c"); score(z, good=lambda i: 12 <= i < 24); z["exp"]["now"] = np.random.default_rng(1).normal(100, 90, 360); ok("the new list never sees the neighbours' results", sorted(X.fresh(z, 2015)["cbuy"]) == list(range(12, 22)))
# a trial with an effect in it: a tagged man's points move by that much of his price's worth, at his tag's horizon, and his neighbours' figure with him
z = league("A", lambda t, i, k: 100., "rsell_age"); z["B"] = [np.arange(i, i + 8) for i in range(0, 360, 8)]; z["T"] = [dict(act=z["act"], exp=z["exp"])]; g_ = X.plant(z, 0, 20); a_ = g_["act"]["long"][:40]
ok("a planted SELL of 20%: the tagged men 80, the rest 100, this season untouched, the neighbours' figure moved", np.allclose(a_, np.r_[np.full(10, 80.), np.full(30, 100.)]) and (g_["act"]["now"] == 100).all() and np.allclose(g_["exp"]["long"][8:16], np.r_[np.full(2, 100 - 20 / 7), np.full(6, 100 - 40 / 7)]) and (z["act"]["long"] == 100).all(), g_["exp"]["long"][8:16])

# 5. men(): made-up summers through the whole of it. Which summers each fit learns from, and that a summer's own results never reach who is tagged or listed
import json, tempfile  # noqa: E402
rng = np.random.default_rng(5); D = pd.DataFrame([dict(id=f"{p}{i}", yr=y, pos=p, age=22.04 + (i * 7 % 13) + (y - 2015) * .1, exp=i % 5, p1=float(i + 1), p=float(i + 1), v=9000. - 200 * i, xp=5., n=float(i + 1), odds=50.) for y in range(2011, 2024) for p in X.J.POS for i in range(24)]); nD = len(D); tmp = tempfile.mkdtemp(); [os.makedirs(f"{tmp}/{q}") for q in ("leagues", "finds", "odds")]
for y in X.YEARS:
    h = np.flatnonzero(D.yr == y); f = f"A_{y}_0.json"; json.dump(dict(row={str(9000000 + j): int(i) for j, i in enumerate(h)}), open(f"{tmp}/leagues/{f}", "w")); json.dump(dict(val={str(j): [float(D.v[i]), float(max(700, D.v[i] + rng.normal(0, 900)))] for j, i in enumerate(h)}), open(f"{tmp}/finds/{f}", "w")); json.dump({str(j): float(rng.uniform(5, 95)) for j in range(len(h))}, open(f"{tmp}/odds/{f}", "w"))
Yr, base = D.yr.values, 200 - 7 * (D.p1.values - 1); Y1 = dict(now=base + rng.normal(0, 30, nD), long=1.5 * base + rng.normal(0, 40, nD)); calls = []
class S0: seasons = staticmethod(lambda l: pd.DataFrame([dict(player_id=f"{p}{i}", season=y, g=16, ppg=20. - .5 * i, position=p) for y in range(2013, 2023) for p in X.J.POS for i in range(24)]))
def fake(Y): X.J.load = lambda raw, lab, k, sh, l=None: (None, D, {f: v.copy() for f, v in Y.items()}, np.full(nD, 1.), np.full(nD, 1.), Yr, D.pos.values, None, None, np.zeros(nD), None)
X.J.Seasons = lambda raw: S0; real_fit = X.J.fitted
def spy(X_, y_, yr, po, tr, te): calls.append((X_.shape[1], tuple(sorted(tr)), te[0], len(set(po)))); r = np.full(len(yr), np.nan); h = np.isin(yr, te); [r.__setitem__(h & (po == p), np.mean(y_[np.isin(yr, tr) & (po == p)]) - .1 * np.flatnonzero(h & (po == p))) for p in X.J.POS]; return r
X.J.fitted = spy; fake(Y1); m0 = X.men(("", tmp, "A", None)); wide = max(c[0] for c in calls); T_y = lambda te, keep: tuple(z for z in X.YEARS if keep(z, te))
near_, far_, two_ = (lambda z, t: z != t), (lambda z, t: abs(z - t) > 2), (lambda z, t: z != t and z <= 2021); kinds_ = {tr == T_y(te, near_) for _, tr, te, _ in calls}
ok("no fit learns from the summer it is read on", all(te not in tr for _, tr, te, _ in calls) and len(calls) == 9 * 6 + 7, len(calls))
ok("this season's fits leave the summer out, the ones for seasons two and three every summer that shares a season, the market's end in 2021", all(tr in (T_y(te, near_), T_y(te, far_), T_y(te, two_)) for _, tr, te, _ in calls) and sum(tr == T_y(te, two_) for _, tr, te, _ in calls) == 7 and sum(tr == T_y(te, far_) for _, tr, te, _ in calls) >= 27 and all(tr == T_y(te, far_) for c, tr, te, _ in calls if c == wide), sorted(kinds_))
Y2 = {f: np.where(Yr == 2019, v[::-1] * 3, v) for f, v in Y1.items()}; calls.clear(); fake(Y2); m1 = X.men(("", tmp, "A", None)); h = Yr == 2019; f0, f1 = X.fresh(X.with_(m0, 0), 2019), X.fresh(X.with_(m1, 0), 2019)
ok("2019's results changed: the same men tagged and listed in 2019, marked against other figures", (m0["c"] == m1["c"]).all() and (m0["r"] == m1["r"]).all() and all(list(f0[z]) == list(f1[z]) for z in f0) and np.allclose(m0["T"][0]["exp"]["p_long"][h], m1["T"][0]["exp"]["p_long"][h]) and not np.allclose(m0["T"][0]["exp"]["long"][h], m1["T"][0]["exp"]["long"][h]) and {z for z in m0["c"]} >= {"cbuy", "csell"} and {z for z in m0["r"]} >= {"live", "rsell_gate"}, (set(m0["c"]), set(m0["r"])))
ok("men(): ages to one decimal, the season in the league one more than his years since the draft", (m0["age"] == np.round(D.age.values, 1)).all() and not (D.exp.values[m0["r"] == "rsell_gate"] < 2).any() and (D.exp.values[m0["r"] == "rsell_gate"] == 2).any())
ok("the market two summers later: none after 2021", np.isnan(m0["T"][0]["act"]["val"][Yr > 2021]).all() and np.isfinite(m0["T"][0]["act"]["val"][(Yr <= 2021) & (Yr >= 2015)]).all())
X.J.fitted = real_fit

# 6. the real run, once
src = open(X.__file__).read(); ok("a real run needs its plan and code committed, and stops when its files are there", src.index('git("status"') < src.index("ProcessPoolExecutor(3)") and src.index("the real run is made once\")") < src.index("ProcessPoolExecutor(3)") and "PLAN7.md" in X.FILES)
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
