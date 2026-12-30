"""Offline tests of the rest-of-season numbers (scripts/proj/ros_model.py, build_ros.py; Dec 22 2026). No network, made-up data.

  python3 tests/proj/test_ros.py            runs them (tests/site/fixtures/ros_avail.json must match the model)
  python3 tests/proj/test_ros.py --write    writes that fixture again, after the weights change (the page's csChance is checked against it)
"""
import io
import json
import os
import random
import sys
import tempfile
from contextlib import redirect_stdout

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "proj"))
import build_ros as B  # noqa: E402
import ros_model as M  # noqa: E402

FIX, COEF = os.path.join(ROOT, "tests/site/fixtures/ros_avail.json"), json.load(open(os.path.join(ROOT, "scripts/proj/ros_coef.json")))
n = bad = 0


def ok(name, cond, extra=""):
    global n, bad
    n += 1
    if not cond:
        bad += 1
        print("FAIL", name, extra)


# ---- the chance of playing each game, and the fixture the page is checked against
C, R = COEF["tags"], random.Random(22)
rows = [[p, round(R.uniform(.03, 1), 3), t, m, k, bye, again] for p in M.POS + ["K"] for t in ("", "IR", "PUP", "NFI", "Out", "Doubtful", "Sus", "Questionable") for m in (0, 2, 3, 5) for k in (0, 1, 2, 4, 9) for bye in (0, 1) for again in (0, 1) if R.random() < .3]
for r in rows:
    r.append(round(M.chance(C, *r[:5], bye=bool(r[5]), again=bool(r[6])), 9))
if "--write" in sys.argv:
    json.dump({"what": "tests/proj/test_ros.py --write: [position, chance before tags, tag, games missed so far, which game (0 = this week's), on a bye, may be back this week, ros_model.chance]", "inj": C, "rows": rows}, open(FIX, "w"))
F = json.load(open(FIX))
ok("the fixture is this model's", F["inj"] == C and all(abs(a[7] - b[7]) < 1e-9 and a[:7] == b[:7] for a, b in zip(F["rows"], rows)) and len(F["rows"]) == len(rows) > 600, "run with --write")
one = lambda pos, a, t, m, k, **kw: M.chance(C, pos, a, t, m, k, **kw)  # noqa: E731
ok("the next game: no tag > Questionable > ruled out > on IR", all(one(p, .8, "", 0, 1) > one(p, .8, "Questionable", 0, 1) > one(p, .8, "Out", 0, 1) > one(p, .8, "IR", 0, 1) == 0 for p in M.POS))
ok("Doubtful and suspended read as Out, PUP and NFI as IR", all(one(p, .7, "Doubtful", 1, k) == one(p, .7, "Out", 1, k) == one(p, .7, "Sus", 1, k) and one(p, .7, "PUP", 4, k) == one(p, .7, "IR", 4, k) == one(p, .7, "NFI-R", 4, k) for p in M.POS for k in (1, 3)))
ok("always between 0% and 100%", all(0 <= r[7] <= 1 for r in rows))
with tempfile.TemporaryDirectory() as t:      # J30: a team that has moved since. The schedule says OAK, the stat lines say LV
    cols = "player_id player_display_name position season week team opponent_team season_type attempts passing_yards passing_tds passing_interceptions carries rushing_yards rushing_tds targets receptions receiving_yards receiving_tds rushing_fumbles_lost receiving_fumbles_lost sack_fumbles_lost passing_2pt_conversions rushing_2pt_conversions receiving_2pt_conversions receiving_first_downs rushing_first_downs special_teams_tds".split()
    pd.DataFrame([dict({c: 1 for c in cols}, player_id=i, player_display_name=i, position="RB", season=2018, week=w, team=tm, opponent_team="KC", season_type="REG") for i, tm in (("a", "LV"), ("b", "KC")) for w in range(1, 11)]).to_csv(f"{t}/stats_2018.csv")
    pd.DataFrame([{"player_id": "a", "season": 2018, "week": 1, **{c: 1 for c in ("receptions_exp", "rec_yards_gained_exp", "rec_touchdown_exp", "rush_yards_gained_exp", "rush_touchdown_exp", "pass_yards_gained_exp", "pass_touchdown_exp", "pass_interception_exp")}}]).to_csv(f"{t}/ep_2018.csv")
    pd.DataFrame([dict(season=2018, game_type="REG", week=w, home_team=h, away_team=a) for w in range(1, 11) for h, a in (("OAK", "KC"), ("SD", "STL"))]).to_csv(f"{t}/games.csv")
    df_, tg_ = M.load(t, [2018]); f_ = M.cutoff_frame(df_, tg_, 2018, 6).set_index("pid")
    ok("a team that has moved since keeps its schedule, and its players their rows", set(tg_.team) == set(tg_.opp) == {"LV", "KC", "LAC", "LA"} and sorted(f_.index) == ["a", "b"] and f_.ros_team_games["a"] == 4 == f_.ros_games["a"] and f_.team_games_to["a"] == 6, f_[["ros_team_games", "ros_games"]].to_dict())
    pd.DataFrame([dict(season=2018, game_type="REG", week=w, home_team="XYZ", away_team="KC") for w in range(1, 11)]).to_csv(f"{t}/games.csv"); said = io.StringIO()
    with redirect_stdout(said): M.load(t, [2018])
    ok("a team with stat lines and no games on the schedule is named, not dropped without a word", "WARNING" in said.getvalue() and "(2018, 'LV')" in said.getvalue() and "'KC'" not in said.getvalue(), said.getvalue())
