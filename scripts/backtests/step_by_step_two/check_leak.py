#!/usr/bin/env python3
"""No number for a game may know that game: everything that happened in 2019 Week 10 is scrambled (the team tables, the quarterbacks' games, every man's snaps), the inputs are made again, and nothing for Week 10 or before may move while Week 11's must.
usage: (the folders steps2.py reads) python3 check_leak.py FOLDER_FOR_A_COPY"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REAL, D = os.path.expanduser(os.environ["PBP_DIR"]), sys.argv[1]; os.makedirs(D, exist_ok=True); sys.argv = ["steps2.py"]
for y in range(2012, 2026):
    b = pd.read_pickle(f"{REAL}/pbpt_{y}.pkl"); num = [c for c in b.select_dtypes("number").columns if c not in ("season", "week", "rain", "snow", "wind", "temp")]; b[num] = b[num].astype(float)      # the weather is known before the game here on purpose (PLAN.md)
    if y == 2019: m = b.week == 10; assert m.sum() > 20; b.loc[m, num] = b.loc[m, num] * 1.9 + 3
    b.to_pickle(f"{D}/pbpt_{y}.pkl")


def load(folder):
    os.environ["PBP_DIR"] = folder; s = importlib.util.spec_from_file_location("steps2", os.path.join(HERE, "steps2.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def moved(a, b, key, cols, what):
    q = a.merge(b, on=key, suffixes=("", "_x")); assert len(q) == len(a); ch = pd.DataFrame({c: (q[c].fillna(-9) - q[c + "_x"].fillna(-9)).abs() > 1e-9 for c in cols}); early = (q.season < 2019) | ((q.season == 2019) & (q.week <= 10)); late = (q.season == 2019) & (q.week == 11)
    bad = [c for c in cols if ch.loc[early, c].any()]; still = [c for c in cols if not ch.loc[late, c].any()]; print(f"{what}: {len(cols)} inputs, {int(early.sum())} rows up to 2019 Week 10: moved {bad or 'none'}; in Week 11 these don't move: {still or 'none'}"); return not bad and len(still) < len(cols)


M, N = load(REAL), load(D); S = M.A.load(); t0 = M.teams(S); S2 = S.copy(); w = (S2.season == 2019) & (S2.week == 10); c = ["attempts", "carries", "passing_yards", "ints", "passing_tds", "rushing_tds"]; S2[c] = S2[c].astype(float); S2.loc[w, c] = S2.loc[w, c] * 2 + 1
fact = ("at", "season", "week", "plays", "prate", "xrt", "xct", "attempts", "carries", "passing_tds", "rushing_tds", "passing_yards"); cols = [c for c in t0.select_dtypes("number").columns if c not in fact]; ok = moved(t0, N.teams(S2), M.T, cols, "teams")
d = M.A.rows(); X = d[M.K + ["team", "onfield", "offense_pct", "snap_ew"]].copy(); X2 = X.copy(); X2.loc[(X2.season == 2019) & (X2.week == 10), "offense_pct"] = .01; ok &= moved(M.hurt(X), M.hurt(X2), M.K, M.HURT, "injuries"); print("ok" if ok else "FAIL"); sys.exit(not ok)
