#!/usr/bin/env python3
"""J92: the owner's "alpha" size filter for receivers (5'11"+, 195+ lb, BMI 26+) on top of Prospects 2.0 (PLAN.md, filed with this file before its run).
    python3 alpha.py --check      # made-up results only
    python3 alpha.py --run OUT    # once
Reads data/prospects-beta.json and data/predraft-wr.json. No download."""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "swap_check"))
import lab as S
INCHES, POUNDS, BMI = 71, 195, 26      # the owner's, Dec 30 2026
LAST, WALK, DRAWS = 2023, 2016, 20000      # the last class that may be read; the first graded walking forward (5 classes to fit on); class redraws. PLAN.md
alpha = lambda ht, wt: ht >= INCHES and wt >= POUNDS and 703 * wt / ht ** 2 >= BMI
lo = lambda p: np.log(p / (1 - p))
sig = lambda x: 1 / (1 + np.exp(-x))

def rows():
    D, _, held = S.prospects(); f = S.load("predraft-wr.json"); size = {(r["yr"], r["n"]): (r["ht"], r["wt"]) for r in (dict(zip(f["fields"], x)) for x in f["rows"])}; L = D["WR"]["rows"]; mark = D["WR"]["hn"]
    assert mark == 14 and L and max(r["yr"] for r in L) <= LAST and min(r["yr"] for r in L) == 2011 and not any(y <= LAST for y in held), "a class that is still shut, or another mark"
    out = [dict(r, ht=size[(r["yr"], r["n"])][0], wt=size[(r["yr"], r["n"])][1], hit=int(r["b3"] >= mark)) for r in L]; return out

def fits(X, y, off, W):
    """A logistic beside a fixed offset, once for each row of W (how often each man counts): [level, alpha's weight] a row."""
    b = np.zeros((len(W), X.shape[1])); eye = 1e-6 * np.eye(X.shape[1])
    for _ in range(40):
        p = sig(off + b @ X.T); H = np.einsum("dn,ni,nj->dij", W * p * (1 - p), X, X) + eye; s = np.linalg.solve(H, ((W * (y - p)) @ X - 1e-6 * b)[..., None])[..., 0]; b = b + np.clip(s, -2, 2)
        if abs(s).max() < 1e-9: break
    return b

fit = lambda X, y, off: fits(X, y, off, np.ones((1, len(y))))[0]

