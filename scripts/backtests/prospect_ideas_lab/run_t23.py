#!/usr/bin/env python3
"""Tests 2 and 3 (PLAN.md), run Dec 20 at the owner's request (moved up from January). usage: run_t23.py FRAME_DIR SEASONS_PKL OUT
SEASONS_PKL: each drafted player's 6+ game college seasons with age (Sep 1) and team shares, dumped by a scratch copy of
scripts/predraft/build.py (its own college_rows / career_rows matching; usage files read as CSV, same content).
Scoring: separate L2 fits per rung (test 1's winner), RPS over the rungs, leave one class out, class bootstrap 3,000 / 90%.
Class year is counted from a player's first 6+ game season (a short first year isn't counted): flagged in the output."""
import sys, os, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_tiers.py")).read().split("\nfor pos in [")[0]
FD, SP, OUT = sys.argv[1:4]
sys.argv = ["x", FD, "/dev/null"]; exec(compile(src, "run_tiers.py", "exec"))
CLASS_F = [1.25, 1.00, 0.80, 0.65, 0.50]                 # PLAN test 2: fr, so, jr, sr, 5th+ (the public model's numbers)
AGE_F = [(19, 1.25), (20, 1.00), (21, 0.80), (22, 0.65)]  # our variant: age at Sep 1 below 19 / 20 / 21 / 22, else 0.50
RATIOS = [1, 2, 4]                                        # PLAN test 3: college penalty / draft-capital penalty
S = pd.DataFrame(pickle.load(open(SP, "rb")))
S["cy"] = S.groupby(["name", "pos", "yr"]).season.rank(method="dense").astype(int)
S["fc"] = S.cy.map(lambda k: CLASS_F[min(k, 5) - 1])
S["fa"] = S.age.map(lambda a: np.nan if a != a or a is None else next((f for lim, f in AGE_F if a < lim), 0.50))
def peak(col, fcol):
    t = S.assign(v=S[col] * S[fcol]).groupby(["name", "pos", "yr"]).v.max(); return t
def score(F, X, Y, yrs, scale=None):
    P = np.zeros_like(Y)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c; Xa, Xb = prep(X[tr], X[te])
        if scale is not None: Xa, Xb = Xa * scale, Xb * scale
        P[te] = fit_separate(Xa, Y[tr], Xb)
    return rps(P, Y)
def compare(d, yrs, sel=None):
    if sel is not None: d, yrs = d[sel], yrs[sel]
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    lo, hi = np.quantile(bs, [0.05, 0.95]); return d.mean(), lo, hi, int((by < 0).sum()), len(cl)
for pos in ["WR", "RB", "TE"]:
    F = pd.read_pickle(f"{FD}/frame_{pos}.pkl"); F = F[(F.yr <= 2023) & F.b2s.notna()].reset_index(drop=True)
    R = RUNGS[pos]; Y = np.column_stack([(F.b2s >= r).astype(float) for r in R]); yrs = F.yr.values; X = inputs(F, pos)
    key = list(zip(F.name, [pos] * len(F), F.yr))
    col, rep = {"WR": ("ys", "eb"), "RB": ("rs", "rs"), "TE": ("ys", "ys")}[pos]
    pc, pa = peak(col, "fc"), peak(col, "fa")
    cov = np.mean([k in pc.index for k in key])
    base = score(F, X, Y, yrs)
    say(f"## {pos}: {len(F)} players, classes {yrs.min()}-{yrs.max()}; college seasons matched for {cov:.0%}; base RPS {base.mean():.4f}")
    for nm, pk in [("class-year weights", pc), ("age weights (ours)", pa)]:
        X2 = X.copy(); X2[rep] = [pk.get(k, np.nan) for k in key]
        d = score(F, X2, Y, yrs) - base; m, lo, hi, won, n = compare(d, yrs)
        ok = hi < 0 and won > n / 2
        say(f"  test 2, {nm} in place of {rep}: RPS {m:+.4f} [{lo:+.4f}, {hi:+.4f}] better in {won}/{n} -> {'PASS' if ok else 'no'}")
    # test 3: heavier penalty on college inputs (all inputs but draft capital / rank)
    dc = {"WR": "lr", "RB": "lp", "TE": "lp"}[pos]
    res = {}
    for r in RATIOS:
        sc = np.array([1.0 if c == dc else 1 / np.sqrt(r) for c in X.columns]); res[r] = score(F, X, Y, yrs, sc)
    early = yrs <= 2019
    pick = min(RATIOS, key=lambda r: res[r][early].mean())
    d = res[pick] - res[1]; m, lo, hi, won, n = compare(d, yrs, ~early)
    ok = pick != 1 and hi < 0 and won > n / 2
    say(f"  test 3: picked on 2011-2019, ratio {pick} (RPS there: " + ", ".join(f"{r}: {res[r][early].mean():.4f}" for r in RATIOS) + f"); on 2020-2023 vs ratio 1: {m:+.4f} [{lo:+.4f}, {hi:+.4f}] better in {won}/{n} -> {'PASS' if ok else ('no (ratio 1 picked: nothing to test)' if pick == 1 else 'no')}\n")
open(OUT, "w").write("\n".join(lines) + "\n")
