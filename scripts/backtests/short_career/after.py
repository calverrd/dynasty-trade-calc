"""After J107's one run: checks without a rule, and the right count's odds for 2024-2027 written down before any result of those classes is read (out/locked_2024_2027.csv). python after.py"""
import os, sys
import numpy as np, pandas as pd
import lab as J
D = J.load(); p, q = J.score(D, "X0"), J.score(D, "X1"); h = J.MARKS.index(14); yr = D.yr.values; g = (yr >= J.FIRST) & (yr <= J.LAST); Y = np.stack([(D.best_two.values >= k - 1e-9) * 1. for k in J.MARKS], 1); d = J.loss(Y, q[0]) - J.loss(Y, p[0]); a = d[g].mean(1); hd = d[g][:, h]
J.say(f"every mark {a.mean():+.4f}; without the three who gain most {np.sort(a)[3:].mean():+.4f}; 14+ {hd.mean():+.4f}, without its three {np.sort(hd)[3:].mean():+.4f}"); J.say("by mark: " + " ".join(f"{k}+ {v:+.4f}" for k, v in zip(J.MARKS, d[g].mean(0))))
y = Y[g][:, h]; auc = J.L.roc_auc_score; J.say(f"hits and misses in the right order (AUC, 14+): {auc(y, p[0][g][:, h]):.4f} -> {auc(y, q[0][g][:, h]):.4f}; hits among the first {int(y.sum())} by odds: {int(y[np.argsort(-p[0][g][:, h])[:int(y.sum())]].sum())} -> {int(y[np.argsort(-q[0][g][:, h])[:int(y.sum())]].sum())}")
for s, r in ((1, "yes"), (0, "no")): z = g & (D.now_.values == s); w = g & (D.was.values == s); J.say(f"short career {r}: the site's count {int(w.sum())}, {Y[w][:, h].mean() * 100:.0f}% hit; the right count {int(z.sum())}, {Y[z][:, h].mean() * 100:.0f}% hit")
R2 = [("Round 1", 1, 32), ("Rounds 2-3", 33, 105), ("Day 3", 106, 300)]
for n, lo, hi in R2: z = g & D.pick.between(lo, hi).values & (D.was != D.now_).values; J.say(f"  {n}: {int(z.sum())} change, {int(Y[z][:, h].sum())} hit; the tab said {100 * p[0][z][:, h].mean():.0f}%, the right count {100 * q[0][z][:, h].mean():.0f}%")
T = D[g]; N = D[yr > J.LAST]; o = {c: 100 * J.L.odds("WR", T.assign(X=T[c]), N.assign(X=N[c]), "two", J.MARKS) for c in ("X0", "X1")}; W = J.L.W
f = pd.DataFrame(dict(yr=N.yr, pick=N.pick, name=N.name if "name" in N else N.n, short_site=N.was, short_right=N.now_, odds_site=o["X0"][:, h].round(1), odds_right=o["X1"][:, h].round(1), tier_site=W.tier(o["X0"][:, h] / 100), tier_right=W.tier(o["X1"][:, h] / 100)))
for k, v in enumerate(J.MARKS): f[f"r{v}"] = o["X1"][:, k].round(2)
f["name"] = f.name.where(f.name.notna(), N.get("n")); f.to_csv(f"{J.HERE}/out/locked_2024_2027.csv", index=False); m = f[f.tier_site != f.tier_right]
J.say(f"\n2024-2027, odds only, no result read: {len(f)} receivers, {int((f.short_site != f.short_right).sum())} counts change, {len(m)} change tier"); J.say(m.sort_values(["yr", "pick"])[["yr", "pick", "name", "odds_site", "odds_right", "tier_site", "tier_right"]].to_string(index=False)); open(f"{J.HERE}/out/after.txt", "w").write("\n".join(J.out_) + "\n")
