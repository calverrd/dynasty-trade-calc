"""J84's own checks: python3 -W ignore check_jan2026.py   (no real 2026 row is read)"""
import json, os, shutil, subprocess, sys, tempfile
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import jan2026 as J
n = bad = 0
def ok(m, c, x=""):
    global n, bad; n += 1; bad += not c; print(("ok   " if c else "FAIL ") + m + ("" if c else f" :: {x}"))
# the verdict: each line of the rule, from both sides
for d, b, r, w in ((.34, .68, .0, "holds"), (.34, .68, -.01, "unclear"), (.33, .68, .5, "unclear"), (.01, .68, .5, "unclear"), (0, .68, .5, "no"), (-.2, .68, .5, "no"), (.9, .68, .1, "holds")): ok(f"lead {d}, on file {b}, points {r}: {w}", J.verdict(d, b, r) == w, J.verdict(d, b, r))
def made(lead26, real26, weeks=8):
    y = list(range(2016, 2027)); f = pd.DataFrame(dict(lead=[.6] * 10 + [lead26], real=[.5] * 10 + [real26], own=1.7, was=1.0, weeks=[8] * 10 + [weeks], men=240, later=.9), index=pd.Index(y, name="y")); f.attrs["up"] = pd.Series(6, index=y); return f
def told(f, season=2026):
    L = []; J.report(dict(moves=f), season, L.append); return L[0]
ok("the average is the ten seasons', not 2026's: 0.31 of 0.60 holds up", "HOLDS UP" in told(made(.31, .1)) and "DOESN'T" not in told(made(.31, .1)), told(made(.31, .1))); ok("0.29 isn't clear", "NOT CLEAR" in told(made(.29, .1))); ok("points scored lower isn't clear", "NOT CLEAR" in told(made(.9, -.1))); ok("below 0 doesn't", "DOESN'T HOLD UP" in told(made(-.1, .4)))
ok("it says the eleven together", "with 2026 in, +0.54, above 0 in 10 of 11" in told(made(-.05, .1)), told(made(-.05, .1)))
try: told(made(.5, .1, 7)); ok("a season with a week missing stops it", False)
except AssertionError: ok("a season with a week missing stops it", True)
# the lists are the ones on file: the ten seasons again, off the labs' own code
repo = os.path.abspath(os.path.join(HERE, "../../..")); o = J.run(repo, 2025); m, q = o["moves"], o["qbs"]
ok("ten seasons, eight weeks each, both lists", all(list(f.index) == list(range(2016, 2026)) and (f.weeks == 8).all() for f in o.values())); ok("the lead on file: +0.68 (look 13's +1.715 less +1.04)", abs(m.lead.mean() - .68) < .006 and abs(m.own.mean() - 1.715) < .001, (m.lead.mean(), m.own.mean())); ok("quarterbacks: look 7's +0.755", abs(q.lead.mean() - .755) < .001, q.lead.mean())
e = J.run(repo, 2024); ok("a season's numbers don't depend on the last one read", all((e[k].lead - o[k].lead[e[k].index]).abs().max() < 1e-9 for k in e) and 2025 not in e["moves"].index)
import builtins; ok("the files read as they are again", builtins.open(os.path.join(HERE, "lab.py")).read().count("2016, 2025, range(5, 14)") == 1)
# what may start it
go = lambda *a, here=HERE: subprocess.run([sys.executable, "-W", "ignore", os.path.join(here, "jan2026.py"), *a], capture_output=True, text=True)
for a in ((), (repo,), (repo, "--practice", "2026"), (repo, "--practice", "2015"), (repo, "--real"), (repo, "--reel", "x.csv"), (repo, "--power", "2026")): r = go(*a); ok(f"refused: {' '.join(a[1:]) or 'nothing'}", r.returncode != 0 and "lead" not in r.stdout.replace(J.__doc__, ""), r.stdout[-200:])
with tempfile.TemporaryDirectory() as T:
    g = pd.DataFrame([dict(game_type="REG", season=2026, week=w, home_team=a, away_team=b, home_score=h) for w, a, b, h in ((17, "AAA", "BBB", 20), (18, "BBB", "LA", None))]); f = os.path.join(T, "games.csv"); g.to_csv(f, index=False); r = go(repo, "--real", f); ok("a game without a score: it stops", r.returncode != 0 and "isn't final" in r.stderr, r.stderr[-300:])
    g.home_score = 20; g.to_csv(f, index=False); d = os.path.join(T, "r/scripts/backtests"); os.makedirs(d); [shutil.copytree(os.path.join(HERE, "..", x), os.path.join(d, x), ignore=shutil.ignore_patterns("__pycache__")) for x in ("usage_moves",)]; [shutil.copy(os.path.join(HERE, "..", x), d) for x in ("season_final.py", "stamp.py")]; os.makedirs(os.path.join(T, "r/scripts/report")); shutil.copy(os.path.join(repo, "scripts/report/build_report.py"), os.path.join(T, "r/scripts/report"))
    page = lambda ws: (os.makedirs(os.path.join(T, "nothing/data/stats"), exist_ok=True), json.dump(dict(cols=["w", "tm"], players=dict(p=dict(rows=[[w, t] for w, t in ((17, "AAA"), (17, "BBB"), (18, "BBB"), (18, "LAR")) if w in ws]))), open(os.path.join(T, "nothing/data/stats/2026.json"), "w")))
    page((17,)); r = go(os.path.join(T, "nothing"), "--real", f); ok("the games are final and the page's stats stop at Week 17: it stops, and says so", r.returncode != 0 and "data/stats/2026.json has nothing for 2 of 4 team games (BBB Week 18, LAR Week 18)" in r.stderr, r.stderr[-300:]); page((17, 18))
    h = os.path.join(d, "usage_moves"); r = go(os.path.join(T, "nothing"), "--real", f, here=h); ok("not in git: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
    git = lambda *a: subprocess.run(["git", "-C", os.path.join(T, "r"), "-c", "user.name=x", "-c", "user.email=x@x", *a], capture_output=True); git("init", "-q"); git("add", "."); git("commit", "-qm", "x"); open(os.path.join(h, "lab2.py"), "a").write("\n#x\n"); r = go(os.path.join(T, "nothing"), "--real", f, here=h); ok("a lab file changed since: it stops", r.returncode != 0 and "commit the plan" in r.stderr, r.stderr[-300:])
    open(os.path.join(h, "out/jan2026.txt"), "w").write("x"); r = go(os.path.join(T, "nothing"), "--real", f, here=h); ok("a second time: it stops", r.returncode != 0 and "runs once" in r.stderr, r.stderr[-300:])
print(f"{n - bad} of {n} passed"); sys.exit(bad > 0)
