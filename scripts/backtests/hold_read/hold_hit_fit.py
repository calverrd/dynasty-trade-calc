#!/usr/bin/env python3
"""Hold odds refit (README, Dec 20): one logistic of 'ahead at 24 months' on the 2-year edge (m + hc24, the leave-season-out
curve) and the Hit read (d, clipped to +-0.5), against the 18 cells rebuilt on hc24. Leave one season out.
usage: hold_hit_fit.py BT3_DIR (holds T.pkl)"""
import os, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
HERE = os.path.dirname(os.path.abspath(__file__)); T = pd.read_pickle(os.path.join(sys.argv[1], "T.pkl"))
D_CLIP, CAL_TOL, CAL_MIN = 0.5, 0.03, 2000   # README: Hit read clip, calibration tolerance per tenth, rows per tenth
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
T = T[T.r24.notna()].copy(); T["e2"] = T.m + T.hc24; T["e2_old"] = T.m + T.h; T["up"] = (T.r24 > 0).astype(int)
T["dc"] = T.d.clip(-D_CLIP, D_CLIP); T["hit"] = np.where(T.d > 0.15, "plus", np.where(T.d < -0.15, "minus", "even"))
BANDS = [-9, -0.15, -0.05, 0, 0.05, 0.15, 9]
say(f"24-month panel: {len(T)} simulated trades, seasons {sorted(T.season.unique())}; ahead {T.up.mean():.1%}")
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-6, 1 - 1e-6)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1 - 1e-6)))
P_fit, P_cell, P_old = np.zeros(len(T)), np.zeros(len(T)), np.zeros(len(T))
for s in sorted(T.season.unique()):
    tr, te = T.season != s, T.season == s
    m = LogisticRegression(C=1e6, max_iter=1000).fit(T.loc[tr, ["e2", "dc"]], T.up[tr]); P_fit[te.values] = m.predict_proba(T.loc[te, ["e2", "dc"]])[:, 1]
    for col, P in (("e2", P_cell), ("e2_old", P_old)):
        b_tr = pd.cut(T.loc[tr, col], BANDS, labels=False); b_te = pd.cut(T.loc[te, col], BANDS, labels=False)
        rate = T[tr].assign(b=b_tr).groupby(["b", "hit"]).up.mean()
        P[te.values] = [rate.get((b, h), T.up[tr].mean()) for b, h in zip(b_te, T.hit[te])]
y = T.up.values
for nm, P in (("one fit (edge + Hit, hc24)", P_fit), ("18 cells on hc24", P_cell), ("18 cells on the shipped curve (today's card)", P_old)):
    say(f"  {nm:46} held-out log loss {ll(P, y).mean():.4f}, Brier {((P - y) ** 2).mean():.4f}")
m = LogisticRegression(C=1e6, max_iter=1000).fit(T[["e2", "dc"]], T.up)
b0, b1, b2 = m.intercept_[0], m.coef_[0][0], m.coef_[0][1]
say(f"\nfit on all five seasons: logit P(ahead) = {b0:+.4f} {b1:+.4f} x edge {b2:+.4f} x Hit (edge as a fraction, Hit clipped to +-{D_CLIP})")
T["pf"] = P_fit; T["tenth"] = pd.qcut(T.e2.rank(method="first"), 10, labels=False)
g = T.groupby("tenth").agg(edge=("e2", "mean"), shown=("pf", "mean"), actual=("up", "mean"), n=("up", "size")); g = g[g.n >= CAL_MIN]
worst = (g.actual - g.shown).abs().max()
say("calibration by edge tenth (held out): " + ", ".join(f"{100 * r.edge:+.0f}%: {100 * r.shown:.0f}/{100 * r.actual:.0f}" for _, r in g.iterrows()) + f"; worst miss {100 * worst:.1f} pts")
say("\nby-season spread (a fit within each season, Hit even):")
for e in (0.0, 0.10, 0.25):
    vals = []
    for s in sorted(T.season.unique()):
        X = T[T.season == s]; mm = LogisticRegression(C=1e6, max_iter=1000).fit(X[["e2", "dc"]], X.up); vals.append(mm.predict_proba(pd.DataFrame({"e2": [e], "dc": [0.0]}))[0, 1])
    say(f"  edge {100 * e:+.0f}%: all seasons {100 * m.predict_proba(pd.DataFrame({'e2': [e], 'dc': [0.0]}))[0, 1]:.0f}%, by season {min(vals) * 100:.0f}-{max(vals) * 100:.0f}%")
say("\ntoday's card vs the fit at band centres (Hit plus / even / minus):")
for e, lab in ((-0.25, "-15 or less (centre -25)"), (-0.10, "-15 to -5"), (-0.025, "-5 to 0"), (0.025, "0 to +5"), (0.10, "+5 to +15"), (0.25, "+15 or more (centre +25)"), (0.16, "+16 (just inside the top band)")):
    say(f"  {lab:28} " + " / ".join(f"{100 * m.predict_proba(pd.DataFrame({'e2': [e], 'dc': [d]}))[0, 1]:.0f}%" for d in (0.3, 0.0, -0.3)))
ok = ll(P_fit, y).mean() <= ll(P_cell, y).mean() and worst <= CAL_TOL
say(f"\nREADME rule: held-out log loss no worse than the hc24 cells and calibration within {100 * CAL_TOL:.0f} pts -> {'SHIP' if ok else 'no'}")
open(os.path.join(HERE, "hold_hit_fit_out.txt"), "w").write("\n".join(lines) + "\n")
