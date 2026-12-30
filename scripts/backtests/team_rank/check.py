"""J82's own check: made-up teams with known answers. No real result. python check.py"""
import contextlib, io, json, os, subprocess, sys, tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rank as X  # noqa: E402

bad = n = 0
def ok(name, c, d=""):
    global bad, n
    n += 1; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {name}" + ("" if c else f"  [{d}]"))


sl = np.array([1, 2, 2, 1, 1, 1], np.int32); rep = np.array([10., 5., 6., 4.]); P = lambda s: np.array(["QB RB WR TE".split().index(q) for q in s.split()], np.int32)
p = P("QB QB QB RB RB RB WR WR WR WR TE TE"); e = np.array([20., 18, 15, 14, 12, 9, 16, 13, 11, 8, 10, 3])
ok("the best lineup: a quarterback in the superflex, the best man left in the flex", X.lineup(p, e, sl) == 20 + 14 + 12 + 16 + 13 + 10 + 11 + 18, X.lineup(p, e, sl)); ok("... and part of the bench", X.lineup(p, e, sl, .5) == 114 + .5 * (15 + 9 + 8 + 3), X.lineup(p, e, sl, .5))
ok("order given doesn't matter", X.lineup(p[::-1], e[::-1], sl) == 114)
# real points: by the rate the lineup is set on, only men who played, an empty spot at replacement level
one = np.array([1, 0, 0, 0, 0, 0], np.int32); q = P("QB QB"); pts, pl = np.array([[30., 0, 5], [10., 22, 40]]), np.array([[1, 0, 1], [1, 1, 1]], np.uint8)
ok("each week the man with the better rate among those who played", X.scored(q, np.array([20., 15.]), pts, pl, one, rep) == 30 + 22 + 5, X.scored(q, np.array([20., 15.]), pts, pl, one, rep)); ok("nobody played: a replacement", X.scored(q, np.array([20., 15.]), pts, np.zeros((2, 3), np.uint8), one, rep) == 30); ok("a man under replacement level stays out", X.scored(q, np.array([9., 8.]), pts, pl, one, rep) == 30)
ok("in hindsight: the best scorer of each week", X.hindsight(q, pts, pl, one, rep) == 30 + 22 + 40, X.hindsight(q, pts, pl, one, rep))
# whose lineup the truth is: two ratings, neither favoured
a, b = np.array([20., 11., 10.4, 10., 9.8, 4.]), np.array([18., 2., 9., 16., 9.5, 3.]); u = X.one_scale(a, b)      # places: 1 1, 2 6, 3 4, 4 2, 5 3, 6 5
ok("two ratings as one: by the two places averaged, not by the one that spreads more", list(np.argsort(-u, kind="stable")) == [0, 3, 2, 1, 4, 5] and list(np.argsort(-(a + b), kind="stable")) == [0, 3, 2, 4, 1, 5] and not np.array_equal(np.argsort(-u), np.argsort(-a)) and not np.array_equal(np.argsort(-u), np.argsort(-b)), u)
ok("... at the size of the two, so a replacement's points still count, and the same whichever comes first", np.allclose(np.sort(u), np.sort((a + b) / 2)) and np.array_equal(X.one_scale(b, a), u))
g = np.random.default_rng(1); x_ = g.permutation(np.arange(1., 201)); wide, tight = x_, 100 + (g.permutation(np.arange(1., 201)) - 100) / 10; r_ = X.one_scale(wide, tight); ok("... a rating that spreads ten times as much has no more say", abs(X.rho(r_, wide) - X.rho(r_, tight)) < .02 and X.rho(wide + tight, wide) > .98, (X.rho(r_, wide), X.rho(r_, tight)))
W17 = np.zeros((2, 18)); W17[0] = np.arange(1, 19); ok("after Week 8: Weeks 9 to 17 count, not 8, not 18", X.rest(P("QB QB"), [0, 1], np.array([9., 1.]), W17, np.ones((2, 18), np.uint8), 8, one, np.zeros(4)) == (sum(range(9, 18)), sum(range(9, 18))), X.rest(P("QB QB"), [0, 1], np.array([9., 1.]), W17, np.ones((2, 18), np.uint8), 8, one, np.zeros(4)))
class Asked:
    def points(self, men, y): return (men, y)
