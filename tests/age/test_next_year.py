"""Unit tests for scripts/age/nextyear_lib.py and next_year_qb.py (J11, staged Dec 18 2026), on synthetic seasons.
Nothing here reads nflverse or scores a real season."""
import os, sys, unittest

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

AGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "age")
sys.path.insert(0, AGE)
import nextyear_lib as NL  # noqa: E402
import next_year_qb as QB  # noqa: E402


def weeks_frame(rows):
    """rows: (pid, season, week, pos, ppr, rec, ryd, rush, ptd)"""
    return pd.DataFrame([dict(player_id=p, player_display_name=p, position=pos, season=s, week=w, season_type="REG", fantasy_points_ppr=f,
                              receptions=r, receiving_yards=ry, rushing_yards=ru, passing_tds=t) for p, s, w, pos, f, r, ry, ru, t in rows])


def synth_qbs(seed=5, seasons=range(2000, 2012), n=40):
    """QB seasons where next-season 16+ depends on PPG and age (so the fit has something to find)."""
    rng = np.random.default_rng(seed); rows, births = [], []
    for i in range(n):
        pid = f"Q{i}"; born = 1975 + int(rng.integers(0, 20)); births.append((pid, f"{born}-06-01"))
        lvl = rng.normal(17, 3)
        for s in seasons:
            age = s - born
            ppg = lvl - 1.0 * max(age - 30, 0) + rng.normal(0, 2.0)
            gp = int(rng.integers(5, 18))
            for w in range(1, gp + 1):
                rows.append((pid, s, w, "QB", ppg - 2 * 1.5, 0, 0, 10, 1.5))   # 1.5 passing TDs a game: +3 at 6-point TDs
    return weeks_frame(rows), pd.DataFrame(births, columns=["gsis_id", "birth_date"])


class TestSeasonTable(unittest.TestCase):
    def test_scoring_by_position_and_age(self):
        wk = weeks_frame([("a", 2010, 1, "QB", 20, 0, 0, 0, 2), ("a", 2010, 2, "QB", 10, 0, 0, 0, 1),
                          ("t", 2010, 1, "TE", 10, 6, 60, 0, 0), ("t", 2010, 2, "TE", 4, 2, 20, 0, 0)])
        pl = pd.DataFrame([("a", "1985-09-01"), ("a", "1985-09-01"), ("t", "1990-03-01")], columns=["gsis_id", "birth_date"])   # "a" twice
        q = NL.season_table(wk, pl, "QB").iloc[0]
        self.assertEqual(q.gp, 2); self.assertAlmostEqual(q.ppg, (30 + 2 * 3) / 2)                 # 6-point passing TDs
        self.assertAlmostEqual(q.age, 25.0, places=2)                                                # Sep 1 of the season
        t = NL.season_table(wk, pl, "TE").iloc[0]
        self.assertAlmostEqual(t.ppg, (14 + 0.5 * 8) / 2)                                             # TE premium
        self.assertAlmostEqual(t.ppg_notd, (0.1 * 80 + 1.5 * 8) / 2)                                  # no touchdowns

    def test_base_rows_marks_games_and_flags(self):
        ss = pd.DataFrame([dict(player_id="a", season=s, gp=g, ppg=v, ppg_notd=v, age=27.0) for s, g, v in
                           [(2009, 10, 18.0), (2010, 12, 17.0), (2011, 7, 25.0), (2012, 9, 15.0)]] +
                          [dict(player_id="b", season=2010, gp=16, ppg=20.0, ppg_notd=20.0, age=30.0), dict(player_id="b", season=2011, gp=16, ppg=16.0, ppg_notd=16.0, age=31.0)])
        B = NL.base_rows(ss, 16, 2010, 2011).set_index(["player_id", "season"])
        self.assertEqual(sorted(B.index), [("a", 2010), ("b", 2010), ("b", 2011)])                    # a 2009 out of window; 7 games out
        self.assertEqual(B.loc[("a", 2010), "y"], 0)                                                   # next season had 7 games: not a repeat
        self.assertEqual(B.loc[("b", 2010), "y"], 1)                                                   # exactly 16.0 counts
        self.assertEqual(B.loc[("a", 2010), "prev"], 18.0)
        self.assertEqual(B.loc[("b", 2010), "noprev"], 1.0)


