#!/usr/bin/env python3
"""J141 (PLAN.md): does the rest-of-season number get closer when it hears what the projections say about his next game? usage: RAW_DIR= python3 lab.py {--trial|--run|--jan|--practice}
--trial: made-up projections on real rows (dealt among men alike; and one that knows part of the answer): how often each look passes. --run: the real ones, once; out/run.txt. --jan: the exam on 2026, once, after prep.py --jan; out/jan.txt (Amendment 2). --practice: its steps on a made-up folder, after prep.py --practice"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "proj"), os.path.join(HERE, "..")]; import ros_model as M; from stamp import stamp; from season_final import once, made, require_final
RAW, LAB = os.path.expanduser(os.environ["RAW_DIR"]), os.path.expanduser("~/proj_lab/ros"); POOL = {"QB": 30, "RB": 60, "WR": 72, "TE": 30}      # ros_tags' graded men
FLOOR, NEED, TAIL, DRAWS = .01, 5, 1.25, 4000      # N329: the gain has to be 1% of today's miss; 5 of 7 seasons; two looks share 5% (97.5% ranges); draws of the range
JAN = {"--jan": "_jan", "--practice": "_practice"}.get(" ".join(sys.argv[1:]), ""); LAST = 2026 if JAN else 2025; HALF, WHOLE = .040, .85      # the exam: half of look A's gain on 2019-2025; and how whole Sleeper's 2026 file has to be (2021-2025 had a projection for 87 to 92 in 100 graded men)


def today():
    """today's number, every step's weights from earlier seasons: spg points a game he plays, av his chance to play a game (no injury tags: the same on both sides)"""
    O = pd.read_pickle(f"{LAB}/oos{JAN}.pkl"); assert O.season.max() == LAST and O.season.min() == 2018; done = []
    for S in range(2018, LAST + 1):
        b = O[O.season == S].copy(); old = pd.concat(done) if done else None
        for p in M.POS:
            m = (b.position == p).values; av, st = (b.p_avail.values[m], {s: b[f"c_{s}"].values[m] for s in M.OUT_STATS}) if old is None else M.apply_stack(M.fit_stack(old[old.position == p]), b[m])
            b.loc[m, "av"], b.loc[m, "ppg"] = av, M.score({s: st[s] for s in M.PPR})
        for p in M.POS:
            m = (b.position == p).values; t = None if old is None else old[(old.position == p) & (old.ros_games > 0)]; b.loc[m, "spg"] = b.ppg[m] * (1 if t is None else M.pg_scale(M.lstsq(t[["ppg"]].values, t.ros_pts / t.ros_games, t.ros_games), b.ppg[m]))
        done.append(b)
    return pd.concat(done, ignore_index=True)


def sleeper():
    """{(season, week, gsis id): his PPR points in Sleeper's last projection before that week's games}, 2018 to LAST"""
    d = pd.read_pickle(f"{RAW}/sleeper_all.pkl"); d = d[(d.season <= LAST) & (d.week <= 17) & d.spos.isin([*M.POS, "FB"])]; i = pd.read_csv(f"{RAW}/db_playerids.csv", dtype=str)[["sleeper_id", "gsis_id"]].dropna().drop_duplicates("sleeper_id"); g = dict(zip(i.sleeper_id, i.gsis_id))
    v = pd.to_numeric(d.s_pts_ppr, errors="coerce").values; return {(int(s), int(w), g[str(x)]): float(p) for s, w, x, p in zip(d.season, d.week, d.sid, v) if p > 0 and str(x) in g}


def numbers(R, P):
    """NA, known when the number is made: the projection for his team's last game, or the one before if he had none. NB, known by that Sunday: the one for the coming game, or NA"""
    at = lambda d: np.array([P.get((int(s), int(k) + d, p), np.nan) for s, k, p in zip(R.season, R.k0, R.pid)]); a = at(0); a = np.where(np.isnan(a), at(-1), a); b = at(1); return a, np.where(np.isnan(b), a, b)


