#!/usr/bin/env python3
"""A second count of lab.py's eight looks, from separate code. Filed with the plan, before the scored run.

    python3 recheck.py [--work DIR] [--selftest]      # after lab.py (same --work, same mode): reads out/lab.json (or out/selftest.json) and stops if a number is off

What is shared with lab.py: the tab's frame (main's own `frame()`), the two inputs files inputs.py wrote, and nothing else. The fits are the first lab's
second-count solver (../p2_refine/recheck.py: scipy's L-BFGS, a closed-form ridge), not scikit-learn and not the live code. The folds, the decay picked
inside them, the pick-against-rank line, the pooled slope (scipy again, not lab.py's Newton steps), the loss and the redraws are written again here.
It stops if a point differs from lab.py's by more than 0.0005, a range end by more than 0.0015, or a class count by more than the number of classes
whose own difference is within 0.00005 of zero (two solvers can't agree on the sign of a difference that small; the pooled slope moves odds that little).
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "p2_refine"))
import recheck as R      # the first lab's second count: its solver, its scaling, main's frame
SELF = "--selftest" in sys.argv; GRID = [.8, 1.0, .9, .7, .6]; CS = {"WR": .2, "RB": .3, "TE": .3, "QB": .3}; K = {"WR": 12, "RB": 14, "TE": 13, "QB": 10}      # looks at the position, both labs (PLAN.md)
IDEAS = {"WR": ["epa", "bo_gp", "pvr"], "RB": ["no_nf", "rounds"], "TE": ["pool"], "QB": ["sack", "pool"]}; TOL, TOL_END, NEAR = .0005, .0015, .00005


def centred(X, y, c, m0):
    """weights of the L2 logistic whose penalty pulls toward m0: sum of log losses + sum((w - m0)^2) / (2c), intercept free"""
    s = 2.0 * y - 1
    def f(w):
        m = s * (X @ w[1:] + w[0]); e = np.exp(-np.abs(m)); g = -s * np.where(m > 0, e / (1 + e), 1 / (1 + e)); return (np.maximum(-m, 0) + np.log1p(e)).sum() + ((w[1:] - m0) ** 2).sum() / (2 * c), np.r_[g.sum(), X.T @ g + (w[1:] - m0) / c]
    return minimize(f, np.r_[0.0, m0], jac=True, method="L-BFGS-B", options=dict(maxiter=5000, ftol=1e-15, gtol=1e-9)).x


class Side:
    def __init__(s, pos):
        s.pos, s.marks, s.head = pos, list(R.MARKS[pos][0]), R.MARKS[pos][1]; D, _ = R.TAB.frame(pos); D = D[(D.yr >= 2005) & (D.yr <= 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True)
        s.D, s.yr, s.best, s.X = D, D.yr.values.astype(int), D.best_two.values.astype(float), np.array(D.X.tolist(), float); s.new = s.yr >= 2011; s.lp = np.log(D.pick.values.astype(float)); s.rd = D.rd.values
        if SELF: o = pd.read_csv(os.path.join(HERE, "out", f"selftest_odds_{pos}.csv")); assert (o.yr.values == s.yr[s.new]).all() and np.allclose(o.pick.values, D.pick.values[s.new]); s.best[s.new] = o.scrambled_result.values
        if pos in ("WR", "QB"): s.I = D[["yr", "pick"]].astype({"yr": int, "pick": float}).merge(pd.read_csv(os.path.join(HERE, "out", f"inputs_{pos}.csv")).astype({"yr": int, "pick": float}), on=["yr", "pick"], how="left"); assert len(s.I) == len(D)

    def base(s, X, tr, te, M): return R.marks_ridge(X[tr], s.best[tr], s.yr[tr], X[te], M) if s.pos == "RB" else R.marks_logit(X[tr], s.best[tr], X[te], M, CS[s.pos], s.pos == "TE")
    def allmarks(s, P, rows): return np.mean([R.logloss(s.best[rows] >= k - 1e-9, P[:, j]) for j, k in enumerate(s.marks)], axis=0)

    def slope(s, rows, k):
        y = (s.best[rows] >= k - 1e-9) * 1.0
        if y.sum() in (0, len(y)): return None
        X = s.X[rows].copy(); X[:, 0] = s.lp[rows]; c = [j for j in range(X.shape[1]) if not (s.pos == "TE" and k <= 12 and j == 2)]; a, _ = R.scaled(X[:, c], X[:, c]); return centred(a, y, CS[s.pos], np.zeros(len(c)))[1]

    def model(s, idea, sides):
        X0 = s.X
        def f(tr, te, M):
            if idea == "tab": return s.base(X0, tr, te, M)
            if idea == "bo_gp": X = X0.copy(); X[:, 2] = s.I.eb_gp.values; return s.base(X, tr, te, M)
            if idea == "no_nf": return s.base(X0[:, :2], tr, te, M)
            if idea == "rounds": return s.base(np.column_stack([X0[:, :2], (s.rd >= 2) & (s.rd <= 3), s.rd >= 4]).astype(float), tr, te, M)
            if idea == "sack": return s.base(np.column_stack([X0, s.I.sk_pct.values, s.I.sk_miss.values]), tr, te, M)
            if idea == "plant": return s.base(np.column_stack([X0, s.plant]), tr, te, M)
            if idea == "pvr": r = np.log(np.exp(X0[:, 0]) - 2); A = np.column_stack([r[tr], np.ones(tr.sum())]); w = np.linalg.lstsq(A, s.lp[tr], rcond=None)[0]; return s.base(np.column_stack([X0, s.lp - (w[0] * r + w[1])]), tr, te, M)
            if idea == "epa":
                pct, cy = s.I.epa_pct.values, s.I.epa_cy.values; with_d = lambda d: np.column_stack([X0, pct * d ** (cy - 1), np.isnan(pct) * 1.0]); cls = np.unique(s.yr[tr])
                d = min(GRID, key=lambda d: sum(s.allmarks(s.base(with_d(d), tr & (s.yr != c), tr & (s.yr == c), s.marks), tr & (s.yr == c)).sum() for c in cls)); return s.base(with_d(d), tr, te, M)
            if idea == "pool":
                cls, out = np.unique(s.yr[tr]), []
                for k in M:
                    y = (s.best[tr] >= k - 1e-9) * 1.0; c = [j for j in range(X0.shape[1]) if not (s.pos == "TE" and k <= 12 and j == 2)]
                    if y.sum() == 0: out.append(np.full(int(te.sum()), .5 / (len(y) + 1))); continue
                    sl = [v for v in (o.slope(o.new & np.isin(o.yr, cls), o.head + k - s.head) for o in sides.values()) if v is not None]; a, b = R.scaled(X0[tr][:, c], X0[te][:, c]); m0 = np.zeros(len(c)); m0[0] = np.mean(sl) if sl else 0.0; w = centred(a, y, CS[s.pos], m0); out.append(1 / (1 + np.exp(-(w[0] + b @ w[1:]))))
                return np.minimum.accumulate(np.column_stack(out), axis=1)
            raise KeyError(idea)
        return f

    def held(s, f, M, kind):
        P = np.full((len(s.D), len(M)), np.nan)
        if kind == "old": P[~s.new] = f(s.new, ~s.new, M); return P
        for c in range(2016 if kind == "fwd" else 2011, 2024): te = s.yr == c; P[te] = f(s.new & ((s.yr < c) if kind == "fwd" else ~te), te, M)
        return P

    def grade(s, f):
        three = [s.head - (4 if s.pos == "QB" else 2), s.head, s.head + (4 if s.pos == "QB" else 2)]; G = {}; every = np.ones(len(s.D), bool)
        for kind in ("loco", "fwd") + (() if SELF else ("old",)): G[kind] = s.allmarks(s.held(f, s.marks, kind), every); G[kind + "_head"] = R.logloss(s.best >= s.head - 1e-9, s.held(f, three, kind)[:, 1])
        return G


def run(pos, sides, ref, say):
    s = sides[pos]; names = IDEAS[pos] + (["plant"] if SELF else []); G0 = s.grade(s.model("tab", sides)); new, old, fw = s.new, ~s.new, s.yr >= 2016; e0, a0 = np.nanmean(G0["loco_head"][new]), np.nanmean(G0["loco"][new]); worst = 0.0
    if SELF: s.plant = np.full(len(s.D), np.nan); s.plant[new] = s.best[new] + np.random.default_rng(7).normal(0, 3, len(s.D))[new]      # a stand-in plant: lab.py's own noise isn't shared, so the plant is counted for size only
    say(f"\n{pos}: the tab's error at {s.head}+ {e0:.4f}" + ("" if SELF else f" (lab.py {ref['err0']:.4f})") + f"; all marks {a0:.4f} (lab.py {ref['all0']:.4f})"); assert abs(a0 - ref["all0"]) < TOL and (SELF or abs(e0 - ref["err0"]) < TOL), (pos, e0, a0)
    for n in names:
        G = s.grade(s.model(n, sides)); d = (G["loco"] - G0["loco"])[new]; cls = s.yr[new]; by = pd.Series(d).groupby(cls); tot, cnt = by.sum().values, by.size().values; rng = np.random.RandomState(20261229)
        draws = np.array([(lambda i: tot[i].sum() / cnt[i].sum())(rng.randint(0, 13, 13)) for _ in range(20000)]); a = .10 / K[pos]
        got = dict(all=d.mean(), lo=np.percentile(draws, 100 * a / 2), hi=np.percentile(draws, 100 * (1 - a / 2)), head=(G["loco_head"] - G0["loco_head"])[new].mean(), won=int((tot < 0).sum()), wf=(G["fwd"] - G0["fwd"])[fw].mean(), no3=np.sort(d)[3:].mean())
        if not SELF: do, dh = (G["old"] - G0["old"])[old], (G["old_head"] - G0["old_head"])[old]; got.update(old=do.mean(), old_head=dh.mean(), old_no3=np.sort(do)[3:].mean(), old_head_no3=np.sort(dh)[3:].mean())
        if n == "plant": say(f"  plant     here {got['all']:+.4f} (its own noise; lab.py's plant {ref['ideas'][n]['all']:+.4f}): size only"); assert got["all"] < -.05; continue
        r = ref["ideas"][n]; line = []; near = int((np.abs(tot / cnt) < NEAR).sum())      # classes whose own difference is too close to 0 for two solvers to agree on its sign
        for k, v in got.items():
            tol = near if k == "won" else TOL_END if k in ("lo", "hi") else TOL; gap = abs(v - r[k]); worst = max(worst, gap if k not in ("lo", "hi", "won") else 0); line.append(f"{k} {v:+.4f}/{r[k]:+.4f}"); assert gap <= tol, (pos, n, k, v, r[k])
        say(f"  {n:8s} here/lab.py: " + "  ".join(line))
    return worst


if __name__ == "__main__":
    tag = "selftest" if SELF else "lab"; ref = json.load(open(os.path.join(HERE, "out", tag + ".json"))); lines = []; say = lambda x: (print(x, flush=True), lines.append(x))
    say(f"p2_more/recheck.py{' --selftest (scrambled results, as lab.py --selftest left them; no 2005-2010 lines)' if SELF else ''}: a second count from separate code. Classes 2011-2023 (13 classes), each held out; forward in time from 2016; 2005-2010 a check. Full-sample point differences in log loss, new minus the tab's model")
    sides = {p: Side(p) for p in IDEAS}; worst = max(run(p, sides, ref[p], say) for p in ref)
    say(f"\nall agree with lab.py: every point within {TOL} (largest gap {worst:.5f}), every range end within {TOL_END}, the same class counts but where a class's own difference is within {NEAR} of 0")
    open(os.path.join(HERE, "out", f"recheck{'_selftest' if SELF else ''}.txt"), "w").write("\n".join(lines) + "\n")