ok("dynasty is three seasons: that one and the next two, the roster as it was", X.three(Asked(), np.array([7, 8, 9]), P("QB RB WR"), [2, 0], 2020) == [([(9, 2), (7, 0)], y) for y in (2020, 2021, 2022)], X.three(Asked(), np.array([7, 8, 9]), P("QB RB WR"), [2, 0], 2020))
# the page's aging
A = X._A; a = X.keep(P("RB WR QB"), np.array([25.4, 40., np.nan]), np.array([100., 100., 100.])); ok("the timeline: this season as it is, then his age's curve, then a year older; past the table its last figure; no age, no change", a[0].tolist() == [100, 100, 100] and np.allclose(a[1], [100 * A["RB"][4], 100 * A["WR"][-1], 100]) and np.allclose(a[2], [100 * A["RB"][4] * A["RB"][5], 100 * A["WR"][-1] ** 2, 100]), a)
# the forms on a league of three
L = dict(teams=[[0, 1, 2], [3, 4, 5], [6, 7, 8]], pos=P("QB RB RB QB RB RB QB RB RB"), age=np.array([25.] * 3 + [22.] * 3 + [30.] * 3), sl=np.array([1, 1, 0, 0, 0, 0], np.int32)); val = np.array([[50, 50], [40, 40], [39, 39], [70, 20], [50, 10], [1, 1], [10, 80], [10, 70], [9, 60]], float); d = X.dynasty(L, val)
ok("total, starters, starters and half the bench", d["total"] == [129, 121, 29] and d["start"] == [90, 120, 20] and d["half"] == [109.5, 120.5, 24.5], d); w = lambda v, t: np.mean([X.lineup(L["pos"][t], x, L["sl"]) for x in X.keep(L["pos"][t], L["age"][t], v)]); ok("the timeline reads this season's values, aged", np.allclose(d["years"], [w(val[t, 1], np.array(t)) for t in L["teams"]]) and np.argmax(d["years"]) == 2, d["years"])
ok("the mix is half and half, each on its own scale", np.allclose(d["mix"], X.z(d["start"]) + X.z(d["years"])) and abs(np.mean(d["mix"])) < 1e-9)
F = np.zeros((9, 3)); F[:, 0] = [20, 10, 9, 18, 12, 1, 5, 5, 5]; F[:, 1] = [1, .5, 1, 1, 1, 1, 1, 1, 1]; F[:, 2] = [1, 2, 3, 30, 20, 10, 4, 5, 6]; plays = np.ones((9, 17), bool); plays[3, 9] = False; r = X.ros(L, F, plays, 8)
ok("rest of the season: points a game times the chance to play, each week's own best lineup, none on a bye, Weeks 9 to 17", np.allclose(r["model"], [9 * (20 + 9), 9 * 12 + 8 * 18, 9 * 10]) and np.allclose(r["bench"], [9 * (29 + .25 * 5), 9 * 12 + 8 * 18 + 9 * .25, 9 * (10 + 1.25)]), (r["model"], r["bench"])); ok("... and points a game so far", r["sofar"] == [4, 50, 10], r["sofar"])
plays[3, 7] = False; ok("a week already played doesn't count", np.allclose(X.ros(L, F, plays, 8)["model"], r["model"]))
ok("rank match", abs(X.rho([1, 2, 3, 4], [1, 2, 3, 400]) - 1) < 1e-12 and X.rho([1, 2, 3, 4], [10, 20, 30, 40]) == 1 and X.rho([1, 2, 3], [3, 2, 1]) == -1 and X.rho([5, 5, 5], [1, 2, 3]) == 0)
# the looks. 12 teams a league; each form is the truth plus its own noise
def world(noise, seed=0, tilt=None, level={}):
    g = np.random.default_rng(seed); R = []
    for part, yrs, forms in (("dyn", X.YEARS, X.DYN), ("ros", X.ROS, X.ROSN)):
        for k in X.KINDS:
            for y in yrs:
                for s in range(3):
                    for c in ((0,) if part == "dyn" else X.CUTS): t = g.normal(0, 1, 12); f = {a: t + g.normal(0, noise.get(a, 1.), 12) for a in forms}; f = tilt(part, k, y, f, t, g) if tilt else f; R += [dict(world=w_, k=k, y=y, s=s, part=part, c=c, f={a: level.get(a, 1) * v for a, v in f.items()} if w_ == "level" else f, real=t, other=t) for w_ in X.WORLDS]
    return R
