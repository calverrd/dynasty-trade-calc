"""J64's draft list (scripts/backtests/draft_list): the guard, the rule, the locked lists and the page's file. No raw data needed.
usage: python3 -m unittest tests.proj.test_draft_list   (or python3 tests/proj/test_draft_list.py)"""
import hashlib, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); LAB = os.path.join(ROOT, "scripts", "backtests", "draft_list"); sys.path[:0] = [LAB, os.path.dirname(LAB)]
import warnings; warnings.simplefilter('ignore', ResourceWarning)
import numpy as np
import pandas as pd
try:
    import statsmodels  # noqa: F401
    import lab, jan
except ImportError:
    lab = None


@unittest.skipIf(lab is None, "statsmodels isn't here")
class DraftList(unittest.TestCase):
    def test_refuses_before_the_season_is_final(self):
        d = tempfile.mkdtemp(); g = pd.DataFrame(dict(game_type=["REG"] * 3, season=[2026] * 3, home_score=[20, 17, None])); g.to_csv(f"{d}/games.csv", index=False)
        r = subprocess.run([sys.executable, "-I", os.path.join(LAB, "lab.py"), "--jan", d], capture_output=True, text=True); self.assertNotEqual(r.returncode, 0); self.assertIn("isn't final", r.stderr)

    def test_the_rule(self):
        H = json.load(open(os.path.join(LAB, "out", "history.json"))); past = list(H["by_class"].values()); v = lambda m, p=past: jan.verdict(m, p + [m], H["floor"], lab.boot)
        self.assertEqual(v(12), "SHIP"); self.assertEqual(v(0.1), "SHIP"); self.assertEqual(v(-8), "SHIP, LABELED IN TESTING"); self.assertEqual(v(H["floor"] - .1), "DON'T SHIP")
        self.assertEqual(v(5, [1, -1] * 6), "DON'T SHIP")      # a good year on top of nothing isn't enough
        self.assertAlmostEqual(H["floor"], np.mean(past) - 1.645 * np.std(past, ddof=1), places=1); self.assertEqual(len(past), 13)

    def test_the_locked_lists(self):
        f = os.path.join(LAB, "locked_2024.csv"); self.assertIn(hashlib.sha256(open(f, "rb").read()).hexdigest(), open(os.path.join(LAB, "PLAN.md")).read())
        d = pd.read_csv(f); self.assertEqual(sorted(d.league.unique()), list("ABCD"))
        for _, g in d.groupby("league"): self.assertEqual(sorted(g.market_place), list(range(1, len(g) + 1))); self.assertTrue((g.sort_values("list_place").value.diff().dropna() <= 1e-9).all())
        self.assertEqual(list(d.columns), ["league", "market_place", "name", "pos", "pick", "value", "list_place"])      # no result column

    def test_value(self):
        b = [5.0, -.5, -.02]; self.assertAlmostEqual(float(lab.value(b, 4, np.array(100.0))), (np.exp(5 - .5 * np.log(4) - .08) * 100) ** .5, places=9)
        self.assertAlmostEqual(float(lab.value(b, 4, np.array(100.0), 1.0)), float(lab.F(b, 4)), places=9); self.assertEqual(float(lab.F(b, 500)), 1.0)      # the floor of 1

    def test_drafting_the_market_is_worth_the_market(self):
        n = 60; m = -np.arange(1, n + 1.0); y = np.random.default_rng(0).gamma(1, 100, n); a, b = lab.sim(m, m, y, 12, 4, 200); self.assertEqual(a, b)
        a, b = lab.sim(m, y, y, 12, 4, 200); self.assertGreater(b, 1.5 * a)      # a list that knew the answers wins by a lot

    def test_the_file(self):
        d = json.load(open(os.path.join(ROOT, "data", "draft-list.json"))); G = d["grid"]; n = np.prod([len(v) for v in G.values()]); self.assertEqual(len(d["rows"]), n - n // 8)      # all but 24-team superflex
        self.assertTrue(all(len(r) == len(d["cols"]) == 19 for r in d["rows"].values())); self.assertEqual(d["w"], lab.W_MARKET); self.assertEqual({k: tuple(v) for k, v in d["marks"].items()}, lab.MARKS)
        for r in d["rows"].values():
            for p in range(4): self.assertGreaterEqual(r[4 * p + 1], r[4 * p + 2]); self.assertGreater(r[4 * p + 2], r[4 * p + 3])      # hit >= starter > bust
            f = lab.F(r[16:], np.arange(1, 61)); self.assertTrue((np.diff(f) <= 1e-9).all())      # an earlier pick never returns less


if __name__ == "__main__": unittest.main()
