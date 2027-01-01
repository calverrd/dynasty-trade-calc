"""J160. Pocket, Scramble, Konami: safer floor, higher upside, or neither. PLAN.md has the questions and the rules, filed first.
  python lab.py --power PART      made-up careers (none, both, floor, upside; early: only a top-32 pick's running counts; lines: 5 points for 25%+ and nothing else) or weeks; no result read: how often each answer comes out -> out/power_PART.txt
  python lab.py --dry        the whole printout on made-up best seasons and weeks dealt out at random; saves nothing
  python lab.py              the real run, once -> out/lab.txt, out/lab.json; stops if they are there or if the plan or this file isn't committed
Part A's odds are Prospects 2.0's own code (prospects_v3/live_on_b2s.py `frame`, `odds`). RAW = ~/dec22_raw (stats_*.csv, games.csv, players.csv)."""
import json, os, subprocess, sys, warnings
import numpy as np, pandas as pd
from scipy import sparse; from scipy.optimize import linprog
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.abspath(os.path.join(HERE, "..")); sys.path[:0] = [os.path.join(BT, "prospects_v3"), BT]; ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; import live_on_b2s as L      # it takes a folder from argv
from stamp import stamp
RAW = os.path.expanduser(os.environ.get("RAW_DIR", "~/dec22_raw"))
FIRST, LAST, FORWARD, SEEN = 2011, 2023, 2016, 2025      # SEEN: the last season read anywhere here
MARKS = [10, 12, 14, 16, 18, 20, 22, 24, 26]; FLOOR, HEAD, TOP = 16, 20, 24      # the tab's second, hit and top marks (model-facts.js)
GAMES = 7      # a season that counts, Prospects 2.0's own rule for a quarterback
GOOD = 18      # the middle between the tab's starter (16) and hit (20) marks
OTHERS = 7     # other starts he needs for an average: GAMES
LEAST = 5      # an average this low makes "share of his points" meaningless; the code prints how many starts it drops
RIDGE = 1 / 2.5 ** 2      # a slope's own prior: 2.5 on inputs scaled to sd 1, wide enough to leave the data alone and keep a redraw with three hits finite
LOOKS = ("early",)      # A3's one look. `cap` and `start`, the bends at the tag's lines, were dropped before the run: with a 5-point step planted at 25% they passed 0 and 1 of 20 times (out/power_lines.txt)
DRAWS, DRAWS_B = 20000, 2000; KONAMI, SCRAMBLE = .25, .12      # N56
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def tag(s): return np.where(s >= KONAMI, "Konami", np.where(s >= SCRAMBLE, "Scramble", "Pocket"))
def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def logit(Z, y, w, b=None, lam=RIDGE, n=25):
    """weighted logistic; Z has a column of ones first, the rest scaled; the ridge leaves the ones alone"""
    b = np.zeros(Z.shape[1]) if b is None else b.copy(); R = lam * np.eye(Z.shape[1]); R[0, 0] = 1e-6; cost = lambda b: float((w * (np.logaddexp(0, Z @ b) - y * (Z @ b))).sum() + b @ R @ b / 2); c = cost(b)
    for _ in range(n):
        p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); d = np.linalg.solve((Z * (w * p * (1 - p))[:, None]).T @ Z + R, Z.T @ (w * (y - p)) - R @ b); f = 1.
        while (new := cost(b + f * d)) > c + 1e-9 and f > 1e-4: f /= 2      # a full step can overshoot and never come back
        b, c = b + f * d, new
        if np.abs(f * d).max() < 1e-6: return b
    raise RuntimeError("the logistic didn't settle")


def ols(Z, y, w): return np.linalg.solve((Z * w[:, None]).T @ Z + 1e-9 * np.eye(Z.shape[1]), Z.T @ (w * y))
def one(*c): return np.column_stack([np.ones(len(c[0])), *c])
def span(q, a=90): return [float(np.percentile(q, (100 - a) / 2)), float(np.percentile(q, 100 - (100 - a) / 2))]
def word(q): return "shown" if span(q, 99)[0] > 0 or span(q, 99)[1] < 0 else "a lean" if span(q)[0] > 0 or span(q)[1] < 0 else "can't tell"
def line(t, v, q, k=1., unit=""): return f"  {t:66s} {k * v:+7.2f}{unit} [90% {k * span(q)[0]:+.2f}, {k * span(q)[1]:+.2f}; 99% {k * span(q, 99)[0]:+.2f}, {k * span(q, 99)[1]:+.2f}] {word(q)}"
def classes(yr, g, draws):
    """whole draft classes redrawn: a weight for each row"""
    C = np.unique(yr); W = g.multinomial(len(C), np.ones(len(C)) / len(C), draws); return W[:, np.searchsorted(C, yr)].astype(float)


