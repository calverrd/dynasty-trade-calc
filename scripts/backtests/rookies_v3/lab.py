#!/usr/bin/env python3
"""Rookies 2.0: is there anything left in a rookie year? (PLAN.md, filed with this file before any score.) Classes 2011-2023 only.
usage: BASE=<main's checkout> RAW_DIR=<stats_YYYY.csv, ep_YYYY.csv, players.csv> SLOTS=<season, round, pick, team, position of the 2011-2024 drafts, nothing else> python3 lab.py {check|score|shuffle}   (set OMP_NUM_THREADS=1 and VECLIB_MAXIMUM_THREADS=1: without the second, `check` once hung at the four processes)
  check    parity with rookies_v2's filed scores, coverage of the new inputs, made-up signals through the choosing step. Scores no new input
  score    the test, once -> out/run.txt, out/odds.csv
  shuffle  the same choosing and scoring with the new inputs dealt to other rookies of the position, 20 times -> out/shuffle.txt"""
import multiprocessing as mp, os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[1] if len(sys.argv) > 1 else ""; BASE, RAW = (os.path.expanduser(os.environ[k]) for k in ("BASE", "RAW_DIR"))
sys.path.insert(0, os.path.join(BASE, "scripts/backtests/rookies_v2")); import forms as F, grade as G   # noqa: E402  the live tab's own code, from main
POS = ["WR", "RB", "TE", "QB"]; KS = list(range(4, 16)) + [F.FINAL]; WK = [4, 8, 12, F.FINAL]; L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))
SIG = ["late", "xfp", "fd", "share", "mix", "age", "miss"]      # PLAN.md, "The seven"; `comp` is the May version's only
COMP0 = 5.6        # `comp` = COMP0 - ln(pick), never below 0: about the log of the draft's last pick (ln 262 = 5.57), so a late pick is worth 0. Hand-set (NUMBERS N241)
T_KEEP = -1.645    # an input is kept if its gain inside the training classes is this many standard errors (one-sided 5%); a convention, not tuned
LAM = .15          # `late`: PR #4's own recency weight (NUMBERS N235, held on its branch), as filed there
BAGS = 40          # refits averaged; hand-set, for steadiness only (check prints how far 40 is from another 40)


