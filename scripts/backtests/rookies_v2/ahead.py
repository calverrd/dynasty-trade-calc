"""The odds of a B2S at each mark over Years 2-4, after every game of the rookie year from the draft on (PLAN.md, Amendment 6). Shared by its test (this file run by itself), current.py and make_beta_json.py.

    python3 ahead.py --mark DIR       # Amendment 10: the same run on the draft-day odds of one mark, as they were; its files go to DIR, for prior.py
    python3 ahead.py --form mean DIR  # Amendment 11: the four forms averaged, none picked (mean), or with a fifth shared by the four positions (shared); files go to DIR, for mean.py
    python3 ahead.py [--shuffle]      # classes 2011-2023, each held out: ahead.txt, ahead.json, <pos>_ahead.csv. --shuffle: outcomes dealt to the wrong rookies, nothing written

What goes in: his draft-day odds, his points a game so far pulled toward them, and how much of the season is gone. How hard to pull is learned from the finished rookie years of the other classes, so it is the same rule after 1 game as after 15:
nothing played, the draft-day odds alone; every game moves him a little further from them. One fit covers the whole season, so the odds can't jump because the week's own fit changed.
Four forms, each as it comes and with its odds stretched or squeezed to fit what happened (`WAYS`). Which one is used is picked on the other classes.
"""
import json, os, sys, warnings; ARG = sys.argv[1:]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import forms as F, grade as G
from nextup import LEARN, against, future, pairs
from sklearn.linear_model import LogisticRegression
MARK = "--mark" in ARG; SHIP = "mean"; HOW = ARG[ARG.index("--form") + 1] if "--form" in ARG else SHIP; warnings.filterwarnings("ignore"); HERE = G.HERE; PUT = ARG[ARG.index("--mark") + 1] if MARK else ARG[ARG.index("--form") + 2] if "--form" in ARG else HERE; KS = list(range(0, 16)) + [F.FINAL]
FORMS = ("raw", "two", "three", "points"); WAYS = [(f, c) for f in FORMS for c in (False, True)]      # two: draft-day odds and points; three: and the share of the season he has played; points: the B2S itself, with the misses of past players around it. raw (Amendment 7): as three, but his plain points a game, and the fit alone decides how much a few games count. True: stretched
GRID = [float(x) for x in range(2, 31, 2)]      # NUMBERS.md N249: marks asked for the projection, as N191
NEVER, AFTER = 17, 16      # AFTER: they move once, when the rookie year is over. NEVER: a position whose odds never start to move: his draft-day odds stand all season and at its end
HOLD = {"TE": AFTER, "QB": 12}      # the owner's holds, whatever the rule below says; {} lets the rule decide. Dec 29: "hold" for both, then for tight ends "Go with Geminis opinion": move once, after the season. NUMBERS.md N256, PLAN.md Amendment 14
# SHIP (above): the form behind the page. "mean": the four averaged (Amendments 11 and 13: it missed its filed rule by a hair; the owner's call); "pick": the form chosen class by class, as until Dec 28. NUMBERS.md N256
SURE = .8      # NUMBERS.md N249: where "the highest odds" start in the line under "Does 80% mean 80%?"
STRENGTH = 1.0      # NUMBERS.md N249: how hard the logistic fits are held back, every rookie counting once
wll = lambda y, p, w: float((F.ll(y, p) * w[:, None]).sum() / w.sum() / y.shape[1])


def season(R, W, S, ks):
    """one row a rookie a game: rookie's place in R, games counted, points, the share of the season gone and the share he has played"""
    o = []
    for k in ks:
        w = W[W.k <= k]; key = pd.MultiIndex.from_frame(R[["yr", "pick"]]); b = w.groupby(["yr", "pick", "box"]).size().unstack(fill_value=0).reindex(key).fillna(0); c = lambda x: b[x].values.astype(float) if x in b else np.zeros(len(R)); p = w.groupby(["yr", "pick"]).pts.sum().reindex(key).fillna(0).values; tg = b.sum(axis=1).values.astype(float)
        o.append(pd.DataFrame(dict(i=range(len(R)), k=k, n=c("P") if S["how"] == "played" else c("P") + c("S") + c("B"), pts=p, t=np.minimum(tg / (16 + (S["kind"] == "one") * (R.yr.values >= 2021)), 1.0), on=c("P") / 17)))
    return pd.concat(o, ignore_index=True)


def pull(E, var, prior, yes):
    """(games of pull, the line from draft-day odds to points a game), from finished rookie years: the spread from game to game over the spread between rookies. forms.shown's rule"""
    n, x = E.n.values, E.pts.values / np.maximum(E.n.values, 1); X = np.column_stack([np.ones(len(n)), prior]); fit = lambda m: np.linalg.lstsq(X[m] * np.sqrt(n[m])[:, None], x[m] * np.sqrt(n[m]), rcond=None)[0]; m = yes & (n >= 4); e = x[m] - X[m] @ fit(m); v = var[m]; ok = ~np.isnan(v); s2 = np.average(v[ok], weights=n[m][ok])
    return s2 / max(np.average(e ** 2, weights=n[m]) - s2 * m.sum() / n[m].sum(), .5), fit(yes & (n > 0))


