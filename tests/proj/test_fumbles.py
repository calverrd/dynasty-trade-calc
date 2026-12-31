"""scripts/build_stats.py, who lost the fumble and touchdowns on his own team's fumble (Dec 31 2026, the facts check: Baker Mayfield's 2026 Week 8 had Bucky Irving's lost fumble).

The whole builder on made-up nflverse files (test_two_way.py's way), one season being played, one play a week:
  1 one man fumbles, the other team has it: his;                       2 one man fumbles, his team has it: nobody's;
  3 A gets his own back, B loses the next one: B's (the fault: A's);    4 A loses it, the defender who has it fumbles it back: A's;
  5 A gets his own back, B's goes out of the end zone: B's;             6 A and B, each time their own team has it: nobody's;
  7 A loses one on one play and gets his own back on another where B loses: one each.
Then the touchdowns: on his own team's fumble (counted), on the other team's (special teams: not his), and a game with nothing else in it is kept.
Fails on the builder before the fix: A has B's lost fumbles, and there is no "frtd".
Usage: python3 tests/proj/test_fumbles.py          (BUILD_STATS=path runs another copy of the builder)
"""
import gzip, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT = os.environ.get("BUILD_STATS") or os.path.join(ROOT, "scripts", "build_stats.py")
WEEKS = range(1, 8)
#        week, nflverse's fumble_lost, first fumbler, his team, who got it, second fumbler, his team, who got it
PLAYS = [(1, 1, "A", "JAX", "TEN", "", "", ""), (2, 0, "A", "JAX", "JAX", "", "", ""), (3, 1, "A", "JAX", "JAX", "B", "JAX", "TEN"), (4, 1, "A", "JAX", "TEN", "X", "TEN", "JAX"),
         (5, 1, "A", "JAX", "JAX", "B", "JAX", ""), (6, 0, "A", "JAX", "JAX", "B", "JAX", "JAX"), (7, 1, "A", "JAX", "TEN", "", "", ""), (7, 1, "A", "JAX", "JAX", "B", "JAX", "TEN")]


def build():
    with tempfile.TemporaryDirectory() as d:
        raw, out = os.path.join(d, "raw"), os.path.join(d, "out"); os.makedirs(raw)
        def put(name, head, rows=()):
            with (gzip.open if name.endswith(".gz") else open)(os.path.join(raw, name), "wt") as f: f.write(head + "\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
        put("games.csv", "season,game_type,week,home_team,away_team,home_score,away_score", [(2026, "REG", w, "JAX", "TEN", 20, 17) for w in WEEKS] + [(2026, "REG", 8, "JAX", "TEN", "", "")])
        put("players.csv", "gsis_id,pfr_id,position,display_name,rookie_season,draft_pick", [(k, "p" + k, "WR", "Player " + k, 2025, 2) for k in "ABZ"]); put("db_playerids.csv", "gsis_id,sleeper_id")
        stat = "player_id,player_display_name,position,team,opponent_team,week,season_type,targets,receptions,receiving_yards,fumble_recovery_own,fumble_recovery_opp,fumble_recovery_tds"
        #                                                    B scores on his own team's fumble in Week 2, on the other team's in Week 4; Z's Week 1 is that touchdown and nothing else
        put("stats_player_week_2026.csv", stat, [(m, "Player " + m, "WR", "JAX", "TEN", w, "REG", 5, 3, 40, int((m, w) == ("B", 2)), int((m, w) == ("B", 4)), int((m, w) in (("B", 2), ("B", 4)))) for m in "AB" for w in WEEKS]
            + [("Z", "Player Z", "WR", "JAX", "TEN", 1, "REG", 0, 0, 0, 1, 0, 1), ("Z", "Player Z", "WR", "JAX", "TEN", 2, "REG", 0, 0, 0, 0, 0, 0)]); put("stats_player_week_2025.csv", stat)
        sh = "pfr_player_id,player,position,team,opponent,week,game_type,offense_snaps,offense_pct"
        put("snap_counts_2026.csv", sh, [("p" + m, "Player " + m, "WR", "JAX", "TEN", w, "REG", 30, .5) for m in "AB" for w in WEEKS] + [("pZ", "Player Z", "WR", "JAX", "TEN", w, "REG", 0, 0) for w in (1, 2)]); put("snap_counts_2025.csv", sh)
        put("play_by_play_2026.csv.gz", "game_id,play_id,week,season_type,yards_gained,pass_touchdown,rush_touchdown,passer_player_id,receiver_player_id,rusher_player_id,qb_dropback,fumble,fumble_lost,"
            "fumbled_1_player_id,fumbled_1_team,fumble_recovery_1_team,fumbled_2_player_id,fumbled_2_team,fumble_recovery_2_team", [("g", i, w, "REG", 5, 0, 0, "", "", "", 0, 1, lost, *r) for i, (w, lost, *r) in enumerate(PLAYS)])
        put("ep_weekly_2026.csv", "player_id,week,posteam,position,total_fantasy_points_exp"); put("stats_team_week_2026.csv", "season_type,week,team,passing_yards,sack_yards_lost,rushing_yards")
        r = subprocess.run([sys.executable, SCRIPT, raw, out], capture_output=True, text=True, env={**os.environ, "https_proxy": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9"})
        if r.returncode: raise AssertionError(r.stdout[-1500:] + r.stderr[-1500:])
        with open(os.path.join(out, "2026.json"), encoding="utf-8") as f: j = json.load(f)
        at = {k: i for i, k in enumerate(j["cols"])}
        return {i: {k: {x[0]: x[at[k]] if k in at else None for x in p["rows"]} for k in ("fum", "fl", "frtd")} for i, p in j["players"].items()}


class Fumbles(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p = build()

    def test_who_lost_it(self):
        self.assertEqual([self.p["A"]["fl"][w] for w in WEEKS], [1, 0, 0, 1, 0, 0, 1])
        self.assertEqual([self.p["B"]["fl"][w] for w in WEEKS], [0, 0, 1, 0, 1, 0, 1])

    def test_every_fumble_still_counts(self):
        self.assertEqual([self.p["A"]["fum"][w] for w in WEEKS], [1, 1, 1, 1, 1, 1, 2]); self.assertEqual([self.p["B"]["fum"][w] for w in WEEKS], [0, 0, 1, 0, 1, 1, 1])

    def test_touchdown_on_his_own_teams_fumble(self):
        self.assertEqual([self.p["B"]["frtd"][w] for w in WEEKS], [0, 1, 0, 0, 0, 0, 0]); self.assertEqual(set(self.p["A"]["frtd"].values()), {0})

    def test_a_game_with_only_that_touchdown_stays(self): self.assertEqual(self.p["Z"]["frtd"], {1: 1})


if __name__ == "__main__":
    unittest.main()
