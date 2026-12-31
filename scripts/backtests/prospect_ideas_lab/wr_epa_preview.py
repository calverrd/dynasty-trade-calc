#!/usr/bin/env python3
"""Preview (owner, Dec 20): what the WR prospect odds look like with college EPA per target (test 4's passing input).
Not a change: the live model is untouched until January's red-team pass. Same inputs and fits as run_t4.py.
(1) settled classes 2011-2023, held out one class at a time: shown odds vs what happened, by rung and by odds band;
(2) classes 2024-2026 (not settled): today's inputs vs + EPA, fit on all of 2011-2023.
usage: wr_epa_preview.py FRAME_DIR SEASONS_PKL OUT"""
import sys, os, numpy as np, pandas as pd
T4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_t4.py"); FD, SP, OUT = sys.argv[1:4]; MYOUT = OUT
__file__ = os.path.abspath(T4); sys.argv = ["x", FD, SP, "/dev/null"]
exec(compile(open(T4).read().split("\nP0 = score(")[0], "run_t4.py", "exec")); lines.clear()
B0, B1 = ["lr", "ed", "eb"], ["lr", "ed", "eb", "epa_t"]
P0, P1 = score(X0[B0]), score(X0[B1])
say(f"## WR, settled classes {yrs.min()}-{yrs.max()} ({len(F)} players), each class's odds from a fit without it")
say("rung   happened   today's model   with EPA")
for j, r in enumerate(R): say(f"{r:>3}+   {100 * Y[:, j].mean():5.1f}%     {100 * P0[:, j].mean():5.1f}%         {100 * P1[:, j].mean():5.1f}%")
k = R.index(14)
say(f"\n14+ PPG odds band: players and how often they hit (today's model | with EPA)")
for lo, hi in [(0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01)]:
    a = (P0[:, k] >= lo) & (P0[:, k] < hi); b = (P1[:, k] >= lo) & (P1[:, k] < hi)
    say(f"  {int(lo * 100):>2}-{min(int(hi * 100), 100):>3}%:  n {a.sum():3} hit {100 * Y[a, k].mean() if a.any() else 0:4.0f}%  |  n {b.sum():3} hit {100 * Y[b, k].mean() if b.any() else 0:4.0f}%")
# top 10 per class by 14+ odds: hit rate
t0 = t1 = 0; n = 0
for c in np.unique(yrs):
    i = np.where(yrs == c)[0]; n += min(10, len(i))
    t0 += Y[i[np.argsort(-P0[i, k])[:10]], k].sum(); t1 += Y[i[np.argsort(-P1[i, k])[:10]], k].sum()
say(f"top 10 WRs per class by 14+ odds: today's model {100 * t0 / n:.0f}% hit 14+, with EPA {100 * t1 / n:.0f}% ({n} players)")
# ---- 2024-2026 classes
FA = pd.read_pickle(f"{FD}/frame_WR.pkl"); N = FA[FA.yr.between(2024, 2026)].reset_index(drop=True)
XN = inputs(N, "WR"); XN["epa_t"] = [peak.epa_t.get(kk, np.nan) for kk in zip(N.name, N.yr)]
out = {}
for nm, cols in [("now", B0), ("epa", B1)]:
    Xa, Xb = prep(X0[cols], XN[cols]); out[nm] = fit_separate(Xa, Y, Xb)
N["p14_now"], N["p14_epa"] = out["now"][:, k], out["epa"][:, k]; N["d"] = N.p14_epa - N.p14_now
N["exp_now"] = out["now"].sum(1); N["epa_found"] = XN.epa_t.notna()
say(f"\n## WR classes 2024-2026 ({len(N)} players; EPA found for {N.epa_found.mean():.0%}): fit on 2011-2023")
for c, G in N.groupby("yr"): say(f"  {c}: mean 14+ odds {100 * G.p14_now.mean():.1f}% -> {100 * G.p14_epa.mean():.1f}%")
for lab, G in [("raised most", N.nlargest(8, "d")), ("cut most", N.nsmallest(8, "d"))]:
    say(f"  {lab}:")
    for _, r in G.iterrows(): say(f"    {r['name']:24} {int(r.yr)} rank {int(r.class_rank) if r.class_rank == r.class_rank else '-':>3}  14+ {100 * r.p14_now:4.0f}% -> {100 * r.p14_epa:4.0f}%")
