"""mix.py's rule on made-up rows: a list that clears every point passes, and each point fails by itself.  python check_mix.py"""
import os, numpy as np, mix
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
     ("a low end between the two bars (95% yes, 97.5% no)", put(0, lambda n, y, k: .5 + (.77 if n % 3 == 0 else .001)), {"now", "long"}, {"1"}),
     ("the 24-team type can't carry it", put(0, lambda n, y, k: 9. if k == big else .5), {"now", "long"}, {"1", "2"}),
     ("the market after 2021 isn't known: nothing there counts", put(4, lambda n, y, k: 99. if y > 2021 else 11.), {"long"}, {"6"}),
     ("a rebuilder's value under 0, and today's too", lambda new, now, n, y, k: (new.__setitem__(4, -1.), now.__setitem__(4, -9.)), {"long"}, {"6"}),
     ("fewer trades: against as many from the top of today's", put(6, lambda n, y, k: 1.2), {"now", "long"}, {"1", "2", "3", "4"})]
H_ = {"now": J.HOR[0], "long": J.HOR[1]}; assert H_["long"] == "long", J.HOR
bad = 0
for name, e, hs, want in T:
    for h in sorted(hs):
        r = mix.judge(rows(H_[h], e), H_[h], "s2"); got = {q[0] for q, v in r["rule"].items() if not v}; ok = got == want and r["passes"] == (not want); bad += not ok; mix.out_.clear(); print("ok  " if ok else "FAIL", name, h, "" if ok else f"failed {sorted(got)}, wanted {sorted(want)}")
# versus(): one goal over another
def goals(f, them=0., later=9., h="long", old=(0., 12.)):
    R = []
    for n, y in enumerate(YEARS):
        for k in J.LG: R.append(dict(me=0, h=h, k=k, y=y, lists=dict(now=[.3 + f(n, y, k) + .01 * (n % 2), them, 0., 0., later, 12, 0.], closest=[.3, old[0], 0., 0., old[1], 12, 0.])))
    return R
for name, f, want in [("a goal that is better", lambda n, y, k: .2, set()), ("no better", lambda n, y, k: -.01 if n % 2 else 0., {"1", "2"}), ("better in six summers", lambda n, y, k: -.02 if n < 3 else .5, {"2"}), ("a type that loses", lambda n, y, k: -.1 if k == small else .5, {"4"}), ("24 teams don't decide", lambda n, y, k: -.5 if k == big else .2, set()), ("gone since 2021", lambda n, y, k: -.02 if y >= 2021 else .5, {"2", "3"}), ("one summer does it all", lambda n, y, k: 9. if n == 0 else .01, {"1"}), ("a low end between the two bars", lambda n, y, k: .77 if n % 3 == 0 else .001, {"1"})]:
    r = mix.versus(goals(f), "long", "now", "closest", dict(now="new", closest="old"), mix.T975); got = {q[0] for q, v in r["rule"].items() if not v}; ok = got == want and r["passes"] == (not want); bad += not ok; mix.out_.clear(); print("ok  " if ok else "FAIL", "goals:", name, "" if ok else f"failed {sorted(got)}, wanted {sorted(want)}")
