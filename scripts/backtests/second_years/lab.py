#!/usr/bin/env python3
"""J154: can second-year seasons teach Rookies 2.0 how much a season tells? PLAN.md has the plan and the pass rule.

    python3 lab.py --prep ROWS RAW     # what goes in: each man's odds before his second year (held out), and Years 3-5. ROWS: y24_update/build.py's rows.csv. Scores nothing
    python3 lab.py --check             # the copy of the page's form is the page's, and the new one is not
    python3 lab.py --trial WORLD N     # made-up results only
    python3 lab.py --run > out/run.txt # once
"""
import os, sys, warnings
for k_ in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k_, "1")
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "own_ideas")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import lab as X; sys.argv = ARGS      # own_ideas/lab.py: the finished classes as the page has them
from stamp import stamp                     # noqa: E402
from nextup import pairs                    # noqa: E402
from sklearn.linear_model import LogisticRegression      # noqa: E402
A, F, G = X.A, X.F, X.G; KEEP = os.path.expanduser("~/y24_lab/second_years.pkl"); KS = [0, 4, 8, 12, F.FINAL]; AT = KS[1:]; WORKERS = 4
LAST = 2021             # the newest class whose Years 3 to 5 are finished (2023-2025)
WEIGHT = 1.0            # a second-year season counts as much as a rookie's. Not fitted, no other tried
ENDS = .005, .995       # one look on classes that have had many: a 99% range
LEAST = .002            # about 1% of the page's error (0.2166 at the season's end). Smaller isn't worth a second table of seasons to keep up
worth = lambda P, m: F.lgt(P @ np.r_[m[0], np.diff(m)] / m[-1])      # the odds as one number, as ahead.draft_day makes it


def best(S, Y): a = np.sort(Y, 1); return a[:, -1] if S["kind"] == "one" else a[:, -2:].mean(1)


def design(Z, second): s = np.full(len(Z), float(second)); return np.column_stack([Z, s, s * Z[:, 4]])      # a level of their own for second-year men, at the start of the season and at its end


def fit(form, X_, v, w, rungs):
    """ahead.fit with the two columns for second-year men. Without such men they are zero and it is ahead.fit (--check)"""
    if form == "points":
        c = [0, 1, 2, 3, 4, 9, 10]; B_ = X_[:, c]; mu, sd = np.average(B_, axis=0, weights=w), B_.std(0) + 1e-9; Z = lambda B: np.column_stack([np.ones(len(B)), (B[:, c] - mu) / sd]); z = Z(X_) * w[:, None]; b = np.linalg.solve(z.T @ Z(X_) + np.diag([0.0] + [1.0] * 7), z.T @ v); m = Z(X_) @ b; U = lambda q, B: np.column_stack([np.ones(len(q)), q, B[:, 4]]); u = U(m, X_)
        k = np.linalg.solve((u * w[:, None]).T @ u + 1e-6 * np.eye(3), (u * w[:, None]).T @ (np.abs(v - m) * 1.2533)); s = lambda q, B: np.maximum(U(q, B) @ k, 1.0); e = (v - m) / s(m, X_); o = np.argsort(e); cw = np.cumsum(w[o]) / w.sum(); e = e[o][np.minimum(np.searchsorted(cw, (np.arange(200) + .5) / 200), len(e) - 1)]
        def f(B): q = Z(B) @ b; h = s(q, B); return np.column_stack([1 - np.searchsorted(e, (r - 1e-9 - q) / h) / 200 for r in rungs])
        return f
    q = ([0, 7, 2, 8, 4, 5, 6] if form == "raw" else [0, 1, 2, 3, 4, 5] + ([6] if form == "three" else [])) + [9, 10]; z = F.z_(X_[:, q]); M = [(lambda y: LogisticRegression(C=A.STRENGTH, max_iter=2000).fit(z(X_[:, q]), y, sample_weight=w) if y.sum() else None)((v >= r - 1e-9).astype(int)) for r in rungs]
    return lambda B: np.minimum.accumulate(np.column_stack([m.predict_proba(z(B[:, q]))[:, 1] if m else np.full(len(B), .001) for m in M]), 1)


