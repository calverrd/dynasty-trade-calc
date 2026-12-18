"""Unit tests for scripts/age/build_sell_table.py (J1, staged Dec 18 2026). The real parity check (2015-2024 against
the shipped table, every cell) needs nflverse files: `python3 -I scripts/age/build_sell_table.py RAW_DIR --parity`."""
import os, sys, unittest

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "age"))
import build_sell_table as BS  # noqa: E402


class TestSellTable(unittest.TestCase):
    def test_shipped_layout_groups(self):
        self.assertEqual(BS.groups_of([[35, 40], [31, 40], [19, 25], [19, 25], [6, 16], [6, 16]]), [[0], [1], [2, 3], [4, 5]])

    def test_pool_and_monotone(self):
        cells = [[8, 10], [9, 10], [5, 10], [1, 10]]          # band 1 above band 0: pooled
        g, merged = BS.monotone(cells, [[0], [1], [2], [3]])
        self.assertEqual((g, merged), ([[0, 1], [2], [3]], 1))
        self.assertEqual(BS.pool(cells, g), [[17, 20], [17, 20], [5, 10], [1, 10]])
        g, merged = BS.monotone([[9, 10], [5, 10], [1, 10]], [[0], [1], [2]])
        self.assertEqual(merged, 0)                            # already non-increasing: unchanged

    def test_build_reproduces_a_layout_from_its_own_rows(self):
        rng = np.random.default_rng(3)
        B = pd.DataFrame(dict(age=rng.uniform(22, 34, 400), ppg=rng.uniform(12, 22, 400)))
        B["y"] = (rng.uniform(size=400) < 0.9 - 0.03 * (B.age - 22)).astype(int)
        shipped = {"ages": [25, 27, 29, 30, 31], "top": [[0, 1]] * 6, "bot": [[0, 1]] * 6}
        t, notes, raw = BS.build(B, shipped, "monotone")
        self.assertEqual(t["med"], round(float(B.ppg.median()), 1))
        for side in ("top", "bot"):
            r = [k / n for k, n in t[side]]
            self.assertTrue(all(r[i + 1] <= r[i] + 1e-12 for i in range(len(r) - 1)))     # odds never rise with age
            self.assertEqual(sum(n for k, n in raw[side]), int(((B.ppg >= t["med"]) if side == "top" else (B.ppg < t["med"])).sum()))


if __name__ == "__main__":
    unittest.main()
