"""J135: five ideas of the builder's own against Prospects 2.0 and Rookies 2.0. PLAN.md has the plan and the pass rule.

    python3 lab.py --facts             # counts of the inputs, no results
    python3 lab.py --selftest [LOOK]   # made-up results only
    python3 lab.py > out/run.txt       # once
"""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from scipy.stats import norm
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "prospects_v3"), os.path.join(BT, "rookies_v2"), os.path.join(os.path.dirname(BT), "predraft")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import live_on_b2s as L, rbte_model as RT, ahead as A, forms as F, grade as G; from nextup import LEARN, future; sys.argv = ARGS
from stamp import stamp
RAW = os.path.expanduser(os.environ.get("RAW_DIR", "~/draft_lab/raw")); POS, FIRST, LAST = ("QB", "RB", "WR", "TE"), 2011, 2023
HALF_LIFE = 6.          # `newer`: a class six years further off counts half. Half the 13-class window; not fitted, no other tried
REACH = 60.             # `rivals`: what a pick weighs, exp(-(pick - 1) / 60), the weight the labs already use for drafted teammates
BACK = 2                # `rivals`: the two drafts before his, and his own before his pick
WALK = 2016             # walk-forward from here: five classes to learn from
LOOKS, WORSE, DEALS, DRAWS = 5, .005, 400, 20000
EPS = .001; lgt = lambda p: np.log(np.clip(p, EPS, 1 - EPS) / (1 - np.clip(p, EPS, 1 - EPS))); sig = lambda x: 1 / (1 + np.exp(-x)); ll = lambda y, p: -(y * np.log(np.clip(p, EPS, 1 - EPS)) + (1 - y) * np.log(1 - np.clip(p, EPS, 1 - EPS)))
FR = dict(ARI="ARI", GNB="GB", KAN="KC", NWE="NE", NOR="NO", SFO="SF", TAM="TB", LVR="LV", OAK="LV", SDG="LAC", SD="LAC", STL="LA", LAR="LA"); fr = lambda t: FR.get(t, t)      # one code a franchise, in both files


# ---- what goes in
def picks(): d = pd.read_csv(os.path.join(RAW, "draft_picks.csv"), usecols=["season", "pick", "team", "position"]); return d[d.season.between(FIRST - BACK, LAST) & d.position.isin(POS)].assign(team=lambda x: x.team.map(fr)).reset_index(drop=True)
def rivals(d, pos, yr, pick):
    """the draft capital his team put into his position in the two drafts before his, and in his own before him"""
    me = d[(d.season == yr) & (d.pick == pick)]
    if me.empty: return np.nan
    q = d[(d.team == me.team.iloc[0]) & (d.position == pos) & (d.season.between(yr - BACK, yr - 1) | ((d.season == yr) & (d.pick < pick)))]; return float(np.exp(-(q.pick - 1) / REACH).sum())
def coaches():
    """{(season, franchise): the head coach of its first game}"""
    g = pd.read_csv(os.path.join(RAW, "games.csv")); g = g[(g.game_type == "REG") & g.season.between(FIRST, LEARN + 1)].sort_values(["season", "week"]); h = pd.concat([g[["season", "week", f"{s}_team", f"{s}_coach"]].set_axis(["season", "week", "team", "coach"], axis=1) for s in ("home", "away")]).sort_values(["season", "week"]); h["team"] = h.team.map(fr)
    return h.groupby(["season", "team"]).coach.first().to_dict()