def inputs(D, prior, g):
    pr = prior[D.i.values]; sh = (D.pts.values + g[0] * np.maximum(g[1][0] + g[1][1] * pr, 0)) / (D.n.values + g[0]); t = D.t.values; base = np.maximum(g[1][0] + g[1][1] * pr, 0); x = np.where(D.n.values > 0, D.pts.values / np.maximum(D.n.values, 1), base); return np.column_stack([pr, sh, pr * t, sh * t, t, t * t, D.on.values, x, x * t])      # x: nobody is a zero for a game he hasn't been available for


def fit(form, X, v, w, rungs):
    """learned on rows X with outcome v; returns odds at every mark for other rows"""
    if form == "points":
        A = X[:, :5]; mu, sd = np.average(A, axis=0, weights=w), A.std(0) + 1e-9; Z = lambda B: np.column_stack([np.ones(len(B)), (B[:, :5] - mu) / sd]); z = Z(A) * w[:, None]; b = np.linalg.solve(z.T @ Z(A) + np.diag([0.0] + [1.0] * 5), z.T @ v); m = Z(A) @ b; U = lambda q, B: np.column_stack([np.ones(len(q)), q, B[:, 4]]); u = U(m, A); c = np.linalg.lstsq(u * np.sqrt(w)[:, None], np.abs(v - m) * 1.2533 * np.sqrt(w), rcond=None)[0]
        s = lambda q, B: np.maximum(U(q, B) @ c, 1.0); e = (v - m) / s(m, A); o = np.argsort(e); cw = np.cumsum(w[o]) / w.sum(); e = e[o][np.minimum(np.searchsorted(cw, (np.arange(200) + .5) / 200), len(e) - 1)]
        def f(B): q = Z(B) @ b; h = s(q, B); return np.column_stack([1 - np.searchsorted(e, (r - 1e-9 - q) / h) / 200 for r in rungs])
        return f
    q = [0, 7, 2, 8, 4, 5, 6] if form == "raw" else [0, 1, 2, 3, 4, 5] + ([6] if form == "three" else []); z = F.z_(X[:, q]); M = [(lambda y: LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(X[:, q]), y, sample_weight=w) if y.sum() else None)((v >= r - 1e-9).astype(int)) for r in rungs]
    return lambda B: np.minimum.accumulate(np.column_stack([m.predict_proba(z(B[:, q]))[:, 1] if m else np.full(len(B), .001) for m in M]), 1)


def stretch(p, y, w):
    """one slope and one level for all marks, so that what it says is what happens"""
    m = LogisticRegression(C=1e6, max_iter=2000).fit(F.lgt(p).ravel()[:, None], y.ravel(), sample_weight=np.repeat(w, y.shape[1])); a, b = m.intercept_[0], m.coef_[0, 0]; return lambda q: F.sig(a + b * F.lgt(q))


def middle(P, grid):
    """the B2S he is as likely to beat as to miss: where the odds fall through 50%, straight lines between marks"""
    g, o = np.r_[0.0, grid], np.zeros(len(P))
    for i, p in enumerate(np.column_stack([np.ones(len(P)), P])): k = int(np.argmax(p < .5)) if (p < .5).any() else len(p); o[i] = g[-1] if k == len(p) else g[k - 1] + (g[k] - g[k - 1]) * (p[k - 1] - .5) / (p[k - 1] - p[k])
    return o


