"""The rookie model at every position, and what it is graded against. Shared by dev.py, grade.py and current.py.

THE MODEL (`paths`): the answer is worked out from its own definition. Year 1 is known once it is over; until then, how it finishes is a spread of outcomes. Year 2 and then Year 3 are spreads too: does he play enough
games, and at what points a game, from his draft-day odds and what he has shown as a rookie (Year 3 also from the Year 2 it follows). Each spread is how far past players finished from the same projection. Every path is
counted, so one set of paths gives his odds at every mark, over Years 1-3 and over the next two years alone.
What he has shown = his points a game, pulled toward what his draft-day odds say by as many games as the spread of the data asks for. WR, RB, TE: per healthy game (games missed hurt are left out, games he was available
for and didn't play count as zero). QB: per game played, because a rookie who sits behind a starter isn't being judged.
"""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
FINAL = 99; GRID = 60
SPEC = {      # rungs: the marks shown. head / second: hit and starter. kind: "two" = best two of Years 1-3 averaged, "one" = best one of them. gate: games that make a season. live / C: the live rookie page's inputs and strength
    "WR": dict(rungs=[10, 12, 14, 16, 18, 20], head=14, second=12, kind="two", gate=7, how="healthy", live=["prior", "U", "A"], C=.3, first=2011),
    "RB": dict(rungs=[10, 12, 14, 16, 18, 20], head=14, second=12, kind="two", gate=7, how="healthy", live=["prior", "ppg", "A"], C=.3, first=2011),
    "TE": dict(rungs=[8, 10, 12, 14, 16, 18], head=12, second=10, kind="two", gate=7, how="healthy", live=["lp", "U", "A"], C=.3, first=2013, lam=.15),      # NUMBERS.md N235, PLAN.md Amendment 5 (half-life ~4.6 games)
    "QB": dict(rungs=[16, 18, 20, 22, 24, 26], head=20, second=16, kind="one", gate=8, how="played", live=["prior", "ppg", "A"], C=.03, first=2011, lam=.15)}      # NUMBERS.md N235, PLAN.md Amendment 5 (tab still shows live, Amendment 2)
