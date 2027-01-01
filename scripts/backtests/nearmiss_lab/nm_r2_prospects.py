#!/usr/bin/env python3
"""Near-miss round 2, R2-A (TE EPA) and R2-G (RB tiered) (PLAN.md round 2). usage: nm_r2_prospects.py FRAME_DIR SEASONS_PKL OUT"""
import sys, os, numpy as np, pandas as pd
T4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prospect_ideas_lab", "run_t4.py")
FD, SP, OUT = sys.argv[1:4]
__file__ = os.path.abspath(T4)   # run_t4 finds run_tiers.py next to itself
MYOUT = OUT   # the exec'd lab sets its own OUT
sys.argv = ["x", FD, SP, "/dev/null"]; exec(compile(open(T4).read().split("\nP0 = score(")[0], "run_t4.py", "exec"))
lines.clear()
from sklearn.linear_model import LogisticRegression
def boot(d, yy, k):
    by = pd.Series(d).groupby(yy).mean(); cl = by.index.values; G = {c: d[yy == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    al = 0.10 / k; lo, hi = np.quantile(bs, [al / 2, 1 - al / 2]); return d.mean(), lo, hi, int((by < 0).sum()), len(cl)
def scoreX(X, Y, yy, fitter=None):
    fitter = fitter or fit_separate; P = np.zeros_like(Y)
    for c in np.unique(yy):
        tr, te = yy != c, yy == c; Xa, Xb = prep(X[tr], X[te]); P[te] = fitter(Xa, Y[tr], Xb)
    return P
def verdict(P, P0, Y, yy, k, R):
    d = rps(P, Y) - rps(P0, Y); m, lo, hi, won, n = boot(d, yy, k)
    rl = max(ll(P[:, j], Y[:, j]).mean() - ll(P0[:, j], Y[:, j]).mean() for j in range(len(R)))
    ok = hi < 0 and won > n / 2 and rl <= 0.005
    return f"RPS {m:+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{n}; worst rung {rl:+.4f} -> {'PASS' if ok else 'no'}", ok
import pickle
S0 = pd.DataFrame(pickle.load(open(SP, "rb")))
# ---------------- R2-A: TE EPA per target, new angles (bar = log pick, yard share)
ST = S0[S0.pos == "TE"].copy()
ST["cy"] = ST.groupby(["name", "yr"]).season.rank(method="dense").astype(int); ST["f"] = ST.cy.map(lambda k: CLASS_F[min(k, 5) - 1]); ST["epa"] = ST.tepa / ST.tg.replace(0, np.nan)
FT = pd.read_pickle(f"{FD}/frame_TE.pkl"); FT = FT[(FT.yr <= 2023) & FT.b2s.notna()].reset_index(drop=True)
RT = RUNGS["TE"]; YT = np.column_stack([(FT.b2s >= r).astype(float) for r in RT]); yt = FT.yr.values; XT = inputs(FT, "TE"); kt = list(zip(FT.name, FT.yr))
GATE = 20   # round 1's TE gate (PLAN item 3)
s = ST[ST.tg >= GATE].copy()
s["z"] = s.groupby("season").epa.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
peak = s.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
za = np.array([(peak.z * peak.f).get(k, np.nan) for k in kt], float)
e20 = np.array([(peak.epa * peak.f).get(k, np.nan) for k in kt], float)
l2 = ST.sort_values("season").groupby(["name", "yr"]).tail(2).groupby(["name", "yr"])[["tepa", "tg"]].sum(); l2 = l2[l2.tg >= GATE]
lc = np.array([(l2.tepa / l2.tg).get(k, np.nan) for k in kt], float)
assert np.nanstd(za) > 0 and np.nanstd(lc) > 0 and not np.allclose(np.nan_to_num(lc), np.nan_to_num(e20)), "degenerate angle"
PT0 = scoreX(XT, YT, yt)
say(f"## R2-A, TE ({len(FT)}, classes {yt.min()}-{yt.max()}): bar = log pick, yard share (RPS {rps(PT0, YT).mean():.4f}); k = 3")
for nm, v in [("a) EPA z-scored within season (20+ TEs)", za), ("b) EPA x yard share", e20 * (XT.ys.values - np.nanmean(XT.ys.values))), ("c) last two seasons pooled (20+ total)", lc)]:
    XT["e"] = v; out, _ = verdict(scoreX(XT[["lp", "ys", "e"]], YT, yt), PT0, YT, yt, 3, RT); say(f"  {nm:44} {out}  (found for {np.mean(~np.isnan(v)):.0%})")
# ---------------- R2-G: RB tiered, new angles (today's RB inputs, lp and rs)
FR = pd.read_pickle(f"{FD}/frame_RB.pkl"); FR = FR[(FR.yr <= 2023) & FR.b2s.notna()].reset_index(drop=True)
RR = RUNGS["RB"]; YR = np.column_stack([(FR.b2s >= r).astype(float) for r in RR]); yr_ = FR.yr.values; XR = inputs(FR, "RB")
Ps = scoreX(XR[["lp", "rs"]], YR, yr_)
say(f"\n## R2-G, RB ({len(FR)}, classes {yr_.min()}-{yr_.max()}): tiered vs today's separate fits (RPS {rps(Ps, YR).mean():.4f}); k = 2")
C_KEEP = C; C = 0.5   # a) less shrinkage in the tiered fit only (fit_ordinal reads the module's C)
Pa = scoreX(XR[["lp", "rs"]], YR, yr_, fit_ordinal); C = C_KEEP
v, _ = verdict(Pa, Ps, YR, yr_, 2, RR); say(f"  {'a) tiered, C = 0.5':40} {v}")
XR["lpxrs"] = (XR.lp - XR.lp.mean()) * (XR.rs - XR.rs.mean())
v, _ = verdict(scoreX(XR[["lp", "rs", "lpxrs"]], YR, yr_, fit_ordinal), Ps, YR, yr_, 2, RR); say(f"  {'b) tiered + log pick x rush share':40} {v}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
