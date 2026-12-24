#!/usr/bin/env python3
"""Rookies 2.0 with its fits shared by all four positions (PLAN.md, part T). Its own files, forms and draft-day odds (main: scripts/backtests/rookies_v2); classes after 2023 are dropped as they are read.
usage: REPO python3 rookies2_pool.py dev | confirm FORM [--shuffle SEED]"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); REPO = os.environ["REPO"]; ARG = sys.argv[1:]; SHUF = int(ARG[ARG.index("--shuffle") + 1]) if "--shuffle" in ARG else None; V2 = os.path.join(REPO, "scripts/backtests/rookies_v2"); sys.argv = ["x"]; sys.path.insert(0, V2)
import forms as F
from forms import line, chance, width, thin, shown, after, ll, lgt, sig, FINAL
PO = ["WR", "RB", "TE", "QB"]; FORMS = ["pool4", "pool3", "avg4", "avg3"]; KS = list(range(4, 16)) + [FINAL]; rng = np.random.default_rng(24)
def load(lo, hi):
    out = {}
    for p in PO:
        R, W = (pd.read_csv(os.path.join(V2, f"{p.lower()}_{n}.csv")) for n in ("rookies", "weeks")); R, W = R[R.yr.between(lo, hi)].sort_values(["yr", "pick"]).reset_index(drop=True), W[W.yr.between(lo, hi)]; assert R.yr.max() <= 2023
        if SHUF is not None:   # Years 2 and 3 handed to another rookie of his position; Year 1 and everything shown stay his own
            i = np.random.default_rng(SHUF).permutation(len(R)); R["y2"], R["y3"] = R.y2.values[i], R.y3.values[i]; Y = np.sort(R[["y1", "y2", "y3"]].values, 1); R["hit"] = Y[:, 2] if F.SPEC[p]["kind"] == "one" else Y[:, 1:].mean(1)
        out[p] = (R, W)
    return out
def joint(who):
    """forms.paths(main) with its fits (does he play in Years 2 and 3, at how many points, how wide the misses run, the rest of Year 1) shared by the positions in who: points as a share of the mark, each position's own level"""
    def f(T, Q):
        h = {p: float(F.SPEC[p]["head"]) for p in who}; dm = lambda p, n: np.tile([(p == q) * 1. for q in who[1:]], (n, 1)); a, b = {}, {}
        for p in who: a[p], b[p] = shown(T[p], Q[p], F.SPEC[p])
        cat = lambda g: np.concatenate([g(p) for p in who]); y = {j: cat(lambda p: T[p][f"y{j}"].values / h[p]) for j in (1, 2, 3)}; P1, P2, P3 = (y[j] > 0 for j in (1, 2, 3)); X = cat(lambda p: np.column_stack([T[p].prior.values, a[p] / h[p], dm(p, len(T[p]))])); c = lambda A, v: np.column_stack([A, v, v > 0]); lo = 1.5 / 14
        X2 = c(X, y[1]); go2 = chance(X2, P2); m2 = line(X2[P2], y[2][P2]); e2 = y[2][P2] - m2(X2[P2]); s2 = width(m2(X2[P2]), e2, lo); r2 = thin(e2 / s2(m2(X2[P2]))); X3 = c(X2, y[2]); go3 = chance(X3, P3); m3 = line(X3[P3], y[3][P3]); e3 = y[3][P3] - m3(X3[P3]); s3 = width(m3(X3[P3]), e3, lo); r3 = np.sort(e3 / s3(m3(X3[P3])))
        done = all(Q[p].left.values.max() == 0 for p in who if len(Q[p])); u = lambda A, S: ((A.gP < S["gate"]) & (A.gP + A.left >= S["gate"])).values
        if not done:
            Z = lambda A, t, p: np.column_stack([A.prior.values, t / h[p], A.ppg.values / h[p], dm(p, len(A))]); G = lambda A, t, p: np.column_stack([t / h[p], A.gP.values, A.on.values, dm(p, len(A))]); z = cat(lambda p: Z(T[p], a[p], p)); m1 = line(z[P1], y[1][P1]); e1 = y[1][P1] - m1(z[P1]); s1 = width(m1(z[P1]), e1, .3 / 14); r1 = thin(e1 / s1(m1(z[P1])))
            U = cat(lambda p: u(T[p], F.SPEC[p])); gg = chance(cat(lambda p: G(T[p], a[p], p))[U], P1[U]) if U.any() else None
        out = {}
        for p in who:
            q, S = Q[p], F.SPEC[p]; n = len(q); Y = np.column_stack([q.prior.values, b[p] / h[p], dm(p, n)])
            if done: d1, w1 = q.y1.values[:, None] / h[p], np.ones((n, 1))
            else:
                q1 = m1(Z(q, b[p], p)); g1 = np.where(q.gP.values >= S["gate"], 1., 0.); uq = u(q, S)
                if uq.any() and gg is not None: g1[uq] = gg(G(q, b[p], p)[uq])
                d1 = np.column_stack([np.zeros(n), np.maximum(q1[:, None] + s1(q1)[:, None] * r1[None], .1 / 14)]); w1 = np.column_stack([1 - g1, np.repeat(g1[:, None] / len(r1), len(r1), 1)])
            h1 = d1.shape[1]; Y2 = c(np.repeat(Y, h1, 0), d1.ravel()); q2, g2 = m2(Y2), go2(Y2); h2 = len(r2) + 1; d2 = np.column_stack([np.zeros(n * h1), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], .1 / 14)]); w2 = np.column_stack([1 - g2, np.repeat(g2[:, None] / len(r2), len(r2), 1)]) * w1.ravel()[:, None]
            V = c(np.repeat(Y2, h2, 0), d2.ravel()); g3, q3 = go3(V).reshape(-1, h2), m3(V).reshape(-1, h2); t3 = s3(q3); over = lambda need: np.where(need <= .1 / 14, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3))); one = d1.ravel()[:, None]; H, L = np.maximum(one, d2), np.minimum(one, d2); O = []
            for r in S["rungs"]: r = (r - 1e-9) / h[p]; O.append((w2 * (np.where(H + L >= 2 * r, 1., over(2 * r - H)) if S["kind"] == "two" else np.where(H >= r, 1., over(r)))).sum(1).reshape(n, h1).sum(1))
            out[p] = np.minimum.accumulate(np.column_stack(O), 1)
        return out
    return f
