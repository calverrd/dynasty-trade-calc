#!/usr/bin/env python3
"""PLAN.md. usage: OMP_NUM_THREADS=1 RAW_DIR=... REPO=<checkout with scripts/proj> run.py {self|run}
run: 2 worker processes, one thread each. Reads ~/proj_lab/ros/frames.pkl (M.load and M.cutoff_frame saved once; made here if missing)."""
import hashlib, json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW, REPO = os.environ["RAW_DIR"], os.environ["REPO"]; sys.path.insert(0, os.path.join(REPO, "scripts", "proj"))
import ros_model as M  # noqa: E402
FITS, POOL, L = 20, {"QB": 30, "RB": 60, "WR": 72, "TE": 30}, []; COEF = json.load(open(os.path.join(REPO, "scripts", "proj", "ros_coef.json")))
say = lambda t="": (print(t, flush=True), L.append(str(t)))


def bits(pid, season, n=FITS):
    """In which of the n fits a player-season is: one bit each of MD5("pid|season")."""
    h = int(hashlib.md5(f"{pid}|{int(season)}".encode()).hexdigest(), 16); return [(h >> b) & 1 for b in range(n)]


def member(t):
    u = t[["pid", "season"]].drop_duplicates(); d = {(p, s): bits(p, s) for p, s in zip(u.pid, u.season)}; return np.array([d[(p, s)] for p, s in zip(t.pid, t.season)], bool)


