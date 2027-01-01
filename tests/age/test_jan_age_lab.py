"""Unit tests for scripts/backtests/jan_age/jan_age_lab.py (J2 / J4, staged Dec 18 2026) on synthetic seasons.
Nothing here reads nflverse or scores a real season."""
import importlib.util, os, subprocess, sys, tempfile, unittest

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
spec = importlib.util.spec_from_file_location("jal", os.path.join(ROOT, "scripts/backtests/jan_age/jan_age_lab.py"))
JL = importlib.util.module_from_spec(spec); spec.loader.exec_module(JL)
NL = JL.NL


def synth(pos, seed=8, seasons=range(1999, 2012), n=60):
    rng = np.random.default_rng(seed); rows, births = [], []
    for i in range(n):
        pid = f"{pos}{i}"; born = 1980 + int(rng.integers(0, 15)); births.append((pid, f"{born}-02-01"))
        lvl = rng.normal(12.5, 3)
        for s in seasons:
            base = lvl - 0.8 * max(s - born - 29, 0) + rng.normal(0, 2)
            gp = int(rng.integers(6, 18))
            for w in range(1, gp + 1):
                f = max(base + rng.normal(0, 4), 0)
                rows.append(dict(player_id=pid, player_display_name=pid, position=pos, season=s, week=w, season_type="REG",
                                 fantasy_points_ppr=f, receptions=f / 3, receiving_yards=f * 4, rushing_yards=0.0, passing_tds=0.0))
    return pd.DataFrame(rows), pd.DataFrame(births, columns=["gsis_id", "birth_date"])


class TestPartialSeasons(unittest.TestCase):
    def test_first_g_games_and_the_outcome(self):
        wk, pl = synth("WR")
        ss = NL.season_table(wk, pl, "WR")
        R = JL.partial_rows(wk, ss, 12.0, 2001, 2010, 9)
        r = R.iloc[0]
        g = wk[(wk.player_id == r.player_id) & (wk.season == r.season)].sort_values("week").head(9)
        self.assertAlmostEqual(r.x_ppg, g.fantasy_points_ppr.sum() / 9)
        self.assertTrue((R.x_ppg >= 12).all() and (R.g == 9).all())
        nxt = ss[(ss.player_id == r.player_id) & (ss.season == r.season + 1)]
        self.assertEqual(r.y, int(len(nxt) and nxt.gp.iloc[0] >= 8 and nxt.ppg.iloc[0] >= 12))


class TestTable(unittest.TestCase):
    def test_cells_recounted_without_the_scored_season(self):
        tab = {"med": 14.4, "ages": [26, 28, 30, 31, 32], "top": [[1, 2]] * 6, "bot": [[1, 2]] * 6}
        B = pd.DataFrame(dict(season=[2000, 2000, 2001, 2001], age=[25, 25, 25, 25], ppg=[15, 15, 15, 15], y=[1, 1, 0, 0]))
        B, make = JL.table_pred(B, tab)
        p = NL.held_out(B, make)
        np.testing.assert_allclose(p, [0, 0, 1, 1])      # each season gets the other season's rate, never its own


class TestRuns(unittest.TestCase):
    def test_j2_and_j4_end_to_end(self):
        L = []
        wk, pl = synth("WR")
        rA, rB = JL.j2(wk, NL.season_table(wk, pl, "WR"), 2000, 2011, 2005, L.append)
        self.assertIn("hi", rA); self.assertIn("pass", rB)
        self.assertTrue(any("confirmation, base season 2011" in s for s in L))
        self.assertTrue(any(s.strip().startswith("g = 8:") for s in L) and any(s.strip().startswith("g = 15:") for s in L))
        wt, plt = synth("TE", seed=9)
        r = JL.j4(NL.season_table(wt, plt, "TE"), 2000, 2011, 2005, L.append)
        self.assertIn("pass", r); self.assertTrue(any(s.startswith("## J4 TE") for s in L))

    def test_refuses_to_run_before_the_2026_season_is_final(self):
        raw = tempfile.mkdtemp()
        pd.DataFrame([dict(season=2026, game_type="REG", home_score=None), dict(season=2025, game_type="REG", home_score=20)]).to_csv(os.path.join(raw, "games.csv"), index=False)
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/jan_age/jan_age_lab.py"), raw, os.path.join(raw, "o.txt")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn("2026 regular season is final", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(raw, "o.txt")))


if __name__ == "__main__":
    unittest.main()


class TestJ3(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("j3", os.path.join(ROOT, "scripts/backtests/jan_age/j3_missed_season.py"))
        self.J = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.J)

    def test_rows_and_flags(self):
        ss = pd.DataFrame([dict(player_id="a", season=2009, gp=12, ppg=14.0, age=27.0), dict(player_id="a", season=2010, gp=5, ppg=9.0, age=28.0),
                           dict(player_id="a", season=2011, gp=10, ppg=13.0, age=29.0), dict(player_id="b", season=2009, gp=16, ppg=20.0, age=25.0),
                           dict(player_id="b", season=2011, gp=16, ppg=20.0, age=27.0)])
        D = self.J.rows({"WR": ss}, 2010, 2012).set_index(["player_id", "season"])
        self.assertEqual(D.loc[("a", 2010), "missed"], 1.0); self.assertEqual(D.loc[("a", 2010), "y"], 1)   # 5 games, then 13.0 over 10
        self.assertEqual(D.loc[("a", 2010), "prior"], 14.0)
        self.assertNotIn(("b", 2010), D.index)          # no games at all in s: not a row (lab 50: counted apart, not graded)

    def test_grade_on_synthetic_rows(self):
        rng = np.random.default_rng(2); n = 1200
        D = pd.DataFrame(dict(season=rng.integers(2001, 2025, n), prior=rng.uniform(12, 22, n), age=rng.uniform(23, 33, n), gp_s=rng.integers(1, 18, n)))
        D["missed"] = (D.gp_s <= 7).astype(float); D["isRB"] = 0.0; D["isTE"] = 0.0
        D["y"] = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-4 + 0.25 * D.prior - 0.8 * D.missed)))).astype(int)
        g = self.J.grade(D, 2006)
        self.assertEqual(g["n"], int((D.missed == 1).sum()))
        self.assertTrue(all(b[4] in ("ok", "off", "can't tell") for b in g["bins"]))
        self.assertTrue(all(b[4] == "can't tell" for b in g["bins"] if b[1] < self.J.BIN_MIN))

    def test_waits_for_2026(self):
        raw = tempfile.mkdtemp()
        pd.DataFrame([dict(season=2026, game_type="REG", home_score=None), dict(season=2025, game_type="REG", home_score=20)]).to_csv(os.path.join(raw, "games.csv"), index=False)
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/jan_age/j3_missed_season.py"), raw], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn("2026 regular season is final", r.stderr)
        open(os.path.join(raw, "PRACTICE.txt"), "w").close(); r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/jan_age/j3_missed_season.py"), raw], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn("made-up results", r.stderr)