def raw():
    s = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=lambda c: c in ("player_id", "season", "week", "season_type", "team", "position", "fantasy_points_ppr", "receptions", "receiving_yards", "receiving_tds", "rushing_yards", "rushing_tds", "passing_first_downs", "rushing_first_downs", "receiving_first_downs")) for y in range(2011, 2024)]); s = s[s.season_type == "REG"]
    e = pd.concat([pd.read_csv(f"{RAW}/ep_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "total_fantasy_points_exp", "receptions_exp", "pass_touchdown_exp"]) for y in range(2011, 2024)]).dropna(subset=["player_id"]).drop_duplicates(["player_id", "season", "week"])
    s = s.drop_duplicates(["player_id", "season", "week"]).merge(e, on=["player_id", "season", "week"], how="left"); n = lambda c: s[c].fillna(0); s["fd"] = n("passing_first_downs") + n("rushing_first_downs") + n("receiving_first_downs")
    s["recp"] = n("receptions") + .1 * n("receiving_yards") + 6 * n("receiving_tds"); s["rushp"] = .1 * n("rushing_yards") + 6 * n("rushing_tds"); sk = s[s.position.isin(["WR", "RB", "TE", "FB"])]; s["tm"] = s.set_index(["season", "week", "team"]).index.map(sk.groupby(["season", "week", "team"]).fantasy_points_ppr.sum()); return s


def load():
    """{position: (rookies, weeks with each game's new counts, draft-day odds held out twice)}; Years 2-3 of 2024 on are never kept"""
    s = raw(); b = pd.read_csv(f"{RAW}/players.csv", low_memory=False, usecols=["gsis_id", "birth_date"]).dropna().drop_duplicates("gsis_id").set_index("gsis_id").birth_date; d = pd.read_csv(os.path.expanduser(os.environ["SLOTS"])); d["team"] = d.team.replace(TEAM); out = {}
    for p in POS:
        R, W = G.load(p); R, W = R[R.yr <= 2023].copy(), W[W.yr <= 2023].copy(); prior = G.draft_day(p, R); R["prior"] = [prior[c][i] for i, c in enumerate(R.yr)]; W = W.merge(R[["yr", "pick", "gsis"]], on=["yr", "pick"]).merge(s.rename(columns={"player_id": "gsis", "season": "yr"})[["gsis", "yr", "week", "total_fantasy_points_exp", "receptions_exp", "pass_touchdown_exp", "fd", "recp", "rushp", "tm", "team"]], on=["gsis", "yr", "week"], how="left")
        W["xfp"] = W.total_fantasy_points_exp + (.5 * W.receptions_exp if p == "TE" else 2 * W.pass_touchdown_exp if p == "QB" else 0); W["mix"] = W.rushp if p == "QB" else W.recp if p == "RB" else 0.0; W["share"] = 0.0 if p == "QB" else (W.pts / W.tm.clip(lower=1)).clip(0, 1)
        R["age"] = ((pd.to_datetime(R.yr.astype(str) + "-09-01") - pd.to_datetime(R.gsis.map(b))).dt.days / 365.25); R["age"] = R.age.fillna(R.age.median()); R["nx"] = (R.y2 + R.y3) / 2
        last = W.dropna(subset=["team"]).sort_values("k").groupby(["yr", "pick"]).team.last().replace(TEAM); tm = pd.MultiIndex.from_frame(R[["yr", "pick"]]).map(last); q = d[d.position == p].groupby(["season", "team"]).pick.min(); R["comp"] = [max(COMP0 - np.log(q[(y + 1, t)]), 0) if (y + 1, t) in q.index else 0.0 for y, t in zip(R.yr, tm)]
        out[p] = (R.reset_index(drop=True), W, prior)
    return out


def state(R, W, k, S):
    """rookies_v2's after(), and each new count summed over the games that count for his average (WR, RB, TE: healthy; QB: played)"""
    A = F.after(R, W, k, S); w = W if k == F.FINAL else W[W.k <= k]; key = pd.MultiIndex.from_frame(A[["yr", "pick"]]); w = w[w.box.isin(["P"] if S["how"] == "played" else list("PSB"))]; g = w.assign(**{c: w[c].fillna(0) for c in ("xfp", "fd", "share", "mix")}).groupby(["yr", "pick"])
    for c in ("xfp", "fd", "share", "mix"): A["s_" + c] = g[c].sum().reindex(key).fillna(0).values; A["v_" + c] = g[c].var().where(g.size() >= 4).reindex(key).values
    z = w.assign(u=np.exp(-LAM * (w.groupby(["yr", "pick"]).k.transform("max") - w.k))); z["pu"] = z.pts * z.u; q = z.groupby(["yr", "pick"])[["pu", "u"]].sum(); n = g.size().reindex(key).fillna(0).values; A["late"] = np.where(n > 0, (q.pu / q.u).reindex(key).fillna(0).values - g.pts.sum().reindex(key).fillna(0).values / np.maximum(n, 1), 0); A["miss"] = A.gH / A.tg.clip(lower=1); return A


def column(T, Q, c, S):
    """one new input for the training rookies and the graded ones. Per-game counts are pulled toward what draft-day odds say, as his points are (rookies_v2's shown())"""
    if c in ("late", "age", "miss", "comp"): return T[c].values.astype(float), Q[c].values.astype(float)
    if T["s_" + c].abs().sum() == 0: return np.zeros(len(T)), np.zeros(len(Q))
    f = lambda A: A.assign(pts=A["s_" + c], var=A["v_" + c]); return tuple(shown_free(f(T), f(Q), S))


def shown_free(T, Q, S):
    """rookies_v2's shown() with its floor on the spread between rookies (.5 points) scaled to this input's own size"""
    u = max(float((T.pts / T.gP.clip(lower=1)).std()), 1e-9) / max(float(T.ppg.std()), 1e-9); g = lambda A: A.assign(pts=A.pts / u, var=A["var"] / u ** 2); return F.shown(g(T), g(Q), S)


def paths(S, ex=(), what=("main",), gate=None):
    """rookies_v2's paths() with the inputs `ex` beside draft-day odds and points shown, in Year 2's and Year 3's lines and chances. With ex empty it must equal it (check)"""
    if not ex: return F.paths(S, what)
    def f(T, Q):
        cols = [column(T, Q, c, S) for c in ex]; cols = [((a - a.mean()) / (a.std() + 1e-9), (b - a.mean()) / (a.std() + 1e-9)) for a, b in cols if a.std() > 1e-9]
        if not cols: return F.paths(S, what)(T, Q)
        return _paths(S, what, np.column_stack([a for a, _ in cols]), np.column_stack([b for _, b in cols]))(T, Q)
    return f


def _paths(S, what, EX, EY, cols=("y1", "y2", "y3")):
    """rookies_v2/forms.py paths(), line for line, with EX / EY added to X / Y (marked +)"""
    from forms import shown, line, chance, width, thin
    gate = S["gate"]
    def f(T, Q):
        a, b = shown(T, Q, S); n = len(Q); y1, y2, y3 = (T[c].values.astype(float) for c in cols); p1, p2, p3 = y1 > 0, y2 > 0, y3 > 0; X, Y = np.column_stack([T.prior.values, a, EX]), np.column_stack([Q.prior.values, b, EY]); over_ = Q.left.values.max() == 0      # +
        if over_: d1, w1 = Q[cols[0]].values.astype(float)[:, None], np.ones((n, 1))
        else:
            Z = lambda A, t: np.column_stack([A.prior.values, t, A.ppg.values]); m1 = line(Z(T, a)[p1], y1[p1]); e1 = y1[p1] - m1(Z(T, a)[p1]); s1 = width(m1(Z(T, a)[p1]), e1, .3); r1 = thin(e1 / s1(m1(Z(T, a)[p1]))); q1 = m1(Z(Q, b)); u = lambda A: ((A.gP < gate) & (A.gP + A.left >= gate)).values
            Gm = lambda A, t: np.column_stack([t, A.gP.values, A.on.values]); g1 = np.where(Q.gP.values >= gate, 1.0, 0.0)
            if u(T).any() and u(Q).any(): g1[u(Q)] = chance(Gm(T, a)[u(T)], p1[u(T)])(Gm(Q, b)[u(Q)])
            d1 = np.column_stack([np.zeros(n), np.maximum(q1[:, None] + s1(q1)[:, None] * r1[None], .1)]); w1 = np.column_stack([1 - g1, np.repeat(g1[:, None] / len(r1), len(r1), 1)])
        c = lambda A, v: np.column_stack([A, v, v > 0]); h1 = d1.shape[1]; X2 = c(X, y1); go2 = chance(X2, p2); m2 = line(X2[p2], y2[p2]); e2 = y2[p2] - m2(X2[p2]); s2 = width(m2(X2[p2]), e2, 1.5); r2 = thin(e2 / s2(m2(X2[p2])))
        X3 = c(X2, y2); go3 = chance(X3, p3); m3 = line(X3[p3], y3[p3]); e3 = y3[p3] - m3(X3[p3]); s3 = width(m3(X3[p3]), e3, 1.5); r3 = np.sort(e3 / s3(m3(X3[p3])))
        Y2 = c(np.repeat(Y, h1, 0), d1.ravel()); q2, g2 = m2(Y2), go2(Y2); h2 = len(r2) + 1; d2 = np.column_stack([np.zeros(n * h1), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], .1)]); w2 = np.column_stack([1 - g2, np.repeat(g2[:, None] / len(r2), len(r2), 1)]) * w1.ravel()[:, None]
        V = c(np.repeat(Y2, h2, 0), d2.ravel()); g3, q3 = go3(V).reshape(-1, h2), m3(V).reshape(-1, h2); t3 = s3(q3); over = lambda need: np.where(need <= .1, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3)))
        one = d1.ravel()[:, None]; hi, lo = np.maximum(one, d2), np.minimum(one, d2); out = {}; add = lambda P: (w2 * P).sum(1).reshape(n, h1).sum(1)
        for w in what:
            z = ("two" if S["kind"] == "two" else "one") if w == "main" else ("next_two" if S["kind"] == "two" else "next_one"); P = []
            for r in S["rungs"]: r -= 1e-9; P.append(add(np.where(hi + lo >= 2 * r, 1.0, over(2 * r - hi)) if z == "two" else np.where(hi >= r, 1.0, over(r)) if z == "one" else over(2 * r - d2) if z == "next_two" else np.where(d2 >= r, 1.0, over(r))))
            out[w] = np.minimum.accumulate(np.column_stack(P), 1)
        return out
    return f