say("  top 12 by today's odds:")
for _, r in N.sort_values("p14_now", ascending=False).head(12).iterrows(): say(f"    {r['name']:24} {int(r.yr)}  14+ {100 * r.p14_now:4.0f}% -> {100 * r.p14_epa:4.0f}%")
N[["name", "yr", "class_rank", "p14_now", "p14_epa"]].to_csv(os.path.join(os.path.dirname(MYOUT), "wr_epa_preview_2024_26.csv"), index=False)
open(MYOUT, "w").write("\n".join(lines) + "\n")
# ---- drift check (added after the first run showed 2024-26 odds up 3-6 points): peak EPA per target by class,
# and the within-season z-scored version (run_t4_more.py's -0.0022 variant), which removes season-level drift
pk_all = peak.epa_t.rename("e").reset_index()
say("\npeak EPA per target (class-year weighted), mean by class: " + " ".join(f"{int(c)}:{v:.2f}" for c, v in pk_all.groupby("yr").e.mean().items()))
Sz = S[ok].copy(); Sz["z"] = Sz.groupby("season").epa_t.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
Qz = Sz.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"]); zz = Qz.z * Qz.f
X0["epa_z"] = [zz.get(kk, np.nan) for kk in key]; XN["epa_z"] = [zz.get(kk, np.nan) for kk in zip(N.name, N.yr)]
B2 = ["lr", "ed", "eb", "epa_z"]; P2 = score(X0[B2])
say(f"z-scored version, settled 2011-2023 held out: 14+ shown {100 * P2[:, k].mean():.1f}% vs happened {100 * Y[:, k].mean():.1f}%; RPS {rps(P2, Y).mean():.4f} vs today's {rps(P0, Y).mean():.4f} and raw EPA {rps(P1, Y).mean():.4f}")
t2 = sum(Y[np.where(yrs == c)[0][np.argsort(-P2[yrs == c, k])[:10]], k].sum() for c in np.unique(yrs)); say(f"  top 10 per class hit 14+: {100 * t2 / n:.0f}%")
Xa, Xb = prep(X0[B2], XN[B2]); N["p14_z"] = fit_separate(Xa, Y, Xb)[:, k]
for c, G in N.groupby("yr"): say(f"  {c}: mean 14+ odds today {100 * G.p14_now.mean():.1f}% -> z-scored EPA {100 * G.p14_z.mean():.1f}%")
say("  top 12 by today's odds (today -> raw EPA -> z-scored EPA):")
for _, r in N.sort_values("p14_now", ascending=False).head(12).iterrows(): say(f"    {r['name']:24} {int(r.yr)}  {100 * r.p14_now:4.0f}% -> {100 * r.p14_epa:4.0f}% -> {100 * r.p14_z:4.0f}%")
N["dz"] = N.p14_z - N.p14_now
for lab, G in [("z: raised most", N.nlargest(6, "dz")), ("z: cut most", N.nsmallest(6, "dz"))]:
    say(f"  {lab}: " + "; ".join(f"{r['name']} {int(r.yr)} {100 * r.p14_now:.0f}->{100 * r.p14_z:.0f}%" for _, r in G.iterrows()))
N[["name", "yr", "class_rank", "p14_now", "p14_epa", "p14_z"]].to_csv(os.path.join(os.path.dirname(MYOUT), "wr_epa_preview_2024_26.csv"), index=False)
open(MYOUT, "w").write("\n".join(lines) + "\n")
