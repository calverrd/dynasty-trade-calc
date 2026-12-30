"""J80's own check: made-up backs with known answers. python check.py"""
import json, os, subprocess, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab as X
bad = n = 0
def ok(name, c, d=""):
    global bad, n
    n += 1; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {name}" + ("" if c else f"  [{d}]"))
g = lambda p, L, out=(), age=None, ask=(): X.group(p, L, set(out), age or {}, set(ask))
ok("first on the chart and healthy", g("a", ["a", "b"]) == "lead"); ok("next behind a starter who is out", g("b", ["a", "b"], "a") == "hurt" and g("c", ["a", "b", "c"], "ab") == "hurt"); ok("... but not the man behind him", g("c", ["a", "b", "c"], "a") == "rest")
ok("next behind a healthy starter: 26.5 is old, 26.4 and an unknown age aren't", g("b", ["a", "b"], (), {"a": 26.5}) == "old" and g("b", ["a", "b"], (), {"a": 26.4}) == "young" and g("b", ["a", "b"]) == "young")
ok("a hurt second man is skipped", g("c", ["a", "b", "c"], "b", {"a": 30}) == "old" and g("b", ["a", "b", "c"], "b") == "rest"); ok("third, off the chart, no chart", g("c", ["a", "b", "c"]) == "rest" and g("z", ["a", "b"]) == "rest" and g("a", []) == "rest"); ok("a hurt starter himself", g("a", ["a", "b"], "a") == "rest")
ok("a starter listed Questionable: his own group, whatever his age; the starter still first", g("b", ["a", "b"], (), {"a": 30}, "a") == "quest" and g("b", ["a", "b"], (), {}, "a") == "quest" and g("a", ["a", "b"], (), {}, "a") == "lead" and g("b", ["a", "b"], "a", {}, "a") == "hurt" and g("c", ["a", "b", "c"], (), {}, "b") == "rest")
with tempfile.TemporaryDirectory() as t:
    pd.DataFrame([dict(club_code=c, week=w, game_type=k, depth_team=d, depth_position=p, position=q, formation=f, gsis_id=i) for c, w, k, d, p, q, f, i in [("STL", 5, "REG", 2, "RB", "RB", "Offense", "b"), ("STL", 5, "REG", 1, "HB", "RB", "Offense", "a"), ("STL", 5, "REG", 1, "FB", "FB", "Offense", "f"), ("STL", 5, "REG", 1, "RB", "FB", "Offense", "f2"), ("STL", 5, "REG", 1, "RB", "RB", "Special Teams", "k2"), ("STL", 5, "REG", 1, "KR", "RB", "Special Teams", "k"), ("STL", 5, "REG", 3, "RB", "RB", "Offense", "a"), ("STL", 5, "WC", 1, "RB", "RB", "Offense", "z")]]).to_csv(f"{t}/dc_2014.csv", index=False)
    ok("a weekly chart: running backs of the offense, in order, each once, today's team code", X.charts(t, 2014, {}) == {("LA", 5): ["a", "b"]}, X.charts(t, 2014, {}))
    pd.DataFrame([dict(dt=d, team="LAR", pos_abb=p, pos_rank=k, gsis_id=i) for d, p, k, i in [("2025-10-01T07:00:00Z", "RB", 1, "a"), ("2025-10-04T07:00:00Z", "RB", 2, "a"), ("2025-10-04T07:00:00Z", "RB", 1, "b"), ("2025-10-06T07:00:00Z", "RB", 1, "c"), ("2025-10-04T07:00:00Z", "WR", 1, "w")]]).to_csv(f"{t}/dc_2025.csv", index=False)
    ok("a daily chart: the last one before kickoff", X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z", ("LA", 1): "2025-09-05T17:00:00Z"}) == {("LA", 5): ["b", "a"]}, X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z"}))
    pd.DataFrame([dict(game_type=k, report_status=s, gsis_id=i, week=w) for k, s, i, w in [("REG", "Out", "a", 5), ("REG", "Doubtful", "b", 5), ("REG", "Questionable", "c", 5), ("POST", "Out", "d", 19)]]).to_csv(f"{t}/injuries_2020.csv", index=False); pd.DataFrame([dict(game_type="REG", status=s, gsis_id=i, week=6) for s, i in [("RES", "e"), ("ACT", "f"), ("INA", "g")]]).to_csv(f"{t}/roster_weekly_2020.csv", index=False)
    ok("out: ruled out, doubtful, or on a reserve list; not questionable, not a game-day inactive", X.status(t, 2020) == ({("a", 5), ("b", 5), ("e", 6)}, {("c", 5)}), X.status(t, 2020))
