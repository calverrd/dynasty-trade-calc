"""The forms tried for the WR rookie model, shared by dev.py (older classes) and grade.py (2011-2023).

A rookie comes in with `prior` (the log-odds of B2S 14+ before he played) and his season so far: pts, and his team games by box (build.py: P stat line, S snaps only, H hurt or away, B available
and didn't play, U unknown). Every form returns P(B2S >= rung) for the rungs below, never rising with the rung.
"""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
RUNGS = [10, 12, 14, 16, 18, 20]
ll = lambda y, p: -(y * np.log(np.clip(p, 1e-3, 1 - 1e-3)) + (1 - y) * np.log(1 - np.clip(p, 1e-3, 1 - 1e-3)))
lgt = lambda p: np.log(np.clip(p, 1e-3, 1 - 1e-3) / (1 - np.clip(p, 1e-3, 1 - 1e-3))); sig = lambda z: 1 / (1 + np.exp(-z))
def auc(y, p): a, b = p[y == 1], p[y == 0]; return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean())
def rps(b, P): return ((P - (b[:, None] >= np.array(RUNGS) - 1e-9)) ** 2).sum(1)
def z_(X): mu, sd = X.mean(0), X.std(0) + 1e-9; return lambda A: (A - mu) / sd
def held_out(D, f): return np.vstack([f(D[D.yr != c], D[D.yr == c]) for c in sorted(D.yr.unique())]) if (np.diff(D.yr.values) >= 0).all() else 1 / 0      # rows in class order


def slot_prior(D, C=.3):
    """draft slot alone, each class by a fit without it"""
    X = np.log(D.pick.values.astype(float))[:, None]; y = (D.b2s >= 14 - 1e-9).astype(int).values; o = np.zeros(len(D))
    for c in D.yr.unique(): a = (D.yr != c).values; z = z_(X[a]); o[~a] = LogisticRegression(C=C).fit(z(X[a]), y[a]).decision_function(z(X[~a]))
    return o


def games(D, how):
    """how many games his points are spread over: "played" (stat line), "healthy" (every game he was available for) or "team" (every team game)"""
    return {"played": D.gP, "healthy": D.gP + D.gS + D.gB, "team": D.tg}[how].values.astype(float)


def shrink(D, how="healthy"):
    """how many games make a rookie's own points a game worth as much as what his draft slot says: the spread from game to game over the spread between rookies"""
    n = games(D, how); m = n >= 4; r = D.pts.values[m] / n[m]; X = np.column_stack([np.ones(m.sum()), D.prior.values[m]]); w = n[m]; b = np.linalg.lstsq(X * np.sqrt(w)[:, None], r * np.sqrt(w), rcond=None)[0]; e = r - X @ b
    v = D["var"].values[m]; q = ~np.isnan(v); s2 = float(np.average(v[q], weights=w[q])); t2 = max(float(np.average(e ** 2, weights=w)) - s2 * m.sum() / w.sum(), .5); return s2 / t2, s2 ** .5, t2 ** .5


def talent(T, Q, how, k, points="pts"):
    """points a game, pulled toward what the prior says by k games"""
    n = games(T, how); X = lambda A: np.column_stack([np.ones(len(A)), A.prior.values]); w = np.sqrt(n); b = np.linalg.lstsq(X(T) * w[:, None], T[points].values / np.maximum(n, 1) * w, rcond=None)[0]
    return [(A[points].values + k * np.maximum(X(A) @ b, 0)) / (games(A, how) + k) for A in (T, Q)]


def logit(cols, C=.3):
    """one L2 logistic a rung on the given columns"""
    def f(T, Q):
        X, Y = cols(T, Q); z = z_(X); P = []
        for r in RUNGS: y = (T.b2s >= r - 1e-9).astype(int).values; P.append(LogisticRegression(C=C, max_iter=2000).fit(z(X), y).predict_proba(z(Y))[:, 1] if y.sum() > 1 else np.full(len(Y), .001))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def cols(*names, how="healthy", k=None):
    def g(T, Q):
        kk = shrink(T, how)[0] if k is None else k; t = talent(T, Q, how, kk); out = []
        for j, A in enumerate((T, Q)):
            c = dict(prior=A.prior.values, talent=t[j], ppg=A.pts.values / np.maximum(A.gP.values, 1), A=(A.gP / A.tg.clip(lower=1)).values, hurt=(A.gH / A.tg.clip(lower=1)).values, bench=(A.gB / A.tg.clip(lower=1)).values); out.append(np.column_stack([c[n] for n in names]))
        return out
    return g