def men(D):
    A = D[D.yr.between(FIRST, LAST)].reset_index(drop=True); X = np.stack(A.X.values).astype(float); assert np.isfinite(X).all(), "a share is blank"; return A, X[:, 0], X[:, 1], A.best_two.values.astype(float), A.yr.values


def upside(lp, sh, y, yr, draws, g):
    """A1: the share's slope at TOP less at FLOOR, per 10 points of share"""
    Z = one((lp - lp.mean()) / lp.std(), (sh - sh.mean()) / sh.std()); k = .1 / sh.std(); f = lambda w, t, b=None: logit(Z, (y >= t - 1e-9) * 1., w, b); w1 = np.ones(len(y)); b0 = {t: f(w1, t) for t in (FLOOR, HEAD, TOP)}
    W = classes(yr, g, draws); q = {t: np.array([f(w, t, b0[t])[2] for w in W]) * k for t in b0}; return {t: b[2] * k for t, b in b0.items()}, q


def quantile(Z, y, w, t):
    """weighted quantile regression, solved exactly as a linear program"""
    i = w > 0; Z, y, w = Z[i], y[i], w[i]; n, k = Z.shape; r = linprog(np.r_[np.zeros(2 * k), t * w, (1 - t) * w], A_eq=sparse.hstack([sparse.csr_matrix(Z), sparse.csr_matrix(-Z), sparse.eye(n), -sparse.eye(n)], "csr"), b_eq=y, bounds=(0, None), method="highs"); assert r.status == 0, r.message; return r.x[:k] - r.x[k:2 * k]


def ends(lp, sh, y, yr, draws, g):
    """A2: the 20th and 80th percentile of a season that counts, per 10 points of share; and the chance of one"""
    m = y > 0; Z = one(lp - lp.mean(), 10 * (sh - sh.mean())); W = classes(yr, g, draws); v = {t: quantile(Z[m], y[m], np.ones(m.sum()), t)[2] for t in (.2, .8)}; q = {t: np.array([quantile(Z[m], y[m], w[m], t)[2] for w in W]) for t in v}
    Zp = one((lp - lp.mean()) / lp.std(), (sh - sh.mean()) / sh.std()); k = .1 / sh.std(); p0 = logit(Zp, m * 1., np.ones(len(y))); return v, q, p0[2] * k, np.array([logit(Zp, m * 1., w, p0)[2] for w in W]) * k, int(m.sum())


def forms(lp, sh): return dict(today=one(lp, sh)[:, 1:], early=one(lp, sh, (lp - 4) * sh)[:, 1:], cap=one(lp, sh, np.maximum(sh - KONAMI, 0))[:, 1:], start=one(lp, sh, np.maximum(sh - SCRAMBLE, 0))[:, 1:], pick=lp[:, None])
# cap and start add the bend at the tag's line beside the share, so "nothing more counted above 25%" is one of the shapes they can take; 4 = about the middle quarterback's log pick, which only moves the other slopes


def graded(A, X, marks=MARKS):
    """the tab's own fit on these inputs: each class held out, and forward from FORWARD on"""
    T = A.assign(X=list(X)); yr = T.yr.values; P, F = np.full((len(T), len(marks)), np.nan), np.full((len(T), len(marks)), np.nan)
    for c in np.unique(yr):
        i = yr == c; P[i] = L.odds("QB", T[~i], T[i], "two", marks)
        if c >= FORWARD: F[i] = L.odds("QB", T[yr < c], T[i], "two", marks)
    return P, F


