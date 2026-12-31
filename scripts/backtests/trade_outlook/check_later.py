"""J103's self-test: made-up cards where the answer is known, one league by hand. python check_later.py"""
import os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import later as Z  # noqa: E402

C, bad, n = Z.C, 0, 0; Z.say = lambda s="": None
def ok(name, x, say=""):
    global bad, n; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + (f" :: {say}" if say != "" and not x else ""))


def cards(truth, seed=1, off=None, each=150, teams=8):
    """a rebuilder's cards: this season's lineup, the later one (partly the same men), the 2-year line; one side in 25 gets an old running back who lifts today's lineup by 10% or more and the later one by nothing"""
    rng = np.random.default_rng(seed); D = {}
    for k in "ABCD":
        R = []
        for y in C.YEARS:
            for t in range(teams):
                for i in range(each):
                    old = i % 25 == 0; now = rng.uniform(10, 25) if old else rng.normal(0, 6); lt = rng.normal(0, 2) if old else .6 * now + rng.normal(0, 4); fut = rng.normal(0, 8); z = truth(now, lt, fut, old) + (off(k, y) if off else 0); g = abs(rng.normal()) + .01
                    R.append([y, 0, t, 1, 0, 0., 0., now * .09, 0., fut, 0., g if rng.random() < 1 / (1 + np.exp(-z)) else -g, fut + rng.normal(0, 20) if y <= 2021 else np.nan, lt, lt + rng.normal(0, .5), 2, 25., 1 if old else 2, 29. if old else 25., now])
        D[k] = R
    return D


r = Z.judge(cards(lambda a, b, f, o: .45 * Z.root(b) + .02 * f)); ok("the later lineup is the truth: both forms pass", r["plain"]["passes"] and r["full"]["passes"], [r["plain"]["rule"], r["was"]]); ok("the line comes back", abs(r["lines"]["plain"]["later"] - .45) < .04 and abs(r["lines"]["plain"]["fut"] - .02) < .01, r["lines"]); w = r["was"][Z.RULED]; ok("and J102's form shows the blind spot", w[0] - w[1] > 8, w)
r = Z.judge(cards(lambda a, b, f, o: .54 * a * .09 * 2 + .02 * f)); ok("this season's lineup is the truth: fails", not r["plain"]["passes"] and not r["plain"]["rule"]["1 low end above 0"], r["plain"]["rule"])
r = Z.judge(cards(lambda a, b, f, o: 0.)); ok("nothing says anything: fails, level", not r["plain"]["passes"] and abs(np.mean(r["plain"]["lead"])) < .3, r["plain"]["lead"])
r = Z.judge(cards(lambda a, b, f, o: .45 * Z.root(b) + .02 * f + (1.5 if o else 0))); ok("old backs who do better than their later lineup says: the blind spot's own point stops it", not r["plain"]["rule"][f"5 the blind spot within {Z.SPOT:g} and closer than J102's"], r["plain"]["spots"])
d = cards(lambda a, b, f, o: .45 * Z.root(b) + .02 * f)
for z in d["D"]: z[11] = -z[11]
r = Z.judge(d); ok("one league type the other way round is caught by its own point", not r["plain"]["rule"]["3 every league type"], r["plain"]["types"])
r = Z.judge(cards(lambda a, b, f, o: .45 * Z.root(b), off=lambda k, y: .9 if y % 2 else -.9)); ok("summers that swing widen the low end", r["plain"]["low"] < np.mean(r["plain"]["lead"]) - .2)

r = Z.judge(cards(lambda a, b, f, o: .3 * a * .09 + .3 * Z.root(b) + .02 * f), both=True); ok("part 2: both lineups are the truth: passes, both weights come back", r["both"]["passes"] and abs(r["lines"]["both"]["later"] - .3) < .05 and abs(r["lines"]["both"]["now"] - .3) < .08, [r["both"]["rule"], r["lines"]])
r = Z.judge(cards(lambda a, b, f, o: .54 * a * .09 * 2 + .02 * f), both=True); ok("part 2: only this season's lineup is the truth: the later one adds nothing, fails", not r["both"]["passes"] and abs(np.mean(r["both"]["lead"])) < .1, r["both"]["lead"])

# one league by hand: a team of one running-back spot; the reading is the sum of the best man in it
sl = np.array([0, 1, 0, 0, 0, 0], np.int32); pos = np.array([1, 1, 2, 2, 1, 2], np.int32); age = np.array([28., 23., 24., 22., 25., 25.]); E = dict(a=np.array([10., 40., 20., 5., 8., 1.]), b=np.array([10., 10., 30., 5., 8., 1.])); card = lambda x: dict(s=0, s0=0, c=dict(now=x))
F = dict(kinds=["rebuild", "contender", "retool"], teams=[dict(me=0, raw=[[1, [0], [1], 0, 0, 0], [2, [0], [4], 0, 0, 0]], cards=[[0, card(.9), card(-6.)], [1, card(0.), card(0.)]])]); q = Z.extras(F, [[0, 2], [1, 3], [4, 5]], [], np.array([9., 8., 7., 6., 5., 4.]), E, pos, age, sl)
ok("a row for each side that has a horizon, in calls.py's order", len(q) == 3 == len(C.rows(F, [[0, 2], [1, 3], [4, 5]], [], np.zeros(6), lambda t: (1., 1.), 2015, 0)), len(q))
ok("the later lineup: 10 to 40, up 300%, by the first form; level by the second", abs(q[0][0] - 300) < 1e-6 and abs(q[0][1]) < 1e-6 and abs(q[1][0] + 75) < 1e-6, q[:2]); ok("who went and who came, with their ages", q[0][2:6] == [1, 28., 1, 23.] and q[1][2:6] == [1, 23., 1, 28.], q[:2]); ok("this season's change is read back by each team's own weight", abs(q[0][6] - 10) < 1e-9 and abs(q[1][6] + 10) < 1e-9, q[:2])
# readings
rng = np.random.default_rng(2); yr = np.repeat(Z.YEARS, 60); N = len(yr); p = np.tile(np.arange(1, 61), 9).astype(float); import pandas as pd  # noqa: E402
d = pd.DataFrame(dict(v=9000 * np.exp(-p / 25), p=p, age=rng.uniform(21, 32, N), exp=rng.integers(0, 6, N), xp=rng.uniform(0, 15, N), n=p, yr=yr)); ps = np.array(["QB", "RB", "WR", "TE"] * (N // 4)); y0 = np.maximum(0, 80 * np.exp(-p / 20) + rng.normal(0, 5, N)); e0 = Z.reads(d, dict(long=y0), rng.normal(0, 3, N), np.ones(N), yr, ps); y1 = y0.copy(); y1[np.isin(yr, (2018, 2019, 2020, 2021, 2022))] *= 3; rng = np.random.default_rng(2); rng.uniform(21, 32, N); rng.integers(0, 6, N); rng.uniform(0, 15, N); rng.normal(0, 5, N)
e1 = Z.reads(d, dict(long=y1), rng.normal(0, 3, N), np.ones(N), yr, ps); at = yr == 2020; ok("a summer's own results and its neighbours' never reach its readings", all(np.allclose(e0[k][at], e1[k][at]) for k in e0) and not np.allclose(e0["plain"], e1["plain"]))
print(f"\n{n - bad} of {n} passed"); sys.exit(bool(bad))
