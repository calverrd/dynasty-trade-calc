#!/usr/bin/env python3
"""python3 check.py: lab.py's parts on made-up numbers. No real result is read."""
import os, sys, tempfile
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab as B
n = bad = 0


def ok(name, x, why=""):
    global n, bad; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + ("" if x else f" :: {why}"))


P = np.array([[4., 10., 20.]] * 5); m = B.mixed(P, np.array([0, .1, .2, .5, .8])); ok("no chance of a blank: the ends as they were", np.allclose(m[0], P[0]), m[0]); ok("a fifth of weeks blank: the low end is 0", m[2, 0] == 0 and m[1, 0] > 0, m); ok("half blank: the middle is 0", m[3, 1] == 0 and m[3, 2] > 0, m[3]); ok("four fifths blank: all three are 0", (m[4] == 0).all(), m[4]); ok("never crossing, never up with more blanks", (np.diff(m, axis=1) >= 0).all() and (np.diff(m, axis=0) <= 1e-9).all(), m)
r = np.random.default_rng(1); u = r.random(400000); y = np.interp(u, [0, .2, .5, .8, 1], [0, 4, 10, 20, 40]); y[r.random(len(y)) < .12] = 0; e = B.mixed(np.array([[4., 10., 20.]]), np.array([.12]))[0]; s = [(y < e[0]).mean(), (y < e[1]).mean(), (y < e[2]).mean()]; ok("with 12% blanks a fifth of weeks end under the low end, half under the middle, four fifths under the high end", np.allclose(s, [.2, .5, .8], atol=.005), s)
c = np.full(1000, 10.); y = np.linspace(0, 20, 1000); ok("the factor that puts a fifth past the end", abs((y > 10 + B.factor(y, c, np.full(1000, 13.), True) * 3).mean() - .2) < .01); ok("it's held between a half and double", B.factor(y, c, np.full(1000, 10.1), True) == 2 and B.factor(y, c, np.full(1000, 40.), True) == .5)
Q = B.move(np.array([[4., 10, 20], [4, 10, 20]]), np.array([10., 10]), np.array(["QB", "WR"]), {"QB": (1.5, 1.2), "WR": (None, 1.2)}); ok("a receiver's low end isn't moved, a quarterback's is", np.allclose(Q, [[1, 10, 22], [4, 10, 22]]), Q)
x = pd.DataFrame(dict(ppr=[0.] * 30 + [5.] * 50 + [30.] * 20, a_lo=0.0004, a_hi=20.)); f = B.share(x, "a"); ok("0-point weeks against an end shown as 0.0 are at it, not under it", f[0] == 0 and f[1] == .3 and B.fits(f) == (True, True), f)
ok("an end is out when 24% are past it, or 16% at or past it", B.fits((.24, .3, .16, .16)) == (False, False) and B.fits((.23, .23, .1, .17)) == (True, True))
# whole runs on a made-up league: 6 seasons, results from a known rule
r = np.random.default_rng(3); L = []
for s in range(2021, 2027):
    for p in B.POS:
        for i in range(60 if p == "QB" else 150):
            k = 18; b = r.uniform(9, 20) if p == "QB" else r.gamma(2, 3); pr = np.clip(b + r.normal(size=k), .3, None); blank = np.zeros(k, bool) if p == "QB" else r.random(k) < .45 * np.exp(-pr / 3); y = np.where(blank, 0, pr * r.gamma(2.2, 1 / 2.2, k)).round(1); L.append(pd.DataFrame(dict(season=s, week=range(1, k + 1), player_id=f"{p}{i}", position=p, ppr=y, touch_=~blank, proj=pr, shown=pr if s >= 2022 else np.nan)))
Z = pd.concat(L, ignore_index=True); [Z.__setitem__(c, 0.0) for c in B.RG.PX if c not in Z]; [Z.__setitem__("is" + p, (Z.position == p) * 1.0) for p in ("QB", "RB", "WR")]
R = B.ends(Z); q = []; o = B.score(R, q.append); t = "\n".join(q); ok("a league where men are blanked: the repair passes at RB, WR and TE", all(o["RB, WR, TE"]), t); d = R[R.season == 2023]; ok("the season that sets the factors isn't scored", R[R.season == 2022].new_lo.isna().all() and not d.new_lo.isna().any())
W = Z.copy(); W.loc[W.season == 2026, "ppr"] = 99.; a, b = R[R.season <= 2025], B.ends(W); b = b[b.season <= 2025]; ok("a later season's results change nothing before it", np.allclose(a[["new_lo", "new_hi", "live_lo"]].fillna(-1), b[["new_lo", "new_hi", "live_lo"]].fillna(-1)))
W = Z.copy(); i = (W.season == 2026) & (W.week == 18); W.loc[i, "ppr"] = 99.; a, b = R[R.season == 2026], B.ends(W); b = b[b.season == 2026]; ok("nor does a season's own", np.allclose(a[["new_lo", "new_hi"]], b[["new_lo", "new_hi"]]))
V = R.copy(); V.loc[(V.season == 2026) & (V.week >= 16), "new_pin"] += 5; o2 = B.score(V, lambda *_: None); ok("the unseen weeks going the other way stop it", not o2["RB, WR, TE"][3], o2); V = R.copy(); V.loc[V.shown >= 8, "new_pin"] += .5; ok("so does being worse at 8 and up", not B.score(V, lambda *_: None)["RB, WR, TE"][2]); V = R.copy(); V["new_lo"] = V.new_lo + 3; ok("and an end past the bar", not B.score(V, lambda *_: None)["RB, WR, TE"][1])
t = tempfile.mkdtemp(); p = os.path.join(t, "z.pkl"); Z[Z.season.lt(2026) | Z.week.le(15)].to_pickle(p); sys.argv = ["lab.py", "--real", p, os.path.join(t, "o.txt")]
try: B.main(); ok("before Week 18 it won't run for real", False)
except AssertionError as e: ok("before Week 18 it won't run for real", "Week 15" in str(e), e)
for a in (["--real"], ["--trail", p], ["--rows"], []):
    sys.argv = ["lab.py", *a]
    try: B.main(); ok(f"{a}: a mistyped word runs nothing", False)
    except SystemExit: ok(f"{a}: a mistyped word runs nothing", True)
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
