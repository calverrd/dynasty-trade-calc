"""Second-, third- and fourth-year players: the chance his best two of Years 2-4, averaged, reach each mark (QB: his best one), after every game from the end of the rookie year on (PLAN.md, J88).

    python3 lab.py --selftest                 # made-up careers, a leak test and broken inputs; reads nothing real but the marks
    python3 lab.py --count ROWS.csv           # who is in it, and how many moments; no odds, no results against odds
    python3 lab.py --run ROWS.csv RAW         # the one run: lab.txt, lab.json. RAW: nfl_week_<year>.csv and games.csv, for the update that is live today
    python3 lab.py --jan ROWS.csv RAW         # January, once: the class of 2023 by fits on 2011-2022
    python3 lab.py --run|--jan ROWS.csv RAW --dry DIR      # the same road with every game of Years 2-4 dealt to another man of his class and position first: shows that it runs, says nothing; its files go to DIR (with --jan: 2022 stands in for 2023)

Two forms, their odds averaged, one stretch at the end so that what it says is what happens (the way the odds at the end of the rookie year are made: ../rookies_v2/ahead.py):
  direct  one logistic fit a mark, a year of his career at a time: draft-day odds, his level, how far into the season it is, the share he has played, the seasons he has finished.
  chain   worked out from the definition: how this season ends is a spread of outcomes, so is every season after it, and the odds are the share of the paths that get there.
His level is his points a game, pulled toward what was expected of him: from his draft-day odds as a rookie, from those and his last level after that. How hard to pull is learned (`levels`).
What is settled is settled: a mark he has reached is 100, one he can no longer reach is 0. Nothing else is ever 0 or 100.
"""
import json, os, sys, tempfile, warnings; [os.environ.setdefault(k, "1") for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")]; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(HERE, "..", "rookies_v2"); sys.path.insert(0, V2); warnings.filterwarnings("ignore")
import forms as F
from sklearn.linear_model import LogisticRegression
POS = tuple(F.SPEC); LAST = 2022; MOMENTS = (4, 8, 12); GRID = 40; STRENGTH = 1.0; LEAST = .5      # NUMBERS.md N294: outcomes a spread is cut into; the pull on the logistic fits (N249's); the smallest spread between players (N249's)
DRY = ARG[ARG.index("--dry") + 1] if "--dry" in ARG else None


# ---- the data
class Data:
    """men in order (yr, pick); n, g, pts, var, res: man x Years 1-4: games that count toward his level, games with a stat line, points, spread from game to game, the season's points a game by the season rule (0: too few games)"""
    def __init__(d, B, pos):
        S = F.SPEC[pos]; d.pos, d.S = pos, S; B = B[B.pos == pos].sort_values(["yr", "pick", "s", "k"]); d.men = B[["yr", "pick"]].drop_duplicates().reset_index(drop=True); d.yr = d.men.yr.values; N = len(d.men); at = {k: i for i, k in enumerate(d.men.itertuples(index=False, name=None))}
        d.n, d.g, d.pts, d.res, d.played = (np.zeros((N, 4)) for _ in range(5)); d.var = np.full((N, 4), np.nan); rows = []
        for (y, p, s), b in B.groupby(["yr", "pick", "s"], sort=False):
            i, j = at[(y, p)], s - 1; box, row, pt = b.box.values, b.row.values, b.pts.values; cnt = np.isin(box, ["P"] if S["how"] == "played" else ["P", "S", "B"]); total = 17 if S["kind"] == "one" and y + j >= 2021 else 16; P = box == "P"
            d.n[i, j], d.g[i, j], d.pts[i, j], d.played[i, j] = cnt.sum(), row.sum(), pt.sum(), min(P.sum() / total, 1); d.res[i, j] = pt.sum() / row.sum() if row.sum() >= S["gate"] else 0.0
            if cnt.sum() >= 4: d.var[i, j] = pt[cnt].var(ddof=1)
            if s > 1:
                for k in range(0, min(total, len(b) + 1)):      # k = total isn't here: that is the next year's game 0
                    rows.append((i, y, s, k, total - k, cnt[:k].sum(), row[:k].sum(), pt[:k].sum(), P[:k].sum() / total, float(k and box[k - 1] in "PS")))
        d.T = pd.DataFrame(rows, columns=["i", "yr", "s", "k", "left", "n", "g", "pts", "on", "lastp"]); T = d.T; i, s = T.i.values, T.s.values; a = np.where(s >= 3, d.res[i, 1], 0.0); b = np.where(s >= 4, d.res[i, 2], 0.0); T["h1"], T["h2"] = np.maximum(a, b), np.minimum(a, b); T["t"] = T.k / (T.k + T.left)
        d.out = target(d.res[:, 1:], S)


def target(y, S): y = np.sort(y, 1); return y[:, -1] if S["kind"] == "one" else y[:, -2:].mean(1)


def settled(T, S):
    """1 where the mark is reached whatever comes, 0 where it can't be any more, blank where it is open; a column a mark"""
    h = (T.h1.values if S["kind"] == "one" else (T.h1.values + T.h2.values) / 2)[:, None]; r = np.array(S["rungs"]) - 1e-9; gone = ((T.s.values == 4) & (T.g.values + T.left.values < S["gate"]))[:, None]; return np.where(h >= r, 1.0, np.where(gone, 0.0, np.nan))


# ---- his level
def wls(X, y, w): r = np.sqrt(w)[:, None]; return np.linalg.lstsq(X * r, y * r[:, 0], rcond=None)[0]


def levels(d, pr, yes):
    """[(games of pull, line)] for Years 1-4, learned on the men in yes, one year after the other"""
    out, sh = [], None; one = np.ones(len(pr))
    for j in range(4):
        X = np.column_stack([one, pr] + ([sh] if j else [])); n = d.n[:, j]; x = d.pts[:, j] / np.maximum(n, 1); m = yes & (n >= 4); e = x[m] - X[m] @ wls(X[m], x[m], n[m]); v = d.var[m, j]; ok = ~np.isnan(v); s2 = np.average(v[ok], weights=n[m][ok]); g = s2 / max(np.average(e ** 2, weights=n[m]) - s2 * m.sum() / n[m].sum(), LEAST); u = yes & (n > 0); b = wls(X[u], x[u], n[u]); out.append((g, b, s2)); sh = (d.pts[:, j] + g * np.maximum(X @ b, 0)) / (n + g)
    return out


def ends(d, pr, L):
    """expected before each season and his level after it, man x Years 1-4"""
    ex, sh = np.zeros((len(pr), 4)), np.zeros((len(pr), 4)); one = np.ones(len(pr))
    for j, (g, b, _) in enumerate(L): X = np.column_stack([one, pr] + ([sh[:, j - 1]] if j else [])); ex[:, j] = np.maximum(X @ b, 0); sh[:, j] = (d.pts[:, j] + g * ex[:, j]) / (d.n[:, j] + g)
    return ex, sh


def state(d, T, pr, L):
    """the rows of T with his level at that moment: only finished seasons before it and this season's games so far"""
    ex, sh = ends(d, pr, L); i, j = T.i.values, T.s.values - 1; g = np.array([x[0] for x in L])[j]; T = T.copy(); T["pr"], T["ex"], T["before"], T["share"] = pr[i], ex[i, j], sh[i, j - 1], d.played[i, j - 1]; T["sh"] = (T.pts + g * T.ex) / (T.n + g); return T


# ---- form 1
def cols(T, s):
    t = T.t.values; return np.column_stack([T.pr, T.sh, T.pr * t, T.sh * t, t, t * t, T.on, T.share * (1 - t)] + ([T.h1] if s > 2 else []) + ([T.h2] if s > 3 else []))


def direct(T, out, S):
    M = {}
    for s in (2, 3, 4):
        q = (T.s == s).values; A = T[q]; v = out[A.i.values]; fix = settled(A, S); X = cols(A, s); one = []
        for c, r in enumerate(S["rungs"]):
            m = np.isnan(fix[:, c]); y = (v[m] >= r - 1e-9).astype(int); i = A.i.values[m]
            if 0 < y.sum() < len(y): z = F.z_(X[m]); one.append((z, LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(X[m]), y, sample_weight=1 / np.bincount(i)[i])))
            else: one.append(None)
        M[s] = one
    def f(T):
        P = np.full((len(T), len(S["rungs"])), .001)
        for s in (2, 3, 4):
            q = (T.s == s).values
            if q.any(): X = cols(T[q], s); P[q] = np.column_stack([m[1].predict_proba(m[0](X))[:, 1] if m else np.full(q.sum(), .001) for m in M[s]])
        return np.minimum.accumulate(P, 1)
    return f


