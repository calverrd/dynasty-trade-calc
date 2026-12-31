"""After J107's one run, no rule: does the right count carry into Rookies 2.0, which starts from these odds? Its own code (rookies_v2/ahead.py), classes 2011-2023, each held out, best two seasons of Years 2-4 (classes with a finished Year 4: 2011-2022).  python carry.py  ->  out/carry.txt"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import lab as J
sys.path.insert(0, os.path.join(HERE, "..", "rookies_v2"))
import numpy as np, ahead as H, forms as F, grade as G
S = F.SPEC["WR"]; WAS = open(os.path.join(HERE, "..", "rookies_v2", "ahead.txt")).read(); D0 = J.load(); real = G.LB.frame


def run(col):
    G.LB.frame = lambda pos: (D0.assign(X=D0[col]), None) if pos == "WR" else real(pos); R, W = G.load("WR"); R = R[R.yr <= G.LAST].reset_index(drop=True); W = W[W.yr <= G.LAST]; r, know = H.future("WR", R)
    H.SET["WR"] = Z = dict(R=R, S=S, yr=R.yr.values, real=r, learn=know, prior=H.draft_day("WR", R), D=H.season(R, W, S, H.KS), var=H.spread(W, R, S)); P = np.full((len(Z["D"]), 6), np.nan); d = P.copy()
    for c in np.unique(Z["yr"]): _, _, q, m, dd, *_ = H.one(("WR", c, "mean")); P[q], d[q] = m, dd
    return Z, P, d


if __name__ == "__main__":
    out = []; say = lambda s: (print(s, flush=True), out.append(s)); (Z, a, a0), (_, b, b0) = run("X0"), run("X1"); D = Z["D"]; v = Z["learn"][D.i.values]; ok = ~np.isnan(v); yr = Z["yr"][D.i.values]; Y = (v[:, None] >= np.array(S["rungs"]) - 1e-9) * 1.; h = S["rungs"].index(S["head"]); k = D.k.values
    e = J.loss(Y, a)[ok & (k == F.FINAL)].mean(); its = float(re.search(r"season end: ([\d.]+);", WAS).group(1)); assert abs(e - its) < 2e-4, f"not the tab's own error: {e:.4f}, {its}"      # receivers come first in that file; odds are clipped a little differently here
    n = len(np.unique(D.i.values[ok])); say(f"Rookies 2.0, receivers of 2011-2022, each class held out: {n}, {int((Z['learn'][np.unique(D.i.values[ok])] >= S['head']).sum())} at {S['head']}+ over Years 2-4. Log loss, the right count less the site's (below 0 is better), full-sample point differences")
    for name, m, x, y in [("draft day", k == 0, a0, b0)] + [(t, np.isin(k, K), a, b) for t, K in (("games 1-3", range(1, 4)), ("games 4-8", range(4, 9)), ("games 9-15", range(9, 16)), ("season end", [F.FINAL]))]:
        m = m & ok; q = J.loss(Y[m], y[m]) - J.loss(Y[m], x[m]); c = np.array([q[yr[m] == t].mean() for t in np.unique(yr[m])]); g = np.random.default_rng(7).integers(0, len(c), (20000, len(c))); lo, hi = np.percentile(c[g].mean(1), [5, 95]); say(f"  {name:11s} six marks {J.loss(Y[m], x[m]).mean():.4f} {q.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], better in {int((c < 0).sum())} of {len(c)} classes | 14+ {q[:, h].mean():+.4f} | largest move at 14+ {100 * np.abs(y[m] - x[m])[:, h].max():.0f} points")
    open(f"{HERE}/out/carry.txt", "w").write("\n".join(out) + "\n")
