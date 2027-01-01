"""J64 (scripts/backtests/j64_gap): the check of the shown projection when our half and Sleeper's number are far apart. Made-up data only, no network.
python -m unittest discover -s tests/proj -p "test_j64_gap.py" """
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "backtests" / "j64_gap"))
import check as L  # noqa: E402


def quiet(f, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = f(*a, **k)
    return r, b.getvalue()


def world(far=lambda band, season: 0.0, everyone=0.0, seed=1, years=(2022, 2023, 2024, 2025, 2026)):
    """Player-games whose shown number is right on average, plus `everyone` for all of them and `far` for a band and season."""
    rng = np.random.default_rng(seed); R = []
    for y in years:
        for w in range(1, 18):
            for i in range(90):
                sl = rng.uniform(1, 18); gap = rng.choice([0.0, 4.0, -4.0], p=[.8, .12, .08]) + rng.uniform(-.9, .9); ours = max(sl + gap, 0.1); g = ours - sl; band = L.FAR[0] if g >= 3 else L.FAR[1] if g <= -3 else L.NEAR
                true = sl + 0.3 * g; R.append(dict(season=y, week=w, player_id=f"p{i}", position=L.POS[i % 4], sl=sl, oursf=ours, has_ours=1.0, now=true + everyone + (far(band, y) if band != L.NEAR else 0.0), ppr=true + rng.normal(0, 5)))
    return pd.DataFrame(R)


def verdict(z):
    res, _ = quiet(L.read, L.banded(z[z.season.isin(L.TEST)]), "x"); return res, L.decide(res)


class Rule(unittest.TestCase):
    def test_a_right_number_does_not_fire(self):
        self.assertTrue(verdict(world())[1].startswith("NOTHING LEFT"))

    def test_running_high_for_everybody_does_not_fire(self):
        res, v = verdict(world(everyone=1.5)); self.assertTrue(v.startswith("NOTHING LEFT"), v); self.assertLess(abs(res[L.FAR[0]]["lean"]), 0.5)

    def test_the_band_that_is_off_fires_alone_and_says_which_way(self):
        for band, off, word in ((L.FAR[0], 1.2, "too high"), (L.FAR[1], 1.2, "too high"), (L.FAR[0], -1.2, "too low")):
            res, v = verdict(world(far=lambda b, y: off if b == band else 0.0)); self.assertIn(f"FIRES: {band} ({word}).", v); self.assertEqual(v.count("ours 3+"), 1); self.assertAlmostEqual(res[band]["lean"], off, delta=0.45)

    def test_two_seasons_are_not_enough(self):
        res, v = verdict(world(far=lambda b, y: {2022: 5.0, 2023: 5.0}.get(y, -1.2) if b == L.FAR[0] else 0.0)); r = res[L.FAR[0]]
        self.assertGreater(r["lo"], 0); self.assertGreaterEqual(r["lean"], L.BAR); self.assertEqual(r["same"], 2); self.assertTrue(v.startswith("NOTHING LEFT"), v)

    def test_each_condition_alone_stops_it(self):
        ok = dict(lean=0.8, lo=0.2, hi=1.4, same=3); self.assertTrue(all(L.fires(ok).values())); self.assertTrue(all(L.fires(dict(lean=-0.8, lo=-1.4, hi=-0.2, same=4)).values()))
        for bad in (dict(lean=0.49), dict(lo=-0.01), dict(same=2)): self.assertEqual(sum(not x for x in L.fires({**ok, **bad}).values()), 1, bad)


class Rows(unittest.TestCase):
    def test_who_counts_and_where(self):
        z = pd.DataFrame([dict(sl=5.0, oursf=8.0, has_ours=1), dict(sl=5.0, oursf=7.99, has_ours=1), dict(sl=8.0, oursf=5.0, has_ours=1), dict(sl=1.0, oursf=4.9, has_ours=1), dict(sl=1.0, oursf=5.0, has_ours=1), dict(sl=9.0, oursf=9.0, has_ours=0)])
        q = L.banded(z); self.assertEqual(list(q.band), [L.FAR[0], L.NEAR, L.FAR[1], L.FAR[0]]); self.assertEqual(len(L.banded(z, 0.0)), 5)

    def test_the_lean_is_read_against_his_own_position(self):
        q = pd.DataFrame([dict(position=p, band=b, now=n, ppr=0.0) for p, b, n in (("RB", L.NEAR, 1.0), ("RB", L.NEAR, 3.0), ("WR", L.NEAR, -1.0), ("RB", L.FAR[0], 5.0), ("WR", L.FAR[0], 5.0))])
        self.assertEqual(list(L.lean(q))[3:], [3.0, 6.0])

    def test_the_range_is_the_wider_of_the_two(self):
        rng = np.random.default_rng(3); q = pd.DataFrame(dict(player_id=np.repeat([f"p{i}" for i in range(20)], 50), season=2022, week=np.tile(np.arange(50), 20))); d = pd.Series(np.repeat(rng.normal(0, 3, 20), 50) + rng.normal(0, .1, 1000))
        lo, hi = L.span(d, q, np.random.default_rng(1)); self.assertGreater(hi - lo, 1.5)      # one player's games move together: redrawing weeks alone gives about 0.01


class Command(unittest.TestCase):
    def folders(self, d, z, final=True):
        t = z[z.season.isin(L.TEST)]; old = L.DEC24; self.addCleanup(lambda: setattr(L, "DEC24", old)); L.DEC24 = dict(n=len(t), **{c: float(((t[c] - t.ppr) ** 2).mean() ** .5) for c in ("now", "sl")}); z.to_pickle(os.path.join(d, "wk_page.pkl"))
        pd.DataFrame(dict(season=[2026, 2026], game_type="REG", week=[1, 2], home_team="AAA", away_team="BBB", home_score=[20, 17 if final else np.nan])).to_csv(os.path.join(d, "games.csv"), index=False); open(os.path.join(d, "PRACTICE.txt"), "w").close(); return d, d

    def test_the_whole_run(self):
        with tempfile.TemporaryDirectory() as d: _, t = quiet(L.run, *self.folders(d, world(far=lambda b, y: 1.5 if b == L.FAR[0] else 0.0)))
        self.assertIn("stamp: plan j64_gap", t); self.assertIn("everybody (report only)", t); self.assertIn("2026 Weeks 1-17", t); self.assertIn("VERDICT: FIRES: ours 3+ above (too high)", t)

    def test_2026_decides_nothing(self):
        with tempfile.TemporaryDirectory() as d: _, t = quiet(L.run, *self.folders(d, world(far=lambda b, y: 6.0 if y == 2026 else 0.0)))
        self.assertIn("VERDICT: NOTHING LEFT", t)

    def test_nothing_runs_before_the_season_is_final(self):
        with tempfile.TemporaryDirectory() as d:
            f = self.folders(d, world(), final=False); real = L.step0; self.addCleanup(lambda: setattr(L, "step0", real)); L.step0 = lambda *a: self.fail("the guard let the check through")
            with self.assertRaises(SystemExit) as e: quiet(L.run, *f)
        self.assertIn("isn't final", str(e.exception))

    def test_other_rows_than_the_plans_stop_it(self):
        with tempfile.TemporaryDirectory() as d:
            f = self.folders(d, world()); good = dict(L.DEC24)
            for k, v in (("n", int(good["n"] * 1.02)), ("now", good["now"] + .03), ("sl", good["sl"] - .03)):
                L.DEC24 = {**good, k: v}
                with self.assertRaises(SystemExit) as e: quiet(L.step0, f[0])
                self.assertIn("aren't the rows", str(e.exception))


if __name__ == "__main__":
    unittest.main()