# ---- form 2
def ahead_(d, pr, L, yes):
    """a season that hasn't begun, from his draft-day odds, his level and the share he played last: does it count, and at what points a game. Years 2, 3 and 4 together"""
    # NUMBERS.md N294: 1.0, the smallest miss of a season to come, points a game (chosen; no source on record)
    ex, sh = ends(d, pr, L); X = np.concatenate([np.column_stack([pr, sh[:, j - 1], d.played[:, j - 1]])[yes] for j in (1, 2, 3)]); y = np.concatenate([d.res[yes, j] for j in (1, 2, 3)]); p = y > 0; go = F.chance(X, p); m = F.line(X[p], y[p]); q = m(X[p]); wd = F.width(q, y[p] - q, 1.0); r = np.quantile((y[p] - q) / wd(q), (np.arange(GRID) + .5) / GRID); return go, m, wd, r, float(np.concatenate([d.g[yes, j] for j in (1, 2, 3)])[p].mean())


def rest(d, T, S, yes):
    """a season under way (T: state's rows of the men in yes, game 1 on): does it get to enough games, how many more he plays, and at what points a game"""
    A = T[(T.k > 0).values & yes[T.i.values]]; i, j = A.i.values, A.s.values - 1; full = d.g[i, j] >= S["gate"]; more = d.g[i, j] - A.g.values; open_ = ((A.g < S["gate"]) & (A.g + A.left >= S["gate"])).values; G = lambda T: np.column_stack([T.sh, T.g / T.k, T.lastp, T.t, (S["gate"] - T.g) / T.left])
    go = F.chance(G(A)[open_], full[open_]); q = [float((more / A.left.values)[full & (A.lastp.values == b)].mean()) for b in (0, 1)]; m = full & (more >= 1); X = lambda T: np.column_stack([np.ones(len(T)), T.sh, T.pr]); R = (d.pts[i, j] - A.pts.values)[m] / more[m]; w = more[m] / np.bincount(i[m])[i[m]]; b = wls(X(A)[m], R, w); mu = X(A)[m] @ b
    # NUMBERS.md N294: .3, the smallest miss in units of its own spread (forms.py paths'); below, .5 games left at least (nothing is divided by 0) and .1, the lowest season a path that counts may have (0 means "didn't count")
    s2 = float(np.nanmean(d.var[yes][:, 1:])); between = max(np.average((R - mu) ** 2, weights=w) - s2 * np.average(1 / more[m], weights=w), LEAST); e = (R - mu) / np.sqrt(between + s2 / more[m]); wd = F.width(mu, e, .3); r = np.quantile(e / wd(mu), (np.arange(GRID) + .5) / GRID)
    def f(T):
        """(this season's points a game: 0 and a spread, their weights, the games it has when it counts)"""
        can = (T.g + T.left >= S["gate"]).values; p = np.where(T.g >= S["gate"], 1.0, np.where(can, go(G(T)), 0.0)); n = np.maximum(np.where(T.lastp > 0, q[1], q[0]) * T.left, np.maximum(S["gate"] - T.g, .5)).values; mu = X(T) @ b; sd = wd(mu) * np.sqrt(between + s2 / n); y = (T.pts.values[:, None] + n[:, None] * (mu[:, None] + sd[:, None] * r[None])) / (T.g.values + n)[:, None]
        return np.column_stack([np.zeros(len(T)), np.maximum(y, .1)]), np.column_stack([1 - p, np.repeat(p[:, None] / GRID, GRID, 1)]), T.g.values + n
    return f