def bagged(S, ex=(), B=BAGS, seed=7, what=("main",)):
    """the same model fit on B redraws of the training rookies, the odds averaged: 13 classes can't pin its lines down, and one fit speaks as if they did"""
    f = paths(S, ex, what)
    def g(T, Q):
        r = np.random.default_rng(seed); o = [f(T.iloc[r.integers(0, len(T), len(T))], Q) for _ in range(B)]; return {k: np.mean([x[k] for x in o], 0) for k in o[0]}
    return g


def gains(D, A, c, cand):
    """inside the classes other than c: how much each input takes off the squared miss of a straight line on his average of Years 2 and 3 (a season that doesn't count = 0), in units of the position's mark; 2+ games; every rookie once, all positions together.
    Each class is scored by a line fit without it. Returns {input: gain in standard errors}, the errors by class"""
    d = {s: [] for s in cand}
    for p in POS:
        S = F.SPEC[p]; B = A[p][F.FINAL].assign(prior=D[p][2][c]); B = B[(B.yr != c) & (B.gP >= 2)]
        for j in sorted(B.yr.unique()):
            T, Q = B[B.yr != j], B[B.yr == j]; a, b = F.shown(T, Q, S); X, Y = np.column_stack([T.prior, a, T.y1, T.y1 > 0]).astype(float), np.column_stack([Q.prior, b, Q.y1, Q.y1 > 0]).astype(float); t = T.nx.values / S["head"]; y = Q.nx.values / S["head"]; e0 = (F.line(X, t)(Y) - y) ** 2
            for s in cand: u, v = column(T, Q, s, S); d[s].append(pd.DataFrame(dict(j=j, d=(e0 * 0 if u.std() < 1e-9 else (F.line(np.column_stack([X, u]), t)(np.column_stack([Y, v])) - y) ** 2 - e0))))
    out = {}
    for s in cand: z = pd.concat(d[s]); m = z.d.mean(); k = z.assign(r=z.d - m).groupby("j").r.sum().values; se = np.sqrt((k ** 2).sum() * len(k) / (len(k) - 1)) / len(z); out[s] = (m / se if se > 0 else 0.0)
    return out


