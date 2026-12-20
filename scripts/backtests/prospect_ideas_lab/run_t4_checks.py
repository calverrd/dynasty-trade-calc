#!/usr/bin/env python3
"""Test 4 follow-up checks (NOT pre-registered; written after the result, to try to break the two passes).
usage: run_t4_checks.py FRAME_DIR SEASONS_PKL OUT"""
import sys, os, numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "run_t4.py")).read().split("\nP0 = score(")[0]
FD, SP, OUT = sys.argv[1:4]
sys.argv = ["x", FD, SP, "/dev/null"]; exec(compile(src, "run_t4.py", "exec"))
lines.clear()
# raw (no age factor) and career versions
Qr = S[ok].sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
car2 = S[ok].groupby(["name", "yr"]).apply(lambda g: pd.Series({"epa_car": g.tepa.sum() / g.tg.sum(), "expl_car": g.expl.sum() / g.tg.sum()}), include_groups=False)
for c, v in {"epa_raw": Qr.epa_t, "expl_raw": Qr.expl_t, "epa_car": car2.epa_car, "expl_car": car2.expl_car}.items():
    X0[c] = [v.get(k, np.nan) for k in key]
def boot(d, sel=None):
    yy = yrs if sel is None else yrs[sel]; dd = d if sel is None else d[sel]
    by = pd.Series(dd).groupby(yy).mean(); cl = by.index.values; G = {c: dd[yy == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    lo, hi = np.quantile(bs, [0.05, 0.95]); return dd.mean(), lo, hi, int((by < 0).sum()), len(cl)
def wf(cols, first=2015):
    P = np.full_like(Y, np.nan)
    for c in np.unique(yrs[yrs >= first]):
        tr, te = yrs < c, yrs == c; Xa, Xb = prep(X0[cols][tr], X0[cols][te]); P[te] = fit_separate(Xa, Y[tr], Xb)
    return P
B = ["lr", "ed", "eb"]
base = rps(score(X0[B]), Y); wfb = rps(wf(B), Y)
say("Follow-up checks (written after the result; 90% class bootstrap, no Bonferroni)")
for nm, ex in [("+epa_t", ["epa_t"]), ("+expl_t", ["expl_t"]), ("+epa_t +expl_t", ["epa_t", "expl_t"]),
               ("+epa raw (no age factor)", ["epa_raw"]), ("+expl raw (no age factor)", ["expl_raw"]),
               ("+epa career", ["epa_car"]), ("+expl career", ["expl_car"]), ("epa_t in place of early breakout", None)]:
    cols = (B + ex) if ex else ["lr", "ed", "epa_t"]
    d = rps(score(X0[cols]), Y) - base; m, lo, hi, won, n = boot(d)
    e1 = boot(d, yrs <= 2016); e2 = boot(d, yrs >= 2017)
    w = rps(wf(cols), Y) - wfb; mw = np.nanmean(w[yrs >= 2015])
    say(f"  {nm:34} {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {won}/{n} | 2011-16 {e1[0]:+.4f} ({e1[3]}/{e1[4]}) 2017-23 {e2[0]:+.4f} ({e2[3]}/{e2[4]}) | walk-forward from 2015 {mw:+.4f}")
# what does the model say: standardized coefficients on all classes, 14+ rung
from sklearn.linear_model import LogisticRegression
for ex in (["epa_t"], ["expl_t"], ["epa_t", "expl_t"]):
    Xa, _ = prep(X0[B + ex], X0[B + ex]); k = R.index(14)
    m = LogisticRegression(C=C, max_iter=2000).fit(Xa, Y[:, k])
    say(f"  14+ fit, standardized coefs with {'+'.join(ex)}: " + ", ".join(f"{c} {v:+.2f}" for c, v in zip(B + ex, m.coef_[0])))
# who moves most (all classes, epa_t added): biggest gains / drops at 14+, held-out
P1 = score(X0[B + ["epa_t"]]); P0 = score(X0[B]); k = R.index(14)
F["d14"] = (P1[:, k] - P0[:, k]) * 100; F["hit14"] = Y[:, k]
up = F.sort_values("d14").tail(8); dn = F.sort_values("d14").head(8)
say("  biggest raises at 14+ (held-out, points): " + "; ".join(f"{r.name} {r.yr} {r.d14:+.0f} ({'hit' if r.hit14 else 'no'})" for r in up.itertuples()))
say("  biggest cuts at 14+: " + "; ".join(f"{r.name} {r.yr} {r.d14:+.0f} ({'hit' if r.hit14 else 'no'})" for r in dn.itertuples()))
say(f"  14+ hit rate, top 10% raised: {F.sort_values('d14').tail(41).hit14.mean():.0%}; top 10% cut: {F.sort_values('d14').head(41).hit14.mean():.0%}; all: {F.hit14.mean():.0%}")
open(OUT, "w").write("\n".join(lines) + "\n")