o = X.judge(world({})); ok("all forms alike: nothing passes, the page keeps the total and points so far", not any(v["passes"] for v in o.values()) and X.shown(o) == dict(dyn="total", ros="sofar"), o)
o = X.judge(world(dict(start=.3, mix=.6, model=.4, bench=.4))); ok("two better ones: the one with more is shown; the bench adds nothing", o[("dyn", "start")]["passes"] and o[("dyn", "mix")]["passes"] and not o[("dyn", "half")]["passes"] and X.shown(o) == dict(dyn="start", ros="model"), o)
o = X.judge(world(dict(model=.8, bench=.1))); ok("the bench beats the model, the model beats points so far: the bench", X.shown(o)["ros"] == "bench", o); o = X.judge(world(dict(sofar=.3, model=1., bench=.2))); ok("the bench can't come in by itself when the model doesn't beat points so far", o[("ros", "bench")]["passes"] and X.shown(o)["ros"] == "sofar", o)
o = X.judge(world(dict(start=.3), tilt=lambda part, k, y, f, t, g: {**f, "start": -t} if k == "C" else f)); ok("a league type it loses in: fails on that", "every 12-team type" in o[("dyn", "start")]["fails"]); o = X.judge(world(dict(start=.3), tilt=lambda part, k, y, f, t, g: {**f, "start": -t} if k == "B" else f)); ok("24 teams don't decide", o[("dyn", "start")]["passes"], o[("dyn", "start")])
o = X.judge(world(dict(start=.6, mix=.3))); ok("of two that pass, the one that leads by more, not the first in the list", o[("dyn", "start")]["passes"] and o[("dyn", "mix")]["passes"] and X.shown(o)["dyn"] == "mix", o)
o = X.judge(world(dict(start=.3), level=dict(start=-1))); ok("worse where teams are even: fails on that alone", o[("dyn", "start")]["fails"] == ["not worse where teams are even"] and X.shown(o)["dyn"] == "total", o[("dyn", "start")]); o = X.judge(world(dict(model=.3), level=dict(model=-1))); ok("... the rest of the season too", o[("ros", "model")]["fails"] == ["not worse where teams are even"], o[("ros", "model")])
o1 = X.judge(world({}, tilt=lambda part, k, y, f, t, g: {**f, "start": t} if part == "dyn" and y in X.APART else f)); ok("the summers that share no season are printed", o1[("dyn", "start")]["apart"] > .2 > o1[("dyn", "start")]["mean"] and o1[("ros", "model")]["apart"] is None, o1[("dyn", "start")])
o = X.judge(world(dict(model=.3), tilt=lambda part, k, y, f, t, g: {**f, "model": -t} if y in (2016, 2019, 2020) else f)); ok("six seasons of nine aren't enough", "better in 7 of 9" in o[("ros", "model")]["fails"], o[("ros", "model")])
one_ = dict.fromkeys("ABCD", 1.); v = X.verdict(np.array([1., 1, 1, 1, 1, 1, 1, 7, -1]), one_, 4); ok("four looks share the 5%: a lead that clears 95% and not 98.75% fails", v["fails"] == ["low end above 0"] and abs(X.verdict(np.arange(9.), one_, 4)["lo"] - (4 - 2.7515 * np.arange(9.).std(ddof=1) / 3)) < .001, v); ok("... two looks: 97.5%", abs(X.verdict(np.arange(5.), one_, 2)["lo"] - (2 - 2.7764 * np.arange(5.).std(ddof=1) / 5 ** .5)) < .001)
ok("seven of nine, four of five", X.verdict(np.r_[np.full(6, 5.), -.1, -.1, -.1], one_, 4)["fails"] == ["better in 7 of 9"] and X.verdict(np.r_[np.full(4, 5.), 4.9], one_, 2)["passes"])
v, w2 = X.verdict(np.r_[np.full(8, 1.), 3.], one_, 4), X.verdict(np.r_[np.full(8, 1.), 3.], one_, 4, 2.); ok("a range twice as wide is twice as wide", abs(w2["bar"] - 2 * v["bar"]) < 1e-12 and v["passes"] and w2["fails"] == ["low end above 0"], (v, w2)); o = X.judge(world(dict(start=.3))); T = X.table(world(dict(start=.3)), "dyn"); x_ = np.mean([T["start"][k] - T["total"][k] for k in X.RULE], 0); ok("... and dynasty's looks use it, the rest of the season's don't", abs(o[("dyn", "start")]["bar"] - X.verdict(x_, one_, 4, 2.)["bar"]) < 1e-12 and X.WIDER == dict(dyn=2., ros=1.))
def luck(share, wider, n=20000):
    """how often luck passes: nine summers of no real lead, each made of three seasons its neighbours share; share: how much of a summer's luck is the seasons'"""
    g = np.random.default_rng(4); a = g.normal(size=(n, 11)); x = share ** .5 * (a[:, :9] + a[:, 1:10] + a[:, 2:]) / 3 ** .5 + (1 - share) ** .5 * g.normal(size=(n, 9)); return np.mean([X.verdict(q, one_, 4, wider)["passes"] for q in x])