def chain(d, T, pr, L, yes, S):
    go, line, wd, r, usual = ahead_(d, pr, L, yes); now = rest(d, T, S, yes); two = S["kind"] == "two"
    def season(X): p, q = go(X), line(X); return np.column_stack([np.zeros(len(X)), np.maximum(q[:, None] + wd(q)[:, None] * r[None], .1)]), np.column_stack([1 - p, np.repeat(p[:, None] / GRID, GRID, 1)])
    def after(y, n, j, pr_, ex, sh, share, total): g = L[j][0]; c = y > 0; return np.column_stack([pr_, np.where(c, (n * y + g * ex) / (n + g), sh), np.where(c, np.minimum(n / total, 1), share)])      # what the next season is read from, on one path
    def reach(X, need): p, q = go(X), line(X); s = wd(q); return np.column_stack([np.where(k <= .1, p, p * (1 - np.searchsorted(r, (k - q) / s) / GRID)) for k in need.T])
    def last(X, hi, lo): R = np.array(S["rungs"]) - 1e-9; h, l = hi[:, None], lo[:, None]; return np.where(h + l >= 2 * R, 1.0, reach(X, 2 * R - h)) if two else np.where(h >= R, 1.0, reach(X, np.repeat(R[None], len(h), 0)))
    def f(T):
        P = np.zeros((len(T), len(S["rungs"]))); R = np.array(S["rungs"]) - 1e-9
        for s in (2, 3, 4):
            for begun in (False, True):
                q = ((T.s == s) & ((T.k > 0) == begun)).values
                if not q.any(): continue
                A = T[q]; N = len(A); total = (A.k + A.left).values.astype(float)
                if begun: y, w, n = now(A)
                else: (y, w), n = season(np.column_stack([A.pr, A.before, A.share])), np.full(N, usual)
                H = y.shape[1]; rep = lambda x: np.repeat(np.asarray(x, float), H); hi, lo = np.maximum(rep(A.h1), y.ravel()), np.maximum(np.minimum(rep(A.h1), y.ravel()), rep(A.h2)); z = w.ravel()
                if s == 4: v = ((hi + lo)[:, None] >= 2 * R) if two else (hi[:, None] >= R); P[q] = (z[:, None] * v).reshape(N, H, -1).sum(1); continue
                X = after(y.ravel(), rep(n), s - 1, rep(A.pr), rep(A.ex), rep(A.sh), rep(np.maximum(A.on, A.share * (1 - A.t))), rep(total))
                if s == 3: P[q] = (z[:, None] * last(X, hi, lo)).reshape(N, H, -1).sum(1); continue
                y2, w2 = season(X); K = y2.shape[1]; u = lambda x: np.repeat(x, K); g, b, _ = L[2]; ex = np.maximum(np.column_stack([np.ones(len(X)), X[:, 0], X[:, 1]]) @ b, 0); a = y2.ravel(); X3 = after(a, np.full(len(a), usual), 2, u(X[:, 0]), u(ex), u(X[:, 1]), u(X[:, 2]) * 0, u(rep(total))); P[q] = ((u(z) * w2.ravel())[:, None] * last(X3, np.maximum(u(hi), a), np.maximum(np.minimum(u(hi), a), u(lo)))).reshape(N, H * K, -1).sum(1)
        return np.minimum.accumulate(P, 1)
    return f


# ---- the two together
def fit(d, pr, yes): L = levels(d, pr, yes); T = state(d, d.T, pr, L); return L, direct(T[yes[T.i.values]], d.out, d.S), chain(d, T, pr, L, yes, d.S)


def model(d, pr, no):
    """learned on every class but those in no. Returns odds(rows of d.T) -> (the two averaged, direct alone, chain alone), each with its own stretch, what is settled filled in"""
    yr, S = d.yr, d.S; yes = ~np.isin(yr, no) & (yr <= LAST); few = d.T.k.isin((0,) + MOMENTS).values; P, Y, W = [], [], []
    for c in np.unique(yr[yes]):
        L, a, b = fit(d, pr, yes & (yr != c)); T = state(d, d.T[few & (d.T.yr == c).values], pr, L); p, q = a(T), b(T); P.append(np.stack([(p + q) / 2, p, q])); Y.append((d.out[T.i.values][:, None] >= np.array(S["rungs"]) - 1e-9) * 1); o = np.isnan(settled(T, S)); i = T.i.values; W.append(np.where(o, (1 / np.maximum(np.bincount(i, o.sum(1)), 1))[i][:, None], 0.0))
    P = np.concatenate(P, 1).reshape(3, -1); Y, W = (np.vstack(x).ravel() for x in (Y, W)); o = W > 0; ST = []
    for p in P: m = LogisticRegression(C=1e6, max_iter=2000).fit(F.lgt(p[o])[:, None], Y[o], sample_weight=W[o]); ST.append((float(m.intercept_[0]), float(m.coef_[0, 0])))
    L, a, b = fit(d, pr, yes)
    def odds(T):
        T = state(d, T, pr, L); x, y = a(T), b(T); fix = settled(T, S); done = lambda p: np.where(np.isnan(fix), np.clip(p, .001, .999), fix); return tuple(done(F.sig(lv + sl * F.lgt(p))) for p, (lv, sl) in zip(((x + y) / 2, x, y), ST))
    odds.stretch = ST[0]; return odds


SET = {}
def take(s, last): global LAST; SET.update(s); LAST = last
def one(job): pos, c = job; d, prior = SET[pos]; q = (d.T.yr == c).values; f = model(d, prior[c if c in prior else 0], (c,)); return pos, c, q, f(d.T[q]), f.stretch


# ---- what it is held against
def still(pos, d):
    """the number at the end of the rookie year, held out by class, left standing (../rookies_v2/<pos>_ahead.csv); what is settled filled in"""
    S = d.S; C = d.men.merge(pd.read_csv(os.path.join(V2, f"{pos.lower()}_ahead.csv")), on=["yr", "pick"], how="left", validate="1:1"); p = C[[f"e_{r}" for r in S["rungs"]]].values / 100; assert not np.isnan(p).any(), pos; fix = settled(d.T, S); return np.where(np.isnan(fix), np.clip(p[d.T.i.values], .001, .999), fix)


