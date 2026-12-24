#!/usr/bin/env python3
"""The live Year 2-3 update (scripts/y2/y2_stage2.py) on the 1999-2010 classes, and two ways to better it (PLAN.md, part S).
usage: RAW_DIR LAB_DIR REPO python3 stage2_old.py check | dev | shrink | confirm FORM_F FORM_N | more   [--shuffle]
check: today's form fit on 2011-2023, scored once on 1999-2010. dev: forms compared inside 1999-2010 only. confirm: the form dev picked, scored once on 2011-2023, each class held out.
more: today's form with 1999-2010 added to its training, scored on 2011-2023.
shrink (part V): inside 1999-2010 only, today's separate fits held tighter or looser, beside the shared ones."""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore"); RAW, LAB, REPO = (os.environ[k] for k in ("RAW_DIR", "LAB_DIR", "REPO")); WHAT = sys.argv[1]; SHUF = "--shuffle" in sys.argv; SEED = int(os.environ.get("SHUF_SEED", 7)); ARGS = [a for a in sys.argv[2:] if not a.startswith("--")]
sys.path.insert(0, os.path.join(REPO, "scripts/y2")); sys.argv = ["x"]
import y2_stage2 as S2
S2.time.time = lambda: 0.; os_get = S2.get   # files on disk count as fresh: nothing is downloaded
LL = lambda y, p: -(y * np.log(np.clip(p, .001, .999)) + (1 - y) * np.log(1 - np.clip(p, .001, .999)))
lgt = lambda p: np.log(np.clip(p, .001, .999) / (1 - np.clip(p, .001, .999))); sig = lambda x: 1 / (1 + np.exp(-x)); rng = np.random.default_rng(24)

# ---- the live builder's own panel, on held-out end-of-rookie-year odds (part R's files): 1999-2010 by a fit on 2011-2023, 2011-2023 each class by a fit on the others
tw, done, started, cur, weekly = S2.load_inputs(RAW, first=1999)
new = pd.read_pickle(LAB + "/rookies_old2.pkl"); new = new[new["last"]]; old = pd.read_pickle(LAB + "/rookies_old1.pkl"); old = old[old["last"]]; assert new.yr.max() == 2023 and old.yr.max() == 2010
def panel(E):
    Y = {"pos": {}}
    for pos, x in E.groupby("pos"):
        col = {"TE": "tep", "QB": "qbp"}.get(pos, "fantasy_points_ppr")
        Y["pos"][pos] = {"players": [dict(gid=r.gid, yr=int(r.yr), n=r.n, now=100 * float(r.o), ppg=float(weekly[(r.gid, int(r.yr))][col].mean())) for r in x.itertuples() if (r.gid, int(r.yr)) in weekly]}
    T = S2.build_panel(Y, tw, done, started, weekly); assert T.season.max() <= 2025 and T.done.all(); return S2.feats(T)
N, O = panel(new), panel(old); N["old"], O["old"] = 0., 1.; O = O[O.pos != "TE"].copy()
if SHUF:   # results handed to other players of the same position and class-block: nothing may help
    for D in (N, O):
        g = D.drop_duplicates("gid")[["gid", "pos"]].copy(); g["to"] = g.groupby("pos").gid.transform(lambda s: s.sample(frac=1, random_state=SEED).values); src = {}
        for r in D.drop_duplicates(["gid", "si"]).itertuples(): src[(r.gid, r.si)] = (r.hit_s, r.hit2, r.hit3)
        to = dict(zip(g.gid, g.to)); z = [src.get((to[a], b), src.get((to[a], 2), (0, 0, 0))) for a, b in zip(D.gid, D.si)]; D["hit_s"], D["hit2"], D["hit3"] = [np.array([v[j] for v in z], float) for j in range(3)]

# ---- what is scored: after team games 4, 8 and 12 of Year 2 (hits in Year 2 or 3); the end of Year 2 for those who missed (hits in Year 3); games 4, 8 and 12 of Year 3 for those who missed Year 2
def rows(D):
    D = D[D.hit3.notna()].copy(); a = (D.si == 2) & (D.end == 0) & (D.k >= D.pos.map(S2.FIRST_K)); b = (D.si == 2) & (D.end == 1) & (D.hit2 == 0); c = (D.si == 3) & (D.end == 0) & (D.hit2 == 0) & (D.k >= D.pos.map(S2.FIRST_K))
    D["part"] = np.select([a, b, c], ["in Year 2", "after Year 2", "in Year 3"], ""); D = D[D.part != ""].copy(); D["y"] = np.where(D.part == "in Year 2", np.maximum(D.hit2, D.hit3), D.hit3).astype(float); D["w"] = 1 / D.groupby(["gid", "part"]).k.transform("size"); return D.reset_index(drop=True)   # amendment 1: once in each part (once overall gave a Year 2 hit, who has no later rows, more weight than a miss)