def better(A, lp, sh, y, yr, g, draws=DRAWS, only=None):
    """A3: each form less today, over the nine marks; the range is 90% over as many looks as there are forms"""
    V = forms(lp, sh); Y = np.stack([(y >= k - 1e-9) * 1. for k in MARKS], 1); only = only or LOOKS; S = {k: graded(A, V[k]) for k in ("today", *only)}; e = 5 / len(only); C = np.unique(yr); n = np.array([(yr == c).sum() for c in C]); W = g.multinomial(len(C), np.ones(len(C)) / len(C), draws); R = {}
    for k in S:
        if k == "today": continue
        d = (loss(Y, S[k][0]) - loss(Y, S["today"][0])).mean(1); f = yr >= FORWARD; fw = float((loss(Y, S[k][1]) - loss(Y, S["today"][1]))[f].mean()); s = np.array([d[yr == c].sum() for c in C]); q = (W @ s) / (W @ n)
        R[k] = dict(diff=float(d.mean()), lo=float(np.percentile(q, e)), hi=float(np.percentile(q, 100 - e)), classes=int((s < 0).sum()), of=len(C), forward=fw); R[k]["passes"] = bool(R[k]["hi"] < 0 and R[k]["classes"] >= 9 and fw < 0)
    return R, S, Y


def weeks_read():
    """every quarterback start, FIRST to SEEN: his points, his points from running, his runs"""
    G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[G.season.between(FIRST, SEEN) & (G.game_type == "REG")]; S = pd.concat([G[["season", "week", f"{s}_qb_id"]].set_axis(["season", "week", "id"], axis=1) for s in ("home", "away")]).dropna(subset=["id"])
    K = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "passing_tds", "carries", "rushing_yards", "rushing_tds"]) for y in range(FIRST, SEEN + 1)]); K = K[K.season_type == "REG"].fillna(0)
    K["pts"], K["run"] = K.fantasy_points_ppr + 2 * K.passing_tds, .1 * K.rushing_yards + 6 * K.rushing_tds; K = K.groupby(["player_id", "season", "week"], as_index=False)[["pts", "run", "carries"]].sum(); S = S.merge(K, left_on=["id", "season", "week"], right_on=["player_id", "season", "week"], how="left")
    say(f"  starts on the schedule {len(S)}; {int(S.pts.isna().sum())} without a stat line (counted as 0)"); S[["pts", "run", "carries"]] = S[["pts", "run", "carries"]].fillna(0); return S[["id", "season", "week", "pts", "run", "carries"]], K


def others(S):
    """his other starts of that season: their average, his runs a start, and (to describe him only) the share of his points that came from running"""
    g = S.groupby(["id", "season"]); n = g.pts.transform("size") - 1; S = S.assign(n=n)[n >= OTHERS]; h = S.groupby(["id", "season"])
    for c, o in (("pts", "avg"), ("run", "rpg"), ("carries", "runs")): S[o] = (h[c].transform("sum") - S[c]) / S.n
    k = S.avg > LEAST; S = S[k].copy(); S["rs"] = (S.rpg / S.avg).clip(0, 1); return S.reset_index(drop=True), int((~k).sum())