def held(D, A, prior, k, forms):
    """each class by fits without it, on its own set of draft-day odds: {form: {position: odds}}. 'sep' = Rookies 2.0's own form, a fit for each position"""
    res = {f: {p: np.full((len(D[p][0]), 6), np.nan) for p in PO} for f in ["sep"] + forms}; ys = sorted(set(D["WR"][0].yr))
    for c in ys:
        T, Q, I = {}, {}, {}
        for p in PO: B = A[p][k].assign(prior=prior[p][c]); i = (B.yr == c).values; T[p], Q[p], I[p] = B[~i], B[i], i
        for p in PO:
            if I[p].any(): res["sep"][p][I[p]] = F.paths(F.SPEC[p])(T[p], Q[p])["main"]
        ok = [p for p in PO if I[p].any()]
        if {"pool4", "avg4"} & set(forms):
            r = joint(PO)(T, Q) if len(ok) == 4 else None; assert r is not None, c
            for p in PO:
                if "pool4" in forms: res["pool4"][p][I[p]] = r[p]
                if "avg4" in forms: res["avg4"][p][I[p]] = sig((lgt(r[p]) + lgt(res["sep"][p][I[p]])) / 2)
        if {"pool3", "avg3"} & set(forms):
            r = joint(PO[:3])(T, Q); r["QB"] = res["sep"]["QB"][I["QB"]]
            for p in PO:
                if "pool3" in forms: res["pool3"][p][I[p]] = r[p]
                if "avg3" in forms: res["avg3"][p][I[p]] = sig((lgt(r[p]) + lgt(res["sep"][p][I[p]])) / 2)
    return res
def table(D, A, k, P):   # one row for each rookie with 2+ games: held-out odds at the mark and on the whole ladder
    out = []
    for p in PO:
        R, S = D[p][0], F.SPEC[p]; j = S["rungs"].index(S["head"]); m = (A[p][k].gP >= 2).values; d = pd.DataFrame({"pos": p, "yr": R.yr.values, "i": range(len(R)), "y": (R.hit.values >= S["head"] - 1e-9) * 1.})
        for n, x in P.items(): o = x[p].copy(); (o.__setitem__((R.y1.values >= S["head"] - 1e-9, j), 1.) if S["kind"] == "one" and k == FINAL else None); d[n] = o[:, j]; d["r_" + n] = F.rps(R.hit.values, o, S["rungs"])   # a finished 20+ rookie year is a QB's hit already, on every side (Amendment 2)
        out.append(d[m])
    return pd.concat(out, ignore_index=True)