TF = lambda P: P[(P.end == 0) & ((P.si == 2) | (P.hit2 == 0)) & (P.imposs == 0)]            # fit_models' own training rows
TN = lambda P: P[(P.si == 2) & (P.hit2 == 0) & P.hit3.notna()]
FY, NY = (lambda q: q.hit_s.values.astype(float)), (lambda q: q.hit3.values.astype(float)); wF = lambda q: (1 / q.groupby(["gid", "si"]).k.transform("size")).values; wN = lambda q: (1 / q.groupby("gid").k.transform("size")).values
PO = ["WR", "RB", "TE", "QB"]
def cols(q, kind):   # one table for every position: point gaps as a share of the mark, and each position's own level
    X = q[S2.FX if kind == "F" else S2.NX].astype(float).copy()
    for c in ("m", "cush", "m_t", "cush_t", "cl_m", "sp", "sp_t"):
        if c in X: X[c] = X[c] / q["mark"]
    for p in PO[1:]: X[p] = (q.pos == p).astype(float)
    return X.values
def lr(X, y, w, C):
    if len(np.unique(y)) < 2: r = float(np.average(y, weights=w)); return lambda Z: np.full(len(Z), np.clip(r, .001, .999))
    mu, sd = X.mean(0), X.std(0) + 1e-9; m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y, sample_weight=w); return lambda Z: m.predict_proba((Z - mu) / sd)[:, 1]
def one(tr, te, kind, form, era=False):
    """form: 'own' = today's (a fit for each position, y2_stage2.py's inputs and strengths); 'poolC' = one fit for all positions at strength C; 'avgC' = the average of the two, in log-odds"""
    q, y, w = (TF(tr), FY, wF) if kind == "F" else (TN(tr), NY, wN); FE = (S2.FXP if kind == "F" else S2.NXP); r = np.full(len(te), np.nan)
    mult = float(form[3:]) if form.startswith("own") and form != "own" else 1.   # part V: 'own0.3' = today's fits at 0.3 times their strength C
    if form != "pool" and not form.startswith("pool"):
        for p in te.pos.unique():
            a, i = q[q.pos == p], (te.pos == p).values; e = [["old"]] if era else [[]]; c = FE[p] + e[0]; r[i] = lr(a[c].values.astype(float), y(a), w(a), S2.C_POS[p] * mult)(te[i][c].values.astype(float))
        if form.startswith("own"): return r
    C = float(form[4:] if form.startswith("pool") else form[3:]); g = lr(cols(q, kind), y(q), w(q), C)(cols(te, kind)); return g if form.startswith("pool") else sig((lgt(g) + lgt(r)) / 2)
def odds(tr, te, f="own", n="own", era=False):   # apply_models' rules
    F = np.where(te.imposs == 1, 0., one(tr, te, "F", f, era)); Nn = one(tr, te, "N", n, era); return np.where(te.part == "in Year 2", F + (1 - F) * Nn, np.where(te.part == "after Year 2", Nn, F))
def boot(d, w, yr, a):
    c = np.unique(yr); S = np.array([[(d * w)[yr == k].sum(), w[yr == k].sum()] for k in c]); i = rng.integers(0, len(c), (20000, len(c))); z = S[i, 0].sum(1) / S[i, 1].sum(1); return np.quantile(z, [a, 1 - a])
def show(lab, d, a, b, al=.05):
    e = (LL(d.y, d[b]) - LL(d.y, d[a])).values; w, yr = d.w.values, d.yr.values; lo, hi = boot(e, w, yr, al); by = [np.average(e[yr == c], weights=w[yr == c]) for c in np.unique(yr)]; A, B = (np.average(LL(d.y, d[c]), weights=w) for c in (a, b))
    print(f"{lab}: {A:.4f} -> {B:.4f}, {B - A:+.4f} [{100 - 200 * al:.4g}% {lo:+.4f}, {hi:+.4f}], better in {sum(v < 0 for v in by)} of {len(by)} | " + "  ".join(f"{p} {np.average(e[(d.pos == p).values], weights=w[(d.pos == p).values]):+.4f}" for p in PO if (d.pos == p).any())); return B - A, lo, hi, sum(v < 0 for v in by), len(by)
def said(d, c): return "; ".join(f"{int(a * 100)}-{int(min(b, 1) * 100)}% {np.average(d[c][m], weights=d.w[m]):.0%}/{np.average(d.y[m], weights=d.w[m]):.0%} (n {d.gid[m].nunique()})" for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01)) for m in [d[c].between(a, b, inclusive="left")] if m.sum())
head = lambda D, t: print(f"{t}: {D.gid.nunique()} players, {len(D)} rows, {int(D.drop_duplicates('gid')[['hit2', 'hit3']].max(axis=1).sum())} hits in Year 2 or 3 | " + ", ".join(f"{p} {x.gid.nunique()}" for p, x in D.groupby("pos")) + (" | SHUFFLED" if SHUF else ""))