def week_by_week(S, who, col, g, draws=DRAWS_B):
    """Part B on any measure of running `col` (runs a start, or tags as columns of 0 and 1): the chance of a bad and a big week, a runner less a passer, at the same EXPECTED points. Expected points: a straight fit of that day's points on his
    average, its square and the same measure, so a kind of man who scores over his average isn't called "safer" for it. Both steps are done again on every redraw"""
    a = (S.avg - S.groupby("season").avg.transform("mean")).values; sd = a.std(); Q = {t: S.groupby("season").pts.transform(lambda x: x.quantile(t)).values for t in (.1, .25, .75, .9)}; p = (S.pts - S.groupby("season").pts.transform("mean")).values
    X = np.column_stack([np.asarray(S[c], float) for c in col]); lo, hi = ([np.percentile(X[:, 0], 10)], [np.percentile(X[:, 0], 90)]) if len(col) == 1 else (np.zeros(len(col)), np.eye(len(col))); M = one(a / sd, (a / sd) ** 2, X); w1 = np.ones(len(S)); cx = X.mean(0)
    Y = {"bad week (bottom quarter)": S.pts.values <= Q[.25], "very bad (bottom tenth)": S.pts.values <= Q[.1], "big week (top quarter)": S.pts.values >= Q[.75], "very big (top tenth)": S.pts.values >= Q[.9]}; ids, at = np.unique(S[who], return_inverse=True); W = np.vstack([np.ones(len(ids)), g.multinomial(len(ids), np.ones(len(ids)) / len(ids), draws)])[:, at].astype(float)
    ends_ = [(None, hi)] if len(col) == 1 else [(c, h) for c, h in zip(col, hi)]; z = lambda v: np.r_[1, 0, 0, np.asarray(v) - cx]; T = {(k, c): [] for k in (*Y, "size of a usual miss, points", "points that day, same average") for c, _ in ends_}; warm = {}
    for w in W:      # the first is the data as it is
        m = ols(M, p, w); mu = M @ m; Z = one(mu / 3, (mu / 3) ** 2, X - cx)      # 3: about the spread of expected points among starters; it only scales the column
        for k, y in Y.items():
            b = warm[k] = logit(Z, y * 1., w, warm.get(k)); u = 1 / (1 + np.exp(-z(lo) @ b))
            for c, h in ends_: T[(k, c)].append((u, 1 / (1 + np.exp(-z(h) @ b))))
        b = ols(Z, np.abs(p - mu), w)
        for c, h in ends_: T[("size of a usual miss, points", c)].append((z(lo) @ b, z(h) @ b)); T[("points that day, same average", c)].append((m[3:] @ np.asarray(lo), m[3:] @ np.asarray(h)))
    R = {k: (v[0][0], v[0][1], np.array([h - l for l, h in v[1:]])) for k, v in T.items()}; return R, (lo, hi), {t: (float(np.min(v)), float(np.median(v)), float(np.max(v))) for t, v in Q.items()}


def show_weeks(R):
    for (k, c), (a, b, q) in R.items():
        m = 1 if "points" in k else 100; u = " pts" if m == 1 else " in 100"; say(f"  {(c + ': ') if c else ''}{k:48s} passer {m * a:5.1f}, runner {m * b:5.1f}{u}: {m * (b - a):+5.1f} [90% {m * span(q)[0]:+.1f}, {m * span(q)[1]:+.1f}; 99% {m * span(q, 99)[0]:+.1f}, {m * span(q, 99)[1]:+.1f}] {word(q)}")


def seasons(K):
    """points, runs and the share of points from running a game, seasons that count"""
    k = K.groupby(["player_id", "season"]).agg(g=("week", "nunique"), p=("pts", "sum"), r=("run", "sum"), c=("carries", "sum")).reset_index(); k = k[k.g >= GAMES]; k["ppg"], k["runs"] = k.p / k.g, k.c / k.g; k["rs"] = (k.r / k.p.where(k.p > 0)).clip(0, 1).fillna(0); return k[["player_id", "season", "ppg", "runs", "rs"]]


def speed(A, lp, sh, k, g, draws):
    """C1: points in Years 1 to 5 on pick and share; does the share's slope change with the year"""
    at = {(i, s): p for i, s, p in zip(k.player_id, k.season, k.ppg)}; rows = [(j, n, at.get((A.gsis[j], A.yr[j] + n - 1), 0.)) for j in range(len(A)) for n in range(1, 6) if A.yr[j] + n - 1 <= SEEN]; j, n, y = map(np.array, zip(*rows)); yr = A.yr.values[j]
    Z = np.column_stack([*[(n == c) * 1. for c in range(1, 6)], *[(n == c) * lp[j] for c in range(1, 6)], *[(n == c) * 10 * sh[j] for c in range(1, 6)]]); T = np.column_stack([Z[:, :10], 10 * sh[j], (n - 3) * 10 * sh[j]]); W = classes(yr, g, draws); w1 = np.ones(len(y)); each = ols(Z, y, w1)[10:]; E = np.array([ols(Z, y, w)[10:] for w in W]); t = np.array([ols(T, y, w)[11] for w in W]); return each, E, ols(T, y, w1)[11], t, y, n, j


