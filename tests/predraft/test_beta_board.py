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
NEW = max(LB.live(p)[0].yr.max() for p in POS)      # the newest class: on a board, or drafted since the inputs file was built


def BOARD(p):
    """the live file with its newest class on a board. Once it has been drafted: the same men, their picks taken as a board's"""
    f, d = REAL(p); return f.assign(st=f.st.where(f.yr < NEW, "proj")), d


class Board(unittest.TestCase):
    def tearDown(self): LB.live = REAL
    def put(self, change):
        def live(p): f, d = BOARD(p); f = change(f.copy()); return f[f.pick.notna()].reset_index(drop=True), d
        LB.live = live

    def test_todays_boards(self):
        for p in POS:
            D, _ = LB.frame(p); f, _ = REAL(p); n = D[D.yr >= LB.FIRST]
            self.assertEqual(sorted(zip(n.yr, n.n)), sorted(k for k in zip(f.yr, f.n) if p != "RB" or k[::-1] not in LB.mended.FULLBACKS), p)      # fullbacks are out (J109)
            self.assertTrue(np.isfinite(X(D[D.yr.between(2011, NEW - 1)])[:, 0]).all(), p)

    def test_a_board_that_moved(self):
        """picks moved, two players at one pick, some gone, one nobody had listed, a weight that has come in"""
        for p in POS:
            LB.live = BOARD; was, _ = LB.frame(p); known = was[(was.yr == NEW) & was.last_college.notna()].n.tolist()
            def change(f):
                i = f.index[f.st == "proj"]; keep = [j for j in i if f.n[j] in known[:6]]; self.assertGreaterEqual(len(keep), 3, p); f = f.drop([j for j in i if j not in keep])
                f.loc[keep, "pick"] = f.loc[keep, "pick"] + 7; f.loc[keep[1], "pick"] = f.pick[keep[0]]; new = f.loc[keep[0]].copy(); new["n"], new["pick"] = "Nobody Listed", 200.0; f.loc[max(f.index) + 1] = new
                if p == "TE": f["wt"] = f.wt.astype(float); f.loc[keep[0], "wt"] = 270.0
                return f
            self.put(change); D, _ = LB.frame(p); a, b = was[was.yr < NEW], D[D.yr < NEW]; f, _ = LB.live(p); f = f[f.st == "proj"]; n = D[D.yr == NEW].reset_index(drop=True)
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
                LB.live = BOARD; f, _ = BOARD(p); real = LB.position(p); known = f[f.st == "proj"].n.tolist()[:5]; self.steady(real, p)
                def moved(f): i = f.index[f.n.isin(known) & (f.st == "proj")]; f.loc[i, "pick"] = f.loc[i, "pick"] + 11; f.loc[i[2], "pick"] = f.pick[i[1]]; u = f.index[(f.st == "proj") & f.pick.notna()]; f.loc[u, "rk"] = f.pick[u].rank(method="first"); return f
                self.put(moved); R = LB.position(p); self.steady(R, p); a, b = (x[x.yr < NEW].reset_index(drop=True) for x in (real, R)); pd.testing.assert_frame_equal(a, b)
                for n in known: self.assertLess(float(R.slot[(R.yr == NEW) & (R.name == n)].iloc[0]), float(real.slot[(real.yr == NEW) & (real.name == n)].iloc[0]) + (1e-9 if n != known[2] else 100), (p, n))      # eleven picks later, never better odds (one shares a pick)
                if p == "WR": at = lambda n: float(R.slot[(R.yr == NEW) & (R.name == n)].iloc[0]); self.assertGreater(at(known[1]), at(known[2]))      # at one pick, the receiver ranked first: his rank counts too
                self.put(lambda f: f.assign(n=f.n.where(f.n != known[0], "Nobody Listed"))); N = LB.position(p); self.assertEqual(N.projected[N.name == "Nobody Listed"].tolist(), real.projected[(real.yr == NEW) & (real.name == known[0])].tolist(), p)      # the projection is fit here since Dec 31: a name no other file has gets his
        finally: LB.say = say
    def steady(self, R, p):
        n = R[R.yr == NEW].sort_values(["pick", "slot"], ascending=[True, False]); self.assertTrue(np.isfinite(n.slot).all(), p); self.assertGreater(n.slot.nunique(), len(n) // 2, p)
        self.assertTrue((np.diff(n.slot) <= 1e-9).all(), (p, list(zip(n.name, n.pick, n.slot))[:8]))

    def test_no_board(self):
        """the class has been drafted, or the next one has no board yet"""
        self.put(lambda f: f[f.st != "proj"])
        for p in POS: D, _ = LB.frame(p); self.assertEqual(int(D.yr.max()), NEW - 1, p)

    def test_a_drafted_class_that_doesnt_match_still_stops(self):
        for say, change in (("a pick that moved", lambda f: f.assign(pick=f.pick.where(f.index != f.index[f.yr == 2025][0], 259.0))), ("a player missing", lambda f: f.drop(f.index[f.yr == 2025][0])), ("a player too many", lambda f: pd.concat([f, f[f.yr == 2025].head(1).assign(pick=259.0)], ignore_index=True))):
            self.put(change)
            for p in POS:
                with self.assertRaises(AssertionError, msg=(say, p)): LB.frame(p)

    def test_the_day_after_the_draft(self):
        """(Dec 31) the class has real picks and the inputs file still has it as a board: read as it is in the live files, no results, a back's Day 3 rule by the real pick. Until then this stopped the file from the Sunday after the draft on"""
        say, LB.say = LB.say, lambda *a: None
        try:
            for p in POS:
                self.put(lambda f: f.assign(pick=f.pick.where(f.yr < f.yr.max(), f.pick + 3), st=f.st.where(f.yr < f.yr.max(), "final"))); g, _ = LB.live(p); D, _ = LB.frame(p); n = D[D.yr == D.yr.max()]; self.assertEqual(list(zip(n.n, n.pick)), list(zip(g.n[g.yr == g.yr.max()], g.pick[g.yr == g.yr.max()])), p)
                self.assertTrue(n.best_two.isna().all() and (n.status == "drafted").all(), p); R = LB.position(p); self.assertTrue(np.isfinite(R[["p_head", "p_any", "slot", "projected"]][R.yr == R.yr.max()].values).all(), p)
                if p == "RB": late = n.pick > 105; self.assertTrue((X(n)[late.values, 2] > 0).all() and (X(n)[~late.values, 2] == 0).all())
        finally: LB.say = say


if __name__ == "__main__": unittest.main(verbosity=1)