def newcoach(d, c, yr, pick): t = d[(d.season == yr) & (d.pick == pick)].team; return np.nan if t.empty else float(c[yr, t.iloc[0]] != c[yr + 1, t.iloc[0]])
def prospects():
    d = picks(); o = {}
    for pos in POS:
        D, _ = L.frame(pos); B = D[D.yr.between(FIRST, LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert B.best_two.notna().all() and B.yr.nunique() == 13, pos
        B["rivals"] = [rivals(d, "RB" if pos == "RB" else pos, y, p) for y, p in zip(B.yr, B.pick)]; o[pos] = B
    return o
def noise():
    """how far a B2S would move if the same seasons were played again: the spread between a man's own games, as a line on his average, over the games a counted season usually has (2011-2023, weeks 1-17, 7+ games)"""
    o = {}; W = pd.concat([pd.read_csv(os.path.join(RAW, f"stats_player_week_{y}.csv"), low_memory=False, usecols=["season", "week", "season_type", "player_id", "position", "fantasy_points_ppr", "receptions", "passing_tds"]) for y in range(FIRST, LAST + 1)]); W = W[(W.season_type == "REG") & (W.week <= 17)]
    for pos in ("QB", "WR", "TE"):
        w = W[W.position == pos]; w = w.assign(p=w.fantasy_points_ppr + (w.receptions * .5 if pos == "TE" else 0) + (w.passing_tds * 2 if pos == "QB" else 0)); g = w.groupby(["season", "player_id"]).p.agg(["mean", "var", "size"]); g = g[g["size"] >= 7]; b = np.polyfit(g["mean"], g["var"], 1); n = g["size"].mean(); k = 1 if pos == "QB" else 2
        o[pos] = lambda x, b=b, n=n, k=k: np.sqrt(np.maximum(b[1] + b[0] * np.maximum(x, 0), 1.) / (n * k))
    return o


# ---- the prospect form with classes that count more or less, and with results that may be between 0 and 1
def form(pos, T, Q, marks, w=None, soft=None):
    """live_on_b2s.odds, label "two", with a weight a man (w) and, WR TE QB, results between 0 and 1 (soft). Without either it is that function to the last digit (selftest)"""
    X, Y = np.stack(T.X.values), np.stack(Q.X.values); b = T.best_two.values; w = np.ones(len(T)) if w is None else w
    if pos == "RB":
        yr, z = T.yr.values, np.log1p(b)
        def sc(a, x, ww): s = RT.zfit(a[0]); return Ridge(alpha=5).fit(RT.zapp(a[0], s), a[1], sample_weight=ww).predict(RT.zapp(x, s))
        inner = np.zeros(len(T)); [inner.__setitem__(yr == c, sc((X[yr != c], z[yr != c]), X[yr == c], w[yr != c])) for c in np.unique(yr)]; st = sc((X, z), Y, w)
        return np.minimum.accumulate(np.column_stack([LogisticRegression(C=1.0).fit(inner[:, None], (b >= k - 1e-9).astype(int), sample_weight=w).predict_proba(st[:, None])[:, 1] for k in marks]), 1)
    P = []
    for j, k in enumerate(marks):
        y = (b >= k - 1e-9) * 1.0; c = [0, 1] if pos == "TE" and k <= 12 else list(range(X.shape[1])); s = RT.zfit(X[:, c]); M = LogisticRegression(C=.2 if pos == "WR" else .3, max_iter=2000); x, q = RT.zapp(X[:, c], s), RT.zapp(Y[:, c], s)
        if not y.any(): P.append(np.zeros(len(Y))); continue
        if soft is None: P.append(M.fit(x, y, sample_weight=w).predict_proba(q)[:, 1]); continue
        h = soft[:, j]; M.fit(np.vstack([x, x]), np.r_[np.ones(len(x)), np.zeros(len(x))], sample_weight=np.r_[w * h, w * (1 - h)]); f, g = M.decision_function(x), M.decision_function(q); lo, hi = -8., 8.      # the level moved so that the odds add up to the real hits
        for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if (w * sig(f + m)).sum() < (w * y).sum() else (lo, m)
        P.append(sig(g + (lo + hi) / 2))
    return np.minimum.accumulate(np.column_stack(P), 1)
def firth(x, y, q):
    """a logistic held back only as much as its own information asks (Firth 1993), then the level put back so that the odds add up to the real hits (Puhr 2017). No strength to choose, and it stays finite when a mark has one hit"""
    X = np.column_stack([np.ones(len(x)), x]); b = np.zeros(X.shape[1])
    for _ in range(200):
        p = sig(X @ b); w = p * (1 - p) + 1e-12; V = np.linalg.pinv(X.T @ (X * w[:, None])); h = w * np.einsum("ij,jk,ik->i", X, V, X); d = np.clip(V @ (X.T @ (y - p + h * (.5 - p))), -2, 2); b = b + d
        if np.abs(d).max() < 1e-8: break
    f, g = X @ b, np.column_stack([np.ones(len(q)), q]) @ b; lo, hi = -8., 8.
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if sig(f + m).sum() < y.sum() else (lo, m)
    return sig(g + (lo + hi) / 2)
def loose(pos, T, Q, marks):
    """the page's form, same inputs, with firth in place of the logistic fits (RB: its points line as it is, firth for the odds read off it)"""
    X, Y = np.stack(T.X.values), np.stack(Q.X.values); b = T.best_two.values; P = []
    if pos == "RB":
        yr, z = T.yr.values, np.log1p(b); n = len(T); al = np.vstack([X, Y]); zz = np.r_[z, np.full(len(Y), np.nan)]; yy = np.r_[yr, Q.yr.values + 1000]; tr = np.arange(len(al)) < n; inner = np.zeros(n)
        for c in np.unique(yr): inner[yr == c] = RT.scores(al, zz, yy, tr & (yy != c), yy == c)[0]
        st = RT.scores(al, zz, yy, tr, ~tr)[0]; mu, sd = inner.mean(), inner.std(); x, q = {None: ((inner - mu) / sd)[:, None]}, {None: ((st - mu) / sd)[:, None]}
    for k in marks:
        y = (b >= k - 1e-9) * 1.0
        if not y.any(): P.append(np.zeros(len(Y))); continue
        if pos == "RB": P.append(firth(x[None], y, q[None])); continue
        c = [0, 1] if pos == "TE" and k <= 12 else list(range(X.shape[1])); s = RT.zfit(X[:, c]); P.append(firth(RT.zapp(X[:, c], s), y, RT.zapp(Y[:, c], s)))
    return np.minimum.accumulate(np.column_stack(P), 1)
def age(yr, at): return .5 ** (np.abs(at - yr) / HALF_LIFE)
def near(b, marks, s): z = np.where(b[:, None] > 0, norm.cdf((b[:, None] - np.array(marks, float)[None]) / s(b)[:, None]), 0.); return z


def splits(yr): return [(c, yr != c) for c in np.unique(yr)]
def walks(yr, start=WALK): return [(c, yr < c) for c in np.unique(yr) if c >= start]


# ---- one number added to odds already there: his log-odds moved by b times the input, one b for every position and mark, never against the filed direction
def nudge(z, x, y, w=None):
    """b <= 0 that fits best, z: log-odds (men x marks), x: the input, y: results"""
    b = 0.
    for _ in range(25): p = sig(z + b * x[:, None]); g = ((y - p) * x[:, None]).sum(); h = (p * (1 - p) * x[:, None] ** 2).sum() + 1e-9; b = b + np.clip(g / h, -1, 1)
    return min(b, 0.)


def prosp_rows(D, looks, S=None):
    """{look: table of pos, class, error of the page's form, error of the new one}; each class by fits that never saw it. `newer` and `near` also walking forward"""
    O = {}; keep = {}
    for pos, B in D.items():
        m, yr, y = L.SIX[pos], B.yr.values, (B.best_two.values[:, None] >= np.array(L.SIX[pos]) - 1e-9) * 1.0
        def run(cuts, new):
            o = np.full((len(B), 2), np.nan)
            for c, a in cuts:
                q = yr == c; T, Q = B[a], B[q]; o[q, 0] = ll(y[q], form(pos, T, Q, m)).mean(1); o[q, 1] = ll(y[q], new(T, Q, c)).mean(1)
            return pd.DataFrame(dict(pos=pos, yr=yr, old=o[:, 0], new=o[:, 1])).dropna()
        if "newer" in looks: f = lambda T, Q, c: form(pos, T, Q, m, w=age(T.yr.values, c)); O.setdefault("newer", []).append(run(walks(yr), f)); O.setdefault("newer_near", []).append(run(splits(yr), f))
        if "near" in looks and pos != "RB": f = lambda T, Q, c: form(pos, T, Q, m, soft=near(T.best_two.values, m, S[pos])); O.setdefault("near", []).append(run(splits(yr), f)); O.setdefault("near_walk", []).append(run(walks(yr), f))
        if "loose" in looks: f = lambda T, Q, c: loose(pos, T, Q, m); O.setdefault("loose", []).append(run(splits(yr), f)); O.setdefault("loose_walk", []).append(run(walks(yr), f))
        if "rivals" in looks:
            z = {}
            for c, a in splits(yr):      # the other classes' odds, each by fits without it and without c; and c's by fits without c
                e = np.zeros((len(B), len(m))); e[yr == c] = form(pos, B[a], B[yr == c], m)
                for j in np.unique(yr[a]): e[yr == j] = form(pos, B[a & (yr != j)], B[yr == j], m)
                z[c] = lgt(e)
            keep[pos] = (z, y, B.rivals.values, yr)
    O = {k: pd.concat(v, ignore_index=True) for k, v in O.items()}
    if "rivals" in looks: O["rivals"] = nudged(keep)[0]; O["_rivals"] = keep
    return O


def nudged(K, deal=None):
    """K: {pos: (log-odds by class held out or one table for all, results, the input, class)}. The input is measured from its position's average in the classes learned on"""
    out, bs = [], []; P = list(K); X = {p: np.nan_to_num(K[p][2].copy(), nan=np.nanmean(K[p][2])) for p in P}
    if deal is not None:
        for p in P: [X[p].__setitem__(K[p][3] == c, deal.permutation(X[p][K[p][3] == c])) for c in np.unique(K[p][3])]
    for c in np.unique(np.concatenate([K[p][3] for p in P])):
        Z, Xc, Y = [], [], []; at = {p: (K[p][0][c] if isinstance(K[p][0], dict) else K[p][0]) for p in P}
        mu = {p: X[p][K[p][3] != c].mean() for p in P}
        for p in P: a = K[p][3] != c; Z.append(at[p][a]); Xc.append(X[p][a] - mu[p]); Y.append(K[p][1][a])
        b = nudge(np.vstack(Z), np.concatenate(Xc), np.vstack(Y)); bs.append(b)
        for p in P: q = K[p][3] == c; out.append(pd.DataFrame(dict(pos=p, yr=c, old=ll(K[p][1][q], sig(at[p][q])).mean(1), new=ll(K[p][1][q], sig(at[p][q] + b * (X[p][q] - mu[p])[:, None])).mean(1))))
    return pd.concat(out, ignore_index=True), bs


# ---- Rookies 2.0 at the end of the rookie year
def rookies():
    d, c = picks(), coaches(); o = {}
    for pos, S in F.SPEC.items():
        R, W = G.load(pos); D0, _ = L.frame(pos); keep = pd.MultiIndex.from_frame(D0[["yr", "pick"]]); R, W = (x[(x.yr <= LEARN) & pd.MultiIndex.from_frame(x[["yr", "pick"]]).isin(keep)].reset_index(drop=True) for x in (R, W)); v = future(pos, R)[1] if (R.yr <= LEARN).all() else None; assert not np.isnan(v).any()
        T = R[["yr", "pick"]].merge(pd.read_csv(os.path.join(BT, "rookies_v2", f"{pos.lower()}_ahead.csv")), on=["yr", "pick"], how="left", validate="1:1"); P = T[[f"e_{r}" for r in S["rungs"]]].values / 100; assert np.isfinite(P).all(), pos
        o[pos] = dict(R=R, W=W, S=S, v=v, yr=R.yr.values, P=P, coach=np.array([newcoach(d, c, y, p) for y, p in zip(R.yr, R.pick)]))
    return o


def blend(D, prior, var, v, yr, S, a, cw):
    """ahead.blend at the season's end, learned on the men in a, with a weight a class. With every weight 1 it is that function (selftest)"""
    E = D[D.k == F.FINAL]; i = D.i.values; w = (1 / np.bincount(i)[i]) * cw[i]; H = np.full((len(D), len(S["rungs"])), np.nan); Y = (v[i][:, None] >= np.array(S["rungs"]) - 1e-9) * 1
    for j in np.unique(yr[a]): b = a & (yr != j); X = A.inputs(D, prior, A.pull(E, var, prior, b)); r, q = b[i], yr[i] == j; H[q] = np.mean([A.fit(f, X[r], v[i][r], w[r], S["rungs"])(X[q]) for f in A.FORMS], 0)
    r = a[i]; st = A.stretch(H[r], Y[r], w[r]); g = A.pull(E, var, prior, a); X = A.inputs(D, prior, g); go = [A.fit(f, X[r], v[i][r], w[r], S["rungs"]) for f in A.FORMS]; return lambda D_, p_: st(np.mean([h(A.inputs(D_, p_, g)) for h in go], 0))


def rook_newer(K, v=None):
    """newer classes counted more, walking forward (classes 2016 on) and with each class left out in turn"""
    O = dict(r_newer=[], r_newer_near=[])
    for pos, Z in K.items():
        R, W, S, yr = Z["R"], Z["W"], Z["S"], Z["yr"]; u = (v or {}).get(pos, Z["v"]); D = A.season(R, W, S, [0, 4, 8, 12, F.FINAL]); var = A.spread(W, R, S); pr = Z.setdefault("prior", A.draft_day(pos, R)); y = (u[:, None] >= np.array(S["rungs"]) - 1e-9) * 1.0; E = D[D.k == F.FINAL]
        for k, cuts in (("r_newer", walks(yr)), ("r_newer_near", splits(yr))):
            for c, a in cuts:
                p0 = pr[c]; q = E[(yr[E.i.values] == c)]; f0, f1 = (blend(D, p0, var, u, yr, S, a, cw) for cw in (np.ones(len(R)), age(yr, c))); O[k].append(pd.DataFrame(dict(pos=pos, yr=c, old=ll(y[q.i.values], f0(q, p0)).mean(1), new=ll(y[q.i.values], f1(q, p0)).mean(1))))
    return {k: pd.concat(x, ignore_index=True) for k, x in O.items()}


# ---- the verdict
def judge(T, seed=135):
    d = (T.new - T.old); g = pd.DataFrame(dict(d=d, yr=T.yr)).groupby("yr").d.agg(["sum", "size"]); n = len(g); W = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), DRAWS); z = (W @ g["sum"].values) / (W @ g["size"].values); t = .1 / LOOKS
    return dict(was=T.old.mean(), d=d.mean(), lo=np.quantile(z, t / 2), hi=np.quantile(z, 1 - t / 2), better=int((g["sum"] < 0).sum()), of=n, each={p: float(d[T.pos == p].mean()) for p in T.pos.unique()})