def staying(k, born, g, draws, ahead=1):
    """C2: seasons of GOOD+ points a game by men who have started at quarterback: what the next one brings"""
    at = {(i, s): p for i, s, p in zip(k.player_id, k.season, k.ppg)}; B = k[(k.ppg >= GOOD) & (k.season + ahead <= SEEN)].copy(); B["age"] = [(pd.Timestamp(s, 9, 1) - born[i]).days / 365.25 if i in born else np.nan for i, s in zip(B.player_id, B.season)]; B = B.dropna(subset=["age"]); nx = np.array([at.get((i, s + ahead), 0.) for i, s in zip(B.player_id, B.season)])
    Z = one(B.ppg - B.ppg.mean(), B.age - B.age.mean(), (B.runs - B.runs.mean()) / 5); S = Z.copy(); sc = Z.std(0); sc[0] = 1; S = Z / sc; ids, w_ = np.unique(B.player_id, return_inverse=True); W = g.multinomial(len(ids), np.ones(len(ids)) / len(ids), draws)[:, w_].astype(float); w1 = np.ones(len(B)); pl = nx > 0
    a = logit(S, (nx >= GOOD) * 1., w1); q = np.array([logit(S, (nx >= GOOD) * 1., w, a)[3] for w in W]) / sc[3]; b = ols(Z[pl], nx[pl], w1[pl])[3]; qb = np.array([ols(Z[pl], nx[pl], w[pl])[3] for w in W]); return dict(n=len(B), men=len(ids), again=float((nx >= GOOD).mean()), a=a[3] / sc[3], q=q, b=b, qb=qb, played=int(pl.sum())), B.assign(nx=nx)


# ---------- made-up results ----------
def dealt(lp, sh, kind, g, size=20.):
    """a made-up best season: whether he plays goes by his pick; if he does, points by pick and a normal swing. size: points per 100 points of share, so a 30% man over a 7% man is 4.6 points where it counts"""
    z = g.normal(0, 1, len(lp)); play = g.random(len(lp)) < 1 / (1 + np.exp(-(3.4 - .95 * lp))); s = size * (sh - sh.mean()); up, dn = np.clip(z, 0, None) / .8, np.clip(-z, 0, None) / .8      # .8: a half normal's mean, so each kind has the same average lift in its half
    return np.where(play, np.clip(20.5 - 1.1 * lp + 4 * z + s * dict(none=0, both=1, upside=up, floor=dn, early=0, lines=0)[kind] + (kind == "early") * 45 * (sh - sh.mean()) * (lp < 3.5) + (kind == "lines") * 5. * (sh >= KONAMI), 1, 32), 0.)


def dealt_weeks(kind, g, size=.15):
    """210 made-up quarterbacks, one to ten seasons each; a runner's (share .35) usual swing differs from a passer's (.05) by `size`, on the low side, the high side, or not at all"""
    R = []
    for i in range(210):
        rs = float(np.clip(g.beta(1.3, 6), 0, .6)); lev = g.normal(16 + 6 * rs, 2.5)
        for s in range(int(g.choice([1, 1, 2, 3, 5, 8, 10]))):
            n = int(g.choice([9, 12, 15, 16, 17])); m = lev + g.normal(0, 1.5); z = g.normal(0, 1, n); f = 1 - size * (rs - .05) / .30 * (1 if kind == "floor" else 0); u = 1 + size * (rs - .05) / .30 * (1 if kind == "upside" else 0); p = m + 7.5 * np.where(z < 0, z * f, z * u); R += [(i, 2011 + (i + s) % 15, w, x, max(0., rs * m + g.normal(0, 2)), max(0., 1 + 20 * rs + g.normal(0, 2))) for w, x in enumerate(p)]
    return pd.DataFrame(R, columns=["id", "season", "week", "pts", "run", "carries"])