def one(a):
    """One boosted fit with the live settings (ros_model.fit_models), its raw predictions on Xn."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    key, X, y, Xn = a; return key, HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, min_samples_leaf=40, early_stopping=False).fit(X, y).predict(Xn)


def frames():
    f = os.path.expanduser("~/proj_lab/ros/frames.pkl")
    if not os.path.exists(f):
        df, tg = M.load(RAW, range(2015, 2027)); F = {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(2016, 2026) for k in M.CUTOFFS}; os.makedirs(os.path.dirname(f), exist_ok=True); pd.to_pickle((df, tg, F), f)
    df, tg, F = pd.read_pickle(f); assert not ((df.season == 2026) & (df.week > 15)).any(), "a 2026 row past Week 15"; return df, tg, F


def self_test(F):
    t = pd.concat(F.values()); u = t[["pid", "season"]].drop_duplicates(); m = member(u); a = [(m[:, i] == m[:, j]).mean() for i in range(FITS) for j in range(i)]
    assert .45 < m.mean(0).min() and m.mean(0).max() < .55 and .40 < min(a) and max(a) < .60, (m.mean(0), min(a), max(a)); assert (member(u.iloc[1:]) == m[1:]).all()
    say(f"halves: {len(u)} player-seasons, each fit has {100 * m.mean(0).min():.0f}-{100 * m.mean(0).max():.0f}% of them, any two fits agree on {100 * min(a):.0f}-{100 * max(a):.0f}%; leaving a man out moves nobody else's draw")


y_ = lambda t: (t.ros_games / t.ros_team_games).clip(0, 1).values
def jobs(tag, t, Xn):
    X, y, m = M.feats(t), y_(t), member(t); yield (tag, "one"), X, y, Xn
    for b in range(FITS): yield (tag, b), X[m[:, b]], y[m[:, b]], Xn


def grade(pool, F):
    T, R, n = {}, {}, 0
    for S in range(2018, 2026):
        tr = pd.concat([F[(s, k)] for s in range(2016, S) for k in M.CUTOFFS]); te = pd.concat([F[(S, k)].assign(k0=k) for k in M.CUTOFFS]); te = te[te.games >= 2]; J = []
        for p in M.POS: T[(S, p)] = te[te.position == p].reset_index(drop=True); J += jobs((S, p), tr[tr.position == p], M.feats(T[(S, p)]))
        J.sort(key=lambda j: -len(j[1])); R.update(pool.map(one, J, chunksize=2)); n += len(J); print(S, n, flush=True)
    assert len(R) == n == 8 * 4 * (FITS + 1); say(f"{n} fits")
    # points a game: the live ridge models, the same on both sides (M.fit_models with its own chance fit left out: that is what is under test)
    out = []
    for S in range(2018, 2026):
        tr = pd.concat([F[(s, k)] for s in range(2016, S) for k in M.CUTOFFS]); P = []
        for p in M.POS:
            t = T[(S, p)].copy(); X, Xn, tp = M.feats(tr[tr.position == p]), M.feats(t), tr[tr.position == p]; ok = (tp.ros_games > 0).values
            for s in M.STATS: t[f"p_{s}"] = np.clip(ridge(X[ok], tp.loc[ok, f"y_{s}"].values, tp.loc[ok, "ros_games"].values).predict(Xn), 0, None)
            t["a1"] = np.clip(R[((S, p), "one")], .02, 1); t["a20"] = np.clip(np.mean([R[((S, p), b)] for b in range(FITS)], 0), .02, 1); P.append(t)
        q = pd.concat(P, ignore_index=True)
        for s in M.OUT_STATS:   # M.predict's cap, line for line
            best = q[[f"std_{s}", f"l4_{s}", f"pr_{s}"]].max(axis=1).fillna(q[f"std_{s}"]); q[f"c_{s}"] = np.minimum(q[f"p_{s}"], M.CAP * best + q[f"std_{s}"].where(q.games >= M.MEAN_GAMES).groupby([q.season, q.k0, q.position]).transform("mean"))
        out.append(q)
    G = []; coef = COEF
    for i, q in enumerate(out[1:], 1):
        prior = pd.concat(out[:i]).assign(p_avail=lambda d: d.a1)
        for p in M.POS:
            c, t = M.fit_stack(prior[prior.position == p]), q[q.position == p].copy()
            for a in ("a1", "a20"): t["c" + a[1:]], st = M.apply_stack(c, t.assign(p_avail=t[a]))
            for a in ("1", "20"): t["s" + a] = notag(coef, p, t["c" + a].values)
            t["ppg"] = M.score({s: st[s] for s in M.PPR}); t["spg"] = t.ppg * M.pg_scale(coef["pg"][p], t.ppg); G.append(t)
    G = pd.concat(G, ignore_index=True); G = pd.concat([x.sort_values("std_pts", ascending=False).head(POOL[p]) for (_, _, p), x in G.groupby(["season", "k0", "position"])], ignore_index=True)
    G["y"], G["sh"] = G.ros_pts / G.ros_team_games, G.ros_games / G.ros_team_games; return G


def ridge(X, y, w):
    from sklearn.linear_model import RidgeCV; from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 12))).fit(X, y, ridgecv__sample_weight=w)


def notag(coef, p, a):
    """The sheet's chance for a player with no tag (M.chance): the no-tag line on step 2's chance."""
    b = coef["tags"]["base"][p]; return np.clip(b[0] * a + b[2], M.AV_LO, M.AV_HI)


def verdicts(G):
    for p, g in G.groupby("position"): assert np.allclose(g.s1.head(50), [M.chance(COEF["tags"], p, a, "", 0, 1) for a in g.c1.head(50)]), "not the sheet's own no-tag chance"
    ok = table(G.assign(pg=G.spg, a=G.s1, b=G.s20), "the sheet's numbers (these decide)"); table(G.assign(pg=G.ppg, a=G.c1, b=G.c20), "step 2, before the sheet's last lines (decides nothing)"); return ok


def table(G, lab):
    G["dm"], G["ds"] = (G.pg * G.b - G.y).abs() - (G.pg * G.a - G.y).abs(), (G.b - G.sh) ** 2 - (G.a - G.sh) ** 2; assert all((g.b != g.a).any() for _, g in G.groupby("position"))
    W = G.assign(n=1.0).groupby("pid")[["dm", "ds", "n"]].sum().values; v = W[np.random.default_rng(31).integers(0, len(W), (3000, len(W)))].sum(1)
    say(f"\nGraded on {lab}: {len(G)} player-cutoffs, {G.pid.nunique()} players, 2019-2025 (7 seasons), after Weeks 4-14, each season by fits on earlier ones; no injury tags")
    m1, s1 = (G.pg * G.a - G.y).abs().mean(), ((G.a - G.sh) ** 2).mean()
    for n, c, b, i in (("miss, PPR points a team game", "dm", m1, 0), ("chance, mean squared gap", "ds", s1, 1)):
        r = np.percentile(v[:, i] / v[:, 2], [2.5, 97.5]); say(f"{n}: one fit {b:.4f}, {FITS} halves {b + G[c].mean():.4f}, difference {G[c].mean():+.5f} [95% {r[0]:+.5f}, {r[1]:+.5f}] (point difference; range by bootstrap over players), lower in {int((G.groupby('season')[c].mean() < 0).sum())} of 7 | "
            + " ".join(f"{s} {x:+.4f}" for s, x in G.groupby("season")[c].mean().items()) + " | " + " ".join(f"{p} {x:+.4f}" for p, x in G.groupby("position")[c].mean().items()))
    say("spread of the chance (standard deviation): one fit " + f"{G.a.std():.4f}, {FITS} halves {G.b.std():.4f}; what happened {G.sh.std():.4f}"); return G.dm.mean() <= .005, G.ds.mean() <= 0


def still(pool, df, tg, F):
    """How far the sheet's own chance (2026 after Week 15, step 2 and the no-tag line) moves when one past player-season is left out."""
    coef = COEF; now = M.cutoff_frame(df, tg, 2026, 15, 18); T = pd.concat(F.values()); J, who = [], []
    for seed in range(1, 6):
        r = random.Random(seed); y = r.choice(sorted(T.season.unique())); p = r.choice(sorted(T[T.season == y].pid.unique())); who.append((p, y, T[(T.pid == p) & (T.season == y)].position.iloc[0]))
    N = {p: now[now.position == p].reset_index(drop=True) for p in M.POS}
    for p in M.POS: J += jobs(("base", p), T[T.position == p], M.feats(N[p]))
    for i, (pid, y, p) in enumerate(who):
        q = T[(T.position == p) & ~((T.pid == pid) & (T.season == y))]; J += [j for j in jobs((i, p), q, M.feats(N[p])) if j[0][1] == "one" or bits(pid, y)[j[0][1]]]
    hair = T.assign(std_targets=T.std_targets * (1 + 1e-9))
    for p in M.POS: J += jobs(("hair", p), hair[hair.position == p], M.feats(N[p]))
    J.sort(key=lambda j: -len(j[1])); R = dict(pool.map(one, J, chunksize=2))
    def sheet(raw, p):
        c = coef["stack"][p]["avail"]; a = np.clip(np.clip(raw, .02, 1) * c[0] + N[p].avail_to.values * c[1] + c[2], .02, 1); return 100 * notag(coef, p, a)
    b1 = {p: sheet(R[(("base", p), "one")], p) for p in M.POS}; b20 = {p: sheet(np.mean([R[(("base", p), b)] for b in range(FITS)], 0), p) for p in M.POS}; n = sum(len(N[p]) for p in M.POS); mv = []
    say(f"\nHow still: {n} players, 2026 after Week 15; one past player-season left out (points of chance; averages over the players at his position, the only ones who can move)")
    for i, (pid, y, p) in enumerate(who):
        k = [b for b in range(FITS) if bits(pid, y)[b]]; d1 = np.abs(sheet(R[((i, p), "one")], p) - b1[p]); d20 = np.abs(sheet(np.mean([R[((i, p), b)] if b in k else R[(("base", p), b)] for b in range(FITS)], 0), p) - b20[p]); mv.append((d1.mean(), d1.max(), d20.mean(), d20.max()))
        say(f"   draw {i + 1}: a {p} of {y} (in {len(k)} of {FITS} fits): one fit moves {d1.mean():.2f} on average, {d1.max():.1f} at most; {FITS} halves {d20.mean():.2f}, {d20.max():.1f}")
    a = np.mean(mv, 0); assert all(m[0] > 0 for m in mv), "a draw moved nothing"
    h1, h20 = (np.concatenate([np.abs(sheet(f(p), p) - b[p]) for p in M.POS]) for f, b in ((lambda p: R[(("hair", p), "one")], b1), (lambda p: np.mean([R[(("hair", p), b)] for b in range(FITS)], 0), b20))); assert h1.mean() > 0, "the hair moved nothing"
    d = np.concatenate([np.abs(b20[p] - b1[p]) for p in M.POS])
    say(f"   over the five: {a[0]:.2f} and {a[1]:.1f} -> {a[2]:.2f} and {a[3]:.1f}"); say(f"Every row changed by a hair, all {n} players: one fit {h1.mean():.2f} on average, {h1.max():.1f} at most; {FITS} halves {h20.mean():.2f}, {h20.max():.1f}"); say(f"The day it changes: the sheet's chance moves {d.mean():.2f} points on average, {d.max():.1f} at most, 5+ for {int((d >= 5).sum())} of {n}"); return a[2] <= a[0] / 2 and a[3] <= a[1] / 2 and h20.mean() <= h1.mean() / 2 and h20.max() <= h1.max() / 2


def main():
    t0 = time.time(); df, tg, F = frames(); self_test(F)
    if sys.argv[1:] == ["self"]: return
    say(f"# J31: {FITS} fits on halves against one fit; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}")
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with ProcessPoolExecutor(2) as pool: r3 = still(pool, df, tg, F); r1, r2 = verdicts(grade(pool, F))
    say(f"\nRule 1, miss no worse by more than 0.005: {'holds' if r1 else 'FAILS'} | Rule 2, chance no worse: {'holds' if r2 else 'FAILS'} | Rule 3, moves half as much or less: {'holds' if r3 else 'FAILS'} -> {'the 20 halves pass' if r1 and r2 and r3 else 'the single fit stays'}")
    say(f"({time.time() - t0:.0f} seconds)"); open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": assert sys.argv[1:] in (["self"], ["run"]), __doc__; main()