def chosen(D, A, cand, classes=range(2011, 2024)):
    t = {c: gains(D, A, c, cand) for c in classes}; return {c: tuple(s for s in cand if t[c][s] <= T_KEEP) for c in t}, t


def held(A, prior, make, pick):
    """each class by a fit without it, on the inputs chosen without it"""
    out = np.zeros((len(A), 6))
    for c in sorted(A.yr.unique()): B = A.assign(prior=prior[c]); m = (A.yr == c).values; out[m] = make(pick.get(c, ()))(B[~m], B[m])["main"]
    return out


def each(D, A, f, pick):
    """held() at every position and week in WK, one process a position"""
    global _job; _job = lambda p: {k: held(A[p][k], D[p][2], lambda ex: f(F.SPEC[p], ex), pick) for k in WK}
    with mp.get_context("fork").Pool(4) as o: return dict(zip(POS, o.map(_run, POS)))


def _run(p): return _job(p)


def today(D, A, ks):
    """ks must be all of KS: the live model is one fit over every week. What the tab shows: 2.0's own form at WR and TE, the live rookie model converted at RB and QB, a finished 20+ rookie year marked done"""
    O = {}
    for p in POS:
        S = F.SPEC[p]
        if p in ("WR", "TE"): O[p] = {k: held(A[p][k], D[p][2], lambda ex: F.paths(S), {}) for k in ks}
        else:
            live = F.pooled(A[p], S, "hit", D[p][2]); O[p] = {k: live[k].copy() for k in ks}
            if p == "QB": O[p][F.FINAL] = np.where(A[p][F.FINAL].y1.values[:, None] >= np.array(S["rungs"]) - 1e-9, np.where(np.isnan(live[F.FINAL]), np.nan, 1.0), live[F.FINAL])
    return O


