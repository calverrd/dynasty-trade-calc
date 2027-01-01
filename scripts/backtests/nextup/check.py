"""J104's self-test: made-up men with known answers. python check.py"""
import json, os, sys, tempfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab as X  # noqa: E402

bad = n = 0
def ok(name, c, d=""):
    global bad, n; n += 1; bad += not c; print(("ok   " if c else "FAIL ") + name + ("" if c else f"  [{d}]"))


L = [(1, "a"), (1, "b"), (2, "c"), (2, "d"), (3, "e")]; sn = dict(a=90, b=80, c=20, d=35, e=5)
ok("a regular has just gone out: the next man who isn't a regular, by level and then by recent snaps; the rest of the team is 'same'", X.place(L, {"a"}, sn, {"a", "b"}, {"a"}) == ({"d": "up"}, "same"), X.place(L, {"a"}, sn, {"a", "b"}, {"a"}))
ok("nobody out: the same man is 'calm', the others 'rest'", X.place(L, set(), sn, {"a", "b"}, set()) == ({"d": "calm"}, "rest")); ok("he is out too: the next one", X.place(L, {"a", "d"}, sn, {"a", "b"}, {"a"})[0] == {"c": "up"})
ok("first on the chart but no regular: he is the next man himself", X.place([(1, "x"), (2, "y")], set(), dict(x=40, y=10), set(), set())[0] == {"x": "calm"}); ok("no chart: nobody is next", X.place([], {"a"}, sn, {"a"}, {"a"}) == ({}, "same"))
with tempfile.TemporaryDirectory() as t:
    pd.DataFrame([dict(club_code=c, week=5, game_type="REG", depth_team=d, position=p, formation=f, gsis_id=i) for c, d, p, f, i in [("STL", 2, "WR", "Offense", "b"), ("STL", 1, "WR", "Offense", "a"), ("STL", 3, "WR", "Offense", "a"), ("STL", 1, "WR", "Special Teams", "k"), ("STL", 1, "TE", "Offense", "t")]]).to_csv(f"{t}/dc_2020.csv", index=False); ok("a weekly chart: his best level, offense only, one position, today's team code", X.charts(t, 2020, {}, "WR") == {("LA", 5): [(1, "a"), (2, "b")]}, X.charts(t, 2020, {}, "WR"))
    pd.DataFrame([dict(dt=d, team="LAR", pos_abb="WR", pos_rank=k, gsis_id=i) for d, k, i in [("2025-10-04T07:00:00Z", 2, "a"), ("2025-10-04T07:00:00Z", 1, "b"), ("2025-10-06T07:00:00Z", 1, "c")]]).to_csv(f"{t}/dc_2025.csv", index=False); ok("a daily chart: the last one before kickoff", X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z"}, "WR") == {("LA", 5): [(1, "b"), (2, "a")]})

# rows(): a made-up season. LA's receiver a plays every snap and goes out before Week 9; b is next on the chart, c third; 80 others fill the list
real = os.path.abspath(os.path.join(HERE, "..", "..", "..")); cols = json.load(open(f"{real}/data/stats/2020.json"))["cols"]
with tempfile.TemporaryDirectory() as t:
    os.makedirs(f"{t}/data/stats"); os.makedirs(f"{t}/scripts"); os.symlink(f"{real}/scripts/report", f"{t}/scripts/report"); P = {}
    men = {f"o{i}": ("SEA", "WR", 10., lambda w, i=i: 20 - .1 * i) for i in range(80)}; men.update(a=("LAR", "WR", 90., lambda w: 15. if w < 9 else None), b=("LAR", "WR", 20., lambda w: float(w) / 10), c=("LAR", "WR", 30., lambda w: .3), q=("LAR", "QB", 99., lambda w: 18.), r=("LAR", "RB", 50., lambda w: 9.))
    for i, (tm, pos, sp, f) in men.items():
        rw = []
        for w in range(1, 18):
            if f(w) is None or (tm == "LAR" and w == 6): continue
            z = dict.fromkeys(cols, 0); z.update(w=w, tm=tm, opp="SEA", snp=20, snpp=sp, xfp=float(w)); z["ry"] = round(100 * f(w)) / 10; rw.append([z[k] for k in cols])
        P[i] = dict(pos=pos, rows=rw)
    json.dump(dict(cols=cols, weeks=17, players=P), open(f"{t}/data/stats/2020.json", "w")); pd.DataFrame([dict(season=2020, game_type="REG", week=w, home_team="LA", away_team="SEA", gameday=f"2020-10-{w:02d}", gametime="13:00") for w in range(1, 18) if w != 6] + [dict(season=2020, game_type="REG", week=6, home_team="SEA", away_team="NYJ", gameday="2020-10-06", gametime="13:00")]).to_csv(f"{t}/games.csv", index=False)
    pd.DataFrame([dict(club_code="LAR", week=w, game_type="REG", depth_team=k + 1, position="WR", formation="Offense", gsis_id=i) for w in range(1, 18) for k, i in enumerate("abc" if w < 9 else "bc")]).to_csv(f"{t}/dc_2020.csv", index=False); pd.DataFrame([dict(game_type="REG", report_status="Out", gsis_id="a", week=9)]).to_csv(f"{t}/injuries_2020.csv", index=False); pd.DataFrame([dict(game_type="REG", status="RES", gsis_id="a", week=w) for w in range(10, 18)]).to_csv(f"{t}/roster_weekly_2020.csv", index=False)
    k = (X.FIRST, X.LAST); X.FIRST = X.LAST = 2020; F = X.rows(t, t, t); X.FIRST, X.LAST = k; at = lambda p, W: F[(F.pid == p) & (F.W == W)].iloc[0]
ok("rows(): before he goes out b is 'calm'; from then on 'up', and c 'same', though the chart has dropped the hurt man", at("b", 7).grp == "calm" and at("b", 8).grp == "up" and at("c", 8).grp == "same" and at("b", 9).grp == "up", [at("b", w).grp for w in (7, 8, 9)]); ok("... until the third of his team's games without him is over", at("b", 10).grp == "up" and at("b", 11).grp == "calm", [at("b", w).grp for w in (10, 11, 12)])
ok("rows(): the next four weeks' points alone, a team game, the bye skipped", abs(at("b", 8).pts - np.mean([.9, 1., 1.1, 1.2])) < 1e-9 and abs(at("b", 4).pts - np.mean([.5, .7, .8])) < 1e-9 and at("b", 5).grp == "calm", (at("b", 8).pts, at("b", 4).pts)); ok("rows(): usage stops at the week just played; no backs; past the line only", at("b", 8).x1 == 8 and at("b", 8).tot < .1 * sum(range(9)) and set(F.pos) == {"WR"} and F.rk.min() == 73, (set(F.pos), F.rk.min()))

# judge(): ten seasons; usage decides the points, then a place adds what the case says
r = np.random.default_rng(1); PL = ["up"] * 3 + ["same"] * 4 + ["calm"] * 8 + ["rest"] * 25; K = len(PL); m = 3 * 10 * 10 * K
G = pd.DataFrame(dict(pos=np.repeat(X.POS, 100 * K), y=np.tile(np.repeat(np.arange(2016, 2026), 10 * K), 3), W=np.tile(np.repeat(np.arange(4, 14), K), 30), pid=[f"p{i % K}" for i in range(m)], tm="LA", grp=np.tile(PL, 300), missed=0, out_=0., reg=False, chart=True, rk=99.)); G["x"] = r.uniform(1, 9, m)
for c in ("x3", "x1"): G[c] = G.x + r.normal(0, .5, m)
G["over"], G["sn3"], G["sn1"], G["disc"], G["use"] = r.normal(0, 1, m), r.uniform(5, 55, m), r.uniform(5, 55, m), .8, G.x * .8; base = (G.x + r.normal(0, 1.5, m)).values
run = lambda g=G, **add: X.judge(g.assign(pts=base + sum(np.where((g.grp == k) & (g.pos == "WR"), v if np.isscalar(v) else v[g.y.values - 2016], 0.) for k, v in add.items())))[0]
q = run(); ok("nothing in it: nothing passes", not any(v["passes"] for v in q.values()), q); q = run(up=1.); ok("+1 at one position: that look alone, at its size", q["WR"]["passes"] and abs(q["WR"]["mean"] - 1) < .25 and not q["QB"]["passes"] and not q["TE"]["passes"], q); ok("the yardstick is the teams with nobody out: raising them sinks it, raising a team-mate's points doesn't", run(calm=2., rest=2.)["WR"]["mean"] < -1.4 and abs(run(same=2.)["WR"]["mean"] - run()["WR"]["mean"]) < .35, run(same=2.)["WR"])
ok("worse: the wrong way", run(up=-1.)["WR"]["says"] == "THE WRONG WAY"); ok("seven seasons of ten aren't enough, eight are", not run(up=np.where(np.arange(10) < 7, 3., -.4))["WR"]["passes"] and run(up=np.where(np.arange(10) < 8, 3., -.2))["WR"]["passes"]); g = G.copy(); g.loc[g.grp == "up", "reg"] = True; ok("a regular is never the free man", run(g)["WR"]["n"] == 0)
w = X.deal(G, 3); k8 = (G.groupby(["pos", "y", "W"]).use.rank(ascending=False, method="first").values - 1) // 8; ok("a trial: inside a week and position, among eight neighbours in usage, and nobody keeps his own points", (k8[w] == k8).all() and (w != np.arange(m)).all() and sorted(w) == list(range(m)) and (G.pos.values[w] == G.pos).all()); g = G.iloc[:13]; w = X.deal(g, 3); ok("... a short last group too", sorted(w) == list(range(13)) and (w != np.arange(13)).all(), w)
print(f"\n{n - bad} of {n} passed"); sys.exit(bool(bad))