def later(R):
    """look B's own target: the weeks after the coming one. His games, his points, his team's games"""
    G = pd.read_pickle(f"{LAB}/games{JAN}.pkl"); T = pd.read_pickle(f"{LAB}/team_weeks{JAN}.pkl"); G = G[G.week <= M.LAST_WEEK]; T = T[T.week <= M.LAST_WEEK]; w, pts = {}, {}
    for s, q, x in zip(G.season, G.pid, zip(G.week, G.pts)): w.setdefault((s, q), []).append(x)
    t = T.groupby(["season", "team"]).week.apply(list).to_dict(); n = [[(a, b) for a, b in w.get((s, q), []) if a > k + 1] for s, q, k in zip(R.season, R.pid, R.k0)]
    return np.array([len(x) for x in n], float), np.array([sum(b for _, b in x) for x in n], float), np.array([sum(a > k + 1 for a in t[(s, m)]) for s, m, k in zip(R.season, R.team, R.k0)], float)


def hear(R, N, g, pts, other=None, flat=False):
    """his points a game with the projection heard: spg + slope x (N - spg) + a constant, a line a position, fit on earlier seasons by the games they went on to play. No projection: today's. other: fit on that number, used on N. flat: the constant alone, on the same men (Amendment 1's control)"""
    F = N if other is None else other; out = R.spg.values.copy(); W = {}
    for S in range(2019, LAST + 1):
        for p in M.POS:
            here = (R.season == S).values & (R.position == p).values & ~np.isnan(N); t = (R.season < S).values & (R.position == p).values & ~np.isnan(F) & (g > 0); spg = R.spg.values
            w = np.r_[0.0, np.average(pts[t] / g[t] - spg[t], weights=g[t])] if flat else M.lstsq((F - spg)[t][:, None], pts[t] / g[t] - spg[t], g[t]); W[S, p] = w; out[here] = np.clip(spg[here] + w[0] * (N - spg)[here] + w[1], 0, None)
    return out, W


def grade(R, new, g, pts, n, seed=7, draws=DRAWS, first=2019):
    """the graded men of 2019 (first) to LAST: miss = points a team game left, his chance x his points a game against what he scored (a missed game is 0)"""
    D = R.assign(new=new, g=g, pts=pts, n=n); D = D[(D.season >= first) & (D.n > 0)]; D = pd.concat([x.sort_values("std_pts", ascending=False).head(POOL[p]) for (_, _, p), x in D.groupby(["season", "k0", "position"])], ignore_index=True)
    y = D.pts / D.n; D["a"], D["b"] = (D.spg * D.av - y).abs(), (D.new * D.av - y).abs(); D["d"] = D.b - D.a; z = D.g > 0; D["q"] = np.where(z, ((D.new - D.pts / D.g.where(z, 1)) ** 2 - (D.spg - D.pts / D.g.where(z, 1)) ** 2), 0.0); D["gq"] = np.where(z, 1.0, 0)
    def rng(x, c, w): q = x.assign(w=w).groupby("pid")[[c, "w"]].sum().values; v = q[np.random.default_rng(seed).integers(0, len(q), (draws, len(q)))].sum(1); return tuple(np.percentile(v[:, 0] / v[:, 1], [TAIL, 100 - TAIL]))
    s = D.groupby("season").d.mean(); pos = {p: (x.d.mean(), *rng(x, "d", 1.0)) for p, x in D.groupby("position")}; r = dict(n=len(D), men=D.pid.nunique(), today=D.a.mean(), d=D.d.mean(), r=rng(D, "d", 1.0), seasons=s, pos=pos, q=D.q.sum() / D.gq.sum(), moved=float((D.new != D.spg).mean()), D=D)
    r["rules"] = [r["d"] <= -FLOOR * r["today"] and r["r"][1] < 0, int((s < 0).sum()) >= NEED, r["q"] < 0, not any(lo > 0 for _, lo, _ in pos.values())]; r["ok"] = all(r["rules"]); return r


def pairs(D, c):
    """of two graded men at a position whose numbers are within 3 points: how often the higher one scored more a team game"""
    ok = n = 0
    for _, x in D.groupby(["season", "k0", "position"]): y = (x.pts / x.n).values; v = (x[c] * x.av).values; m = ((x.spg + x.new) / 2 * x.av).values; i, j = np.triu_indices(len(x), 1); k = (np.abs(m[i] - m[j]) <= 3) & (y[i] != y[j]); i, j = i[k], j[k]; ok += (np.sign(v[i] - v[j]) == np.sign(y[i] - y[j])).sum(); n += len(i)
    return 100 * ok / n, n


