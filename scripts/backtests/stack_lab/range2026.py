"""The 2026 range of the version that ships, with enough draws to settle its last digits (two printouts gave the top end as -0.012 and -0.000 on 3,000 draws each). usage: RAW_DIR=... LAB_DIR=... python3 range2026.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from stamp import stamp
print(stamp(__file__))
import numpy as np, pandas as pd
Z = pd.read_pickle(os.environ["LAB_DIR"] + "/nocons.pkl"); rng = np.random.default_rng(7); A = "E+ model, ranks missing"
for lab, q in (("2022-2025", Z[Z.season <= 2025]), ("2026 Weeks 1-15", Z[Z.season == 2026])):
    e = (q[A] - q.ppr) ** 2 - (q.inc - q.ppr) ** 2; print(f"\n{lab}: {len(q)} player-games, squared error against the fixed mix {e.mean():+.4f}; by position " + " ".join(f"{p} {e[q.position == p].mean():+.3f}" for p in ("QB", "RB", "WR", "TE")))
    for nm, key in (("player clusters", q.player_id.values), ("season-week clusters", (q.season * 100 + q.week).values)):
        t = pd.DataFrame({"e": e.values, "n": 1.0}).groupby(key).sum().values; out = []
        for _ in range(100):
            ix = rng.integers(0, len(t), (1000, len(t))); v = t[ix].sum(1); out.append(v[:, 0] / v[:, 1])
        v = np.concatenate(out); print(f"   {nm:21s} ({len(t)}), 100,000 draws: [{np.percentile(v, 2.5):+.4f}, {np.percentile(v, 97.5):+.4f}]; share of draws below 0 {100 * (v < 0).mean():.1f}%")