def dealt(K, seed=9):
    real = nudged(K)[0]; r = (real.new - real.old).mean(); g = np.random.default_rng(seed); return float(np.mean([(lambda t: (t.new - t.old).mean())(nudged(K, g)[0]) <= r for _ in range(DEALS)]))
def rule(j, other=None, luck=None): return bool(j["hi"] < 0 and j["better"] > j["of"] / 2 and max(j["each"].values()) <= WORSE and (other is None or other["d"] < 0) and (luck is None or luck <= .02))
def show(name, j): print(f"  {name:44s} {j['was']:.4f} to {j['was'] + j['d']:.4f}: {j['d']:+.4f} [{j['lo']:+.4f}, {j['hi']:+.4f}], better in {j['better']} of {j['of']}; " + ", ".join(f"{p} {x:+.4f}" for p, x in j["each"].items()), flush=True)


# ---- made-up results
def made(P, six, rng):
    """one result a man from his chances at the six marks"""
    six = np.array(six, float); u = rng.random(len(P)); j = (P > u[:, None]).sum(1); return np.where(j > 0, six[np.clip(j - 1, 0, 5)] + 2 * rng.random(len(P)) * (j > 0), six[0] * np.clip(1 - (u - P[:, 0]) / np.maximum(1 - P[:, 0], 1e-9), 0, .999))