ll = lambda y, p: -(y * np.log(np.clip(p, 1e-3, 1 - 1e-3)) + (1 - y) * np.log(1 - np.clip(p, 1e-3, 1 - 1e-3))); lgt = lambda p: np.log(np.clip(p, 1e-3, 1 - 1e-3) / (1 - np.clip(p, 1e-3, 1 - 1e-3))); sig = lambda z: 1 / (1 + np.exp(-z))
def auc(y, p): a, b = p[y == 1], p[y == 0]; return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean()) if len(a) and len(b) else np.nan
def rps(v, P, rungs): return ((P - (v[:, None] >= np.array(rungs) - 1e-9)) ** 2).sum(1)
def z_(X): mu, sd = X.mean(0), X.std(0) + 1e-9; return lambda A: (A - mu) / sd
def chance(X, y, C=1.0): z = z_(X); return (lambda B: np.full(len(B), float(np.mean(y)))) if len(set(y)) < 2 else (lambda m: lambda B: m.predict_proba(z(B))[:, 1])(LogisticRegression(C=C, max_iter=3000).fit(z(X), y))
def line(X, y, ridge=1.0): z = z_(X); one = lambda A: np.column_stack([np.ones(len(A)), z(A)]); Z = one(X); b = np.linalg.solve(Z.T @ Z + np.diag([0.0] + [ridge] * X.shape[1]), Z.T @ y); return lambda A: one(A) @ b
def width(m, e, least): X = np.column_stack([np.ones(len(m)), m]); b = np.linalg.lstsq(X, np.abs(e) * 1.2533, rcond=None)[0]; return lambda v: np.maximum(b[0] + b[1] * v, least)      # the size of a miss, a straight line in the projection
def thin(r): return np.quantile(r, (np.arange(GRID) + .5) / GRID) if len(r) > GRID else np.sort(r)
def boot(d, yr, a=.05, n=20000): c = np.unique(yr); S = np.array([[d[yr == k].sum(), (yr == k).sum()] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (n, len(c))); z = S[i, 0].sum(1) / S[i, 1].sum(1); return float(np.quantile(z, a)), float(np.quantile(z, 1 - a))
def flips(c): f = np.array([[1 if (i >> j) & 1 else -1 for j in range(len(c))] for i in range(2 ** len(c))]); return float(np.mean(np.abs(f @ c) >= abs(c.sum()) - 1e-12))


def after(R, W, k, S):
    """every rookie after his team's first k games: points, usage, boxes so far, and the games left. k = FINAL: the whole season"""
    A = R.copy(); w = W if k == FINAL else W[W.k <= k]; key = pd.MultiIndex.from_frame(A[["yr", "pick"]]); g = w.groupby(["yr", "pick"]); b = w.groupby(["yr", "pick", "box"]).size().unstack(fill_value=0).reindex(key).fillna(0)
    for c in ("pts", "tgt", "rec", "ryd", "rtd", "snap"): A[c] = g[c].sum().reindex(key).fillna(0).values
    for c in "PSHBU": A["g" + c] = b[c].values if c in b else 0.0
    q = w[w.box.isin(["P"] if S["how"] == "played" else list("PSB"))].groupby(["yr", "pick"]).pts; A["var"] = q.var().where(q.size() >= 4).reindex(key).values; A["tg"] = g.size().reindex(key).fillna(0).values.astype(float); A["on"] = g.box.last().reindex(key).isin(["P", "S"]).values * 1.0
    total = 16 + (S["kind"] == "one") * (A.yr >= 2021); A["left"] = 0 if k == FINAL else (total - k).clip(lower=0); t = A.tg.clip(lower=1); A["A"], A["ppg"], A["lp"] = A.gP / t, A.pts / A.gP.clip(lower=1), np.log(A.pick); A["U"] = (2.2 * A.tgt + A.rec + .12 * A.ryd + .5 * A.rtd) / t if S["head"] == 14 else (A.tgt + 10 * A.snap) / t; A["t"] = (A.tg if k == FINAL else k) / 17; A["k"] = k
    lam = S.get("lam", 0)
    if lam > 0:
        wb = w[w.box.isin(["P"] if S["how"] == "played" else list("PSB"))].copy()
        wb["pts_"] = pd.to_numeric(wb.pts, errors="coerce").fillna(0)
        wb["lag_"] = wb.groupby(["yr", "pick"]).k.transform("max") - wb.k
        ew = np.exp(-lam * wb["lag_"])
        rec = ((wb["pts_"] * ew).groupby([wb.yr, wb.pick]).sum() / ew.groupby([wb.yr, wb.pick]).sum()).reindex(key).values
        ga = (A.gP if S["how"] == "played" else A.gP + A.gS + A.gB).values.astype(float)
        A["pts_rec"] = np.where(np.isnan(rec), A.ppg.values, rec) * ga
    return A


def shown(T, Q, S):
    """points a game so far, pulled toward what his draft-day odds say. How many games of pull: the spread from game to game over the spread between rookies"""
    games = lambda A: (A.gP if S["how"] == "played" else A.gP + A.gS + A.gB).values.astype(float); pts = lambda A: (A.pts_rec if "pts_rec" in A and S.get("lam", 0) > 0 else A.pts).values.astype(float); one = lambda A: np.column_stack([np.ones(len(A)), A.prior.values]); n = games(T)
    def wls(m): r = np.sqrt(n[m]); return np.linalg.lstsq(one(T)[m] * r[:, None], pts(T)[m] / np.maximum(n[m], 1) * r, rcond=None)[0]
    m = n >= 4; e = pts(T)[m] / n[m] - one(T)[m] @ wls(m); v = T["var"].values[m]; ok = ~np.isnan(v); s2 = float(np.average(v[ok], weights=n[m][ok])); pull = s2 / max(float(np.average(e ** 2, weights=n[m])) - s2 * m.sum() / n[m].sum(), .5); b = wls(np.ones(len(T), bool))
    return [(pts(A) + pull * np.maximum(one(A) @ b, 0)) / (games(A) + pull) for A in (T, Q)]


def paths(S, what=("main",), cols=("y1", "y2", "y3"), gate=None):
    """what: "main" (the position's hit over Years 1-3), "next" (Years 2 and 3 alone: averaged, or the better one for QB), "one" (the better of the three). Returns {what: odds at each rung}"""
    gate = gate or S["gate"]
    def f(T, Q):
        a, b = shown(T, Q, S); n = len(Q); y1, y2, y3 = (T[c].values.astype(float) for c in cols); p1, p2, p3 = y1 > 0, y2 > 0, y3 > 0; X, Y = np.column_stack([T.prior.values, a]), np.column_stack([Q.prior.values, b]); over_ = Q.left.values.max() == 0
        if over_: d1, w1 = Q[cols[0]].values.astype(float)[:, None], np.ones((n, 1))
        else:      # the rest of Year 1
            Z = lambda A, t: np.column_stack([A.prior.values, t, A.ppg.values]); m1 = line(Z(T, a)[p1], y1[p1]); e1 = y1[p1] - m1(Z(T, a)[p1]); s1 = width(m1(Z(T, a)[p1]), e1, .3); r1 = thin(e1 / s1(m1(Z(T, a)[p1]))); q1 = m1(Z(Q, b)); u = lambda A: ((A.gP < gate) & (A.gP + A.left >= gate)).values
            G = lambda A, t: np.column_stack([t, A.gP.values, A.on.values]); g1 = np.where(Q.gP.values >= gate, 1.0, 0.0)
            if u(T).any() and u(Q).any(): g1[u(Q)] = chance(G(T, a)[u(T)], p1[u(T)])(G(Q, b)[u(Q)])
            d1 = np.column_stack([np.zeros(n), np.maximum(q1[:, None] + s1(q1)[:, None] * r1[None], .1)]); w1 = np.column_stack([1 - g1, np.repeat(g1[:, None] / len(r1), len(r1), 1)])
        c = lambda A, v: np.column_stack([A, v, v > 0]); h1 = d1.shape[1]; X2 = c(X, y1); go2 = chance(X2, p2); m2 = line(X2[p2], y2[p2]); e2 = y2[p2] - m2(X2[p2]); s2 = width(m2(X2[p2]), e2, 1.5); r2 = thin(e2 / s2(m2(X2[p2])))
        X3 = c(X2, y2); go3 = chance(X3, p3); m3 = line(X3[p3], y3[p3]); e3 = y3[p3] - m3(X3[p3]); s3 = width(m3(X3[p3]), e3, 1.5); r3 = np.sort(e3 / s3(m3(X3[p3])))
        Y2 = c(np.repeat(Y, h1, 0), d1.ravel()); q2, g2 = m2(Y2), go2(Y2); h2 = len(r2) + 1; d2 = np.column_stack([np.zeros(n * h1), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], .1)]); w2 = np.column_stack([1 - g2, np.repeat(g2[:, None] / len(r2), len(r2), 1)]) * w1.ravel()[:, None]
        V = c(np.repeat(Y2, h2, 0), d2.ravel()); g3, q3 = go3(V).reshape(-1, h2), m3(V).reshape(-1, h2); t3 = s3(q3); over = lambda need: np.where(need <= .1, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3)))      # the chance Year 3 reaches a number
        one = d1.ravel()[:, None]; hi, lo = np.maximum(one, d2), np.minimum(one, d2); out = {}; add = lambda P: (w2 * P).sum(1).reshape(n, h1).sum(1)
        for w in what:
            z = ("two" if S["kind"] == "two" else "one") if w == "main" else ("next_two" if S["kind"] == "two" else "next_one") if w == "next" else w; P = []
            for r in S["rungs"]:
                r -= 1e-9; P.append(add(np.where(hi + lo >= 2 * r, 1.0, over(2 * r - hi)) if z == "two" else np.where(hi >= r, 1.0, over(r)) if z == "one" else over(2 * r - d2) if z == "next_two" else np.where(d2 >= r, 1.0, over(r))))
            out[w] = np.minimum.accumulate(np.column_stack(P), 1)
        return out
    return f