def control(r, c):
    """Amendment 1, rule (e): the men with a projection on file may simply be the ones who lasted. Their number moved by a constant alone, against the projection heard: the gap of the two misses, and its range"""
    D, E = r["D"], c["D"]; assert (D[["pid", "season", "k0"]].values == E[["pid", "season", "k0"]].values).all(); q = pd.DataFrame({"pid": D.pid, "d": D.b - E.b, "w": 1.0}).groupby("pid")[["d", "w"]].sum().values; v = q[np.random.default_rng(7).integers(0, len(q), (DRAWS, len(q)))].sum(1)
    e = (float((D.b - E.b).mean()), *np.percentile(v[:, 0] / v[:, 1], [TAIL, 100 - TAIL])); r["rules"].append(e[2] < 0); r["ok"] = all(r["rules"]); r["flat"] = (c["d"], e)


def show(nm, r, W):
    print(f"\n{nm}: {r['n']} rows of {r['men']} men, 2019-2025, each season by weights from earlier ones; the number moves for {100 * r['moved']:.0f} in 100\n  miss, PPR points a team game: today {r['today']:.3f}, with it {r['today'] + r['d']:.3f}, {r['d']:+.3f} [97.5% {r['r'][0]:+.3f}, {r['r'][1]:+.3f}] | by season " + " ".join(f"{s} {v:+.3f}" for s, v in r["seasons"].items()))
    x = r["seasons"].values; h = 2.447 * x.std(ddof=1) / 7 ** .5; print(f"  from the seven seasons alone (95%): {x.mean():+.3f} [{x.mean() - h:+.3f}, {x.mean() + h:+.3f}]\n  by position: " + "; ".join(f"{p} {a:+.3f} [{lo:+.3f}, {hi:+.3f}]" for p, (a, lo, hi) in r["pos"].items()))
    a, n = pairs(r["D"], "spg"); b, _ = pairs(r["D"], "new"); print(f"  squared error of points in the games he played {r['q']:+.2f} | close calls (within 3 points) right: {a:.2f} -> {b:.2f} in 100 of {n}"); print("  weight on the projection, 2025's fit: " + ", ".join(f"{p} {W[2025, p][0]:.2f}" for p in M.POS)); print("  by weeks played: " + " ".join(f"{k} {v:+.3f}" for k, v in r["D"].groupby("k0").d.mean().items()))
    print(f"  (a) lower by 1% and its range under 0: {r['rules'][0]} | (b) {int((x < 0).sum())} of 7 seasons: {r['rules'][1]} | (c) games played: {r['rules'][2]} | (d) no position shown worse: {r['rules'][3]} | (e) against a constant alone ({r['flat'][0]:+.3f} by itself): {r['flat'][1][0]:+.3f} [{r['flat'][1][1]:+.3f}, {r['flat'][1][2]:+.3f}]: {r['rules'][4]} -> {'PASSES' if r['ok'] else 'no pass'}")


def covered(R, P, pairs_):
    """who has a projection, season by season, among the graded men; the run stops when too few do (N329)"""
    on = {(s, p) for s, _, p in P}
    for nm, N in pairs_: T = R.assign(has=~np.isnan(N), file=[(s, p) in on for s, p in zip(R.season, R.pid)]); T = pd.concat([x.sort_values("std_pts", ascending=False).head(POOL[p]) for (_, _, p), x in T.groupby(["season", "k0", "position"])]); h = T.groupby("season")[["has", "file"]].mean(); print(f"look {nm}, graded men with a projection, and on file that season at all: " + "; ".join(f"{s} {100 * a:.0f} {100 * b:.0f}" for s, a, b in h.itertuples())); assert h.has.min() > .7 and h.file[1:].min() > .9 and (not JAN or h.has[LAST] >= WHOLE), h