def odds(Z, c, v, v2, borrow):
    """a class by fits that never saw it, its men's second years included: ahead.blend, and with second-year seasons among the rows it learns from. Returns the odds of class c's rookies, in the order of their rows"""
    S, yr, D, D2 = Z["S"], Z["yr"], Z["D"], Z["D2"]; E, E2 = D[D.k == F.FINAL], D2[D2.k == F.FINAL]; pr, pr2 = Z["prior"][c], Z["before"][c]; i, i2 = D.i.values, D2.i.values; w = 1 / np.bincount(i)[i]; w2 = WEIGHT / np.bincount(i2)[i2]; m = np.array(S["rungs"]); a, a2 = yr != c, (yr != c) & (yr <= LAST)
    def learn(b, b2):
        g = A.pull(E, Z["var"], pr, b); mine = lambda rows: design(A.inputs(D[rows], pr, g), 0); r = b[i]; x, y, k = mine(r), v[i][r], w[r]
        if borrow: g2 = A.pull(E2, Z["var2"], pr2, b2); r2 = b2[i2]; x, y, k = np.vstack([x, design(A.inputs(D2[r2], pr2, g2), 1)]), np.r_[y, v2[i2][r2]], np.r_[k, w2[r2]]
        M = [fit(f, x, y, k, S["rungs"]) for f in A.FORMS]; return lambda rows: np.mean([h(mine(rows)) for h in M], 0)
    H = np.full((len(D), len(m)), np.nan)
    for j in np.unique(yr[a]): q = yr[i] == j; H[q] = learn(a & (yr != j), a2 & (yr != j))(q)
    r = a[i]; st = A.stretch(H[r], (v[i][r][:, None] >= m - 1e-9) * 1, w[r]); return st(learn(a, a2)(yr[i] == c))


# ---- what goes in
def before(job):
    """Rookies 2.0 at the end of the rookie year for class m, learned without m and without c: what was expected of a man going into his second year, for the fits that leave c out"""
    p, c, m = job; Z = DATA[p]; no = tuple({c, m}); f, *_ = A.blend(Z["D"], Z["prior"][m], Z["var"], Z["v"], Z["yr"], Z["S"], no, p); q = (Z["yr"][Z["D"].i.values] == m) & (Z["D"].k.values == F.FINAL); return p, c, m, worth(f(Z["D"][q], Z["prior"][m]), np.array(Z["S"]["rungs"]))


DATA = {}
def take(d): DATA.update(d)


def seasons(raw, Q):
    """points a game of Years 1 to 5 by the season rule the page's files have today (a game is a week with a stat line; January's rebuild counts snaps, for both arms alike). Years 1 to 4 have to be the page's"""
    T, S_ = {}, {}; y4 = pd.read_csv(os.path.join(BT, "rookies_v2", "year4.csv"))
    for y in range(2011, LAST + 5): s = pd.read_csv(os.path.join(raw, f"nfl_week_{y}.csv"), low_memory=False, usecols=["player_id", "season", "week", "season_type", "receptions", "passing_tds", "fantasy_points_ppr"]); S_[y] = s[s.season_type == "REG"].fillna(0)
    for p, Z in Q.items():
        R, t = Z["R"], {}
        for y, s in S_.items(): g = s[s.player_id.isin(R.gsis) & ((s.week <= 17) | (p == "QB"))].assign(p=lambda d: d.fantasy_points_ppr + (.5 * d.receptions if p == "TE" else 2 * d.passing_tds if p == "QB" else 0)).groupby("player_id").agg(n=("week", "nunique"), p=("p", "sum")); t.update({(i, y): a / n for i, n, a in g.itertuples() if n >= Z["S"]["gate"]})
        Y = np.array([[t.get((i, c + k), 0.0) for k in range(5)] for i, c in zip(R.gsis, R.yr)]); want = np.column_stack([R[["y1", "y2", "y3"]].values.astype(float), R[["yr", "pick"]].merge(y4[y4.pos == p], on=["yr", "pick"], how="left", validate="1:1").y4.values]); gap = np.abs(Y[:, :4] - want).max(); assert gap < 2e-3, (p, gap)
        Z["v2"] = np.where(R.yr <= LAST, best(Z["S"], Y[:, 2:]), np.nan); T[p] = float(gap)
    return T


