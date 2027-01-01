"""J127, PLAN.md: a prospect's own odds at six marks against his tier's record, for best two seasons and for any year so far. Classes 2011-2023, each held out.

Usage: python lab.py [--selftest]        Totals only.
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); SELF = "--selftest" in sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(HERE, "..", "prospects_v3"))
import live_on_b2s as L  # noqa: E402
STRIPS, BANDS, DRAWS, LEAST = ("two", "any"), [0, .10, .25, .50, .75, 1.0001], 10000, 60


def tiers(pos, head): return np.array([next(n for n, c in L.SPEC[pos]["tiers"].items() if 100 * x >= c) for x in head])


def rows(pos, A):
    """one row a player, strip and mark: what his own held-out odds say, what his tier's record says, and whether he got there"""
    A = A.sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); M, f = L.SIX[pos], lambda label, m: lambda T, Q: L.odds(pos, T, Q, label, m); own = {k: L.held(A, f(k, M)) for k in STRIPS}
    own["any"] = np.maximum(own["any"], own["two"]); S = L.SPEC[pos]; head = lambda T, Q: L.odds(pos, T, Q, "two", [S["second"], S["head"], S["top"]])[:, 1:2]; out = []
    for y in sorted(A.yr.unique()):      # the other classes' tiers are worked out without this one too, or its results would be in the record it's judged against
        T, me = A[A.yr != y], np.where(A.yr == y)[0]; mine, theirs = tiers(pos, head(T, A[A.yr == y])[:, 0]), tiers(pos, L.held(T, head)[:, 0])
        for k in STRIPS:
            hit = lambda D: D[f"best_{k}"].values[:, None] >= np.array(M) - 1e-9; H, h = hit(T), hit(A)
            for i, t in zip(me, mine):
                base = H[theirs == t].mean(0) if (theirs == t).any() else H.mean(0); out += [(pos, y, k, m, own[k][i, j], base[j], h[i, j]) for j, m in enumerate(M)]
    return pd.DataFrame(out, columns=["pos", "yr", "strip", "mark", "own", "tier", "hit"])


def grade(R, say=print):
    res = {}
    for k in STRIPS:
        g = R[R.strip == k].copy(); y = g.hit.astype(float); g["d"] = (g.own - y) ** 2 - (g.tier - y) ** 2; c = g.groupby("yr").d.agg(["sum", "size"]).values; i = np.random.default_rng(127).integers(0, len(c), (DRAWS, len(c)))
        lo, hi = np.percentile(c[i, 0].sum(1) / c[i, 1].sum(1), [1.25, 98.75]); n = len(c); low = int((c[:, 0] < 0).sum()); one = g.d.mean() < 0 and hi < 0 and low >= 9
        say(f"\n{dict(two='Best two seasons of Years 1-3 (QB: best one)', any='A season at each mark, any year so far')[k]}: {len(g) // 6} players of {n} classes ({g.yr.min()}-{g.yr.max()}), six marks each")
        say(f"  Brier: own odds {((g.own - y) ** 2).mean():.4f}, his tier's record {((g.tier - y) ** 2).mean():.4f}: {g.d.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}], lower in {low} of {n} classes (needs 9): {'yes' if one else 'no'}")
        say("  by position: " + ", ".join(f"{p} {v.d.mean():+.4f}" for p, v in g.groupby("pos", sort=False))); two = True
        for a, b in zip(BANDS, BANDS[1:]):
            v = g[(g.own >= a) & (g.own < b)]
            if len(v): off = 100 * (v.hit.mean() - v.own.mean()); two &= len(v) < LEAST or abs(off) <= 5; say(f"  said {100 * a:3.0f}-{min(100, 100 * b):3.0f}%: {len(v):5d} calls, said {100 * v.own.mean():4.1f}%, did {100 * v.hit.mean():4.1f}% ({off:+.1f}){'' if len(v) >= LEAST else ', too few to count'}")
        say(f"  {'PASSES' if one and two else 'does not pass'}"); res[k] = (bool(one), bool(two))
    return res


def selftest():
    n = 0; quiet = lambda *a: None
    def ok(c, what):
        nonlocal n; n += 1; print("PASS" if c else "FAIL", what); assert c, what
    rng = np.random.default_rng(4); R = pd.DataFrame([(p, y, k, m) for p in L.SPEC for y in range(2011, 2024) for _ in range(20) for k in STRIPS for m in L.SIX[p]], columns=["pos", "yr", "strip", "mark"]); q = rng.uniform(.01, .95, len(R)); R["own"], R["tier"], R["hit"] = q, q.mean(), rng.random(len(R)) < q
    a = grade(R, quiet); ok(all(all(v) for v in a.values()), f"odds that are right beat one rate for all, and the bands hold: {a}")
    b = grade(R.assign(own=R.tier, tier=R.own), quiet); ok(not any(v[0] for v in b.values()), "the other way round they don't")
    c = grade(R.assign(own=np.clip(R.own * 1.25, 0, .99)), quiet); ok(not any(v[1] for v in c.values()), "odds a quarter too high fail the bands")
    A = L.frame("TE")[0]; A = A[A.yr.between(L.FIRST, L.LAST)]; ok(A.yr.max() == 2023, "no class after 2023"); x = rows("TE", A); B = A.copy(); last = B.yr == 2023; B.loc[last, "best_two"], B.loc[last, "best_any"] = 30.0, 30.0; z = rows("TE", B)
    w = x.yr == 2023; ok(np.allclose(x.own[w], z.own[w]) and np.allclose(x.tier[w], z.tier[w]) and not np.allclose(x.own[~w], z.own[~w]), "a class's own results never reach its odds or its tier's record; the others' do")
    v = x.own.values.reshape(-1, 6); ok((np.diff(v, axis=1) <= 1e-12).all() and (x.own[x.strip == "any"].values >= x.own[x.strip == "two"].values - 1e-12).all(), "never rising with the mark, any year never below best two"); print(n, "checks pass")


if __name__ == "__main__":
    if SELF: selftest(); sys.exit()
    print("J127, one run."); grade(pd.concat([rows(p, (lambda D: D[D.yr.between(L.FIRST, L.LAST)])(L.frame(p)[0])) for p in L.SPEC], ignore_index=True))
