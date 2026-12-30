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
def teams(f, i=None, o=None):   # f(summer, league type) -> the fit score's correlation; i, o the other two
    return [dict(k=k, y=y, h=h, n=9, all=0., rank=dict(fit=f(y, k), idea=(i or (lambda *_: -.1))(y, k), ours=(o or (lambda *_: -.1))(y, k)), them=dict(fit=0., idea=0., ours=0.), top=dict(fit=0., idea=0., ours=0.)) for k in ks for y in P.YEARS]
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
print(f"{n - bad} of {n} pass"); sys.exit(bool(bad))
