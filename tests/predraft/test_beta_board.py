"""The two beta tabs' code reads the live prospect boards, and the boards of a class not drafted yet move most mornings (Dec 25 2026).
From the first new board after prospects_v3's input files were built (Dec 23), live_on_b2s.frame() stopped at all four positions, and rookies_v2/current.py with it: the Tuesday job of the Rookies 2.0 tab.
A moved board has to read; the drafted classes still have to match pick for pick.

    python3 tests/predraft/test_beta_board.py          # numpy, pandas, scikit-learn; no downloads, no result of a 2024-2026 player is read
"""
import os, sys, unittest, warnings
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); warnings.filterwarnings("ignore")
sys.argv = [sys.argv[0]] + sys.argv[1:]; ARGS, sys.argv = sys.argv, sys.argv[:1]; sys.path.insert(0, os.path.join(ROOT, "scripts", "backtests", "prospects_v3")); import live_on_b2s as LB; sys.argv = ARGS
POS, REAL = ("WR", "RB", "TE", "QB"), LB.live
X = lambda D: np.stack(D.X.values).astype(float)


class Board(unittest.TestCase):
    def tearDown(self): LB.live = REAL
    def put(self, change):
        def live(p): f, d = REAL(p); f = change(f.copy()); return f[f.pick.notna()].reset_index(drop=True), d
        LB.live = live

    def test_todays_boards(self):
        for p in POS:
            D, _ = LB.frame(p); f, _ = REAL(p); n = D[D.yr >= LB.FIRST]
            self.assertEqual(sorted(zip(n.yr, n.n)), sorted(zip(f.yr, f.n)), p); self.assertTrue(np.isfinite(X(D[D.yr.between(2011, 2026)])[:, 0]).all(), p)

    def test_a_board_that_moved(self):
        """picks moved, two players at one pick, some gone, one nobody had listed, a weight that has come in"""
        for p in POS:
            LB.live = REAL; was, _ = LB.frame(p); known = was[(was.yr == 2027) & was.last_college.notna()].n.tolist()
            def change(f):
                i = f.index[f.st == "proj"]; keep = [j for j in i if f.n[j] in known[:6]]; self.assertGreaterEqual(len(keep), 3, p); f = f.drop([j for j in i if j not in keep])
                f.loc[keep, "pick"] = f.loc[keep, "pick"] + 7; f.loc[keep[1], "pick"] = f.pick[keep[0]]; new = f.loc[keep[0]].copy(); new["n"], new["pick"] = "Nobody Listed", 200.0; f.loc[max(f.index) + 1] = new
                if p == "TE": f["wt"] = f.wt.astype(float); f.loc[keep[0], "wt"] = 270.0
                return f
            self.put(change); D, _ = LB.frame(p); a, b = was[was.yr < 2027], D[D.yr < 2027]; f, _ = LB.live(p); f = f[f.st == "proj"]; n = D[D.yr == 2027].reset_index(drop=True)
            pd.testing.assert_frame_equal(a.drop(columns="X").reset_index(drop=True), b.drop(columns="X").reset_index(drop=True)[[c for c in a if c != "X"]], check_dtype=False); np.testing.assert_array_equal(X(a), X(b))      # nothing drafted moved
            self.assertEqual(list(n.n), list(f.n), p); self.assertEqual(list(n.pick), list(f.pick), p); self.assertEqual(int(n.pick.duplicated().sum()), 1, p); self.assertTrue(n.best_two.isna().all(), p)
            school = n.last_college.fillna(n.college); self.assertTrue(school[n.n != "Nobody Listed"].notna().all(), p); self.assertTrue((n.status == "projected").all(), p); self.assertTrue(school[n.n == "Nobody Listed"].isna().all(), p)
            if p == "TE": self.assertEqual(X(n)[0, 1], 270.0 - LB.RT.TE_HEAVY)      # the live weight is what the model reads
            if p != "WR": np.testing.assert_allclose(X(n)[:, 0], np.log(f.pick.values.astype(float)))

    def test_the_numbers_beside_the_odds(self):
        """(Dec 25, Gemini) position(), which writes the Prospects 2.0 tab's rows: draft slot alone goes by today's pick. It read the inputs file's, and anyone who had moved got the middle rookie's odds"""
        say, LB.say = LB.say, lambda *a: None
        try:
            for p in POS:
                LB.live = REAL; f, _ = REAL(p); real = LB.position(p); known = f[f.st == "proj"].n.tolist()[:5]; self.steady(real, p)
                def moved(f): i = f.index[f.n.isin(known) & (f.st == "proj")]; f.loc[i, "pick"] = f.loc[i, "pick"] + 11; f.loc[i[2], "pick"] = f.pick[i[1]]; u = f.index[(f.st == "proj") & f.pick.notna()]; f.loc[u, "rk"] = f.pick[u].rank(method="first"); return f
                self.put(moved); R = LB.position(p); self.steady(R, p); a, b = (x[x.yr < 2027].reset_index(drop=True) for x in (real, R)); pd.testing.assert_frame_equal(a, b)
                for n in known: self.assertLess(float(R.slot[(R.yr == 2027) & (R.name == n)].iloc[0]), float(real.slot[(real.yr == 2027) & (real.name == n)].iloc[0]) + (1e-9 if n != known[2] else 100), (p, n))      # eleven picks later, never better odds (one shares a pick)
                if p == "WR": at = lambda n: float(R.slot[(R.yr == 2027) & (R.name == n)].iloc[0]); self.assertGreater(at(known[1]), at(known[2]))      # at one pick, the receiver ranked first: his rank counts too
                if p == "QB": continue      # his projection is fit here, not read
                self.put(lambda f: f.assign(n=f.n.where(f.n != known[0], "Nobody Listed")))
                with self.assertRaisesRegex(AssertionError, "Nobody Listed", msg=p): LB.position(p)
        finally: LB.say = say
    def steady(self, R, p):
        n = R[R.yr == 2027].sort_values(["pick", "slot"], ascending=[True, False]); self.assertTrue(np.isfinite(n.slot).all(), p); self.assertGreater(n.slot.nunique(), len(n) // 2, p)
        self.assertTrue((np.diff(n.slot) <= 1e-9).all(), (p, list(zip(n.name, n.pick, n.slot))[:8]))

    def test_no_board(self):
        """the class has been drafted, or the next one has no board yet"""
        self.put(lambda f: f[f.st != "proj"])
        for p in POS: D, _ = LB.frame(p); self.assertEqual(int(D.yr.max()), 2026, p)

    def test_a_drafted_class_that_doesnt_match_still_stops(self):
        for say, change in (("a pick that moved", lambda f: f.assign(pick=f.pick.where(f.index != f.index[f.yr == 2025][0], 259.0))), ("a player missing", lambda f: f.drop(f.index[f.yr == 2025][0])),
                            ("a class drafted that the inputs don't have", lambda f: f.assign(st="fit"))):
            self.put(change)
            for p in POS:
                with self.assertRaises(AssertionError, msg=(say, p)): LB.frame(p)


if __name__ == "__main__": unittest.main(verbosity=1)