def worlds(look, n):
    rng = np.random.default_rng(7); D = prospects() if not look.startswith("r_") else None; K = rookies() if D is None else None; S = noise() if look == "near" else None; T0 = {p: (loose if look == "loose" else form)(p, B, B, L.SIX[p]) for p, B in D.items()} if D else {p: Z["P"] for p, Z in K.items()}
    def truth(p, kind):
        z = lgt(T0[p]); yr = (D[p].yr if D else pd.Series(K[p]["yr"])).values; x = {"rivals": lambda: D[p].rivals.fillna(0).values, "r_coach": lambda: np.nan_to_num(K[p]["coach"])}.get(look, lambda: None)()
        if kind == "nothing": return sig(z)
        if kind == "flat": return form(p, D[p], D[p], L.SIX[p])      # loose: the page's own, flatter odds are the truth
        if look in ("rivals", "r_coach"): return sig(z - kind * (x - x.mean())[:, None])
        return sig(z + kind * ((yr - 2017) / 6)[:, None])      # newer: the level climbs by 2 x kind from 2011 to 2023
    def once(kind):
        while True:
            try:
                if D:
                    E = {p: B.assign(best_two=made(truth(p, kind), L.SIX[p], rng)) for p, B in D.items()}
                    if look == "near": E = {p: B.assign(best_two=np.maximum(B.best_two + (B.best_two > 0) * (rng.normal(size=len(B)) * (S[p](B.best_two.values) if p in S else 0)), 0)) for p, B in E.items()}
                    O = prosp_rows(E, (look,), S)
                else:
                    V = {p: made(truth(p, kind), K[p]["S"]["rungs"], rng) for p in K}
                    O = rook_newer(K, V) if look == "r_newer" else dict(r_coach=nudged({p: (lgt(Z["P"]), (V[p][:, None] >= np.array(Z["S"]["rungs"]) - 1e-9) * 1.0, Z["coach"], Z["yr"]) for p, Z in K.items()})[0])
                other = {"newer": "newer_near", "near": "near_walk", "loose": "loose_walk", "r_newer": "r_newer_near"}.get(look); j = judge(O[look]); return j, rule(j, judge(O[other]) if other else None)
            except ValueError: pass      # nobody reached a mark: drawn again
    for kind in {"near": ("nothing",), "loose": ("nothing", "flat"), "newer": ("nothing", .3, .6), "r_newer": ("nothing", .6), "rivals": ("nothing", .5, 1.), "r_coach": ("nothing", .3, .6)}[look]:
        V = [once(kind) for _ in range(n)]; print(f"  {look}, world '{kind}': passes {sum(p for _, p in V)} of {n} (the luck check not run here); middle change {np.median([j['d'] for j, _ in V]):+.5f}; range under 0 in {sum(j['hi'] < 0 for j, _ in V)}", flush=True)


