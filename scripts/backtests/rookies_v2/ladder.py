"""What an opened rookie shows (PLAN.md Amendment 3): his own odds at every mark, over his best two of Years 1-3 and over his career, and his projected B2S. python3 ladder.py [--shuffle]  ->  <pos>_ladder.csv, ladder.txt, ladder.json

projected = the middle of the same model's outcomes the tab's odds come from: the number he is as likely to beat as to miss. So it is at the mark or above exactly when his odds there are 50% or more. Past classes: by a fit without his class.
career at each mark = grade.career's model (draft-day odds and points shown, classes to 2020, done if a finished rookie year already was one), fit at that mark; never below his odds over Years 1-3, and never out of order with the hit's own number.
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
ARGS = "--shuffle" in sys.argv      # before grade.py trims it
import forms as F, grade as G
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore"); HERE = G.HERE; SHUF = ARGS; SHOWS = {"WR": "new", "RB": "live", "TE": "new", "QB": "live"}      # what the tab shows (make_beta_json.py)
L = []; OUT = {}; rng = np.random.default_rng(5)
def say(s): print(s, flush=True); L.append(s)
GRIDS = {"new": [float(x) for x in range(1, 31)], "live": [float(x) for x in range(2, 31, 2)]}      # the live model is a separate fit at every mark and jumps between neighbours (PLAN.md), so only even marks, the page's own six among them
def curve(P, floor, GRID):
    """the point where the chance of reaching it falls to 50%, straight lines between the grid's points; never under what he already has"""
    out = np.full(len(P), np.nan); g = np.array([0.0] + GRID)
    for i, p in enumerate(P):
        if np.isnan(p).any(): continue
        q = np.r_[1.0, p]; k = int(np.argmax(q < .5)) if (q < .5).any() else len(q) - 1; out[i] = g[k] if q[k] >= .5 else g[k - 1] + (g[k] - g[k - 1]) * (q[k - 1] - .5) / (q[k - 1] - q[k])
    return np.maximum(out, floor)
def careers(S):
    def f(T, Q):
        o = [G.career({**S, "head": r})(T, Q)["career"][:, 0] if ((T.yr <= 2020) & (T.best_any >= r - 1e-9)).sum() > 1 else np.full(len(Q), .001) for r in S["rungs"]]
        c, i = np.column_stack(o), S["rungs"].index(S["head"])      # six separate fits can cross: the page's own number (the hit's) stays put and the others give way to it
        c[:, i:] = np.minimum.accumulate(c[:, i:], 1); c[:, :i + 1] = np.maximum.accumulate(c[:, i::-1], 1)[:, ::-1]; return {"c": c}
    return f
def converted(A, S, tr):      # current.py's, for the classes after 2023
    P = pd.concat([A[k].assign(i=range(len(A[k]))) for k in A]); X = lambda d: (lambda x, t: np.hstack([x, x * t, t, t * t]))(d[S["live"]].values.astype(float), d.t.values[:, None]); T = P[P.i.isin(np.where(tr)[0]) & (P.gP >= 2) & (P.yr >= S["first"])]; z = F.z_(X(T)); out = {}
    M = [(lambda y: LogisticRegression(C=S["C"], max_iter=4000).fit(z(X(T)), y) if 1 < y.sum() < len(y) - 1 else float(y.mean()))((T.hit >= r - 1e-9).astype(int).values) for r in S["rungs"]]
    for k in A: Q = A[k][~tr]; p = np.minimum.accumulate(np.column_stack([np.full(len(Q), m) if isinstance(m, float) else m.predict_proba(z(X(Q)))[:, 1] for m in M]), 1); p[Q.gP.values < 2] = np.nan; out[k] = p
    return out