got = mix.versus(goals(lambda n, y, k: -30. if y == YEARS[-1] else .2), "long", "now", "closest", dict(now="new", closest="old"), mix.T975); mix.out_.clear(); ok = {q[0] for q, v in got["rule"].items() if not v} == {"1", "3", "4"} and len(got["lead"]) == len(YEARS); bad += not ok; print("ok  " if ok else "FAIL", "goals: the last summer counts")
near = lambda n, y, k: .77 if n % 3 == 0 else .001; up2 = lambda n, y, k: .2
def vs(t=mix.T975, h="long", f=up2, **q): r = mix.versus(goals(f, h=h, **q), h, "now", "closest", dict(now="new", closest="old"), t); mix.out_.clear(); return {x[0] for x, v in r["rule"].items() if not v}, r["worse"]
def same(c, t): global bad; bad += not c; print(("ok   " if c else "FAIL ") + t)
same(vs(mix.H.T90, f=near) == (set(), False), "goals: at 95% the low end between the bars is enough")
same(vs(them=-.1)[0] == {"5"} and vs(them=-.1, old=(-.2, 12.))[0] == set() and vs(them=-.3, old=(-.2, 12.))[0] == {"5"}, "goals: the partner may lose no more than under the old goal, or not at all")
same(vs(later=7.9)[0] == {"6"} and vs(later=8.1)[0] == set() and vs(later=-1., old=(0., -9.))[0] == {"6"}, "goals: a rebuilder's list keeps two thirds of the old goal's market gain, and isn't under 0")
same(vs(h=J.HOR[0], later=0.)[0] == set(), "goals: no market point for a contender")
same(vs(f=lambda n, y, k: -.2)[1] and not vs(f=lambda n, y, k: -9. if n == 0 else -.02)[1] and not vs(f=lambda n, y, k: .01 if n < 3 else -.5)[1] and not vs()[1], "goals: worse only when the high end is under 0 and it's down in 7 of 9")
# grade(): a made-up league of four teams, points that simply add up. A list read back in as "added" has to come out as today's; one trade is worked out by hand
r = np.random.default_rng(5); pts = np.column_stack([10 + np.arange(24) * 3., 200 - np.arange(24) * 5.]); tm = [list(range(i * 6, i * 6 + 6)) for i in range(4)]; shown = [dict(them=2, send=[1], get=[13]), dict(them=3, send=[2], get=[20])]
F = dict(kinds=["contender", "rebuild", "rebuild", "contender"], teams=[dict(me=0, kind="contender", shown=shown), dict(me=1, kind="rebuild", shown=[dict(them=2, send=[7], get=[15])])])
X = dict(s2=[[[q["them"], q["send"], q["get"]] for q in t["shown"]] for t in F["teams"]], s9=[[[3, [0], [23]]], []])
got = mix.grade(F, X, tm, [], np.arange(24.), lambda t: tuple(pts[list(t)].sum(0)), lambda a, b: float(len(b) + 1)); tot = lambda t, j: pts[t, j].sum()
same(all(np.allclose(q["lists"]["now"], q["lists"]["s2"]) for q in got), "today's list handed back in is graded as today's")
z = got[0]["lists"]["s9"]; me, him = 100 * (pts[23, 0] - pts[0, 0]) / tot(tm[0], 0), 100 * (pts[0, 0] - pts[23, 0]) / tot(tm[3], 0); same(np.allclose(z[:2], [me, him]) and z[5] == 1, "a contender's trade, by hand: mine this season, the partner's this season")
z = got[1]["lists"]["now"]; same(np.allclose(z[:3], [100 * (pts[15, 1] - pts[7, 1]) / tot(tm[1], 1), 100 * (pts[7, 1] - pts[15, 1]) / tot(tm[2], 1), 100 * (pts[15, 0] - pts[7, 0]) / tot(tm[1], 0)]), "a rebuilder's, by hand: seasons two and three, and this season beside it")
same(np.isclose(got[0]["lists"]["s9"][6], 100 * (pts[13, 0] - pts[1, 0]) / tot(tm[0], 0)), "one new trade is held against the first of today's, not against all of them"); same(got[1]["lists"]["s9"] == [0.] * 5 + [0., got[1]["lists"]["s9"][6]], "an empty list gains nothing")
# one(): the files, whose results, which seasons. A made-up league on disk
import tempfile, fakelab as FL
FL.seasons(); T_ = lambda o, me: [[o, [me * 4 + x], [o * 4 + x], 5. - x, None, 0] for x in range(4)]
with tempfile.TemporaryDirectory() as lab:
    name, F = FL.lay(lab, [(0, T_(4, 0)), (1, T_(4, 1)), (2, T_(8, 2)), (3, T_(8, 3))]); new = [[[9, [t["me"] * 4], [37]]] for t in F["teams"]]; FL.put(lab, "added", name, dict(r2=new, s2=[[] for _ in new], s0=[]))
    R = mix.one((None, lab, FL.K, False, ["r2"])); hand = lambda q, t: np.mean([FL.by_hand(F, t["me"], *x) for x in q], axis=0)
    same(len(R) == 4 and all(np.allclose(r["lists"]["now"][:2], hand([(x["them"], x["send"], x["get"]) for x in t["shown"]], t)) and np.allclose(r["lists"]["r2"][:2], hand(new[i], t)) for i, (r, t) in enumerate(zip(R, F["teams"]))), "a league on disk, whole: a contender's list by this season, a rebuilder's by seasons two and three, the partner's by his own, the run asked for")
    for has in (dict(r2=new), dict(r2=new, s2=[[] for _ in new])):
        FL.put(lab, "added", name, has)
        try: mix.one((None, lab, FL.K, False, ["r2"])); stop = False
        except ValueError as e: stop = "guard" in str(e)
        same(stop, f"a league without its guard run stops a real score ({', '.join(has)} there)")
src = open(mix.__file__).read(); same('versus(R, h, "now", "closest", dict(N, now="Rebuild" if h == "long" else "Win now"), T975)' in src and 'versus(R, h, "hit", "closest", N, H.T90)' in src, "the real run asks 97.5% of the goal that fits the team, 95% of Chance at a Hit"); same(src.index('"mix.json"), "w")') < src.index("assert as_before"), "the real run writes its files before it can stop")
hook = open(os.path.join(mix.HERE, "finder_add.mjs")).read(); line = next(x for x in hook.split("\n") if "const plain0 = " in x); print("     ", line.strip()[:230]); same("const plain0 = got.s0 || got.r0; if (plain0 && JSON.stringify(plain0) !==" in hook and "false" not in line and "throw new Error" in line, "the harness checks a run with nothing added against today's list, whichever readings it names")
print("all pass" if not bad else f"{bad} FAILED"); raise SystemExit(bad > 0)
