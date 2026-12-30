"""J78's code on made-up answers: python check_partner.py. Nothing real is read."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partner as P  # noqa: E402

n = bad = 0
def ok(name, c, d=""):
    global n, bad; n += 1; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {name}{'' if c else f'  [{d}]'}")

# a trade as finder.mjs writes it: partner, sent, got, the Finder's score, (card), the need gate's flag
def trade(o, i, score, flag=0): return [o, [f"s{o}{i}"], [f"g{o}{i}"], score, None, flag]
raw = [trade(o, i, 10 - i) for o in range(1, 10) for i in range(7)]
b = P.best(raw)
ok("each partner: the five the Finder's score likes best, best first", len(b) == 9 and all([raw[i][3] for i in v] == [10, 9, 8, 7, 6] and {raw[i][0] for i in v} == {o} for o, v in b.items()), b)
ok("a trade the need gate drops never counts", all(raw2[i][5] == 0 for raw2 in [[*raw, trade(1, 99, 99, 1)]] for v in P.best(raw2).values() for i in v))
ok("a partner with four trades is left out", 1 not in P.best([r for r in raw if r[0] != 1 or r[3] > 6]) and 2 in P.best([r for r in raw if r[0] != 1 or r[3] > 6]))

worth = {o: o for o in range(1, 10)}                                         # partner o's trades are worth o% to me and -o% to him
gain = lambda q, a, b_: (float(worth[q]), -float(worth[q]))
fit = [None, *range(1, 10)]; add = [float(10 - r[0]) for r in raw]           # the fit score right, our reading exactly backwards
g = P.grade(dict(raw=raw), fit, add, gain)
ok("a read in the right order is +1, backwards is -1, and flat is 0", abs(g["rank"]["fit"] - 1) < 1e-9 and abs(g["rank"]["ours"] + 1) < 1e-9 and g["rank"]["idea"] == 0, g["rank"])
ok("the partner's own gain is read apart", abs(g["them"]["fit"] + 1) < 1e-9, g["them"])
ok("the top third over all, by hand: 8 less 5", abs(g["top"]["fit"] - 3) < 1e-9 and abs(g["top"]["ours"] + 3) < 1e-9 and g["n"] == 9 and abs(g["all"] - 5) < 1e-9, g)
ok("seven partners aren't enough", P.grade(dict(raw=[r for r in raw if r[0] < 8]), fit, add, gain) is None and P.grade(dict(raw=[r for r in raw if r[0] < 9]), fit, add, gain) is not None)
try: P.grade(dict(raw=raw), [None] * 10, add, gain); miss = False
except Exception: miss = True
ok("a partner without a fit score stops the run", miss)

# the rule, one point broken at a time
ks = [k for k in P.J.LG]; main = [k for k in ks if P.J.LG[k]["teams"] < 20]; h = P.J.HOR[0]
def teams(f, i=None, o=None, them=(0., 0.)):   # f(summer, league type) -> the fit score's correlation; i, o the other two; them: the fit score's and ours, against the partner's own gain
    return [dict(k=k, y=y, h=h, n=9, all=0., rank=dict(fit=f(y, k), idea=(i or (lambda *_: -.1))(y, k), ours=(o or (lambda *_: -.1))(y, k)), them=dict(fit=them[0], idea=0., ours=them[1]), top=dict(fit=0., idea=0., ours=0.)) for k in ks for y in P.YEARS]
import io, contextlib
def judge(R):
    with contextlib.redirect_stdout(io.StringIO()): return P.judge(R, h)
wob = lambda y: .02 * ((y % 3) - 1)
ok("a steady read passes", judge(teams(lambda y, k: .1 + wob(y)))["fit"]["passes"])
cases = {"one summer carries it: low end under 0": lambda y, k: 2.0 if y == 2016 else .01, "up in six of nine": lambda y, k: -.001 if y in (2015, 2017, 2019) else .3, "nothing left since 2021": lambda y, k: -.02 if y >= 2021 else .3,
         "one 12-team type the wrong way": lambda y, k: -.05 + wob(y) if k == main[0] else .3 + wob(y)}
for name, f in cases.items(): ok(f"fails: {name}", not judge(teams(f))["fit"]["passes"])
ok("the 24-team type alone the wrong way: no point of the rule", judge(teams(lambda y, k: -.3 if k not in main else .1 + wob(y)))["fit"]["passes"])
o = judge(teams(lambda y, k: .1 + wob(y), o=lambda y, k: .3 + wob(y) * 2)); ok("ours over the fit score: passes when both the read and its lead do", o["ours over fit"]["passes"] and not o["idea over fit"]["passes"])
o = judge(teams(lambda y, k: -.5, o=lambda y, k: -.1 + wob(y))); ok("... and never on its lead alone", not o["ours over fit"]["passes"])
cases["up in six, nothing else wrong"] = lambda y, k: -.001 if y in (2015, 2016, 2017) else .3
cases["since 2021 a little under 0, up in seven"] = lambda y, k: {2021: .01, 2022: -.05, 2023: -.05}.get(y, .3)
for name in list(cases)[-2:]: ok(f"fails: {name}", not judge(teams(cases[name]))["fit"]["passes"])
near = lambda y, k: .77 if y % 3 == 0 else .001                              # a low end above 0 at 95% and under it at 97.5%
o = judge(teams(near, i=near, o=near)); ok("the fit score and the ideas are held to 95%, ours to 97.5%", o["fit"]["passes"] and o["idea"]["passes"] and not o["ours"]["passes"])
low = lambda y, k: .1; add_ = lambda f: (lambda y, k: .1 + f(y, k))
o = judge(teams(low, o=add_(near))); ok("... and its lead too: a lead clear only at 95% isn't one", o["ours"]["passes"] and not o["ours over fit"]["passes"])
o = judge(teams(low, o=add_(lambda y, k: 1. if y == 2016 else .01))); ok("a lead one summer carries isn't one", o["ours"]["passes"] is False or not o["ours over fit"]["passes"])
o = judge(teams(low, o=add_(lambda y, k: -.001 if y in (2015, 2016, 2017) else .3))); ok("a lead in six of nine isn't one", o["ours"]["passes"] and not o["ours over fit"]["passes"])
strong = lambda y, k: .3 + wob(y); q = lambda them: judge(teams(low, o=strong, them=them))["ours"]["passes"]
ok("ours may not point at partners who lose, unless the fit score does as much", q((0., 0.)) and q((0., .1)) and not q((0., -.05)) and q((-.1, -.05)) and not q((-.05, -.1)))

# one(): the files, whose readings, which seasons. A made-up league on disk, every team's partners' trades worked out by hand
import tempfile, fakelab as FL  # noqa: E402
FL.seasons(); T_ = lambda me: [[o, [me * 4 + x // 2], [o * 4 + x % 4], 9. - x, None, 0] for o in range(10) if o != me for x in range(6)]
with tempfile.TemporaryDirectory() as lab:
    name, F = FL.lay(lab, [(m, T_(m)) for m in range(4)]); real = [[float(r[0]) for r in t["raw"]] for t in F["teams"]]; fit = [[None if o == t["me"] else float(-o) for o in range(10)] for t in F["teams"]]
    FL.put(lab, "adds", name, dict(teams=[dict(r=q, s=[-x for x in q]) for q in real])); FL.put(lab, "fit", name, fit); R = P.one((None, lab, FL.K, False)); S = P.one((None, lab, FL.K, True))
    def hand(t):
        g = {o: np.mean([FL.by_hand(F, t["me"], *r[:3]) for r in t["raw"] if r[0] == o][:5], axis=0) for o in range(10) if o != t["me"]}; os_ = sorted(g); return [P.rank(os_, [g[o][j] for o in os_]) for j in (0, 1)] + [float(np.mean([g[o][0] for o in os_]))]
    ok("a league on disk, whole: four teams, each in its own horizon, by hand", len(R) == 4 and all(np.allclose([r["rank"]["ours"], r["them"]["ours"], r["all"]], hand(t)) for r, t in zip(R, F["teams"])), R)
    ok("a real run reads the real readings, a shuffled one the shuffled", all(np.isclose(a["rank"]["ours"], -b["rank"]["ours"]) for a, b in zip(R, S)))
print(f"{n - bad} of {n} pass"); sys.exit(bool(bad))
