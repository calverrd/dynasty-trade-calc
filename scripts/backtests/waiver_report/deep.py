"""Checks on W2 and R2 after Fable's review 13 (FREEZE.md; rule committed with this file, before it was run). python3 -W ignore deep.py REPO
1. W2 on the deep pool, 2016-2025: fit as in lab.py (pool A), graded only on players past the owner's leagues' rostered counts.
2. How often one season would favor W2, from its own season-to-season spread. 3. How much of R2's gain is only fixing the old line's lean."""
import os, sys, io, contextlib, math
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DEEP = {"QB": 53, "RB": 92, "WR": 118, "TE": 50}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(os.path.join(HERE, "lab.py")).read(), "lab.py", "exec"))
Dp = T[[a > DEEP[b] for a, b in zip(T.rk, T.pos)]]
assert 0 < len(Dp) < len(T)
print(f"## Deep pool: {len(Dp)} of pool A's {len(T)} player-weeks, 2016-2025")
a, b = cells(Dp, "w2"), cells(Dp, "ctl"); d = (a - b).dropna(); per = d.groupby("y").mean(); ys = per.index
bs = [per.loc[rng.choice(ys, len(ys)), "rho"].mean() for _ in range(20000)]
print(f"W2 vs the page: Spearman {b.rho.mean():.4f} -> {a.rho.mean():.4f} ({per.rho.mean():+.4f}, 90% range {np.percentile(bs, 5):+.4f} to {np.percentile(bs, 95):+.4f}), better {(per.rho > 0).sum()} of {len(per)} seasons, {len(d)} position-weeks; "
      f"top 3's points a game {b.top3.mean():.2f} -> {a.top3.mean():.2f}, better {(per.top3 > 0).sum()} of {len(per)}: {'NOT WORSE' if per.rho.mean() >= 0 and a.top3.mean() >= b.top3.mean() else 'WORSE'}")
for p in TOP:
    if p in a.index.get_level_values("pos"): x, y_ = a.xs(p, level="pos"), b.xs(p, level="pos"); print(f"    {p}: {len(x)} weeks, rho {y_.rho.mean():.3f} -> {x.rho.mean():.3f}, top 3 {y_.top3.mean():.2f} -> {x.top3.mean():.2f}")
q = (cells(T, "w2") - cells(T, "ctl")).dropna().groupby("y").rho.mean(); z = q.mean() / q.std(ddof=1); Phi = lambda v: 0.5 * (1 + math.erf(v / math.sqrt(2)))
print(f"\n## One season as a check (W2, pool A): season gains average {q.mean():+.4f}, spread {q.std(ddof=1):.4f}; a real gain of that size shows in one season {Phi(z):.0%} of the time, and misses half that size {Phi(-z / 2):.0%} of the time")
print("\n## R2: the old line with only its lean fixed (each season's lean taken from the seasons before it)")
for lab, u in (("risers", True), ("fallers", False)):
    D = Z[Z.up == u]; o, s = pd.Series(np.nan, index=D.index), pd.Series(np.nan, index=D.index)
    for y in range(2016, LAST + 1):
        tr, te = D[D.y < y], D[D.y == y]; o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[X], tr.nxt).predict(te[X]); s.loc[te.index] = te.exp + (tr.nxt - tr.exp).mean()
    E = D[D.y >= 2016]; m = lambda p: (p - E.nxt).abs().mean(); print(f"{lab}: old {m(E.exp):.3f}, lean fixed {m(s[E.index]):.3f}, fitted {m(o[E.index]):.3f}: the lean is {m(E.exp) - m(s[E.index]):+.3f} of the {m(E.exp) - m(o[E.index]):.3f} gain")