# rows(): one made-up season through the whole of it. Two teams, 18 weeks; LA is off in Week 6. The backs: a the starter, b his backup, c the third, and 95 others elsewhere to fill the list
real = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
src = json.load(open(f"{real}/data/stats/2020.json"))["cols"]
def season(t, y, pts, charts, hurt=(), ask=()):
    os.makedirs(f"{t}/repo/data/stats"); os.makedirs(f"{t}/repo/scripts"); os.symlink(f"{real}/scripts/report", f"{t}/repo/scripts/report"); P = {}
    for pid, (tm, f) in pts.items():
        rw = []
        for w in range(1, 18):
            v = f(w)
            if v is None or (tm == "LAR" and w == 6): continue
            d = dict.fromkeys(src, 0); d.update(w=w, tm=tm, opp="SEA", snp=20, snpp=10. * (w % 4 + 1), car=5, xfp=float(w)); d["ry"] = round(10 * v); rw.append([d[k] for k in src])
        P[pid] = dict(pos="RB" if pid != "wr" else "WR", rows=rw)
    json.dump(dict(cols=src, weeks=17, players=P), open(f"{t}/repo/data/stats/{y}.json", "w")); pd.DataFrame([dict(gsis_id="a", birth_date="1990-01-01"), dict(gsis_id="b", birth_date="1998-01-01")]).to_csv(f"{t}/players.csv", index=False)
    pd.DataFrame([dict(season=y, game_type="REG", week=w, home_team="LA", away_team="SEA", gameday=f"{y}-10-{w:02d}", gametime="13:00") for w in range(1, 18) if w != 6] + [dict(season=y, game_type="REG", week=6, home_team="SEA", away_team="NYJ", gameday=f"{y}-10-06", gametime="13:00")]).to_csv(f"{t}/games.csv", index=False)
    pd.DataFrame([dict(club_code="LAR", week=w, game_type="REG", depth_team=k + 1, depth_position="RB", position="RB", formation="Offense", gsis_id=i) for w, L in charts.items() for k, i in enumerate(L)]).to_csv(f"{t}/dc_{y}.csv", index=False)
    pd.DataFrame([dict(game_type="REG", report_status=z, gsis_id=i, week=w) for i, w, z in [("zz", 1, "Out")] + [(i, w, "Out") for i, w in hurt] + [(i, w, "Questionable") for i, w in ask]]).to_csv(f"{t}/injuries_{y}.csv", index=False); pd.DataFrame([dict(game_type="REG", status="ACT", gsis_id="a", week=1)]).to_csv(f"{t}/roster_weekly_{y}.csv", index=False)
keep = (X.FIRST, X.LAST); X.FIRST = X.LAST = 2020
with tempfile.TemporaryDirectory() as t:
    pts = {f"o{i}": ("SEA", lambda w, i=i: 20 - .1 * i) for i in range(95)}; pts.update(a=("LAR", lambda w: 15. if w < 9 else None), b=("LAR", lambda w: float(w)), c=("LAR", lambda w: 1.), top=("LAR", lambda w: 40.), wr=("LAR", lambda w: .5)); ch = {w: ["a", "b", "c"] for w in range(1, 9)}; ch.update({w: ["b", "c"] for w in range(9, 18)})
    season(t, 2020, pts, ch, hurt=[("a", 8), ("b", 13)], ask=[("a", 5)]); F = X.rows(f"{t}/repo", t, t); at = lambda p, W: F[(F.pid == p) & (F.W == W)].iloc[0]
