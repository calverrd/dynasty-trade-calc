"""Offline tests for scripts/proj/weather.py. Run: python3 -m unittest discover -s tests/proj -p "test_weather.py" -v"""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "proj"))
import weather as wx  # noqa: E402

KO = datetime(2026, 12, 20, 18, 0, tzinfo=timezone.utc)   # 1:00 pm Eastern


def hourly(rain_by_hour, start=KO - timedelta(hours=2), n=8):
    t = [(start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)]
    rain = [rain_by_hour.get(i, 0.0) for i in range(n)]
    return {"time": t, "rain": rain, "snowfall": [0.0] * n, "wind_speed_10m": [10.0] * n,
            "temperature_2m": [45.0] * n, "precipitation_probability": [60] * n}


GAMES = pd.DataFrame({
    "game_type": ["REG"] * 4, "season": [2025] * 4, "home_team": ["PHI", "LV", "HOU", "GB"],
    "stadium_id": ["PHI00", "VEG00", "HOU00", "GNB00"],
})


def todo(rows):
    cols = ["home_team", "away_team", "gameday", "gametime", "stadium_id", "stadium", "roof"]
    return pd.DataFrame(rows, columns=cols)


class WindowTests(unittest.TestCase):
    def test_window_sums_only_overlapping_hours(self):
        # hours start at KO-2h: index 2 = KO, 3 = KO+1h, 4 = KO+2h, 5 = KO+3h (overlaps the +3h15m end); 6 = KO+4h is out
        h = hourly({1: 9.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0, 6: 9.0})
        w = wx.window_weather(h, KO)
        self.assertEqual(w["rain_mm"], 4.0)
        self.assertEqual(w["n_hours"], 4)

    def test_no_rows_in_window(self):
        self.assertIsNone(wx.window_weather(hourly({}, start=KO + timedelta(days=2)), KO))


class TagTests(unittest.TestCase):
    def run_tags(self, rows, fetch):
        return wx.game_tags(todo(rows), GAMES, now=KO - timedelta(hours=1), fetch=fetch)

    def test_outdoor_light_and_heavy_rain(self):
        light = self.run_tags([["PHI", "SEA", "2026-12-20", "13:00", "PHI00", "Lincoln Financial Field", "outdoors"]],
                              lambda *a: {"hourly": hourly({2: 2.0, 3: 1.0})})
        self.assertEqual((light["PHI"]["rain_light"], light["PHI"]["rain_heavy"]), (1.0, 0.0))
        self.assertAlmostEqual(wx.wr_multiplier(light["SEA"]), 1 + wx.B_WR["rain_light"])
        heavy = self.run_tags([["PHI", "SEA", "2026-12-20", "13:00", "PHI00", "Lincoln Financial Field", "outdoors"]],
                              lambda *a: {"hourly": hourly({2: 4.0, 3: 3.0})})
        self.assertEqual((heavy["PHI"]["rain_light"], heavy["PHI"]["rain_heavy"]), (0.0, 1.0))
        self.assertAlmostEqual(wx.wr_multiplier(heavy["PHI"]), 1 + wx.B_WR["rain_heavy"])

    def test_dry_game_moves_nothing(self):
        t = self.run_tags([["PHI", "SEA", "2026-12-20", "13:00", "PHI00", "Lincoln Financial Field", "outdoors"]],
                          lambda *a: {"hourly": hourly({})})
        self.assertEqual(wx.wr_multiplier(t["PHI"]), 1.0)

    def test_dome_is_not_fetched_and_tags_road_team(self):
        def boom(*a):
            raise AssertionError("a dome game must not be fetched")
        t = self.run_tags([["LV", "PHI", "2026-12-20", "16:25", "VEG00", "Allegiant Stadium", "dome"]], boom)
        self.assertEqual(t["LV"]["dome"], 1.0)
        self.assertEqual(t["PHI"]["road_in_dome"], 1.0)   # PHI's home is open-air
        self.assertEqual(t["LV"]["road_in_dome"], 0.0)
        self.assertEqual(wx.wr_multiplier(t["PHI"]), 1.0)

    def test_retractable_with_unknown_roof_gets_no_terms(self):
        def boom(*a):
            raise AssertionError("an unknown roof must not be fetched")
        t = self.run_tags([["HOU", "JAX", "2026-12-20", "13:00", "HOU00", "Reliant Stadium", None]], boom)
        self.assertEqual(t["HOU"]["status"], "roof_unknown")
        self.assertEqual(wx.wr_multiplier(t["HOU"]), 1.0)

    def test_fetch_failure_is_soft(self):
        def fail(*a):
            raise OSError("network down")
        t = self.run_tags([["GB", "MIA", "2026-12-20", "13:00", "GNB00", "Lambeau Field", "outdoors"]], fail)
        self.assertTrue(t["GB"]["status"].startswith("failed: OSError"))
        self.assertEqual(wx.wr_multiplier(t["MIA"]), 1.0)

    def test_unmapped_stadium_is_soft(self):
        t = self.run_tags([["GB", "MIA", "2026-12-20", "13:00", "XXX99", "Nowhere Park", "outdoors"]],
                          lambda *a: {"hourly": hourly({2: 9.0})})
        self.assertTrue(t["GB"]["status"].startswith("failed: ValueError"))
        self.assertEqual(wx.wr_multiplier(t["GB"]), 1.0)

    def test_every_stadium_on_file_has_coordinates_and_a_roof(self):
        S = wx.load_stadiums()
        for sid, (lat, lon, kind) in S["ids"].items():
            self.assertTrue(-90 <= lat <= 90 and -180 <= lon <= 180, sid)
            self.assertIn(kind, ("dome", "retractable", "open"), sid)


if __name__ == "__main__":
    unittest.main()
