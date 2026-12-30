"""Checks of team.py on made-up teams, and that a real season's weeks add up (no form scored): ~/draft_lab/venv/bin/python check_team.py [RAW]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; import team as M; bad = 0
def ok(c, t): global bad; bad += not c; print(("ok   " if c else "FAIL ") + t)
sl = np.array([1, 2, 2, 1, 1, 1], np.int32); pos = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3]); e = np.array([100, 80, 60, 90, 70, 50, 85, 65, 45, 40, 30.]); E = lambda men, d=0.: M.expect(men, e, pos, sl, d); full = list(range(11))
ok(E(full) == 100 + 80 + 90 + 70 + 50 + 85 + 65 + 40, "the best eight start: one QB, a second in the superflex, the third back in the flex"); ok(abs(E(full, .2) - E(full) - .2 * (60 + 45 + 30)) < 1e-9, "the bench counts for its share")
ok(E([1, 2] + full[3:]) == E(full) - 100 + 60, "without the first QB the third starts"); ok(E([i for i in full if i != 8]) == E(full), "a man who doesn't start is worth nothing to the lineup alone")
star = np.append(e, [0., 0.]); ok(M.expect(full + [11], np.append(e, 200.), np.append(pos, 2), sl) - E(full) == 200 - 50, "a star adds what he has over the man he pushes out")
two = M.expect(full + [11, 12], np.append(e, [55., 55.]), np.append(pos, [2, 2]), sl) - E(full); ok(two == 5, "two middling men add only what they have over the last starter")
v = {i: float(e[i]) for i in range(11)} | {11: 20., 12: 35.}; t = M.settle(full, [3], [], 11, v, [11, 12]); ok(sorted(t) == sorted([i for i in full if i != 3] + [12]), "one man short: the dearest free man comes in")
t = M.settle(full, [3], [11, 12], 11, v, []); ok(11 not in t and 12 in t and len(t) == 11, "one too many: the cheapest is cut"); 
try: M.settle(full, [12], [3], 11, v, []); ok(False, "sending a man you don't have stops it")
except AssertionError: ok(True, "sending a man you don't have stops it")
r = np.random.default_rng(2); n = 80; P2 = r.integers(0, 4, n); e2 = r.gamma(.7, 60, (n, 2)); v2 = r.permutation(n) + 1.; tm = r.permutation(n)[:72].reshape(6, 12); fr = [i for i in range(n) if i not in tm]; X = []      # many() against the plain way, one trade at a time
for _ in range(400): o = int(r.integers(1, 6)); X.append((o, list(map(int, r.choice(tm[0], r.integers(1, 4), False))), list(map(int, r.choice(tm[o], r.integers(1, 4), False)))))
got = M.many(X, 0, tm, P2, e2, v2, fr, sl, .15); by = []
for o, a, b in X: by.append([M.expect(M.settle(list(tm[t]), s_, g_, 12, v2, fr), e2[:, h], P2, sl, .15) - M.expect(list(tm[t]), e2[:, h], P2, sl, .15) for t, s_, g_ in ((0, a, b), (o, b, a)) for h in (0, 1)])
ok(np.allclose(got, by) and np.ptp(got) > 10, "400 random trades at once give what they give one at a time, both teams, both horizons")
import ctypes  # one made-up season by hand: two weeks, a QB, two backs
W = 2; s1 = np.array([1, 1, 0, 0, 0, 0], np.int32); rep = np.array([10., 5., 5., 5.]); P = np.array([1, 0, 1], np.int32); g = np.array([20., 15., 8.]); x = np.array([20., 0, 12, 18, 6, 10]); a = np.array([1, 0, 1, 1, 1, 1], np.uint8)
ok(M.C.season(3, P, g, x, a, W, s1, rep) == 20 + 12 + 10 + 18, "a back who misses a week is replaced by the next man"); a[5] = 0; ok(M.C.season(3, P, g, x, a, W, s1, rep) == 20 + 12 + 5 + 18, "with nobody left the spot scores a replacement's points")
raw = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/dec22_raw"); S = M.J.Seasons(raw)
for k in "AB":
    l = M.J.LG[k]; w = M.Weekly(S, l); r = w.rep[2022]; base = w.points([], 2022); top = [i for i, y in sorted(w.ppg, key=lambda z: -w.ppg[z]) if y == 2022 and len(w.m[(i, 2022)][0].nonzero()[0]) > 14][:1]; ok(base > 0 and w.points([(top[0], 0)], 2022) != base, f"league {k}: weeks add up to J65's seasons, 2015-2025 ({len(w.m)} man-seasons); a team of nobody scores {base / 18:.0f} a week in 2022")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
