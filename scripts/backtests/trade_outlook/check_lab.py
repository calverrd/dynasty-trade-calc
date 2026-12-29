"""Checks of lab.py's parts on made-up numbers (no result read): ~/draft_lab/venv/bin/python check_lab.py"""
import importlib.util, os, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location("j73", os.path.join(HERE, "lab.py")); J = importlib.util.module_from_spec(s); s.loader.exec_module(J); bad = 0
def ok(c, t): global bad; bad += not c; print(("ok   " if c else "FAIL ") + t)
r = np.random.default_rng(1); p1 = np.arange(1, 301.); p = np.tile(p1, 40); val = lambda q: 9999 * np.exp(-q / 110) + 300; X, P = (np.column_stack(J.price(val(q), q)) for q in (p, p1)); true = {}
for n, t in (("flat at the top", 100 * np.exp(-np.maximum(p - 15, 0) / 50)), ("steep at the top", 250 * p ** -.6), ("dearest men worth least", np.where(p < 10, 10, 80 * np.exp(-p / 60)))):
    c = J.pois(X, r.gamma(.6, t / .6), 3.); u = J.pred(c, P); t = t[:300]; i = [11, 23, 47, 95]; true[n] = u; ok(bool((np.diff(u) <= 1e-6).all()) and min(c[0][1:J.NP + 1]) >= -1e-9, f"{n}: a dearer man is never read as worth less"); 
    if n[:4] != "dear": ok(all(abs(u[j] / t[j] - 1) < .25 for j in i), f"{n}: places 12, 24, 48, 96 within a quarter of the truth: " + ", ".join(f"{t[j]:.0f} read as {u[j]:.0f}" for j in i))
ok(true["steep at the top"][0] / true["steep at the top"][23] > 1.8 * true["flat at the top"][0] / true["flat at the top"][23], "the curve's shape follows the points, it isn't built in")
act = np.append(np.arange(100, 0, -1.), 7.); A, B = np.array([[0, 100, 100], [50, 100, 100]]), np.array([[60, 61, 100], [1, 100, 100]]); J.EQ = np.array([1]); g = J.score(act, act, (A, B, None)); w = J.score(-act, act, (A, B, None))
ok(g[0] > 0 and abs(g[0] + w[0]) < 1e-9 and g[2] == 100 and w[2] == 0, "a form that knows the answer gets every trade right, turned round it gets every one wrong")
ok(abs(g[3] * (act[A].sum(1).mean() + act[B].sum(1).mean()) / 200 - (act[1] - act[50])) < 1e-9, "the equal-numbers score reads only the trades of equal numbers")
z = J.score(np.append(np.zeros(100), 0.), act, (A, B, None)); ok(z[0] == 0, "a form with no opinion scores nothing")
d = pd.DataFrame(dict(n=[1., 1., 1., np.nan, 30.], pos=["RB", "QB", "TE", "WR", "QB"])); a, b, c = (J.money(d, l, k) for l, k in ((J.LG["C"], "C"), (J.MORE["E"], "E"), (J.LG["A"], "A")))
ok(a[0] == a[1] and b[4] > 1.5 * a[4] and abs(c[2] / b[2] - 1.149) < 1e-6 and a[3] == 0, "this season's money: superflex lifts a QB, a premium lifts a tight end, a man nobody drafts is worth 0")
ok(len({J.FMT[k] for k in J.ALL8}) == 6 and all(os.path.exists(os.path.expanduser(f"~/trade_lab/even_{v}.json")) for v in J.FMT.values()), "every league has trades at its own prices")
S = J.Seasons(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/dec22_raw")); R = {k: S.replacement(l) for k, l in J.ALL8.items()}; f = lambda k, q: R[k][(q, 2022)]
ok(f("B", "RB") < f("C", "RB") - 1 and f("B", "WR") < f("C", "WR") - 1, f"24 teams: replacement sits lower (RB {f('B', 'RB'):.1f} against {f('C', 'RB'):.1f} a game with 12)")
ok(f("E", "QB") < J.Seasons.replacement(S, J.PLAIN[0])[("QB", 2022)] - 2, "superflex: a replacement QB sits lower"); ok(all((R[k] != R[j]) for k in R for j in R if k < j), "no two leagues have the same replacement levels")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