def prep(rows, raw):
    Q = X.rookies(); gap = seasons(raw, Q); B = pd.read_csv(rows)
    for p, Z in Q.items():
        R, S = Z["R"], Z["S"]; Z["D"], Z["var"], Z["prior"] = A.season(R, Z["W"], S, KS), A.spread(Z["W"], R, S), A.draft_day(p, R)
        N = R.assign(yr=R.yr + 1); b = B[(B.pos == p) & (B.s == 2)].assign(yr=lambda d: d.yr + 1); Z["D2"], Z["var2"] = A.season(N, b, S, KS), A.spread(b, N, S); Z["before"] = {int(c): np.zeros(len(R)) for c in np.unique(Z["yr"])}      # a year on, so that a season from 2021 has its 17 games
        W1 = B[(B.pos == p) & (B.s == 1)]; one = A.season(R, W1, S, KS); assert np.abs(one.pts.values - Z["D"].pts.values).max() < .02 and (one.n.values == Z["D"].n.values).all(), f"{p}: the rows file's Year 1 isn't the page's"
    J = [(p, int(c), int(m)) for p, Z in Q.items() for c in np.unique(Z["yr"]) for m in np.unique(Z["yr"]) if c == m or m <= LAST]; J = [j for j in J if j[1] <= j[2] or j[1] > LAST]; done = {}
    J = sorted({(p, *s) for p, c, m in J for s in ((c, m), (m, c)) if s[1] <= LAST})
    with ProcessPoolExecutor(WORKERS, initializer=take, initargs=(Q,)) as ex:
        for p, c, m, x in ex.map(before, J, chunksize=4): Q[p]["before"][c][Q[p]["yr"] == m] = x; done[(p, c, m)] = 1
    pd.to_pickle(Q, KEEP); print(f"{len(done)} sets of odds before the second year; Years 1 to 4 are the page's, largest gap {max(gap.values())}"); [print(f"  {p}: {len(Z['yr'])} rookies of 2011-{Z['yr'].max()}, {(Z['yr'] <= LAST).sum()} second years with Years 3-5 finished, {int((Z['D2'][Z['D2'].k == F.FINAL].n.values[Z['yr'] <= LAST] > 0).sum())} of them with a game") for p, Z in Q.items()]


# ---- the score
def task(a): p, c, borrow, v, v2 = a; Z = DATA[p]; return p, c, borrow, odds(Z, c, Z["v"] if v is None else v, Z["v2"] if v2 is None else v2, borrow)
def held(Q, ex, made=None):
    """{position: one row a man and moment, with the error of the page's form (now) and of the new one (new), and each one's score for the order}"""
    made = made or {p: (None, None) for p in Q}; O = {p: {b: np.full((len(Z["D"]), 6), np.nan) for b in (0, 1)} for p, Z in Q.items()}
    for p, c, b, P in ex.map(task, [(p, c, b, *made[p]) for p, Z in Q.items() for c in np.unique(Z["yr"]) for b in (0, 1)]): O[p][b][Q[p]["yr"][Q[p]["D"].i.values] == c] = P
    T = []
    for p, Z in Q.items(): i = Z["D"].i.values; v = (Z["v"] if made[p][0] is None else made[p][0])[i]; m = np.array(Z["S"]["rungs"]); Y = (v[:, None] >= m - 1e-9) * 1.; T.append(pd.DataFrame(dict(pos=p, i=i, yr=Z["yr"][i], k=Z["D"].k.values, v=v, now=X.ll(Y, O[p][0]).mean(1), new=X.ll(Y, O[p][1]).mean(1), a=O[p][0] @ np.r_[m[0], np.diff(m)], b=O[p][1] @ np.r_[m[0], np.diff(m)])))
    return pd.concat(T, ignore_index=True)


