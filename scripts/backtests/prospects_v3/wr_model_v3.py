"""WR model v3, step 2: fit, grade and score from wr_inputs.csv. Needs numpy, pandas, scikit-learn, scipy.

    python3 wr_model_v3.py wr_inputs.csv            # scorecard_WR.txt + wr_odds.csv + wr_model_v3.json
    python3 wr_model_v3.py wr_inputs.csv --selftest

What it predicts (the owner, Dec 21):
  two   the main one, B2S: his best two seasons of Years 1-3 average 14+ PPR points a game (7+ games, weeks 1-17, a short season = 0). Odds,
        tiers and results all run on this.
  any   extra context only: a 14+ season in any year of his career so far (8+ games), the site's hit-rate columns
12+ is a starter, and every mark from 4 to 20 is fit. The same recipe serves both; it was designed on a third, one 14+ season in Years 1-3,
and nothing was re-chosen for these.
Form: the site's own, one L2 logistic per mark (C 0.2, wr_model.py). Two changes keep the marks consistent with each other: each mark's
weights are averaged with the marks within 4 points of it, and the level is then set so the odds add up to the hits in training.
Inputs:
  draft    average of z(log(rank among the class's WRs + 2)) and z(square root of the pick)
  seasons  FBS college seasons with 5+ games, 2 to 5
  early    average of z(20%+ of his team's receiving yards by age 20.0) and z(best season of PPR points per team pass attempt,
           adjusted for schedule and age)
A missing college input is filled with the average for his draft position, so it says nothing beyond the pick.
Trained on classes 2011-2023. Those get held-out odds (fit without that class); 2005-2010 and every later class get the fit on all of 2011-2023.
"""
import json, sys
import numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score

MARKS = [4, 6, 8, 10, 12, 14, 16, 18, 20]
C, SPAN = 0.2, 2                       # C: the site's (N49); 0.1-1.0 tested, flat. SPAN: marks either side averaged; 1, 2 and all tested, flat.
FIRST_CLASS, FORWARD, CHECK = 2011, 2015, (2005, 2010)
# 2011 start (the owner's call, Dec 21): against a 2005 start it ties with each class held out, and when only earlier classes can be learned from it has
# less 14+ error on 2017-2023 (window.txt). 2015 is the January plan's walk-forward start. 2005-2010 never train the model; they only check it.
Z = ("lr", "sq", "breakout", "production")
LABELS = {"two": "best two seasons average", "any": "a season, any year of his career,"}
TIERS = {"Blue Chip": 35, "Cornerstone": 20, "Contributor": 10, "Upside": 5, "Longshot": 0}    # percent chance of a 14+ best-two average
# half the site's cuts (70 / 40 / 20 / 10, N53): nobody reaches 70 on this target. Picked after seeing ten sets of cuts, as the simplest with 15+
# finished receivers in every tier (tiers3.txt)


def tier(p): return [next(n for n, c in TIERS.items() if x >= c) for x in 100 * np.asarray(p)]


def on(D, label): return D.assign(best=D[f"best_{label}"])


def load(f):
    D = pd.read_csv(f); D["lr"], D["sq"] = np.log(D["rank"] + 2), np.sqrt(D.pick)
    D["ed"] = D.site_early_declare.where(D.site_early_declare.notna(), D.flag_early_declare); D["eb"] = D.site_breakout.where(D.site_breakout.notna(), D.flag_breakout)
    return D


def inputs(T, Q):
    """model columns for training rows T and rows to score Q; scales and fills come from T only"""
    s = {c: (T[c].mean(), T[c].std()) for c in Z}; z = lambda D, c: (D[c] - s[c][0]) / s[c][1]
    F = lambda D: pd.DataFrame(dict(draft=(z(D, "lr") + z(D, "sq")) / 2, seasons=D.seasons, early=(z(D, "breakout") + z(D, "production")) / 2))
    X, Y, fill = F(T), F(Q), {}
    for c in ("seasons", "early"):
        k = X[c].notna(); fill[c] = np.polyfit(X.draft[k], X[c][k], 1)
        X[c], Y[c] = X[c].where(X[c].notna(), np.polyval(fill[c], X.draft)), Y[c].where(Y[c].notna(), np.polyval(fill[c], Y.draft))
    return X.values, Y.values, dict(scales=s, fill=fill)