def learn(D, prior, var, v, yr, S, no=()):
    """odds(rows, draft-day log-odds) and, with fine=True, those and the projection. The form picked, and fitted, on every class with an outcome except those in no. Returns (the odds for any rows, what was picked, each way's error on classes it hadn't seen). prior: draft-day log-odds, held out by class; var: each finished rookie year's spread"""
    can = np.isin(yr, no) | np.isnan(v); E = D[D.k == F.FINAL]; yes = ~can; c = np.unique(yr[yes]); i = D.i.values; w = 1 / np.bincount(i)[i]; H = {f: np.full((len(D), len(S["rungs"])), np.nan) for f in FORMS}; Y = (v[i][:, None] >= np.array(S["rungs"]) - 1e-9) * 1
    for j in c:
        a = yes & (yr != j); X = inputs(D, prior, pull(E, var, prior, a)); r, q = a[i], yr[i] == j
        for f in H: H[f][q] = fit(f, X[r], v[i][r], w[r], S["rungs"])(X[q])
    r = yes[i]; st = {f: stretch(H[f][r], Y[r], w[r]) for f in H}; err = {(f, s): wll(Y[r], st[f](H[f][r]) if s else H[f][r], w[r]) for f, s in WAYS}; f, s = min(WAYS, key=err.get); g = pull(E, var, prior, yes); X = inputs(D, prior, g); go = fit(f, X[r], v[i][r], w[r], S["rungs"]); more = fit(f, X[r], v[i][r], w[r], GRID); at = [GRID.index(x) for x in S["rungs"]]
    def odds(D_, prior_, fine=False):
        Z = inputs(D_, prior_, g); p, q = ((lambda x: st[f](x) if s else x)(h(Z)) for h in (go, more))
        if not fine: return p
        q[:, at] = p      # the page's six marks stay as graded; the ones between and beyond give way to them
        for j in range(len(GRID)): up = [a for a in at if a > j]; q[:, j] = q[:, j] if j in at else np.maximum(np.minimum(q[:, j], q[:, j - 1] if j else 1), q[:, up[0]] if up else 0)
        return p, middle(q, GRID)
    return odds, (f, s), err


def share(sets, c, j, rungs, head):
    """Amendment 11, the fifth form: one fit for the four positions together. A mark is so many points over or under a position's hit mark, and so are his points; each position keeps its own level and shares how much a draft-day chance and a point a game are worth.
    sets: every position's rows (SET); classes c and j are left out at all four. Returns odds(rows, draft-day log-odds, position) at the marks asked for"""
    X, V, W = [], [], []; P = list(F.SPEC); pull_ = {}
    def rows(D, pr, pos): Z = inputs(D, pr, pull_[pos])[:, :6].copy(); h = F.SPEC[pos]["head"]; Z[:, 1] -= h; Z[:, 3] = Z[:, 1] * Z[:, 4]; return np.column_stack([Z] + [np.full(len(Z), float(pos == q)) for q in P[1:]])
    for pos in P:
        Z = sets[pos]; D, yr, v, pr = Z["D"], Z["yr"], Z["learn"], Z["prior"][c]; a = ~np.isnan(v) & (yr != c) & (yr != j); pull_[pos] = pull(D[D.k == F.FINAL], Z["var"], pr, a); i = D.i.values; r = a[i]; X.append(rows(D[r], pr, pos)); V.append(v[i][r] - F.SPEC[pos]["head"]); W.append((1 / np.bincount(i)[i])[r])
    X, V, W = np.vstack(X), np.concatenate(V), np.concatenate(W); z = F.z_(X); M = {}
    def model(off):
        if off not in M: y = (V >= off - 1e-9).astype(int); M[off] = LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(X), y, sample_weight=W) if 0 < y.sum() < len(y) else float(y.mean())
        return M[off]
    def odds(D_, pr_, pos, marks): B = z(rows(D_, pr_, pos)); return np.minimum.accumulate(np.column_stack([np.full(len(B), m) if isinstance(m := model(g - F.SPEC[pos]["head"]), float) else m.predict_proba(B)[:, 1] for g in marks]), 1)
    return odds


def blend(D, prior, var, v, yr, S, no=(), pos=None, sets=None):
    """learn's stand-in (Amendment 11): nothing is picked. The plain average of the four forms' odds (and of the shared one, if sets is given), then one stretch for all marks learned on classes the fits hadn't seen"""
    can = np.isin(yr, no) | np.isnan(v); E = D[D.k == F.FINAL]; yes = ~can; i = D.i.values; w = 1 / np.bincount(i)[i]; H = np.full((len(D), len(S["rungs"])), np.nan); Y = (v[i][:, None] >= np.array(S["rungs"]) - 1e-9) * 1; out = no[0] if len(no) else 0
    for j in np.unique(yr[yes]):
        a = yes & (yr != j); X = inputs(D, prior, pull(E, var, prior, a)); r, q = a[i], yr[i] == j; A = [fit(f, X[r], v[i][r], w[r], S["rungs"])(X[q]) for f in FORMS] + ([share(sets, out, j, S["rungs"], S["head"])(D[q], prior, pos, S["rungs"])] if sets else []); H[q] = np.mean(A, 0)
    r = yes[i]; st = stretch(H[r], Y[r], w[r]); g = pull(E, var, prior, yes); X = inputs(D, prior, g); go, more = ([fit(f, X[r], v[i][r], w[r], m) for f in FORMS] for m in (S["rungs"], GRID)); sh = share(sets, out, None, GRID, S["head"]) if sets else None; at = [GRID.index(x) for x in S["rungs"]]
    def odds(D_, prior_, fine=False):
        Z = inputs(D_, prior_, g); p, q = (st(np.mean([h(Z) for h in hs] + ([sh(D_, prior_, pos, m)] if sh else []), 0)) for hs, m in ((go, S["rungs"]), (more, GRID)))
        if not fine: return p
        q[:, at] = p
        for j in range(len(GRID)): up = [a for a in at if a > j]; q[:, j] = q[:, j] if j in at else np.maximum(np.minimum(q[:, j], q[:, j - 1] if j else 1), q[:, up[0]] if up else 0)
        return p, middle(q, GRID)
    return odds, ("mean", True), {}