def table(D, A, P, k):
    """one row a rookie with 2+ games: class, position, the answer, his error at the hit mark and over the ladder"""
    o = []
    for p in POS:
        S = F.SPEC[p]; j = S["rungs"].index(S["head"]); a = A[p][k]; q = P[p][k]; v = a.hit.values.astype(float); y = (v >= S["head"] - 1e-9).astype(int); m = (a.gP >= 2).values; o.append(pd.DataFrame(dict(pos=p, i=np.arange(len(a)), yr=a.yr.values, y=y, open=~((p == "QB") & (a.y1.values >= S["head"] - 1e-9)), p=q[:, j], ll=F.ll(y, q[:, j]), rps=F.rps(v, q, S["rungs"])))[m])
    return pd.concat(o, ignore_index=True)


def against(D, A, P, Q, name, ks=WK, al=.025):
    a, b = table(D, A, P, F.FINAL), table(D, A, Q, F.FINAL); ok = b.p.notna() & a.p.notna(); a, b = a[ok], b[ok]; d = (a.ll - b.ll).values; yr = a.yr.values; lo, hi = F.boot(d, yr, al); c = pd.Series(d).groupby(yr).sum(); r = (a.rps - b.rps).values; rl, rh = F.boot(r, yr, al); by = {p: float(d[(a.pos == p).values].mean()) for p in POS}; rb = {p: float(r[(a.pos == p).values].mean()) for p in POS}
    say(f"\n{name}\n  season end, {len(d)} rookies with 2+ games, {int(a.y.sum())} hits: error {b.ll.mean():.4f} -> {a.ll.mean():.4f}, {d.mean():+.4f} [{100 - 200 * al:.0f}% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes; without its best class {d[yr != c.idxmin()].mean():+.4f}; ladder {r.mean():+.4f} [{rl:+.4f}, {rh:+.4f}]")
    say("  by position, hit mark (ladder): " + "  ".join(f"{p} {by[p]:+.4f} ({rb[p]:+.4f})" for p in POS)); wk = np.nan
    if len(ks) > 1:
        z = []
        for k in ks: s, t = table(D, A, P, k), table(D, A, Q, k); z.append(pd.DataFrame(dict(pos=s.pos, i=s.i, yr=s.yr, d=s.ll - t.ll)).dropna())
        z = pd.concat(z).groupby(["pos", "i", "yr"]).d.mean().reset_index(); wk = float(z.d.mean()); wl, wh = F.boot(z.d.values, z.yr.values, al); say(f"  After team games 4, 8 and 12 and at season end, every rookie once: {wk:+.4f} [{wl:+.4f}, {wh:+.4f}]")
    o = a.open.values; say(f"  answer still open at season end ({o.sum()}): {d[o].mean():+.4f}; at 75% and up, before: " + "; ".join(f"{n} said {100 * x.p[o & (x.p >= .75)].mean():.0f}%, {int(x.y[o & (x.p >= .75)].sum())} of {int((o & (x.p >= .75)).sum())} hit" for n, x in (("old", b), ("new", a)))); return dict(d=d.mean(), lo=lo, hi=hi, up=int((c < 0).sum()), n=len(c), by=by, rps=r.mean(), wk=wk)


def verdict(z):
    return {"1 at least 0.005 lower at the hit mark, range below 0": z["d"] <= -.005 and z["hi"] < 0, "2 better in more than half the classes": z["up"] > z["n"] / 2, "3 lower after games 4, 8, 12 and at the end, averaged": not z["wk"] >= 0, "4 no position worse by more than 0.005": max(z["by"].values()) <= .005, "5 the ladder of marks lower": z["rps"] < 0}


def shuffled(A, seed):
    """the new inputs dealt to another rookie of the same position, whole rows; draft-day odds, points and Years 1-3 stay"""
    r = np.random.default_rng(seed); c = [x for x in A["WR"][F.FINAL].columns if x[:2] in ("s_", "v_")] + ["late", "age", "miss", "comp"]; o = {}
    for p in POS: i = r.permutation(len(A[p][F.FINAL])); o[p] = {F.FINAL: A[p][F.FINAL].assign(**{x: A[p][F.FINAL][x].values[i] for x in c})}
    return o


TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "RAM": "LA", "JAC": "JAX", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}