u = [luck(1., 1.), luck(1., 2.), luck(.5, 2.), luck(0., 2.)]; ok(f"nine summers that share seasons: luck would pass {100 * u[0]:.1f}% of the time, with the range twice as wide {100 * u[1]:.1f}% at worst (half shared {100 * u[2]:.1f}%, none {100 * u[3]:.1f}%); 1.25% is the aim a look", u[0] > .05 and max(u[1:]) < .02, u)
R = world({}); D = X.deal(R, 1); ok("the trial deals a league's results among its own teams, the forms left alone", all(sorted(a["real"]) == sorted(b["real"]) and a["f"] is b["f"] for a, b in zip(R, D)) and np.mean([(a["real"] != b["real"]).any() for a, b in zip(R, D)]) > .999)
with contextlib.redirect_stdout(io.StringIO()): _, w_ = X.report(world(dict(start=.3, model=.3)))
t_ = "\n".join(X.out_); ok("the printout: three reads of the first team, and what the page will rank by", "ended in the top 3 of 12" in t_ and "rest of the season, model" in t_ and "dynasty, start" in t_ and w_ == dict(dyn="start", ros="model"), t_[-300:])
X.out_.clear()
with contextlib.redirect_stdout(io.StringIO()): X.report([{**r, "f": {a: r["real"] for a in r["f"]}} for r in world({})])
ok("a form that is the truth: first is first, its top four are the top four", "top 3 of 12 100% of the time" in X.out_[1] + X.out_[2] and "of its top 4, 100% ended there" in X.out_[2], X.out_[:3])
flip = lambda R, w_: [dict(r, f={a: -v for a, v in r["f"].items()}) if r["world"] == w_ else r for r in R]; o1 = X.judge(world(dict(start=.3))); ok("the mild and the very uneven leagues are printed and decide nothing", all(X.judge(flip(world(dict(start=.3)), w_)) == o1 for w_ in ("mild", "wide")))
# the plan's own numbers, so none of them can move without the plan
ok("the numbers are the plan's", (X.KINDS, X.RULE, X.SEEDS, X.CUTS, X.END, X.LONG) == ("ABCD", "ACD", 30, (4, 6, 8, 10, 12, 14), 17, 3) and X.YEARS == X.ROS == tuple(range(2015, 2024)) and X.APART == (2015, 2018, 2021) and all(b - a >= X.LONG for a, b in zip(X.APART, X.APART[1:])) and X.BENCH == dict(ros=.25, dyn=.5) and X.WORLDS == dict(uneven=.35, level=0., mild=.2, wide=.5) and X.WIDER == dict(dyn=2., ros=1.) and X.LOOKS == dict(dyn=[("start", "total"), ("half", "total"), ("years", "total"), ("mix", "total")], ros=[("model", "sofar"), ("bench", "model")]))
R = world(dict(start=.6, model=.6)); o = X.judge(R); T = {q: X.table(R, q) for q in ("dyn", "ros")}; d_ = lambda q, a, b: np.mean([T[q][a][k] - T[q][b][k] for k in "ACD"], 0); from scipy.stats import t as t9  # noqa: E402
for q, a, b, k, wide in (("dyn", "start", "total", 4, 2.), ("ros", "model", "sofar", 2, 1.)): x_ = d_(q, a, b); ok(f"{q}: the average of the three types' summers, its 5% shared by {k} looks, the range {wide:g} times as wide", abs(o[(q, a)]["mean"] - x_.mean()) < 1e-12 and abs(o[(q, a)]["bar"] - wide * t9.ppf(1 - .05 / k, 8) * x_.std(ddof=1) / 3) < 1e-9, o[(q, a)])
v = X.verdict(np.r_[np.full(8, 1.), 10.], one_, 4); ok("the lead is the average summer's, not the middle one's", v["mean"] == 2.)
o = X.judge(world(dict(start=.3), tilt=lambda part, k, y, f, t, g: {**f, "start": -t} if k == "D" else f)); ok("each of the three types decides", "every 12-team type" in o[("dyn", "start")]["fails"])
# leagues with strong and weak teams
import pandas as pd  # noqa: E402
g = np.random.default_rng(3); m = pd.DataFrame(dict(pos=g.permutation(["QB"] * 40 + ["RB"] * 100 + ["WR"] * 120 + ["TE"] * 50), age=g.uniform(21, 33, 310), p2=np.arange(1, 311.))); l = X.J.LG["A"]; V = 10000 * np.exp(-m.p2.values / 90); t = X.uneven(m, l, "p2", 1, .35)
ok("uneven leagues: 12 full rosters, nobody twice, every starting spot covered", len(t) == 12 and len({i for q in t for i in q}) == 12 * len(t[0]) and all(sum(m.pos.values[q] == p_) >= l[p_] for q in t for p_ in X.J.POS))
sd = {w_: np.mean([(lambda v: v.std() / v.mean())(np.array([V[q].sum() for q in X.uneven(m, l, "p2", i, gap)])) for i in range(20)]) for w_, gap in X.WORLDS.items()}; ok("the four kinds: even teams, then more and more uneven; the one that decides starts from 0.35", X.WORLDS["uneven"] == .35 and X.WORLDS["level"] == 0 and sd["level"] < sd["mild"] < sd["uneven"] < sd["wide"] and sd["level"] < sd["uneven"] / 2 and .1 < sd["uneven"] < .3, sd)
ok("the same seed, the same league", X.uneven(m, l, "p2", 1, .35) == t and X.uneven(m, l, "p2", 2, .35) != t)
# the predictions: each season from fits on earlier ones, nothing past 2023
import pred as Pr  # noqa: E402
class Spy:      # pred.py's step 1 with a model that only notes what it is given
    CUTOFFS, MEAN_GAMES = Pr.M.CUTOFFS, 2; loaded = trained = None
    def load(self, raw, seasons): self.loaded = list(seasons); return pd.DataFrame(dict(season=2015, team=["LV", "LAC", "LA", "KC"])), pd.DataFrame(dict(season=2015, week=1, team=["OAK", "SD", "STL", "KC"], opp=["SD", "OAK", "KC", "STL"]))
    def cutoff_frame(self, df, tg, s, k): self.names = sorted(set(tg.team)), sorted(set(tg.opp)); return pd.DataFrame(dict(season=[s, s], games=[1, 2], k=k))
    def fit_models(self, train): self.trained = sorted(set(train.season)); return None
    def predict(self, models, f): return f
