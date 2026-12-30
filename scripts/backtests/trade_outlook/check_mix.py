"""mix.py's rule on made-up rows: a list that clears every point passes, and each point fails by itself.  python check_mix.py"""
import copy, numpy as np, mix
J, YEARS = mix.J, mix.YEARS
def rows(h, edit=None):      # today's list +0.5 for me, +0.2 for the partner, +18 later; the new one +0.4 better and a little noise by summer
    R = []
    for n, y in enumerate(YEARS):
        for k in J.LG:
            now = [.5, .2, 0., -.5, 18., 12, .5]; new = [.9 + .02 * (n % 3), .2, 0., -.5, 16., 12, .5]
            if edit: edit(new, now, n, y, k)
            R.append(dict(me=0, h=h, k=k, y=y, lists=dict(now=now, s2=new)))
    return R
def put(i, f):
    def e(new, now, n, y, k):
        v = f(n, y, k)
        if v is not None: new[i] = v
    return e
big = next(k for k in J.LG if J.LG[k]["teams"] >= 20); small = next(k for k in J.LG if J.LG[k]["teams"] < 20)
one, two, long_ = "1 low", "2 better", "long"
T = [("a clean pass", None, {"now", "long"}, set()),
     ("one summer does it all: low end", put(0, lambda n, y, k: 9. if n == 0 else .51), {"now", "long"}, {"1"}),
     ("worse in three summers, a little", put(0, lambda n, y, k: .49 if n in (0, 1, 2) else 1.5), {"now", "long"}, {"2"}),
     ("the last three summers lose", put(0, lambda n, y, k: .3 if y >= 2021 else 3.), {"now", "long"}, {"2", "3"}),
     ("a 24-team loss", put(0, lambda n, y, k: .3 if k == big else None), {"now", "long"}, {"4"}),
     ("a 12-team type loses", put(0, lambda n, y, k: .3 if k == small else 1.5), {"now", "long"}, {"4"}),
     ("the partner pays", put(1, lambda n, y, k: -.1), {"now", "long"}, {"5"}),
     ("a rebuilder's value goes", put(4, lambda n, y, k: 11.), {"long"}, {"6"}),
     ("fewer trades: against as many from the top of today's", put(6, lambda n, y, k: 1.2), {"now", "long"}, {"1", "2", "3", "4"})]
H_ = {"now": J.HOR[0], "long": J.HOR[1]}; assert H_["long"] == "long", J.HOR
bad = 0
for name, e, hs, want in T:
    for h in sorted(hs):
        r = mix.judge(rows(H_[h], e), H_[h], "s2"); got = {q[0] for q, v in r["rule"].items() if not v}; ok = got == want and r["passes"] == (not want); bad += not ok; mix.out_.clear(); print("ok  " if ok else "FAIL", name, h, "" if ok else f"failed {sorted(got)}, wanted {sorted(want)}")
# versus(): one goal over another
def goals(f):
    R = []
    for n, y in enumerate(YEARS):
        for k in J.LG: R.append(dict(me=0, h="long", k=k, y=y, lists=dict(now=[.3 + f(n, y, k) + .01 * (n % 2), 0., 0., 0., 0., 12, 0.], closest=[.3, 0., 0., 0., 0., 12, 0.])))
    return R
for name, f, want in [("a goal that is better", lambda n, y, k: .2, set()), ("no better", lambda n, y, k: -.01 if n % 2 else 0., {"1", "2"}), ("better in six summers", lambda n, y, k: -.02 if n < 3 else .5, {"2"}), ("a type that loses", lambda n, y, k: -.1 if k == small else .5, {"4"}), ("24 teams don't decide", lambda n, y, k: -.5 if k == big else .2, set()), ("gone since 2021", lambda n, y, k: -.02 if y >= 2021 else .5, {"2", "3"})]:
    r = mix.versus(goals(f), "long", "now", "closest", dict(now="new", closest="old")); got = {q[0] for q, v in r["rule"].items() if not v}; ok = got == want and r["passes"] == (not want); bad += not ok; mix.out_.clear(); print("ok  " if ok else "FAIL", "goals:", name, "" if ok else f"failed {sorted(got)}, wanted {sorted(want)}")
# grade(): a made-up league of four teams, points that simply add up. A list read back in as "added" has to come out as today's; one trade is worked out by hand
r = np.random.default_rng(5); pts = np.column_stack([10 + np.arange(24) * 3., 200 - np.arange(24) * 5.]); tm = [list(range(i * 6, i * 6 + 6)) for i in range(4)]; shown = [dict(them=2, send=[1], get=[13]), dict(them=3, send=[2], get=[20])]
F = dict(kinds=["contender", "rebuild", "rebuild", "contender"], teams=[dict(me=0, kind="contender", shown=shown), dict(me=1, kind="rebuild", shown=[dict(them=2, send=[7], get=[15])])])
X = dict(s2=[[[q["them"], q["send"], q["get"]] for q in t["shown"]] for t in F["teams"]], s9=[[[3, [0], [23]]], []])
got = mix.grade(F, X, tm, [], np.arange(24.), lambda t: tuple(pts[list(t)].sum(0)), lambda a, b: float(len(b) + 1)); tot = lambda t, j: pts[t, j].sum()
def same(c, t): global bad; bad += not c; print(("ok   " if c else "FAIL ") + t)
same(all(np.allclose(q["lists"]["now"], q["lists"]["s2"]) for q in got), "today's list handed back in is graded as today's")
z = got[0]["lists"]["s9"]; me, him = 100 * (pts[23, 0] - pts[0, 0]) / tot(tm[0], 0), 100 * (pts[0, 0] - pts[23, 0]) / tot(tm[3], 0); same(np.allclose(z[:2], [me, him]) and z[5] == 1, "a contender's trade, by hand: mine this season, the partner's this season")
z = got[1]["lists"]["now"]; same(np.allclose(z[:3], [100 * (pts[15, 1] - pts[7, 1]) / tot(tm[1], 1), 100 * (pts[7, 1] - pts[15, 1]) / tot(tm[2], 1), 100 * (pts[15, 0] - pts[7, 0]) / tot(tm[1], 0)]), "a rebuilder's, by hand: seasons two and three, and this season beside it")
same(np.isclose(got[0]["lists"]["s9"][6], 100 * (pts[13, 0] - pts[1, 0]) / tot(tm[0], 0)), "one new trade is held against the first of today's, not against all of them"); same(got[1]["lists"]["s9"] == [0.] * 5 + [0., got[1]["lists"]["s9"][6]], "an empty list gains nothing")
print("all pass" if not bad else f"{bad} FAILED"); raise SystemExit(bad > 0)
