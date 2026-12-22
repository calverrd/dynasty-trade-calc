"""RB, TE and QB prospect models, step 2: <pos>_inputs.csv -> <pos>_odds.csv, scorecard_<pos>.txt, <pos>_model.json.

    python3 pos_model.py RB|TE|QB [--selftest]

Form (the receiver model's): one L2 logistic for each scoring mark on a draft score plus a few inputs; each mark's weights are averaged with the marks one step either side; the level is reset so the odds
add up to the players who got there; odds never rise with the mark. A mark only one training player reached has no fit of its own: it uses its neighbours', or the highest fitted mark's. A missing input is the average for his draft score. Everything (scales, fills, weights) comes from the training classes only.

  RB  draft score (log pick, log positional rank, square root of pick: standardised, averaged) + reception share in his last season (the site's) + no Combine forty on a Day 3 pick (the site's) + career yards per
      team play with receiving yards counted twice, credited for schedule. C 1. Target: B2S 14+.
  TE  the same draft score + one receiving score (average of final-season yard share, best adjusted yards per team pass attempt, best catch share) + pounds over 258 (the site's). C 0.5. Target: B2S 12+ (1.5 a catch).
  QB  log pick + final-season share of team rushing yards, sacks out (the site's) + log of college starts (15+ attempts). C 0.5. Target: best single season of Years 1-3 at 20+ (6-point passing touchdowns), 8+ games.

Trained on classes 2011-2023. PLAN_RBTE.md and PLAN_QB.md say how these were picked and what failed. Hand-set numbers: C and the one-step averaging (compared in the round files, differences inside the noise);
258 pounds, pick 105 and the 6-game season are the site's own; the tier cuts are half the site's for TE (as for WR) and the site's own for QB, whose target hasn't changed. RB uses
QB's 50 / 25 / 10 plus a 5% step: it had half the site's (35 / 20 / 10 / 5) until Dec 22, when the owner saw how many Blue Chip backs busted (top_tier.txt).
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__))
FIRST, LAST, FORWARD, CHECK = 2011, 2023, 2015, (2005, 2010)
SPEC = {
    "RB": dict(marks=[4, 6, 8, 10, 12, 14, 16, 18, 20], head=14, second=12, top=16, inputs=["rs", "nf_d3", "wyd_car"], draft=["lp", "lr", "sq"], C=1.0, tiers={"Blue Chip": 50, "Cornerstone": 25, "Contributor": 10, "Upside": 5, "Longshot": 0}),
    "TE": dict(marks=[4, 6, 8, 10, 12, 14, 16, 18], head=12, second=10, top=14, inputs=["recv", "heavy"], draft=["lp", "lr", "sq"], C=0.5, tiers={"Blue Chip": 25, "Cornerstone": 12.5, "Upside": 5, "Longshot": 0}),
    "QB": dict(marks=[10, 12, 14, 16, 18, 20, 22, 24, 26], head=20, second=16, top=24, inputs=["rush_share", "log_starts"], draft=["lp"], C=0.5, tiers={"Blue Chip": 50, "Cornerstone": 25, "Upside": 10, "Longshot": 0})}
RECV, NEIGHBOURS = ["ms", "ryd_adj", "rs_best"], 1


def load(pos, f=None):
    D = pd.read_csv(f or os.path.join(HERE, f"{pos.lower()}_inputs.csv")); D["lp"], D["lr"], D["sq"] = np.log(D.pick), np.log(D["rank"] + 2), np.sqrt(D.pick)
    if pos == "RB": D["rs"] = D.site_rs.where(D.site_rs.notna() | (D.yr >= FIRST), D.rs6); D["nf_d3"] = D.no_forty.fillna(.3) * (D.pick > 105)      # .3: a prospect who hasn't had his Combine yet (26% of Day 3 backs since 2011 have no forty)
    if pos == "TE": D["ms"] = D.site_ms.where(D.site_ms.notna() | (D.yr >= FIRST), D.ys6); D["heavy"] = (D.wt - 258).clip(lower=0)
    return D


def on(D, label): return D.assign(best=D[f"best_{label}"])


def design(T, Q, S):
    """training and scoring columns: draft score first, then the inputs; scales and fills from T only"""
    z = lambda D, c: (D[c] - T[c].mean()) / T[c].std(); F = lambda D: D.assign(recv=pd.concat([z(D, c) for c in RECV], axis=1).mean(axis=1)) if "recv" in S["inputs"] else D; T2, Q2 = F(T), F(Q)
    x, y = (np.mean([z(D, c).values for c in S["draft"]], 0) for D in (T, Q)); X, Y = [x], [y]
    for c in S["inputs"]: k = T2[c].notna().values; f = np.polyfit(x[k], T2[c].values[k].astype(float), 1); X.append(np.where(T2[c].notna(), T2[c], np.polyval(f, x))); Y.append(np.where(Q2[c].notna(), Q2[c], np.polyval(f, y)))
    return np.column_stack(X).astype(float), np.column_stack(Y).astype(float)


def fit(X, best, S):
    mu, sd = X.mean(0), X.std(0) + 1e-9; A = (X - mu) / sd; M = S["marks"]; n = [int((best >= k - 1e-9).sum()) for k in M]; W = [LogisticRegression(C=S["C"], max_iter=3000).fit(A, best >= k - 1e-9).coef_[0] if m >= 2 else None for k, m in zip(M, n)]; out = []
    for j, m in enumerate(n):
        near = [i for i in range(max(0, j - NEIGHBOURS), min(len(M), j + NEIGHBOURS + 1)) if W[i] is not None] or [max(i for i in range(len(M)) if W[i] is not None)]; w = np.mean([W[i] for i in near], 0)
        out.append((brentq(lambda a: (1 / (1 + np.exp(-(a + A @ w)))).sum() - max(m, .5), -25, 25), w))
    return mu, sd, out


def odds(m, Y): mu, sd, w = m; A = (Y - mu) / sd; return np.minimum.accumulate(np.column_stack([1 / (1 + np.exp(-(a + A @ b))) for a, b in w]), 1)
def new(S): return lambda T, Q: (lambda XY: odds(fit(XY[0], T.best.values, S), XY[1]))(design(T, Q, S))


def plain(S, cols, C, order="min", above=None):
    """the comparison models' own form: a separate logistic for each mark, missing = the training median"""
    def f(T, Q):
        P = []
        for k in S["marks"]:
            c = cols + (above[1] if above and k > above[0] else []); md = T[c].median(); X, Y = T[c].fillna(md), Q[c].fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; y = T.best.values >= k - 1e-9
            P.append(LogisticRegression(C=C, max_iter=3000).fit(((X - mu) / sd).values, y).predict_proba(((Y - mu) / sd).values)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
        P = np.column_stack(P); return -np.sort(-P, 1) if order == "sort" else np.minimum.accumulate(P, 1)
    return f


def ridge_rb(S):
    """rbte_model.py's RB form: ridge (alpha 5) on log(1 + result) from log pick, reception share and the no-forty flag, turned into odds by a logistic on scores held out inside the training classes"""
    c = ["lp", "rs", "nf_d3"]
    def r(T, Q): md = T[c].median(); X, Y = T[c].fillna(md), Q[c].fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; return Ridge(alpha=5).fit((X - mu) / sd, np.log1p(T.best)).predict((Y - mu) / sd)
    def f(T, Q):
        s = np.full(len(T), np.nan)
        for y in T.yr.unique(): k = (T.yr == y).values; s[k] = r(T[~k], T[k])
        q = r(T, Q); P = [LogisticRegression(C=1.0).fit(s[:, None], T.best.values >= k - 1e-9).predict_proba(q[:, None])[:, 1] if (T.best >= k - 1e-9).any() else np.full(len(Q), .5 / (len(T) + 1)) for k in S["marks"]]; return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def others(pos):
    S = SPEC[pos]
    if pos == "RB": return {"draft slot": plain(S, ["lp"], 1.0), "current": ridge_rb(S), "January plan": plain(S, ["lp", "rs"], 1.0, "sort")}
    if pos == "TE": D = lambda T: T.assign(ms_cap=T.ms.clip(upper=.22)); g = plain(S, ["lp", "heavy"], .3, above=(12, ["ms_cap"])); return {"draft slot": plain(S, ["lp"], 1.0), "current": lambda T, Q: g(D(T), D(Q)), "January plan": plain(S, ["lp", "ms"], 1.0, "sort")}
    return {"draft slot": plain(S, ["lp"], 1.0), "current": plain(S, ["lp", "rush_share"], .3)}


def average(S): return lambda T, Q: (lambda XY: (lambda mu, sd: Ridge(alpha=5).fit((XY[0] - mu) / sd, T.best).predict((XY[1] - mu) / sd).clip(0))(XY[0].mean(0), XY[0].std(0) + 1e-9))(design(T, Q, S))


def held_out(A, f, forward=None):
    P = None
    for c in sorted(A.yr.unique()):
        if forward and c < forward: continue
        te = (A.yr == c).values; tr = (A.yr < c).values if forward else ~te; p = f(A[tr], A[te]); P = np.full((len(A),) + p.shape[1:], np.nan) if P is None else P; P[te] = p
    return P


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def grade(A, P, M): L = np.column_stack([loss(A.best.values >= k - 1e-9, P[:, j]) for j, k in enumerate(M)]); return {**{k: L[:, j] for j, k in enumerate(M)}, "all": L.mean(1)}
def auc(A, p, M, k): return roc_auc_score(A.best >= k - 1e-9, p[:, M.index(k)])
def compare(a, b, yr, draws=20000, seed=11):
    d = a - b; u = np.unique(yr); s, n = np.array([d[yr == c].sum() for c in u]), np.array([(yr == c).sum() for c in u]); i = np.random.default_rng(seed).integers(0, len(u), (draws, len(u))); m = s[i].sum(1) / n[i].sum(1); return d.mean(), np.quantile(m, .05), np.quantile(m, .95), int((s < 0).sum()), len(u)
def tier(p, S): return [next(n for n, c in S["tiers"].items() if x >= c) for x in 100 * np.asarray(p)]


def scorecard(pos, A, old, label, say):
    S = SPEC[pos]; M, h, s2 = S["marks"], S["head"], S["second"]; F = {"new": new(S)} | others(pos); nm = {"two": "best season of Years 1-3" if pos == "QB" else "best two seasons average", "any": "a season, any year of his career"}[label]
    say(f"==== {pos}: {nm}, {h}+ ===="); say(f"drafted {pos}s, classes {FIRST}-{LAST}: {len(A)} players, {int((A.best >= h - 1e-9).sum())} at {h}+, {int((A.best >= s2 - 1e-9).sum())} at {s2}+")
    def block(t, A, P):
        say(f"\n{t}"); G = {n: grade(A, p, M) for n, p in P.items()}
        for n, p in P.items(): say(f"  {n:12s} log loss {h}+ {G[n][h].mean():.4f}  {s2}+ {G[n][s2].mean():.4f}  all marks {G[n]['all'].mean():.4f}  AUC {h}+ {auc(A, p, M, h):.3f}  {s2}+ {auc(A, p, M, s2):.3f}")
        for n in list(P)[1:]:
            for k in (h, "all"): c = compare(G["new"][k], G[n][k], A.yr.values); say(f"  new minus {n}, {k if k == 'all' else str(k) + '+'}: {c[0]:+.4f} ({100 * c[0] / G[n][k].mean():+.1f}%)  90% range {c[1]:+.4f} to {c[2]:+.4f}  better in {c[3]} of {c[4]} classes")
    P = {n: held_out(A, f) for n, f in F.items()}; block(f"each class held out ({len(A)} players)", A, P)
    w = {n: held_out(A, f, FORWARD) for n, f in F.items()}; ok = ~np.isnan(w["new"][:, 0]); block(f"forward in time: earlier classes only, {FORWARD} on ({ok.sum()} players)", A[ok].reset_index(drop=True), {n: p[ok] for n, p in w.items()})
    if label == "two":
        q = {n: f(A, old) for n, f in F.items()}; note = {"RB": "sealed until the form was fixed; looked at once", "TE": "the first form failed here at 12+; this one was picked after seeing these classes, so it isn't a test", "QB": "the first form (with completion rate) failed here; this one was picked after seeing these classes, so it isn't a test"}[pos]
        if (old.best >= h - 1e-9).sum() >= 2: block(f"the older classes, {CHECK[0]}-{CHECK[1]} ({len(old)} players, {int((old.best >= h - 1e-9).sum())} at {h}+), never trained on: {note}", old, q)
        t = pd.DataFrame(dict(tier=tier(P["new"][:, M.index(h)], S), p=100 * P["new"][:, M.index(h)], two=A.best_two.values, any=A.best_any.values)); say(f"\ntiers, by {h}+ odds, each class held out: share of the tier at each mark or more")
        show = [k for k in M if k >= (16 if pos == "QB" else 8 if pos == "TE" else 10)]
        for n, c in S["tiers"].items(): g = t[t.tier == n]; say(f"  {n:12s} {c}%+  n {len(g):3d}  said {g.p.mean():3.0f}%   {'/'.join(map(str, show))}: {' '.join(f'{100 * (g.two >= k - 1e-9).mean():3.0f}' for k in show)}   any year: {' '.join(f'{100 * (g['any'] >= k - 1e-9).mean():3.0f}' for k in show)}")
        a, b = held_out(A, average(S)), held_out(A, average(S | dict(inputs=[]))); o = lambda p: np.mean([spearmanr(p[A.yr == y], A.best[A.yr == y])[0] for y in A.yr.unique()]); say(f"\nprojected points: typical miss {np.abs(a - A.best).mean():.2f} (draft score alone {np.abs(b - A.best).mean():.2f}), order inside a class {o(a):.3f} ({o(b):.3f})")
    say(""); return P


def selftest(pos, D):
    """the grader has to be able to say no: shuffled inputs, a planted signal, an empty model, hidden classes"""
    S = SPEC[pos]; M, h = S["marks"], S["head"]; A = on(D[D.yr.between(FIRST, LAST)].reset_index(drop=True), "two"); base = grade(A, held_out(A, new(S)), M)[h].mean(); rng = np.random.default_rng(1); ok = lambda n, c: (print(("ok   " if c else "FAIL ") + n), c)[1]; r = []
    B = A.copy(); B["best"] = rng.permutation(B.best.values); g = grade(B, held_out(B, new(S)), M)[h].mean(); r.append(ok(f"shuffled results: no better than a flat guess ({g:.3f})", g > loss((B.best >= h - 1e-9).values, np.full(len(B), (B.best >= h - 1e-9).mean())).mean() - .01))
    B = A.copy(); c = S["inputs"][-1]; B[c] = B.best + rng.normal(0, 1, len(B)); g = grade(B, held_out(B, new(S)), M)[h].mean(); r.append(ok(f"a planted signal is found ({g:.3f} against {base:.3f})", g < base - .05))
    P = held_out(A, new(S)); r.append(ok("odds never rise with the mark, and stay between 0 and 1", (np.diff(P, axis=1) <= 1e-12).all() and (P > 0).all() and (P < 1).all()))
    y = A.yr.max(); B = A.copy(); B.loc[B.yr == y, "best"] = 40.0; r.append(ok("a class's own results don't reach its odds", np.allclose(held_out(B, new(S))[(A.yr == y).values], P[(A.yr == y).values])))
    r.append(ok("no result after 2023 is in the file", D[D.yr > LAST][["best_two", "best_any"]].isna().all().all())); X, _ = design(A, A, S); q = odds(fit(X, A.best.values, S), X); r.append(ok("training odds add up to the hits at every mark", all(abs(q[:, j].sum() - (A.best >= k - 1e-9).sum()) < 1.6 for j, k in enumerate(M))))
    print(f"{sum(r)} of {len(r)} passed"); return all(r)


def main():
    pos = sys.argv[1]; S = SPEC[pos]; M, h = S["marks"], S["head"]; D = load(pos)
    if "--selftest" in sys.argv: sys.exit(0 if selftest(pos, D) else 1)
    lines = []; say = lambda s: (print(s), lines.append(s)); A, old, Q = (D[k].reset_index(drop=True) for k in (D.yr.between(FIRST, LAST), D.yr.between(*CHECK), D.yr > LAST)); O = pd.concat([A, Q], ignore_index=True)[["yr", "name", "pick", "rank", "rd", "last_college", "college", "status", "seasons", "best_two", "best_any", "best_any_year"] + [c for c in S["inputs"] if c != "recv"]].copy(); O["odds_from"] = [f"fit on {FIRST}-{LAST} without his class"] * len(A) + [f"fit on {FIRST}-{LAST}"] * len(Q)
    if pos == "TE": O["recv"] = pd.concat([(d := pd.concat([A, Q], ignore_index=True))[c].sub(A[c].mean()).div(A[c].std()) for c in RECV], axis=1).mean(axis=1)
    J = dict(pos=pos, marks=M, head=h, inputs=S["inputs"], draft=S["draft"], C=S["C"], tiers=S["tiers"], trained=[FIRST, LAST])
    for label in ("two", "any"):
        T, U = on(A, label), on(Q, label); P = scorecard(pos, T, on(old, label), label, say); q = {"new": new(S)(T, U), "current": others(pos)["current"](T, U), "draft slot": others(pos)["draft slot"](T, U)}; p = {n: np.vstack([P[n], q[n]]) for n in q}
        for j, k in enumerate(M): v = 100 * p["new"][:, j]; O[f"{label}_p{k}"] = (np.maximum(v, O[f"two_p{k}"]) if label == "any" else v).round(3)      # reaching a mark in Years 1-3 is reaching it in some year
        O[f"{label}_current"], O[f"{label}_slot"] = (100 * p["current"][:, M.index(h)]).round(3), (100 * p["draft slot"][:, M.index(h)]).round(3)
        if label == "two": O["tier"] = tier(p["new"][:, M.index(h)], S); O["projected"] = np.concatenate([held_out(T, average(S)), average(S)(T, U)]).round(2)
        X, _ = design(T, T, S); m = fit(X, T.best.values, S); J[label] = dict(mu=m[0].round(5).tolist(), sd=m[1].round(5).tolist(), marks={str(k): dict(level=round(float(a), 5), weights=np.round(w, 5).tolist()) for k, (a, w) in zip(M, m[2])})
    O.sort_values(["yr", "pick"]).to_csv(f"{pos.lower()}_odds.csv", index=False); open(f"scorecard_{pos}.txt", "w").write("\n".join(lines) + "\n"); json.dump(J, open(f"{pos.lower()}_model.json", "w"), indent=1); print("wrote", f"{pos.lower()}_odds.csv", len(O))


if __name__ == "__main__": main()