real_M = Pr.M; w = []
for S in range(2013, 2024):
    Pr.M = Spy()
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()): Pr.main("", t, S); q = pd.read_pickle(f"{t}/step1_{S}.pkl")
    w.append(Pr.M.loaded == list(range(2010, S + 1)) and Pr.M.trained == list(range(2011, S)) and set(q.season) == {S} and list(q.k0) == Pr.M.CUTOFFS and (q.games == 2).all() and Pr.M.names == (["KC", "LA", "LAC", "LV"],) * 2)
ok("pred.py: every season from 2011 to the one before trains, 2010 only as 2011's last season, he is asked about his own season, and the schedule goes by today's names", all(w), w); no = []
for S in (2012, 2024):
    try: Pr.main("", "", S); no.append(False)
    except AssertionError: no.append(True)
class Lost(Spy):
    def load(self, raw, seasons): a, b = super().load(raw, seasons); return a, b[b.team != "SD"]
Pr.M = Lost()
try: Pr.main("", "", 2015); lost = ""
except AssertionError as e_: lost = str(e_)
ok("... a team with stat lines and no games stops it", "LAC" in lost, lost)
Pr.M = real_M; ok("... nothing before 2013 (two seasons to learn from), nothing after 2023", all(no))
# the whole assembly, one summer and one league on made-up files, against a plain count by hand
def by_hand(men, e, slots):
    """the best lineup's men by e, the page's filling"""
    left, take = dict(zip(("QB", "RB", "WR", "TE", "fx", "sf"), slots)), []
    for i in sorted(men, key=lambda i: -e[i]):
        for s_ in (POS_[i], "fx" if POS_[i] != "QB" else None, "sf"):
            if s_ and left[s_]: left[s_] -= 1; take.append(i); break
    return take
