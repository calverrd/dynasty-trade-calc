#!/usr/bin/env python3
"""Written after the second set's result (Dec 28 2026): what the late-back input rests on, and how long new classes would take to settle it. Report only, classes 2011-2023. Same environment as lab.py; python3 after2.py -> out/after2.txt"""
import os, sys; sys.argv = ["lab2.py", ""]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lab as M, lab2 as Q   # noqa: E402
F, FIN, say = M.F, M.FIN, M.say; SETS, DEALS = 150, 10000      # as rookies_v3/gate.py (NUMBERS N242)
M.D0 = M.Z.load(); M.UU = {"RB": M.setup("RB")}; U = M.UU["RB"]; u = U["use"]; a = U["a"]; ins = {"fade": -1}; P, b = M.new("RB", U, ins); j = 2; assert F.SPEC["RB"]["rungs"][j] == 14
d = (F.ll(U["Y"], P) - F.ll(U["Y"], U["T"]))[:, j]; yr = U["yr"]; x = d[u]; z = np.sort(x); lo, hi = F.boot(x, yr[u], .05); late = u & (a.pick.values > Q.LATE)
say(f"# Late backs' points counting for less, by itself: {u.sum()} backs, classes 2011-2023, against the tab, hit mark (14): {x.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}]; lower for {(x < 0).sum()}; push {b.mean():.2f} log-odds a standard deviation (13 fits: {b.min():.2f} to {b.max():.2f})")
say(f"  without the three it helps most {z[3:].mean():+.4f}, without those and the three it hurts most {z[3:-3].mean():+.4f}; from the {late.sum()} picked after {Q.LATE} {d[late].sum() / u.sum():+.4f}, from the {(u & ~late).sum()} earlier picks {d[u & ~late].sum() / u.sum():+.4f}")
g = np.array([M.loss("RB", U, M.new("RB", U, ins, np.random.default_rng(100 + s).permutation(int(u.sum())))[0])[0].mean() for s in range(400)]) - M.loss("RB", U, U["T"])[0].mean(); g6 = np.array([M.loss("RB", U, M.new("RB", U, ins, np.random.default_rng(100 + s).permutation(int(u.sum())))[0])[1].mean() for s in range(400)]) - M.loss("RB", U, U["T"])[1].mean(); r6 = M.read("RB", U, P)["r"]; say(f"  dealt to other backs it does as well {np.mean(g <= x.mean()):.1%} of the time at the hit mark, {np.mean(g6 <= r6):.1%} over the six marks")
for nm, m in ((f"picked after {Q.LATE}, 10+ points a game", late & (a.ppg.values >= 10)), (f"picked by {Q.LATE}, 10+ points a game", u & ~late & (a.ppg.values >= 10))):
    say(f"\n{nm}: {m.sum()} backs, {int(U['Y'][m, j].sum())} hit; the tab said {U['T'][m, j].mean():.0%}, with the input {P[m, j].mean():.0%}. Rookie {a.ppg.values[m].mean():.1f} a game, best of Years 2-3 {np.maximum(a.y2, a.y3).values[m].mean():.1f}; went up {(np.maximum(a.y2, a.y3).values[m] > a.ppg.values[m]).sum()} of {m.sum()}")
    if "after" in nm: [say(f"   {yr[i]} {a['name'].values[i]}, pick {int(a.pick.values[i])}: rookie {a.ppg.values[i]:.1f}, Year 2 {a.y2.values[i]:.1f}, Year 3 {a.y3.values[i]:.1f}, answer {a.hit.values[i]:.1f}; the tab {U['T'][i, j]:.0%} -> {P[i, j]:.0%}") for i in np.flatnonzero(m)]
r = np.random.default_rng(5); n, t = (np.clip(v[u][:, j], .005, .995) for v in (P, U["T"])); y0 = yr[u]; ll = lambda Y, p: -(Y * np.log(p) + (1 - Y) * np.log(1 - p)); say("\nIf it is exactly right, how often new classes would prove it (a no-better form clears the margin 1 time in 10): ")
for k in (1, 2, 3, 5, 8):
    pw = []
    for _ in range(SETS): i = np.concatenate([np.flatnonzero(y0 == c) for c in r.choice(np.arange(2011, 2024), k, replace=False)]); s = lambda q: (lambda Y: (ll(Y, n[i]) - ll(Y, t[i])).mean(1))((r.random((DEALS, len(i))) < q[i]) * 1); pw.append((s(n) < np.quantile(s(t), .1) - 1e-12).mean())
    say(f"  {k} class{'es' if k > 1 else ''}: {np.mean(pw):.0%}")
open(os.path.join(M.HERE, "out", "after2.txt"), "w").write("\n".join(M.L) + "\n")
