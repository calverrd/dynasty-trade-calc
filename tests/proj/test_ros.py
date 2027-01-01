"""Offline tests of the rest-of-season numbers (scripts/proj/ros_model.py; Dec 22 2026). The site's number is built in redraft/ since the sites are one (redraft/tests/proj/test_ros_build.py). No network, made-up data.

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

print(f"{n - bad} of {n} rest-of-season checks passed")
sys.exit(1 if bad else 0)
