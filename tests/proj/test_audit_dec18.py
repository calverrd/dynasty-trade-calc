"""Dec 18 audit fixes (Gemini SC-A6, WR-A3, WR-A4 and the find() note), offline. Each case fails on the code before its fix.
Run: python3 -I -m pytest -q tests/proj/test_audit_dec18.py"""
import importlib.util, math, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(rel, name):
    sys.argv = ["x", str(ROOT)]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


sys.path.insert(0, str(ROOT / "scripts" / "report"))
W = load("scripts/report/write_column.py", "wc")
LS = load("scripts/log_signals.py", "ls")


class SignalsAliases(unittest.TestCase):   # SC-A6
    def test_every_alias_pair_joins_both_ways(self):
        for a, b in LS.ALIAS_PAIRS:
            self.assertEqual(LS.ckey(a), LS.ckey(b), (a, b))

    def test_the_old_hand_kept_map_missed_pairs(self):
        old = {"chigokonkwo", "kennygainwell", "matthibner", "hollywoodbrown", "kenwalker", "nathanieldell"}
        self.assertGreater(len([a for a, _ in LS.ALIAS_PAIRS if LS.key(a) not in old]), 5)

    def test_a_name_without_an_alias_is_its_own_key(self):
        self.assertEqual(LS.ckey("Ja'Marr Chase"), LS.key("Ja'Marr Chase"))


class ColumnDynasty(unittest.TestCase):   # WR-A3
    def line(self, **r):
        return W.dynasty(W.Col(), {"live": [dict(n="A", **r)]}, "A")

    def test_settled_reads_hit_not_100(self):
        t = self.line(stage="settled", mark=14, was=30, now=100)
        self.assertIn("has hit a 14+ PPG season in Year 2", t); self.assertNotIn("100%", t)

    def test_year2_covers_year_2_or_3(self):
        self.assertIn("in Year 2 or 3", self.line(stage="y2", mark=14, was=30, now=55))

    def test_sat_and_rookie_hit(self):
        self.assertIn("(his pre-draft odds)", self.line(stage="y2", mark=20, was=10, now=40, sat=1))
        t = self.line(stage="y2", mark=14, was=60, now=80, rky_hit=1)
        self.assertIn("another 14+ PPG", t); self.assertIn("(he hit as a rookie)", t)

    def test_every_printed_number_is_registered(self):
        import re
        for r in (dict(stage="settled", mark=14, was=30, now=100), dict(stage="y3", mark=20, was=10, now=40, sat=1)):
            C = W.Col(); t = W.dynasty(C, {"live": [dict(n="A", **r)]}, "A")
            self.assertEqual(set(re.findall(r"\d+(?:\.\d+)?", t)) - C.used, set(), t)


class ColumnOdds(unittest.TestCase):   # WR-A4 and find()
    S = {"g1": {"n": "Big Riser", "pos": "WR", "rows": [{"w": w, "fp": 30.0, "tm": "KC"} for w in range(1, 9)]}}

    def test_clamped_to_5_95(self):
        CUT = {"WR": 5.0}
        hi = W.starter_odds(self.S, CUT, dict(n="Big Riser", pos="WR", tm="KC", exp=60.0, now=99), 8)
        lo = W.starter_odds({"g1": {**self.S["g1"], "rows": [{"w": w, "fp": 0.0, "tm": "KC"} for w in range(1, 9)]}}, {"WR": 40.0},
                            dict(n="Big Riser", pos="WR", tm="KC", exp=0.0, now=0), 8)
        self.assertEqual(hi[0], 95); self.assertEqual(lo[0], 5)

    def test_find_uses_his_team_as_of_the_week(self):
        S = {"g1": {"n": "Traded Guy", "pos": "WR", "rows": [{"w": 1, "tm": "KC"}, {"w": 2, "tm": "KC"}, {"w": 9, "tm": "DEN"}]}}
        self.assertEqual(W.find(S, dict(n="Traded Guy", pos="WR", tm="KC"), 2)[0], "g1")
        self.assertIsNone(W.find(S, dict(n="Traded Guy", pos="WR", tm="KC"))[0])   # newest row: DEN (the old behaviour, still without W)


if __name__ == "__main__":
    unittest.main(argv=["test_audit_dec18"])