def gap(T, ends=ENDS):
    """new minus now, every man once (his moments averaged), classes redrawn: (gap, low, high, classes lower, classes)"""
    g = T.assign(d=T.new - T.now).groupby(["pos", "yr", "i"]).d.mean().reset_index(); q = g.groupby("yr").d.agg(["sum", "size"]); i = np.random.default_rng(154).integers(0, len(q), (20000, len(q))); z = q["sum"].values[i].sum(1) / q["size"].values[i].sum(1); return float(g.d.mean()), float(np.quantile(z, ends[0])), float(np.quantile(z, ends[1])), int((q["sum"] < 0).sum()), len(q)
def order(T):
    o = []
    for s in ("a", "b"): q = [pairs(x[s].values, x.v.values, x.yr.values, np.ones(len(x), bool)) for _, x in T.groupby(["pos", "k"])]; o.append(100 * sum(r for d in q for r, _ in d.values()) / sum(n for d in q for _, n in d.values()))
    return o
def rule(T):
    t = T[T.k.isin(AT)]; g = gap(t); w = {p: gap(t[t.pos == p], (.025, .975)) for p in F.SPEC}; o = order(t)
    return g, w, o, {f"1. lower, and the 99% range under 0": g[2] < 0, f"2. by {LEAST} or more": g[0] <= -LEAST, "3. lower in 9 or more of the classes": g[3] >= 9, "4. no position shown worse (95%)": not any(x[1] > 0 for x in w.values()), "5. the order no worse": o[1] >= o[0]}


def world(Q, kind, rng):
    """made-up results. The rookies': a line on their real odds and seasons, with misses as wide as the real ones. Second years: by the same line ('same'), by one where the season counts for a third less and the odds for more ('other'), or dealt to anyone ('none')"""
    o = {}
    for p, Z in Q.items():
        g = A.pull(Z["D"][Z["D"].k == F.FINAL], Z["var"], Z["prior"][Z["yr"].max()], np.ones(len(Z["yr"]), bool)); x = A.inputs(Z["D"][Z["D"].k == F.FINAL], Z["prior"][Z["yr"].max()], g)[:, :2]; y = Z["v"]; mu = x.mean(0); b = np.linalg.lstsq(np.column_stack([np.ones(len(x)), x - mu]), y, rcond=None)[0]; m = np.maximum(b[0] + (x - mu) @ b[1:], 0); s = np.maximum(.6 + .28 * m, 1.); e = (y - m) / s
        g2 = A.pull(Z["D2"][Z["D2"].k == F.FINAL], Z["var2"], Z["before"][Z["yr"].max()], Z["yr"] <= LAST); x2 = A.inputs(Z["D2"][Z["D2"].k == F.FINAL], Z["before"][Z["yr"].max()], g2)[:, :2]; b2 = b[1:] * ((1, 1) if kind != "other" else (1.3, .67)); m2 = np.maximum(b[0] + (x2 - mu) @ b2, 0); z = lambda m_: np.maximum(m_ + np.maximum(.6 + .28 * m_, 1.) * rng.choice(e, len(m_)), 0)
        a, c = z(m), z(m2); o[p] = (a, np.where(Z["yr"] <= LAST, rng.permutation(c) if kind == "none" else c, np.nan))
    return o