def ship(D, prior, var, v, yr, S, no=()): return (blend if SHIP == "mean" else learn)(D, prior, var, v, yr, S, no)


def draft_day(pos, R):
    """grade.draft_day (held out twice), but his chances at all six marks over Years 1-3 instead of one: the points they add up to as a share of the top mark, as log-odds (Amendment 10; live_on_b2s.SIX, NUMBERS.md N255)"""
    LB, S = G.LB, G.LB.SIX[pos]; D, _ = LB.frame(pos); D = R[["yr", "pick"]].merge(D[["yr", "pick", "X", "best_two"]], on=["yr", "pick"], how="left"); assert D.X.notna().all(); A = D[D.yr <= G.LAST].sort_values(["yr", "pick"]); ys = sorted(A.yr.unique()); fit = lambda T, Q: F.lgt(LB.odds(pos, T, Q, "two", S) @ np.r_[S[0], np.diff(S)] / S[-1]); out = {}
    for c in ys + [0]:
        o = np.zeros(len(D)); base = A[A.yr != c]
        for j in ys: o[(D.yr == j).values] = fit(base[base.yr != j], D[D.yr == j])
        if (D.yr > G.LAST).any(): o[(D.yr > G.LAST).values] = fit(base, D[D.yr > G.LAST])
        out[c] = o
    return out


def plain(prior, v, yes, marks):
    """his draft-day odds with nothing else in them, refit to each mark over Years 2-4: one logistic a mark, one row a rookie (Amendment 8: the draft-day number, and what stands until a position's first game)"""
    x = prior[yes][:, None]; z = F.z_(x); M = [LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(x), y) if (y := (v[yes] >= m - 1e-9).astype(int)).sum() else None for m in marks]
    return lambda q: np.minimum.accumulate(np.column_stack([m.predict_proba(z(q[:, None]))[:, 1] if m else np.full(len(q), .001) for m in M]), 1)


def spread(W, R, S): k = W[W.box.isin(["P"] if S["how"] == "played" else list("PSB"))].groupby(["yr", "pick"]).pts; return k.var().where(k.size() >= 4).reindex(pd.MultiIndex.from_frame(R[["yr", "pick"]])).values


def one(job):
    """a class by fits that never saw it: the model, his draft-day odds alone, and a plain rival (draft-day odds and raw points a game)"""
    pos, c, how = job; Z = SET[pos]; D, pr, yr, v, S = Z["D"], Z["prior"][c], Z["yr"], Z["learn"], Z["S"]; f, pick, _ = learn(D, pr, Z["var"], v, yr, S, (c,)) if how == "pick" else blend(D, pr, Z["var"], v, yr, S, (c,), pos, SET if how == "shared" else None); q = yr[D.i.values] == c; r = ~q & ~np.isnan(v[D.i.values]); w = 1 / np.bincount(D.i.values)[D.i.values]; i = D.i.values; x = D.pts.values / np.maximum(D.n.values, 1); t = D.t.values
    def lr(X): z = F.z_(X[r]); return np.minimum.accumulate(np.column_stack([LogisticRegression(C=STRENGTH, max_iter=2000).fit(z(X[r]), y, sample_weight=w[r]).predict_proba(z(X[q]))[:, 1] if (y := (v[i][r] >= m - 1e-9).astype(int)).sum() else np.full(q.sum(), .001) for m in S["rungs"]]), 1)
    m, mid = f(D[q], pr, True); yes = (yr != c) & ~np.isnan(v); return pos, c, q, m, plain(pr, v, yes, S["rungs"])(pr[i][q]), middle(plain(pr, v, yes, GRID)(pr[i][q]), GRID), lr(np.column_stack([pr[i], x, pr[i] * t, x * t, t, D.on.values])), pick, mid


SET = {}
def take(s): SET.update(s)      # hands the data to each helper process
def setup(shuffle=False):
    for pos, S in F.SPEC.items():
        R, W = G.load(pos); R = R[R.yr <= G.LAST].reset_index(drop=True); W = W[W.yr <= G.LAST]; real, know = future(pos, R); yr = R.yr.values
        if shuffle: g = np.random.default_rng(3); o = np.arange(len(R)); [o.__setitem__(yr == c, g.permutation(o[yr == c])) for c in np.unique(yr)]; real, know = real[o], know[o]
        SET[pos] = dict(R=R, S=S, yr=yr, real=real, learn=know, prior=(G.draft_day if MARK else draft_day)(pos, R), D=season(R, W, S, KS + ([16] if pos == "QB" else [])), var=spread(W, R, S))