def old(raw, SETS):
    """the update on the site today (scripts/y2/y2_stage2.py: a hit in Year 2 or 3), each class by fits without it, turned into this question: one logistic a stage on its odds (Year 3: and his finished Year 2). {pos: odds at the hit mark for the rows of T, blank where it has none}"""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "y2")); import y2_stage2 as Z
    last = max(d.yr.max() for d, _ in SETS.values()); Y = json.load(open(os.path.join(HERE, "..", "..", "..", "data", "rookie-y2.json"))); [v.__setitem__("players", [p for p in v["players"] if 2011 <= p["yr"] <= last]) for v in Y["pos"].values()]; 
    with tempfile.TemporaryDirectory() as tmp:      # its own loader, on finished seasons only and nothing fetched
        g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); g[g.season <= last + 3].to_csv(os.path.join(tmp, "games.csv"), index=False); [os.symlink(os.path.join(os.path.abspath(raw), f"nfl_week_{y}.csv"), os.path.join(tmp, f"stats_{y}.csv")) for y in range(2011, last + 4)]; keep, Z.get = Z.get, lambda raw_, url, name, fresh=None: os.path.join(tmp, name); tw, done, started, cur, weekly = Z.load_inputs(tmp); Z.get = keep; assert cur == last + 3 and all(done[y] for y in range(2011, cur + 1)), "a season isn't final"
    D = Z.feats(Z.build_panel(Y, tw, done, started, weekly)); D["s2"] = np.nan
    for c in np.unique(D.yr): q = (D.yr == c).values; D.loc[q, "s2"] = Z.apply_models(Z.fit_models(D[~q & (D.live == 0) & D.done]), D[q])[0]
    D["stand"] = np.where(D.si == 2, D.p0, D.gid.map(D[(D.si == 2) & (D.end == 1)].set_index("gid").s2)); D.loc[(D.end == 0) & (D.k < D.pos.map(Z.FIRST_K)), "s2"] = D.stand      # a tight end's number stands until his 8th game, as on the site
    pk = {(p, x["gid"]): x["pk"] for p, v in Y["pos"].items() for x in v["players"]}; D["pick"] = [pk[(p, g)] for p, g in zip(D.pos, D.gid)]; D["s"], D["at"] = np.where(D.end == 1, D.si + 1, D.si), np.where(D.end == 1, 0, D.k); D = D[D.s.isin((2, 3)) & (D["at"] < 13)]; res = {}
    for pos, (d, _) in SETS.items():
        h = d.S["rungs"].index(d.S["head"]); T = d.T.assign(pick=d.men.pick.values[d.T.i.values]).merge(D[D.pos == pos][["yr", "pick", "s", "at", "s2"]].rename(columns={"at": "k"}), on=["yr", "pick", "s", "k"], how="left", validate="1:1"); p = T.s2.values.copy(); fix = settled(d.T, d.S)[:, h]; y = (d.out[d.T.i.values] >= d.S["head"] - 1e-9).astype(int); o = np.full(len(T), np.nan)
        for s, ks in ((2, MOMENTS), (3, (0,)), (3, MOMENTS)):
            g = (d.T.s == s).values & d.T.k.isin(ks).values & ~np.isnan(p); X = np.column_stack([F.lgt(p), d.T.h1.values]) if s == 3 else F.lgt(p)[:, None]
            for c in np.unique(d.yr): a, q = g & (d.T.yr != c).values & np.isnan(fix), g & (d.T.yr == c).values; z = F.z_(X[a]); i = d.T.i.values[a]; o[q] = LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(X[a]), y[a], sample_weight=1 / np.bincount(i)[i]).predict_proba(z(X[q]))[:, 1] if q.any() else 0
        res[pos] = np.where(np.isnan(o) | np.isnan(fix), o, fix)
    return res


