#!/usr/bin/env python3
"""Do the low and high ends still fit now that the shown number reads his whole team? (PLAN.md, part X)
usage: RAW_DIR LAB_DIR REPO python3 range_check.py
The production code (scripts/proj/ranges.py): range models fit on 2021 to the season before, on each season's own out-of-sample projections, then centred on the number the page shows. Two centres on the same rows:
the number before today (`before`) and today's (`now`), both as the page builds them (wk_page.pkl). 2022-2025, and 2026 Weeks 1-15 beside them."""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); LAB, REPO = os.environ["LAB_DIR"], os.environ["REPO"]; sys.path.insert(0, os.path.join(REPO, "scripts/proj"))
import ranges as RG
K = ["player_id", "season", "week"]; PO = ["QB", "RB", "WR", "TE"]; rng = np.random.default_rng(24)
F = pd.read_pickle(LAB + "/frame.pkl")["df"][K + ["td_dep"]].drop_duplicates(K)
BT = pd.read_pickle(LAB + "/frame.pkl")["train"][K].assign(built=True)   # amendment 1: the rows the live builder learns from (he had a target, a carry or a pass)
H = pd.read_pickle(LAB + "/stack.pkl"); H = H[H.season >= RG.RANGE_FIRST].merge(F, on=K, how="left").assign(proj=lambda d: d.ours); H = H[H.proj.notna() & H.ppr.notna()].merge(BT, on=K, how="left"); H["built"] = H.built.fillna(False).astype(bool)
Z = pd.read_pickle(LAB + "/wk_page.pkl"); T = Z[K + ["before", "now"]].merge(H, on=K, how="inner"); T = T[T.before.notna() & T.now.notna()]; assert not T.duplicated(K).any()
print(f"{len(T)} of {len(Z)} rows have both numbers and the range inputs; td_dep known for {T.td_dep.notna().mean():.0%}; range models learn from {RG.RANGE_FIRST} on: " + ", ".join(f"{s} {n}" for s, n in H[H.built].groupby("season").size().items()))
pin = lambda y, P: np.mean([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(RG.QS)], axis=0); out = []
for S in sorted(T.season.unique()):
    M = RG.fit_quantiles(H[(H.season < S) & H.built]); te = T[T.season == S].copy()
    for c in ("before", "now"):
        P = RG.player_ranges(None, te, te[c].values, models=M); te[c + "_lo"], te[c + "_mid"], te[c + "_hi"], te[c + "_pin"] = P[:, 0], P[:, 1], P[:, 2], pin(te.ppr.values, P)
    out.append(te)
Q = pd.concat(out); R = Q[Q.built]; ok = lambda a: .17 <= a <= .23
def tails(x, c): return (x.ppr < x[c + "_lo"]).mean(), (x.ppr > x[c + "_hi"]).mean()
def line(lab, x):
    b, n = tails(x, "before"), tails(x, "now"); d = (x.now_pin - x.before_pin); g = d.groupby(x.player_id).agg(["sum", "size"]).values; i = rng.integers(0, len(g), (3000, len(g))); z = g[i, 0].sum(1) / g[i, 1].sum(1)
    print(f"{lab:<16}{len(x):>6} rows | before {b[0]:.1%} below, {b[1]:.1%} above | now {n[0]:.1%} below, {n[1]:.1%} above {'ok' if ok(n[0]) and ok(n[1]) else 'OUTSIDE 17-23%'} | range error {x.before_pin.mean():.3f} -> {x.now_pin.mean():.3f}, {d.mean():+.4f} [95% {np.quantile(z, .025):+.4f}, {np.quantile(z, .975):+.4f}] | width {(x.before_hi - x.before_lo).median():.1f} -> {(x.now_hi - x.now_lo).median():.1f}")
    return ok(n[0]) and ok(n[1])
print("\n2022-2025"); A = R[R.season <= 2025]; good = [line(p, A[A.position == p]) for p in PO]; line("all", A)
print("\nby season, now, below / above: " + " | ".join(f"{p} " + " ".join(f"{s} {tails(x, 'now')[0]:.0%}/{tails(x, 'now')[1]:.0%}" for s, x in A[A.position == p].groupby("season")) for p in PO))
print("\n2026 Weeks 1-15"); B = R[R.season == 2026]; [line(p, B[B.position == p]) for p in PO]; line("all", B)
print("\nplayers whose number moved a point or more, 2022-2025"); m = (A.now - A.before); line("up", A[m >= 1]); line("down", A[m <= -1])
print("\nplayers the page shows at 8+ points, 2022-2025"); [line(p, A[(A.position == p) & (A.now >= 8)]) for p in PO]
print("\nwith the games where he was on the field and never got the ball (0 points), 2022-2025"); C = Q[Q.season <= 2025]; [line(p, C[C.position == p]) for p in PO]
print("  the same, shown at 5+ points"); [line(p, C[(C.position == p) & (C.now >= 5)]) for p in PO]
print("\n=> " + ("THE RANGES STILL FIT" if all(good) else "A TAIL IS OUTSIDE 17-23%"))