with tempfile.TemporaryDirectory() as t:
    g = np.random.default_rng(8); N_ = 300; POS_ = g.permutation(["QB"] * 38 + ["RB"] * 96 + ["WR"] * 116 + ["TE"] * 50); AGE = np.round(g.uniform(21.2, 33.4, N_), 3); IDS = np.array([f"00-{i:07d}" for i in range(N_)]); TM = np.array([{4: "LV"}.get(i % 6, f"T{i % 6}") for i in range(N_)]); Y = 2015; mix = g.permutation(N_)
    [os.makedirs(f"{t}/{q}") for q in ("lab/leagues", "lab/finds")]; D_ = pd.DataFrame(dict(yr=Y, id=IDS, name="x", pos=POS_, age=AGE, p2t=g.permutation(N_) + 1.))[["yr", "id", "name", "pos", "age", "p2t"]]; shift = pd.DataFrame(dict(yr=2014, id=["x"] * 7, name="x", pos="QB", age=30., p2t=1.)); pd.concat([shift, D_], ignore_index=True).to_csv(f"{t}/lab/prices.csv")
    V_ = {int(i): [int(1000 + 9 * i), int(900 + 7 * ((i * 37) % N_))] for i in range(N_) if i % 9}; V_[4] = [4000, None]; json.dump(dict(yr=Y, row={str(9000000 + n): int(7 + i) for n, i in enumerate(mix)}), open(f"{t}/lab/leagues/A_{Y}_0.json", "w")); json.dump(dict(val={str(n): V_[int(i)] for n, i in enumerate(mix) if int(i) in V_}), open(f"{t}/lab/finds/A_{Y}_0.json", "w"))
    pd.DataFrame([dict(season=Y, game_type=k_, week=w_, home_team={4: "OAK"}.get(h_, f"T{h_}"), away_team=f"T{a_}") for k_, w_, h_, a_ in [("REG", w_, *q) for w_ in range(1, 18) for q in ((0, 1), (2, 3), (4, 5)) if not (w_ == 9 and q == (0, 1) or w_ == 12 and q == (2, 3))] + [("POST", 12, 2, 3)]]).to_csv(f"{t}/games.csv")
    # the fifth team moved: OAK on the schedule, LV on the stat lines
    # one bye just after a cutoff (9) and one on a cutoff (12), so a bye read a week early or late shows; and a playoff game in that week, which isn't a game
    st = "pass_att pass_yd pass_td pass_int carries rush_yd rush_td targets rec rec_yd rec_td fum_lost two_pt".split(); rows = []; have = [i for i in range(N_) if i % 11]
    for c in X.CUTS:
        for i in have: z = {f"{p_}_{q}": float(g.uniform(0, dict(pass_yd=250, rush_yd=60, rec_yd=70).get(q, 2))) for p_ in ("g", "std") for q in st}; rows.append(dict(pid=IDS[i], season=Y, k0=c, position=POS_[i], team=TM[i], av=float(g.uniform(.1, 1)), k_=float(g.uniform(.8, 1.2)), **z))
    PR = pd.DataFrame(rows); PR.to_pickle(f"{t}/ros.pkl"); wk = {(IDS[i], y): (np.round(g.gamma(2, 6, 18), 1), (g.random(18) < .8).astype(np.uint8)) for i in range(N_) for y in (Y, Y + 1, Y + 2) if i % 7}; wk = {k_: (a * b, b) for k_, (a, b) in wk.items()}
    class W_:
        m, sl, rep = wk, np.array([1, 2, 3, 1, 3, 1], np.int32), {Y: np.array([12., 6., 7., 5.])}
        def __init__(self, S, l): assert l is X.J.LG["A"]
        def points(self, men, y): return sum(wk[(i, y)][0].sum() * (1 + p_) for i, p_ in men if (i, y) in wk)
    old = X.J.Seasons, X.G.Weekly, X.YEARS, X.ROS, X.SEEDS; X.J.Seasons, X.G.Weekly, X.YEARS, X.ROS, X.SEEDS = (lambda raw: None), W_, (Y,), (Y,), 1
    try:
        R = X.one((f"{t}/lab", t, t, "A")); m_ = D_.iloc[mix].reset_index(drop=True); T_ = {w_: X.uneven(m_, X.J.LG["A"], "p2t", 8300 + 1000 * Y, h_) for w_, h_ in X.WORLDS.items()}
        ok("the assembly: four kinds of league, one dynasty row and six cutoffs each", [(r_["world"], r_["part"], r_["c"]) for r_ in R] == [(w_, q, c) for w_ in X.WORLDS for q, c in [("dyn", 0)] + [("ros", c) for c in X.CUTS]] and all(len(r_["real"]) == 12 for r_ in R)); w = {q: [] for q in ("dyn", "dreal", "later", "sofar", "model", "bench", "real", "best")}; sl_ = W_.sl.tolist(); l_ = X.J.LG["A"]; near = lambda a, b: abs(a - b) < 1e-6 * max(1, abs(b))
        line = lambda z, p_: z[f"{p_}_rec"] * (l_["rec"] + l_["tep"] * (z["position"] == "TE")) + .04 * z[f"{p_}_pass_yd"] + 6 * z[f"{p_}_pass_td"] - 2 * z[f"{p_}_pass_int"] + .1 * z[f"{p_}_rush_yd"] + .1 * z[f"{p_}_rec_yd"] + 6 * z[f"{p_}_rush_td"] + 6 * z[f"{p_}_rec_td"] - 2 * z[f"{p_}_fum_lost"] + 2 * z[f"{p_}_two_pt"]; PP = {(z["k0"], z["pid"]): z for z in rows}; num = {x_: i for i, x_ in enumerate(IDS)}; V0 = {i: V_.get(i, [0, 0])[0] or 0 for i in range(N_)}
        for r_ in R:
            for n_, tm in enumerate(T_[r_["world"]]):
                men = [int(mix[i]) for i in tm]
                if r_["part"] == "dyn":
                    s_ = by_hand(men, V0, sl_); v1 = {i: V_.get(i, [0, 0])[1] or 0 for i in men}; ag = [v1]; [ag.append({i: ag[-1][i] * float(X.curve([["QB", "RB", "WR", "TE"].index(POS_[i])], [round(AGE[i], 1) + a_])[0]) for i in men}) for a_ in (0, 1)]; yr_ = np.mean([sum(q[i] for i in by_hand(men, q, sl_)) for q in ag])
                    w["dyn"].append(near(r_["f"]["total"][n_], sum(V0[i] for i in men)) and near(r_["f"]["start"][n_], sum(V0[i] for i in s_)) and near(r_["f"]["half"][n_], (sum(V0[i] for i in men) + sum(V0[i] for i in s_)) / 2) and near(r_["f"]["years"][n_], yr_))
                    each = [sum(wk[(IDS[i], y)][0].sum() * (1 + ["QB", "RB", "WR", "TE"].index(POS_[i])) for i in men if (IDS[i], y) in wk) for y in (Y, Y + 1, Y + 2)]; w["dreal"].append(near(r_["real"][n_], sum(each))); w["later"].append(near(r_["other"][n_], sum(each[1:]))); continue
                c = r_["c"]; z = {i: PP.get((c, IDS[i])) for i in range(N_)}; ra, so, av = ({i: (f_(q) if q else 0.) for i, q in z.items()} for f_ in (lambda q: line(q, "g") * q["k_"], lambda q: line(q, "std"), lambda q: q["av"])); off = {9: {"T0", "T1"}, 12: {"T2", "T3"}}; mo = be = 0
                for w_ in range(c + 1, 18): e_ = {i: (0 if TM[i] in off.get(w_, ()) else ra[i] * av[i]) for i in men}; s_ = by_hand(men, e_, sl_); a_ = sum(e_[i] for i in s_); mo += a_; be += a_ + .25 * (sum(e_.values()) - a_)
                w["sofar"].append(near(r_["f"]["sofar"][n_], sum(so[i] for i in by_hand(men, so, sl_)))); w["model"].append(near(r_["f"]["model"][n_], mo)); w["bench"].append(near(r_["f"]["bench"][n_], be)); by_ = X.one_scale([ra[int(i)] for i in mix], [so[int(i)] for i in mix]); by_ = {int(i): by_[q] for q, i in enumerate(mix)}; tot = top = 0; rp = dict(QB=12., RB=6., WR=7., TE=5.); open_ = [12., 6., 7., 5., 7., 12.]
                for w_ in range(c, 17):
                    here = [i for i in men if (IDS[i], Y) in wk and wk[(IDS[i], Y)][1][w_]]
                    for e_, k_ in ((by_, "tot"), ({i: wk[(IDS[i], Y)][0][w_] for i in here}, "top")):
                        left, s_ = list(sl_), 0
                        for i in sorted(here, key=lambda i: -e_[i]):
                            p_ = ["QB", "RB", "WR", "TE"].index(POS_[i]); sp = next((q for q in ((p_, 4, 5) if p_ else (0, 5)) if left[q] and e_[i] > open_[q]), None)
                            if sp is not None: left[sp] -= 1; s_ += wk[(IDS[i], Y)][0][w_]
                        s_ += sum(a_ * b_ for a_, b_ in zip(left, open_)); tot, top = (tot + s_, top) if k_ == "tot" else (tot, top + s_)
                w["real"].append(near(r_["real"][n_], tot)); w["best"].append(near(r_["other"][n_], top))
        for q, tx in dict(dyn="the dynasty forms, from the page's two values the right way round, his age and the curves", dreal="three seasons of real points", later="... and the next two alone", sofar="points a game so far, in the league's own scoring", model="the model: its line, on its points scale, times the chance to play, byes out, the weeks after the cutoff", bench="... and a quarter of the bench", real="real points after the cutoff, lineups by the two ratings together, an empty spot at replacement level", best="... and in hindsight").items(): ok(f"by hand: {tx} ({len(w[q])} teams)", len(w[q]) in (48, 288) and all(w[q]), f"{sum(w[q])} of {len(w[q])}")
        PR.assign(season=2024).to_pickle(f"{t}/ros.pkl"); no = ""
        try: X.one((f"{t}/lab", t, t, "A"))
        except AssertionError as e_: no = str(e_)
        ok("a prediction for 2024 stops the run", "2024" in no, no)
    finally: X.J.Seasons, X.G.Weekly, X.YEARS, X.ROS, X.SEEDS = old
