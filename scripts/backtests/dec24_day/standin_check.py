#!/usr/bin/env python3
"""Fable's D24-12: did the stand-in odds of part R flatter M? (PLAN.md, part AA) usage: RAW_DIR LAB_DIR python3 standin_check.py
Classes 2011-2023, each held out, WR / RB / QB: today's model, Y and M scored once on real pre-draft odds and once on the odds the pick usually carries (part R's curve, fit without the class), trained on real odds both times, as R1 was."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.environ["LAB_DIR"]; sys.argv = ["lab", f"{LAB}/y2f.pkl", os.path.join(HERE, "../../../data/rookie-y2.json")]; sys.path.insert(0, os.path.join(HERE, "../y2_unified"))
from lab import *
P3 = ["WR", "RB", "QB"]; C2 = ("o", "Y", "oc", "Yc")
for c in C2: D[c] = np.nan
D["pdl0"] = D.pdl
for c in range(2011, 2024):
    te = (D.yr == c).values; tr = D[~te]; g = pick(tr); T = D[te].copy(); U = T.copy(); a1 = tr.drop_duplicates("gid")
    for p in P3:
        a = a1[a1.pos == p]; b = np.polyfit(np.log(a.pk), a.pdl, 2); m = (U.pos == p).values; U.loc[m, "pdl"] = np.clip(np.polyval(b, np.log(U.pk[m])), a.pdl.min(), a.pdl.max())
    D.loc[te, "o"], D.loc[te, "Y"], D.loc[te, "oc"], D.loc[te, "Yc"] = ours(tr, T), rebuild(tr, T, *g), ours(tr, U), rebuild(tr, U, *g)
D["M"], D["Mc"] = sig((lgt(D.o) + lgt(D.Y)) / 2), sig((lgt(D.oc) + lgt(D.Yc)) / 2); D = D[D.pos.isin(P3)]; L = D[D["last"]]; one = np.ones(len(L))
print(f"classes 2011-2023, each held out: {len(L)} WR / RB / QB, {int(L.y.sum())} hits, {len(D)} player-weeks")
g = lambda d, n, o, w: float(np.average(LL(d.y.values, d[n].values) - LL(d.y.values, d[o].values), weights=w))
for lab, d, w in (("every week", D, D.w1.values), ("season end", L, one)):
    for n in ("M", "Y"):
        show(f"{n} against today's, {lab}, real odds", n, "o", d, w, .05); show(f"{n} against today's, {lab}, stand-in odds", n + "c", "oc", d, w, .05)
        e = pd.Series(((LL(d.y.values, d[n + "c"].values) - LL(d.y.values, d.oc.values)) - (LL(d.y.values, d[n].values) - LL(d.y.values, d.o.values))) * w, index=d.index); lo, hi = boot(e.values / w, w, d.yr.values, .05); print(f"   the stand-in odds change {n}'s margin by {e.sum() / w.sum():+.4f} [90% {lo:+.4f}, {hi:+.4f}]")
    print(f"   what the swap costs each model, {lab}: today's {g(d, 'oc', 'o', w):+.4f}, Y {g(d, 'Yc', 'Y', w):+.4f}, M {g(d, 'Mc', 'M', w):+.4f}")
m, mc = g(D, "M", "o", D.w1.values), g(D, "Mc", "oc", D.w1.values); k = min(1., max(0., m / mc)) if mc < 0 else float("nan"); print(f"\nratio, real margin over stand-in margin, every week: {k:.2f} => part R's -0.0082 reads as about {-.0082 * k:+.4f} with real odds")
