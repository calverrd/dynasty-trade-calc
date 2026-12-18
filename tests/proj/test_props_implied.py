"""Offline tests for scripts/proj/props_implied.py. Run: python3 -m unittest discover -s tests/proj -p "test_props_implied.py" -v"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "proj"))
import props_implied as PI  # noqa: E402


def row(player, market, point, over=None, under=None, yes=None, no=None, book="bk"):
    return {"player": player, "book": book, "market": market, "point": point, "over": over, "under": under, "yes": yes, "no": no}


class DevigTests(unittest.TestCase):
    def test_american(self):
        self.assertAlmostEqual(PI.american_to_prob(-110), 110 / 210)
        self.assertAlmostEqual(PI.american_to_prob(150), 0.4)
        self.assertIsNone(PI.american_to_prob(None)); self.assertIsNone(PI.american_to_prob(0))

    def test_shin_symmetric_line_is_half(self):
        p = PI.shin([PI.american_to_prob(-110)] * 2)
        self.assertAlmostEqual(p[0], 0.5, places=9); self.assertAlmostEqual(sum(p), 1.0, places=9)

    def test_shin_lopsided_stays_in_bounds_and_sums_to_one(self):
        for a, b in ((-1000, 600), (-5000, 2000), (-120, 100), (300, -400)):
            p = PI.shin([PI.american_to_prob(a), PI.american_to_prob(b)])
            self.assertTrue(all(0 < x < 1 for x in p), (a, b, p)); self.assertAlmostEqual(sum(p), 1.0, places=9)
            # the favourite keeps more of its implied probability than an equal cut would give it (Shin's long-shot bias)
            fav = 0 if PI.american_to_prob(a) > PI.american_to_prob(b) else 1
            q = [PI.american_to_prob(a), PI.american_to_prob(b)]
            self.assertGreaterEqual(p[fav], q[fav] / sum(q) - 1e-12)

    def test_no_overround_is_normalised(self):
        self.assertEqual(PI.shin([0.4, 0.5]), [0.4 / 0.9, 0.5 / 0.9])

    def test_one_way_price_is_cut_and_clamped(self):
        orr = {"bk": 0.05}
        p, how = PI.p_over_of(row("A", "player_anytime_td", None, yes=-100000), orr, 0.05)
        self.assertEqual(how, "one_way"); self.assertGreater(p, 0.95); self.assertLessEqual(p, PI.P_MAX)   # a huge favourite stays a strong favourite
        p, _ = PI.p_over_of(row("A", "player_anytime_td", None, yes=150), orr, 0.05)
        self.assertAlmostEqual(p, PI.shin([0.4, 0.65])[0])                                              # missing side filled to a 5% overround
        self.assertLess(p, 0.4)                                                                          # the vig comes out
        p, _ = PI.p_over_of(row("A", "player_anytime_td", None, yes=1000000), orr, 0.05)
        self.assertEqual(p, PI.P_MIN)
        for price in (-1000000, -5000, -300, -110, 100, 400, 3000, 1000000):                            # never out of bounds
            q, _ = PI.p_over_of(row("A", "player_anytime_td", None, yes=price), {"bk": 0.08}, 0.05)
            self.assertTrue(PI.P_MIN <= q <= PI.P_MAX, (price, q))

    def test_no_price_is_skipped(self):
        self.assertEqual(PI.p_over_of(row("A", "player_receptions", 4.5), {}, 0.05), (None, None))


class MeanTests(unittest.TestCase):
    def test_poisson_roundtrip(self):
        for lam in (0.3, 1.7, 4.2, 9.0):
            for line in (0.5, 1.5, 4.5):
                p = PI.poisson_sf(math.floor(line) + 1, lam)
                if 0.01 < p < 0.99:
                    self.assertAlmostEqual(PI.poisson_mean(line, p), lam, places=4)

    def test_normal_roundtrip(self):
        for stat, mu in (("rec_yds", 55.0), ("rush_yds", 80.0), ("pass_yds", 245.0), ("k_pts", 8.0)):
            a, b = PI.SD_FIT[stat]; sd = a * mu ** b
            line = mu - 0.4 * sd
            p = 0.5 * math.erfc((line - mu) / sd / math.sqrt(2))   # P(X > line)
            self.assertAlmostEqual(PI.normal_mean(line, p, stat), mu, places=2)

    def test_norm_ppf(self):
        for p in (0.01, 0.2, 0.5, 0.8, 0.99):
            z = PI.norm_ppf(p)
            self.assertAlmostEqual(0.5 * math.erfc(-z / math.sqrt(2)), p, places=7)


class ConsensusTests(unittest.TestCase):
    def test_median_over_books_and_anytime_td(self):
        rows = [row("WR A", "player_reception_yds", 60.5, -110, -110, book="b1"),
                row("WR A", "player_reception_yds", 62.5, -110, -110, book="b2"),
                row("WR A", "player_reception_yds", 70.5, -110, -110, book="b3"),
                row("WR A", "player_anytime_td", None, yes=150, no=-190, book="b1"),
                row("WR A", "player_anytime_td", 0.5, over=140, under=-180, book="b2"),
                row("WR A", "player_anytime_td", 1.5, over=900, book="b3"),   # 2+ TDs: not anytime
                row("WR A", "player_receptions", 4.5, -120, -105, book="b1")]
        c = PI.consensus(rows)["wr a"]
        self.assertAlmostEqual(c["rec_yds"][0], 62.5, places=6); self.assertEqual(c["rec_yds"][1], 3)
        self.assertEqual(c["td"][1], 2)
        p = PI.shin([PI.american_to_prob(150), PI.american_to_prob(-190)])[0]
        p2 = PI.shin([PI.american_to_prob(140), PI.american_to_prob(-180)])[0]
        self.assertAlmostEqual(c["td"][0], (-math.log(1 - p) - math.log(1 - p2)) / 2)

    def test_spellings_of_one_player_merge(self):
        self.assertEqual(PI.player_key("AJ Barner (SEA)"), ("aj barner", "SEA"))
        self.assertEqual(PI.player_key("Anthony Richardson Sr.")[0], PI.player_key("anthony richardson")[0])
        self.assertEqual(PI.player_key("Amon-Ra St. Brown (DET)")[0], "amon ra st brown")
        rows = [row("Josh Allen", "player_pass_yds", 250.5, -110, -110, book="b1"), row("josh allen", "player_pass_yds", 240.5, -110, -110, book="b2"),
                row("Josh Allen (BUF)", "player_pass_yds", 245.5, -110, -110, book="b3")]
        c = PI.consensus(rows)
        self.assertEqual(list(c), ["josh allen"]); self.assertEqual(c["josh allen"]["pass_yds"][1], 3)

    def test_implied_points(self):
        st = {"rec_yds": (60.0, 3), "rec": (5.0, 2), "td": (0.4, 2)}
        out = PI.implied(st, "WR")
        self.assertTrue(out["complete"]); self.assertAlmostEqual(out["prop_implied_ppr"], 6 + 5 + 2.4)
        self.assertFalse(PI.implied({"rec_yds": (60.0, 1)}, "TE")["complete"])

    def test_qb6_from_the_builder(self):
        w = PI.qb6_weights()
        self.assertEqual((w["pass_tds"], w["pass_int"]), (6, -4))
        st = {"pass_yds": (250.0, 5), "pass_tds": (1.8, 5), "pass_int": (0.7, 5), "rush_yds": (20.0, 3)}
        o = PI.implied(st, "QB")
        self.assertAlmostEqual(o["prop_implied_ppr"], 10 + 7.2 - 1.4 + 2.0)
        self.assertAlmostEqual(o["prop_implied_qb6"], 10 + 10.8 - 2.8 + 2.0)

    def test_kicker(self):
        self.assertEqual(PI.implied({"k_pts": (8.4, 4)}, "K")["prop_implied_k"], 8.4)
        self.assertIsNone(PI.implied({"fgm": (1.8, 4)}, "K")["prop_implied_k"])


if __name__ == "__main__":
    unittest.main()