with tempfile.TemporaryDirectory() as t:      # the real run is refused before a commit and over its own answer (a scratch repository; no data to read)
    g_ = lambda *q: subprocess.run(["git", "-C", t, "-c", "user.name=x", "-c", "user.email=x@users.noreply.github.com", *q], capture_output=True, text=True); h = f"{t}/scripts/backtests/team_rank"; T = f"{t}/scripts/backtests/trade_outlook"; os.makedirs(h); os.makedirs(f"{t}/data"); R0 = os.path.join(HERE, "..", "..", ".."); subprocess.run(["cp", "-R", os.path.join(HERE, "..", "trade_outlook"), T]); subprocess.run(["cp", "-R", os.path.join(HERE, "..", "draft_list"), f"{t}/scripts/backtests/draft_list"]); subprocess.run(["cp", f"{R0}/data/age-curves.json", f"{t}/data/"]); subprocess.run(["cp", f"{R0}/scripts/backtests/stamp.py", f"{t}/scripts/backtests/"]); [subprocess.run(["cp", os.path.join(HERE, f), h]) for f in ("rank.py", "pred.py")]; os.makedirs(f"{t}/scripts/proj"); subprocess.run(["cp", f"{R0}/scripts/proj/ros_model.py", f"{t}/scripts/proj/"]); open(f"{h}/PLAN.md", "w").write("x"); go = lambda *q: subprocess.run([sys.executable, f"{h}/rank.py", t, t, t, *(q or ("--real",))], capture_output=True, text=True).stderr; z0 = go(); g_("init")
    a = go(); g_("add", "."); g_("commit", "-m", "x", "--no-gpg-sign"); b = go(); os.makedirs(f"{h}/out"); open(f"{h}/out/rank.txt", "w").write("x"); c = go(); ok("the real run: not outside a repository, not before the commit, not twice", "commit the plan" in z0 and "commit the plan" in a and "commit the plan" not in b and "ros.pkl isn't" in b and "made once" in c, (z0[-200:], a[-200:], b[-200:], c[-200:])); os.remove(f"{h}/out/rank.txt")
    def said_(*q):
        """what rank.py answers those words with, in this process"""
        was = sys.argv; sys.argv = ["rank.py", t, t, t, *q]
        try: X.main(); return "it ran"
        except SystemExit as e: return str(e)
        except Exception as e: return f"it went on: {e!r}"
        finally: sys.argv = was
    HOME_, X.HERE = X.HERE, h; w = [("TRADE_LAB" in said_(*q), q) for q in ((), ("--shuffle", "0"), ("--shuffle",), ("--shuffle", "x"), ("--Real",), ("--real", "1"), ("real",), ("0",))]; ok("only --real is the real run: no word, --shuffle 0 or a slip stops it", all(q for q, _ in w), w); w = []
    for f in X.FILES: q = os.path.join(h, f); was = open(q).read(); open(q, "a").write("\n"); w.append(("commit the plan" in said_("--real"), f)); open(q, "w").write(was)
    ok(f"each of the {len(X.FILES)} files it is made of has to be as committed", all(q for q, _ in w) and "commit the plan" not in said_("--real"), w); open(f"{t}/.gitignore", "w").write("pred.py\n"); g_("rm", "--cached", f"{h}/pred.py"); g_("add", ".gitignore"); g_("commit", "-m", "y", "--no-gpg-sign"); ok("... and known to git", "commit the plan" in said_("--real")); os.remove(f"{t}/.gitignore"); g_("add", "."); g_("commit", "-m", "z", "--no-gpg-sign"); X.HERE = HOME_
    here = os.path.realpath(R0); used = {os.path.realpath(q.__file__) for q in [*sys.modules.values(), X.J] if getattr(q, "__file__", None)}; used = {q for q in used if q.startswith(here + os.sep) and not q.endswith("check.py")}; ok("every file of this repository the run loads is on that list", len(used) >= 8 and used <= {os.path.realpath(os.path.join(HERE, f)) for f in X.FILES}, used - {os.path.realpath(os.path.join(HERE, f)) for f in X.FILES})
    # the predictions have to be this code's own
    open(f"{t}/ros.pkl", "w").write("made up"); no = X.made_by(t); json.dump(dict(pred=X.sha(f"{h}/pred.py"), model=X.sha(f"{t}/scripts/proj/ros_model.py"), ros=X.sha(f"{t}/ros.pkl")), open(f"{t}/ros.json", "w")); yes = X.made_by(t); open(f"{t}/ros.pkl", "w").write("another"); late = X.made_by(t)
    ok("predictions without a stamp, or changed since, are refused; this code's own are taken", "pred, model, ros" in no and yes == "" and "(ros)" in late, (no, yes, late)); a = go(); ok("... by the real run itself", "run pred.py again" in a and "Traceback" not in a, a[-200:])