for pos, S in F.SPEC.items():
    GRID = GRIDS[SHOWS[pos]]; fine = {**S, "rungs": GRID}; R, W = G.load(pos); half = 1.0 if S["kind"] == "one" else .5
    if SHUF: a = (R.yr <= G.LAST).values; i = np.where(a)[0]; j = rng.permutation(i); R.loc[i, ["y1", "y2", "y3", "hit", "best_any", "l1"]] = R.loc[j, ["y1", "y2", "y3", "hit", "best_any", "l1"]].values
    P = R[R.yr <= G.LAST].reset_index(drop=True); w = W[W.yr <= G.LAST]; pr = G.draft_day(pos, P); P["prior"] = [pr[c][i] for i, c in enumerate(P.yr)]; KS = G.KS; E = F.after(P, w, F.FINAL, S)
    if SHOWS[pos] == "new": Z = F.held(E, F.paths(fine, ("main",)), pr)["main"]
    else: Z = F.pooled({k: F.after(P, w, k, S) for k in KS}, fine, "hit", pr)[F.FINAL]
    pj, C = curve(Z, half * P.y1.values, GRID), F.held(E, careers(S), pr)["c"]; head = f"{SHOWS[pos]}{S['head']}"; O = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")); main_ = O[[f"{SHOWS[pos]}{r}" for r in S["rungs"]]].values / 100; assert (O.pick.values == P.pick.values).all()
    if S["kind"] == "one": main_ = np.where(P.y1.values[:, None] >= np.array(S["rungs"]) - 1e-9, 1.0, main_)
    C = np.where(np.isnan(main_), C, np.fmax(C, main_)); T = P[["name", "yr", "pick"]].copy(); T["proj"] = pj.round(4)
    for a, r in enumerate(S["rungs"]): T[f"c{r}"] = (100 * C[:, a]).round(4)
    # ---- how far off
    b = (E.gP >= 2).values & ~np.isnan(pj) & (P.yr >= S["first"]).values; v = P.hit.values; e = np.abs(v - pj)[b]; yr = P.yr.values; one = np.zeros(len(P))
    for c in np.unique(yr): t = b & (yr != c); q = yr == c; X = lambda m: np.column_stack([np.ones(m.sum()), E.ppg.values[m]]); one[q] = X(q) @ np.linalg.lstsq(X(t), v[t], rcond=None)[0]
    e1 = np.abs(v - np.maximum(one, 0))[b]; lo, hi = F.boot(e - e1, yr[b]); say(f"\n==== {pos}, {'best season' if S['kind'] == 'one' else 'B2S'}, {SHOWS[pos]} model{' (SHUFFLED OUTCOMES)' if SHUF else ''} ====\nprojected points, classes {yr[b].min()}-{yr[b].max()}, {b.sum()} rookies with 2+ games, each class held out: average miss {e.mean():.2f}, middle miss {np.median(e):.2f}; from rookie points a game alone {e1.mean():.2f} (difference {(e - e1).mean():+.2f} [90% {lo:+.2f}, {hi:+.2f}])")
    B = []
    for lo_, hi_ in ((0, 6), (6, 10), (10, 14), (14, 40)):
        g = b & (pj >= lo_) & (pj < hi_)
        if g.any(): B.append(dict(lo=lo_, hi=hi_, n=int(g.sum()), said=round(float(pj[g].mean()), 1), did=round(float(v[g].mean()), 1), middle=round(float(np.median(v[g])), 1), beat=round(100 * float((v[g] >= pj[g]).mean())), miss=round(float(np.abs(v - pj)[g].mean()), 1)))
    say("  " + "; ".join(f"projected {x['lo']}-{x['hi']} (n {x['n']}): said {x['said']}, average {x['did']}, middle {x['middle']}, {x['beat']}% reached it, average miss {x['miss']}" for x in B))
    inc = [(r, a) for a, r in enumerate(S["rungs"])]; g = yr <= 2020; ck = []
    for r, a in inc:
        s_, d_ = float(C[g, a].sum()), int((P.best_any.values[g] >= r - 1e-9).sum()); ok = abs(s_ - d_) <= max(.2 * d_, 3); ck.append(bool(ok)); say(f"  career {r}+, classes 2011-2020, everyone drafted ({g.sum()}): said {s_:.1f}, did {d_}, AUC {F.auc((P.best_any.values[g] >= r - 1e-9).astype(int), C[g, a]):.3f}  {'shown' if ok else 'NOT shown'}")
    h = b & ~np.isnan(main_[:, 0]); say("  best two at each mark, the rookies above: " + "; ".join(f"{r}+ said {main_[h, a].sum():.1f}, did {(v[h] >= r - 1e-9).sum()}" for r, a in inc))
    OUT[pos] = dict(n=int(b.sum()), classes=[int(yr[b].min()), int(yr[b].max())], miss=round(float(e.mean()), 2), middle=round(float(np.median(e)), 2), ppg_miss=round(float(e1.mean()), 2), bands=B, career_ok=ck)
    if SHUF: continue
    # ---- the classes the tab shows after 2023
    pr0 = G.draft_day(pos, R)[0]; R["prior"] = pr0; tr = (R.yr <= G.LAST).values; now = int(W[W.yr == 2026].k.max()); cur = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_current.csv")); now = int(cur[cur.yr == 2026].team_games.max()); add = []
    A = {k: F.after(R, W[(W.yr < 2026) | (W.k <= now)], k, S) for k in KS}; live = converted(A, fine, tr) if SHOWS[pos] == "live" else None; wh = np.cumsum(~tr) - 1
    for y, k in ((2025, F.FINAL), (2026, now)):
        q = (R.yr == y).values; z = F.paths(fine, ("main",))(A[k][tr], A[k][q])["main"] if live is None else live[k][wh[q]]; p = curve(z, half * np.nan_to_num(R.y1.values[q].astype(float)) if y == 2025 else 0.0, GRID); c = careers(S)(A[k][tr], A[k][q])["c"]
        t = R.loc[q, ["name", "yr", "pick"]].reset_index(drop=True); t["proj"] = p.round(4); m = t.merge(cur, on=["yr", "pick"], suffixes=("", "_"), how="left"); M = m[[f"{SHOWS[pos]}{r}" for r in S["rungs"]]].values / 100
        if S["kind"] == "one" and y == 2025: M = np.where(m.y1.values[:, None] >= np.array(S["rungs"]) - 1e-9, 1.0, M)
        c = np.where(np.isnan(M), c, np.fmax(c, M))
        for a, r in enumerate(S["rungs"]): t[f"c{r}"] = (100 * c[:, a]).round(4)
        add.append(t)
    pd.concat([T] + add).to_csv(os.path.join(HERE, f"{pos.lower()}_ladder.csv"), index=False)
if not SHUF: json.dump(OUT, open(os.path.join(HERE, "ladder.json"), "w"), indent=1); open(os.path.join(HERE, "ladder.txt"), "w").write("PLAN.md Amendment 3. python3 ladder.py\n" + "\n".join(L) + "\n")
