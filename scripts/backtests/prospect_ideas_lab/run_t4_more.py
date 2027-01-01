#!/usr/bin/env python3
"""Test 4 extra checks (Dec 20, Gemini's two; a preview, not pre-registered; January reruns them formally):
(a) EPA per target z-scored within each college season before the class-year factor, so a change in ESPN's EPA scale
    can't move the input; (b) the same input for TEs. usage: run_t4_more.py FRAME_DIR SEASONS_PKL OUT"""
import sys, os, pickle, numpy as np, pandas as pd
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_tiers.py")).read().split("\nfor pos in [")[0]
FD, SP, OUT = sys.argv[1:4]
sys.argv = ["x", FD, "/dev/null"]; exec(compile(src, "run_tiers.py", "exec"))
CLASS_F = [1.25, 1.00, 0.80, 0.65, 0.50]
S0 = pd.DataFrame(pickle.load(open(SP, "rb")))
def boot(d, yrs):
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    lo, hi = np.quantile(bs, [0.05, 0.95]); return d.mean(), lo, hi, int((by < 0).sum()), len(cl)
for pos, mintg in [("WR", 30), ("TE", 20)]:
    S = S0[S0.pos == pos].copy()
    S["cy"] = S.groupby(["name", "yr"]).season.rank(method="dense").astype(int); S["f"] = S.cy.map(lambda k: CLASS_F[min(k, 5) - 1])
    ok = S.tg >= mintg; S["epa_t"] = S.tepa / S.tg.replace(0, np.nan)
    S["epa_z"] = np.nan; g = S[ok].groupby("season").epa_t; S.loc[ok, "epa_z"] = (S.loc[ok, "epa_t"] - g.transform("mean")) / g.transform("std")
    Q = S[ok].sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
    F = pd.read_pickle(f"{FD}/frame_{pos}.pkl"); F = F[(F.yr <= 2023) & F.b2s.notna()].reset_index(drop=True)
    R = RUNGS[pos]; Y = np.column_stack([(F.b2s >= r).astype(float) for r in R]); yrs = F.yr.values
    X = inputs(F, pos); key = list(zip(F.name, F.yr))
    X["epa"] = [(Q.epa_t * Q.f).get(k, np.nan) for k in key]; X["epaz"] = [(Q.epa_z * Q.f).get(k, np.nan) for k in key]
    def score(cols):
        P = np.zeros_like(Y)
        for c in np.unique(yrs):
            tr, te = yrs != c, yrs == c; Xa, Xb = prep(X[cols][tr], X[cols][te]); P[te] = fit_separate(Xa, Y[tr], Xb)
        return rps(P, Y)
    B = [c for c in X.columns if c not in ("epa", "epaz")]; base = score(B)
    say(f"## {pos}: {len(F)} players, peak season found ({mintg}+ targets) for {X.epa.notna().mean():.0%}; base inputs {B}")
    for nm, c in [("+EPA per target (as test 4)", "epa"), ("+EPA per target z-scored within season", "epaz")]:
        m, lo, hi, won, n = boot(score(B + [c]) - base, yrs)
        say(f"  {nm:40} RPS {m:+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{n}")
    say()
open(OUT, "w").write("\n".join(lines) + "\n")
