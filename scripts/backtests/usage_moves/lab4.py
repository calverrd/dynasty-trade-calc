"""J70 look 8 (PLAN4.md, filed with this file): the QB list with a guard. python3 -W ignore lab4.py REPO FEATS RAW [--dry]"""
import os, sys
S3 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab3.py")).read(); sys.argv.append("--qb"); __file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab3.py")
exec(compile(S3, "lab3.py", "exec"))   # look 7 as scored: prints its own line, leaves D, A, C, gain, rng
base = gain(C, "bx").mean()
for cut in (3, 2, 4, 5):
    G = []
    for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
        for sg in (1, -1): G.append(g[((g.d3 * sg >= cut) | (g.d1 * sg >= cut)) & (g.pred * sg > 0)].assign(sg=sg, k=g.pred * sg).nlargest(5, "k"))
    G = pd.concat(G); d = gain(G, "bx") - gain(A, "bx"); per = d.groupby(level="y").mean(); bs = per.values[rng.integers(0, len(per), (10000, len(per)))].mean(1); lo, hi = np.percentile(bs, [5, 95]); own = gain(G, "bx"); ok = lo > 0 and (per > 0).mean() >= .75 and own.mean() > 0 and own.mean() >= base
    print(f"{'Look 8' if cut == 3 else '  report'}, moved {cut}+: {len(G)} places (look 7 had {len(C)}); expected points {own.mean():+.2f} (look 7 {base:+.2f}, plain list {gain(A, 'bx').mean():+.2f}; against plain 90% range {lo:+.3f} to {hi:+.3f}), better in {(per > 0).sum()} of {len(per)}; real points {gain(G, 'bp').mean():+.2f}" + (f": {'PASS' if ok else 'fail'}" if cut == 3 else ""))
