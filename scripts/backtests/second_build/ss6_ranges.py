"""Start/sit 6: floors, medians and ceilings.
  A. the written scaling: other scorings = the full-PPR range x his projection there / in full PPR (N153); kickers = projection x the file's three ratios; D/ST = projection + sqrt(projection + 1) x the file's three values (N136)
  B. the ranges themselves: quantile boosting (depth 4, 300 rounds, rate 0.04, 40 a leaf, L2 5) on my own 2021-2025 projections, each season by a fit on the seasons before it, read off at the shown projection (N134-N136)
usage: python3 ss6_ranges.py"""
import re
from sklearn.ensemble import HistGradientBoostingRegressor as Boost
from common import *
import ss1_proj as S1
import weekly as W


def rng(t):
    m = re.search(r"Floor (-?[\d.]+) · median (-?[\d.]+) · ceiling (-?[\d.]+)", t.replace("−", "-")); return tuple(float(x) for x in m.groups()) if m else None

if __name__ == "__main__":
    PJ = S1.PJ; full = {**S1.BASE}; K = PJ["r_info"]["kdst"]
    for name, R in [(v, {**S1.BASE, **c}) for v, c in S1.VARIANTS.items()] + [("league_C", S1.rules("C")), ("league_A", S1.rules("A"))]:
        pr = []
        for r in S1.cap(name)["ALL"]:
            g = rng(r["rng"]); s = r["id"]
            if not g or s not in PJ["r"]: continue
            a, b = S1.shown(s, full)[0], S1.shown(s, R)[0]; f = 1 if name == "ppr" else b / a if a >= .5 else None
            if f is None: continue
            pr += [(f"{r['txt']} {w}", fix(PJ["r"][s][i] * f), g[i]) for i, w in enumerate(("floor", "median", "ceiling"))]
        compare("6 floors and ceilings", f"{name.replace('league_', 'League ')}: the file's range in this scoring", pr, 0, exact=True, show=4)
    C = S1.cap("ppr"); pr = []
    for k, L in (("K", C["K"]), ("DST", C["DST"])):
        import ss4_kdst as S4
        v = S4.kicker(S4.KSTD) if k == "K" else S4.defense(S4.DSTD); q = K[k]["q"]
        for r in L:
            g = rng(r["rng"])
            if not g: continue
            p = v[tm(r["txt"].split("·")[1].split()[0])]; z = [p * x for x in q] if k == "K" else [p + math.sqrt(max(p, 0) + 1) * x for x in q]; pr += [(f"{r['txt']} {w}", fix(z[i]), g[i]) for i, w in enumerate(("floor", "median", "ceiling"))]
    compare("6 floors and ceilings", "kickers and D/ST, the written rule", pr, 0, exact=True, show=5)
    F, O = W.build(); X, M, nm = F["X"], F["M"], F["names"]; use = [nm.index(n) for n in ("l4_snap", "tgt4", "car4", "l4_xfp", "wsd", "g", "imp", "fav", "total", "l4_tsh", "l4_csh", "isQB", "isRB", "isWR", "isTE")]
    tr = [i for i, m in enumerate(M) if m[5] == 1 and 2021 <= m[1] < NOW and i in O]; A = np.array([[O[i][0]] + list(X[i][use]) for i in tr]); y = np.array([M[i][6] for i in tr]); print(f"   my range models: {len(tr)} player-games, 2021-2025, each projected by a fit on earlier seasons")
    Q = [Boost(loss="quantile", quantile=q, max_depth=4, learning_rate=.04, max_iter=300, min_samples_leaf=40, l2_regularization=5., early_stopping=False, random_state=0).fit(A, y) for q in (.2, .5, .8)]; byid = {F["g2s"][m[0]]: i for i, m in enumerate(M) if m[5] == 2}; mine = {}
    for s, i in byid.items():
        v = S1.shown(s, full, tags=False)[0]
        if v is not None: mine[s] = np.maximum(np.sort([float(q.predict(np.array([[v] + list(X[i][use])]))[0]) for q in Q]), 0)
    top = sorted((s for s in mine if s in PJ["r"]), key=lambda s: -S1.shown(s, full, tags=False)[0]); n = lambda s: f"{S1.FEED[s]['player']['first_name']} {S1.FEED[s]['player']['last_name']}"
    for g, lab in ((top[:150], "the 150 highest projections"), (top, "every player")):
        for i, w in enumerate(("floor", "median", "ceiling")): compare("6 floors and ceilings", f"{lab}: {w}, my own models", [(n(s), mine[s][i], PJ["r"][s][i]) for s in g], .3, big=1.5, unit=" points", show=4)
    save("ss6")
