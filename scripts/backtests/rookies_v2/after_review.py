"""Fable's review of Rookies 2.0 (Dec 22 2026), rerun here: the quarterbacks whose rookie year had already settled it, the highest odds, the pieces behind them, and the career number after a few games.

    python3 after_review.py      # writes after_review.txt and after_review.json from <pos>_odds.csv, <pos>_rookies.csv and <pos>_weeks.csv

Looks made after the four tests, so they explain; no model is refit or chosen from them.
"""
import json, math, os
import numpy as np, pandas as pd
import forms as F, grade as G
HERE = os.path.dirname(os.path.abspath(__file__)); L = []
def say(s=""): print(s, flush=True); L.append(s)
O = {p: pd.read_csv(os.path.join(HERE, f"{p.lower()}_odds.csv")) for p in F.SPEC}
def rng(d, yr): lo, hi = F.boot(d, yr); return f"{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], {int((pd.Series(d).groupby(yr).sum() < 0).sum())} of {len(np.unique(yr))} classes"

say("1. QB: SPLIT BY WHETHER THE ROOKIE YEAR SETTLED IT (a 20+ rookie season is already the hit)")
q = O["QB"]; h = 20; m = (q.games >= 2) & q[f"live{h}"].notna(); q = q[m].reset_index(drop=True); y = (q.hit >= h - 1e-9).astype(int).values; a, r = q[f"new{h}"].values / 100, q[f"live{h}"].values / 100; done = (q.y1 >= h - 1e-9).values; yr = q.yr.values; d = F.ll(y, a) - F.ll(y, r)
for n, w in (("all", np.ones(len(q), bool)), ("rookie year already a 20+ season", done), ("not settled", ~done)): say(f"  {n:34s} {w.sum():3d} players, {y[w].sum():2d} hits, {d[w].sum() / len(q):+.4f} of the whole difference")
u = ~done; say(f"  the {u.sum()} not settled: error new {F.ll(y, a)[u].mean():.4f}, live {F.ll(y, r)[u].mean():.4f}; new minus live {rng(d[u], yr[u])}; AUC new {F.auc(y[u], a[u]):.3f}, live {F.auc(y[u], r[u]):.3f}")
r2 = np.where(done, 1.0, r); say(f"  the live model with a settled rookie marked done: error {F.ll(y, r2).mean():.4f}, AUC {F.auc(y, r2):.3f}; new minus it {rng(F.ll(y, a) - F.ll(y, r2), yr)}")
say(f"  what the live model said for the {done.sum()} settled: {100 * r[done].min():.0f}% to {100 * r[done].max():.0f}%")
J = dict(QB=dict(done=int(done.sum()), rest=int(u.sum()), auc_live_done=round(F.auc(y, r2), 3), new=round(float(F.ll(y, a)[u].mean()), 4), live=round(float(F.ll(y, r)[u].mean()), 4)))      # what the tab says at QB
say("  at WR, RB and TE nobody is settled after one year: B2S needs a second season")

say("\n2. THE HIGHEST ODDS, answer not settled, season end, rookies with 2+ games")
P = []
for p, z in O.items():
    h = F.SPEC[p]["head"]; z = z[z.games >= 2]; P.append(pd.DataFrame(dict(pos=p, name=z.name, yr=z.yr, new=z[f"new{h}"], live=z[f"live{h}"], hit=z.hit >= h - 1e-9, got=z.hit, settled=(z.y1 >= h - 1e-9) & (p == "QB"), career=z.career, cset=z.y1 >= h - 1e-9, did=z.best_any >= h - 1e-9)))
P = pd.concat(P, ignore_index=True); U = P[~P.settled]
for c in ("new", "live"):
    for lo, hi in ((95, 101), (90, 95), (75, 90), (50, 75)):
        g = U[(U[c] >= lo) & (U[c] < hi)]; say(f"  {c:4s} {lo}-{min(hi, 100)}%: {len(g):2d} names, said {g[c].mean():.1f}%, {int(g.hit.sum())} hit ({100 * g.hit.mean():.0f}%){'' if hi < 95 else '; missed: ' + ', '.join(f'{x.name_} {x.yr} ({x[4]:.1f}%, finished {x.got:.1f})' for x in g[~g.hit].rename(columns=dict(name='name_')).itertuples()) if c == 'new' else ''}")
g = U[U.new >= 95]; k, n, miss = int((~g.hit).sum()), len(g), 1 - g.new.mean() / 100; say(f"  {k} or more misses in {n} if the odds were right ({100 * miss:.1f}% each): {100 * (1 - sum(math.comb(n, i) * miss ** i * (1 - miss) ** (n - i) for i in range(k))):.2f}%")
g = U[U.new >= 90]; say(f"  90% and up together: {len(g)} names, said {g.new.mean():.0f}%, {int(g.hit.sum())} hit ({100 * g.hit.mean():.0f}%); by position " + ", ".join(f"{p} {int(x.hit.sum())} of {len(x)}" for p, x in g.groupby("pos")))
c = P[(P.yr <= 2020) & ~P.cset & (P.career >= 75)]; say(f"  the career number at 75% and up, no hit season yet, classes 2011-2020: {len(c)} names, said {c.career.mean():.0f}%, {int(c.did.sum())} did ({100 * c.did.mean():.0f}%); at 90% and up {len(c[c.career >= 90])} names, {int(c[c.career >= 90].did.sum())} did")

say("\n3. A 95% CAP (not used: it would change a verdict after the fact)")
for p, z in O.items():
    h = F.SPEC[p]["head"]; w = ((z.games >= 2) & z[f"live{h}"].notna()).values; y = (z.hit >= h - 1e-9).astype(int).values; a, r = z[f"new{h}"].values / 100, z[f"live{h}"].values / 100; e = lambda s: (F.ll(y, np.clip(s, 0, .95)) - F.ll(y, r))[w].mean(); say(f"  {p}: new minus live {(F.ll(y, a) - F.ll(y, r))[w].mean():+.4f}, with the new model held to 95% {e(a):+.4f}")

