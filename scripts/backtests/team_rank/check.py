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
ok("rank match", X.rho([1, 2, 3, 4], [10, 20, 30, 40]) == 1 and X.rho([1, 2, 3], [3, 2, 1]) == -1 and X.rho([5, 5, 5], [1, 2, 3]) == 0)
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
o = X.judge(world(dict(model=.3), tilt=lambda part, k, y, f, t, g: {**f, "model": -t} if y in (2019, 2020) else f)); ok("three seasons of five aren't enough", "better in 4 of 5" in o[("ros", "model")]["fails"], o[("ros", "model")])
one_ = dict.fromkeys("ABCD", 1.); v = X.verdict(np.array([1., 1, 1, 1, 1, 1, 1, 7, -1]), one_, 4); ok("four looks share the 5%: a lead that clears 95% and not 98.75% fails", v["fails"] == ["low end above 0"] and abs(X.verdict(np.arange(9.), one_, 4)["lo"] - (4 - 2.7515 * np.arange(9.).std(ddof=1) / 3)) < .001, v); ok("... two looks: 97.5%", abs(X.verdict(np.arange(5.), one_, 2)["lo"] - (2 - 2.7764 * np.arange(5.).std(ddof=1) / 5 ** .5)) < .001)
ok("seven of nine, four of five", X.verdict(np.r_[np.full(6, 5.), -.1, -.1, -.1], one_, 4)["fails"] == ["better in 7 of 9"] and X.verdict(np.r_[np.full(4, 5.), 4.9], one_, 2)["passes"])
v, w2 = X.verdict(np.r_[np.full(8, 1.), 3.], one_, 4), X.verdict(np.r_[np.full(8, 1.), 3.], one_, 4, 2.); ok("a range twice as wide is twice as wide", abs(w2["bar"] - 2 * v["bar"]) < 1e-12 and v["passes"] and w2["fails"] == ["low end above 0"], (v, w2)); o = X.judge(world(dict(start=.3))); T = X.table(world(dict(start=.3)), "dyn"); x_ = np.mean([T["start"][k] - T["total"][k] for k in X.RULE], 0); ok("... and dynasty's looks use it, the rest of the season's don't", abs(o[("dyn", "start")]["bar"] - X.verdict(x_, one_, 4, 2.)["bar"]) < 1e-12 and X.WIDER == dict(dyn=2., ros=1.))
def luck(share, wider, n=20000):
    """how often luck passes: nine summers of no real lead, each made of three seasons its neighbours share; share: how much of a summer's luck is the seasons'"""
    g = np.random.default_rng(4); a = g.normal(size=(n, 11)); x = share ** .5 * (a[:, :9] + a[:, 1:10] + a[:, 2:]) / 3 ** .5 + (1 - share) ** .5 * g.normal(size=(n, 9)); return np.mean([X.verdict(q, one_, 4, wider)["passes"] for q in x])
