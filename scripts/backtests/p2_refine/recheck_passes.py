#!/usr/bin/env python3
"""A second count of the three results that passed (WR `committee`, WR `half_v3`, RB `half_v3`). Written Dec 28 2026 AFTER lab.py's scored run, because
recheck.py (filed before it) covers the single ideas and `all_in` only, and the passes turned out to be averages. It scores nothing new: the same three
forms, counted again from separate code, test by test.

    python3 recheck_passes.py [--work DIR]

The tab's odds and the single "adds" models come from recheck.py's own fits (scipy's solver, its own folds). v3's odds come from v3's own code through
v3's own fold loop (`held_out`), not lab.py's, and are held against the file v3's lab saved. The averaging, the loss, the redraws (another seed, another
routine), the forward-in-time folds, the best-three rule and the 2005-2010 check are written again here. It stops if a point differs from lab.py's by
more than 0.0005, a range end by more than 0.0015, or a count or a verdict at all.
"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import recheck as R      # recheck.py's fits; it shares nothing with lab.py
TAB, V3 = R.TAB, R.V3; W, PM = TAB.W, TAB.PM
K = {"WR": 9, "RB": 12}      # looks at the position (PLAN.md): the range is 90% divided over them


def lg(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p) - np.log1p(-p)
def inv(x): return 1 / (1 + np.exp(-x))


def one(pos, form, ref, say):
    marks, head = list(R.MARKS[pos][0]), R.MARKS[pos][1]; three = [head - 2, head, head + 2]; D, _ = TAB.frame(pos); D = D[(D.yr >= 2005) & (D.yr <= 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True)
    yr, best, X0 = D.yr.values, D.best_two.values.astype(float), np.array(D.X.tolist(), float); new = yr >= 2011; E = {k: np.asarray(v, float) for k, v in R.extras(pos, D).items()}
    def tab(tr, te, M, cols=()):
        X = np.hstack([X0] + [E[c][:, None] for c in cols]) if cols else X0
        return R.marks_ridge(X[tr], best[tr], yr[tr], X[te], M) if pos == "RB" else R.marks_logit(X[tr], best[tr], X[te], M, .2, False)
    # v3 by its own code and its own fold loop
    A = (W.on(W.load(os.path.join(V3, "wr_inputs.csv")), "two") if pos == "WR" else PM.on(PM.load(pos), "two")); A = D[["yr", "pick"]].merge(A, on=["yr", "pick"], how="left"); assert np.allclose(A.best.values, best)
    f3 = W.v3 if pos == "WR" else PM.new(PM.SPEC[pos]); ho = W.held_out if pos == "WR" else PM.held_out; An, Ao = A[new].reset_index(drop=True), A[~new].reset_index(drop=True)
    v_loco, v_fwd, v_old = ho(An, f3), ho(An, f3, 2016), f3(An, Ao)
    saved = pd.read_csv(os.path.join(V3, f"{pos.lower()}_odds.csv")); j = An[["yr", "pick"]].merge(saved, on=["yr", "pick"], how="left"); gap = float(np.abs(100 * v_loco - j[[f"two_p{k}" for k in marks]].values).max()); assert gap < .01, gap
    def fold(kind, M, cols=()):
        P = np.full((len(D), len(M)), np.nan)
        for c in range(2016 if kind == "fwd" else 2011, 2024): te = yr == c; tr = new & ((yr < c) if kind == "fwd" else ~te); P[te] = tab(tr, te, M, cols)
        if kind == "old": P[:] = np.nan; P[~new] = tab(new, ~new, M, cols)
        return P
    def mix(kind, M):
        t = fold(kind, M); idx = [marks.index(k) for k in M]
        if form == "half_v3":
            v = np.full_like(t, np.nan)
            if kind == "loco": v[new] = v_loco[:, idx]
            if kind == "fwd": v[new] = v_fwd[:, idx]
            if kind == "old": v[~new] = v_old[:, idx]
            return t, inv((lg(t) + lg(v)) / 2)
        return t, inv(np.mean([lg(t)] + [lg(fold(kind, M, c)) for c in R.SINGLES[pos].values()], axis=0))
    def per_player(P, M): return np.mean([R.logloss(best >= k - 1e-9, P[:, i]) for i, k in enumerate(M)], axis=0)
    out = {}
    for kind in ("loco", "fwd", "old"):
        t, m = mix(kind, marks); out[kind] = per_player(m, marks) - per_player(t, marks); t3, m3 = mix(kind, three); out[kind + "_head"] = R.logloss(best >= head - 1e-9, m3[:, 1]) - R.logloss(best >= head - 1e-9, t3[:, 1])
    d = out["loco"][new]; cls = yr[new]; by = pd.Series(d).groupby(cls); tot, cnt = by.sum().values, by.size().values; rng = np.random.RandomState(20261228); draws = np.array([(lambda i: tot[i].sum() / cnt[i].sum())(rng.randint(0, 13, 13)) for _ in range(20000)])
    a = .10 / K[pos]; got = dict(all=d.mean(), lo=np.percentile(draws, 100 * a / 2), hi=np.percentile(draws, 100 * (1 - a / 2)), head=out["loco_head"][new].mean(), won=int((tot < 0).sum()), wf=np.nanmean(out["fwd"][yr >= 2016]), no3=np.sort(d)[3:].mean(), old=out["old"][~new].mean(), old_head=out["old_head"][~new].mean())
    tests = [got["hi"] < 0, got["head"] <= 0, got["won"] >= 8, got["wf"] <= 0, got["no3"] <= 0, got["old"] <= 0, True]
    say(f"\n{pos} {form}: v3's odds by its own code against its saved file, largest gap {gap:.3f} points")
    for k, v in got.items():
        r = ref[k]; tol = 0 if k == "won" else .0015 if k in ("lo", "hi") else .0005; say(f"  {k:9s} here {v:+.4f}   lab.py {r:+.4f}   apart {abs(v - r):.5f}"); assert abs(v - r) <= tol, (pos, form, k, v, r)
    say(f"  tests 1-7 here {''.join('Y' if x else 'n' for x in tests)}   lab.py {''.join('Y' if x else 'n' for x in ref['tests'])}"); assert [bool(x) for x in tests] == ref["tests"] and ref["pass"]


if __name__ == "__main__":
    ref = json.load(open(os.path.join(HERE, "out", "lab.json"))); lines = []; say = lambda x: (print(x, flush=True), lines.append(x))
    say("p2_refine/recheck_passes.py: the three passes counted again from separate code (written after the scored run; nothing new is scored). Classes 2011-2023, 13 classes, each held out; forward in time from 2016; 2005-2010 a check")
    for pos, form in (("WR", "committee"), ("WR", "half_v3"), ("RB", "half_v3")): one(pos, form, ref[pos]["ideas"][form], say)
    say("\nall three agree with lab.py: every point within 0.0005, every range end within 0.0015, the same class counts and the same seven test results")
    open(os.path.join(HERE, "out", "recheck_passes.txt"), "w").write("\n".join(lines) + "\n")
