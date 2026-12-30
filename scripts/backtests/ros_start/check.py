"""J83's own checks on made-up rows: python3 -W ignore check.py   (nothing real is read)"""
import os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import lab as L; M = L.M; n = bad = 0
def ok(m, c, x=""):
    global n, bad; n += 1; bad += not c; print(("ok   " if c else "FAIL ") + m + ("" if c else f" :: {x}"))
for a, b, w in (((-.01, -.02), (-.01, -.02), True), ((.01, -.01), (.01, -.01), True), ((.01, .001), (-.01, -.02), False), ((-.01, -.02), (.01, .001), False), ((.021, -.01), (0, -.01), False), ((0, -.01), (.021, -.01), False), ((.019, -.01), (.019, -.01), True), ((-.01, .001), (0, 0), True)): ok(f"all {a}, last four {b}: {'2011' if w else '2016'}", L.verdict(a, b) == w)

# made-up seasons as step 1 leaves them. `skill`: how well an arm's chance and points follow what happened
def frame(S, skill, seed=0, men=40):
    r = np.random.default_rng([S, seed]); o = []
    for p in M.POS:
        for k in M.CUTOFFS:
            q = np.random.default_rng([S, k, M.POS.index(p)]); ppg, sh = q.gamma(4, 2.5, men), q.uniform(.2, 1, men); g = np.full(men, 17 - k); d = pd.DataFrame(dict(pid=[f"{p}{i}" for i in range(men)], position=p, season=S, k0=k, games=5, std_pts=ppg + q.normal(0, 3, men), ros_team_games=g, ros_games=np.maximum(1, np.round(sh * g)), avail_to=q.uniform(.3, 1, men)))
            d["ros_pts"] = ppg * d.ros_games; d["p_avail"] = (sh * skill + (1 - skill) * r.uniform(.2, 1, men)).clip(.02, 1)
            for s in M.STATS: d[f"y_{s}"] = ppg / .1 if s == "rec_yd" else 0.; d[f"c_{s}"] = (ppg * skill + (1 - skill) * r.gamma(4, 2.5, men)) / .1 if s == "rec_yd" else 0.; d[f"std_{s}"] = d.std_pts / .1 if s == "rec_yd" else 0.
            o.append(d)
    return pd.concat(o, ignore_index=True)
old, new = {S: frame(S, .5, 1) for S in range(2018, 2027)}, {S: frame(S, .9, 2) for S in range(2013, 2027)}; A, B = L.finish(old), L.finish(new)
def told(a, b): T = []; v = L.compare(a, b, T.append); return v, "\n".join(T)
v, t = told(A, B); ok("the better forecast from 2011 goes in", v and "LEARN FROM 2011" in t and "lower in 8 of 8" in t and "lower in 4 of 4" in t, t); v, t = told(B[B.season >= 2018], A); ok("a worse one doesn't, and the difference is above 0", not v and "STAY AT 2016" in t and "lower in 0 of 8" in t, t)
ok("graded: 2019 to 2026, the best 30 QB, 60 RB, 72 WR, 30 TE a cutoff (40 made up a position)", len(L.pool(A)) == 8 * 6 * (30 + 40 + 40 + 30) and set(L.pool(A).season) == set(range(2019, 2027)) and L.LATE == range(2023, 2027), len(L.pool(A)))
x = {S: b.copy() for S, b in old.items()}; x[2026]["ros_pts"] *= 3; x[2026]["ros_games"] = 1; C = L.finish(x); ok("a season's results change no number said for it or before it", np.allclose(C.said, A.said) and not np.allclose(C.y, A.y)); x = {S: b.copy() for S, b in old.items()}; x[2024]["ros_pts"] *= 3; C = L.finish(x); ok("... and move the seasons after it", np.allclose(C.said[C.season <= 2024], A.said[A.season <= 2024]) and not np.allclose(C.said[C.season == 2025], A.said[A.season == 2025]))
ok("the first season predicted gives weights only; the next one has them", (A.k_[A.season == 2018] == 1).all() and (A.k_[A.season == 2019] != 1).all() and not np.allclose(A.av[A.season == 2019], A.p_avail[A.season == 2019]))
try: L.compare(A, A, lambda s: None); ok("the same forecast twice stops it", False)
except AssertionError: ok("the same forecast twice stops it", True)
z = B.copy(); z.loc[z.season == 2020, "ros_pts"] += 1; z["y"] = z.ros_pts / z.ros_team_games
try: L.compare(A, z, lambda s: None); ok("two arms with different results stop it", False)
except AssertionError: ok("two arms with different results stop it", True)
# step 1: what trains. The model's own loader and fits are stood in for, so this asks only which seasons go where
seen = {}
def load(raw, ys): seen["read"] = (min(ys), max(ys)); return "df", "tg"
def cut(df, tg, s, k): return pd.DataFrame(dict(pid=["a", "b"], position="QB", season=s, games=[1, 5], k=k, y_rec=[1., 2.], ros_games=[3, 4], ros_pts=[5., 6.], ros_team_games=[7, 8]))
def fit(t): seen["train"] = (t.season.min(), t.season.max(), t.season.nunique()); return "m"
keep = M.load, M.cutoff_frame, M.fit_models, M.predict; M.load, M.cutoff_frame, M.fit_models, M.predict = load, cut, fit, lambda m, f: f
for a, S, r, t in (("2011", 2013, (2010, 2013), (2011, 2012, 2)), ("2011", 2026, (2010, 2026), (2011, 2025, 15)), ("2016", 2018, (2015, 2018), (2016, 2017, 2)), ("2016", 2026, (2015, 2026), (2016, 2025, 10))):
    q = L.season(("raw", a, S, False)); ok(f"arm {a}, {S}: reads {r[0]}-{r[1]}, learns from {t[0]}-{t[1]}; men with one game left out; six cutoffs", seen == dict(read=r, train=t) and len(q[2]) == 6 and (q[2].games == 5).all() and set(q[2].k0) == set(M.CUTOFFS), seen)