u = [luck(1., 1.), luck(1., 2.), luck(.5, 2.), luck(0., 2.)]; ok(f"nine summers that share seasons: luck would pass {100 * u[0]:.1f}% of the time, with the range twice as wide {100 * u[1]:.1f}% at worst (half shared {100 * u[2]:.1f}%, none {100 * u[3]:.1f}%); 1.25% is the aim a look", u[0] > .05 and max(u[1:]) < .02, u)
R = world({}); D = X.deal(R, 1); ok("the trial deals a league's results among its own teams, the forms left alone", all(sorted(a["real"]) == sorted(b["real"]) and a["f"] is b["f"] for a, b in zip(R, D)) and any((a["real"] != b["real"]).any() for a, b in zip(R, D)))
with contextlib.redirect_stdout(io.StringIO()): _, w_ = X.report(world(dict(start=.3, model=.3)))
t_ = "\n".join(X.out_); ok("the printout: three reads of the first team, and what the page will rank by", "ended in the top 3 of 12" in t_ and "rest of the season, model" in t_ and "dynasty, start" in t_ and w_ == dict(dyn="start", ros="model"), t_[-300:])
X.out_.clear()
with contextlib.redirect_stdout(io.StringIO()): X.report([{**r, "f": {a: r["real"] for a in r["f"]}} for r in world({})])
ok("a form that is the truth: first is first, its top four are the top four", "top 3 of 12 100% of the time" in X.out_[1] + X.out_[2] and "of its top 4, 100% ended there" in X.out_[2], X.out_[:3])
flip = lambda R, w_: [dict(r, f={a: -v for a, v in r["f"].items()}) if r["world"] == w_ else r for r in R]; o1 = X.judge(world(dict(start=.3))); ok("the mild and the very uneven leagues are printed and decide nothing", all(X.judge(flip(world(dict(start=.3)), w_)) == o1 for w_ in ("mild", "wide")))
# leagues with strong and weak teams
import pandas as pd  # noqa: E402
g = np.random.default_rng(3); m = pd.DataFrame(dict(pos=g.permutation(["QB"] * 40 + ["RB"] * 100 + ["WR"] * 120 + ["TE"] * 50), age=g.uniform(21, 33, 310), p2=np.arange(1, 311.))); l = X.J.LG["A"]; V = 10000 * np.exp(-m.p2.values / 90); t = X.uneven(m, l, "p2", 1, .35)
ok("uneven leagues: 12 full rosters, nobody twice, every starting spot covered", len(t) == 12 and len({i for q in t for i in q}) == 12 * len(t[0]) and all(sum(m.pos.values[q] == p_) >= l[p_] for q in t for p_ in X.J.POS))
sd = {w_: np.mean([(lambda v: v.std() / v.mean())(np.array([V[q].sum() for q in X.uneven(m, l, "p2", i, gap)])) for i in range(20)]) for w_, gap in X.WORLDS.items()}; ok("the four kinds: even teams, then more and more uneven; the one that decides starts from 0.35", X.WORLDS["uneven"] == .35 and X.WORLDS["level"] == 0 and sd["level"] < sd["mild"] < sd["uneven"] < sd["wide"] and sd["level"] < sd["uneven"] / 2 and .1 < sd["uneven"] < .3, sd)
ok("the same seed, the same league", X.uneven(m, l, "p2", 1, .35) == t and X.uneven(m, l, "p2", 2, .35) != t)
# the predictions: each season from fits on earlier ones, nothing past 2023
src = open(os.path.join(HERE, "pred.py")).read(); ok("pred.py: trained on earlier seasons only, and 2023 is the last", "for s in range(2016, S) for k in M.CUTOFFS]); assert train.season.max() < S" in src and "LAST = 2023" in src and "M.load(raw, range(2015, S + 1))" in src)
with tempfile.TemporaryDirectory() as t:      # the real run is refused before a commit and over its own answer (a scratch repository; no data to read)
    g_ = lambda *q: subprocess.run(["git", "-C", t, "-c", "user.name=x", "-c", "user.email=x@users.noreply.github.com", *q], capture_output=True, text=True); h = f"{t}/scripts/backtests/team_rank"; T = f"{t}/scripts/backtests/trade_outlook"; os.makedirs(h); os.makedirs(f"{t}/data"); R0 = os.path.join(HERE, "..", "..", ".."); subprocess.run(["cp", "-R", os.path.join(HERE, "..", "trade_outlook"), T]); subprocess.run(["cp", "-R", os.path.join(HERE, "..", "draft_list"), f"{t}/scripts/backtests/draft_list"]); subprocess.run(["cp", f"{R0}/data/age-curves.json", f"{t}/data/"]); subprocess.run(["cp", f"{R0}/scripts/backtests/stamp.py", f"{t}/scripts/backtests/"]); [subprocess.run(["cp", os.path.join(HERE, f), h]) for f in ("rank.py", "pred.py")]; os.makedirs(f"{t}/scripts/proj"); subprocess.run(["cp", f"{R0}/scripts/proj/ros_model.py", f"{t}/scripts/proj/"]); open(f"{h}/PLAN.md", "w").write("x"); g_("init"); go = lambda: subprocess.run([sys.executable, f"{h}/rank.py", t, t, t], capture_output=True, text=True).stderr
    a = go(); g_("add", "."); g_("commit", "-m", "x", "--no-gpg-sign"); b = go(); os.makedirs(f"{h}/out"); open(f"{h}/out/rank.txt", "w").write("x"); c = go(); ok("the real run: not before the commit, not twice", "commit the plan" in a and "commit the plan" not in b and "commit the plan" in c, (a[-200:], b[-200:], c[-200:]))
    # the predictions have to be this code's own
    os.remove(f"{h}/out/rank.txt"); open(f"{t}/ros.pkl", "w").write("made up"); no = X.made_by(t); json.dump(dict(pred=X.sha(f"{h}/pred.py"), model=X.sha(f"{t}/scripts/proj/ros_model.py"), ros=X.sha(f"{t}/ros.pkl")), open(f"{t}/ros.json", "w")); yes = X.made_by(t); open(f"{t}/ros.pkl", "w").write("another"); late = X.made_by(t)
    ok("predictions without a stamp, or changed since, are refused; this code's own are taken", "pred, model, ros" in no and yes == "" and "(ros)" in late, (no, yes, late)); a = go(); ok("... by the real run itself", "run pred.py again" in a and "Traceback" not in a, a[-200:])
if len(sys.argv) > 1:      # the folder with pred.py's files
    import pandas as pd
    o = pd.read_pickle(f"{sys.argv[1]}/ros.pkl"); s1 = pd.concat([pd.read_pickle(f"{sys.argv[1]}/step1_{y}.pkl") for y in X.ROS]); z_ = o.merge(s1[["pid", "season", "k0", "p_avail"]], on=["pid", "season", "k0"])
    ok(f"the predictions on hand are this code's ({len(o):,} rows, {o.season.min()}-{o.season.max()})", X.made_by(sys.argv[1]) == "", X.made_by(sys.argv[1])); ok("... with the second step in: chances to play corrected from earlier seasons, points on their own line", len(z_) == len(o) and (z_.av - z_.p_avail).abs().mean() > .005 and (o.k_ != 1).all(), ((z_.av - z_.p_avail).abs().mean(), (o.k_ == 1).mean()))
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
