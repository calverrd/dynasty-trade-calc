"""Trying to break the WR rookie result after the filed test. python3 red_team.py  ->  red_team.txt. Nothing here changes the model or the verdict."""
import os, sys, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
warnings.filterwarnings("ignore"); HERE = G.HERE; L = []; J = F.RUNGS.index(14)
def say(s=""): print(s, flush=True); L.append(s)


R = pd.read_csv(os.path.join(HERE, "rookies.csv")); W = pd.read_csv(os.path.join(HERE, "weeks.csv")); R = R[R.yr.between(2011, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True); W = W[W.yr.between(2011, 2023)]
prior = G.draft_day(R); R["prior"] = [prior[c][i] for i, c in enumerate(R.yr)]; F.PRIOR.update({c: dict(enumerate(prior[c])) for c in prior if c}); yr, b = R.yr.values, R.b2s.values; y = (b >= 14 - 1e-9).astype(int); A = {k: F.after(R, W, k) for k in range(4, 17)}; E = A[16]; m = (E.gP >= 2).values
new = G.held(E, F.in_season(), prior); old = F.pooled(A, ["prior", "U", "A"])[16]; d = F.ll(y, new[:, J]) - F.ll(y, old[:, J]); cl = sorted(set(yr)); c = np.array([d[m & (yr == k)].sum() for k in cl]); n = np.array([(m & (yr == k)).sum() for k in cl])
say(f"season end, 2+ games: new minus converted live {d[m].mean():+.4f}")
say(f"by class: " + "  ".join(f"{k} {v / q:+.3f}" for k, v, q in zip(cl, c, n)))
f = np.array([[1 if (i >> j) & 1 else -1 for j in range(len(cl))] for i in range(2 ** len(cl))]); say(f"if the two were equal, how often luck alone does this by class (all {len(f)} sign flips): {np.mean(np.abs((f * c).sum(1)) >= abs(c.sum()) - 1e-12):.3f} two-sided")
say(f"dropping any one class: weakest {max((c.sum() - v) / (n.sum() - q) for v, q in zip(c, n)):+.4f}"); o = np.sort(d[m]); say(f"dropping its 5 best players: {o[5:].mean():+.4f}; its 5 best and 5 worst: {o[5:-5].mean():+.4f}")
say("\nIS THE CONVERTED LIVE MODEL A FAIR RIVAL? The same test against stronger versions of its shape")
rivals = {"live shape, points a game in place of usage": F.pooled(A, ["prior", "ppg", "A"])[16], "live shape with both": F.pooled(A, ["prior", "U", "ppg", "A"])[16], "live shape at season end only (no earlier weeks)": G.held(E.assign(u=E.use / E.tg), lambda T, Q: F.logit(lambda T, Q: [np.column_stack([x.prior, x.u, x.gP / x.tg]) for x in (T, Q)])(T, Q), prior),
          "logistic on the new model's own inputs": G.held(E, F.logit(lambda T, Q: [np.column_stack([x.prior, t, x.y1, x.y1 > 0]) for x, t in zip((T, Q), F.talent(T, Q, "healthy", F.shrink(T)[0]))]), prior)}
for C in (.1, 1.0, 10.0): rivals[f"live shape, strength {C} (live 0.3)"] = F.pooled(A, ["prior", "U", "A"], C=C)[16]
for k, P in rivals.items(): G.L.clear(); G.versus(f"{k}: error {F.ll(y, P[:, J])[m].mean():.4f}, AUC {F.auc(y[m], P[m, J]):.3f}. New minus it", new, P, m, yr, b, y); L.append(G.L[-1])
say("\nDOES THE HURT / BENCHED SPLIT CARRY IT? The new model with games counted three ways")
for how in ("healthy", "played", "team"): P = new if how == "healthy" else G.held(E, F.in_season(how), prior); say(f"  points per {how} game: error {F.ll(y, P[:, J])[m].mean():.4f}  AUC {F.auc(y[m], P[m, J]):.3f}  ladder {F.rps(b, P)[m].mean():.4f} | everyone drafted {F.ll(y, P[:, J]).mean():.4f}")
h = m & (E.gH >= 4).values; say(f"  rookies who missed 4+ games hurt and still played 2+: {h.sum()}, {y[h].sum()} hits. Error: converted live {F.ll(y, old[:, J])[h].mean():.4f}, new {F.ll(y, new[:, J])[h].mean():.4f}. Said: live {old[h, J].mean():.0%}, new {new[h, J].mean():.0%}, did {y[h].mean():.0%}")
say("\nIS IT JUST YEAR 1 ALREADY COUNTING? Year 1 is part of B2S, so the same comparison on what comes after"); nx = (R.y2 + R.y3).values / 2; mx = np.maximum(R.y2, R.y3).values; ppg = E.pts.values / np.maximum(E.gP.values, 1)
for lab, v, what in (("Years 2 and 3 averaged, 14+", nx, "next"), ("best of Years 2 and 3, 14+", mx, "one")):
    t = (v >= 14 - 1e-9).astype(int); P = G.held(E, F.in_season(what=what), prior); B = {k: A[k].assign(v=v) for k in A}; Q = F.pooled(B, ["prior", "U", "A"], label="v")[16]
    lone = np.zeros((len(E), 1)); two = lone.copy()
    for k in cl:
        a, q = yr != k, yr == k
        for o_, X in ((lone, ppg[:, None]), (two, np.column_stack([prior[k], ppg]))): z = F.z_(X[a]); o_[q, 0] = F.LogisticRegression(C=.3).fit(z(X[a]), t[a]).predict_proba(z(X[q]))[:, 1]
    say(f"  {lab}: {t[m].sum()} hits"); top = lambda p, k: t[[i for i in np.argsort(-p, kind="stable") if m[i]][:k]].sum()
    for nm, p in (("new", P[:, J]), ("converted live, retrained on this", Q[:, J]), ("rookie points a game alone", lone[:, 0]), ("draft-day odds + points a game", two[:, 0])): say(f"    {nm:34s} error {F.ll(t, p)[m].mean():.4f}  AUC {F.auc(t[m], p[m]):.3f}  hits in the top 20 / 30 / 40: {top(p, 20)} / {top(p, 30)} / {top(p, 40)}")
open(os.path.join(HERE, "red_team.txt"), "w").write("\n".join(L) + "\n")
