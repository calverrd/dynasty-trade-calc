"""J65's draft list (scripts/backtests/draft_list): the guard, the rule, the locked lists and the page's file. No raw data needed.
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
        H = json.load(open(os.path.join(LAB, "out", "history.json"))); plan = open(os.path.join(LAB, "PLAN.md")).read(); self.assertEqual(set(H["pairs"]), set(lab.PAIRS))
        for p, q in H["pairs"].items():      # superflex and one QB are judged apart, each by its own floor
            past, fl = list(q["by_class"].values()), q["floor"]; self.assertEqual(len(past), 13); self.assertAlmostEqual(fl, np.mean(past) - 1.645 * np.std(past, ddof=1), places=1); self.assertIn(f"{fl:.1f}", plan)
            self.assertEqual(jan.verdict(40, fl), "SHIP, LABELED IN TESTING"); self.assertEqual(jan.verdict(.1, fl), "SHIP, LABELED IN TESTING")      # one good class never takes the label off
            self.assertIn("LABELED", jan.verdict(-.1, fl)); self.assertIn("behind the market", jan.verdict(-.1, fl)); self.assertEqual(jan.verdict(fl - .1, fl), "DON'T SHIP")

    def test_the_locked_lists(self):
        f = os.path.join(LAB, "locked_2024.csv"); self.assertIn(hashlib.sha256(open(f, "rb").read()).hexdigest(), open(os.path.join(LAB, "PLAN.md")).read())
        d = pd.read_csv(f); self.assertEqual(sorted(d.league.unique()), list("ABCD"))
        for _, g in d.groupby("league"): self.assertEqual(sorted(g.market_place), list(range(1, len(g) + 1))); self.assertTrue((g.sort_values("list_place").value.diff().dropna() <= 1e-9).all())
        self.assertEqual(list(d.columns), ["league", "market_place", "name", "pos", "pick", "value", "list_place"])      # no result column

    def test_the_second_locked_lists(self):
        """Fable's second read (Dec 24): the same lists at 0.75 on the market, proposed as a reported line. Order only; the same men and market places as the frozen file; not the same order"""
        f = os.path.join(LAB, "locked_2024_w75.csv"); self.assertIn(hashlib.sha256(open(f, "rb").read()).hexdigest(), open(os.path.join(LAB, "PLAN.md")).read())
        a, b = pd.read_csv(os.path.join(LAB, "locked_2024.csv")), pd.read_csv(f); self.assertEqual(list(b.columns), list(a.columns)); k = ["league", "market_place", "name", "pos", "pick"]; self.assertTrue(a[k].equals(b[k]))
        if lab.W_MARKET == .75: self.assertTrue(a.equals(b))      # after the switch (PLAN, "Decided"): the locked lists ARE the 0.75 lists
        else: self.assertFalse(a.list_place.equals(b.list_place)); self.assertLess((b.list_place - b.market_place).abs().mean(), (a.list_place - a.market_place).abs().mean())      # more weight on the market = nearer its order

    def test_january_into_the_file(self):
        """jan.run's outcome reaches the page's file through tested(); the page's passing-TD figure is the lab's; what's on file is what jan.json says, and nothing before January"""
        rec = lambda: dict(pairs=dict(superflex=dict(avg=8.6), oneqb=dict(avg=25.4))); fl = {p: json.load(open(os.path.join(LAB, "out", "history.json")))["pairs"][p]["floor"] for p in lab.PAIRS}
        J = lambda a, b: dict(cls=2024, pairs=dict(superflex=dict(main=a, floor=fl["superflex"], verdict=jan.verdict(a, fl["superflex"])), oneqb=dict(main=b, floor=fl["oneqb"], verdict=jan.verdict(b, fl["oneqb"]))))
        beh = fl["oneqb"] / 2; self.assertLess(beh, 0); r = lab.tested(rec(), J(4.24, beh)); self.assertEqual(r["pairs"]["superflex"], dict(avg=8.6, tests=[dict(cls=2024, pct=4.24)])); self.assertEqual(r["pairs"]["oneqb"], dict(avg=25.4, tests=[dict(cls=2024, pct=beh)]))      # behind, over its floor: on
        r = lab.tested(rec(), J(fl["superflex"] - .1, fl["oneqb"] + .1)); self.assertIs(r["pairs"]["superflex"]["off"], True); self.assertNotIn("off", r["pairs"]["oneqb"])      # under the floor: off, that kind only
        self.assertIn(f"const DL_PTD = {lab.L(12, 2, 2, 1, 0)['ptd']:g};", open(os.path.join(ROOT, "draft-board.html"), encoding="utf8").read())
        d = json.load(open(os.path.join(ROOT, "data", "draft-list.json"))); jf = os.path.join(LAB, "out", "jan.json"); bare = dict(pairs={p: {k: v for k, v in q.items() if k not in ("tests", "off")} for p, q in d["record"]["pairs"].items()})
        want = lab.tested(json.loads(json.dumps(bare)), json.load(open(jf)))["pairs"] if os.path.exists(jf) else bare["pairs"]; self.assertEqual(d["record"]["pairs"], want)

    def test_value(self):
        b = [5.0, -.5, -.02]; m = np.exp(5 - .5 * np.log(4) - .08); self.assertAlmostEqual(float(lab.value(b, 4, np.array(100.0))), m ** lab.W_MARKET * 100 ** (1 - lab.W_MARKET), places=9); self.assertAlmostEqual(float(lab.value(b, 4, np.array(100.0), .5)), (m * 100) ** .5, places=9)      # the frozen weight, whichever it is, and the formula at a half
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