def risk(n=60):
    """`loose` in worlds where the true odds are known, so the error is against the truth and not against one roll of it: each man's odds, learned on a made-up result of the other classes, scored on his true odds.
    Three truths: our own flatter odds, the looser ones, and neither: the share of hits in his round at his position, whatever his other numbers"""
    rng = np.random.default_rng(11); D = prospects(); W = {}
    for p, B in D.items():
        m = L.SIX[p]; y = (B.best_two.values[:, None] >= np.array(m) - 1e-9) * 1.0; r = np.minimum(np.searchsorted([32, 64, 105], B.pick.values), 3); all_ = y.mean(0); W[p] = dict(ours=form(p, B, B, m), looser=loose(p, B, B, m), rounds=np.stack([(y[r == k].sum(0) + 2 * all_) / ((r == k).sum() + 2) for k in r]))
    for w in ("ours", "looser", "rounds"):
        d = []
        while len(d) < n:
            try:
                e = {}
                for p, B in D.items():
                    m, P = L.SIX[p], np.minimum.accumulate(W[p][w], 1); A_ = B.assign(best_two=made(P, m, rng)); yr = B.yr.values; x = np.zeros((len(B), 2))
                    for c, a in splits(yr): x[yr == c] = np.column_stack([ll(P[yr == c], f(p, A_[a], A_[yr == c], m)).mean(1) for f in (form, loose)])
                    e[p] = x[:, 1] - x[:, 0]
                d.append([np.concatenate(list(e.values())).mean(), *[v.mean() for v in e.values()]])
            except ValueError: pass
        d = np.array(d); print(f"  the truth is {w}: the looser fit's error is {d[:, 0].mean():+.5f} against the page's, lower in {(d[:, 0] < 0).sum()} of {n} worlds; " + ", ".join(f"{p} {d[:, i + 1].mean():+.5f} ({(d[:, i + 1] < 0).sum()})" for i, p in enumerate(D)), flush=True)