def ols(X, y, ridge=1.0):
    z = z_(X); Z = np.column_stack([np.ones(len(X)), z(X)]); b = np.linalg.solve(Z.T @ Z + np.diag([0.0] + [ridge] * X.shape[1]), Z.T @ y); e = y - Z @ b; return (lambda A: np.column_stack([np.ones(len(A)), z(A)]) @ b), e


def arithmetic(how="healthy", k=None, extra=(), what="b2s", points="pts"):
    """B2S worked out from its own definition. Year 1 is known. Year 2, then Year 3, is a spread of outcomes: does he play 7+ games, and at what points a game, each from his draft-day odds and his rookie year (Year 3 also from
    the Year 2 it follows). The spread is the leftovers of past receivers at the same step, so a season can miss the way theirs did. Every Year 2 is paired with every Year 3 (no random draws), the best two of the three are
    averaged, and the share at each rung is his odds. what: "b2s", "next" (Years 2 and 3 averaged) or "one" (the better of Years 2 and 3)."""
    def f(T, Q):
        kk = shrink(T, how)[0] if k is None else k; a, b = talent(T, Q, how, kk, points); more = lambda A: [(A[c] / A.tg.clip(lower=1)).values if c in ("gH", "gB") else A[c].values for c in extra]
        X, Y = np.column_stack([T.prior.values, a] + more(T)), np.column_stack([Q.prior.values, b] + more(Q)); y2, y3 = T.y2.values, T.y3.values; p2, p3 = y2 > 0, y3 > 0; W3 = lambda A, v: np.column_stack([A, v, v > 0])
        go2 = chance(X, p2); m2, e2 = ols(X[p2], y2[p2]); s2 = spread(m2(X[p2]), e2); r2 = np.sort(e2 / s2(m2(X[p2]))); X3 = W3(X, y2); go3 = chance(X3, p3); m3, e3 = ols(X3[p3], y3[p3]); s3 = spread(m3(X3[p3]), e3); r3 = np.sort(e3 / s3(m3(X3[p3])))
        n, h = len(Q), len(r2); q2 = m2(Y); d2 = np.column_stack([np.zeros(n), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], .1)]); w = np.column_stack([1 - go2(Y), np.repeat(go2(Y)[:, None] / h, h, 1)])      # his Year 2s and their weights
        V = W3(np.repeat(Y, h + 1, 0), d2.ravel()); g3 = go3(V).reshape(n, h + 1); q3 = m3(V).reshape(n, h + 1); t3 = s3(q3); over = lambda need: np.where(need <= .1, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3)))      # chance Year 3 reaches a number
        one = Q.y1.values[:, None]; hi, lo = np.maximum(one, d2), np.minimum(one, d2); P = []
        for r in RUNGS: P.append((w * {"b2s": np.where(hi + lo >= 2 * r - 1e-9, 1.0, over(2 * r - hi - 1e-9)), "next": over(2 * r - d2 - 1e-9), "one": np.where(d2 >= r - 1e-9, 1.0, over(r - 1e-9))}[what]).sum(1))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def after(R, W, k):
    """every rookie after his team's first k games: his points, boxes and spread so far, with the games left; k = 16 is the whole season"""
    A = R.drop(columns=["gP", "gS", "gH", "gB", "gU", "pts", "var", "tg"]).copy(); w = W[W.k <= k] if k < 16 else W; key = pd.MultiIndex.from_frame(A[["yr", "pick"]]); g = w.groupby(["yr", "pick"])
    b = w.groupby(["yr", "pick", "box"]).size().unstack(fill_value=0).reindex(key).fillna(0); A["pts"] = g.pts.sum().reindex(key).fillna(0).values; A["tg"] = g.size().reindex(key).fillna(0).values.astype(float)
    for c in "PSHBU": A["g" + c] = b[c].values if c in b else 0.0
    q = w[w.box.isin(list("PSB"))].groupby(["yr", "pick"]).pts; A["var"] = q.var().where(q.size() >= 4).reindex(key).values; A["left"] = max(16 - k, 0)
    for n, c in dict(tgt="targets", rec="receptions", ryd="yards", rtd="tds").items(): A[n] = g[c].sum().reindex(key).fillna(0).values
    A["use"] = 2.2 * A.tgt + A.rec + .12 * A.ryd + .5 * A.rtd; A["on"] = g.box.last().reindex(key).isin(["P", "S"]).values * 1.0; return A


