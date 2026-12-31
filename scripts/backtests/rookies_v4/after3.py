#!/usr/bin/env python3
"""Written to check Fable's review (Dec 28 2026). Reports only, classes 2011-2023; none of it is for choosing a form. Same environment as lab.py; python3 after3.py -> out/after3.txt
  1. the late-back lead with the line for a late pick moved, as a smooth slope, mark by mark, and with its two near misses counted as hits
  2. how weak a made-up input each position could still prove (rules 1-3), 30 tries each"""
import os, sys; sys.argv = ["lab2.py", ""]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, lab as M, lab2 as Q   # noqa: E402
F, say = M.F, M.say; TRIES = 30; NEAR = 13.7; BIG = 10      # BIG: a big rookie year, points a game, picked by the builder after seeing the lead (NUMBERS N246). NEAR: within 0.3 of the mark, set after seeing the 11 (N246)


def made(job):
    p, w, sd = job; U = dict(M.UU[p]); a = U["a"]; v = a[["y2", "y3"]].max(axis=1) if F.SPEC[p]["kind"] == "one" else a.nx; f = v + np.random.default_rng(900 + sd).normal(size=len(a)) * w; U["a"] = a.assign(fake=f); z = M.read(p, U, M.new(p, U, {"fake": 1})[0]); u = U["use"]; return z["d"], all(list(M.passes(z, 0).values())), np.corrcoef(f[u], v[u])[0, 1]


if __name__ == "__main__":
    M.AL = .00625; M.D0 = M.Z.load(); M.UU = dict(zip(M.POS, M.go(M.setup, M.POS))); U = M.UU["RB"]; a, u, y = U["a"], U["use"], U["Y"]; ppg, pick = a.ppg.values, a.pick.values; col = M.column
    def alone(x, sign, U=U): M.column = lambda c, A, V, tr: x if c == "x" else col(c, A, V, tr); P = M.new("RB", U, {"x": sign})[0]; return P, M.read("RB", U, P)
    say(f"# RB, {u.sum()} backs with 2+ games, each input alone against the tab; hit mark (14) / six marks / classes better of 13")
    for l in (80, 90, 100, 110, 120, 140): z = alone(np.where(pick > l, ppg, 0.0), -1)[1]; m = u & (pick > l) & (ppg >= BIG); say(f"  late means after pick {l}: {z['d']:+.4f} / {z['r']:+.4f} / {z['up']}; with {BIG}+ a game {m.sum()}, {int(y[m, 2].sum())} hit, the tab expected {U['T'][m, 2].sum():.1f}")
    z = alone(ppg * -np.log(pick.astype(float)), 1)[1]; say(f"  a smooth slope (points times earlier pick): {z['d']:+.4f} / {z['r']:+.4f} / {z['up']}")
    P = alone(np.where(pick > 100, ppg, 0.0), -1)[0]; e = (F.ll(y, P) - F.ll(y, U["T"]))[u].mean(0); say("  the filed form mark by mark: " + "  ".join(f"{r}: {x:+.4f}" for r, x in zip(F.SPEC["RB"]["rungs"], e)))
    m = u & (pick > 100) & (ppg >= BIG); say(f"  its {m.sum()} big rookie years, mark by mark, hits against what the tab expected: " + "  ".join(f"{r}: {int(y[m, k].sum())} / {U['T'][m, k].sum():.1f}" for k, r in enumerate(F.SPEC["RB"]["rungs"])) + f"; none at 14 by chance, if the tab is right: {np.prod(1 - U['T'][m, 2]):.1%}")
    y2 = y.copy(); near = m & (a.hit.values >= NEAR); y2[near, 2] = 1; q = (F.ll(y2, P) - F.ll(y2, U["T"]))[u, 2].mean(); say(f"  with its {near.sum()} near misses ({', '.join(f'{n} {h:.2f}' for n, h in zip(a['name'].values[near], a.hit.values[near]))}) counted as hits, pushes unchanged: {q:+.4f}")
    M.column = col; say(f"\\n# Made-up inputs, {TRIES} tries each: tie to the real Years 2-3, what they take off the hit mark, how often rules 1-3 hold".replace("\\n", "\n")); J = [(p, w, s) for p in M.POS for w in (8, 12, 16, 24) for s in range(TRIES)]; O = dict(zip(J, M.go(made, J)))
    for p in M.POS: say(f"  {p}: " + "; ".join(f"noise {w} (tie {np.mean([O[(p, w, s)][2] for s in range(TRIES)]):.2f}) {np.mean([O[(p, w, s)][0] for s in range(TRIES)]):+.4f}, {sum(O[(p, w, s)][1] for s in range(TRIES))} of {TRIES}" for w in (8, 12, 16, 24)))
    open(os.path.join(M.HERE, "out", "after3.txt"), "w").write("\n".join(M.L) + "\n")
