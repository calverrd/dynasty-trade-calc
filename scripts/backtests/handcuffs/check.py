"""J80's own check: made-up backs with known answers. python check.py"""
import os, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab as X
bad = n = 0
def ok(name, c, d=""):
    global bad, n
    n += 1; bad += not c; print(f"{'ok  ' if c else 'FAIL'} {name}" + ("" if c else f"  [{d}]"))
g = lambda p, L, out=(), age=None: X.group(p, L, set(out), age or {})
ok("first on the chart and healthy", g("a", ["a", "b"]) == "lead"); ok("next behind a starter who is out", g("b", ["a", "b"], "a") == "hurt" and g("c", ["a", "b", "c"], "ab") == "hurt"); ok("... but not the man behind him", g("c", ["a", "b", "c"], "a") == "rest")
ok("next behind a healthy starter: 26.5 is old, 26.4 and an unknown age aren't", g("b", ["a", "b"], (), {"a": 26.5}) == "old" and g("b", ["a", "b"], (), {"a": 26.4}) == "young" and g("b", ["a", "b"]) == "young")
ok("a hurt second man is skipped", g("c", ["a", "b", "c"], "b", {"a": 30}) == "old" and g("b", ["a", "b", "c"], "b") == "rest"); ok("third, off the chart, no chart", g("c", ["a", "b", "c"]) == "rest" and g("z", ["a", "b"]) == "rest" and g("a", []) == "rest"); ok("a hurt starter himself", g("a", ["a", "b"], "a") == "rest")
with tempfile.TemporaryDirectory() as t:
    pd.DataFrame([dict(club_code=c, week=w, game_type=k, depth_team=d, depth_position=p, position=q, formation=f, gsis_id=i) for c, w, k, d, p, q, f, i in [("STL", 5, "REG", 2, "RB", "RB", "Offense", "b"), ("STL", 5, "REG", 1, "HB", "RB", "Offense", "a"), ("STL", 5, "REG", 1, "FB", "FB", "Offense", "f"), ("STL", 5, "REG", 1, "KR", "RB", "Special Teams", "k"), ("STL", 5, "REG", 3, "RB", "RB", "Offense", "a"), ("STL", 5, "WC", 1, "RB", "RB", "Offense", "z")]]).to_csv(f"{t}/dc_2014.csv", index=False)
    ok("a weekly chart: running backs of the offense, in order, each once, today's team code", X.charts(t, 2014, {}) == {("LA", 5): ["a", "b"]}, X.charts(t, 2014, {}))
    pd.DataFrame([dict(dt=d, team="LAR", pos_abb=p, pos_rank=k, gsis_id=i) for d, p, k, i in [("2025-10-01T07:00:00Z", "RB", 1, "a"), ("2025-10-04T07:00:00Z", "RB", 2, "a"), ("2025-10-04T07:00:00Z", "RB", 1, "b"), ("2025-10-06T07:00:00Z", "RB", 1, "c"), ("2025-10-04T07:00:00Z", "WR", 1, "w")]]).to_csv(f"{t}/dc_2025.csv", index=False)
    ok("a daily chart: the last one before kickoff", X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z", ("LA", 1): "2025-09-05T17:00:00Z"}) == {("LA", 5): ["b", "a"]}, X.charts(t, 2025, {("LA", 5): "2025-10-05T17:00:00Z"}))
    pd.DataFrame([dict(game_type=k, report_status=s, gsis_id=i, week=w) for k, s, i, w in [("REG", "Out", "a", 5), ("REG", "Doubtful", "b", 5), ("REG", "Questionable", "c", 5), ("POST", "Out", "d", 19)]]).to_csv(f"{t}/injuries_2020.csv", index=False); pd.DataFrame([dict(game_type="REG", status=s, gsis_id=i, week=6) for s, i in [("RES", "e"), ("ACT", "f"), ("INA", "g")]]).to_csv(f"{t}/roster_weekly_2020.csv", index=False)
    ok("out: ruled out, doubtful, or on a reserve list; not questionable, not a game-day inactive", X.status(t, 2020) == {("a", 5), ("b", 5), ("e", 6)}, X.status(t, 2020))
# the looks: 13 seasons, 10 weeks, 40 backs; usage decides the points, then a place adds what the case says
r = np.random.default_rng(0); m = 13 * 10 * 40; F = pd.DataFrame(dict(y=np.repeat(np.arange(2013, 2026), 400), W=np.tile(np.repeat(np.arange(4, 14), 40), 13), pid=[f"p{i % 40}" for i in range(m)], grp=np.tile(["lead"] * 4 + ["hurt"] * 4 + ["old"] * 8 + ["young"] * 8 + ["rest"] * 16, 130), missed=0, out_=0., rk=80.)); F["x"] = r.uniform(1, 9, m)
for c in ("x3", "x1"): F[c] = F.x + r.normal(0, .5, m)
F["over"], F["sn3"], F["sn1"], F["disc"], F["use"] = r.normal(0, 1, m), r.uniform(5, 60, m), r.uniform(5, 60, m), .8, F.x * .8; F["ros"] = 0.; base = (F.x + r.normal(0, 1.5, m)).values
def run(**add): return X.judge(F, base + sum(np.where(F.grp == k, v if np.isscalar(v) else v[F.y.values - 2013], 0) for k, v in add.items()))[0]
q = run(); ok("nothing in it: nothing passes", not any(v["passes"] for v in q.values()), q); q = run(lead=2.); ok("+2 for a free starter: look 1 alone, at about its size", [k for k, v in q.items() if v["passes"]] == ["lead"] and abs(q["lead"]["mean"] - 2) < .35, q)
q = run(hurt=2., old=2., young=2.); ok("+2 for every next man: the starter's age adds nothing", not q["old"]["passes"], q["old"]); q = run(old=2.); ok("+2 behind old starters: look 3, and the x1.15 helps the order", q["old"]["passes"] and q["times"]["passes"] and q["times"]["top3"] > 0, q)
q = run(old=-2., hurt=-2.); ok("worse: neither, and the x1.15 hurts", not q["old"]["passes"] and not q["hurt"]["passes"] and q["times"]["mean"] < 0, q)
one = np.zeros(13); one[4] = 30; q = run(lead=one); ok("one season can't carry it", not q["lead"]["passes"] and q["lead"]["mean"] > 1, q["lead"]); nine = np.where(np.arange(13) < 9, 4., -.5); q = run(lead=nine); ok("nine seasons of 13 aren't enough, ten are", not q["lead"]["passes"] and q["lead"]["up"] == 9 and run(lead=np.where(np.arange(13) < 10, 4., -.5))["lead"]["passes"], q["lead"])
G = F.copy(); G.loc[G.grp == "lead", "missed"] = 2; ok("men who missed two games are left out", np.isnan(X.judge(G, base)[0]["lead"]["mean"])); e = X.expect(F, base); ok("the usage fit never sees the season it's judged on", abs(np.corrcoef(e, base)[0, 1] - .84) < .06 and np.allclose(X.expect(F, np.where(F.y == 2015, 99., base))[(F.y == 2015).values], e[(F.y == 2015).values]), np.corrcoef(e, base)[0, 1])
w = X.deal(F, 1); ok("the trial deals inside a week, among eight neighbours in usage", sorted(w) == list(range(m)) and (F.y.values[w] == F.y).all() and (F.W.values[w] == F.W).all() and abs(F.use.values[w] - F.use).mean() < 1 and (w != np.arange(m)).mean() > .7)
print(f"{n - bad} of {n} passed"); raise SystemExit(bad > 0)
