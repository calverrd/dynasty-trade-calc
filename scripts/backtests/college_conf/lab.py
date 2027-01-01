"""J129: do the college conference, the program and the schedule say anything about a prospect that Prospects 2.0 doesn't already know? PLAN.md has the plan and the pass rule.

    python3 lab.py RAW --selftest          # no result is read by the test itself: made-up results drawn from the model's own odds
    python3 lab.py RAW > out/run.txt       # once

RAW: cfb_schedule_, player_box_, team_box_<year>.csv, 2004-2022 (public files).
"""
import os, sys, unicodedata, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); RAW = os.path.abspath(sys.argv[1]); FLAGS = sys.argv[2:]; sys.argv = [sys.argv[0], ROOT]
sys.path[:0] = [HERE, os.path.join(ROOT, "scripts", "backtests", "prospects_v3"), os.path.join(ROOT, "scripts", "predraft")]
import conferences as CF, live_on_b2s as L, wr_build_inputs as WB, b2s_proj as BP
POS, FIRST, LAST, WALK = ("WR", "RB", "TE", "QB"), 2011, 2023, 2016      # walk-forward from 2016: five classes to learn from
SIGNALS = ["sec", "big2", "conf", "team", "sched", "talent"]; CREDITS = [0.0, 0.055, 0.30]; NOW = 0.15
DRAWS = 20000; LEVEL = 1 - .05 / len(CREDITS)
BELOW = "below FBS"; SCHOOL = {("Taylor Thompson", 2012): "SMU Mustangs", ("Rico Gathers", 2016): "Baylor Bears", ("Bryce Brown", 2012): "Kansas State Wildcats", ("Tyreek Hill", 2016): None, ("Ben DiNucci", 2020): None, ("Chris Oladokun", 2022): None}      # the first two have no catch on file, so no school either; the rest finished somewhere else than the last school in the big-school box scores (None: below it)
logit = lambda p: np.log(p / (1 - p)); expit = lambda x: 1 / (1 + np.exp(-x)); cut = lambda p: np.clip(p, .002, .998)      # .002: no odds of exactly 0 or 1


