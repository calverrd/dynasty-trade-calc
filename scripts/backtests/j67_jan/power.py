#!/usr/bin/env python3
"""How big a gain one new season can show: arithmetic for PLAN.md's bars, from 2022-2025 only (all seen). Reads out/dry.txt's figures' own rows again; no 2026. Same variables as j67.py. -> out/power.txt"""
import os, sys
from math import erf, sqrt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]; sys.path.insert(0, HERE); import j67 as J   # noqa: E401,E402
W = J.R2.W25.rng_; P = lambda x: .5 * (1 + erf(x / sqrt(2))); G, d, T, X = J.rows(); R = J.numbers(G, list(d["F"]), J.SEEN, os.path.expanduser("~/proj_lab/r2/ls.pkl")); dv = (R.ls_n - R.ppr) ** 2 - (R.live_n - R.ppr) ** 2; J.L.clear()
sd = lambda m: (lambda l, u, _: (u - l) / 3.92)(*W(dv[m], R[m])); one = [sd(R.season == s) for s in J.SEEN]; e, s4, n4, m4 = sum(one) / 4, sd(R.season > 0), len(R), dv.mean(); n1 = n4 / 4
s5 = sqrt((n4 * s4) ** 2 + (n1 * e) ** 2) / (n4 + n1); rng = (-1.96 * s5 * (n4 + n1) - m4 * n4) / n1; avg = (-.02 * (n4 + n1) - m4 * n4) / n1; both = min(rng, J.SIZE)
J.say(f"# Arithmetic, not a test: {n4} player-games of 2022-2025, all seen; a normal approximation; 2026 taken as the average seen season ({n1:.0f} games)\nseen gain {m4:+.4f}; standard error: one season {e:.4f}, four {s4:.4f}, five about {s5:.4f}\n2026 by itself must come in at or under: rule 1 {J.SIZE:+.4f} | rule 2 (five seasons, range below 0) about {rng:+.4f} | a 0.02 line on the five-season average instead: {avg:+.4f} (best season so far {dv.groupby(R.season).mean().min():+.4f})")
J.say("if the true gain is | 2026 below 0 | rules 1 and 2 | 0.02 on the five-season average")
for g in (0, m4, -.02, -.03, -.04): J.say(f"   {g:+.4f}         | {P((0 - g) / e):.0%}          | {P((both - g) / e):.0%}           | {P((avg - g) / e):.0%}")
c = -1.96 * e; J.say(f"a middle option, 2026 alone with its own 95% range below 0: needs about {c:+.4f}; passes " + ", ".join(f"{P((c - g) / e):.1%} at {g:+.4f}" for g in (0, m4, -.02, -.03)))
open(os.path.join(HERE, "out", "power.txt"), "w").write("\n".join(J.L) + "\n")