M.load, M.cutoff_frame, M.fit_models, M.predict = keep; ok("20 fits when it's real", M.FITS == 20)
f = frame(2020, .5); d1, d2 = L.dealt(f, (2020, 4)), L.dealt(f, (2020, 4)); ok("the trial's deal: the same for both arms, inside a position, and it moves the results only", d1.equals(d2) and not np.allclose(d1.ros_pts, f.ros_pts) and np.allclose(d1.std_pts, f.std_pts) and np.allclose(d1.p_avail, f.p_avail) and all(np.allclose(sorted(d1.ros_pts[d1.position == p]), sorted(f.ros_pts[f.position == p])) for p in M.POS))
# what may start it
go = lambda *a, here=HERE: subprocess.run([sys.executable, "-W", "ignore", os.path.join(here, "lab.py"), *a], capture_output=True, text=True)
for a in ((), ("raw", "out"), ("raw", "out", "--reel"), ("raw", "out", "real")): r = go(*a); ok(f"refused: {a}", r.returncode != 0 and "--real" in r.stderr, r.stderr[-200:])
with tempfile.TemporaryDirectory() as T:
    g = pd.DataFrame([dict(game_type="REG", season=2026, week=w, home_team=a, away_team=b, home_score=h) for w, a, b, h in ((17, "AAA", "BBB", 20), (18, "BBB", "LA", None))]); f = os.path.join(T, "games.csv"); g.to_csv(f, index=False); r = go(T, T, "--real"); ok("a 2026 game without a score: it stops", r.returncode != 0 and "isn't final" in r.stderr, r.stderr[-300:])
    g.home_score = 20; g.to_csv(f, index=False); d = os.path.join(T, "r/scripts/backtests"); shutil.copytree(HERE, os.path.join(d, "ros_start"), ignore=shutil.ignore_patterns("__pycache__", "out")); [shutil.copy(os.path.join(HERE, "..", x), d) for x in ("season_final.py", "stamp.py")]; os.makedirs(os.path.join(T, "r/scripts/proj")); shutil.copy(M.__file__, os.path.join(T, "r/scripts/proj")); h = os.path.join(d, "ros_start"); z = pd.DataFrame(dict(team=["AAA", "BBB", "BBB", "LA"], week=[17, 17, 18, 18])); r = go(T, T, "--real", here=h); ok("RAW without the season's files: it stops", r.returncode != 0 and "stats_2026.csv isn't in" in r.stderr and "ep_2026.csv isn't in" in r.stderr, r.stderr[-300:]); z.rename(columns=dict(team="posteam")).to_csv(os.path.join(T, "ep_2026.csv"), index=False); z.to_csv(os.path.join(T, "stats_2026.csv"), index=False); r = go(T, T, "--real", here=h); ok("not in git: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
    z[:2].to_csv(os.path.join(T, "stats_2026.csv"), index=False); r = go(T, T, "--real"); ok("the games are final and the stats file stops at Week 17: it stops, and says so", r.returncode != 0 and "stats_2026.csv has nothing for 2 of 4 team games (BBB Week 18, LAR Week 18)" in r.stderr, r.stderr[-300:]); z.to_csv(os.path.join(T, "stats_2026.csv"), index=False)
    git = lambda *a: subprocess.run(["git", "-C", os.path.join(T, "r"), "-c", "user.name=x", "-c", "user.email=x@x", *a], capture_output=True); git("init", "-q"); git("add", "."); git("commit", "-qm", "x"); open(os.path.join(T, "r/scripts/proj/ros_model.py"), "a").write("\n#x\n"); r = go(T, T, "--real", here=h); ok("the model changed since: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
    os.makedirs(os.path.join(h, "out")); open(os.path.join(h, "out/run.txt"), "w").write("x"); r = go(T, T, "--real", here=h); ok("a second time: it stops", r.returncode != 0 and "runs once" in r.stderr, r.stderr[-300:])
print(f"{n - bad} of {n} passed"); sys.exit(bad > 0)
