"""Written AFTER lab.py's scored run (Dec 29 2026); no verdict comes from here. How fragile the two results are, how many tiers move, and RB with v3's wrong "no forty" flags put right (the page's own flags in their place).

    python3 after_run.py      # after_run.txt
"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; _s = importlib.util.spec_from_file_location("p2_average_lab", os.path.join(HERE, "lab.py")); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); L, say = Q.L, Q.say


def read(pos, name, D, V):
    S = np.array(L.SIX[pos]); step = np.r_[S[0], np.diff(S)]; t = (D.yr <= Q.LAST).values; A, VA = D[t].reset_index(drop=True), V[t].reset_index(drop=True); yr, best = A.yr.values, A.best_two.values.astype(float); o, v = Q.folds(pos, A, VA); q = Q.half(o, v); Y = best[:, None] >= S - 1e-9
    d = (Q.P2.loss(Y, q) - Q.P2.loss(Y, o)).mean(1); a, b, won = Q.P2.boot(d, yr, Q.A95); e = np.ones(len(A), bool); pn, po = Q.pairs(q @ step, best, yr, e), Q.pairs(o @ step, best, yr, e); w = Q.against([pn], [po], Q.A95 / 2); g = lambda ks: 100 * sum(pn[c][0] - po[c][0] for c in ks) / sum(po[c][1] for c in ks); cl = sorted(pn)
    say(f"\n{pos}, {name}: error {d.mean():+.4f} [95% {a:+.4f}, {b:+.4f}], lower in {won} of 13; order {100 * (w['now'] - w['was']):+.2f} [95% {100 * w['lo']:+.2f}, {100 * w['hi']:+.2f}], better in {w['better']} of 13"); one = {c: g([x for x in cl if x != c]) for c in cl}; say(f"  one class left out: order from {min(one.values()):+.2f} (without {min(one, key=one.get)}) to {max(one.values()):+.2f}; error without the three players it helped most {np.sort(d)[3:].mean():+.4f}")
    T = L.SPEC[pos]["tiers"]; tier = lambda p: [next(n for n, c in T.items() if x >= c) for x in 100 * p]; h = list(S).index(L.SPEC[pos]["head"]); to, tn = np.array(tier(o[:, h])), np.array(tier(q[:, h])); say(f"  tiers moved: {(to != tn).sum()} of {len(A)}. Players and hits by tier, page then average: " + "; ".join(f"{n} {(to == n).sum()}/{Y[to == n, h].sum()} then {(tn == n).sum()}/{Y[tn == n, h].sum()}" for n in T))
    k = np.arange(len(D)); co, cv = Q.two(pos, D, V, k < len(A), k >= len(A)); c = D[~t].reset_index(drop=True); return c, 100 * co[:, h], 100 * Q.half(co, cv)[:, h]


say("p2_average/after_run.py, written after the scored run. Classes 2011-2023, each held out, B2S; brackets 95%")
for pos in ("WR", "RB"):
    D, V, _ = Q.rows(pos); c, o, q = read(pos, "as run", D, V)
    if pos == "RB":
        nf = D.nf.astype(float); d3 = (V.pick > 105).values; have = nf.notna().values & (D.st != "proj").values; bad = have & d3 & (V.no_forty.values != nf.values); say(f"\nRB Day 3 'no forty' flags that differ between v3's inputs and the page: {bad.sum()}: " + ", ".join(f"{n} {y} (v3 {a:.0f}, page {b:.0f})" for n, y, a, b in zip(D.n[bad], D.yr[bad], V.no_forty[bad], nf[bad])))
        V2 = V.copy(); V2.loc[have, "nf_d3"] = nf[have] * d3[have]; c, o2, q2 = read(pos, "v3 given the page's flags", D, V2); i = np.argsort(-np.abs(q2 - q))[:6]; say("  current classes moved most by it (page, average as run, average with the page's flags): " + "; ".join(f"{c.n[x]} {c.yr[x]} {o[x]:.0f}% / {q[x]:.0f}% / {q2[x]:.0f}%" for x in i if c.yr[x] >= 2025))
# (added after the lines above were seen) the page's flags are themselves wrong for the six fullbacks of 2011-2013 (prospects_v3/README.md, item 5). A back ran if either file has his forty
V3_ = V.copy(); V3_.loc[have, "nf_d3"] = np.minimum(nf[have], V.no_forty[have]) * d3[have]; c, o3, q3 = read("RB", "v3 with every flag right (he ran if either file has his forty)", D, V3_)
D4 = D.copy(); X = np.stack(D4.X.values); X[have, 2] = np.minimum(nf[have], V.no_forty[have]) * d3[have]; D4["X"] = list(X); assert (np.abs(X - np.stack(D.X.values)).sum(1) > 0).sum() == 6; read("RB", "every flag right in both, so the page's own fault can't be the gain", D4, V3_)
say("  changes with every flag right (page as it is, average): " + "; ".join(f"{c.n[x]} {c.yr[x]} {o3[x]:.0f}% / {q3[x]:.0f}%" for x in np.argsort(-np.abs(q3 - o3)) if c.yr[x] >= 2025 and abs(q3[x] - o3[x]) >= 2))
open(os.path.join(HERE, "after_run.txt"), "w").write("\n".join(Q.out) + "\n")