def ORDER(B, OUT, say):
    """Amendment 9: which number the tab opens sorted by, and how that order does against the order they were drafted in. Classes with a finished Year 4, every drafted rookie, the odds as the page shows them"""
    say("\nThe order: pairs of one class in the right order, counted by the points between them, classes 2011-{LEARN}, 95% ranges by redrawing classes"); al = {}
    for d, Y, p, mid in B:
        pos = d.pos.iloc[0]; S = F.SPEC[pos]; v = SET[pos]["learn"]; pk = SET[pos]["R"].pick.values.astype(float); o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; h = S["rungs"].index(S["head"]); sc = {"projection": mid, "odds": p[:, h], "points": p @ o, "draft": -pk[d.i.values]}; OUT[pos]["sort"] = {}
        def one_k(s, k): g = (d.k == k).values; i = d.i.values[g]; return pairs(sc[s][g], v[i], SET[pos]["yr"][i], np.ones(g.sum(), bool))
        for lab, K in {"draft day": [0], "game 1": [1], "game 4": [4], "game 8": [8], "game 12": [12], "games 4-15": list(range(4, 16)), "season end": [F.FINAL]}.items():
            q = {s: [one_k(s, k) for k in K] for s in sc}; al.setdefault(lab, {s: [] for s in sc}); [al[lab][s].extend(q[s]) for s in sc]; r = {f"{a} v {b}": against(q[a], q[b], .025) for a, b in (("projection", "odds"), ("points", "odds"), ("projection", "draft"), ("odds", "draft"))}; OUT[pos]["sort"][lab] = r
            if lab in ("games 4-15", "season end", "game 4"): say(f"  {pos}, {lab}: " + "; ".join(f"{n} {x['now']:.1%} / {x['was']:.1%} ({x['now'] - x['was']:+.2%} [{x['lo']:+.2%}, {x['hi']:+.2%}], better in {x['better']} of {x['classes']})" for n, x in r.items()))
    A = {lab: against(q["projection"], q["odds"], .025) for lab, q in al.items()}; [say(f"  all four, {lab}: projection v odds {A[lab]['now'] - A[lab]['was']:+.2%} [{A[lab]['lo']:+.2%}, {A[lab]['hi']:+.2%}]") for lab in ("games 4-15", "season end")]
    bad = [f"{p}, {lab}" for p in SET for lab in ("games 4-15", "season end") if OUT[p]["sort"][lab]["projection v odds"]["hi"] < 0] + [f"all four, {lab}" for lab in ("games 4-15", "season end") if A[lab]["now"] < A[lab]["was"]]; OUT["opens"] = "h" if bad else "p"; say("  THE RULE (Amendment 9): " + (f"the tab keeps opening on the odds: {', '.join(bad)}" if bad else "the tab opens on the projection"))