if len(sys.argv) > 1:      # the folder with pred.py's files
    import pandas as pd
    o = pd.read_pickle(f"{sys.argv[1]}/ros.pkl"); s1 = pd.concat([pd.read_pickle(f"{sys.argv[1]}/step1_{y}.pkl") for y in X.ROS]); z_ = o.merge(s1[["pid", "season", "k0", "p_avail"]], on=["pid", "season", "k0"])
    ok(f"the predictions on hand are this code's ({len(o):,} rows, {o.season.min()}-{o.season.max()})", X.made_by(sys.argv[1]) == "", X.made_by(sys.argv[1])); ok("... with the second step in: chances to play corrected from earlier seasons, points on their own line", len(z_) == len(o) and (z_.av - z_.p_avail).abs().mean() > .005 and (o.k_ != 1).all(), ((z_.av - z_.p_avail).abs().mean(), (o.k_ == 1).mean()))
    tm = o.groupby(["season", "k0"]).team.nunique(); ok("... with 32 teams after every cutoff of every season, the ones that have moved since too", set(tm) == {32} and len(tm) == len(X.ROS) * len(X.CUTS), tm[tm != 32].to_dict())
    if len(sys.argv) > 2: on_ = X.games(sys.argv[2]); left = {(y, t_): sum((y, t_, w_) in on_ for w_ in range(1, 18)) for y, t_ in set(zip(o.season, o.team))}; ok("... and 15 or 16 games of each on the schedule through Week 17", len(left) == 32 * len(X.ROS) and set(left.values()) <= {15, 16}, sorted(k_ for k_, v_ in left.items() if v_ not in (15, 16))[:6])
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