def pooled(A, S, label, prior):
    """the live rookie page's model converted: its inputs, one L2 logistic over every team game at once, each input also times how far into the season it is. Rookies with 2+ games. {game: odds}"""
    P = pd.concat([A[k].assign(i=range(len(A[k]))) for k in A]); P = P[(P.gP >= 2) & (P.yr >= S["first"])]; out = {k: np.full((len(A[k]), len(S["rungs"])), np.nan) for k in A}
    def X(d): x, t = d[S["live"]].values.astype(float), d.t.values[:, None]; return np.hstack([x, x * t, t, t * t])
    for c in sorted(P.yr.unique()):
        p = dict(enumerate(prior[c])); T, Q = P[P.yr != c].assign(prior=lambda d: d.i.map(p)), P[P.yr == c].assign(prior=lambda d: d.i.map(p)); z = z_(X(T)); o = []
        for r in S["rungs"]: y = (T[label] >= r - 1e-9).astype(int).values; o.append(LogisticRegression(C=S["C"], max_iter=4000).fit(z(X(T)), y).predict_proba(z(X(Q)))[:, 1] if y.sum() > 1 else np.full(len(Q), .001))
        o = np.minimum.accumulate(np.column_stack(o), 1)
        for k in A: m = (Q.k == k).values; out[k][Q.i.values[m]] = o[m]
    return out


def plain(E, S, cols, label, prior, C=.3):
    """an ordinary logistic on draft-day odds and the given season-end columns, each class by a fit without it"""
    out = np.zeros((len(E), len(S["rungs"]))); yr = E.yr.values
    for c in np.unique(yr):
        a, q = yr != c, yr == c; X = np.column_stack(([prior[c]] if "prior" in cols else []) + [E[k].values.astype(float) for k in cols if k != "prior"]); z = z_(X[a])
        for j, r in enumerate(S["rungs"]): y = (E[label].values[a] >= r - 1e-9).astype(int); out[q, j] = LogisticRegression(C=C, max_iter=3000).fit(z(X[a]), y).predict_proba(z(X[q]))[:, 1] if y.sum() > 1 else .001
    return np.minimum.accumulate(out, 1)


def held(A, f, prior):
    """each class by a fit without it, on that class's own set of draft-day odds"""
    out = None
    for c in sorted(A.yr.unique()):
        B = A.assign(prior=prior[c]); m = (A.yr == c).values; r = f(B[~m], B[m])
        if out is None: out = {k: np.zeros((len(A), v.shape[1])) for k, v in r.items()}
        for k, v in r.items(): out[k][m] = v
    return out
