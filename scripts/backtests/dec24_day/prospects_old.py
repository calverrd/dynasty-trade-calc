#!/usr/bin/env python3
"""The prospect models with the 2005-2010 classes added to their training (PLAN.md, part P). The forms, inputs and strengths are live_on_b2s.py's (main:
scripts/backtests/prospects_v3), which are the live ones; one 0/1 column marks the older classes. usage: python3 prospects_old.py REPO(main) [--shuffle]"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); REPO = os.path.abspath(sys.argv[1]); SHUF = "--shuffle" in sys.argv; sys.argv = ["x", REPO]
sys.path.insert(0, os.path.join(REPO, "scripts/backtests/prospects_v3"))
from live_on_b2s import frame, RT, SPEC, PM, LogisticRegression, FIRST, LAST, OLD
POS = ["WR", "RB", "TE", "QB"]; rng = np.random.default_rng(24)
LL = lambda y, p: -(y * np.log(np.clip(p, .001, .999)) + (1 - y) * np.log(1 - np.clip(p, .001, .999)))
def odds(pos, T, Q, marks, era):
    X, Y = np.stack(T.X.values), np.stack(Q.X.values); b = T.best_two.values; nc = X.shape[1]
    if era: X, Y = np.c_[X, T.old.values], np.c_[Y, Q.old.values]
    if pos == "RB":
        n, nan = len(X), np.full(len(Y), np.nan); tr = np.arange(n + len(Y)) < n
        o, _, _, _ = RT.calibrated(np.vstack([X, Y]), np.r_[np.log1p(b), nan], np.r_[T.yr.values, Q.yr.values + 1000], [np.r_[(b >= k - 1e-9) * 1.0, nan] for k in marks], tr, ~tr); return np.minimum.accumulate(np.column_stack(o) / 100, 1)
    P = []
    for k in marks:
        y = b >= k - 1e-9; c = [0, 1] if pos == "TE" and k <= 12 else list(range(nc)); c = c + [nc] if era else c; s = RT.zfit(X[:, c])
        P.append(LogisticRegression(C=.2 if pos == "WR" else .3, max_iter=2000).fit(RT.zapp(X[:, c], s), y).predict_proba(RT.zapp(Y[:, c], s))[:, 1])
    return np.minimum.accumulate(np.column_stack(P), 1)
out = []
for pos in POS:
    S = SPEC[pos]; M = [S["second"], S["head"], S["top"]]; D, _ = frame(pos); D["old"] = (D.yr < FIRST) * 1.0
    A = D[D.yr.between(FIRST, LAST)].reset_index(drop=True); O = D[D.yr.between(*OLD)].reset_index(drop=True); assert A.yr.max() == LAST and len(O)
    if SHUF: A["best_two"] = A.best_two.sample(frac=1, random_state=3).values; O["best_two"] = O.best_two.sample(frac=1, random_state=3).values
    for c in range(FIRST, LAST + 1):
        T, Q = A[A.yr != c], A[A.yr == c]; a, b = odds(pos, T, Q, M, False), odds(pos, pd.concat([O, T], ignore_index=True), Q, M, True); wf = np.full((len(Q), 2, 3), np.nan)
        if c >= 2016: W = A[A.yr < c]; wf[:, 0], wf[:, 1] = odds(pos, W, Q, M, False), odds(pos, pd.concat([O, W], ignore_index=True), Q, M, True)
        for i, r in enumerate(Q.itertuples()):
            y = [(r.best_two >= k - 1e-9) * 1.0 for k in M]; out.append((pos, c, r.name, r.pick, r.best_two, *y, *a[i], *b[i], *wf[i, 0], *wf[i, 1]))
    print(f"{pos}: {len(A)} players of 2011-2023 ({int((A.best_two >= S['head'] - 1e-9).sum())} at {S['head']}+), {len(O)} of 2005-2010 added ({int((O.best_two >= S['head'] - 1e-9).sum())} hits)")
R = pd.DataFrame(out, columns=["pos", "yr", "name", "pick", "b2s"] + [f"{a}{j}" for a in ("y", "a", "b", "wa", "wb") for j in "012"])
def show(lab, e, d, al=.05):
    by = pd.DataFrame({"e": e, "yr": d.yr.values}).groupby("yr").e.agg(["sum", "size"]).values; ix = rng.integers(0, len(by), (20000, len(by))); z = by[ix, 0].sum(1) / by[ix, 1].sum(1)
    print(f"{lab}: {e.mean():+.4f} [90% {np.quantile(z, al):+.4f}, {np.quantile(z, 1 - al):+.4f}], better in {(by[:, 0] < 0).sum()} of {len(by)}")
for lab, d in [("all four", R)] + [(p, R[R.pos == p]) for p in POS]:
    e = LL(d.y1, d.b1) - LL(d.y1, d.a1); print(f"\n{lab}: error {LL(d.y1, d.a1).mean():.4f} -> {LL(d.y1, d.b1).mean():.4f}"); show("  headline mark, each class held out", e.values, d)
    show("  three marks averaged", np.mean([(LL(d[f"y{j}"], d[f"b{j}"]) - LL(d[f"y{j}"], d[f"a{j}"])).values for j in "012"], 0), d); w = d[d.yr >= 2016]; show("  walk-forward 2016-23, headline", (LL(w.y1, w.wb1) - LL(w.y1, w.wa1)).values, w)
    if lab != "all four":
        auc = lambda y, p: ((p[y == 1].values[:, None] > p[y == 0].values[None]).mean() + .5 * (p[y == 1].values[:, None] == p[y == 0].values[None]).mean()); n = int((d.a1 >= SPEC[lab]["tiers"]["Blue Chip"] / 100).sum()); top = lambda c: int(d.sort_values(c, ascending=False).head(n).y1.sum())
        print(f"  AUC {auc(d.y1, d.a1):.3f} -> {auc(d.y1, d.b1):.3f}; hits in the top {n} names {top('a1')} -> {top('b1')}; average said {d.a1.mean():.3f} -> {d.b1.mean():.3f}, did {d.y1.mean():.3f}")
