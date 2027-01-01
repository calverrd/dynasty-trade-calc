"""J145 (PLAN.md): pairs across positions, and what each position scored at the same number. look() and trial() are the fix the plan gives up on.
usage: PYTHONPATH=~/jan_practice/nonet python lab.py {--trial | --run}"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
LEAST, NEAR, LEARN, DRAWS, LEAN = 6.0, 3.0, (6.0, 16.0), 2000, 1.0      # NUMBERS N333
POS, BANDS = ("RB", "WR", "TE"), ((6, 9), (9, 12), (12, 16))


def rows(pos=POS):
    R = pd.read_pickle(os.path.expanduser("~/proj_lab/crowd/R.pkl"))[["season", "week", "position", "ppr", "now", "sl"]]
    return R[R.position.isin(pos) & (R.now >= LEAST) & (R.sl >= LEAST)].reset_index(drop=True)


def pairs(R, a, b, across=True, with_=None):
    """by week: [pairs, right by a, right by b]. Pairs within NEAR on either number; across positions, or inside one; with_: one man has to be at it"""
    out = {}
    for k, g in R.groupby(["season", "week"]):
        p, y, A, B = g.position.to_numpy(), g.ppr.to_numpy(), g[a].to_numpy(), g[b].to_numpy(); i, j = np.triu_indices(len(g), 1)
        m = ((p[i] != p[j]) if across else (p[i] == p[j])) & ((np.abs(A[i] - A[j]) <= NEAR) | (np.abs(B[i] - B[j]) <= NEAR)) & (y[i] != y[j])
        if with_: m &= (p[i] == with_) != (p[j] == with_)
        i, j = i[m], j[m]; s = np.sign(y[i] - y[j]); r = lambda q: ((np.sign(q[i] - q[j]) * s) + 1).sum() / 2; out[k] = (len(i), r(A), r(B))
    return pd.DataFrame(out, index=["n", "a", "b"]).T


def gap(W, rng, draws=DRAWS):
    """a less b in pairs of 100, and its 95% range with weeks drawn inside their seasons"""
    T = W.to_numpy(float); S = [np.flatnonzero(W.index.get_level_values(0) == s) for s in sorted(set(W.index.get_level_values(0)))]; f = lambda t: 100 * (t[:, 1].sum() - t[:, 2].sum()) / t[:, 0].sum()
    D = [f(T[np.concatenate([rng.choice(s, len(s)) for s in S])]) for _ in range(draws)]; return f(T), np.quantile(D, .025), np.quantile(D, .975), [f(T[s]) for s in S]


def offset(R, y):
    """points less the number for each position, on the seasons before y"""
    L = R[(R.season < y) & R.now.between(*LEARN)]; return (L.ppr - L.now).groupby(L.position).mean()


def look(R, rng, draws=DRAWS):
    X = R[R.season >= 2023].copy(); X["moved"] = X.now
    for y in (2023, 2024, 2025): o = offset(R, y); m = X.season == y; X.loc[m, "moved"] = X.now[m] + X.position[m].map(o)
    g, lo, hi, by = gap(pairs(X, "moved", "now"), rng, draws); return g, lo, hi, by, bool(lo > 0 and min(by) > 0)


def trial():
    rng, R = np.random.default_rng(145), rows(); won = {}
    for what, lean in (("backs score 1.0 more", LEAN), ("no position leans", 0.)):
        n, G = 0, []
        for _ in range(20):
            Q = R.copy(); e = Q.ppr - Q.now; e -= e.groupby(Q.position).transform("mean")      # the real misses with any lean by position taken out, dealt again inside position and size
            Q["ppr"] = Q.now + e.groupby([Q.position, (Q.now // 3)]).transform(lambda v: rng.permutation(v.to_numpy())) + lean * (Q.position == "RB"); z = look(Q, rng, 300); n += z[4]; G.append(z[0])
        won[what] = n; print(f"{what}: passes {n} of 20; pairs across positions {np.mean(G):+.2f} in 100 once it is learned")
    ok = won["backs score 1.0 more"] >= 16 and won["no position leans"] <= 2; print("the trial holds" if ok else "the trial fails: the real offset isn't read"); return ok


def main():
    print(stamp(__file__)); rng, R = np.random.default_rng(145), rows(); print(f"{len(R)} men at {LEAST:g}+ on both numbers, 2022-2025: " + ", ".join(f"{p} {n}" for p, n in R.position.value_counts().items()))
    if "--trial" in sys.argv: trial(); return
    for what, a in (("across positions", True), ("inside a position", False)):
        W = pairs(R, "now", "sl", a); t = W.sum(); g, lo, hi, by = gap(W, rng); print(f"{what}: {int(t.n):,} pairs, right in 100: ours {100 * t.a / t.n:.1f}, Sleeper {100 * t.b / t.n:.1f}; ours less Sleeper {g:+.2f} [{lo:+.2f}, {hi:+.2f}]; 2022-2025 " + " ".join(f"{x:+.2f}" for x in by))
    print("What each position scored at the same number (points less ours | points less Sleeper's), men")
    for lo, hi in BANDS: print(f"  {lo}-{hi}: " + "; ".join(f"{p} {(lambda q, s: f'{(q.ppr - q.now).mean():+.2f} ({len(q)}) | {(s.ppr - s.sl).mean():+.2f}')(R[(R.position == p) & R.now.between(lo, hi, inclusive='left')], R[(R.position == p) & R.sl.between(lo, hi, inclusive='left')])}" for p in POS))
    Q = rows(("QB",) + POS); W = pairs(Q, "now", "sl", True, "QB"); t = W.sum(); g, lo, hi, by = gap(W, rng); print(f"a quarterback against one of the three: {int(t.n):,} pairs, ours {100 * t.a / t.n:.1f}, Sleeper {100 * t.b / t.n:.1f}; {g:+.2f} [{lo:+.2f}, {hi:+.2f}]; 2022-2025 " + " ".join(f"{x:+.2f}" for x in by))
    print("  quarterbacks, points less ours: " + "; ".join(f"{a}-{b} {(lambda q: f'{(q.ppr - q.now).mean():+.2f} ({len(q)})')(Q[(Q.position == 'QB') & Q.now.between(a, b, inclusive='left')])}" for a, b in ((9, 13), (13, 17), (17, 25))))
    print("by season, points less ours at 6 to 16: " + "; ".join(f"{p} " + " ".join(f"{(q.ppr - q.now).mean():+.2f}" for _, q in R[(R.position == p) & R.now.between(*LEARN)].groupby("season")) for p in POS))


if __name__ == "__main__": main()