def power(part):
    """part: one kind of made-up career, or "weeks"; run side by side, a minute each -> out/power_PART.txt"""
    say(stamp(__file__)); D, _ = L.frame("QB"); A, lp, sh, _, yr = men(D); g = np.random.default_rng(160); n, dr = 60, 300; part == "weeks" or say(f"Made-up careers on the real picks and shares of {len(A)} quarterbacks, {n} sets a kind, {dr} redraws of classes each. In 100 sets, how often (90% range leaves 0 out / 99%):")
    for kind in ("none", "both", "floor", "upside", "early", "lines"):
        if kind != part: continue
        c = dict(more_up=[0, 0], more_floor=[0, 0], low=[0, 0], high=[0, 0]); ps = dict(early=0, cap=0, start=0); hits = []
        for t in range(n):
            y = dealt(lp, sh, kind, g); hits.append([(y >= k).sum() for k in (FLOOR, HEAD, TOP)]); v, q = upside(lp, sh, y, yr, dr, g); d = q[TOP] - q[FLOOR]; e, qe, *_ = ends(lp, sh, y, yr, dr, g)
            for j, a in enumerate((90, 99)): c["more_up"][j] += span(d, a)[0] > 0; c["more_floor"][j] += span(d, a)[1] < 0; c["low"][j] += span(qe[.2], a)[0] > 0; c["high"][j] += span(qe[.8], a)[0] > 0
            if t < 20:
                r, _, _ = better(A.assign(best_two=y), lp, sh, y, yr, g, 2000, ("early", "cap", "start"))
                for k in ps: ps[k] += r[k]["passes"]
        say(f"  {kind:7s} ({'/'.join(str(int(x)) for x in np.mean(hits, 0))} men at 16/20/24+): A1 upside more {100 * c['more_up'][0] / n:3.0f} / {100 * c['more_up'][1] / n:3.0f}, floor more {100 * c['more_floor'][0] / n:3.0f} / {100 * c['more_floor'][1] / n:3.0f} | A2 low end up {100 * c['low'][0] / n:3.0f} / {100 * c['low'][1] / n:3.0f}, high end up {100 * c['high'][0] / n:3.0f} / {100 * c['high'][1] / n:3.0f} | A3 passes (of 20) " + ", ".join(f"{k} {v}" for k, v in ps.items()))
    if part == "look":      # A3 as it is run: the one look
        for kind in ("none", "both", "early"): c = [(lambda y: better(A.assign(best_two=y), lp, sh, y, yr, g, 2000)[0]["early"])(dealt(lp, sh, kind, g)) for _ in range(40)]; say(f"  {kind:6s} A3 `early` passes {sum(x['passes'] for x in c)} of 40; middle change {np.median([x['diff'] for x in c]):+.4f}")
    if part == "weeks": say("Made-up weeks, 25 sets a kind, 200 redraws of quarterbacks each: a runner's bad weeks 15% smaller, or his big ones 15% bigger")
    for kind in ("none", "floor", "upside") if part == "weeks" else ():
        c = np.zeros((2, 2)); sz = []
        for t in range(25):
            S, _ = others(dealt_weeks(kind, g)); r, _, _ = week_by_week(S, "id", ["runs"], g, 200); b, u = r[("bad week (bottom quarter)", None)], r[("big week (top quarter)", None)]; sz.append([b[1] - b[0], u[1] - u[0], len(S)])
            for j, a in enumerate((90, 99)): c[0, j] += span(b[2], a)[1] < 0; c[1, j] += span(u[2], a)[0] > 0
        m = np.mean(sz, 0); say(f"  {kind:7s} {int(m[2])} starts: bad weeks {100 * m[0]:+.1f} in 100, found {4 * c[0, 0]:3.0f} / {4 * c[0, 1]:3.0f}; big weeks {100 * m[1]:+.1f} in 100, found {4 * c[1, 0]:3.0f} / {4 * c[1, 1]:3.0f}")
    os.makedirs(f"{HERE}/out", exist_ok=True); open(f"{HERE}/out/power_{part}.txt", "w").write("\n".join(out_) + "\n")