say("\n4. THE PIECES BEHIND THE TOP, each class by a fit without it")
B = []
for p, S in F.SPEC.items():
    R, W = G.load(p); R, W = R[R.yr <= G.LAST], W[W.yr <= G.LAST]; pr = G.draft_day(p, R); R["prior"] = [pr[c][i] for i, c in enumerate(R.yr)]; E = F.after(R, W, F.FINAL, S)
    for cl in sorted(R.yr.unique()):
        A = E.assign(prior=pr[cl]); T, Q = A[A.yr != cl], A[A.yr == cl]; a, b = F.shown(T, Q, S); X = lambda D, s: np.column_stack([D.prior.values, s, D.y1.values, D.y1.values > 0]); p2 = T.y2.values > 0; go = F.chance(X(T, a), p2); m2 = F.line(X(T, a)[p2], T.y2.values[p2]); s2 = F.width(m2(X(T, a)[p2]), T.y2.values[p2] - m2(X(T, a)[p2]), 1.5); v = m2(X(Q, b))
        B.append(pd.DataFrame(dict(pos=p, name=Q.name.values, yr=cl, y1=Q.y1.values, y2=Q.y2.values, y3=Q.y3.values, proj=v, size=s2(v), plays=go(X(Q, b)))))
B = pd.concat(B, ignore_index=True); K = B[B.y2 > 0]
for lo, hi in ((0, 8), (8, 12), (12, 16), (16, 40)): g = K[(K.proj >= lo) & (K.proj < hi)]; e = g.y2 - g.proj; say(f"  projected {lo}-{hi if hi < 40 else ''} points in Year 2: {len(g):3d} who played, off by {e.mean():+.1f} on average, spread said {g['size'].mean():.1f}, real {np.sqrt((e ** 2).mean()):.1f}")
g = K[K.proj >= 12]; z = (g.y2 - g.proj) / g["size"]; say(f"  of {len(g)} projected at 12+, {int((z < -2).sum())} fell more than 2 spreads short: " + ", ".join(f"{x.name_} {x.yr} (projected {x.proj:.1f} after {x.y1:.1f}, got {x.y2:.1f})" for x in g[z < -2].rename(columns=dict(name="name_")).itertuples()))
for lo, hi in ((.93, 1.01), (.8, .93), (.5, .8)): g = B[(B.plays >= lo) & (B.plays < hi)]; say(f"  said {100 * lo:.0f}%+ to have a Year 2 season: {len(g):3d} players, said {100 * g.plays.mean():.0f}%, {100 * (g.y2 > 0).mean():.0f}% did")
g = B[B.y1 > 0]; say(f"  after a full rookie year, no Year 3 season: {100 * (g[g.y2 == 0].y3 == 0).mean():.0f}% when Year 2 was lost ({int((g.y2 == 0).sum())} players), {100 * (g[g.y2 > 0].y3 == 0).mean():.0f}% otherwise"); g = B[B.plays >= .8]; say(f"  the same among those said 80%+ to play Year 2: {100 * (g[g.y2 == 0].y3 == 0).mean():.0f}% ({int((g.y2 == 0).sum())}), {100 * (g[g.y2 > 0].y3 == 0).mean():.0f}%")

say("\n5. THE SHOWING RULE (any lead at season end and over the season): how often a no-better model passes")
for p, z in O.items():
    S = F.SPEC[p]; h = S["head"]; y = (z.hit >= h - 1e-9).astype(int).values; e = lambda s, k: F.ll(y, z[f"new{k}"].values / 100) - F.ll(y, z[f"live{k}"].values / 100); w = ((z.games >= 2) & z[f"live{h}"].notna()).values; end = pd.Series(np.where(w, e(0, h), 0)).groupby(z.yr).sum(); wk = 0
    for k in range(4, 16): v = ((z[f"gp_g{k}"] >= 2) & z[f"live_g{k}"].notna()).values; wk = wk + pd.Series(np.where(v, np.nan_to_num(e(0, f"_g{k}")), 0)).groupby(z.yr).sum()
    wk = wk + end; s = np.random.default_rng(5).choice([-1, 1], (20000, len(end))); say(f"  {p}: {100 * ((s @ end.values < 0) & (s @ wk.values < 0)).mean():.0f}% of random sign flips by class")

say("\n6. THE CAREER NUMBER BY GAMES PLAYED, classes 2011-2020, after team games 4 to 15")
C = []
for p, z in O.items():
    h = F.SPEC[p]["head"]; z = z[z.yr <= 2020]
    for k in range(4, 16): C.append(pd.DataFrame(dict(pos=p, name=z.name, yr=z.yr, k=k, gp=z[f"gp_g{k}"], c=z[f"career_g{k}"], did=z.best_any >= h - 1e-9)))
C = pd.concat(C); C = C[C.c.notna()]
for lo, hi in ((0, 0), (1, 3), (4, 6), (7, 17)):
    g = C[C.gp.between(lo, hi)]; t = g[g.c >= 50]; w = t.groupby(["pos", "name", "yr"]).did.max(); say(f"  {lo}-{hi} games played: all {len(g)} said {g.c.mean():.1f}%, {100 * g.did.mean():.1f}% did; at 50%+ {len(w)} players, said {t.c.mean():.0f}%, {int(w.sum())} did")
open(os.path.join(HERE, "after_review.txt"), "w").write("\n".join(L) + "\n"); json.dump(J, open(os.path.join(HERE, "after_review.json"), "w"), indent=1)