def facts():
    D = prospects(); print("rivals: the draft capital his team put into his position in the two drafts before his and in his own before him (1 = a first overall pick)")
    for p, B in D.items(): x = B.rivals; print(f"  {p}: {len(B)} men, {int(x.isna().sum())} not found, {int((x > 0).sum())} with any, average {x.mean():.2f}, highest {x.max():.2f} ({B.n.where(B.n.notna(), B['name'])[x.idxmax()]}, {B.yr[x.idxmax()]})")
    K = rookies(); print("coach: the head coach of his team's first game the year after isn't the one of his first")
    for p, Z in K.items(): x = Z["coach"]; print(f"  {p}: {len(x)} rookies, {int(np.isnan(x).sum())} not found, {int(np.nansum(x))} with a new coach ({np.nanmean(x):.0%})")
    S = noise(); print("near: how far a B2S would move if played again, at 8, 14 and 20 points: " + "; ".join(f"{p} {', '.join(f'{f(np.array([v]))[0]:.2f}' for v in (8., 14., 20.))}" for p, f in S.items()))


def main():
    D = prospects(); S = noise(); O = prosp_rows(D, ("newer", "near", "rivals"), S); K = rookies(); N = rook_newer(K); C = {p: (lgt(Z["P"]), (Z["v"][:, None] >= np.array(Z["S"]["rungs"]) - 1e-9) * 1.0, Z["coach"], Z["yr"]) for p, Z in K.items()}; co, cb = nudged(C); J = {}
    print(f"Error (log loss, averaged over the position's six marks, every drafted man once), the page's form to the new one; ranges {100 * (1 - .1 / LOOKS):.0f}% from redrawing classes, five looks sharing 10%\n\nProspects 2.0, classes {FIRST}-{LAST}, best two of Years 1-3 (QB best one); " + ", ".join(f"{p} {len(B)}" for p, B in D.items()))
    for k, t in (("newer", f"1. newer classes count more, forward {WALK}-{LAST}"), ("newer_near", "   the same, each class left out"), ("near", "2. near misses, each class left out"), ("near_walk", f"   the same, forward {WALK}-{LAST}"), ("rivals", "3. his team's recent picks at his position")): J[k] = judge(O[k]); show(t, J[k])
    lr = dealt(O["_rivals"]); bs = nudged(O["_rivals"])[1]; print(f"   the push a full first pick's worth gets, class by class: {min(bs):+.2f} to {max(bs):+.2f}; dealt to others in his class and position, as good {lr:.1%} of {DEALS} times")
    print(f"\nRookies 2.0 at the end of the rookie year, classes {FIRST}-{LEARN}, best two of Years 2-4 (QB best one); " + ", ".join(f"{p} {len(Z['yr'])}" for p, Z in K.items()))
    J["coach"] = judge(co); show("4. a new head coach the year after", J["coach"]); lc = dealt(C); print(f"   the push: {min(cb):+.2f} to {max(cb):+.2f}; dealt, as good {lc:.1%} of {DEALS} times")
    for k, t in (("r_newer", f"5. newer classes count more, forward {WALK}-{LEARN}"), ("r_newer_near", "   the same, each class left out")): J[k] = judge(N[k]); show(t, J[k])
    R = dict(newer=rule(J["newer"], J["newer_near"]), near=rule(J["near"], J["near_walk"]), rivals=rule(J["rivals"], luck=lr), coach=rule(J["coach"], luck=lc), r_newer=rule(J["r_newer"], J["r_newer_near"])); print("\nTHE RULE: " + "; ".join(f"{k} {'PASS' if v else 'no pass'}" for k, v in R.items()))


if __name__ == "__main__":
    print(stamp(__file__))
    if "--facts" in sys.argv: facts(); sys.exit()
    if "--risk" in sys.argv: risk(); sys.exit()
    if "--selftest" in sys.argv:
        D = prospects()
        for p, B in D.items(): T, Q = B[B.yr != 2018], B[B.yr == 2018]; a, b = L.odds(p, T, Q, "two", L.SIX[p]), form(p, T, Q, L.SIX[p]); assert np.abs(a - b).max() < 1e-6, (p, np.abs(a - b).max()); c = form(p, T, Q, L.SIX[p], w=age(T.yr.values, 2018)); assert np.abs(a - c).max() > 1e-3, p
        print("the copy of the prospect form is the page's to six places with every class counting the same, and moves when they don't")
        for look in ([x for x in sys.argv[2:] if x[0] != "-" and not x.isdigit()] or ["newer", "near", "rivals", "r_coach", "r_newer"]): worlds(look, int(next((x for x in sys.argv[2:] if x.isdigit()), 40)))
        sys.exit()
    main()
