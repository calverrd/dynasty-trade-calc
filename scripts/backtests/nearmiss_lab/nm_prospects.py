#!/usr/bin/env python3
"""Near-miss items 3, 4, 5-7 (PLAN.md). usage: nm_prospects.py FRAME_DIR SEASONS_PKL OUT"""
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
# ---------------- items 5-7: WR, on top of EPA per target
X0["epa_x_lr"] = X0.epa_t * (X0.lr - X0.lr.mean())
Qy = Q.copy(); Qy["ypc"] = Qy.yds / Qy.rec.replace(0, np.nan); okr = Qy.epa_t.notna() & Qy.ypc.notna()
bb, aa = np.polyfit(Qy.loc[okr, "ypc"], Qy.loc[okr, "epa_t"], 1)
X0["epa_res"] = [((Qy.epa_t - (aa + bb * Qy.ypc)) * Qy.f).get(k, np.nan) for k in key]
B = ["lr", "ed", "eb", "epa_t"]; PB = scoreX(X0[B], Y, yrs)
say(f"## Items 5-7, WR ({len(F)}, classes {yrs.min()}-{yrs.max()}): new bar = draft rank, early declare, early breakout, EPA per target (RPS {rps(PB, Y).mean():.4f}); k = 5")
for nm, cols in [("a) +catch rate above expected", B + ["cax"]), ("b) +catch composite", B + ["catch_comp"]), ("c) +yards per team target", B + ["ypt"]),
                 ("d) +EPA x draft rank", B + ["epa_x_lr"]), ("e) EPA after yards per catch (in place of EPA)", ["lr", "ed", "eb", "epa_res"])]:
    v, _ = verdict(scoreX(X0[cols], Y, yrs), PB, Y, yrs, 5, R); say(f"  {nm:48} {v}")
# item 7: profile-only (no pick) vs pick-only, 14+, held-out by class
k14 = R.index(14); y14 = Y[:, k14]
def one(cols):
    p = np.zeros(len(F))
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c; Xa, Xb = prep(X0[cols][tr], X0[cols][te])
        p[te] = LogisticRegression(C=C, max_iter=2000).fit(Xa, y14[tr]).predict_proba(Xb)[:, 1]
    return p
X0["lp"] = F.log_pick.values
for lab, prof in [("old profile (early declare, early breakout)", ["ed", "eb"]), ("new profile (+ EPA per target)", ["ed", "eb", "epa_t"])]:
    pp, pf = one(["lp"]), one(prof); rd = pd.Series(pf).rank(pct=True) - pd.Series(pp).rank(pct=True)
    q = rd.quantile([1 / 3, 2 / 3]).values; top = (rd >= q[1]).values; bot = (rd <= q[0]).values
    g = lambda m: (y14[m].mean() - pp[m].mean()) * 100
    gaps = []
    for _ in range(NB):
        cs = rng.choice(np.unique(yrs), len(np.unique(yrs))); ix = np.concatenate([np.where(yrs == c)[0] for c in cs])
        t = top[ix]; gaps.append((y14[ix][t].mean() - pp[ix][t].mean()) * 100)
    lo, hi = np.quantile(gaps, [0.05, 0.95])
    say(f"  item 7, {lab}: profile ranked well above pick (top third, n {top.sum()}) hit 14+ {100 * y14[top].mean():.0f}% vs pick says {100 * pp[top].mean():.0f}% (gap {g(top):+.1f} pts [{lo:+.1f}, {hi:+.1f}]); bottom third {100 * y14[bot].mean():.0f}% vs {100 * pp[bot].mean():.0f}%")
# ---------------- item 3: TE EPA per target
import pickle
S0 = pd.DataFrame(pickle.load(open(SP, "rb"))); ST = S0[S0.pos == "TE"].copy()
ST["cy"] = ST.groupby(["name", "yr"]).season.rank(method="dense").astype(int); ST["f"] = ST.cy.map(lambda k: CLASS_F[min(k, 5) - 1]); ST["epa"] = ST.tepa / ST.tg.replace(0, np.nan)
FT = pd.read_pickle(f"{FD}/frame_TE.pkl"); FT = FT[(FT.yr <= 2023) & FT.b2s.notna()].reset_index(drop=True)
RT = RUNGS["TE"]; YT = np.column_stack([(FT.b2s >= r).astype(float) for r in RT]); yt = FT.yr.values; XT = inputs(FT, "TE"); kt = list(zip(FT.name, FT.yr))
def tepa(gate, weight=True, career=False):
    s = ST[ST.tg >= gate]
    if career: v = s.groupby(["name", "yr"]).apply(lambda g: g.tepa.sum() / g.tg.sum(), include_groups=False)
    else:
        q = s.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"]); v = q.epa * (q.f if weight else 1)
    return [v.get(k, np.nan) for k in kt]
PT0 = scoreX(XT, YT, yt)
say(f"\n## Item 3, TE ({len(FT)}): bar = log pick, yard share (RPS {rps(PT0, YT).mean():.4f}); k = 5")
for nm, v, cols in [("a) gate 15+ targets", tepa(15), ["lp", "ys", "e"]), ("b) gate 30+ targets", tepa(30), ["lp", "ys", "e"]), ("c) raw, no class-year factor (20+)", tepa(20, False), ["lp", "ys", "e"]),
                    ("d) in place of yard share (20+)", tepa(20), ["lp", "e"]), ("e) career EPA per target (20+ seasons)", tepa(20, career=True), ["lp", "ys", "e"])]:
    XT["e"] = v; out, _ = verdict(scoreX(XT[cols], YT, yt), PT0, YT, yt, 5, RT); say(f"  {nm:44} {out}  (found for {np.mean(~np.isnan(np.array(v, float))):.0%})")
# ---------------- item 4: RB tiered with more inputs
SR = S0[S0.pos == "RB"].copy(); SR["cy"] = SR.groupby(["name", "yr"]).season.rank(method="dense").astype(int); SR["f"] = SR.cy.map(lambda k: CLASS_F[min(k, 5) - 1]); SR["epa"] = SR.tepa / SR.tg.replace(0, np.nan)
FR = pd.read_pickle(f"{FD}/frame_RB.pkl"); FR = FR[(FR.yr <= 2023) & FR.b2s.notna()].reset_index(drop=True)
RR = RUNGS["RB"]; YR = np.column_stack([(FR.b2s >= r).astype(float) for r in RR]); yr_ = FR.yr.values; XR = inputs(FR, "RB"); kr = list(zip(FR.name, FR.yr))
q = SR[SR.tg >= 15].sort_values("rs").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
XR["epa"] = [(q.epa * q.f).get(k, np.nan) for k in kr]; XR["ed"] = FR.early_declare.astype(float).values
say(f"\n## Item 4, RB ({len(FR)}): tiered vs separate fits with the same inputs; k = 3")
for nm, cols in [("a) + EPA per target (15+ targets, peak, class-year)", ["lp", "rs", "epa"]), ("b) + early declare", ["lp", "rs", "ed"]), ("c) + both", ["lp", "rs", "epa", "ed"])]:
    Ps, Po = scoreX(XR[cols], YR, yr_), scoreX(XR[cols], YR, yr_, fit_ordinal); P_old = scoreX(XR[["lp", "rs"]], YR, yr_)
    v, _ = verdict(Po, Ps, YR, yr_, 3, RR); v2, _ = verdict(Ps, P_old, YR, yr_, 3, RR)
    say(f"  {nm:52} tiered vs separate: {v}\n  {'':52} (separate with these inputs vs today's RB inputs: {v2})")
open(MYOUT, "w").write("\n".join(lines) + "\n")