def exam():
    """Amendment 2: look A on 2026 by weights from 2018 to 2025. Every week of Sleeper's file has to be there first"""
    R = today(); g, pts, n = R.ros_games.values.astype(float), R.ros_pts.values.astype(float), R.ros_team_games.values.astype(float); P = sleeper(); w = pd.Series([k[1] for k in P if k[0] == LAST]).value_counts().reindex(range(1, 18), fill_value=0); t = pd.read_pickle(f"{LAB}/team_weeks{JAN}.pkl"); w = w / t[t.season == LAST].groupby("week").team.nunique().reindex(range(1, 18)); assert w.min() >= max(WHOLE * w.median(), 9), f"Sleeper's {LAST} file is thin, men a team that plays: {w.round(1).to_dict()}"
    A, B = numbers(R, P); covered(R, P, (("A", A),)); new, W = hear(R, A, g, pts); r = grade(R, new, g, pts, n, first=LAST); ok = bool(r["d"] <= -HALF and r["q"] < 0); a, m = pairs(r["D"], "spg"); b, _ = pairs(r["D"], "new")
    print(f"{LAST}, {r['n']} rows of {r['men']} men: miss {r['today']:.3f} -> {r['today'] + r['d']:.3f}, {r['d']:+.3f} [97.5% {r['r'][0]:+.3f}, {r['r'][1]:+.3f}], asked for -{HALF:.3f} or better; points in the games he played, squared {r['q']:+.2f}, asked for under 0")
    print("  by position: " + "; ".join(f"{p} {d:+.3f} [{lo:+.3f}, {hi:+.3f}]" for p, (d, lo, hi) in r["pos"].items()) + f" | close calls {a:.2f} -> {b:.2f} in 100 of {m} | weight on the projection: " + ", ".join(f"{p} {W[LAST, p][0]:.2f}" for p in M.POS)); print("THE EXAM: " + ("PASS" if ok else "no pass"))


def main(real):
    R = today(); g, pts, n = R.ros_games.values.astype(float), R.ros_pts.values.astype(float), R.ros_team_games.values.astype(float); g2, pts2, n2 = later(R); assert (g2 <= g).all() and (n2 <= n).all() and (n2 < n).mean() > .8
    if not real:
        r = np.random.default_rng(1); y = np.where(g > 0, pts / np.maximum(g, 1), R.spg); cell = R.groupby(["season", "k0", "position"]).ngroup().values; near = np.lexsort([R.spg.values, cell]); c = {"nothing": 0, "a little (a sixth of the way to the truth)": 1 / 6}; T = {k: 0 for k in c}; gain = {k: [] for k in c}
        for _ in range(40):
            for k, a in c.items():
                e = r.normal(0, 3.0, len(R)); N = np.clip(R.spg.values + a * (y - R.spg.values) + e, .1, None); q = grade(R, hear(R, N, g, pts)[0], g, pts, n, draws=400); T[k] += q["ok"]; gain[k].append(q["d"])
        print("trial, 40 made-up projections each on the real rows: " + "; ".join(f"one that knows {k}: passes {T[k]} times, moves the miss {np.mean(gain[k]):+.3f}" for k in c)); return
    P = sleeper(); A, B = numbers(R, P); covered(R, P, (("A", A), ("B", B)))
    assert (A != B)[~np.isnan(A)].mean() > .5; print(f"a projection on file: look A {100 * np.mean(~np.isnan(A)):.0f} in 100 rows, look B {100 * np.mean(~np.isnan(B)):.0f}")
    a, Wa = hear(R, A, g, pts); ra = grade(R, a, g, pts, n); control(ra, grade(R, hear(R, A, g, pts, flat=True)[0], g, pts, n)); show("Look A, known on Tuesday: the projection for the game just played", ra, Wa)
    b, Wb = hear(R, B, g2, pts2); rb = grade(R, b, g2, pts2, n2); control(rb, grade(R, hear(R, B, g2, pts2, flat=True)[0], g2, pts2, n2)); show("Look B, known by Sunday: the projection for the coming game, graded on the weeks after it", rb, Wb)
    x, _ = hear(R, B, g, pts, other=A); q = grade(R, x, g2, pts2, n2); print(f"\nReading, no verdict: look A's weights on the coming game's projection, weeks after it: {q['d']:+.3f} [{q['r'][0]:+.3f}, {q['r'][1]:+.3f}], {int((q['seasons'] < 0).sum())} of 7")


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]: print(stamp(__file__)); main(False)
    elif sys.argv[1:] == ["--run"]:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(True)
    elif JAN == "_jan":
        require_final(f"{RAW}/games.csv", ("stats", "ep"))
        with once(os.path.join(HERE, "out", "jan.txt"), RAW): print(stamp(__file__)); exam()
    elif JAN:
        assert made(RAW), "--practice is for a folder marked PRACTICE.txt"; print("PRACTICE, made-up 2026"); exam()
    else: sys.exit(__doc__)