def main():
    D = load(); A = {p: {k: state(D[p][0], D[p][1], k, F.SPEC[p]) for k in ([F.FINAL] if MODE == "shuffle" else KS)} for p in POS}; one = [F.FINAL]
    if MODE == "check":
        own = {p: {k: held(A[p][k], D[p][2], lambda ex, p=p: F.paths(F.SPEC[p]), {}) for k in one} for p in POS}
        for p, want in zip(POS, (.1653, .2919, None, .3846)):
            t = table(D, A, own, F.FINAL); g = t[t.pos == p].ll.mean(); say(f"{p}: 2.0's own form {g:.4f}" + (f" (filed {want})" if want else " (all 138; the filed .2592 is on 118)")); assert want is None or abs(g - want) < 6e-5
            S = F.SPEC[p]
            for k in (F.FINAL, 4, 8, 15): a = A[p][k]; m = (a.yr == 2017).values; B = a.assign(prior=D[p][2][2017]); z = np.zeros((len(a), 1)); gap = np.abs(_paths(S, ("main",), z[~m], z[m])(B[~m], B[m])["main"] - F.paths(S)(B[~m], B[m])["main"]).max(); assert gap < 1e-9, (p, k, gap)
            a = A[p][F.FINAL]; m = (a.gP >= 2); W = D[p][1]; pl = W[W.box == "P"]; say(f"   expected points on {pl.total_fantasy_points_exp.notna().mean():.1%} of games played; age on {D[p][0].gsis.notna().mean():.0%}; per game, 2+ games: " + ", ".join(f"{c} {(a['s_' + c] / a.gP.clip(lower=1))[m].mean():.2f}" for c in ("xfp", "fd", "share", "mix")) + f"; late {a.late[m].mean():+.2f} (sd {a.late[m].std():.2f}); miss {a.miss[m].mean():.2f}; comp above 0 for {(a.comp[m] > 0).mean():.0%}")
        t = table(D, A, today(D, A, KS), F.FINAL); say("today's tab: " + ", ".join(f"{p} {t[(t.pos == p) & t.p.notna()].ll.mean():.4f}" for p in POS) + " (filed: RB .2885, QB .3686 with a finished 20+ year marked done)"); assert abs(t[t.pos == "RB"].ll.mean() - .2885) < 6e-5 and abs(t[t.pos == "QB"].ll.mean() - .3686) < 6e-5
        r = np.random.default_rng(1)
        for lab, noise in (("a made-up input that knows half of Years 2-3", False), ("pure noise", True)):
            X = {p: {F.FINAL: A[p][F.FINAL].assign(late=r.normal(size=len(A[p][F.FINAL])) if noise else .5 * A[p][F.FINAL].nx + r.normal(size=len(A[p][F.FINAL])) * 2)} for p in POS}; g = chosen(D, X, ["late"], [2015, 2020])[1]; say(f"the choosing step on {lab}: " + ", ".join(f"{v['late']:+.1f} standard errors" for v in g.values())); assert noise or all(v["late"] < -3 for v in g.values())
        q = each(D, {p: A[p] for p in POS}, lambda S, ex: F.paths(S), {}); assert max(np.abs(q[p][F.FINAL] - own[p][F.FINAL]).max() for p in POS) == 0; say("four processes give the same odds as one"); S = F.SPEC["TE"]; z = held(A["TE"][F.FINAL], D["TE"][2], lambda ex: paths(S, ex), {c: ("late",) for c in range(2011, 2024)}); assert (np.abs(z - own["TE"][F.FINAL]) > 1e-6).mean() > .5; say("an added input moves most odds")
        n = {}
        for sd in (7, 8): n[sd] = held(A["RB"][F.FINAL], D["RB"][2], lambda ex: bagged(F.SPEC["RB"], ex, seed=sd), {})
        say(f"40 refits against another 40, RB, all marks: {100 * np.abs(n[7] - n[8]).mean():.2f} points apart on average, {100 * np.abs(n[7] - n[8]).max():.1f} at most"); open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    if MODE == "shuffle":
        own = {p: {F.FINAL: held(A[p][F.FINAL], D[p][2], lambda ex, p=p: F.paths(F.SPEC[p]), {})} for p in POS}; say(f"# The choosing and scoring steps on dealt-out inputs, 20 deals, season end, against 2.0's own form; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}"); g = []
        for sd in range(20):
            X = shuffled(A, 100 + sd); pick, _ = chosen(D, X, SIG); P = {p: {F.FINAL: held(X[p][F.FINAL], D[p][2], lambda ex, p=p: paths(F.SPEC[p], ex), pick)} for p in POS}; d = (table(D, X, P, F.FINAL).ll - table(D, A, own, F.FINAL).ll).mean(); g.append(d); say(f"  deal {sd + 1}: {d:+.4f}, inputs kept {sum(len(v) for v in pick.values())} of {7 * 13}")
        say(f"best of 20 {min(g):+.4f}, average {np.mean(g):+.4f}"); open(os.path.join(HERE, "out", "shuffle.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    say(f"# Rookies 2.0, what is left in a rookie year; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; classes 2011-2023 (13), each by a fit and a choice of inputs made without it; log loss at the hit mark, lower is better; point differences, ranges by redrawing classes")
    pick, t = chosen(D, A, SIG); say("\n## The choosing step: each input's gain inside the other twelve classes, in standard errors (kept at -1.645 or lower)\nclass left out  " + "  ".join(f"{s:>6s}" for s in SIG) + "   kept"); [say(f"{c}            " + "  ".join(f"{t[c][s]:+6.1f}" for s in SIG) + "   " + (", ".join(pick[c]) or "none")) for c in t]
    T = today(D, A, KS); mk = lambda f, pk: each(D, A, f, pk); own = mk(lambda S, ex: F.paths(S), {}); inp = mk(paths, pick); bag = mk(bagged, {}); both = mk(bagged, pick)
    say("\n## The test"); z = against(D, A, both, T, "New (chosen inputs, 40 refits averaged) against what the tab shows today", al=.0125); v = verdict(z); [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES 1-5; rule 6 is the shuffles" if all(v.values()) else "DOES NOT PASS"))
    say("\n## The parts, against 2.0's own form at all four positions (they explain; no verdict)"); against(D, A, inp, own, "the chosen inputs alone"); against(D, A, bag, own, "40 refits averaged, no new input"); against(D, A, both, own, "both"); against(D, A, own, T, "2.0's own form against what the tab shows"); against(D, A, bag, T, "40 refits averaged against what the tab shows")
    say("\n## The May version: the choosing step told one more thing, the best pick his team spends on his position in the next draft. Season end only"); p2, t2 = chosen(D, A, ["comp"]); say("comp, in standard errors by class left out: " + " ".join(f"{t2[c]['comp']:+.1f}" for c in t2)); mb = {p: {F.FINAL: held(A[p][F.FINAL], D[p][2], lambda ex, p=p: bagged(F.SPEC[p], tuple(ex)), {c: pick[c] + p2[c] for c in pick})} for p in POS}; z2 = against(D, A, mb, both, "with it against the new model without it", ks=one, al=.0125); say("  => " + ("kept" if z2["d"] <= -.003 and z2["hi"] < 0 else "no"))
    say("\n## January items, reports only"); rec = {p: {k: held(A[p][k], D[p][2], lambda ex, p=p: paths(F.SPEC[p], ("late",)), {}) for k in WK} for p in POS}; against(D, A, rec, own, "late-season weight as an added input at every position, unchosen (PR #4's idea in another form)")
    for p in POS:
        S = F.SPEC[p]; o = dict(S, how="played" if S["how"] == "healthy" else "healthy"); AA = {F.FINAL: F.after(D[p][0], D[p][1], F.FINAL, o)}; q = held(AA[F.FINAL], D[p][2], lambda ex: F.paths(o), {}); j = S["rungs"].index(S["head"]); a = A[p][F.FINAL]; m = (a.gP >= 2).values; y = (a.hit >= S["head"] - 1e-9).astype(int).values; d = (F.ll(y, own[p][F.FINAL][:, j]) - F.ll(y, q[:, j]))[m]; lo, hi = F.boot(d, a.yr.values[m]); say(f"  R80, {p}: the shipped {S['how']} game against the other way of counting, on 2011-2023: {d.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}]")
    j = {p: F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]) for p in POS}; pd.concat([pd.DataFrame(dict(pos=p, name=D[p][0].name, yr=D[p][0].yr, games=A[p][F.FINAL].gP, hit=D[p][0].hit, today=T[p][F.FINAL][:, j[p]], own=own[p][F.FINAL][:, j[p]], inputs=inp[p][F.FINAL][:, j[p]], bag=bag[p][F.FINAL][:, j[p]], new=both[p][F.FINAL][:, j[p]])) for p in POS]).round(4).to_csv(os.path.join(HERE, "out", "odds.csv"), index=False)
    open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score", "shuffle") else sys.exit(__doc__)
