#!/usr/bin/env python3
"""python3 check.py: lab.py's parts on made-up numbers. No real result is read."""
import os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import lab as B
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
t = tempfile.mkdtemp(); p, q = os.path.join(t, "z.pkl"), os.path.join(t, "cut.pkl"); Z.to_pickle(p); Z[Z.season.lt(2026) | Z.week.le(15)].to_pickle(q); g = pd.DataFrame([dict(game_type="REG", season=2026, week=w, home_team="AAA", away_team="BBB", home_score=20.) for w in range(1, 19)]); f = os.path.join(t, "games.csv")
go = lambda *a, here=HERE: subprocess.run([sys.executable, "-W", "ignore", os.path.join(here, "lab.py"), *a], capture_output=True, text=True)
g.assign(home_score=g.home_score.where(g.week < 18)).to_csv(f, index=False); r = go("--real", p, t); ok("a 2026 game without a score: it stops", r.returncode != 0 and "isn't final" in r.stderr, r.stderr[-300:]); g.to_csv(f, index=False)
w = pd.DataFrame([dict(team=x, week=k) for x in ("AAA", "BBB") for k in range(1, 19)]); [w.rename(columns=dict(team="posteam") if k == "ep" else {}).to_csv(os.path.join(t, f"{k}_2026.csv"), index=False) for k in ("ep", "snaps", "inj", "ros")]; r = go("--real", p, t); ok("a file build_proj.py reads isn't there: it stops", r.returncode != 0 and "stats_2026.csv isn't in" in r.stderr, r.stderr[-300:]); w[w.week < 16].to_csv(os.path.join(t, "stats_2026.csv"), index=False); r = go("--real", p, t); ok("the games are final and RAW stops at Week 15: it stops", r.returncode != 0 and "stats_2026.csv has nothing for 6 of 36 team games" in r.stderr, r.stderr[-300:]); w.to_csv(os.path.join(t, "stats_2026.csv"), index=False)
sys.path.insert(0, os.path.join(HERE, "..")); import season_final as SF; ok("how far the December labs may read: 18 now, 15 with a hole in a file, a game to come or no folder", SF.last_week(t) == 18 and SF.last_week(None) == 15 and SF.last_week(os.path.join(t, "no")) == 15)
w[w.week < 18].to_csv(os.path.join(t, "stats_2026.csv"), index=False); a = SF.last_week(t); w.to_csv(os.path.join(t, "stats_2026.csv"), index=False); g.assign(home_score=np.nan).to_csv(f, index=False); b = SF.last_week(t); g.to_csv(f, index=False); ok("... each of those said 15", (a, b) == (15, 15), (a, b))
d = os.path.join(t, "r/scripts/backtests"); [os.makedirs(os.path.join(t, "r/scripts", x)) for x in ("backtests/range_fix2", "backtests/proj_dec28", "proj")]; BT = os.path.join(HERE, "..")
for x in ("range_fix2/PLAN.md", "range_fix2/lab.py", "season_final.py", "stamp.py", "proj_dec28/sk.py", "proj_dec28/cons.py", "../proj/ranges.py"): shutil.copy(os.path.join(BT, x), os.path.join(d, x))
h = os.path.join(d, "range_fix2"); r = go("--real", p, t, here=h); ok("not in git: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
git = lambda *a: subprocess.run(["git", "-C", os.path.join(t, "r"), "-c", "user.name=x", "-c", "user.email=x@x", *a], capture_output=True); git("init", "-q"); git("add", "."); git("commit", "-qm", "x")
r = go("--real", q, t, here=h); ok("rows that stop at Week 15: it stops, and says which weeks", r.returncode != 0 and "2026 Week 16, 17, 18" in r.stderr and not os.path.exists(os.path.join(h, "real.txt")), r.stderr[-300:])
r = go("--real", p, t, here=h); x = os.path.join(h, "real.txt"); T = open(x).read() if os.path.exists(x) else ""; ok("all of it there (made-up results): it runs, stamped, and writes real.txt", r.returncode == 0 and T.startswith("stamp: plan range_fix2/PLAN.md") and "NOT COMMITTED" not in T and "EDITED" not in T and "PASS" in T and "factors a live version would carry" in T, (r.stderr[-300:], T[:200]))
r = go("--real", p, t, here=h); ok("a second time: it stops", r.returncode != 0 and "runs once" in r.stderr, r.stderr[-300:]); open(os.path.join(d, "../proj/ranges.py"), "a").write("\n#x\n"); os.remove(x); r = go("--real", p, t, here=h); ok("the range models changed since: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
for a in (["--real"], ["--trail", p], ["--rows"], []):
    sys.argv = ["lab.py", *a]
    try: B.main(); ok(f"{a}: a mistyped word runs nothing", False)
    except SystemExit: ok(f"{a}: a mistyped word runs nothing", True)
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