def look(y, a, base, yr, draws=DRAWS):
    off = lo(np.clip(base, .002, .998)); one = np.ones((len(y), 1)); two = np.column_stack([one, a]); ll = lambda p, y: -(y * np.log(p) + (1 - y) * np.log(1 - p))
    def change(te, tr): return ll(sig(off[te] + two[te] @ fit(two[tr], y[tr], off[tr])), y[te]) - ll(sig(off[te] + one[te] @ fit(one[tr], y[tr], off[tr])), y[te])
    C, at = np.unique(yr, return_inverse=True); d = np.array([change(yr == c, yr != c).sum() for c in C]); n = np.array([(yr == c).sum() for c in C]); i = np.random.default_rng(92).integers(0, len(C), (draws, len(C))); g = d[i].sum(1) / n[i].sum(1)
    W = np.stack([np.bincount(k, minlength=len(C)) for k in i])[:, at].astype(float); b = np.concatenate([fits(two, y, off, w)[:, 1] for w in np.array_split(W, max(1, draws // 1000))])
    w = np.concatenate([change(yr == c, yr < c) for c in C if c >= WALK]); r = dict(b=fit(two, y, off)[1], blo=np.quantile(b, .025), bhi=np.quantile(b, .975), d=d.sum() / n.sum(), lo=np.quantile(g, .025), hi=np.quantile(g, .975), better=int((d < 0).sum()), of=len(C), walk=w.mean())
    return dict(r, ok=bool(r["blo"] > 0 and r["d"] < 0 and r["walk"] < 0))

def arrays(L): return tuple(np.array(v, float) for v in ([r["hit"] for r in L], [alpha(r["ht"], r["wt"]) for r in L], [r["an"] / 100 for r in L], [r["yr"] for r in L]))

def check(worlds=400):
    assert alpha(71, 195) and not alpha(70, 230) and not alpha(71, 194) and not alpha(76, 210) and alpha(76, 214), "the three lines"
    L = [r for r in rows() if r["ht"] and r["wt"]]; _, a, base, yr = arrays(L); assert 40 < a.sum() < len(a) - 40; g = np.random.default_rng(1); print(f"made-up results on the {len(L)} real men ({int(a.sum())} alphas); passes in {worlds} worlds")
    for lift in (1, 1.5, 2, 3): p = sig(lo(np.clip(base, .002, .998)) + np.log(lift) * (a - a.mean())); k = np.mean([look((g.random(len(p)) < p).astype(float), a, base, yr, 400)["ok"] for _ in range(worlds)]); print(f"  alphas' odds x{lift}: {k:.0%}"); assert k <= .06 if lift == 1 else k >= .6 if lift == 3 else True

def run():
    A = rows(); L = [r for r in A if r["ht"] and r["wt"]]; y, a, base, yr = arrays(L); pk = np.array([r["pk"] for r in L], float); rnd = lambda k: (k > 32).astype(int) + (k > 105); R = look(y, a, base, yr)
    pick = np.empty(len(y))      # the draft pick alone, each class held out
    for c in np.unique(yr): tr = yr != c; X = np.column_stack([np.ones(len(y)), np.log(pk)]); pick[yr == c] = sig(X[yr == c] @ fit(X[tr], y[tr], np.zeros(tr.sum())))
    print(f"Drafted receivers, classes {int(yr.min())}-{int(yr.max())}: {len(A)} men, {len(L)} with height and weight ({len(A) - len(L)} without: {sum(r['hit'] for r in A if not (r['ht'] and r['wt']))} hits). Hit: best two of Years 1-3 averaged at 14+ PPR. Snapshot: data/ at this commit")
    print(f"THE LOOK  alpha's weight beside 2.0's odds: {R['b']:+.2f} [95% {R['blo']:+.2f}, {R['bhi']:+.2f}] (odds x{np.exp(R['b']):.2f} [{np.exp(R['blo']):.2f}, {np.exp(R['bhi']):.2f}]). Log loss with it less without: {R['d']:+.4f} [{R['lo']:+.4f}, {R['hi']:+.4f}] class held out, better in {R['better']} of {R['of']}; walking forward 2016-2023 {R['walk']:+.4f}. {'PASSES' if R['ok'] else 'Does not pass'}")
    for name, m in [("all", np.ones(len(y), bool))] + [(n, rnd(pk) == i) for i, n in enumerate(("picks 1-32", "picks 33-105", "picks 106 on"))]:
        for lab, q in (("alpha", (a == 1) & m), ("the rest", (a == 0) & m)): print(f"  {name:13s} {lab:9s} {int(q.sum()):3d} men, {int(y[q].sum()):2d} hit ({y[q].mean():.0%}); the pick alone said {pick[q].sum():.1f}, Prospects 2.0 {base[q].sum():.1f}")
    k = int(a.sum()); top = np.argsort(-base, kind="stable")[:k]; print(f"As a filter: keeps {k} men with {int(y[a == 1].sum())} of the {int(y.sum())} hits, throws out {int(y[a == 0].sum())}. The {k} men 2.0 likes best hold {int(y[top].sum())}")
    b3 = np.array([r["b3"] for r in L]); x = np.array([r["a"] for r in L], float); X = np.column_stack([np.ones(len(x)), x, a]); C = np.unique(yr); bs = lambda q: np.linalg.lstsq(X[q], b3[q], rcond=None)[0][2]; g = np.random.default_rng(93); d = [bs(np.concatenate([np.flatnonzero(yr == c) for c in g.choice(C, len(C))])) for _ in range(4000)]
    print(f"Points: best two of Years 1-3 on 2.0's sort and alpha: alphas {bs(np.arange(len(x))):+.2f} a game [95% {np.quantile(d, .025):+.2f}, {np.quantile(d, .975):+.2f}]")
    g = S.gap(S.pairs(lo(np.clip(base, .002, .998)) + R["b"] * a, b3, yr), S.pairs(base, b3, yr)); print(f"Pairs of men in the right order, alphas moved by the weight less 2.0's odds as they are: {g['d']:+.2%} [{g['lo']:+.2%}, {g['hi']:+.2%}], better in {g['better']} of {g['of']} (the weight has seen every class: flattered)")

if __name__ == "__main__":
    if "--check" in sys.argv: check()
    elif "--run" in sys.argv:
        o = sys.argv[sys.argv.index("--run") + 1]; assert not os.path.exists(o), "run once already"
        import contextlib, io; b = io.StringIO()
        with contextlib.redirect_stdout(b): run()
        open(o, "w").write(b.getvalue()); print(b.getvalue())
