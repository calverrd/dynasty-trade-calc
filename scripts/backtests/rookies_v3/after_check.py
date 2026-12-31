#!/usr/bin/env python3
"""Written after the result, to check two points of Fable's review (Dec 28 2026). Reports only, classes 2011-2023, season end; same environment as lab.py. usage: python3 after_check.py -> out/after_check.txt
  1. each input put in by itself at every position, unchosen, against 2.0's own form at the hit mark
  2. how small a true gain the choosing step still finds: made-up inputs of known strength"""
import os, sys; sys.argv = ["lab.py", ""]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multiprocessing as mp, numpy as np, lab as Z   # noqa: E402
FIN = Z.F.FINAL; DRAWS = 30     # made-up inputs a row; as Fable's check (NUMBERS N242)
D = Z.load(); A = {p: {FIN: Z.state(D[p][0], D[p][1], FIN, Z.F.SPEC[p])} for p in Z.POS}; CL = range(2011, 2024)
KIND = {"Years 2-3 average + noise 16": ("nx", 16, Z.POS), "Years 2-3 average + noise 24": ("nx", 24, Z.POS), "Years 2-3 average + noise 32": ("nx", 32, Z.POS), "hit (1 or 0) + noise 1": ("hit", 1, Z.POS), "QB only, Years 2-3 average + noise 12": ("nx", 12, ["QB"])}


def fake(kind, sd):
    c, w, ps = KIND[kind]; r = np.random.default_rng(1000 + sd); o = {}
    for p in Z.POS: a = A[p][FIN]; v = (a.hit >= Z.F.SPEC[p]["head"] - 1e-9) * 1.0 if c == "hit" else a.nx; o[p] = {FIN: a.assign(late=v + r.normal(size=len(a)) * w if p in ps else 0.0)}
    return o


def score(job):
    X, ex = (A, (job[1],)) if job[0] == "real" else (fake(*job), ("late",)); P = {p: {FIN: Z.held(X[p][FIN], D[p][2], lambda e, p=p: Z.paths(Z.F.SPEC[p], ex), {})} for p in Z.POS}; return Z.table(D, X, P, FIN)


def keep(job): X = fake(*job); return np.mean([Z.gains(D, X, c, ["late"])["late"] <= Z.T_KEEP for c in (2012, 2017, 2022)])      # three of the thirteen choices, for time


if __name__ == "__main__":
    J = [("real", s) for s in Z.SIG + ["comp"]] + [(k, s) for k in KIND for s in range(DRAWS)]; H = [(k, s) for k in KIND for s in range(DRAWS)]
    with mp.get_context("fork").Pool(4) as o: T = o.map(score, J, chunksize=2); V = o.map(keep, H, chunksize=2)
    own = Z.table(D, A, {p: {FIN: Z.held(A[p][FIN], D[p][2], lambda e, p=p: Z.F.paths(Z.F.SPEC[p]), {})} for p in Z.POS}, FIN); d = {j: t.ll.values - own.ll.values for j, t in zip(J, T)}; pos = own.pos.values; yr = own.yr.values
    Z.say(f"# After the check: {len(own)} rookies with 2+ games, classes 2011-2023, season end, log loss at the hit mark, against 2.0's own form; point differences\n\n## Each input by itself, at every position, unchosen")
    for s in Z.SIG + ["comp"]: x = d[("real", s)]; Z.say(f"  {s:5s} all {x.mean():+.4f}  " + "  ".join(f"{p} {x[pos == p].mean():+.4f}" for p in Z.POS))
    q = pos == "QB"; lo, hi = Z.F.boot(d[("real", "late")][q], yr[q]); Z.say(f"  late at QB, 90% range [{lo:+.4f}, {hi:+.4f}]")
    Z.say(f"\n## Made-up inputs: what they are really worth (average of {DRAWS}, its standard error), and how often the choosing step keeps them ({DRAWS} each)")
    for k in KIND: Z.say(f"  {k}: worth {np.mean(w := [d[(k, s)].mean() for s in range(DRAWS)]):+.4f} ({np.std(w, ddof=1) / DRAWS ** .5:.4f}); kept {np.mean([v for h, v in zip(H, V) if h[0] == k]):.0%} of the time")
    open(os.path.join(Z.HERE, "out", "after_check.txt"), "w").write("\n".join(Z.L) + "\n")