def in_season(how="healthy", k=None, carry=True, grid=60, what="b2s", usage=False, later=("y2", "y3")):
    """the same arithmetic part-way through a rookie year: the rest of Year 1 is a spread of outcomes too (does he get to 7 games, and where does his points a game finish), then Year 2, then Year 3.
    carry: the Year 1 number each path finishes on also feeds that path's Years 2 and 3. grid: how many evenly spaced leftovers stand in for each step's spread. usage: his usage per healthy game (the live model's weights),
    pulled the same way, joins as an input. later: the columns holding Years 2 and 3."""
    def f(T, Q):
        kk = shrink(T, how)[0] if k is None else k; a, b = talent(T, Q, how, kk); left = float(T.left.iloc[0]); n = len(Q); y1, y2, y3 = T.y1.values, T[later[0]].values, T[later[1]].values; p1, p2, p3 = y1 > 0, y2 > 0, y3 > 0
        thin = lambda r: np.quantile(r, (np.arange(grid) + .5) / grid) if len(r) > grid else np.sort(r); X, Y = [np.column_stack([A.prior.values, t] + u) for A, t, u in zip((T, Q), (a, b), [[v] for v in talent(T, Q, how, kk, "use")] if usage else ([], []))]; ppg = lambda A: (A.pts / A.gP.clip(lower=1)).values
        if left == 0: d1, w1 = Q.y1.values[:, None], np.ones((n, 1))
        else:
            Z = lambda A, t: np.column_stack([A.prior.values, t, ppg(A)]); m1, e1 = ols(Z(T, a)[p1], y1[p1]); s1 = spread(m1(Z(T, a)[p1]), e1, .3); r1 = thin(e1 / s1(m1(Z(T, a)[p1]))); q1 = m1(Z(Q, b)); u = lambda A: ((A.gP < 7) & (A.gP + left >= 7)).values
            G = lambda A, t: np.column_stack([t, A.gP.values, A.on.values]); g1 = np.where(Q.gP.values >= 7, 1.0, 0.0); go = chance(G(T, a)[u(T)], p1[u(T)]) if u(T).any() and 0 < p1[u(T)].sum() < u(T).sum() else None
            if go is not None and u(Q).any(): g1[u(Q)] = go(G(Q, b)[u(Q)])
            d1 = np.column_stack([np.zeros(n), np.maximum(q1[:, None] + s1(q1)[:, None] * r1[None], .1)]); w1 = np.column_stack([1 - g1, np.repeat(g1[:, None] / len(r1), len(r1), 1)])
        c = (lambda A, v: np.column_stack([A, v, v > 0])) if carry else (lambda A, v: A); h1 = d1.shape[1]; X2 = c(X, y1); go2 = chance(X2, p2); m2, e2 = ols(X2[p2], y2[p2]); s2 = spread(m2(X2[p2]), e2); r2 = thin(e2 / s2(m2(X2[p2])))
        X3 = np.column_stack([X2, y2, p2]); go3 = chance(X3, p3); m3, e3 = ols(X3[p3], y3[p3]); s3 = spread(m3(X3[p3]), e3); r3 = np.sort(e3 / s3(m3(X3[p3])))
        Y2 = c(np.repeat(Y, h1, 0), d1.ravel()); q2 = m2(Y2); g2 = go2(Y2); h2 = len(r2) + 1; d2 = np.column_stack([np.zeros(n * h1), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], .1)]); w2 = np.column_stack([1 - g2, np.repeat(g2[:, None] / len(r2), len(r2), 1)]) * w1.ravel()[:, None]
        V = np.column_stack([np.repeat(Y2, h2, 0), d2.ravel(), d2.ravel() > 0]); g3, q3 = go3(V).reshape(-1, h2), m3(V).reshape(-1, h2); t3 = s3(q3); over = lambda need: np.where(need <= .1, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3)))
        one = d1.ravel()[:, None]; hi, lo = np.maximum(one, d2), np.minimum(one, d2); P = []
        for r in RUNGS: P.append((w2 * {"b2s": np.where(hi + lo >= 2 * r - 1e-9, 1.0, over(2 * r - hi - 1e-9)), "next": over(2 * r - d2 - 1e-9), "one": np.where(d2 >= r - 1e-9, 1.0, over(r - 1e-9))}[what]).sum(1).reshape(n, h1).sum(1))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def pooled(A, names, C=.3, label="b2s", rungs=RUNGS):
    """the live rookie model's shape: one L2 logistic over every team game at once, each input also times how far into the season it is; rookies with 2+ games. Returns {game: odds}, each class by a fit without it"""
    add = lambda k: A[k].assign(k=k, ppg=(A[k].pts / A[k].gP.clip(lower=1)), A=A[k].gP / A[k].tg.clip(lower=1), U=(2.2 * A[k].tgt + A[k].rec + .12 * A[k].ryd + .5 * A[k].rtd) / A[k].tg.clip(lower=1) if "tgt" in A[k] else 0.0)
    P = pd.concat([add(k).assign(i=range(len(A[k]))) for k in A]); P = P[P.gP >= 2]; out = {k: np.zeros((len(A[k]), len(rungs))) for k in A}
    def X(d): x, t = d[names].values.astype(float), (d.k.values / 17)[:, None]; return np.hstack([x, x * t, t, t * t])
    for c in sorted(P.yr.unique()):
        T, Q = P[P.yr != c], P[P.yr == c]; T = T.assign(prior=T.i.map(PRIOR[c])) if PRIOR else T; z = z_(X(T)); p = []
        for r in rungs: y = (T[label] >= r - 1e-9).astype(int).values; p.append(LogisticRegression(C=C, max_iter=4000).fit(z(X(T)), y).predict_proba(z(X(Q)))[:, 1] if y.sum() > 1 else np.full(len(Q), .001))
        p = np.minimum.accumulate(np.column_stack(p), 1)
        for k in A: m = (Q.k == k).values; out[k][Q.i.values[m]] = p[m]
    return out