# what happened, written here by hand from the counts read before the test (PLAN_2.md): ruled out, 33% / 51% / 67% played 1 / 2 / 3 games later; on IR, one game past the minimum about 1 in 7
ok("ruled out: about a third are back for the next game, half for the one after, two thirds for the third", all(abs(one("WR", .95, "Out", 0, k) - v) < .06 for k, v in ((1, .33), (2, .51), (3, .67))), [one("WR", .95, "Out", 0, k) for k in (1, 2, 3)])
ok("IR: put on it this week, nobody for four games, then about 1 in 7 or fewer", [one("RB", .9, "IR", 0, k) for k in range(4)] == [0] * 4 and .05 < one("RB", .9, "IR", 0, 4) < .15)
ok("IR: two games missed before this week, two more to go; three or more, the next one", one("RB", .9, "IR", 2, 1) == 0 < one("RB", .9, "IR", 2, 2) == one("RB", .9, "IR", 3, 1) == one("RB", .9, "IR", 9, 1))
ok("IR on a bye: the off week isn't a game missed", one("RB", .9, "IR", 3, 0, bye=True) == 0 < one("RB", .9, "IR", 3, 1, bye=True) == one("RB", .9, "IR", 4, 0, bye=True))
ok("a tag from the last game: one game further along the same line, as on a bye", one("TE", .9, "Out", 0, 1, again=True) == one("TE", .9, "Out", 0, 2) and one("TE", .9, "Out", 0, 0, bye=True) == one("TE", .9, "Out", 0, 1))
ok("never above his chance with no tag", all(r[7] <= M.chance(C, r[0], r[1], "", 0, 0) + 1e-9 for r in rows if r[2] not in ("IR", "PUP", "NFI")))
ok("an old Questionable does nothing", one("QB", .8, "Questionable", 0, 1, again=True) == one("QB", .8, "", 0, 1))

# ---- a made-up league year: 4 teams, 3 seasons, one of them under way
rng = np.random.default_rng(7)
T = ["ANT", "BEE", "CAT", "DOG"]
PAIR = [[(0, 1), (2, 3)], [(0, 2), (1, 3)], [(0, 3), (1, 2)]]