def players():
    """every drafted player of the four positions, classes 2011-2023, with 2.0's inputs, his results, and the six signals"""
    G = CF.games(RAW); M = CF.members(G); R, O = CF.ratings(G); out = {}
    T = pd.read_csv(os.path.join(ROOT, "data", "college", "cfb_team_talent.csv.gz"), low_memory=False); T["season"] = pd.to_numeric(T.season, errors="coerce"); T = T[T.season.notna()]
    mean3 = lambda f, y: np.mean([f(s) for s in (y - 2, y - 1, y) if s != 2020])      # three seasons; 2020 left out: its teams hardly played outside their own conference, so its ratings can't be compared
    fbs = {y: t for y, t in CF.big(G).items() if y >= 2010}; name = G.attrs["named"]; T["team"] = T.team.map(lambda t: name.get(t, t)); tal = {}
    for y in range(2010, 2023):
        t = T[(T.season == y) & T.team.isin(fbs[y])].drop_duplicates("team").set_index("team").talent_composite.astype(float); tal.update({(y, a): v for a, v in t.rank(pct=True).items()}); assert len(t) >= .95 * len(fbs[y]), (y, len(t), len(fbs[y]), sorted(set(fbs[y]) - set(t.index)))
    team3 = {(y, t): mean3(lambda s: R.get((s, t), np.nan), y) for y in range(2010, 2023) for t in fbs[y]}; conf3 = {(y, c): np.nanmean([team3[y, t] for t in fbs[y] if M.get((y, t)) == c]) for y in range(2010, 2023) for c in {M.get((y, t)) for t in fbs[y]} - {None}}
    for p in POS:
        D, _ = L.frame(p); A = D[D.yr.between(FIRST, LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); A["who"] = A.n.where(A.n.notna(), A["name"]); rows = []
        for who, yr, last in zip(A.who, A.yr, A.last_college):
            y, t = int(yr) - 1, SCHOOL.get((who, yr), last); t = name.get(t, t); s = 2019 if y == 2020 else y; lo = min(v for (z, c), v in conf3.items() if z == y); weak = min(team3[y, q] for q in fbs[y] if np.isfinite(team3[y, q]))
            if not isinstance(t, str) or t not in fbs[y]: rows.append((BELOW, 0, 0, lo, weak, min(O[s, q] for q in fbs[y] if (s, q) in O), 0.0)); continue
            c = "Notre Dame" if t.startswith("Notre Dame") else M.get((y, t), "no conference"); k = M.get((y, t)) if not t.startswith("Notre Dame") else None
            rows.append((c, c == "SEC", c in ("SEC", "Big Ten"), conf3[y, k] if k else mean3(lambda z: O[z, t], y), team3[y, t], O[s, t], tal.get((y, t), np.nan)))
        A = pd.concat([A, pd.DataFrame(rows, columns=["conf_name", *SIGNALS])], axis=1); A[SIGNALS] = A[SIGNALS].astype(float); assert A[SIGNALS[:5]].notna().all().all(), p; A["talent"] = A.talent.fillna(A.talent.median()); A["power"] = A.conf_name.isin(CF.POWER); out[p] = A
    return out


def base(A, classes, walk=False):
    """2.0's odds at its starter, hit and top marks and its projected points, for the players of each class by a fit without it; and for the players that fit learned from, by fits without their class as well. walk: only earlier classes"""
    out = {}
    for p, D in A.items():
        m = [L.SPEC[p][k] for k in ("second", "head", "top")]; yr = D.yr.values; n = len(D); XB = L.b2_inputs(p, D); memo = {}
        def fit(gone, z, top):
            key = (frozenset(gone), z, top)
            if key not in memo:
                T = D[~D.yr.isin(gone) & (D.yr <= top)]; q = D.yr == z; memo[key] = (cut(L.odds(p, T, D[q], "two", m)), BP.pred(BP.fit(XB[T.index.values], T.best_two.values), XB[q.values]).clip(0))
            return memo[key]
        for y in classes:
            top = y - 1 if walk else LAST; P, V = np.full((n, 3), np.nan), np.full(n, np.nan)
            for z in sorted(set(yr)):
                if z <= top or z == y: P[yr == z], V[yr == z] = fit({y, z} if z != y else {y}, z, top)
            out[p, y] = P, V
    return out


def stack(A):
    D = pd.concat([d.assign(pos=p, sd=d.best_two.std()) for p, d in A.items()], ignore_index=True); D["marks"] = [[L.SPEC[p][k] for k in ("second", "head", "top")] for p in D.pos]; return D


def joined(A, B, classes): return {y: tuple(np.concatenate([B[p, y][i] for p in A]) for i in (0, 1)) for y in classes}


def scaled(D, s, tr):
    """the signal with each position's own mean taken out, one size for all, both from the classes learned from"""
    x = D[s].values - D.pos.map(D[tr].groupby("pos")[s].mean()).values; return x / x[tr].std()


def weight(off, z, Y):
    """one weight for the signal beside the model's own odds (logistic, no other term), by Newton"""
    b = 0.0
    for _ in range(25):
        q = expit(off + b * z[:, None]); g = (z[:, None] * (Y - q)).sum(); h = (z[:, None] ** 2 * q * (1 - q)).sum(); b += g / h
        if abs(g / h) < 1e-10: break
    return b


loss = lambda P, Y: -(Y * np.log(P) + (1 - Y) * np.log(1 - P)).mean(1)


def noise(P):
    """how much his hits at the three marks, added up, move by luck alone when the odds P are right (who reaches a mark has reached the ones below it)"""
    return sum(P[:, max(i, j)] - P[:, i] * P[:, j] for i in range(3) for j in range(3))


def pull(Z, R, N):
    """a signal at a time: how many times its usual luck the misses R lean its way (N: each miss's own luck, squared)"""
    return Z.T @ R / np.sqrt((Z ** 2).T @ N)


def own(D, J):
    """2.0's odds and projected points for every player, each from the fit without his class"""
    yr = D.yr.values; P, Q = np.full((len(D), 3), np.nan), np.full(len(D), np.nan)
    for y, (p, q) in J.items(): P[yr == y], Q[yr == y] = p[yr == y], q[yr == y]
    return P, Q


def misses(D, P, Q, Y, V, tr):
    """the misses on the odds and on the points (in spreads of his position), and their luck"""
    r = (V - Q) / D.sd.values; pos = D.pos.values; n = np.zeros(len(D))
    for p in POS: n[pos == p] = np.mean(r[tr & (pos == p)] ** 2)
    return ((Y - P).sum(1), noise(P)), (r, n)


def luck(D, P, r, seed=129, draws=10000):
    """the largest lean of the six signals by luck alone, 97.5th percentile: for the odds, results drawn from the odds themselves; for the points, the misses dealt again among the players of each position"""
    rng = np.random.default_rng(seed); every = np.ones(len(D), bool); Z = np.column_stack([scaled(D, s, every) for s in SIGNALS]); n = noise(P); m = misses(D, P, np.zeros(len(D)), np.zeros((len(D), 3)), r * D.sd.values, every)[1][1]; pos = D.pos.values; A, B = [], []
    for _ in range(draws):
        u = rng.random(len(D))[:, None]; A.append(np.abs(pull(Z, ((u < P) - P).sum(1), n)).max()); q = np.empty(len(D))
        for p in POS: q[pos == p] = rng.permutation(r[pos == p])
        B.append(np.abs(pull(Z, q, m)).max())
    return np.array(A), np.array(B)


def score(D, J, Y, V, classes, walk=False, only=None):
    """for every class: the signal the other classes lean on most (or `only`), its weight from them, and what that changes in this class's log loss (mean of three marks) and in its squared miss on points"""
    yr = D.yr.values; size = D.sd.values; out = np.full((len(D), 2), np.nan); took = [[], []]
    for y in classes:
        P, Q = J[y]; te = yr == y; tr = (yr < y) if walk else (yr != y); Z = np.column_stack([scaled(D, s, tr) for s in SIGNALS]); (a, n), (r, m) = misses(D, np.where(np.isfinite(P), P, .5), np.where(np.isfinite(Q), Q, 0), Y, V, tr)
        i, j = (SIGNALS.index(only),) * 2 if only else (int(np.abs(pull(Z[tr], a[tr], n[tr])).argmax()), int(np.abs(pull(Z[tr], r[tr], m[tr])).argmax())); off = logit(P); w = weight(off[tr], Z[tr, i], Y[tr]); took[0].append((SIGNALS[i], w))
        new = cut(expit(off[te] + w * Z[te, i][:, None])); out[te, 0] = loss(new, Y[te]) - loss(P[te], Y[te]); v = float((Z[tr, j] * r[tr]).sum() / (Z[tr, j] ** 2).sum()); took[1].append((SIGNALS[j], v))
        out[te, 1] = ((V[te] - np.maximum(Q[te] + v * Z[te, j] * size[te], 0)) / size[te]) ** 2 - r[te] ** 2
    return out, took


def spread(d, yr, level, seed=129):
    ok = np.isfinite(d); d, yr = d[ok], yr[ok]; c = np.array(sorted(set(yr))); S = np.array([d[yr == k].sum() for k in c]); N = np.array([(yr == k).sum() for k in c]); i = np.random.default_rng(seed).integers(0, len(c), (DRAWS, len(c)))
    b = S[i].sum(1) / N[i].sum(1); return d.mean(), np.quantile(b, [(1 - level) / 2, (1 + level) / 2]), int(sum(S < 0)), len(c)


def decide(D, J, JW, Y, V, bar):
    """PLAN.md's rule, for the odds and for the points: 1 the largest lean is past the bar; 2 the pick-and-weigh-on-the-others way is better held out, in 8 of 13 classes or more; 3 better on earlier classes only too"""
    P, Q = own(D, J); every = np.ones(len(D), bool); Z = np.column_stack([scaled(D, s, every) for s in SIGNALS]); M = misses(D, P, Q, Y, V, every); t = [pull(Z, *m) for m in M]; yr = D.yr.values
    h, took = score(D, J, Y, V, sorted(J)); f, _ = score(D, JW, Y, V, sorted(JW), walk=True); ok = []
    for i in (0, 1): c = pd.Series(h[:, i]).groupby(yr).sum(); ok.append([bool(np.abs(t[i]).max() > bar[i]), bool(h[:, i].mean() < 0 and (c < 0).sum() >= 8), bool(np.nanmean(f[:, i]) < 0)])
    return t, h, f, took, ok


def breakout(A):
    """the receivers' Breakout Score at any credit for the schedule (scripts/predraft/wr_model.py's formula, NUMBERS N52), from the box scores; his age on September 1 of the season from his birthday (.345: April 28 to September 1, in years), or 18.7 in his first season when it isn't known"""
    raw = WB.Raw(RAW); raw.path = lambda url, name: os.path.join(RAW, name); P, fbs = WB.college_seasons(raw, 2022); W = A["WR"]; W = pd.DataFrame(dict(name=W.who, yr=W.yr, college=W.college, age=W.age)); use = P[P.team_id.isin(fbs) | (P.tg > 1)]
    W["aid"] = WB.link(W, use[use.team.notna() & ~use.team.astype(str).str.contains("All-Star|^National$|^American$")]); by = dict(list(P[P.g >= 6].groupby("athlete_id"))); first = P.groupby("athlete_id").season.min()
    def one(c):
        out = []
        for r in W.itertuples():
            s = by.get(r.aid); s = s[s.season < r.yr] if s is not None else None
            out.append(np.nan if s is None or not len(s) else float(((s.ryd / s.g) / (s.t_att / s.tg) * np.exp(c * (s.sos - 4) - .7 * (((r.age - r.yr + .345) if r.age == r.age else 18.7 - first[r.aid]) + s.season - 20))).max()))
        return pd.Series(out).rank(pct=True).values * 100
    return one


def credit(A, one, classes, walk=False, V=None):
    """squared miss of the receivers' projected points with the score at each credit, less the same with today's 0.15"""
    D = A["WR"]; V = D.best_two.values if V is None else V; yr = D.yr.values; sd = D.best_two.std(); E = {}
    for c in [NOW, *CREDITS]:
        X = np.column_stack([np.log(D.rk.astype(float) + 2), one(c), D.eb.astype(float)]); e = np.full(len(D), np.nan)
        for y in classes: tr = (yr < y) if walk else (yr != y); te = yr == y; e[te] = ((V[te] - BP.pred(BP.fit(X[tr], V[tr]), X[te]).clip(0)) / sd) ** 2
        E[c] = e
    return {c: E[c] - E[NOW] for c in CREDITS}


def tables(D, J):
    """Part A. counts only, no test: who gets drafted, where, and who hits, by the conference of his last college season"""
    yr = D.yr.values; P = np.full(len(D), np.nan); Q = P.copy()
    for y, (p, q) in J.items(): P[yr == y], Q[yr == y] = p[yr == y, 1], q[yr == y]
    F = pd.read_csv(os.path.join(ROOT, "scripts", "backtests", "prospects_v3", "live_on_b2s.csv")); F = F[F.yr.between(FIRST, LAST)]; D = D.assign(p2=P, proj=Q, hit=D.best_two.values >= D.marks.str[1].values - 1e-9).merge(F[["pos", "yr", "pick", "slot", "p_head"]], on=["pos", "yr", "pick"], how="left"); assert D.slot.notna().all()
    gap = (D.p_head / 100 - D.p2).abs(); assert gap.max() < .0021, gap.max(); D["slot"] /= 100; D["over"] = D.best_two - D.proj; D["round"] = pd.cut(D.rd_l.fillna(D.rd) if "rd_l" in D else D.rd, [0, 1, 3, 7], labels=["1", "2-3", "4-7"])
    teams = dict(SEC=13.7, **{"Big Ten": 13.1, "ACC": 13.3, "Big 12": 10.2, "Pac-12": 11.8})
    def line(name, g):
        r = np.random.default_rng(129); c = sorted(g.yr.unique()); i = [np.concatenate([np.flatnonzero(g.yr.values == c[j]) for j in r.integers(0, len(c), len(c))]) for _ in range(2000)]; o = (g.hit - g.slot).values; v = g.over.values
        q = np.quantile([o[k].sum() / 13 for k in i], [.05, .95]) if len(g) > 20 else [np.nan] * 2; w = np.quantile([v[k].mean() for k in i], [.05, .95]) if len(g) > 20 else [np.nan] * 2
        print(f"  {name:22s} drafted {len(g):4d}  median pick {g.pick.median():5.0f}  hits {int(g.hit.sum()):3d} = {100 * g.hit.mean():4.1f}%   the pick alone says {g.slot.sum():5.1f}   2.0 says {g.p2.sum():5.1f}   points a game against 2.0's projection {v.mean():+.2f} [90% {w[0]:+.2f}, {w[1]:+.2f}]")
    print("\nPART A. Counts. By the conference of his last college season"); order = ["SEC", "Big Ten", "ACC", "Big 12", "Pac-12", "Big East", "Notre Dame"]
    for c in order: line(c, D[D.conf_name == c])
    line("other FBS", D[~D.power & (D.conf_name != BELOW)]); line(BELOW, D[D.conf_name == BELOW]); line("all", D)
    for p in POS: print(f" {p}"); q = D[D.pos == p]; line("SEC", q[q.sec == 1]); line("other big", q[q.power & (q.sec == 0)]); line("smaller schools", q[~q.power])
    print(" by round")
    for r in ("1", "2-3", "4-7"): q = D[D["round"] == r]; line(f"{r}: SEC", q[q.sec == 1]); line(f"{r}: other big", q[q.power & (q.sec == 0)]); line(f"{r}: smaller", q[~q.power])
    print(" by the program's recruiting (place among FBS teams)")
    for lo, hi, n in ((.9, 1.01, "top tenth"), (.75, .9, "next 15%"), (.5, .75, "next quarter"), (-.01, .5, "bottom half")): line(n, D[(D.talent > lo) & (D.talent <= hi)])
    print(f" how the signals go with the draft: rank correlation with the pick (minus: better schools go earlier) " + ", ".join(f"{s} {D[s].corr(D.pick, 'spearman'):+.2f}" for s in SIGNALS))


def selftest(A, D, J, JW, one):
    yr = D.yr.values; rng = np.random.default_rng(1); C = list(range(FIRST, LAST + 1)); F = list(range(WALK, LAST + 1))
    want = {("Julio Jones", 2011): "SEC", ("Derrick Henry", 2016): "SEC", ("Ameer Abdullah", 2015): "Big Ten", ("Ezekiel Elliott", 2016): "Big Ten", ("Robert Griffin", 2012): "Big 12", ("Cooper Kupp", 2017): BELOW, ("Michael Floyd", 2012): "Notre Dame", ("Davante Adams", 2014): "Mountain West",
            ("DeAndre Hopkins", 2013): "ACC", ("Christian McCaffrey", 2017): "Pac-12", ("Geno Smith", 2013): "Big 12", ("Mike Evans", 2014): "SEC", ("Corey Davis", 2017): "MAC", ("Taylor Thompson", 2012): "C-USA", ("Jaylen Waddle", 2021): "SEC"}
    for (n, y), c in want.items(): g = D[D.who.str.startswith(n) & (D.yr == y)]; assert len(g) == 1 and g.conf_name.iloc[0] == c, (n, y, list(g.conf_name))
    print(f"conferences: {len(want)} known players right; {D.conf_name.value_counts().to_dict()}")
    low = D[(D.conf_name == BELOW) & D.last_college.notna()]; print("below FBS though a big-school season is on file:", sorted(low.who + ", " + low.last_college)); assert set(low.who) == {"Tyreek Hill", "Ben DiNucci", "Chris Oladokun"}; lc = D.last_college.fillna(""); off = [(a, int(b), c, d) for a, b, c, d in zip(D.who, D.yr, D.college, lc) if d and isinstance(c, str) and not WB.same_college(c, d)]; print(f"school on the draft file and last school in the box scores differ for {len(off)}:", off[:40])
    Y0 = np.column_stack([D.best_two.values >= D.marks.str[i].values - 1e-9 for i in range(3)]) * 1.0
    for s in SIGNALS: assert (D.groupby("pos")[s].nunique() >= 2).all() and np.nanmax(np.abs(score(D, J, Y0, D.best_two.values, C, only=s)[0])) > 1e-4, s
    print("signals: " + ", ".join(f"{s} {D[s].min():.2f} to {D[s].max():.2f}" for s in SIGNALS)); print("signals with each other (rank):\n" + D[SIGNALS].corr("spearman").round(2).to_string())
    # made-up results: drawn from the model's own held-out odds and projections, with and without an effect of a signal
    P, Q = own(D, J); res = (D.best_two.values - Q) / D.sd.values; bar = [float(np.quantile(x, .975)) for x in luck(D, P, res, draws=4000)]; print(f"the largest of six leans by luck, 97.5th percentile: odds {bar[0]:.2f}, points {bar[1]:.2f}"); pos = D.pos.values
    for s, b in (("conf", 0.0), ("conf", .2), ("conf", .4), ("conf", .6), ("talent", .4), ("team", -.4)):
        z = scaled(D, s, np.ones(len(D), bool)); got = np.zeros(2); N = 300 if b == 0 else 60
        for _ in range(N):
            u = rng.random(len(D))[:, None]; Y = (u < expit(logit(P) + b * z[:, None])) * 1.0; e = np.empty(len(D))
            for p in POS: e[pos == p] = rng.permutation(res[pos == p])
            got += [all(x) for x in decide(D, J, JW, Y, np.maximum(Q + D.sd.values * (e + b / 3 * z), 0), bar)[4]]
        print(f"made-up results, {s}: an effect of {b:+.2f} on the odds (x{np.exp(b):.2f} a step of one spread) and {b / 3:+.2f} spreads of points: passes {100 * got[0] / N:.0f}% and {100 * got[1] / N:.0f}% of {N}"); assert b != 0 or got.max() <= .05 * N; assert abs(b) < .4 or got[1] >= .75 * N; assert b < .6 or got[0] >= .75 * N
    V = np.maximum(.1 * np.nan_to_num(one(0.0), nan=50) + rng.normal(0, 3, len(A["WR"])), 0); w = A["WR"].yr.values; d = credit(A, one, C, V=V)[0.0]; m, r, n, k = spread(d, w, LEVEL); print(f"made-up points that follow the score without any credit: the test reads {m:+.4f} [{r[0]:+.4f}, {r[1]:+.4f}], {n} of {k}"); assert r[1] < 0


if __name__ == "__main__":
    A = players(); D = stack(A); C = list(range(FIRST, LAST + 1)); F = list(range(WALK, LAST + 1)); print(f"J129. Drafted players, classes {FIRST}-{LAST}: {len(D)} (" + ", ".join(f"{p} {len(A[p])}" for p in POS) + f"); results: best two of Years 1-3 averaged (QB best one)")
    J, JW = joined(A, base(A, C), C), joined(A, base(A, F, walk=True), F)
    one = breakout(A); site = A["WR"].bsp.astype(float); mine = pd.Series(one(NOW)); r = site.corr(mine, "spearman"); print(f"Breakout Score rebuilt from the box scores: {mine.notna().sum()} of {len(mine)} receivers, rank correlation with the site's own {r:.3f}"); assert r > .9
    moved = {c: float(np.nanmean(np.abs(one(c) - mine))) for c in CREDITS}; print("places moved, of 100, by another credit: " + ", ".join(f"{c}: {v:.1f}" for c, v in moved.items())); assert min(moved.values()) > .5
    if "--selftest" in FLAGS: selftest(A, D, J, JW, one); print("self-test fine"); sys.exit()
    tables(D, J); Y = np.column_stack([D.best_two.values >= D.marks.str[i].values - 1e-9 for i in range(3)]) * 1.0; V = D.best_two.values; yr = D.yr.values; P, Q = own(D, J); by = luck(D, P, (V - Q) / D.sd.values); bar = [float(np.quantile(x, .975)) for x in by]; t, h, f, took, ok = decide(D, J, JW, Y, V, bar)
    for i, (part, what) in enumerate((("B", "2.0's odds: change in log loss over the starter, hit and top marks"), ("C", "2.0's projected points: change in squared miss, in spreads of the position"))):
        print(f"\nPART {part}. Added to {what} (below 0 = better)")
        for j, s in enumerate(SIGNALS): g, w = score(D, J, Y, V, C, only=s); g1, _ = score(D, JW, Y, V, F, walk=True, only=s); m, r, n, k = spread(g[:, i], yr, .90); print(f"  {s:7s} leans {t[i][j]:+.2f} times its luck   weight {np.mean([x[1] for x in w[i]]):+.3f}   held out {m:+.4f} [90% {r[0]:+.4f}, {r[1]:+.4f}] {n} of {k}   earlier classes only {np.nanmean(g1[:, i]):+.4f}   " + "  ".join(f"{p} {g[D.pos == p, i].mean():+.4f}" for p in POS))
        m, r, n, k = spread(h[:, i], yr, .975); print(f"  the largest lean {np.abs(t[i]).max():.2f}, by luck alone that large {100 * (by[i] >= np.abs(t[i]).max()).mean():.1f}% of the time (bar {bar[i]:.2f})\n  picked and weighed on the other classes: {m:+.4f} [97.5% {r[0]:+.4f}, {r[1]:+.4f}] {n} of {k}   earlier classes only {np.nanmean(f[:, i]):+.4f}   took {pd.Series([x[0] for x in took[i]]).value_counts().to_dict()}\n  {'PASS' if all(ok[i]) else 'NO PASS'}: lean {ok[i][0]}, held out {ok[i][1]}, earlier classes only {ok[i][2]}")
    full, walk = credit(A, one, C), credit(A, one, F, walk=True); w = A["WR"].yr.values; print(f"\nPART D. Receivers' projected points with another credit for the schedule in the Breakout Score, against today's {NOW}: squared miss, in spreads (below 0 = better)")
    for c in CREDITS: m, r, n, k = spread(full[c], w, LEVEL); q = float(np.nanmean(walk[c])); print(f"  {c:<6g} {m:+.4f} [{100 * LEVEL:.1f}% {r[0]:+.4f}, {r[1]:+.4f}] {n} of {k}   earlier classes only {q:+.4f}   {'PASS' if r[1] < 0 and n >= 9 and q < 0 else 'no pass'}")