def main():
    shuffle = "--shuffle" in ARG; setup(shuffle); L, OUT = [], {}; P = {}
    def say(s=""): print(s, flush=True); L.append(s)
    with ProcessPoolExecutor(6 if HOW == "pick" else 4, initializer=take, initargs=(SET,)) as ex:
        for pos, c, q, m, d, dm, u, pick, mid in ex.map(one, [(p, c, HOW) for p in SET for c in np.unique(SET[p]["yr"])]):
            z = P.setdefault(pos, dict(m=np.full((len(q), 6), np.nan), d=np.full((len(q), 6), np.nan), u=np.full((len(q), 6), np.nan), mid=np.full(len(q), np.nan), dm=np.full(len(q), np.nan), pick={})); z["m"][q], z["d"][q], z["u"][q], z["mid"][q], z["dm"][q] = m, d, u, mid, dm; z["pick"][int(c)] = pick
    B = []; name = lambda x: x[0] + (" stretched" if x[1] else "")
    for pos, z in P.items():
        Z = SET[pos]; D, yr, S = Z["D"], Z["yr"], Z["S"]; i = D.i.values; v = Z["learn"][i]; ok = ~np.isnan(v); Y = (v[:, None] >= np.array(S["rungs"]) - 1e-9) * 1; h = S["rungs"].index(S["head"]); w = 1 / np.bincount(i)[i]; k = D.k.values; assert not np.isnan(z["m"]).any()
        d = pd.DataFrame(dict(pos=pos, i=i, yr=yr[i], k=k, w=w, y=Y[:, h], m=z["m"][:, h], d=z["d"][:, h], u=z["u"][:, h], **{f"L{a}": F.ll(Y, z[a]).mean(1) for a in "mdu"}))[ok]; B.append((d, Y[ok], z["m"][ok], z["d"][ok], z["mid"][ok], z["dm"][ok])); e = d[d.k == F.FINAL]
        gap = lambda a, b, g: (lambda x: (x.mean(), *F.boot(x.values, d.yr[x.index].values)))(((d[f"L{a}"] - d[f"L{b}"])[g]))
        cnt = [pos_ for pos_ in z["pick"].values()]; say(f"\n==== {pos}: {e.shape[0]} drafted, classes 2011-{LEARN}, {S['head']}+ {'best season' if S['kind'] == 'one' else 'B2S'} over Years 2-4: {int(e.y.sum())} did ====\n  forms picked: " + ", ".join(f"{name(x)} {cnt.count(x)}" for x in WAYS + [("mean", True)] if x in cnt))
        for lab, g in (("games 1-3", d.k.between(1, 3)), ("games 4-15", d.k.between(4, 15)), ("season end", d.k == F.FINAL)): a, b = gap("m", "d", g), gap("m", "u", g); say(f"  error over the six marks, {lab}: {d.Lm[g].mean():.4f}; against draft-day odds alone {a[0]:+.4f} [90% {a[1]:+.4f}, {a[2]:+.4f}]; against the plain rival {b[0]:+.4f} [{b[1]:+.4f}, {b[2]:+.4f}]")
        say("  said / did at the hit mark: " + "; ".join(f"{'draft day' if a == 0 else 'end' if a == F.FINAL else f'game {a}'} {d.m[d.k == a].sum():.1f} / {int(d.y[d.k == a].sum())}" for a in (0, 1, 3, 6, 9, 12, 15, F.FINAL)))
        o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; pt = lambda p: p @ o; nl = Z["real"]; use = np.ones(len(yr), bool); T = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")); T = Z["R"][["yr", "pick"]].merge(T, on=["yr", "pick"], validate="1:1"); live = T[f"{'live' if pos in ('RB', 'QB') else 'new'}{S['head']}"].values; use = ~np.isnan(live) & (D[D.k == F.FINAL].n.values >= 2); x = against([pairs(pt(z["m"][k == F.FINAL]), nl, yr, use)], [pairs(live, nl, yr, use)]); say(f"  order at season end, pairs right: the tab's odds {x['was']:.1%}, this {x['now']:.1%} [90% {x['lo']:+.1%}, {x['hi']:+.1%}], better in {x['better']} of {x['classes']}"); end = k == F.FINAL; g_ = ok & end; miss = np.abs(z["mid"] - v)[g_]; y2 = against([pairs(z["mid"][end], nl, yr, use)], [pairs(live, nl, yr, use)]); say(f"  the projection at season end (the middle of the odds; reported, no rule): off by {miss.mean():.2f} on average, {np.median(miss):.2f} in the middle; {np.mean(v[g_] >= z['mid'][g_]):.0%} reached it; its order {y2['now']:.1%} of pairs"); au = lambda s_: round(float(F.auc(Y[g_, h], s_[g_])), 3); ppg = D.pts.values / np.maximum(D.n.values, 1)
        OUT[pos] = dict(order=x, hits=int(e.y.sum()), n=len(e), miss=round(float(miss.mean()), 2), picked=name(learn(D, Z["prior"][0] if 0 in Z["prior"] else None, Z["var"], Z["learn"], yr, S)[1]) if HOW == "pick" else HOW, auc=dict(ahead=au(z["m"][:, h]), draft=round(float(F.auc(Y[ok & (k == 0), h], z["d"][ok & (k == 0), h])), 3), ppg=au(ppg)), error={lab: {b: round(float((d.Lm - d[f"L{b}"])[g].mean()), 4) for b in "du"} for lab, g in (("early", d.k.between(1, 3)), ("late", d.k.between(4, 15)), ("end", d.k == F.FINAL))}, adds={lab: [round(float(x), 4) for x in gap("m", "d", g)] for lab, g in (("late", d.k.between(4, 15)), ("end", d.k == F.FINAL))})
        if not shuffle: K = [a for a in np.unique(k)]; C = Z["R"][["name", "yr", "pick"]].copy(); [C.__setitem__(f"{'e' if a == F.FINAL else a}_{r}", (100 * z["m"][k == a, j]).round(4)) for a in K for j, r in enumerate(S["rungs"])]; [C.__setitem__(f"d_{r}", (100 * z["d"][k == 0, j]).round(4)) for j, r in enumerate(S["rungs"])]; C["dproj"] = z["dm"][k == 0].round(4); C["proj"] = z["mid"][k == F.FINAL].round(4); C.to_csv(os.path.join(PUT, f"{pos.lower()}_ahead.csv"), index=False)
    # ---- Amendment 8: each position starts after the first game from which every later one, and the season's end (Fable, Dec 29), beats draft-day odds alone there; until then the page shows those, and so do the tables below. NEVER: they stand all season
    def first_(d): m = (d.Lm - d.Ld).groupby(d.k).mean(); return next((k for k in range(1, 16) if all(m[j] < 0 for j in [*range(k, 16), F.FINAL])), NEVER)
    rule = {d.pos.iloc[0]: first_(d) for d, *_ in B}; begin = {**rule, **HOLD}; say(f"\nStarts moving after game ({NEVER}: never): " + ", ".join(f"{p} {k}" + (f" (the owner's hold; the rule says {rule[p]})" if p in HOLD else "") for p, k in begin.items())); g0 = {}; OUT["start_out"] = {}
    for d, *_ in B:      # the same choice made without the class it is graded on: how steady the start is (Fable, Dec 29)
        p_ = d.pos.iloc[0]; s_ = {c: first_(d[d.yr != c]) for c in np.unique(d.yr)}; at_ = d.yr.map(s_).values; e_ = np.where((d.k.values >= at_) & (at_ < NEVER), d.Lm - d.Ld, 0.0); g_ = d.k.between(1, 15).values; f_ = (d.k == F.FINAL).values; OUT["start_out"][p_] = dict(lo=min(s_.values()), hi=max(s_.values()), late=round(float(e_[g_].mean()), 4), end=round(float(e_[f_].mean()), 4)); say(f"  {p_}: chosen without the class it lands on {min(s_.values())} to {max(s_.values())}; against draft-day odds alone, games 1-15 {e_[g_].mean():+.4f}, the end {e_[f_].mean():+.4f}")
    for d, *_ in B: x = (d.Lm - d.Ld)[d.k == 0]; g0[d.pos.iloc[0]] = r_ = (x.mean(), *F.boot(x.values, d.yr[x.index].values)); say(f"  {d.pos.iloc[0]}: the model's own draft-day number against the plain draft-day odds, error {r_[0]:+.4f} [90% {r_[1]:+.4f}, {r_[2]:+.4f}]; said {d.m[d.k == 0].sum():.1f} and {d.d[d.k == 0].sum():.1f}, did {int(d.y[d.k == 0].sum())}")
    still = lambda d: (d.k.values < begin[d.pos.iloc[0]]) | (begin[d.pos.iloc[0]] == NEVER)
    B = [(d, Y, np.where(still(d)[:, None], d6, m), np.where(still(d), dm, mid)) for d, Y, m, d6, mid, dm in B]
    for d, Y, m, mid in B:      # a position that never starts: how the page's own number did at the end, which is his draft-day one
        p_ = d.pos.iloc[0]
        if begin[p_] == NEVER: g_ = (d.k == F.FINAL).values; j_ = F.SPEC[p_]["rungs"].index(F.SPEC[p_]["head"]); OUT[p_]["auc"]["ahead"] = round(float(F.auc(Y[g_, j_], m[g_, j_])), 3); OUT[p_]["miss"] = round(float(np.abs(mid[g_] - SET[p_]["learn"][d.i.values[g_]]).mean()), 2)
    ORDER(B, OUT, say)
    # ---- does it say what happens? every position and mark together, then each position
    six = lambda x: np.repeat(np.asarray(x), 6); a = pd.concat([pd.DataFrame(dict(pos=six(d.pos), who=six(d.pos + d.i.astype(str)), yr=six(d.yr), k=six(d.k), w=six(d.w), hit=np.tile(np.arange(6), len(d)) == six([F.SPEC[x]["rungs"].index(F.SPEC[x]["head"]) for x in d.pos]), y=Y.ravel(), p=m.ravel())) for d, Y, m, _ in B])
    def table(g, lab):
        say(f"\n{lab}\n  said          average said   did   rookies"); o = []
        for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
            q = g[(g.p >= lo) & (g.p < hi)]
            if len(q): c = q.groupby("yr").apply(lambda x: pd.Series(dict(a=(x.w * x.y).sum(), b=x.w.sum()))); i = np.random.default_rng(5).integers(0, len(c), (4000, len(c))); s = c.a.values[i].sum(1) / c.b.values[i].sum(1); o.append(dict(lo=lo, hi=min(hi, 1), said=float(np.average(q.p, weights=q.w)), did=float(np.average(q.y, weights=q.w)), who=int(q.who.nunique()), r=[float(np.quantile(s, x)) for x in (.05, .95)])); x = o[-1]; say(f"  {lo:>4.0%} to {min(hi, 1):<5.0%}  {x['said']:>8.1%}   {x['did']:>8.1%} [{x['r'][0]:.0%}, {x['r'][1]:.0%}]  {x['who']}")
        return o
    g = a[a.k.between(1, 99) & a.hit & (a.p >= SURE)]; c_ = g.groupby("yr").apply(lambda x: pd.Series(dict(a=(x.w * x.y).sum(), b=x.w.sum()))); i_ = np.random.default_rng(5).integers(0, len(c_), (4000, len(c_))) if len(c_) else None      # lo, hi: the 90% range of what came true, classes redrawn, as in the table
    OUT["top"] = None if g.empty else dict(min=round(100 * SURE), **dict(zip(("lo", "hi"), (float(np.quantile(c_.a.values[i_].sum(1) / c_.b.values[i_].sum(1), q_)) for q_ in (.05, .95)))), who=int(g.who.nunique()), said=float(np.average(g.p, weights=g.w)), did=float(np.average(g.y, weights=g.w)), made=int(g.drop_duplicates("who").y.sum()), pos={p: int(x.who.nunique()) for p, x in g.groupby("pos")}); say(f"\nThe hit mark at 80% or more, after any game from the first on: {OUT['top']}")
    def slope(g): z = LogisticRegression(C=1e6).fit(F.lgt(g.p.values)[:, None], g.y, sample_weight=g.w); return float(z.coef_[0, 0])
    main_ = table(a[a.k.between(1, 99)], "All positions, all six marks, after every game from the first to the season's end"); early = table(a[a.k.between(1, 3)], "After games 1-3 only"); OUT["all"] = main_; OUT["main"] = table(a[a.k.between(1, 99) & a.hit], "The hit mark alone, the number the page leads with, after every game from the first to the season's end (reported, no rule)"); table(a[(a.k == F.FINAL) & a.hit], "The hit mark alone, at the season's end (reported, no rule)")
    for pos in P: g = a[(a.pos == pos) & (a.k >= 1)]; c = sorted(g.yr.unique()); r = np.random.default_rng(6); s = []; [s.append(slope(pd.concat([g[g.yr == x] for x in r.choice(c, len(c))]))) for _ in range(60)]; tot = (float((g.w * g.p).sum() / g.w.sum()), float((g.w * g.y).sum() / g.w.sum())); OUT[pos].update(slope=slope(g), slope_r=[float(np.quantile(s, x)) for x in (.05, .95)], said=tot[0], did=tot[1]); say(f"  {pos}: slope {OUT[pos]['slope']:.2f} [90% {OUT[pos]['slope_r'][0]:.2f}, {OUT[pos]['slope_r'][1]:.2f}] (1 is right; under 1, too sure of itself); said {tot[0]:.1%} over all marks, did {tot[1]:.1%}")
    d = pd.concat([x[0] for x in B]); say("\nEach week against draft-day odds alone, every position together (error, lower is better): "); st = {}
    for k in range(1, 16): x = d[d.k == k]; e = (x.Lm - x.Ld).values; lo, hi = F.boot(e, x.yr.values); st[k] = float(e.mean()); say(f"  game {k:2d}: {e.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}]  " + "  ".join(f"{p} {(x.Lm - x.Ld)[x.pos == p].mean():+.4f}" for p in P))
    top = [x for x in main_ if x["lo"] == .7]; R1 = {"1 said and did within 8 points in every band with 20+ rookies": all(abs(x["said"] - x["did"]) <= .08 for x in main_ if x["who"] >= 20), "2 the 70-90% band: its range takes in what it said": bool(top) and top[0]["r"][0] <= top[0]["said"] <= top[0]["r"][1], "3 slope between 0.8 and 1.25 at every position": all(.8 <= OUT[p]["slope"] <= 1.25 for p in P)}
    old4 = {d.pos.iloc[0]: float((d.Lm - d.Lu)[d.k.between(4, 15)].mean()) for d, *_ in B}; R0 = {f"4 as first filed (Amendment 6), {p}: no more than 0.002 behind the plain rival over games 4-15 ({x:+.4f})": x <= .002 for p, x in old4.items()}
    late = {p: float((d.Lm - d.Ld)[(d.pos == p) & (d.k.between(4, 15))].mean()) for p in P}
    for p in P: R1[f"4 {p}: beats draft-day odds alone over games 4-15 ({late[p]:+.4f})"] = late[p] < 0
    say("\nTHE RULE"); [say(f"  {n}: {'holds' if o else 'FAILS'}") for n, o in R1.items()]; [say(f"  {n}: {'holds' if o else 'FAILS'}") for n, o in R0.items()]; say("  5 by position (Amendment 8; it replaces 6): " + ", ".join(f"{p} after game {k}" for p, k in begin.items())); OUT.update(rule=R1, start=begin)
    if not shuffle: json.dump(OUT, open(os.path.join(PUT, "ahead.json"), "w"), indent=1); open(os.path.join(PUT, "ahead.txt"), "w").write(f"PLAN.md Amendments 6 to 11, form '{HOW}'. python3 ahead.py. The first run, before the plain form was one of the choices: ahead_first.txt. Classes 2011-{LEARN} are graded ({LEARN + 1} has no Year 4 yet), each by fits that never saw it. Error: log loss averaged over the six marks\n" + "\n".join(L) + "\n")


if __name__ == "__main__": main()