PRIOR = {}      # grade.py fills this: {held-out class: every rookie's draft-day odds from a fit without that class or his own}


def boot(d, yr, a=.05, n=20000):
    """the range of a mean difference when whole classes are drawn again"""
    c = np.unique(yr); S = np.array([[d[yr == k].sum(), (yr == k).sum()] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (n, len(c))); z = S[i, 0].sum(1) / S[i, 1].sum(1); return np.quantile(z, a), np.quantile(z, 1 - a)


def chance(X, y, C=1.0): z = z_(X); m = LogisticRegression(C=C, max_iter=2000).fit(z(X), y); return lambda B: m.predict_proba(z(B))[:, 1]


def spread(m, e, least=1.5):
    """the size of a miss as a straight line in the projection, never under `least` points"""
    X = np.column_stack([np.ones(len(m)), m]); b = np.linalg.lstsq(X, np.abs(e) * 1.2533, rcond=None)[0]; return lambda v: np.maximum(b[0] + b[1] * v, least)


def average(*fs): return lambda T, Q: np.minimum.accumulate(sig(np.mean([lgt(f(T, Q)) for f in fs], 0)), 1)


FORMS = {
    "draft slot only": logit(cols("prior")),
    "rookie points a game only": logit(cols("ppg")),
    "slot + points a game": logit(cols("prior", "ppg")),
    "slot + points a game + share of games (the live shape)": logit(cols("prior", "ppg", "A")),
    "slot + pulled points, per game played": logit(cols("prior", "talent", how="played")),
    "slot + pulled points, per healthy game": logit(cols("prior", "talent", how="healthy")),
    "slot + pulled points, per team game": logit(cols("prior", "talent", how="team")),
    "  + share of games hurt": logit(cols("prior", "talent", "hurt", how="healthy")),
    "arithmetic, per game played": arithmetic("played"),
    "arithmetic, per healthy game": arithmetic("healthy"),
    "arithmetic, per team game": arithmetic("team"),
    "average of the healthy-game logistic and arithmetic": average(logit(cols("prior", "talent", how="healthy")), arithmetic("healthy")),
    "arithmetic, healthy, no pull (k = 0.01)": arithmetic("healthy", k=.01),
    "arithmetic, healthy, twice the pull (k = 4.5)": arithmetic("healthy", k=4.5),
    "arithmetic, healthy, + share of games hurt": arithmetic("healthy", extra=("gH",)),
    "arithmetic, healthy, + share of games benched": arithmetic("healthy", extra=("gB",)),
    "arithmetic, healthy, touchdowns half counted": arithmetic("healthy", points="smooth"),
}
