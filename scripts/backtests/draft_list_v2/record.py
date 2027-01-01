"""J72: the records the Draft Board's note quotes. The usual list as it is live (its file's own curve, learned on the stand-in) at real prices -> data/draft-list.json, record.pairs.*.real; the evening's (out/run.txt, step 3) -> scripts/drafts/draft_night_fit.json, record.
  python record.py RAW      -> also out/record.txt, the same numbers with each class"""
import json, os, re, sys

import relist as Q
import numpy as np
J, OUT = Q.J, []; C = list(J.CLASSES); ROOT = os.path.abspath(os.path.join(Q.HERE, "..", "..", ".."))


def live(L):
    L.orders = lambda f: Q.orders(L, f); P0, P1, H = L.P, Q.M.slot_odds(L, C), {}
    for od, P in ((0, P0), (1, P1)):
        for k, (l, fmt, R) in J.LEAGUES.items():
            G = Q.League(L, k, P, C[-1]); y3 = L.worth(l, 3, C).values; O0 = {c: o for c, o in J.Lab.orders(L, fmt).items() if c in C}
            for c in C: o = G.O[c]; pl = np.arange(1, len(o) + 1); H[(k, od, c)] = (Q.haul(l, R, -pl.astype(float), y3[o]), Q.haul(l, R, J.value(L.curve(G.y5, O0, c), pl, G.ours((c,))[o]), y3[o]))
    g = lambda ls, od: np.array([np.mean([100 * (H[(k, od, c)][1] - H[(k, od, c)][0]) / np.mean([H[(k, od, z)][0] for z in C]) for k in ls]) for c in C]); r1 = lambda v: round(float(v), 1)
    for p, ls in J.PAIRS.items():
        a, b = g(ls, 0), g(ls, 1); OUT.append(f"{p}, the live list over drafting by the real price, Years 1-3, classes {C[0]}-{C[-1]}: {a.mean():+.1f}%, ahead in {(a > 0).sum()} of {len(a)}, one class swings {a.std(ddof=1):.1f}, the last three {a[-3:].mean():+.1f}; with his NFL pick in place of our odds {b.mean():+.1f}, ahead in {(b > 0).sum()}\n  by class: " + " ".join(f"{c % 100}:{x:+.1f}" for c, x in zip(C, a)))
    return {p: dict(avg=r1(g(ls, 0).mean()), up=int((g(ls, 0) > 0).sum()), sd=r1(g(ls, 0).std(ddof=1)), last3=r1(g(ls, 0)[-3:].mean()), slot=r1(g(ls, 1).mean())) for p, ls in J.PAIRS.items()}


def evening():
    t = open(os.path.join(Q.HERE, "out", "run.txt")).read().split("Step 3.")[1]; use = json.load(open(os.path.join(Q.HERE, "out", "run.json")))["night"]; out = {}
    for p in J.PAIRS: b = t.split(f"  {p}, % over")[1].split("RULE")[0]; g = lambda f: re.search(r"^ +" + re.escape(f) + r" +([+-][\d.]+) \[.*?ahead in (\d+) of 13, 2021-23 ([+-][\d.]+)", b, re.M).groups(); a, u, l3 = g(use[p]); e = g("the estimate alone"); out[p] = dict(avg=float(a), up=int(u), last3=float(l3), alone=float(e[0]), alone3=float(e[2]))
    return out, use


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    r = live(J.Lab(sys.argv[1], J.LAST)); p = os.path.join(ROOT, "data", "draft-list.json"); d = json.load(open(p)); [d["record"]["pairs"][k].__setitem__("real", v) for k, v in r.items()]; json.dump(d, open(p, "w"), separators=(",", ":")); print("the live list at real prices", r)
    # rough=10: the classes (2011-2020) with no experts' file, so a rougher estimate than the page's
    e, use = evening(); p = os.path.join(ROOT, "scripts", "drafts", "draft_night_fit.json"); d = json.load(open(p)); assert {k: ("1/2+slide" if v["slide"] else "1/2") for k, v in d["forms"].items()} == use and all(v["w"] == .5 for v in d["forms"].values()), "the page's evening forms aren't the ones that won"; d["record"] = dict(n=13, classes=[2011, 2023], rough=10, **e)
    json.dump(d, open(p, "w"), indent=1); print("the evening", e)
    OUT.append("the evening, from out/run.txt, step 3: " + json.dumps(e)); open(os.path.join(Q.HERE, "out", "record.txt"), "w").write("\n".join(OUT) + "\n")