# ---- the grades
SPAN = {"Year 2, Games 4-12": (2, MOMENTS), "after Year 2": (3, (0,)), "Year 3, Games 4-12": (3, MOMENTS), "after Year 3": (4, (0,)), "Year 4, Games 4-12": (4, MOMENTS)}; RULED = tuple(SPAN)[:4]; BANDS = (0, .1, .3, .5, .7, .9, 1.0)      # NUMBERS.md N295; the bands and the three parts of rule 5 are rookies_v2 PLAN.md Amendment 6's
OFF, ENOUGH, SLOPE, MOST = .08, 20, (.8, 1.25), 9      # N295: said and did may differ by 8 points; bands with 20 men or more; the slope's range (all three Amendment 6's); classes of 12 that must be better (chosen: three in four)
END = 99      # the season's end, as a "game" (rookies_v2's F.FINAL)
def man(e, T, g): x = pd.Series(e[g]).groupby([T.i.values[g], T.yr.values[g]]).mean(); return x.values, x.index.get_level_values(1).values      # every man once
def rng(a, b, by, q, n=20000):
    """range of (sum a / sum b) by redrawing classes"""
    c = np.unique(by); A = np.array([[a[by == k].sum(), b[by == k].sum()] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (n, len(c))); z = A[i, 0].sum(1) / np.maximum(A[i, 1].sum(1), 1e-9); return float(np.quantile(z, q)), float(np.quantile(z, 1 - q))


def grade(G, say, small=False):
    """G: {pos: dict(d, m, a, c, still, old)}. The rule is PLAN.md's; returns {rule: holds}"""
    R = {}; E = {}; err = lambda p, d: F.ll((d.out[d.T.i.values][:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1, p).mean(1) * ~np.isnan(p).any(1)
    for pos, z in G.items(): d = z["d"]; fix = settled(d.T, d.S); w = lambda p: np.where(np.isnan(fix), F.ll((d.out[d.T.i.values][:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1, p), 0.0).mean(1); E[pos] = {k: w(z[k]) for k in ("m", "a", "c", "still")}
    say("\nError over the six marks (log loss, lower is better; every man once in a span; a settled mark is no error on either side), against the number at the end of the rookie year left standing. 90% ranges by redrawing classes"); worse = []; ok1 = []; ALL = []
    for n, (s, ks) in SPAN.items():
        D, Y, V = [], [], {k: [] for k in ("m", "a", "c", "still")}
        for pos, z in G.items():
            T = z["d"].T; g = ((T.s == s) & T.k.isin(ks)).values; x, y = man(E[pos]["m"] - E[pos]["still"], T, g); lo, hi = F.boot(x, y); [V[k].append(man(E[pos][k], T, g)[0]) for k in V]; D.append(x); Y.append(y); worse += [f"{pos}, {n}"] if lo > 0 and n in RULED else []; say(f"  {n:19s} {pos}: {V['still'][-1].mean():.4f} to {V['m'][-1].mean():.4f}, {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]   (direct alone {V['a'][-1].mean():.4f}, chain alone {V['c'][-1].mean():.4f}; {len(x)} men)")
        x, y = np.concatenate(D), np.concatenate(Y); lo, hi = F.boot(x, y, .0125); say(f"  {n:19s} all four: {x.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}]; direct alone {np.concatenate(V['a']).mean():.4f}, chain alone {np.concatenate(V['c']).mean():.4f}, together {np.concatenate(V['m']).mean():.4f}"); ALL.append((x, y)) if n in RULED else None; ok1.append(hi < 0) if n in RULED else None
    c = np.unique(ALL[0][1]); per = np.array([np.mean([x[y == k].mean() for x, y in ALL]) for k in c]); R["1 lower error than the number left standing in each of the four spans to the end of Year 3, all positions together, 97.5% range under 0"] = all(ok1); R[f"2 no position shown worse in any of the four ({', '.join(worse) or 'none is'})"] = not worse; say(f"  By class, the four spans' average: " + ", ".join(f"{int(k)} {v:+.4f}" for k, v in zip(c, per))); R[f"3 lower in {MOST} or more of the {len(c)} classes ({(per < 0).sum()})"] = (per < 0).sum() >= min(MOST, len(c))
    say("\nAgainst the update on the site today, turned into this question, at the hit mark (men both have; Year 2's games, after Year 2, Year 3's games)"); D, Y = [], []; O = ([], []); S_, QS = [], []
    from nextup import against, pairs
    for pos, z in G.items():
        d, T = z["d"], z["d"].T; h = d.S["rungs"].index(d.S["head"]); g = ~np.isnan(z["old"]); yv = (d.out[T.i.values] >= d.S["head"] - 1e-9) * 1; x, y = man(np.where(g, F.ll(yv, z["m"][:, h]) - F.ll(yv, np.nan_to_num(z["old"])), 0), T, g); lo, hi = F.boot(x, y); D.append(x); Y.append(y); q = [[], []]
        for s, ks in ((2, MOMENTS), (3, (0,)), (3, MOMENTS)):
            for k in ks: a = g & (T.s == s).values & (T.k == k).values; i = T.i.values[a]; u = np.ones(a.sum(), bool); [q[b].append(pairs(p[a], d.out[i], d.yr[i], u)) for b, p in enumerate((z["m"][:, h], z["old"]))]
        so = z["still"][:, h]; xo, yo = man(np.where(g, F.ll(yv, np.nan_to_num(z["old"])) - F.ll(yv, so), 0), T, g); lo_, hi_ = F.boot(xo, yo); qs = [pairs(so[a], d.out[T.i.values[a]], d.yr[T.i.values[a]], np.ones(a.sum(), bool)) for s, ks in ((2, MOMENTS), (3, (0,)), (3, MOMENTS)) for k in ks for a in [g & (T.s == s).values & (T.k == k).values]]; S_.append((xo, yo)); QS.extend(qs); r_ = against(q[1], qs, .05)
        r = against(q[0], q[1], .05); [O[b].extend(q[b]) for b in (0, 1)]; say(f"  {pos}: error {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] on {len(x)} men; pairs in the right order {r['was']:.1%} to {r['now']:.1%} [{r['lo']:+.1%}, {r['hi']:+.1%}]   | today's update against the number left standing, same men: error {xo.mean():+.4f} [{lo_:+.4f}, {hi_:+.4f}], pairs {r_['was']:.1%} to {r_['now']:.1%}")
    x, y = (np.concatenate(v) for v in zip(*S_)); lo, hi = F.boot(x, y); r = against(O[1], QS, .05); say(f"  today's update against the number left standing, all four (reported): error {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; pairs {r['was']:.1%} to {r['now']:.1%} [{r['lo']:+.1%}, {r['hi']:+.1%}]")
    x, y = np.concatenate(D), np.concatenate(Y); lo, hi = F.boot(x, y); r = against(*O, .05); say(f"  all four: error {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; pairs {r['was']:.1%} to {r['now']:.1%} [{r['lo']:+.1%}, {r['hi']:+.1%}]"); R["4 not shown worse than today's update, in error or in order"] = lo <= 0 and r["hi"] >= 0
    say("\nDoes 80% mean 80%? All positions, all six marks while they are open, at the rule's moments (Games 4, 8, 12 of Years 2 and 3, and after each season). Every man weighs one. 90% ranges of what happened, by redrawing classes"); Q = []; SL = {}
    for pos, z in G.items():
        d, T = z["d"], z["d"].T; at_ = np.logical_or.reduce([(T.s == SPAN[n][0]).values & T.k.isin(SPAN[n][1]).values for n in RULED]); O_ = np.isnan(settled(T, d.S)) & at_[:, None]; Y_ = (d.out[T.i.values][:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1
        w = (1 / np.maximum(np.bincount(T.i.values, O_.sum(1)), 1))[T.i.values][:, None] * np.ones(6); r_, c_ = np.nonzero(O_); q = pd.DataFrame(dict(p=z["m"][O_], y=Y_[O_] * 1.0, w=w[O_], yr=T.yr.values[r_], man=[f"{pos}{i}" for i in T.i.values[r_]], hit=c_ == d.S["rungs"].index(d.S["head"]))); Q.append(q); SL[pos] = float(LogisticRegression(C=1e6).fit(F.lgt(q.p.values)[:, None], q.y, sample_weight=q.w).coef_[0, 0])
    Q = pd.concat(Q)
    def table(Q):
        out = []
        for a, b in zip(BANDS, BANDS[1:]):
            q = Q[(Q.p >= a) & (Q.p < b)]
            if not len(q): continue
            lo, hi = rng((q.w * q.y).values, q.w.values, q.yr.values, .05); x = dict(lo=a, hi=b, said=float(np.average(q.p, weights=q.w)), did=float(np.average(q.y, weights=q.w)), r=[lo, hi], rows=len(q), men=int(q.man.nunique())); out.append(x); say(f"  {a:.0%} to {b:.0%}: said {x['said']:.1%}, did {x['did']:.1%} [{lo:.1%}, {hi:.1%}] ({len(q)} odds of {x['men']} men)")
        return out
    TAB = table(Q); far = [f"{x['lo']:.0%}-{x['hi']:.0%}" for x in TAB if x["men"] >= ENOUGH and abs(x["said"] - x["did"]) > OFF]; mid_ = any(x["lo"] == .7 and x["r"][0] <= x["said"] <= x["r"][1] for x in TAB)
    say("  slope of what happened on what it said (1 is right; under 1, too sure of itself): " + ", ".join(f"{p} {v:.2f}" for p, v in SL.items())); R[f"5a said and did within 8 points in every band with {ENOUGH} or more men ({', '.join(far) or 'all are'})"] = not far; R["5b the 70-90% band: the range of what happened takes in what it said"] = mid_; R["5c slope between 0.8 and 1.25 at every position"] = all(SLOPE[0] <= v <= SLOPE[1] for v in SL.values())
    say("  The hit mark alone, the number the page leads with (reported, no rule):"); H = Q[Q.hit]; head = table(H.assign(w=1 / H.groupby("man").w.transform("size")))
    say("\nFrom which game does it move? Years 2 and 3 together, against the number before the season, on the marks still open: the first game from which every later one, the season's end included, is better (Amendment 8's rule). Beside it, the same chosen without each class"); start, by = {}, {}
    for pos, z in G.items():
        x, k, yr = moves(z); js = [*range(1, 17 if z["d"].S["kind"] == "one" else 16), END]
        def first(u): m_ = [np.nanmean(x[(k == j) & u]) for j in js]; return next((j for i, j in enumerate(js) if all(v < 0 for v in m_[i:])), None), m_
        start[pos], m_ = first(np.ones(len(x), bool)); by[pos] = [first(yr != c)[0] for c in np.unique(yr)]; name = lambda j: "never" if j is None else "the season's end" if j == END else f"Game {j}"
        say(f"  {pos}: from {name(start[pos])}   (Games 1-6: " + ", ".join(f"{v:+.4f}" for v in m_[:6]) + f"; the last game {m_[-2]:+.4f}, the season's end {m_[-1]:+.4f})   without each class: " + ", ".join(name(j) for j in by[pos]))
    j0 = [(z["m"][q, h], z["still"][q, h]) for z in G.values() for h in [z["d"].S["rungs"].index(z["d"].S["head"])] for q in [((z["d"].T.s == 2) & (z["d"].T.k == 0)).values]]; a, b = (np.concatenate([x[k] for x in j0]) for k in (0, 1)); say(f"  before Year 2 its own number is {100 * np.abs(a - b).mean():.1f} points from the one at the end of the rookie year on average, {100 * np.abs(a - b).max():.0f} at most (the page keeps the rookie year's until the update starts)")
    return R, dict(start=start, start_without_each_class=by, bands=TAB, hit_mark=head, by_class={int(k): round(float(v), 4) for k, v in zip(c, per)})


def moves(z):
    """for every moment of Years 2 and 3 after a game, and each season's end (END): the error less that of the number before that season, on the marks still open at the moment. Before Year 2 that is the number left standing, before Year 3 its own"""
    d, T = z["d"], z["d"].T; o = np.isnan(settled(T, d.S)); Y = (d.out[T.i.values][:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1; i, s, k = T.i.values, T.s.values, T.k.values; X, K, C = [], [], []
    for y in (2, 3):
        f0 = (s == y) & (k == 0); base = np.full((len(d.men), 6), np.nan); base[i[f0]] = z["still" if y == 2 else "m"][f0]
        for q, j in (((s == y) & (k > 0), k), ((s == y + 1) & (k == 0), np.full(len(k), END))): X.append(np.where(o[q], F.ll(Y[q], z["m"][q]) - F.ll(Y[q], np.clip(base[i[q]], .001, .999)), 0).mean(1)); K.append(j[q]); C.append(T.yr.values[q])
    return tuple(np.concatenate(v) for v in (X, K, C))


def blind(G):
    """rule 6: the odds before Year 2 against quoting the hit rate of the other classes, all six marks, every man once. (error less the rate's, his class)"""
    X, C = [], []
    for z in G.values():
        d, T = z["d"], z["d"].T; q = ((T.s == 2) & (T.k == 0)).values; i = T.i.values[q]; Y = (d.out[:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1; rate = np.clip(np.array([Y[d.yr != c].mean(0) for c in d.yr]), .001, .999); X.append((F.ll(Y[i], z["m"][q]) - F.ll(Y[i], rate[i])).mean(1)); C.append(d.yr[i])
    return np.concatenate(X), np.concatenate(C)


def shuffled(B, seed=8):
    """the model itself (both forms, the stretch) on careers dealt whole to other men of the same class and position"""
    keep = dict(SET); C = dealt(B, seed, whole=True); [SET.__setitem__(p, (Data(C, p), keep[p][1])) for p in keep]; G = run(None, sorted(B.yr.unique())); SET.update(keep); return blind(G)


def load(path, no24=True):
    B = pd.read_csv(path); assert B.yr.min() == 2011 and B.yr.max() == (LAST if no24 else LAST + 1), f"{path} holds the classes {B.yr.min()}-{B.yr.max()}"; return B


def dealt(B, seed=8, whole=False):
    """every game of Years 2-4 given to another man of his class and position, game by game, so that nothing is left of anybody's seasons (--dry). whole: his three seasons together, so that they stay a career, only not his (rule 6)"""
    g = np.random.default_rng(seed); A = B[B.s > 1].copy()
    if whole:
        for _, i in A.groupby(["pos", "yr"]).indices.items(): m = g.permutation(np.unique(A.pick.values[i])); A.iloc[i, A.columns.get_loc("pick")] = pd.Series(np.roll(m, 1), index=m)[A.pick.values[i]].values
        return pd.concat([B[B.s == 1], A], ignore_index=True)
    c = ["box", "row", "snap", "pts"]
    for _, i in A.groupby(["pos", "yr", "s", "k"]).indices.items(): o = np.roll(g.permutation(i), 1); A.iloc[i, [A.columns.get_loc(x) for x in c]] = A.iloc[o][c].values
    A[["row", "snap", "pts"]] = A[["row", "snap", "pts"]].astype(float); return pd.concat([B[B.s == 1], A], ignore_index=True)


def sets(B):
    import ahead as H, grade as Gr
    for pos in POS:
        d = Data(B, pos); R, _ = Gr.load(pos); R = R[R.yr <= Gr.LAST].reset_index(drop=True); pr = H.draft_day(pos, R); q = d.men.merge(R[["yr", "pick"]].assign(j=range(len(R))), on=["yr", "pick"], how="left", validate="1:1").j.values.astype(int); SET[pos] = (d, {c: v[q] for c, v in pr.items()})


def run(say, classes):
    jobs = [(p, int(c)) for p in SET for c in classes]; G = {p: dict(d=SET[p][0], **{k: np.full((len(SET[p][0].T), 6), np.nan) for k in "mac"}) for p in SET}
    with ProcessPoolExecutor(6, initializer=take, initargs=(dict(SET), LAST)) as ex:
        for pos, c, q, o, st in ex.map(one, jobs):
            for k, v in zip("mac", o): G[pos][k][q] = v
            G[pos].setdefault("stretch", {})[c] = [round(x, 3) for x in st]
    return G


# ---- made-up careers
def made(seed=1, classes=range(2011, 2023), men=30, signal=1.0):
    """rows.csv for players whose skill is known: draft-day odds see part of it, Years 2-4 grow from it. signal 0: every season is luck"""
    g = np.random.default_rng(seed); B, prior = [], {}
    for pos in POS:
        S = F.SPEC[pos]; mid = {"WR": 8, "RB": 8, "TE": 7, "QB": 14}[pos]; keep = []
        for y in classes:
            for j in range(men):
                sk = signal * g.normal(0, 4.0); keep.append((y, j + 1, sk)); lv = mid + sk
                for s in (1, 2, 3, 4):
                    lv += signal * g.normal(.4 if s > 1 else 0, 1.5); frail = g.random() < .25; total = 17 if S["kind"] == "one" and y + s - 1 >= 2021 else 16; out_from = g.integers(1, total) if frail else 99
                    for k in range(1, total + 1): p = k < out_from and g.random() < .93; B.append((pos, y, j + 1, s, k, k, "P" if p else "H" if k >= out_from else "B", int(p), .5 * p, round(max(g.normal(lv, 6), -1), 1) if p else 0.0))
        K = np.array([x[2] for x in sorted(keep)]); z = K * .25 + g.normal(0, .8, len(K)) - 1.5; prior[pos] = {c: z for c in [0, *classes]}
    return pd.DataFrame(B, columns=["pos", "yr", "pick", "s", "k", "week", "box", "row", "snap", "pts"]), prior


def selftest():
    n = 0
    def ok(x, m):
        nonlocal n; assert x, m; n += 1; print("ok  ", m)
    two, q1 = F.SPEC["WR"], F.SPEC["QB"]; T = pd.DataFrame(dict(s=[3, 4, 4, 4, 2], k=[0, 0, 12, 12, 0], left=[16, 16, 4, 4, 16], g=[0, 0, 2, 3, 0], h1=[29.0, 15, 16, 15, 0], h2=[0.0, 14, 0, 0, 0])); w = settled(T, two); h = two["rungs"].index(14)
    ok(w[0, h] == 1 and np.isnan(w[0, h + 1]), "one season of 29 settles the 14 mark (29 and a 0) and not the 16"); ok(w[1, h] == 1 and np.isnan(w[1, h + 1]), "15 and 14 settle 14 and leave 16 open"); ok(w[2, h] == 0 and np.isnan(w[3, h]), "Year 4 with 2 games and 4 to go can't count; with 3 it can"); ok(np.isnan(w[4]).all(), "nothing is settled before Year 2"); ok(target(np.array([[10.0, 20, 12]]), two)[0] == 16 and target(np.array([[10.0, 20, 12]]), q1)[0] == 20, "the best two averaged; a quarterback's best one")
    B, prior = made(); SET.clear(); [SET.__setitem__(p, (Data(B, p), prior[p])) for p in POS]
    # leak: whatever comes after a moment is changed; the odds at it may not move
    d, pr = SET["WR"]; f = model(d, pr[2015], (2015,)); q = d.T[(d.T.yr == 2015)]
    for s, k in ((2, 0), (2, 5), (3, 0), (3, 9), (4, 0), (4, 12)):
        C = B[(B.pos == "WR") & (B.yr == 2015)].copy(); late = (C.s > s) | ((C.s == s) & (C.k > k)); C.loc[late, ["pts", "row", "box"]] = [40.0, 1, "P"]; e = Data(pd.concat([B[(B.pos == "WR") & (B.yr != 2015)], C]), "WR"); u = e.T[(e.T.yr == 2015) & (e.T.s == s) & (e.T.k == k)]; g = object.__new__(Data); a = f(q[(q.s == s) & (q.k == k)])[0]
        keep = dict(d.__dict__); d.__dict__.update({x: e.__dict__[x] for x in ("n", "g", "pts", "played", "res", "var")}); b = f(u)[0]; d.__dict__.update(keep); ok(np.abs(a - b).max() == 0 and np.abs(e.out - d.out).max() > 5, f"Year {s}, Game {k}: 40 points a game from here on changes no odds")
    G = run(print, sorted(set(d.yr))); L = []
    for p in POS:
        d = SET[p][0]; T = d.T; r = np.array(d.S["rungs"]) - 1e-9; Y = (d.out[:, None] >= r) * 1; b = np.array([[(Y[d.yr != c][:, j]).mean() for j in range(6)] for c in d.yr]); G[p]["still"] = np.where(np.isnan(settled(T, d.S)), np.clip(b[T.i.values], .001, .999), settled(T, d.S)); h = d.S["rungs"].index(d.S["head"]); G[p]["old"] = np.where(T.s < 4, G[p]["still"][:, h], np.nan)
        ok(not np.isnan(G[p]["m"]).any() and G[p]["m"].min() >= 0 and G[p]["m"].max() <= 1 and (np.diff(G[p]["m"], axis=1) <= 1e-12).all(), f"{p}: every moment has odds, and they never rise from one mark to the next"); ok(np.abs(G[p]["a"] - G[p]["c"]).max() > .05, f"{p}: the two forms aren't the same thing")
    R, _ = grade(G, print); ok(all(R.values()), "made-up careers with skill in them: every rule holds")
    X = {p: {**G[p], "m": np.where(np.isnan(settled(G[p]["d"].T, G[p]["d"].S)), np.clip(1.6 * G[p]["m"], .001, .999), G[p]["m"])} for p in POS}; R, _ = grade(X, lambda *_: None); ok(not [v for k, v in R.items() if k[:2] == "5a"][0], "odds that say 1.6 times too much fail rule 5a")
    X = {p: {**G[p], "m": np.where(np.isnan(settled(G[p]["d"].T, G[p]["d"].S)), F.sig(1.6 * F.lgt(G[p]["m"])), G[p]["m"])} for p in POS}; R, _ = grade(X, lambda *_: None); ok(not [v for k, v in R.items() if k[:2] == "5c"][0], "odds too sure of themselves fail rule 5c")
    X = {p: {**G[p], "m": np.where(np.isnan(settled(G[p]["d"].T, G[p]["d"].S)), G[p]["m"][np.random.default_rng(2).permutation(len(G[p]["m"]))], G[p]["m"])} for p in POS}; R, _ = grade(X, lambda *_: None); ok(not any(v for k, v in R.items() if k[0] in "123"), "odds dealt to the wrong men fail rules 1, 2 and 3")
    X = {p: {**G[p], "old": np.where(np.isnan(G[p]["old"]), np.nan, G[p]["m"][:, F.SPEC[p]["rungs"].index(F.SPEC[p]["head"])] * .5 + .5 * (G[p]["d"].out[G[p]["d"].T.i.values] >= F.SPEC[p]["head"]))} for p in POS}; R, _ = grade(X, lambda *_: None); ok(not [v for k, v in R.items() if k[0] == "4"][0], "a better rival fails rule 4")
    x, y = blind(G); hi = F.boot(x, y)[1]; ok(hi < 0, f"rule 6 bites: with careers in the right hands the odds beat the hit rate ({x.mean():+.4f}, at worst {hi:+.4f})"); w = dealt(B, whole=True); u = lambda B: B[B.s > 1].groupby(["pos", "yr", "pick", "s"]).pts.sum().unstack(); a, b = u(B), u(w); ok(len(w) == len(B) and (a != b).any(axis=1).mean() > .99 and sorted(map(tuple, a.values.round(6))) == sorted(map(tuple, b.values.round(6))), "careers dealt whole: nobody keeps his own, and every career is still there")
    x, y = shuffled(B); hi = F.boot(x, y)[1]; ok(hi >= 0, f"dealt to the wrong men it isn't shown better than the hit rate ({x.mean():+.4f}, at worst {hi:+.4f})"); ok(SET["WR"][0] is d or SET["WR"][0].out.shape == d.out.shape and np.abs(SET["WR"][0].out - Data(B, "WR").out).max() == 0, "the real careers are back afterwards")
    x, k, _ = moves(G["QB"]); T = G["QB"]["d"].T; ok(set(k) == {*range(1, 17), END} and (k == END).sum() == 2 * len(G["QB"]["d"].men), "when it moves: a quarterback's Game 16 and both seasons' ends are in"); X = {"QB": {**G["QB"], "m": np.where((T.k.values > 0)[:, None] & np.isnan(settled(T, G["QB"]["d"].S)), .5, G["QB"]["m"])}}; x, k, _ = moves(X["QB"]); ok(np.mean(x[k == 16]) > 0 and np.mean(x[k == 5]) > 0, "odds of one half for everybody are worse than the number before the season")
    b = dealt(B); y = lambda B: B[(B.pos == "WR") & (B.s.isin((2, 3)))].groupby(["yr", "pick", "s"]).pts.mean().unstack(); u, v = (np.corrcoef(y(x).values.T)[0, 1] for x in (B, b)); ok(len(b) == len(B) and abs(b.pts.sum() - B.pts.sum()) < 1e-6 and u > .3 and abs(v) < .15, f"a dry run leaves nothing of anybody's seasons: Year 2 with Year 3 {u:.2f} before, {v:+.2f} after")
    try: load_bad = os.path.join(HERE, "_t.csv"); B.assign(yr=B.yr + 1).to_csv(load_bad, index=False); load(load_bad); bad = False
    except AssertionError: bad = True
    finally: os.path.exists(load_bad) and os.remove(load_bad)
    ok(bad, "rows of another class stop the run"); print(f"self-test: {n} passed")


def main():
    if "--selftest" in ARG: return selftest()
    global LAST
    jan = "--jan" in ARG; path = ARG[1]; B = load(path, not jan or bool(DRY))
    if DRY: B = dealt(B); LAST -= jan
    if "--count" in ARG:
        for pos in POS: d = Data(B, pos); T = d.T; fix = settled(T, d.S)[:, d.S["rungs"].index(d.S["head"])]; print(f"{pos}: {len(d.men)} men, {len(T)} moments; " + "; ".join(f"{n}: {(g & np.isnan(fix)).sum()} open at the hit mark, {(g & ~np.isnan(fix)).sum()} settled" for n, (s, ks) in SPAN.items() for g in [((T.s == s) & T.k.isin(ks)).values]))
        return
    put = DRY or HERE; out = os.path.join(put, "jan.txt" if jan else "lab.txt"); assert not os.path.exists(out), f"{out} is there: this runs once"; L = []
    def say(s=""): print(s, flush=True); L.append(s)
    sets(B); G = run(say, [LAST + 1] if jan else sorted(B.yr.unique())); O = old(ARG[2], {p: v for p, v in SET.items()})
    for p in POS: G[p]["still"], G[p]["old"] = still(p, SET[p][0]), O[p]
    if jan: return january(G, say, out, L)
    if DRY: say("DRY RUN: every game of Years 2-4 dealt to another man. Nothing below means anything")
    say(f"PLAN.md, J88. python3 lab.py --run. Drafted rookies of classes 2011-{LAST}, Years 2-4 = seasons 2012-2025, each class by fits that never saw it: {sum(len(G[p]['d'].men) for p in POS)} men, {sum(int((G[p]['d'].out >= G[p]['d'].S['head'] - 1e-9).sum()) for p in POS)} hits (WR, RB 14+; TE 12+ at 1.5 a catch; best two of Years 2-4 averaged; QB 20+ best one)")
    R, J = grade(G, say); x, y = shuffled(B); lo, hi = F.boot(x, y); say(f"\nYears 2-4 dealt whole to other men of the same class, the same model learned on them: before Year 2 its error is {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] against quoting the other classes' hit rate"); R["6 with the careers dealt to other men it isn't shown better than quoting the hit rate"] = hi >= 0
    say("\nTHE RULE"); [say(f"  {k}: {'holds' if v else 'FAILS'}") for k, v in R.items()]; say(f"VERDICT (J88): {'PASSES: on to the class of 2023 in January' if all(R.values()) else 'does not pass'}"); say("Stretch (level, slope) by class held out: " + "; ".join(f"{p} {list(G[p]['stretch'].values())}" for p in POS))
    open(out, "w").write("\n".join(L) + "\n"); json.dump(dict(rule={k: bool(v) for k, v in R.items()}, verdict=bool(all(R.values())), **J), open(os.path.join(put, "lab.json"), "w"), indent=1)


def january(G, say, out, L):
    """the class of 2023, once: it stops the update or lets it through (PLAN.md)"""
    say(f"PLAN.md, J88, January. The class of {LAST + 1} by fits on 2011-{LAST}"); D, N = [], []
    for p, z in G.items():
        d, T = z["d"], z["d"].T; me = (T.yr == LAST + 1).values; h = d.S["rungs"].index(d.S["head"]); Y = (d.out[T.i.values][:, None] >= np.array(d.S["rungs"]) - 1e-9) * 1; fix = settled(T, d.S); e = lambda q: np.where(np.isnan(fix), F.ll(Y, q), 0).mean(1); row = []
        for n in RULED: s, ks = SPAN[n]; g = me & (T.s == s).values & T.k.isin(ks).values; x, _ = man(e(np.nan_to_num(z["m"])) - e(z["still"]), T, g); row.append(x); say(f"  {p}, {n}: {x.mean():+.4f} on {len(x)} men")
        D.append(np.concatenate(row)); g = me & ~np.isnan(z["old"]); x, _ = man(F.ll(Y[:, h], np.nan_to_num(z["m"][:, h])) - F.ll(Y[:, h], np.nan_to_num(z["old"])), T, g); N.append(x); say(f"  {p}, against today's update at the hit mark: {x.mean():+.4f} on {len(x)} men")
    a, b = np.concatenate(D).mean(), np.concatenate(N).mean(); say(f"All four: {a:+.4f} against the number left standing, {b:+.4f} against today's update\nVERDICT: {'STOP: worse than the number left standing' if a >= 0 else 'goes on'}"); open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
