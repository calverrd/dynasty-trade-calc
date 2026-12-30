#!/usr/bin/env python3
"""The quick look that raised J64 (Dec 24 2026), redone on the live scorecard's own rows: what happened when our half was far from Sleeper's number, Weeks 13-15 of 2026. Report only: three weeks, seen before the plan was written.
  python3 -I peek.py RAW REPO      RAW: games.csv, db_playerids.csv, stats_2026.csv, snaps_2026.csv (as build_proj.py downloads them)
Rows are scorecard.py's: the last snapshot before kickoff, 1+ offensive snap, both numbers there, not ruled out; no stat line = 0 points. In these weeks the page showed the old fixed-weight blend, not today's learned mix."""
import importlib.util, json, os, shutil, sys, tempfile, warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
WEEKS, CUT, FLOOR = (13, 14, 15), 3.0, 5.0      # PLAN.md, "Hand-set"


def rows(raw, repo):
    """scorecard.py run as it is, on a copy of the data folder; its own grade() hands over the players it is about to grade."""
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(d + "/projlog"); [shutil.copy(os.path.join(repo, "data/projlog", f"2026-w{w}.json"), d + "/projlog") for w in WEEKS]; shutil.copy(os.path.join(repo, "data/lines-log.csv"), d)
        old = sys.argv; sys.argv = ["scorecard.py", raw, d]
        try:
            s = importlib.util.spec_from_file_location("scorecard_live", os.path.join(repo, "scripts/proj/scorecard.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        finally:
            sys.argv = old
        got, real = [], m.grade

        def grade(df, cols):
            out = real(df, cols); got.append((df.copy(), json.loads(json.dumps(out)))); return out
        m.grade = grade; m.main(); card = json.load(open(d + "/proj-scorecard.json"))["weeks"]
    keep = [next(df for df, out in got if out == card[f"2026-{w}"]["final"]).assign(week=w) for w in WEEKS]      # the rows behind the record the scorecard itself wrote
    return pd.concat(keep, ignore_index=True)


def line(name, q, rng):
    e = {c: q[c] - q.actual for c in ("ours", "sleeper", "blend")}; d = (e["blend"] ** 2 - e["sleeper"] ** 2).to_numpy(); v = np.quantile(d[rng.integers(0, len(d), (3000, len(d)))].mean(1), [.025, .975]); c = int((e["sleeper"].abs() < e["ours"].abs()).sum())
    print(f"{name:26s} n {len(q):4d} | projected - actual: ours {e['ours'].mean():+.2f}, Sleeper {e['sleeper'].mean():+.2f}, blend {e['blend'].mean():+.2f} | average miss: {e['ours'].abs().mean():.2f}, {e['sleeper'].abs().mean():.2f}, {e['blend'].abs().mean():.2f}"
          f" | Sleeper closer than ours {c} of {len(q)} | blend against Sleeper, squared error {d.mean():+.2f} [95% {v[0]:+.2f}, {v[1]:+.2f}]")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    R = rows(*sys.argv[1:]); A = R[R[["ours", "sleeper"]].max(axis=1) >= FLOOR]; rng = np.random.default_rng(64)
    print(f"2026 Weeks {WEEKS[0]}-{WEEKS[-1]}, {len(R)} player-games on the field with both numbers, {len(A)} with one of them at {FLOOR:g}+. Actual: PPR, a QB's interception -2. Ranges redraw player-games, so they read a little narrow.")
    for t, S in ((f"## One of the two at {FLOOR:g}+", A), ("## Everybody", R)):
        for p, q in (("RB, WR, TE", S[S.pos != "QB"]), ("QB", S[S.pos == "QB"])):
            print(f"\n{t}: {p}"); g = q.ours - q.sleeper
            for n, k in ((f"ours {CUT:g}+ below", g <= -CUT), (f"within {CUT:g}", g.abs() < CUT), (f"ours {CUT:g}+ above", g >= CUT)):
                if k.sum() > 4: line(n, q[k], rng)