RO, RN = rows(O), rows(N)
if WHAT == "check":
    head(RO, "classes 1999-2010"); RO["now"] = odds(N, RO); RO["frozen"] = RO.p0
    show("today's update against the frozen end-of-rookie-year odds", RO, "frozen", "now")
    for p, x in RO.groupby("part"): show(f"  {p}", x, "frozen", "now")
    print("  frozen, said / did:", said(RO, "frozen")); print("  today's, said / did:", said(RO, "now"))
elif WHAT in ("dev", "shrink"):
    head(RO, "development, classes 1999-2010 only"); FO = [f"{a}{c}" for a in ("pool", "avg") for c in (.1, .3, 1.)] if WHAT == "dev" else ["own0.03", "own0.1", "own0.3", "own3", "pool0.3", "avg1.0"]; f = TF(O).copy(); f = f[f.hit3.notna()]; f["w"] = wF(f); f["y"] = f.hit_s.astype(float); n = TN(O).copy(); n["w"] = wN(n); n["y"] = n.hit3.astype(float)
    for lab, q, k in (("F, this season", f, "F"), ("N, next season for those who missed", n, "N")):
        for form in ["own"] + FO:
            q[form] = np.nan
            for c in range(1999, 2011): te = (q.yr == c).values; q.loc[te, form] = one(O[O.yr != c], q[te], k, form)
        print(f"\n{lab}: {len(q)} rows, {q.gid.nunique()} players")
        for form in FO: show(f"  {form}", q, "own", form)
elif WHAT == "confirm":
    f, n = ARGS; head(RN, "classes 2011-2023, each held out"); T = N
    for c in ("own", "new", "w_own", "w_new"): RN[c] = np.nan
    for c in range(2011, 2024):
        te = (RN.yr == c).values; tr = T[T.yr != c]; RN.loc[te, "own"], RN.loc[te, "new"] = odds(tr, RN[te]), odds(tr, RN[te], f, n)
        if c >= 2018: tr = T[T.yr <= c - 2]; RN.loc[te, "w_own"], RN.loc[te, "w_new"] = odds(tr, RN[te]), odds(tr, RN[te], f, n)
    main = show(f"F {f}, N {n} against today's", RN, "own", "new", .0125)
    for p, x in RN.groupby("part"): show(f"  {p}", x, "own", "new")
    w = RN[RN.yr >= 2018]; wf = show("  only classes two years older or more, 2018-2023", w, "w_own", "w_new"); ps = [np.average(LL(x.y, x.new) - LL(x.y, x.own), weights=x.w) for _, x in RN.groupby("pos")]
    print("  today's, said / did:", said(RN, "own")); print("  new, said / did:", said(RN, "new")); c = [main[0] < 0 and main[2] < 0, main[3] > main[4] / 2, wf[0] < 0, max(ps) <= .005]; print(c, "=> PASS" if all(c) else "=> NO PASS")
elif WHAT == "more":
    RN = RN[RN.pos != "TE"].reset_index(drop=True); T = N[N.pos != "TE"]; head(RN, "classes 2011-2023, each held out (TE has no older classes)")
    for c in ("own", "new", "w_own", "w_new"): RN[c] = np.nan
    for c in range(2011, 2024):
        te = (RN.yr == c).values; tr = T[T.yr != c]; RN.loc[te, "own"], RN.loc[te, "new"] = odds(tr, RN[te]), odds(pd.concat([O, tr]), RN[te], era=True)
        if c >= 2018: tr = T[T.yr <= c - 2]; RN.loc[te, "w_own"], RN.loc[te, "w_new"] = odds(tr, RN[te]), odds(pd.concat([O, tr]), RN[te], era=True)
    main = show("1999-2010 added to the fit, against today's", RN, "own", "new", .0125)
    for p, x in RN.groupby("part"): show(f"  {p}", x, "own", "new")
    w = RN[RN.yr >= 2018]; wf = show("  only classes two years older or more (plus 1999-2010), 2018-2023", w, "w_own", "w_new"); ps = [np.average(LL(x.y, x.new) - LL(x.y, x.own), weights=x.w) for _, x in RN.groupby("pos")]
    print("  today's, said / did:", said(RN, "own")); print("  new, said / did:", said(RN, "new")); c = [main[0] < 0 and main[2] < 0, main[3] > main[4] / 2, wf[0] < 0, max(ps) <= .005]; print(c, "=> PASS" if all(c) else "=> NO PASS")