def show(T, head):
    g, w, o, r = rule(T); f = lambda x: f"{x[0]:+.4f} [{x[1]:+.4f}, {x[2]:+.4f}], lower in {x[3]} of {x[4]} classes"; print(f"{head}\n  all four, after games 4, 8 and 12 and the season's end: error {T[T.k.isin(AT)].now.mean():.4f} to {T[T.k.isin(AT)].new.mean():.4f}, {f(g)} (99%)")
    for p, x in w.items(): print(f"  {p}: {f(x)} (95%)")
    for k in KS: x = T[T.k == k]; print(f"  {'draft day' if k == 0 else 'the end' if k == F.FINAL else f'game {k}'}: error {x.now.mean():.4f} to {x.new.mean():.4f}, {f(gap(x, (.025, .975)))} (95%)")
    print(f"  pairs in the right order, in 100: {o[0]:.2f} to {o[1]:.2f}"); [print(f"  {n}: {'holds' if k else 'FAILS'}") for n, k in r.items()]; print("  " + ("PASSES" if all(r.values()) else "NO PASS"))


def main():
    if ARGS[1] == "--prep": print(stamp(__file__)); return prep(*ARGS[2:4])
    Q = pd.read_pickle(KEEP)
    if ARGS[1] == "--check":
        for p, Z in Q.items():
            c = 2016; pg, *_ = A.blend(Z["D"], Z["prior"][c], Z["var"], Z["v"], Z["yr"], Z["S"], (c,), p); q = Z["yr"][Z["D"].i.values] == c; d, n = (odds(Z, c, Z["v"], Z["v2"], b) for b in (0, 1)); gap_ = np.abs(pg(Z["D"][q], Z["prior"][c]) - d).max(); assert gap_ < 1e-3, (p, gap_)
            far = np.abs(n - d); assert (far.max(1) > 1e-4).mean() > .9; v = Z["v"].copy(); v[Z["yr"] == c] = 99.; v2 = Z["v2"].copy(); v2[Z["yr"] == c] = 99.; assert np.allclose(odds(Z, c, v, v2, 1), n), "a class's own results reach its odds"
            print(f"  {p}: the copy is the page's form (largest gap {gap_:.1e}); with second years the odds move by {far.mean():.4f} on average, {far.max():.3f} at most; the class's own results don't reach them")
        return
    with ProcessPoolExecutor(WORKERS, initializer=take, initargs=(Q,)) as ex:
        if ARGS[1] == "--trial":
            kind, n = ARGS[2], int(ARGS[3]); rng = np.random.default_rng(int(ARGS[4]) if len(ARGS) > 4 else 1); o = []
            for _ in range(n): g, w, od, r = rule(held(Q, ex, world(Q, kind, rng))); o.append((g[0], all(r.values()), g[2] < 0, od[1] - od[0], *(w[p][0] for p in F.SPEC))); print(f"  world {kind}: {g[0]:+.4f} [{g[1]:+.4f}, {g[2]:+.4f}] {g[3]} of {g[4]}; order {od[1] - od[0]:+.2f}; " + ", ".join(f"{p} {w[p][0]:+.4f}" for p in F.SPEC) + ("  passes" if all(r.values()) else ""), flush=True)
            z = np.array(o, float); print(f"world {kind}, {n} tries: passes {int(z[:, 1].sum())}; range under 0 in {int(z[:, 2].sum())}; middle change {np.median(z[:, 0]):+.4f}, order {np.median(z[:, 3]):+.2f}")
        elif ARGS[1] == "--run": print(stamp(__file__)); show(held(Q, ex), f"Rookies 2.0's odds of Years 2-4, {sum(len(Z['yr']) for Z in Q.values())} rookies of 2011-2022, each class by fits that never saw it; second years: {sum(int((Z['yr'] <= LAST).sum()) for Z in Q.values())} of the classes 2011-{LAST}")


if __name__ == "__main__": main()
