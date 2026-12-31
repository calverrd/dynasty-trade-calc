#!/usr/bin/env python3
"""Near-miss item 1 for every position (owner, Dec 20: "check all of the positions"; a follow-up after the QB result).
Same four reworks as nm_espn.py. usage: nm_espn_all.py J24_SCRIPT REPO FRAME IDS ESPN_DIR OUT"""
import sys, numpy as np, pandas as pd
J24, REPO, FD, IDS, ED, OUT = sys.argv[1:7]
MYOUT = OUT   # the exec'd lab sets its own OUT
sys.argv = ["x", REPO, FD, IDS, ED, "/dev/null", "--with-sleeper"]
exec(compile(open(J24).read().split("\ndef shown(")[0], "j24_step1.py", "exec"))
lines.clear(); K = 4; GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
def boot(d, wk, seasons, need):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = 0.10 / K
    lo, hi = np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2]); by = pd.Series(d).groupby(seasons).mean()
    return d.mean(), lo, hi, int((by < 0).sum()), len(by), (hi < 0 and (by < 0).sum() >= need)
sh = lambda x, g: x.page + g * (x.es - x.page)
for P in ["QB", "RB", "WR", "TE"]:
    X = D[(D.position == P) & D.es.notna()].copy(); wk = (X.season * 100 + X.week).values; base = np.abs(X.ppr - X.page).values
    say(f"## {P}: {len(X)} rows with Sleeper, ours and ESPN, 2022-2025; page MAE {base.mean():.3f}; Bonferroni k = {K}")
    V = {"a) a third each": (X.sl + X.ours + X.es) / 3, "c) ESPN in place of our half": X.sl + X.w * (X.es - X.sl),
         "d) median of the three": pd.concat([X.sl, X.ours, X.es], axis=1).median(axis=1)}
    for nm, v in V.items():
        d = np.abs(X.ppr - v).values - base; m, lo, hi, won, n, ok = boot(d, wk, X.season.values, 3)
        say(f"  {nm:32} MAE {m:+.3f} [{lo:+.3f}, {hi:+.3f}] better {won}/{n} seasons -> {'PASS' if ok else 'no'}")
    for cap, lab in [(0.5, "b) fitted weight, capped at 0.5"), (1.0, "(fitted weight, no cap)")]:
        pred = pd.Series(np.nan, X.index); used = {}
        for S in (2023, 2024, 2025):
            tr = X[X.season < S]; g = min(cap, GRID[np.argmin([np.abs(tr.ppr - sh(tr, gg)).mean() for gg in GRID])]); used[S] = float(g)
            te = X[X.season == S]; pred[te.index] = sh(te, g)
        m_ = pred.notna().values; d = np.abs(X.ppr - pred).values[m_] - base[m_]
        mm, lo, hi, won, n, ok = boot(d, wk[m_], X.season.values[m_], 2)
        say(f"  {lab:32} MAE {mm:+.3f} [{lo:+.3f}, {hi:+.3f}] better {won}/{n} seasons (walk-forward 2023-25; weights {used}) -> {'PASS' if ok else 'no'}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
