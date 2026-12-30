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
act = np.append(np.arange(100, 0, -1.), 7.); A, B = np.array([[0, 100, 100], [50, 100, 100], [5, 9, 100]]), np.array([[60, 61, 100], [1, 100, 100], [6, 100, 100]]); M = dict(eq=np.array([1]), real=np.array([True, False, False]), same=np.array([False, False, True])); T3 = (A, B, np.array([1., 1., -1.]), M); g = J.score(act, act, T3); w = J.score(-act, act, T3); base = (act[A].sum(1).mean() + act[B].sum(1).mean()) / 200; side = lambda i: act[B[i]].sum() - act[A[i]].sum()
ok(g[0] > 0 and abs(g[0] + w[0]) < 1e-9 and g[2] == 100 and w[2] == 0, "a form that knows the answer gets every trade right, turned round it gets every one wrong")
ok(all(abs(g[n] * base - abs(side(i))) < 1e-9 for n, i in ((3, 1), (4, 0), (5, 2))) and len({side(0), side(1), side(2)}) == 3, "equal numbers, real prices and one position each read their own trades")
z = J.score(np.zeros(101), act, T3); ok(z[0] == 0, "a form with no opinion scores nothing"); h = J.score(None, act, T3, T3[2]); ok(abs(h[0] * base * 3 - sum(np.sign(T3[2][i]) * side(i) for i in range(3))) < 1e-9 and h[0] != g[0], "today's line is read by its sign"); ok(np.isnan(J.score(act, act, (A, B, T3[2], dict(M, real=np.zeros(3, bool))))[4]), "no trade at real prices: no number, not a zero")
G = {"F1": 0., "F2": 1., "F3": -1., "F4": 2., "F5": .5}; gg = lambda fd, y: sum(G[x] for x in fd) - (50 if "F5" in fd and y > 2017 else 0)
ok(J.ladder(gg, J.YEARS) == ("F1", "F2", "F4"), "the ladder drops a step that hurts, tries the next on what's left, and drops one that helps on average in too few summers or not at all"); one_ = lambda fd, y: 100. * (y == 2015) * ("F2" in fd) + (-.1 if "F2" in fd and y != 2015 else 0); ok(np.mean([one_(("F1", "F2"), y) for y in J.YEARS]) > 0 and J.ladder(one_, J.YEARS) == ("F1",), "one great summer doesn't carry a step")
n = 60; yy = np.repeat(J.YEARS, 4 * n); pp = np.tile(np.repeat(J.POS, n), 9); pl = np.tile(np.arange(1., n + 1), 36); XX = np.column_stack(J.price(val(pl), pl) + [r.normal(size=len(pl))]); Y1 = r.gamma(.6, 100 / pl); Y2 = Y1.copy(); q = np.isin(yy, (2018, 2020)); Y2[q] = Y2[q][::-1] * 9; tr_ = [y for y in J.YEARS if y not in (2018, 2020)]
a_, b_ = J.fitted(XX, Y1, yy, pp, tr_, [2018, 2020]), J.fitted(XX, Y2, yy, pp, tr_, [2018, 2020]); ok(np.array_equal(a_, b_, equal_nan=True) and np.isfinite(a_[q]).all() and np.isnan(a_[~q]).all(), "a fit without two summers doesn't move when their results do"); ok(not np.allclose(a_[q], J.fitted(XX, Y2, yy, pp, J.YEARS, [2018, 2020])[q]), "and with them it does")
d = pd.DataFrame(dict(n=[1., 1., 1., np.nan, 30.], pos=["RB", "QB", "TE", "WR", "QB"])); a, b, c = (J.money(d, l, k) for l, k in ((J.LG["C"], "C"), (dict(J.MORE["E"], rec=1.), "E"), (J.LG["A"], "A")))
ok(a[0] == a[1] and b[4] > 1.5 * a[4] and abs(c[2] / b[2] - 1.149) < 1e-6 and a[3] == 0, "this season's money: superflex lifts a QB, a premium lifts a tight end, a man nobody drafts is worth 0")
ok(len({J.FMT[k] for k in J.ALL8}) == 6 and all(os.path.exists(os.path.expanduser(f"~/trade_lab/even_{v}.json")) for v in J.FMT.values()), "every league has trades at its own prices")
S = J.Seasons(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/dec22_raw")); R = {k: S.replacement(l) for k, l in J.ALL8.items()}; f = lambda k, q: R[k][(q, 2022)]
ok(f("B", "RB") < f("C", "RB") - 1 and f("B", "WR") < f("C", "WR") - 1, f"24 teams: replacement sits lower (RB {f('B', 'RB'):.1f} against {f('C', 'RB'):.1f} a game with 12)")
ok(f("E", "QB") < J.Seasons.replacement(S, J.PLAIN[0])[("QB", 2022)] - 2, "superflex: a replacement QB sits lower"); ok(all((R[k] != R[j]) for k in R for j in R if k < j) and all(R[k] != S.replacement(J.PLAIN[l["sf"]]) for k, l in J.ALL8.items()), "no two leagues have the same replacement levels, and none is the plain league")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