class TestFormula(unittest.TestCase):
    def setUp(self):
        wk, pl = synth_qbs()
        self.B = QB.build(NL.season_table(wk, pl, "QB"), 2001, 2010)

    def test_raw_units_match_the_standardised_fit(self):
        M = NL.fit(self.B, NL.COLS, 1.0)
        X = self.B[NL.COLS].astype(float).fillna({"prev": self.B.prev.mean()}); mu, sd = X.mean(), X.std() + 1e-9   # pandas, ddof 1
        m = LogisticRegression(C=1.0, max_iter=4000).fit((X - mu) / sd, self.B.y)
        np.testing.assert_allclose(NL.predict(M, self.B), m.predict_proba((X - mu) / sd)[:, 1], atol=1e-9)
        self.assertGreater(M["x_ppg"], 0); self.assertLess(M["age"], 0)                                # the synthetic signal is found

    def test_scaling_is_ddof_1_not_numpy_ddof_0(self):
        X = self.B[NL.COLS].astype(float).fillna({"prev": self.B.prev.mean()})
        self.assertNotEqual(float(X.std().iloc[0]), float(np.std(X.values[:, 0])))                      # the two really differ here

    def test_held_out_and_walk_forward_never_see_the_scored_season(self):
        seen = []
        def make(tr):
            seen.append(set(tr.season)); return lambda te: np.full(len(te), 0.5)
        NL.held_out(self.B, make)
        for s, tr in zip(sorted(self.B.season.unique()), seen):
            self.assertNotIn(s, tr)
        seen.clear(); NL.walk_forward(self.B, make, 2005)
        for s, tr in zip([x for x in sorted(self.B.season.unique()) if x >= 2005], seen):
            self.assertTrue(max(tr) < s)

    def test_confirmation_is_fit_without_the_confirmed_season(self):
        lines = []; r1 = QB.check(self.B, 2010, out=lines.append)
        B2 = self.B.copy(); B2.loc[B2.season == 2010, "y"] = 1 - B2.loc[B2.season == 2010, "y"]     # flip the scored season's outcomes
        r2 = QB.check(B2, 2010, out=lambda s: None)
        self.assertEqual(r1["n"], r2["n"]); self.assertNotEqual(r1["formula"], r2["formula"])          # scored on its own outcomes...
        p1 = NL.predict(NL.fit(self.B[self.B.season < 2010], NL.COLS), self.B[self.B.season == 2010])
        p2 = NL.predict(NL.fit(B2[B2.season < 2010], NL.COLS), B2[B2.season == 2010])
        np.testing.assert_allclose(p1, p2)                                                              # ...by a fit that never saw them
        self.assertTrue(any("Age check" in l for l in lines) and any("Confirmation" in l for l in lines))
        self.assertIn(r1["ship"], ("formula", "PPG alone", "nothing"))
        exp = "formula" if r1["formula"] < min(r1["base_rate"], r1["ppg_alone"]) else "PPG alone" if r1["ppg_alone"] < r1["base_rate"] else "nothing"
        self.assertEqual(r1["ship"], exp)

    def test_fmt_keys_match_the_wr_entry(self):
        M = QB.fmt(NL.fit(self.B, NL.COLS))
        self.assertEqual(list(M), ["intercept", "ppg", "age", "prev", "noprev", "prevMean", "n", "hits"])


class TestHelpers(unittest.TestCase):
    def test_games_left_shrink(self):
        np.testing.assert_allclose(NL.games_left_shrink(np.array([20.0]), [16], np.array([10.0]), 14.0), [20.0])     # full season: no pull
        np.testing.assert_allclose(NL.games_left_shrink(np.array([20.0]), [8], np.array([10.0]), 14.0), [(8 * 20 + 2 * 10) / 10])
        np.testing.assert_allclose(NL.games_left_shrink(np.array([20.0]), [8], np.array([np.nan]), 14.0), [(8 * 20 + 2 * 14) / 10])

    def test_season_diff_range_sign(self):
        B = pd.DataFrame(dict(season=np.repeat(np.arange(2000, 2010), 30), y=np.tile([1, 0, 1], 100)))
        good, bad = np.where(B.y == 1, 0.8, 0.2), np.full(len(B), 0.5)
        d, lo, hi, won, n = NL.season_diff_range(B, good, bad, k=3)
        self.assertLess(d, 0); self.assertLess(hi, 0); self.assertEqual((won, n), (10, 10))


if __name__ == "__main__":
    unittest.main()
