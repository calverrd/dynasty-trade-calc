"""Offline tests for scripts/backtests/k_dome_wind/grade_forecast_wind.py's log reader (failure injection: a failed
fetch, an unknown retractable roof, a dome and an unreadable file must give no forecast wind, never a number).
Run: python3 -I -m pytest -q tests/proj/test_forecast_wind.py"""
import importlib.util, json, os, sys, tempfile, unittest
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "scripts/backtests/k_dome_wind/grade_forecast_wind.py"
sys.argv = ["g", "repo", "games.csv", "out"]
spec = importlib.util.spec_from_file_location("gfw", P); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)


def game(h, a, **kw):
    return dict({"home": h, "away": a, "lead_hours": 30.0}, **kw)


class LoggedWind(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        json.dump({"season": 2025, "week": 10, "games": {
            "A@B": game("B", "A", status="ok", indoor=0, wind_mph=17.2),
            "C@D": game("D", "C", status="failed: URLError: x", indoor=0),
            "E@F": game("F", "E", status="roof_unknown", indoor=None),
            "G@H": game("H", "G", status="ok", indoor=1, dome=1.0),
            "I@J": game("J", "I", status="ok", indoor=0, wind_mph=None)}}, open(os.path.join(self.d, "2025-w10.json"), "w"))
        open(os.path.join(self.d, "2025-w11.json"), "w").write("{not json")

    def test_ok_outdoor_game_gives_both_teams_its_wind(self):
        L, n = G.logged_wind(self.d)
        self.assertEqual(n, 1)   # the unreadable file is skipped, not fatal
        self.assertEqual(L[(2025, 10, "A")][:2], (17.2, "ok"))
        self.assertEqual(L[(2025, 10, "B")][0], 17.2)

    def test_failed_unknown_roof_dome_and_missing_wind_give_no_number(self):
        L, _ = G.logged_wind(self.d)
        self.assertEqual(L[(2025, 10, "C")][:2], (None, "failed: URLError: x"))
        self.assertEqual(L[(2025, 10, "E")][:2], (None, "roof_unknown"))
        self.assertEqual(L[(2025, 10, "G")][:2], (None, "indoor"))
        self.assertIsNone(L[(2025, 10, "I")][0])

    def test_empty_folder(self):
        self.assertEqual(G.logged_wind(tempfile.mkdtemp()), ({}, 0))


if __name__ == "__main__":
    unittest.main()
