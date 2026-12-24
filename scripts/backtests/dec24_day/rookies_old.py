#!/usr/bin/env python3
"""The Year 2-3 rookie models and the classes nobody had scored: 1999-2010 (PLAN.md, part R). usage: RAW_DIR LAB_DIR python3 rookies_old.py [1|2]
1: today's model, M and its parts, fit on 2011-2023, scored once on 1999-2010. 2: the same models with 1999-2010 added to their training, scored on 2011-2023."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.environ["LAB_DIR"]; WHAT = sys.argv[1] if len(sys.argv) > 1 else "1"; SHUF = "--shuffle" in sys.argv
sys.argv = ["lab", f"{LAB}/y2f.pkl", os.path.join(HERE, "../../../data/rookie-y2.json")]; sys.path.insert(0, os.path.join(HERE, "../y2_unified"))
from lab import *     # y2_unified/lab.py, unchanged: F, D (2011-2023), ours, rebuild, pick, boot, LL, auc
import lab as L_
P3 = ["WR", "RB", "QB"]
# the prior for classes with no pre-draft odds: the odds a pick usually carries (2011-2023, log-odds on log pick and its square, by position)
new1 = D.drop_duplicates("gid")
O = F[F.yr.between(1999, 2010) & F.pos.isin(P3) & (F.k >= 4) & (F.gp >= 2)].copy()
for p in P3:
    a = new1[new1.pos == p]; x = np.log(a.pk); b = np.polyfit(x, a.pdl, 2); m = O.pos == p; O.loc[m, "pdl"] = np.clip(np.polyval(b, np.log(O.pk[m])), a.pdl.min(), a.pdl.max())
    print(f"prior from the pick, {p}: r2 {1 - ((a.pdl - np.polyval(b, x)) ** 2).sum() / ((a.pdl - a.pdl.mean()) ** 2).sum():.2f}; odds at picks 5 / 32 / 100: " + " / ".join(f"{100 * sig(np.polyval(b, np.log(k))):.0f}%" for k in (5, 32, 100)))
O["pj"] = O.pos.map(POS.index); O["mark"] = O.pos.map(HIT); O["y"] = (O.best >= O.mark).astype(float); O["r"] = O.best / O.mark; O["u"] = np.where(O.pos == "RB", (O.car + 2.5 * O.tgt) / O.k, O.U); O["pr"] = O.ppg / O.mark
O = O.sort_values(["pos", "gid", "k"]).reset_index(drop=True); O["w1"] = 1 / O.groupby("gid").k.transform("size"); O["last"] = O.k == O.groupby("gid").k.transform("max")
rep = lambda lab, n, o, d, w, a: show(lab, n, o, d, w, a)
if WHAT == "1":
    if SHUF:   # the grader's own check: shuffled results must not favor M
        g = O.drop_duplicates("gid")[["gid", "pos", "best"]]; g["b2"] = g.groupby("pos").best.transform(lambda s: s.sample(frac=1, random_state=5).values); O["best"] = O.gid.map(dict(zip(g.gid, g.b2))); O["y"] = (O.best >= O.mark).astype(float)
    g = pick(D); print("settings picked on 2011-2023:", g)
    O["o"] = ours(D, O); O["S"] = ours(D, O, True); O["Y"] = rebuild(D, O, *g); O["M"] = sig((lgt(O.Y) + lgt(O.o)) / 2)
    E = O[O["last"]]; print(f"\nPopulation: classes 1999-2010, never scored by these models; {len(E)} players, {int(E.y.sum())} hits ({', '.join(f'{p} {int((E.pos == p).sum())}/{int(E[E.pos == p].y.sum())}' for p in P3)}), {len(O)} player-weeks")
    for n in "MSY":
        rep(f"{n} against today's, every week", n, "o", O, O.w1.values, .05); rep(f"{n} against today's, season end", n, "o", E, np.ones(len(E)), .05)
    for n in ("o", "S", "Y", "M"):
        print(f"  {n}: AUC " + "  ".join(f"{p} {auc(q.y.values, q[n].values):.3f}" for p, q in E.groupby("pos")) + " | said/did " + "; ".join(f"{int(a*100)}-{int(b*100)}% {E[n][m].mean():.0%}/{E.y[m].mean():.0%} (n {m.sum()})" for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01)) for m in [E[n].between(a, b, inclusive="left")] if m.sum()))
    O[["pos", "yr", "n", "gid", "k", "y", "best", "o", "S", "Y", "M", "w1", "last", "pdl", "pk"]].to_pickle(f"{LAB}/rookies_old1.pkl")
else:
    # the older classes get their own level (a 0/1 column), so a lower-scoring era isn't read as worse players
    D["old"] = 0.0; O["old"] = 1.0; X0 = L_.X_
    def ours2(tr, te):
        o = np.zeros(len(te))
        for p in POS:
            a, b = tr[tr.pos == p], te[te.pos == p]
            if not len(b): continue
            X, Z = np.c_[X0(a, FEAT[p]), a.old], np.c_[X0(b, FEAT[p]), b.old]; mu, sd = X.mean(0), X.std(0) + 1e-9
            o[(te.pos == p).values] = np.minimum(*[LogisticRegression(C=C_POS.get(p, .3), max_iter=4000).fit((X - mu) / sd, (a.best >= m).astype(int)).predict_proba((Z - mu) / sd)[:, 1] for m in (HIT[p], ST[p])])
        return o
    f0 = L_.feats
    def feats2(tr, te):
        (E1, P1), (E2, P2) = f0(tr, te); return [(np.hstack([E1, tr.old.values[:, None]]), P1), (np.hstack([E2, te.old.values[:, None]]), P2)]
    def rebuild2(tr, te, ls, ldv, w):   # lab.py's rebuild with one more column, the era's level, barely penalized
        tr = tr[tr.k.isin(TRK) | tr["last"]]; wt = 1 / tr.groupby("gid").k.transform("size").values; (E, P), (Z, Q) = feats2(tr, te); n, m = E.shape; ks = [2] if w == 0 else [0, 1, 2, 3]; nr = len(ks)
        C = np.zeros((n * nr, 4 * nr)); Y = np.zeros(n * nr); W = np.zeros(n * nr)
        for a, k in enumerate(ks): i = np.arange(a * n, (a + 1) * n); C[i, P * nr + a] = 1; Y[i] = tr.r.values >= RUNG[k] - 1e-9; W[i] = wt * (1. if k == 2 else w)
        G = np.hstack([np.vstack([E] * nr), C]); Lm = np.r_[np.full(2 * NI, ls), np.full(8 * NI, ldv), np.full(4, ldv), .01, np.full(4 * nr, .01)]; b = np.zeros(G.shape[1])
        for _ in range(30):
            p = sig(G @ b); st = np.linalg.solve((G * (W * p * (1 - p) + 1e-9)[:, None]).T @ G + np.diag(Lm), G.T @ (W * (p - Y)) + Lm * b); b -= st
            if np.abs(st).max() < 1e-5: break
        return sig(Z @ b[:m] + b[m + Q * nr + ks.index(2)])
    for c in ("o", "Y", "o2", "Y2", "wo", "wY", "wo2", "wY2"): D[c] = np.nan
    for c in range(2011, 2024):   # settings (the grid) stay those M picks on 2011-2023, so only the data changes
        te = (D.yr == c).values; tr = D[~te]; g = pick(tr); t2 = pd.concat([tr, O]); D.loc[te, "o"] = ours(tr, D[te]); D.loc[te, "Y"] = rebuild(tr, D[te], *g); D.loc[te, "o2"] = ours2(t2, D[te]); D.loc[te, "Y2"] = rebuild2(t2, D[te], *g)
        if c >= 2016:
            tr = D[D.yr < c]; g = pick(tr); t2 = pd.concat([tr, O]); D.loc[te, "wo"] = ours(tr, D[te]); D.loc[te, "wY"] = rebuild(tr, D[te], *g); D.loc[te, "wo2"] = ours2(t2, D[te]); D.loc[te, "wY2"] = rebuild2(t2, D[te], *g)
    for a, b, c in (("M", "o", "Y"), ("M2", "o2", "Y2"), ("wM", "wo", "wY"), ("wM2", "wo2", "wY2")): D[a] = sig((lgt(D[b]) + lgt(D[c])) / 2)
    E = D[D["last"]]; print(f"\nPopulation: classes 2011-2023, {len(E)} players, {int(E.y.sum())} hits; training adds {O.gid.nunique()} WR / RB / QB of 1999-2010 ({int(O[O['last']].y.sum())} hits)")
    for n, b in (("o2", "o"), ("M2", "M"), ("M2", "o")):
        print(); rep(f"{n} against {b}, every week", n, b, D, D.w1.values, .025); rep("   season end", n, b, E, np.ones(len(E)), .025); rep("   walk-forward 2016-23", "w" + n, "w" + b, D, D.w1.values, .025)
    for n in ("o", "o2", "M", "M2"):
        print(f"  {n}: AUC " + "  ".join(f"{p} {auc(q.y.values, q[n].values):.3f}" for p, q in E.groupby("pos")) + " | said/did " + "; ".join(f"{int(a*100)}-{int(b*100)}% {E[n][m].mean():.0%}/{E.y[m].mean():.0%} (n {m.sum()})" for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01)) for m in [E[n].between(a, b, inclusive="left")] if m.sum()))
    D.to_pickle(f"{LAB}/rookies_old2.pkl")
