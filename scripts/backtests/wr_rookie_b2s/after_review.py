"""Fable's review of Dec 22 2026, checked on this folder's own doubly held-out draft-day odds. python3 after_review.py  ->  after_review.txt. Diagnostics: nothing here changes the model or the verdict."""
import os, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
warnings.filterwarnings("ignore"); HERE = G.HERE; L = []; J = F.RUNGS.index(14)
def say(s=""): print(s, flush=True); L.append(s)


R = pd.read_csv(os.path.join(HERE, "rookies.csv")); W = pd.read_csv(os.path.join(HERE, "weeks.csv")); R = R[R.yr.between(2011, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True); W = W[W.yr.between(2011, 2023)]
prior = G.draft_day(R); R["prior"] = [prior[c][i] for i, c in enumerate(R.yr)]; F.PRIOR.update({c: dict(enumerate(prior[c])) for c in prior if c}); yr, b = R.yr.values, R.b2s.values; nx = (R.y2 + R.y3).values / 2; A = {k: F.after(R, W, k).assign(nx=nx) for k in range(4, 17)}; E = A[16]; m = (E.gP >= 2).values; cl = sorted(set(yr))
flips = np.array([[1 if (i >> j) & 1 else -1 for j in range(len(cl))] for i in range(2 ** len(cl))]); ppg, y1 = E.pts.values / np.maximum(E.gP.values, 1), R.y1.values


def plain(X, y, C=.3):
    o = np.zeros(len(y))
    for k in cl: a, q = yr != k, yr == k; Z = np.column_stack([prior[k]] + X); z = F.z_(Z[a]); o[q] = F.LogisticRegression(C=C, max_iter=3000).fit(z(Z[a]), y[a]).predict_proba(z(Z[q]))[:, 1]
    return o


def row(name, p, q, y):
    d = F.ll(y, p) - F.ll(y, q); c = np.array([d[m & (yr == k)].sum() for k in cl]); lo, hi = F.boot(d[m], yr[m]); say(f"  {name:46s} {F.ll(y, q)[m].mean():.4f}   {d[m].mean():+.4f} [{lo:+.4f}, {hi:+.4f}]   {(c < 0).sum()} of {len(cl)}   {np.mean(np.abs((flips * c).sum(1)) >= abs(c.sum()) - 1e-12):.4f}")


for head, v, what in (("B2S 14+", b, "b2s"), ("THE NEXT TWO YEARS ALONE: Years 2 and 3 averaged, 14+", nx, "next")):
    y = (v >= 14 - 1e-9).astype(int); P = G.held(E, F.in_season(what=what), prior)[:, J]; live = F.pooled(A, ["prior", "U", "A"], label="b2s" if what == "b2s" else "nx")[16][:, J]
    say(f"\n{head}: {y[m].sum()} hits, new model's error {F.ll(y, P)[m].mean():.4f}\n  {'rival':46s} error    new minus it [90%]            classes    sign flips")
    row("the converted live model (usage)", P, live, y); row("draft-day odds + points a game", P, plain([ppg], y), y); row("draft-day odds + Year 1 as B2S counts it", P, plain([y1], y), y); row("the same + points a game", P, plain([y1, ppg], y), y)
    d = F.ll(y, P) - F.ll(y, live); say("  new minus the converted live model, class by class: " + "  ".join(f"{k} {d[m & (yr == k)].mean():+.3f}" for k in cl))
    say("  by era, live then new: " + "  ".join(f"{u}-{w} {F.ll(y, live)[z].mean():.4f} {F.ll(y, P)[z].mean():.4f}" for u, w in ((2011, 2015), (2016, 2019), (2020, 2023)) for z in [m & (yr >= u) & (yr <= w)])); z = m & (yr >= 2020) & (R.name != "Tank Dell").values; say(f"  2020-2023 without Tank Dell: {F.ll(y, live)[z].mean():.4f} {F.ll(y, P)[z].mean():.4f}")
    for t, p in (("new", P), ("live", live)): say(f"  {t:5s}" + "   ".join(f"{int(100 * lo)}-{int(100 * min(hi, 1))}%: {g.sum()} names, said {p[g].mean():.0%}, hit {y[g].sum()}" for lo, hi in ((.5, 1.01), (.25, .5), (.1, .25), (0, .1)) for g in [m & (p >= lo) & (p < hi)]))
open(os.path.join(HERE, "after_review.txt"), "w").write("\n".join(L) + "\n")