def main():
    if ARGS[:1] == ["--power"]: return power(ARGS[1])
    dry = ARGS == ["--dry"]; assert dry or not ARGS, ARGS
    for f in () if dry else ("lab.py", "PLAN.md"):
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    say(stamp(__file__)); g = np.random.default_rng(160); D, _ = L.frame("QB"); assert not D.best_two[D.yr > LAST].notna().any(), "a held-back class has a result"; A, lp, sh, y, yr = men(D); t = tag(sh); J = {}
    draws_b = 300 if dry else DRAWS_B
    if dry: y = dealt(lp, sh, "both", g); A["best_two"] = y; say("DRY RUN: made-up best seasons, and the weeks' points dealt out at random. Nothing below is a result")
    say(f"\nPART A. {len(A)} quarterbacks drafted {FIRST}-{LAST}; best season of Years 1-3, {GAMES}+ games, 6-point passing touchdowns. {'; '.join(f'{k} {int((t == k).sum())}' for k in ('Konami', 'Scramble', 'Pocket'))}")
    P0, _ = graded(A, forms(lp, sh)["pick"], [FLOOR, HEAD, TOP]); P1, _ = graded(A, forms(lp, sh)["today"], [FLOOR, HEAD, TOP]); W = classes(yr, g, 5000)
    for k in ("Konami", "Scramble", "Pocket"):
        m = t == k; s = f"  {k:9s} {int(m.sum()):3d} men, middle pick {np.median(A.pick[m]):3.0f}"
        for j, M in enumerate((FLOOR, HEAD, TOP)): h = (y >= M - 1e-9) * 1.; q = ((W * m) @ (h - P0[:, j])) / np.maximum((W * m).sum(1), 1); s += f" | {M}+: {int(h[m].sum()):2d}, his pick alone said {P0[m, j].sum():4.1f} ({100 * (h - P0[:, j])[m].mean():+3.0f} in 100 [90% {100 * span(q)[0]:+.0f}, {100 * span(q)[1]:+.0f}])"
        say(s)
    for j, M in enumerate((FLOOR, HEAD, TOP)): h = (y >= M - 1e-9) * 1.; d = loss(h, P1[:, j]) - loss(h, P0[:, j]); q = (W @ d) / W.sum(1); say(f"  held-out error at {M}+: pick alone {loss(h, P0[:, j]).mean():.4f}, with his running {loss(h, P1[:, j]).mean():.4f}: {d.mean():+.4f} [90% {span(q)[0]:+.4f}, {span(q)[1]:+.4f}]")
    v, q = upside(lp, sh, y, yr, 5000, g); say("A1. What 10 more points of share add, on the log-odds scale, his pick held:")
    for M in (FLOOR, HEAD, TOP): say(line(f"at {M}+", v[M], q[M]))
    d = q[TOP] - q[FLOOR]; say(line("upside less floor (24+ less 16+)", v[TOP] - v[FLOOR], d)); J["A1"] = [v[TOP] - v[FLOOR], *span(d), *span(d, 99)]
    e, qe, p, qp, n = ends(lp, sh, y, yr, 2000, g); say(f"A2. The {n} who had a season that counts: points a game per 10 more points of share, his pick held"); say(line("the low end (20th percentile)", e[.2], qe[.2])); say(line("the high end (80th percentile)", e[.8], qe[.8])); say(line("high end less low end", e[.8] - e[.2], qe[.8] - qe[.2])); say(line("his chance to have such a season (log-odds)", p, qp)); J["A2"] = {str(k): [e[k], *span(qe[k]), *span(qe[k], 99)] for k in e}
    R, _, _ = better(A, lp, sh, y, yr, g); J["A3"] = R; say("A3. A better use of it? Held-out log loss over nine marks, form less today (below 0 is better; one look, 90% range)")
    for k, r in R.items(): say(f"  {k:6s} {r['diff']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['classes']} of {r['of']} classes, forward {r['forward']:+.4f} -> {'PASSES' if r['passes'] else 'no'}")
    fifth = pd.qcut(sh, 5, labels=False, duplicates="drop"); say("  by fifths of the share, for the eye only (hits against what his pick alone said): " + "; ".join(f"{100 * sh[fifth == f].min():.0f}-{100 * sh[fifth == f].max():.0f}%: 16+ {int((y[fifth == f] >= 16).sum())} v {P0[fifth == f, 0].sum():.1f}, 20+ {int((y[fifth == f] >= 20).sum())} v {P0[fifth == f, 1].sum():.1f}, 24+ {int((y[fifth == f] >= 24).sum())} v {P0[fifth == f, 2].sum():.1f}" for f in range(5)))
    say(f"\nPART B. Quarterback starts, regular seasons {FIRST}-{SEEN}"); S0, K = weeks_read()
    if dry: i = np.where(K.player_id.isin(S0.id))[0]; j = [K.columns.get_loc(c) for c in ("pts", "run", "carries")]; K.iloc[i, j] = K.iloc[g.permutation(i), j].values; S0[["pts", "run", "carries"]] = S0[["pts", "run", "carries"]].values[g.permutation(len(S0))]
    S, low = others(S0); R, (lo, hi), Q = week_by_week(S, "id", ["runs"], g, draws_b)
    say(f"  {len(S)} starts by {S.id.nunique()} quarterbacks with {OTHERS}+ other starts that season ({low} left out: an average under {LEAST}). A bad week is {Q[.25][1]:.1f} points or fewer, a big one {Q[.75][1]:.1f}+ (the middle season's lines; {Q[.25][0]:.1f} to {Q[.25][2]:.1f}, {Q[.75][0]:.1f} to {Q[.75][2]:.1f}); the tenths {Q[.1][1]:.1f} and {Q[.9][1]:.1f}")
    say(f"  A passer runs {lo[0]:.1f} times a start (about {100 * S.rs[S.runs <= lo[0]].mean():.0f}% of his points), a runner {hi[0]:.1f} ({100 * S.rs[S.runs >= hi[0]].mean():.0f}%). Both expected to score the season's average for starters:"); show_weeks(R); J["B"] = {k[0]: [float(a), float(b), *span(q), *span(q, 99)] for k, (a, b, q) in R.items()}
    at = dict(zip(A.gsis, t)); S2 = S[S.id.isin(at)].reset_index(drop=True); S2["Konami"], S2["Scramble"] = (S2.id.map(at) == "Konami") * 1., (S2.id.map(at) == "Scramble") * 1.; r = S2.groupby(S2.id.map(at)).rs.mean(); say(f"  By his college tag: {len(S2)} starts by {S2.id.nunique()} men drafted {FIRST}-{LAST}, each tag against Pocket at the same expected points. Points from running: " + ", ".join(f"{k} {100 * r[k]:.0f}%" for k in ("Konami", "Scramble", "Pocket"))); R, _, _ = week_by_week(S2, "id", ["Konami", "Scramble"], g, draws_b); show_weeks(R); J["B_tag"] = {f"{k[1]} {k[0]}": [float(a), float(b), *span(q), *span(q, 99)] for k, (a, b, q) in R.items()}
    k = seasons(K); at3 = {(i, s): p for i, s, p in zip(k.player_id, k.season, k.ppg)}; mine = np.array([max([at3.get((i, c + n), 0.) for n in range(3)]) for i, c in zip(A.gsis, A.yr)]); say(f"\nPART C. Seasons with {GAMES}+ games. Check: best of Years 1-3 from these files against the tab's own: {int((np.abs(mine - y) > .05).sum())} of {len(A)} differ by more than 0.05")
    each, E, tr, qt, yy, nn, jj = speed(A, lp, sh, k, g, 5000); say("C1. Points a game (0 without a season that counts) per 10 more points of share, his pick held")
    for c in range(5): say(line(f"Year {c + 1} ({int((nn == c + 1).sum())} men)", each[c], E[:, c]))
    say(line("change in that with each year", tr, qt)); J["C1"] = [float(tr), *span(qt), *span(qt, 99)]
    for c in range(1, 6): i = nn == c; say(f"    Year {c}, share of men at 20+ / 16+: " + "; ".join(f"{x} {int((yy[i & (t[jj] == x)] >= 20).sum())}/{int((yy[i & (t[jj] == x)] >= 16).sum())} of {int((i & (t[jj] == x)).sum())}" for x in ("Konami", "Scramble", "Pocket")))
    pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False); born = {i: pd.Timestamp(b) for i, b in zip(pl.gsis_id, pl.birth_date) if isinstance(b, str)}; J["C2"] = {}
    for a in (1, 2):
        r, B = staying(k[k.player_id.isin(S0.id)], born, g, 5000, a); say(f"C2. {r['n']} seasons of {GOOD}+ points a game by {r['men']} quarterbacks, {a} season{'s' if a > 1 else ''} on: at {GOOD}+ again {100 * r['again']:.0f} in 100. Per 5 more runs a game, his points and age held:"); say(line(f"at {GOOD}+ again (log-odds)", r["a"], r["q"])); say(line(f"points a game, the {r['played']} who had a season that counts", r["b"], r["qb"])); J["C2"][str(a)] = [float(r["a"]), *span(r["q"]), *span(r["q"], 99)]
        z = np.where(B.runs >= 5, "5+ runs a game", "fewer"); say("    " + "; ".join(f"{x}: {int((z == x).sum())} seasons, middle age {B.age[z == x].median():.0f}, {B.ppg[z == x].mean():.1f} points, at {GOOD}+ again {100 * (B.nx[z == x] >= GOOD).mean():.0f} in 100" for x in ("5+ runs a game", "fewer")))
    if dry: return
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(J, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
