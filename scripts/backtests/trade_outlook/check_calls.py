"""J102's self-test: made-up cards where the answer is known, one made-up league by hand. python check_calls.py"""
import os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calls as C  # noqa: E402

bad = n = 0
def ok(name, x, say=""):
    global bad, n; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + (f" :: {say}" if say != "" and not x else ""))


def cards(truth, seed=1, tilt=0., j=0, teams=6, each=120):
    """truth(row dict, rng) -> the log odds that a trade helps; tilt: the odds in the summer read differ from the others by it"""
    rng = np.random.default_rng(seed); D = {}
    for k in "ABCD":
        R = []
        for y in C.YEARS:
            for t in range(teams):
                for _ in range(each):
                    q = dict(now=rng.normal(0, 4), fit=rng.choice([-3, 0, 0, 3]), fut=rng.normal(0, 8), age=rng.choice([0, 0, -2]), junk=rng.normal(0, 4)); s = q["now"] + q["fit"] + q["fut"] / 8 + q["age"] + q["junk"]
                    p = 1 / (1 + np.exp(-truth(q) - (tilt if y % 2 else -tilt))); g = abs(rng.normal(0, 1)) + .01; R.append([y, 0, t, j, 0, s, s, q["now"], q["fit"], q["fut"], q["age"], g if rng.random() < p else -g])
        D[k] = R
    return D


C.say = lambda s="": None
r = C.judge(cards(lambda q: .15 * q["now"] + .1 * q["fit"]), "now"); ok("the tested parts are the truth: passes", r["passes"], r["rule"]); ok("and the weights come back", abs(r["weights"][0] - .15) < .02 and abs(r["weights"][1] - .1) < .03, r["weights"])
r = C.judge(cards(lambda q: .15 * (q["now"] + q["fit"] + q["fut"] / 8 + q["age"] + q["junk"])), "now"); ok("today's score is the truth: fails", not r["passes"] and not r["rule"]["1 low end above 0"], r["rule"])
r = C.judge(cards(lambda q: 0.), "now"); ok("nothing says anything: fails, level", not r["passes"] and abs(np.mean(r["lead"])) < .3, r["lead"])
r = C.judge(cards(lambda q: .15 * q["now"], tilt=.8), "now"); ok("the odds swing from summer to summer: the misses are read by summer", r["low"] < np.mean(r["lead"]))
d = cards(lambda q: .15 * q["now"])
for z in d["C"]: z[7] = -z[7]
r = C.judge(d, "now"); ok("one league type the other way round: stopped by that alone", not r["rule"]["3 every league type"], r["types"])
d = cards(lambda q: .3 * q["now"] + (.9 if q["now"] > 0 else -.9) * 2); r = C.judge(d, "now"); ok("a jump a straight line can't follow is seen in the fifths", max(abs(a - b) for a, b in r["calibration"]) > 2, r["calibration"])
r = C.judge(cards(lambda q: .02 * q["fut"] + .2 * q["now"] + .3 * q["age"], j=1), "long"); ok("later seasons, its own parts: passes, with the summers apart", r["passes"] and "5 summers that share no season" in r["rule"], r["rule"])

# the words at the page's own lines
html = open(os.path.join(HERE, "..", "..", "..", "index.html")).read(); ok("the page's lines are the ones used here", "score >= 5 ? ['Take it'" in html and "score >= 1.5 ? ['Lean yes'" in html and "score > -1.5 ? ['Coin flip'" in html and "score > -5 ? ['Lean no" in html)
ok("words at the edges", [C.word(s) for s in (5, 4.99, 1.5, 1.49, -1.49, -1.5, -4.99, -5)] == [0, 1, 1, 2, 2, 3, 3, 4])

# one league worked out by hand: team 0 (contender) sends man 0 (10 points now, 0 later) to team 1 (rebuild) for man 2 (4 now, 30 later); a team's points are the sum of its men
now, later = {0: 10., 1: 5., 2: 4., 3: 5.}, {0: 0., 1: 10., 2: 30., 3: 10.}; pts = lambda t: (sum(now[i] for i in t), sum(later[i] for i in t)); card = lambda s: dict(s=s, s0=s + 1, c=dict(now=s, value=9.))
F = dict(kinds=["contender", "rebuild", "retool"], teams=[dict(me=0, raw=[[1, [0], [2], 0, 0, 0], [2, [0], [], 0, 0, 0]], cards=[[0, card(-3), card(2)], [1, card(1), card(1)]])])
q = C.rows(F, [[0, 1], [2, 3], []], [], np.zeros(4), pts, 2015, 0); ok("a team in between has no line of its own", len(q) == 3, len(q)); ok("the contender by this season: 15 to 9, down 40%", abs(q[0][11] + 40) < 1e-9 and q[0][3] == 0 and q[0][4] == 0, q[0]); ok("the rebuilder by the seasons after: 40 to 10, down 75%", abs(q[1][11] + 75) < 1e-9 and q[1][3] == 1 and q[1][4] == 1, q[1])
ok("each side carries its own card", q[0][5:8] == [-3, -2, -3] and q[1][5:8] == [2, 3, 2], [q[0], q[1]]); ok("a trade that changes nothing is half a yes", list(C.won(np.array([1., 0., -1.]))) == [1, .5, 0])
A = np.array([[y, 0, 0, 0, 0, 0, 0, x, 0, 0, 0, x] for y in C.YEARS for x in (-1., 1.)]); p0, _ = C.forecast(A, np.array(["A"] * len(A)), [7], ["A"]); A2 = A.copy(); z = np.isin(A2[:, 0], (2018, 2019, 2020, 2021, 2022)); A2[z, 11] *= -1; p1, _ = C.forecast(A2, np.array(["A"] * len(A)), [7], ["A"]); at = A[:, 0] == 2020
ok("a summer's own results and its neighbours' never reach its chances", np.allclose(p0[at], p1[at]) and not np.allclose(p0, p1))
q = C.rows(F, [[0, 1], [2, 3], []], [], np.zeros(4), pts, 2015, 0, lambda a_, b_: 100. * (sum(b_) - sum(a_))); ok("part 2: the worth is from each side's own seat", q[0][12] == 200 and q[1][12] == -200, [q[0][12], q[1][12]])
def priced(sign):
    d = cards(lambda q: .15 * q["now"], j=1); rng = np.random.default_rng(5)
    for k in d: d[k] = [r + [sign * r[7] + rng.normal(0, 3) if r[0] <= 2021 else np.nan] for r in d[k]]
    return d
ok("part 2: chances that keep their worth may speak alone", C.worth(priced(1), "long")["alone"]); x = C.worth(priced(-1), "long"); ok("part 2: chances bought with worth may not", not x["alone"] and x["top"] < 0 and np.mean(x["order"]["chance"]) < 0, x)
print(f"\n{n - bad} of {n} passed"); sys.exit(bool(bad))