def world(d, seasons, through, played_ahead=(), weeks=18):
    """stats, expected stats and the schedule; the last season has results through `through`, plus the teams in played_ahead one week more."""
    g = []
    for y in seasons:
        for wk in range(1, weeks + 1):
            for a, b in PAIR[wk % 3]:
                done = y < seasons[-1] or wk <= through or (wk == through + 1 and T[a] in played_ahead)
                g.append(dict(season=y, week=wk, game_type="REG", home_team=T[a], away_team=T[b], home_score=20 if done else np.nan, away_score=17 if done else np.nan, gameday=f"{y}-09-01"))
    g = pd.DataFrame(g)
    g.to_csv(f"{d}/games.csv", index=False)
    for y in seasons:
        s, e = [], []
        for r in g[(g.season == y) & g.home_score.notna()].itertuples():
            for tm, op in ((r.home_team, r.away_team), (r.away_team, r.home_team)):
                for pos, m in (("QB", 2), ("RB", 4), ("WR", 6), ("TE", 3)):
                    for i in range(m):
                        if rng.random() < .15 + .1 * i:
                            continue
                        k, base = f"{tm}-{pos}{i}", 1 / (1 + i)
                        x = lambda v: max(0, rng.normal(v * base, v * base * .3))  # noqa: E731
                        s.append(dict(player_id=k, player_display_name=k, position=pos, season=y, week=r.week, season_type="REG", team=tm, opponent_team=op, attempts=x(32) if pos == "QB" else 0,
                                      passing_yards=x(230) if pos == "QB" else 0, passing_tds=x(1.5) if pos == "QB" else 0, passing_interceptions=x(.8) if pos == "QB" else 0, carries=x(14) if pos == "RB" else x(3),
                                      rushing_yards=x(60) if pos == "RB" else x(10), rushing_tds=x(.4), targets=0 if pos == "QB" else x(7), receptions=0 if pos == "QB" else x(5), receiving_yards=0 if pos == "QB" else x(60),
                                      receiving_tds=0 if pos == "QB" else x(.4), rushing_fumbles_lost=0, receiving_fumbles_lost=0, sack_fumbles_lost=0, passing_2pt_conversions=0, rushing_2pt_conversions=0,
                                      receiving_2pt_conversions=0, receiving_first_downs=x(2), rushing_first_downs=x(2), special_teams_tds=0))
                        e.append(dict(player_id=k, season=y, week=r.week, receptions_exp=x(4), rec_yards_gained_exp=x(50), rec_touchdown_exp=x(.3), rush_yards_gained_exp=x(30), rush_touchdown_exp=x(.3),
                                      pass_yards_gained_exp=0, pass_touchdown_exp=0, pass_interception_exp=0))
        pd.DataFrame(s).to_csv(f"{d}/stats_{y}.csv", index=False)
        pd.DataFrame(e).to_csv(f"{d}/ep_{y}.csv", index=False)
    return g


def data_dir(d, season):
    """data/ beside the output, with a Sleeper id for all but one player, and one only the depth charts know."""
    os.makedirs(f"{d}/data/stats", exist_ok=True)
    ids = {r: str(1000 + i) for i, r in enumerate(sorted(set(pd.read_csv(f"{d}/stats_{season}.csv").player_id)))}
    P = {g: {"n": g, "pos": "WR", "rows": [], **({} if g in ("ANT-WR5", "BEE-TE2") else {"sl": s})} for g, s in ids.items()}
    json.dump({"players": P}, open(f"{d}/data/stats/{season}.json", "w"))
    json.dump({"teams": {"BEE": [["7777", "BEE-TE2", "TE", 1, "", "BEE-TE2"]]}}, open(f"{d}/data/depth-chart.json", "w"))
    return ids


def run(d, out="data/ros.json"):
    sys.argv = ["build_ros.py", d, f"{d}/{out}"]
    f = io.StringIO()
    with redirect_stdout(f):
        rc = B.main()
    return rc, f.getvalue()


