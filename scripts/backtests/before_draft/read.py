#!/usr/bin/env python3
"""PLAN.md: how far off the projected points are when a board rank stands in for the pick. A reading.
usage: PYTHONPATH=~/jan_practice/nonet RAW_DIR=~/dec22_raw python3 read.py BOARD_CSV > out/read.txt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]; sys.argv = sys.argv[:1]
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "prospects_v3"), os.path.join(HERE, "..", "..")]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
import live_on_b2s as LB                    # noqa: E402
from wr_model import norm                   # noqa: E402
Y0, Y1 = 2011, 2021


def main():
    print(stamp(__file__)); E = pd.read_csv(BOARD, low_memory=False); E = E[E.draft_year.between(Y0, Y1) & E.pos_abbr.isin(["QB", "RB", "FB", "WR", "TE"]) & E.ovr_rk.notna()].copy()
    E["pos"], E["yr"] = E.pos_abbr.replace("FB", "RB"), E.draft_year.astype(int); E["k"] = E.player_name.map(norm) + "|" + E.yr.astype(str); E = E.sort_values("ovr_rk").drop_duplicates("k"); E["prk"] = E.groupby(["yr", "pos"]).ovr_rk.rank(method="first")
    print(f"ESPN's boards, {Y0}-{Y1}: {len(E)} ranked; by class {E.groupby('yr').size().to_dict()}"); out, off = [], []
    for p in LB.SPEC:
        D, d = LB.frame(p); A = D[D.yr.between(LB.FIRST, LB.LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); nm = A.n.where(A.n.notna(), A["name"]); A["k"] = nm.map(norm) + "|" + A.yr.astype(str)
        by = E[E.pos == p].drop_duplicates("k").set_index("k"); every = E.drop_duplicates("k").set_index("k"); A["bd_r"], A["bd_p"] = A.k.map(every.ovr_rk), A.k.map(by.prk)
        if p == "WR": A["bd_p"] = A.bd_p.where(A.bd_p.notna(), np.nan)
        G = A[A.yr.between(Y0, Y1)]; gone = G[G.bd_r.isna() & (G.pick <= 64)]; print(f"{p}: {len(G)} drafted, {G.bd_r.notna().mean():.0%} on the board; rounds 1-2 and not on it: {[f'{a} {b}' for a, b in zip(nm[gone.index], gone.yr)]}")
        for y in range(Y0, Y1 + 1):
            T, Q = A[A.yr != y], A[(A.yr == y) & A.bd_r.notna() & ((p != "WR") | A.bd_p.notna())]; B = Q.copy(); ks = LB.curve(T); X = np.stack(B.X.values).copy(); r = np.minimum(B.bd_r.values.astype(float), 262); X[:, 0] = np.log(B.bd_p.values + 2) if p == "WR" else np.log(r)
            if p == "RB":
                a, b = d["model"]["d3_ramp"]; real = np.stack(Q.X.values)[:, 2]; nf = B.nf.astype(float).values; m = d["model"]; nf = np.where(np.isnan(nf), 1 / (1 + np.exp(-(m["nf"]["intercept"] + m["nf"]["coef"] * np.log(r)))), nf)
                on = Q.pick.values > 105; assert np.allclose(real[on], nf[on]) and (real[~on] == 0).all(), "the backs' third input isn't the Day 3 no-forty"; X[:, 2] = np.clip((r - a) / (b - a), 0, 1) * nf
            B["X"] = list(X); P, V = [np.array([LB.project(q, ks) for q in LB.odds(p, T, z, "two", ks)]) for z in (Q, B)]
            out += [dict(pos=p, yr=y, pick=a, board=b, y=c, mid=q[0], pl=q[1], ip=q[2], mid_b=v[0], pl_b=v[1], ip_b=v[2]) for a, b, c, q, v in zip(Q.pick, Q.bd_r, Q.best_two, P, V)]
            U = by[(by.yr == y) & ~by.index.isin(A.k)]; off += [dict(pos=p, yr=y, board=b, prk=q) for b, q in zip(U.ovr_rk, U.prk)]
    R, U = pd.DataFrame(out), pd.DataFrame(off); ab = lambda a, b: float(np.abs(a - b).mean())
    print(f"\n{len(R)} drafted men with a rank, {len(U)} on the board who weren't drafted (or don't match a name): not scored\n"); print(f"{'':28s}{'men':>5s} {'miss at his pick':>17s} {'at the board rank':>18s} {'lean at the pick':>17s} {'at the rank':>12s}")
    def line(nm, q):
        if len(q) < 15: print(f"{nm:28s}{len(q):5d}  too few"); return
        print(f"{nm:28s}{len(q):5d} {ab(q.mid, q.y):17.2f} {ab(q.mid_b, q.y):18.2f} {(q.mid - q.y).mean():+17.2f} {(q.mid_b - q.y).mean():+12.2f}")
    for p in LB.SPEC:
        q = R[R.pos == p]; line(p, q)
        for a, b in ((1, 32), (33, 64), (65, 105), (106, 999)): line(f"  board rank {a}-{b}" if b < 999 else "  board rank 106 on", q[q.board.between(a, b)])
        r = np.random.default_rng(7); ys = sorted(q.yr.unique()); g = [(np.abs(v.mid_b - v.y) - np.abs(v.mid - v.y)).values for _, v in q.groupby("yr")]; z = [np.concatenate([g[i] for i in r.integers(0, len(g), len(g))]).mean() for _ in range(5000)]; print(f"  {p}: the rank costs {ab(q.mid_b, q.y) - ab(q.mid, q.y):+.2f} points [95% {np.quantile(z, .025):+.2f}, {np.quantile(z, .975):+.2f}]")
    q = R[(R.pos == "QB") & (R.y > 0)]; print(f"\nquarterbacks who had a season ({len(q)}): points if he plays missed by {ab(q.ip, q.y):.2f} at his pick, {ab(q.ip_b, q.y):.2f} at the board rank"); q = R[R.pos == "QB"]
    for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1.01)):
        txt = [f"{nm}: {m.sum()} men said {100 * q[c][m].mean():.0f} came {100 * (q.y[m] > 0).mean():.0f}" for nm, c in (("at his pick", "pl"), ("at the rank", "pl_b")) for m in [q[c].between(a, b, inclusive="left")] if m.sum()]; print(f"  chance to play {a:.0%}-{min(b, 1):.0%}   " + "   ".join(txt))
    print("\nhow far the pick was from the rank, men ranked in the first 105: middle distance " + ", ".join(f"{p} {np.abs(R.pick - R.board)[(R.pos == p) & (R.board <= 105)].median():.0f}" for p in LB.SPEC))
    w = n = t = 0
    for _, g in R.groupby(["pos", "yr"]):
        y = g.y.values; d = np.subtract.outer(y, y) > 0
        for c, k in (("mid", 0), ("mid_b", 1)):
            x = np.round(g[c].values + 1e-3 * g["pl" if c == "mid" else "pl_b"].values, 9); e = np.subtract.outer(x, x); s = (d & (e > 0)).sum() + .5 * (d & (e == 0)).sum()
            if k: t += s
            else: w += s
        n += d.sum()
    print(f"pairs put right inside a class and position ({n}): {100 * w / n:.1f}% at his pick, {100 * t / n:.1f}% at the board rank"); R.round(4).to_csv(os.path.join(HERE, "out", "rows.csv"), index=False)


if __name__ == "__main__": main()
