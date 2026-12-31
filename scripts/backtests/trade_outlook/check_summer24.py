"""summer24.py's self-test: made-up cards where the answer is known. python check_summer24.py   (reads no season file)"""
import json, os, sys, tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import summer24 as S  # noqa: E402

bad = n = 0
def ok(name, x, say=""):
    global bad, n; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + (f" :: {say}" if say != "" and not x else ""))


L = json.load(open(S.LINES)); lg = lambda b, *x: b[0] + sum(a * v for a, v in zip(b[1:], x)); rt = lambda v: np.sign(v) * abs(v) ** .5


def cards(now, long, seed=1, teams=24, each=150):
    """now(c), long(c) -> log odds that the trade helps in that horizon; c: a card's parts. One summer, 4 league types, a third of the teams of each kind"""
    g = np.random.default_rng(seed); D = {}
    for k in "ABCD":
        R = []
        for t in range(teams):
            kind = t % 3; w, b, h = S.H.WT[S.H.KINDS[kind]]
            for _ in range(each):
                lc, vc = g.normal(0, 6), g.normal(0, 6); c = dict(lc=lc, vc=vc, now=.6 * w * lc, fit=float(g.choice([-3, 0, 0, 3])), fut=b * h * .3 * vc, age=float(g.choice([0, 0, -2]))); c["tot"] = c["now"] + c["fit"] + c["fut"] + c["age"] + g.normal(0, 6)
                y = [abs(g.normal(0, 1)) + .01 if g.random() < 1 / (1 + np.exp(-f(c))) else -abs(g.normal(0, 1)) - .01 for f in (now, long)]; R.append([S.Y, t // 4, t, 0, kind, lc, vc, c["tot"], c["now"], c["fit"], c["fut"], c["age"], *y])
        D[k] = R
    return D


one = (lambda c: lg(L["now"]["longer"], c["now"], c["fit"]), lambda c: lg(L["long"]["longer"], c["now"], c["fut"], c["age"])); tot = (lambda c: lg(L["now"]["total"], c["tot"]) * 1., lambda c: 4 * lg(L["long"]["total"], c["tot"])); three = (lambda c: lg(L["now"]["simple"], rt(c["lc"])), lambda c: lg(L["long"]["simple"], rt(c["lc"]), rt(c["vc"])))
said = []; S.say = lambda s="": said.append(s)
r = S.verdict(cards(*three), L); ok("part 3's form is the truth: it takes the place, and part 1's is close enough to hold", r == (True, True) and "TAKES THEIR PLACE" in "".join(said), (r, said))
said.clear(); r = S.verdict(cards(*(lambda c, f=f: -f(c) for f in one)), L); ok("everything the other way round: doesn't hold", r == (False, False), said)
flip = lambda c: -one[0](c) + 2 * tot[0](c); said.clear(); r = S.verdict(cards(lambda c: 2 * tot[0](c), tot[1]), L); ok("today's total is the truth in both horizons: stopped", r == (False, False) and "ARE STOPPED" in "".join(said), said)
said.clear(); r = S.verdict(cards(one[0], tot[1]), L); ok("the truth in one horizon only: the owner decides, on ten summers", r == (False, False) and "the owner decides" in "".join(said) and sum("ten summers:" in x for x in said) == 2, said)
D = cards(*three); [[r.__setitem__(S.Y and 12, -r[12]) for r in v if r[4] == 1] for v in D.values()]; said.clear(); r = S.verdict(D, L); ok("one kind of team the other way round: part 3's form can't take the place, part 1's isn't touched", r == (True, False), (r, said))
A = np.array(cards(*one)["A"], float); P = S.said(A, "now", L); ok("part 1's chance is the filed line, by hand", abs(P["longer"][0] - 1 / (1 + np.exp(-lg(L["now"]["longer"], A[0, 8], A[0, 9])))) < 1e-12); ok("the filed lines are part 1's and part 3's own", L["now"]["longer"][1:] == [json.load(open(os.path.join(S.OUT, "lines.json")))["now"][c] for c in ("now", "fit")] and all(L[h]["simple"] == json.load(open(os.path.join(S.OUT, "chance.json")))["line"][h] for h in L))
with tempfile.TemporaryDirectory() as t:
    for d in ("leagues", "finds"): os.makedirs(f"{t}/{d}"); open(f"{t}/{d}/A_2024_0.json", "w").write("{}")
    open(f"{t}/prices.csv", "w").write("yr\n"); a = S.locked(t); open(f"{t}/finds/A_2024_0.json", "w").write("{ }"); ok("a card changed after the lock is seen", a != S.locked(t) and len(a.splitlines()) == 3 and "finds/A_2024_0.json" in a, a)
print(f"\n{n - bad} of {n} passed"); sys.exit(bad > 0)