def fit(X, best):
    mu, sd = X.mean(0), X.std(0) + 1e-9; A = (X - mu) / sd; n = [int((best >= k - 1e-9).sum()) for k in MARKS]
    W = [LogisticRegression(C=C, max_iter=3000).fit(A, best >= k - 1e-9).coef_[0] if m >= 2 else np.zeros(X.shape[1]) for k, m in zip(MARKS, n)]
    out = []
    for j, m in enumerate(n):
        near = [i for i in range(max(0, j - SPAN), min(len(MARKS), j + SPAN + 1)) if n[i] >= 2] or [j]
        w = np.mean([W[i] for i in near], 0); out.append((brentq(lambda a: (1 / (1 + np.exp(-(a + A @ w)))).sum() - max(m, .5), -25, 25), w))
    return mu, sd, out


def odds(m, X):
    mu, sd, w = m; A = (X - mu) / sd
    return np.minimum.accumulate(np.column_stack([1 / (1 + np.exp(-(a + A @ b))) for a, b in w]), 1)     # a higher mark is never likelier


def v3(T, Q):
    X, Y, _ = inputs(T, Q); return odds(fit(X, T.best.values), Y)


def three(T, Q, cols):
    """the site's current form: one logistic per mark on the given columns, a missing flag at the training average"""
    X, Y = T[cols].astype(float), Q[cols].astype(float); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; X, Y = ((X - mu) / sd).fillna(0).values, ((Y - mu) / sd).fillna(0).values; P = []
    for k in MARKS:
        y = T.best.values >= k - 1e-9; P.append(LogisticRegression(C=C, max_iter=3000).fit(X, y).predict_proba(Y)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
    return np.minimum.accumulate(np.column_stack(P), 1)


current = lambda T, Q: three(T, Q, ["lr", "ed", "eb"])
draft_only = lambda T, Q: three(T, Q, ["lr", "sq"])


def january_plan(T, Q):
    """the best-two model already planned for January (b2s_migration/PLAN_permark.md): log rank, Breakout Score percentile, early breakout;
    one L2 logistic per mark (C 1), missing = training median, odds sorted so they can't rise with the mark. Breakout Score starts in 2011."""
    X, Y = (F[["lr", "site_breakout_score", "eb"]].astype(float) for F in (T, Q)); md = X.median(); X, Y = X.fillna(md), Y.fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; P = []
    for k in MARKS:
        y = T.best.values >= k - 1e-9; P.append(LogisticRegression(C=1.0, max_iter=3000).fit(((X - mu) / sd).values, y).predict_proba(((Y - mu) / sd).values)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
    return -np.sort(-np.column_stack(P), 1)


def best_two(T, Q):
    X, Y, _ = inputs(T, Q); mu, sd = X.mean(0), X.std(0); return Ridge(alpha=5).fit((X - mu) / sd, T.best_two).predict((Y - mu) / sd).clip(0)


def held_out(A, f, forward=None):
    P = None
    for c in sorted(A.yr.unique()):
        if forward and c < forward: continue
        te = (A.yr == c).values; tr = (A.yr < c).values if forward else ~te; assert c not in set(A.yr[tr])
        p = f(A[tr], A[te]); P = np.full((len(A),) + p.shape[1:], np.nan) if P is None else P; P[te] = p
    return P


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def grade(A, P):
    y = lambda k: (A.best.values >= k - 1e-9) * 1.0; r = {k: loss(y(k), P[:, MARKS.index(k)]) for k in (12, 14, 16)}; r["all"] = np.mean([loss(y(k), P[:, j]) for j, k in enumerate(MARKS)], 0); return r


def compare(a, b, yr, draws=20000, seed=11):
    """mean change a - b, 90% range by resampling draft classes, classes better"""
    d = a - b; c = np.unique(yr[~np.isnan(d)]); S = np.array([np.nansum(d[yr == k]) for k in c]); N = np.array([(yr == k).sum() for k in c])
    i = np.random.default_rng(seed).integers(0, len(c), (draws, len(c))); q = np.percentile(S[i].sum(1) / N[i].sum(1), [5, 95]); return np.nanmean(d), q[0], q[1], int((S < 0).sum()), len(c)


def auc(A, p, k): return roc_auc_score(A.best >= k - 1e-9, p[:, MARKS.index(k)])


def versus(A, G, a, b, say):
    for k in (14, 12, "all"):
        c = compare(G[a][k], G[b][k], A.yr.values); o = np.nanmean(G[b][k])
        say(f"  {a} minus {b}, {k if k == 'all' else str(k) + '+'}: {c[0]:+.4f} ({100 * c[0] / o:+.1f}%)  90% range {c[1]:+.4f} to {c[2]:+.4f}  better in {c[3]} of {c[4]} classes")


def line(A, G, P, n): return f"  {n:12s} log loss 14+ {np.nanmean(G[n][14]):.4f}  12+ {np.nanmean(G[n][12]):.4f}  all marks {np.nanmean(G[n]['all']):.4f}  AUC 14+ {auc(A, P[n], 14):.3f}  12+ {auc(A, P[n], 12):.3f}"


def scorecard(A, old, label, say=print):
    """A: the training classes, each held out. old: 2005-2010, scored by fits on all of A."""
    yr = A.yr.values; h = A.best.values >= 14 - 1e-9; MODELS = {"v3": v3, "January plan": january_plan, "current": current, "draft slot": draft_only}
    say(f"==== HIT = {LABELS[label]} 14+ ====\ndrafted WRs, classes {yr.min()}-{yr.max()}: {len(A)} players, {h.sum()} hits (14+), {(A.best >= 12 - 1e-9).sum()} starters (12+)\n"); out = {}
    for lab, fw in (("each class held out", None), (f"forward in time: earlier classes only, {FORWARD} on", FORWARD)):
        P = {n: held_out(A, f, fw) for n, f in MODELS.items()}; ok = ~np.isnan(P["v3"][:, 0]); S = A[ok].reset_index(drop=True); P = {n: p[ok] for n, p in P.items()}; G = {n: grade(S, p) for n, p in P.items()}; say(f"{lab} ({len(S)} players)")
        for n in P: say(line(S, G, P, n))
        versus(S, G, "v3", "current", say); versus(S, G, "v3", "January plan", say); out[lab[:4]] = (P, G); say("")
    PO = {n: MODELS[n](A, old) for n in ("v3", "current", "draft slot")}; GO = {n: grade(old, p) for n, p in PO.items()}
    say(f"the check: classes {CHECK[0]}-{CHECK[1]} ({len(old)} players, {(old.best >= 14 - 1e-9).sum()} hits), never trained on. The form was settled after seeing these, so this isn't a clean test")
    for n in PO: say(line(old, GO, PO, n))
    versus(old, GO, "v3", "current", say); P, _ = out["each"]
    if label == "two":
        T = {n: np.array(tier(P[n][:, 5])) for n in ("v3", "current")}; say("\ntiers, by 14+ odds, each class held out: share of the tier at each mark or more")
        for n, c in TIERS.items():
            x, w = T["v3"] == n, T["current"] == n; at = lambda col, m: " ".join(f"{100 * (A[col].values[m] >= k - 1e-9).mean():3.0f}" for k in range(10, 21, 2))
            say(f"  {n:12s} {c:2d}%+  n {x.sum():3d}  said {100 * P['v3'][x, 5].mean():3.0f}%   best two 10-20: {at('best_two', x)}   any year 10-20: {at('best_any', x)}   | current model's tier: n {w.sum():3d}, best two 14+ {100 * h[w].mean():.0f}%")
        b = held_out(A, best_two); b0 = held_out(A, lambda T, Q: Ridge(alpha=1).fit(T[["lr"]], T.best_two).predict(Q[["lr"]]).clip(0)); rk = lambda v: np.mean([spearmanr(v[yr == c], A.best_two[yr == c])[0] for c in np.unique(yr)])
        say(f"\nprojected best-two average: typical miss {np.abs(b - A.best_two).mean():.2f} points (draft rank alone {np.abs(b0 - A.best_two).mean():.2f}), order inside a class {rk(b):.3f} ({rk(b0):.3f})")
    say(""); return {n: np.vstack([P[n], PO[n]]) for n in PO}


def selftest(D, label, hits):
    print(f"hit = {LABELS[label]} 14+"); A = on(D, label); A = A[(A.status == "finished") & (A.yr >= FIRST_CLASS)].reset_index(drop=True); T, Q = A[A.yr != 2019], A[A.yr == 2019].reset_index(drop=True); ok = []
    def check(n, c): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n)
    check(f"414 drafted WRs and {hits} hits in classes 2011-2023 (got {len(A)}, {(A.best >= 14 - 1e-9).sum()})", len(A) == 414 and (A.best >= 14 - 1e-9).sum() == hits)
    P = v3(T, Q); check("odds never rise with the mark", (np.diff(P, axis=1) <= 1e-12).all()); check("odds between 0 and 1, none missing", np.isfinite(P).all() and (P > 0).all() and (P < 1).all())
    R = Q.copy(); R[["best", "best_two", "best_any"]] = 99; check("the scored class's own results don't move its odds", np.allclose(P, v3(T, R)))
    B = Q.copy(); B[["seasons", "breakout", "production"]] = np.nan; X, Y, _ = inputs(T, B); Xt = inputs(T, T)[0]; check("a missing college input lands on the average for his pick", abs(np.polyval(np.polyfit(Xt[:, 0], Xt[:, 1], 1), Y[0, 0]) - Y[0, 1]) < .1)
    up = Q.copy(); up["seasons"] = 2.0; dn = Q.copy(); dn["seasons"] = 5.0; check("fewer college seasons never lowers a hit chance", (v3(T, up)[:, 5] >= v3(T, dn)[:, 5]).all())
    up = Q.copy(); up["production"] = Q.production + 1; check("more early production never lowers a hit chance", (v3(T, up)[:, 5] >= P[:, 5] - 1e-12).all())
    up = Q.copy(); up["pick"], up["rank"] = 250, 33; up["lr"], up["sq"] = np.log(35), np.sqrt(250); check("a last pick is never above his real slot", (v3(T, up)[:, 5] <= P[:, 5] + 1e-12).all())
    S = A.copy(); S["best"] = np.random.default_rng(1).permutation(S.best.values); g = np.mean(grade(S, held_out(S, v3))[14]) - np.mean(loss((S.best >= 14 - 1e-9) * 1.0, np.full(len(S), (S.best >= 14 - 1e-9).mean()))); check(f"on shuffled results it beats a flat guess by nothing ({g:+.4f})", g > -0.002)
    print(f"{sum(ok)} of {len(ok)} checks pass"); return all(ok)


def main():
    D = load(sys.argv[1] if len(sys.argv) > 1 else "wr_inputs.csv")
    if "--selftest" in sys.argv: sys.exit(0 if all([selftest(D, "two", 39), selftest(D, "any", 74)]) else 1)
    lines, M = [], {}; f = lambda v: [round(float(x), 5) for x in v]
    def say(s=""): print(s); lines.append(str(s))
    A = D[(D.status == "finished") & (D.yr >= FIRST_CLASS)].reset_index(drop=True); old = D[D.yr.between(*CHECK)].reset_index(drop=True); Q = D[D.status != "finished"].reset_index(drop=True); F = pd.concat([A, old, Q], ignore_index=True)
    O = F[["yr", "name", "pick", "rank", "status", "seasons", "breakout", "production"]].copy(); O["odds_from"] = np.where(F.status != "finished", "fit on 2011-2023", np.where(F.yr >= FIRST_CLASS, "fit on 2011-2023 without his class", "fit on 2011-2023, his class never used"))
    for label in LABELS:
        T, U = on(A, label), on(Q, label); P = scorecard(T, on(old, label), label, say); new = {"v3": v3(T, U), "current": current(T, U), "draft slot": draft_only(T, U)}; p = {n: np.vstack([P[n], new[n]]) for n in new}
        for j, k in enumerate(MARKS): O[f"{label}_p{k}"] = (100 * p["v3"][:, j]).round(3)
        if label == "two": O["tier"], O["current_tier"] = tier(p["v3"][:, 5]), tier(p["current"][:, 5])
        O[f"{label}_current_p14"], O[f"{label}_slot_p14"] = (100 * p["current"][:, 5]).round(3), (100 * p["draft slot"][:, 5]).round(3)
        X, _, s = inputs(T, T); m = fit(X, T.best.values)
        M[label] = dict(hit=f"{LABELS[label]} 14+", scales={k: f(v) for k, v in s["scales"].items()}, fill={k: f(v) for k, v in s["fill"].items()}, mu=f(m[0]), sd=f(m[1]), marks={k: dict(level=round(float(a), 5), weights=f(w)) for k, (a, w) in zip(MARKS, m[2])})
    O["projected_best_two"] = np.concatenate([held_out(A, best_two), best_two(A, old), best_two(A, Q)]).round(1); O.sort_values(["yr", "pick"]).to_csv("wr_odds.csv", index=False); open("scorecard_WR.txt", "w").write("\n".join(lines) + "\n")
    json.dump(dict(version="wr-v3", classes=[int(A.yr.min()), int(A.yr.max())], n=len(A), inputs=["draft", "seasons", "early"], C=C, marks_averaged_either_side=SPAN, tiers=TIERS, labels=M), open("wr_model_v3.json", "w"), indent=1)


if __name__ == "__main__":
    main()
