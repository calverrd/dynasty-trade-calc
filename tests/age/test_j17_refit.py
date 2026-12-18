"""Unit tests for scripts/backtests/j17_role_refit/refit.py (J17 / R33, staged Dec 18 2026) on synthetic windows."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
spec = importlib.util.spec_from_file_location("j17", os.path.join(ROOT, "scripts/backtests/j17_role_refit/refit.py"))
J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)


def synth(n=3000, seed=4):
    rng = np.random.default_rng(seed); X = pd.DataFrame({c: rng.uniform(0, 1, n) for c in J.F + J.S})
    X["f4"] = X["f4"] * 20; X["s4"] = X["s4"] * 20
    X["nxt"] = 1 + 10 * X.f2 + 0.3 * X.f4 + 0.2 * X.s4 + rng.normal(0, 2, n); X["yr"] = rng.integers(2016, 2026, n)
    return X


class TestRefit(unittest.TestCase):
    def test_raw_units_equal_the_standardised_ridge(self):
        X = synth(); b0, w = J.fit_w(X)
        A = X[J.F].values; mu, sd = A.mean(0), A.std(0) + 1e-9
        m = Ridge(alpha=1.0).fit((A - mu) / sd, X.nxt.values)
        np.testing.assert_allclose(b0 + A @ np.array(w), m.predict((A - mu) / sd), atol=1e-8)

    def test_oof_never_sees_its_season(self):
        X = synth(); p1 = J.oof_blend(X)
        X2 = X.copy(); X2.loc[X2.yr == 2020, "nxt"] += 50          # change one season's targets
        p2 = J.oof_blend(X2)
        np.testing.assert_allclose(p1[(X.yr == 2020).values], p2[(X.yr == 2020).values])   # its own forecasts don't move
        self.assertFalse(np.allclose(p1[(X.yr != 2020).values], p2[(X.yr != 2020).values]))

    def test_cap_keeps_the_bonus_and_slope_one(self):
        Q = dict(c0=1.0, c1=0.7, c2=0.015, cap=15.0)
        at = 1.0 + 0.7 * 15 + 0.015 * 225
        np.testing.assert_allclose(J.apply_q(Q, [15.0, 16.0, 20.0]), [at, at + 1, at + 5])
        np.testing.assert_allclose(J.apply_q(Q, [10.0]), [1.0 + 7.0 + 1.5])
        x = np.linspace(0, 30, 301); y = J.apply_q(Q, x)
        self.assertTrue((np.diff(y) > 0).all())                  # increasing everywhere, continuous at the cap

    def test_fit_q_cap_is_the_training_quantile(self):
        rng = np.random.default_rng(1); x = rng.uniform(0, 25, 2000); y = 1 + 0.7 * x + 0.016 * x * x + rng.normal(0, 1, 2000)
        Q = J.fit_q(x, y)
        self.assertAlmostEqual(Q["cap"], float(np.percentile(x, 95))); self.assertEqual(Q["cap_q"], 95)
        self.assertAlmostEqual(Q["c2"], 0.016, delta=0.004)

    def test_confirm_waits_for_a_final_2026(self):
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "data", "stats"))
        try:
            cols = ["w", "tm", "opp", "py", "ptd", "int", "ry", "cy", "rtd", "ctd", "sttd", "rec", "p2", "r2", "c2", "fl", "car", "snpp", "tsh", "aysh"]
            for y in list(range(2016, 2026)) + [2026]:
                json.dump({"cols": cols, "final": y < 2026, "players": {f"p{i}": {"pos": "WR", "rows": [[w, "AAA", "BBB", 0, 0, 0, 0, 50, 0, 0, 0, 5, 0, 0, 0, 0, 1, 60, 0.2, 0.2] for w in range(1, 13)]} for i in range(3)}},
                          open(os.path.join(d, "data", "stats", f"{y}.json"), "w"))
            r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/j17_role_refit/refit.py"), d, os.path.join(d, "o.txt"), "--confirm"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn("waits for data/stats/2026.json to be final", r.stderr)
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