floors, first, cuts = dict(B.FLOORS), M.FIRST, list(M.CUTOFFS)
B.FLOORS, M.FIRST = {p: 1 for p in M.POS}, 2015
B.FLOORS = dict(QB=6, RB=10, WR=14, TE=8)
with tempfile.TemporaryDirectory() as d:
    YS = [2015, 2016, 2017, 2018]
    g = world(d, YS, 8)
    ids = data_dir(d, 2018)
    rc, log = run(d)
    doc = json.load(open(f"{d}/data/ros.json"))
    ok("builds: this season, through the last week in the stats", rc == 0 and doc["season"] == 2018 and doc["through"] == 8 and doc["stats"] == M.OUT_STATS and doc["inj"] == COEF["tags"], log)
    ok("no player without a Sleeper id; one the depth charts know is kept", ids["ANT-WR5"] not in doc["players"] and "7777" in doc["players"] and len(doc["players"]) > 50, len(doc["players"]))
    ok("no leftover temporary file", not os.path.exists(f"{d}/data/ros.json.tmp"))
    ok("a starter's points a game are above a backup's", M.score(dict(zip(doc["stats"], doc["players"][ids["ANT-RB0"]]["pg"]))) > M.score(dict(zip(doc["stats"], doc["players"][ids["ANT-RB3"]]["pg"]))) + 3)
    st, sch = pd.read_csv(f"{d}/stats_2018.csv"), g[(g.season == 2018) & g.home_score.notna()]
    want = {p: int(sum(w > x.week.max() for w in sch[(sch.home_team == x.team.iloc[-1]) | (sch.away_team == x.team.iloc[-1])].week)) for p, x in st.sort_values("week").groupby("player_id")}
    got = {p: doc["players"][s]["miss"] for p, s in ids.items() if s in doc["players"]}
    ok("games missed in a row, counted again from the stats", all(got[p] == want[p] for p in got) and len(set(got.values())) > 1, [(p, got[p], want[p]) for p in got if got[p] != want[p]][:4])
    before = open(f"{d}/data/ros.json").read()

    # in the middle of a week: ANT and its opponent have played Week 9, the rest haven't. The others must not read as having missed a game
    ahead = [t for a, b in PAIR[9 % 3] for t in (T[a], T[b]) if T[a] == "ANT" or T[b] == "ANT"]
    rng = np.random.default_rng(7)
    g = world(d, YS, 8, played_ahead=ahead)
    clock = B.team_clock(g[g.season == 2018], 9)
    rest = [t for t in T if t not in ahead]
    ok("mid-week clock: the teams still to play stay on last week", all(clock[t]["k"] == 9 and clock[t]["games"] == 9 for t in ahead) and all(clock[t]["k"] == 8 and clock[t]["games"] == 8 for t in rest), clock)
    old = B.team_clock
    rc, log = run(d)
    mid = json.load(open(f"{d}/data/ros.json"))
    B.team_clock = lambda reg, k: {t: {"games": k, "last": k, "k": k, "weeks": list(range(1, k + 1))} for t in T}
    run(d)
    wrong = json.load(open(f"{d}/data/ros.json"))
    B.team_clock = old
    top = [ids[f"{t}-{p}0"] for t in rest for p in ("QB", "RB", "WR")]
    ok("mid-week: their starters' chances hold up, and fall without that clock (planted fault)", rc == 0 and np.mean([mid["players"][s]["avail"] - wrong["players"][s]["avail"] for s in top]) > .02, [(mid["players"][s]["avail"], wrong["players"][s]["avail"]) for s in top])

    # a bad build keeps the old file
    open(f"{d}/data/ros.json", "w").write(before)
    for name, change in (("too few players", lambda: B.FLOORS.update(WR=500)), ("a wild projection", lambda: setattr(B, "TOP_PPG", 3))):
        keep = dict(B.FLOORS), B.TOP_PPG
        change()
        rc, log = run(d)
        ok(f"{name}: exits 1 and keeps the old file", rc == 1 and "not written" in log and open(f"{d}/data/ros.json").read() == before, log)
        B.FLOORS, B.TOP_PPG = keep
    ok("the check itself: a missing number, a chance over 100%, no games-missed count, missing injury numbers", all(B.problems({**json.loads(before), **x}) for x in (
        {"players": {**json.loads(before)["players"], "1": {"pos": "WR", "team": "A", "avail": .5, "miss": 0, "pg": [1.0] * 12 + [float("nan")]}}}, {"players": {**json.loads(before)["players"], "1": {"pos": "WR", "team": "A", "avail": 1.2, "miss": 0, "pg": [1.0] * 13}}},
        {"players": {**json.loads(before)["players"], "1": {"pos": "WR", "team": "A", "avail": .5, "pg": [1.0] * 13}}}, {"inj": {}}, {"inj": {**C, "ir": []}})) and not B.problems(json.loads(before)))

