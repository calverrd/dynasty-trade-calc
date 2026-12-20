#!/usr/bin/env python3
"""Near-miss round 2, R2-C (PLAN.md round 2): QB ESPN weight, new angles. Same rows and scoring as item 1 (nm_espn_all.py).
usage: nm_r2_espn.py J24_SCRIPT REPO FRAME IDS ESPN_DIR OUT"""
import sys, numpy as np, pandas as pd
J24, REPO, FD, IDS, ED, OUT = sys.argv[1:7]
MYOUT = OUT   # the exec'd lab sets its own OUT
sys.argv = ["x", REPO, FD, IDS, ED, "/dev/null", "--with-sleeper"]
exec(compile(open(J24).read().split("\ndef shown(")[0], "j24_step1.py", "exec"))
lines.clear(); K = 3
SHIFT, START = 0.25, 15.0   # PLAN R2-C: fixed shift toward ESPN; page projection for "startable" QBs
def boot(d, wk, seasons, need):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = 0.10 / K
    lo, hi = np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2]); by = pd.Series(d).groupby(seasons).mean()
    return d.mean(), lo, hi, int((by < 0).sum()), len(by), (hi < 0 and (by < 0).sum() >= need), by
X = D[(D.position == "QB") & D.es.notna()].copy(); wk = (X.season * 100 + X.week).values; base = np.abs(X.ppr - X.page).values
say(f"## QB: {len(X)} rows with Sleeper, ours and ESPN, 2022-2025; page MAE {base.mean():.3f}; Bonferroni k = {K}; pass = range below 0 and 3 of 4 seasons")
V = {"a) ours + ESPN half each (Sleeper out)": (0.5 * X.ours + 0.5 * X.es, np.ones(len(X), bool)),
     f"b) fixed {SHIFT} shift toward ESPN": (X.page + SHIFT * (X.es - X.page), np.ones(len(X), bool)),
     f"c) a third each, page {START:.0f}+ only": ((X.sl + X.ours + X.es) / 3, (X.page >= START).values)}
for nm, (v, m) in V.items():
    d = (np.abs(X.ppr - v).values - base)[m]; mm, lo, hi, won, n, ok, by = boot(d, wk[m], X.season.values[m], 3)
    say(f"  {nm:40} n {m.sum()} MAE {mm:+.3f} [{lo:+.3f}, {hi:+.3f}] better {won}/{n} (" + " ".join(f"{s}:{x:+.3f}" for s, x in by.items()) + f") -> {'PASS' if ok else 'no'}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