ok("rows(): his points are the next four weeks' alone, a team game", at("b", 8).pts == np.mean([9, 10, 11, 12]) and at("b", 5).pts == np.mean([7, 8, 9]) and at("b", 10).pts == 12.5, (at("b", 8).pts, at("b", 5).pts))
ok("... and the rest of the season's to Week 17", at("b", 8).ros == np.mean(range(9, 18)))
ok("rows(): his usage stops at the week just played", at("b", 8).x1 == 8 and abs(at("b", 8).x3 - 20 / 3) < 1e-9 and at("b", 8).x == np.mean([1, 2, 3, 4, 5, 7, 8]) and at("b", 8).tot == sum([1, 2, 3, 4, 5, 7, 8]) and at("b", 8).disc == 7 / 8, at("b", 8).to_dict())
ok("rows(): the chart and the injury list of his team's next game: the bye is skipped", at("b", 7).grp == "hurt" and at("b", 8).grp == "lead" and at("b", 4).grp == "quest" and at("b", 5).grp == "old" and at("c", 7).grp == "rest" and at("c", 8).grp == "old" or (at("b", 7).grp, at("b", 8).grp, at("b", 4).grp, at("b", 5).grp, at("c", 8).grp) == ("hurt", "lead", "quest", "old", "young"), [at("b", w).grp for w in (4, 5, 7, 8)])
ok("rows(): out himself, and weeks he missed", at("b", 12).out_ == 1 and at("b", 11).out_ == 0 and at("a", 11).missed == 3 and at("a", 8).missed == 0 and at("b", 6).missed == 0)
ok("rows(): only backs past the top 60 by points to date, receivers never", F.rk.min() == 61 and "top" not in set(F.pid) and "wr" not in set(F.pid) and "o0" not in set(F.pid) and F.groupby("W").size().max() == 99 - 60, F.groupby("W").size().to_dict())
X.FIRST, X.LAST = keep
with tempfile.TemporaryDirectory() as t: pd.DataFrame([dict(dt=d, team="LA", pos_abb="RB", pos_rank=1, gsis_id=i) for d, i in [("2025-10-05T07:00:00Z", "day"), ("2025-10-05T16:30:00Z", "late"), ("2025-10-05T18:00:00Z", "after")]]).to_csv(f"{t}/dc_2025.csv", index=False); G_ = pd.Series({"gameday": "2025-10-05", "gametime": "13:00"}); src_ = open(X.__file__).read(); ok("a kickoff at 1 pm Eastern is 17:00 UTC", 'int(h[:2]) + 4:02d' in src_ and X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z"}) == {("LA", 5): ["late"]})
# the looks: 10 seasons, 10 weeks, 44 backs; usage decides the points, then a place adds what the case says
S0, NS = 2016, 10; PL = ["lead"] * 4 + ["hurt"] * 4 + ["old"] * 8 + ["young"] * 8 + ["quest"] * 4 + ["rest"] * 16; K = len(PL)
r = np.random.default_rng(0); m = NS * 10 * K; F = pd.DataFrame(dict(y=np.repeat(np.arange(S0, S0 + NS), 10 * K), W=np.tile(np.repeat(np.arange(4, 14), K), NS), pid=[f"p{i % K}" for i in range(m)], grp=np.tile(PL, 10 * NS), missed=0, out_=0., rk=80.)); F["x"] = r.uniform(1, 9, m)
for c in ("x3", "x1"): F[c] = F.x + r.normal(0, .5, m)
F["over"], F["sn3"], F["sn1"], F["disc"], F["use"] = r.normal(0, 1, m), r.uniform(5, 60, m), r.uniform(5, 60, m), .8, F.x * .8; base = (F.x + r.normal(0, 1.5, m)).values; base2 = (F.x + r.normal(0, 1.5, m)).values
def more(add): return sum(np.where(F.grp == k, v if np.isscalar(v) else v[F.y.values - S0], 0) for k, v in add.items()) if add else 0
def run(G=None, ros=None, **add): G = F if G is None else G; return X.judge(G.assign(pts=base + more(add), ros=base2 + more(ros or {})))[0]
P_ = lambda q: [k for k, v in q.items() if v["passes"]]
q = run(); ok("nothing in it: nothing passes (a x1.15 for nothing only stirs the order)", not P_(q) and all(q[k]["says"] == "not shown" for k in ("lead", "hurt", "old")) and q["times"]["mean"] < 0, q); q = run(lead=2.); ok("+2 for a free starter: look 1 alone, at about its size", P_(q) == ["lead"] and abs(q["lead"]["mean"] - 2) < .35, q)
q = run(hurt=2.); ok("+2 behind a starter who is out: look 2, against young and rest (a Questionable's man isn't in the yardstick)", "hurt" in P_(q) and "lead" not in P_(q) and abs(run(quest=6.)["hurt"]["mean"] - run()["hurt"]["mean"]) < .75, q["hurt"])
ok("the yardstick is young and rest: raise them both and looks 1 and 2 sink by it", abs((lambda a, b: a["lead"]["mean"] - b["lead"]["mean"])(run(), run(young=3., rest=3.)) - 3) < .7 and run(young=6.)["lead"]["mean"] < run()["lead"]["mean"] - 1)
q = run(ros=dict(old=2.)); ok("look 3 reads the rest of the season, old against young alone", P_(q) == ["old"] and "old" not in P_(run(old=2.)) and "old" not in P_(run(ros=dict(old=2., young=2.))) and "old" in P_(run(ros=dict(old=2., rest=2.))), q["old"])
q = run(old=2., young=2., quest=2., hurt=2.); ok("the x1.15 is every next man's, whatever the starter: all four up, it helps the order", q["times"]["passes"] and q["times"]["top3"] > 0, q["times"])
t0_ = run()["times"]["mean"]; ok("... each of the four is in it, and the new starter isn't", all(run(**{k: 4.})["times"]["mean"] > t0_ + .004 for k in ("hurt", "old", "young", "quest")) and run(lead=4.)["times"]["mean"] < t0_, [run(**{k: 4.})["times"]["mean"] - t0_ for k in ("hurt", "old", "young", "quest", "lead")])
q = run(old=-2., hurt=-2., young=-2., quest=-2.); ok("worse: the wrong way", q["times"]["says"] == "THE WRONG WAY" and q["hurt"]["mean"] < 0 and run(hurt=-3.)["hurt"]["says"] == "THE WRONG WAY", (q["times"], q["hurt"]))
top_ = F.groupby(["y", "W"]).use.rank(ascending=False).values; b_ = base.copy(); mu = F.grp.isin(X.MULT).values; base = base + 2. * (mu & (top_ > 8)) - 9. * (mu & (top_ <= 6)); q = run(); base = b_; ok("the order helped but the top three lose: not passed, and it says why", q["times"]["lo"] > 0 and q["times"]["top3"] < 0 and not q["times"]["passes"] and "top three" in q["times"]["says"], q["times"])
one = np.zeros(NS); one[4] = 30; q = run(lead=one); ok("one season can't carry it", not q["lead"]["passes"] and q["lead"]["mean"] > 1, q["lead"]); sv = lambda k: np.where(np.arange(NS) < k, 4., -1.5); q = run(lead=sv(7)); ok("seven seasons of 10 aren't enough, eight are", not q["lead"]["passes"] and q["lead"]["up"] == 7 and run(lead=sv(8))["lead"]["passes"], q["lead"])
v = np.array([1., 1, 1, 1, 1, 1, 1, 1, 6, -1]); lo95 = v.mean() - 1.8331 * v.std(ddof=1) / 10 ** .5; z = X.verdict(v); ok("over 95% but under 98.75%: not shown; the mean alone never passes", lo95 > 0 > z["lo"] and z["up"] == 9 and not z["passes"] and z["says"] == "not shown", (lo95, z)); ok("the low end by hand", abs(X.verdict(np.arange(10.))["lo"] - (4.5 - 2.6850 * np.arange(10.).std(ddof=1) / 10 ** .5)) < .01, X.verdict(np.arange(10.)))
ok("six seasons are too few, seven will do", X.verdict([5, 5.1] * 3)["says"] == "TOO FEW SEASONS" and X.verdict([5, 5.1] * 3 + [5])["passes"] and X.verdict([5, 5.1] * 3 + [np.nan])["n"] == 6)
G = F.copy(); h = (G.y == 2016) & (G.grp == "hurt"); G.loc[h & (h.cumsum() > 4), "grp"] = "rest"; n9 = run(G)["hurt"]["n"]; G = F.copy(); G.loc[h & (h.cumsum() > 5), "grp"] = "rest"; ok("a season with four player-weeks of a place isn't one, with five it is", n9 == 9 and run(G)["hurt"]["n"] == 10, n9)
G = F.copy(); G.loc[G.grp == "lead", "missed"] = 2; ok("men who missed two games are left out", run(G)["lead"]["n"] == 0); G = F.copy(); G.loc[G.grp == "lead", "out_"] = 1.; ok("... and men who are out themselves", run(G)["lead"]["n"] == 0)
G = F.assign(pts=base, ros=base2); H_ = G.copy(); H_.loc[H_.index % 3 == 0, "out_"] = 1.; T1 = X.judge(H_)[1]; H_.loc[H_.out_ == 1, "pts"] = -500.; ok("the usage fit learns from the looks' own rows: men left out can't move it", np.allclose(X.judge(H_)[1].left, T1.left))
e = X.expect(F, base); ok("the usage fit never sees the season it's judged on", abs(np.corrcoef(e, base)[0, 1] - .84) < .06 and np.allclose(X.expect(F, np.where(F.y == 2018, 99., base))[(F.y == 2018).values], e[(F.y == 2018).values]), np.corrcoef(e, base)[0, 1])
w = X.deal(F, 1); k8 = (F.groupby(["y", "W"]).use.rank(ascending=False, method="first").values - 1) // 8; ok("the trial deals inside a week, among eight neighbours in usage", (k8[w] == k8).all() and sorted(w) == list(range(m)) and (F.y.values[w] == F.y).all() and (F.W.values[w] == F.W).all() and abs(F.use.values[w] - F.use).mean() < 1 and (w != np.arange(m)).mean() > .7)
# the real run: refused while the folder has an uncommitted change, or once its files are there (tried in a scratch repository, with an empty data folder, so nothing is read)
with tempfile.TemporaryDirectory() as t:
    G_ = lambda *q: subprocess.run(["git", "-C", t, "-c", "user.name=x", "-c", "user.email=x@users.noreply.github.com", *q], capture_output=True, text=True); os.makedirs(f"{t}/h"); [open(f"{t}/h/{f}", "w").write(open(os.path.join(HERE, f)).read()) for f in ("lab.py", "PLAN.md")]; G_("init"); go = lambda: subprocess.run([sys.executable, f"{t}/h/lab.py", t, t, t], capture_output=True, text=True).stderr
    a = go(); G_("add", "."); G_("commit", "-m", "x", "--no-gpg-sign"); b = go(); os.makedirs(f"{t}/h/out"); open(f"{t}/h/out/lab.txt", "w").write("x"); G_("add", "."); G_("commit", "-m", "y", "--no-gpg-sign"); c = go(); ok("a real run: not before the commit, not twice", "commit the plan" in a and "commit the plan" not in b and "commit the plan" in c, (a[-90:], b[-90:], c[-90:]))
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