with tempfile.TemporaryDirectory() as d:
    world(d, [2015, 2016, 2017], 3)
    data_dir(d, 2017)
    rc, log = run(d)
    ok("before Week 4 is in: writes nothing, exits 0", rc == 0 and not os.path.exists(f"{d}/data/ros.json") and "Week 4" in log, log)
    world(d, [2015, 2016, 2017], 18)
    rc, log = run(d)
    ok("season finished: writes nothing, exits 0", rc == 0 and not os.path.exists(f"{d}/data/ros.json") and "no regular-season games left" in log, log)
B.FLOORS, M.FIRST = floors, first

# ---- J31 (Dec 28 2026): the chance to play is the average of 20 fits, each on about half the player-seasons
r = np.random.default_rng(3)
tr = pd.DataFrame({"pid": [f"p{i % 300}" for i in range(900)], "season": [2016 + i // 300 for i in range(900)], "x": r.normal(size=900), "z": r.normal(size=900)})
y, X, Xn = (r.random(900) < 1 / (1 + np.exp(-tr.x))).astype(float).values, tr[["x", "z"]], pd.DataFrame(r.normal(size=(200, 2)), columns=["x", "z"])
inn = np.array([M.halves(p, s) for p, s in zip(tr.pid, tr.season)])
ok("20 fits a position, each on about half the player-seasons, no two alike", inn.shape == (900, 20) and all(.4 < v < .6 for v in inn.mean(0)) and all(.4 < (inn[:, a] == inn[:, b]).mean() < .6 for a in range(20) for b in range(a)), inn.mean(0))
ok("the draw goes by the player and the season alone (written down here by hand)", M.halves("00-0036322", 2025) == M.halves("00-0036322", 2025.0) != M.halves("00-0036322", 2024) and "".join(str(int(b)) for b in M.halves("p0", 2016)) == "1110010101" "1001101101", "".join(str(int(b)) for b in M.halves("p0", 2016)))
h = M.Halves(tr, X, y)
ok("their average is the chance", np.allclose(h.predict(Xn), np.mean([f.predict(Xn) for f in h.fits], axis=0)) and len(h.fits) == M.FITS and len({round(f.predict(Xn)[0], 9) for f in h.fits}) > 10)
gone = ((tr.pid == "p7") & (tr.season == 2017)).values
g2 = M.Halves(tr[~gone], X[~gone], y[~gone])
ok("one player-season less changes the fits he was in and no other", [bool(np.abs(a.predict(Xn) - b.predict(Xn)).max() > 0) for a, b in zip(h.fits, g2.fits)] == M.halves("p7", 2017))
ok("the same data gives the same numbers", np.array_equal(h.predict(Xn), M.Halves(tr, X, y).predict(Xn)))

# ---- the file on the site
p = os.path.join(ROOT, "data/ros.json")
if os.path.exists(p):
    doc = json.load(open(p))
    ok("data/ros.json passes the builder's own check and carries these weights", not B.problems(doc) and doc["inj"] == COEF["tags"], B.problems(doc)[:3])
print(f"{n - bad} of {n} rest-of-season checks passed")
sys.exit(1 if bad else 0)