def show(lab, d, a, b, al=.05, w=None):
    w = np.ones(len(d)) if w is None else w; e = ll(d.y.values, d[b].values) - ll(d.y.values, d[a].values); yr = d.yr.values; c = np.unique(yr); s = np.array([[(e * w)[yr == k].sum(), w[yr == k].sum()] for k in c]); i = rng.integers(0, len(c), (20000, len(c))); z = s[i, 0].sum(1) / s[i, 1].sum(1); lo, hi = np.quantile(z, [al, 1 - al]); A, B = (np.average(ll(d.y.values, d[k].values), weights=w) for k in (a, b))
    print(f"{lab}: {A:.4f} -> {B:.4f}, {B - A:+.4f} [{100 - 200 * al:.4g}% {lo:+.4f}, {hi:+.4f}], better in {(s[:, 0] < 0).sum()} of {len(c)} | " + "  ".join(f"{p} {np.average(e[(d.pos == p).values], weights=w[(d.pos == p).values]):+.4f}" for p in PO) + f" | ladder {(d['r_' + b] - d['r_' + a]).mean():+.4f}"); return B - A, lo, hi, (s[:, 0] < 0).sum(), len(c)
def said(d, n): return "; ".join(f"{int(a * 100)}-{int(min(b, 1) * 100)}% {d[n][m].mean():.0%}/{d.y[m].mean():.0%} (n {m.sum()})" for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, .95), (.95, 1.01)) for m in [d[n].between(a, b, inclusive="left")] if m.sum())

if ARG[0] == "dev":
    D = load(1999, 2010); prior = {}   # draft slot stands in for draft-day odds, as in rookies_v2/dev.py
    for p in PO:
        R, S = D[p][0], F.SPEC[p]; y = (R.hit >= S["head"] - 1e-9).astype(int).values; X = np.log(R.pick.values.astype(float))[:, None]; prior[p] = {}
        for c in sorted(R.yr.unique()):
            o = np.zeros(len(R))
            for k in sorted(R.yr.unique()): a = ((R.yr != c) & (R.yr != k)).values; q = (R.yr == k).values; o[q] = lgt(chance(X[a], y[a], .3)(X[q]))
            prior[p][c] = o
    A = {p: {FINAL: after(D[p][0], D[p][1], FINAL, F.SPEC[p])} for p in PO}; d = table(D, A, FINAL, held(D, A, prior, FINAL, FORMS)); print(f"development, classes 1999-2010 only, season end: {len(d)} rookies with 2+ games, {int(d.y.sum())} hits (" + ", ".join(f"{p} {int(x.y.sum())} of {len(x)}" for p, x in d.groupby("pos")) + ")")
    for f in FORMS: show(f"  {f} against a fit for each position", d, "sep", f)
else:
    f = ARG[1]; D = load(2011, 2023); import grade as GR
    prior = {p: GR.draft_day(p, D[p][0].assign(prior=0.)) for p in PO}; ks = KS if SHUF is None else [FINAL]; A = {p: {k: after(D[p][0], D[p][1], k, F.SPEC[p]) for k in ks} for p in PO}; live = {p: F.pooled(A[p], F.SPEC[p], "hit", prior[p]) for p in ("RB", "QB")}; rows = []
    for k in ks:
        P = held(D, A, prior, k, [f]); P["shown"] = {p: live[p][k] if p in live else P["sep"][p] for p in PO}; rows.append(table(D, A, k, P).assign(k=k))
    X = pd.concat(rows, ignore_index=True); E = X[X.k == FINAL].reset_index(drop=True); print(f"classes 2011-2023, each held out: {len(E)} rookies with 2+ games, {int(E.y.sum())} hits" + (f" | SHUFFLED {SHUF}" if SHUF is not None else "")); t = show(f"{f} against what the tab shows, season end", E, "shown", f, .025); show(f"  {f} against 2.0's own form at every position", E, "sep", f)
    if SHUF is None:
        g = X[X.k != FINAL].reset_index(drop=True); w = (1 / g.groupby(["pos", "i"]).k.transform("size")).values; s = show("  Games 4-15, each rookie counted once", g, "shown", f, .05, w); print("  the tab, said / did:", said(E, "shown")); print(f"  {f}, said / did:", said(E, f)); ps = [(ll(x.y, x[f]) - ll(x.y, x.shown)).mean() for _, x in E.groupby("pos")]
        c = [t[0] <= -.003 and t[2] < 0, t[3] > t[4] / 2, s[0] < 0, max(ps) <= .005, (E["r_" + f] - E.r_shown).mean() <= 0]; print(c, "=> all five met (the shuffles decide the sixth)" if all(c) else "=> NO PASS")
