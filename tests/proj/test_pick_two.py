"""build_pick_odds.py --two (Dec 30 2026): the pick-odds table on Prospects 2.0's label, on made-up men whose answer is known.
Run: python3 tests/proj/test_pick_two.py"""
import json, os, subprocess, sys, tempfile, unittest
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(ROOT, "scripts", "build_pick_odds.py")


def men():
    """per class: forty-six men who never play, and in front of them ten with a career each. (key, pos, [(year, games, points a game, first week)], starter, hit) under --two"""
    return [("both", "WR", [(1, 17, 14.5, 1), (3, 17, 13.6, 1)], "hit"),            # 14.05 averaged
            ("one", "WR", [(1, 17, 20.0, 1)], "bust"),                              # one good season: 10.0 averaged
            ("short", "RB", [(1, 6, 30.0, 1), (2, 17, 25.0, 1)], "starter"),        # six games count as nothing: 12.5
            ("back", "RB", [(1, 7, 14.0, 1), (2, 17, 14.0, 1)], "hit"),             # a back's mark is 14, not 15; seven games are enough
            ("late", "RB", [(2, 17, 14.0, 1), (4, 17, 30.0, 1)], "bust"),           # Year 4 isn't counted
            ("wk18", "WR", [(1, 17, 13.9, 2), (2, 17, 13.9, 2)], "starter"),        # weeks 2-18; Week 18's 40 points are left out
            ("qb", "QB", [(3, 17, 20.1, 1)], "hit"),                                # a quarterback's one best season (and a touchdown pass a game, 2 more points here)
            ("te", "TE", [(1, 17, 10.0, 1), (2, 17, 10.0, 1)], "hit"),              # 4 catches a game: half a point more each, 12.0
            ("qb7", "QB", [(1, 7, 25.0, 1), (2, 8, 14.5, 1)], "starter"),           # seven games don't count for a quarterback, eight do: 16.5
            ("qb20", "QB", [(1, 17, 18.0, 1)], "hit")]                              # 18.0 and the touchdown pass: 20.0


def make(d, last_class=2023, last_season=2025, extra=None):
    P, W = [], {y: [] for y in range(2011, last_season + 1)}
    for y in range(2011, last_class + 1):
        M = men() + [(f"no{i}", "WR", [], "bust") for i in range(46)] + (extra or [])
        for k, (key, pos, seas, _) in enumerate(M):
            gid = f"{y}-{key}"; P.append((y, 1 + k * 4 + (18 if pos == "RB" else 0), pos, gid, key))      # backs are moved up 18 picks: put back so the order is the list's
            for yr, g, ppg, w0 in seas:
                s = y + yr - 1
                if s > last_season: continue
                for w in range(w0, w0 + g): W[s].append((gid, s, w, "REG", 40.0 if w == 18 else ppg, 4 if pos == "TE" else 0, 1 if pos == "QB" else 0))
    pd.DataFrame(P, columns=["season", "pick", "position", "gsis_id", "pfr_player_name"]).to_csv(os.path.join(d, "draft_picks.csv"), index=False)
    for s, r in W.items(): pd.DataFrame(r or [("x", s, 1, "REG", 0.0, 0, 0)], columns=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "passing_tds"]).to_csv(os.path.join(d, f"stats_player_week_{s}.csv"), index=False)
    pd.DataFrame([("REG", s, 20) for s in W], columns=["game_type", "season", "home_score"]).to_csv(os.path.join(d, "games.csv"), index=False)


def run(d, *a): return subprocess.run([sys.executable, "-W", "ignore", SCRIPT, d, os.path.join(d, "o.json"), os.path.join(d, "o.txt"), *a], capture_output=True, text=True)


class Two(unittest.TestCase):
    def test_label(self):
        with tempfile.TemporaryDirectory() as d:
            make(d); r = run(d, "--two"); self.assertEqual(r.returncode, 0, r.stderr); o = json.load(open(os.path.join(d, "o.json")))
            self.assertEqual((o["classes"], o["definitions"]["hit"]), ([2011, 2023], dict(QB=20, WR=14, RB=14, TE=12))); n = 13; want = [x[3] for x in men()] + ["bust"] * 46
            for g, (a, b) in zip(o["audit"]["sfRaw"], [(0, 4), (4, 8), (8, 12)]):
                w = want[a:b]; self.assertEqual((g["n"], g["hit"], g["starter"]), (n * len(w), round(100 * w.count("hit") / len(w)), round(100 * w.count("starter") / len(w))), g)
            # without the flag: today's table, any completed season, classes from 2015
            r = run(d); self.assertEqual(r.returncode, 0, r.stderr); p = json.load(open(os.path.join(d, "o.json"))); self.assertEqual((p["classes"], p["definitions"]["hit"]["RB"]), ([2015, 2023], 15)); self.assertNotEqual(p["sf"], o["sf"])

    def test_shut(self):
        with tempfile.TemporaryDirectory() as d:
            # a class of 2024 that all hit: not counted unless it's named, and refused while its third season isn't over
            make(d, last_class=2024); r = run(d, "--two"); self.assertEqual(json.load(open(os.path.join(d, "o.json")))["classes"], [2011, 2023])
            r = run(d, "--two", "--last-class", "2024"); self.assertNotEqual(r.returncode, 0); self.assertIn("hasn't finished three seasons", r.stderr)
        with tempfile.TemporaryDirectory() as d:
            make(d, last_class=2024, last_season=2026); r = run(d, "--two", "--last-class", "2024"); self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(json.load(open(os.path.join(d, "o.json")))["classes"], [2011, 2024])


if __name__ == "__main__": unittest.main()
