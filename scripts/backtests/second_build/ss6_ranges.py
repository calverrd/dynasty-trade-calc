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
    PJ = S1.PJ; full = {**S1.BASE, "pass_int": -2}; K = PJ["r_info"]["kdst"]
    for name, R in [(v, {**S1.BASE, **c}) for v, c in S1.VARIANTS.items()] + [("league_C", S1.rules("C")), ("league_A", S1.rules("A"))]:
        pr = []
        for r in S1.cap(name)["ALL"]:
            g = rng(r["rng"]); s = r["id"]
            if not g or s not in PJ["r"]: continue
            ra, rb = S1.shown(s, full)[0], S1.shown(s, R)[0]; either = lambda x: [fix(x)] + ([fix(x - 1e-6), fix(x + 1e-6)] if abs(abs(x * 10 % 1) - .5) < 1e-6 else [])                             # exactly on a rounding edge: either way
            a, b = min(((a_, b_) for a_ in either(ra) for b_ in either(rb)), key=lambda q: abs(PJ["r"][s][2] * (q[1] / q[0] if q[0] >= .5 else 1) - g[2])); f = b / a if a >= .5 else 1          # full PPR = the site's own (-2 an interception); both numbers as printed, one decimal (first run: mine weren't)
            pr += [(f"{r['txt']} {w}", float(PJ["r"][s][i] * f), g[i]) for i, w in enumerate(("floor", "median", "ceiling"))]
        compare("6 floors and ceilings", f"{name.replace('league_', 'League ')}: the file's range in this scoring", pr, 0, exact=True, show=4)
    C = S1.cap("ppr"); pr = []
    for k, L in (("K", C["K"]), ("DST", C["DST"])):
        import ss4_kdst as S4
        S4.FILE = k == "DST"; v = S4.kicker(S4.KSTD) if k == "K" else S4.defense(S4.DSTD); S4.FILE = False; q = K[k]["q"]
        for r in L:
            g = rng(r["rng"])
            if not g: continue
            p = v[tm(r["txt"].split("·")[1].split()[0])]; p = fix(p) if k == "K" else p; z = [p * x for x in q] if k == "K" else [p + math.sqrt(max(p, 0) + 1) * x for x in q]; pr += [(f"{r['txt']} {w}", float(z[i]), g[i]) for i, w in enumerate(("floor", "median", "ceiling"))]
    compare("6 floors and ceilings", "kickers and D/ST, the written rule", pr, 0, exact=True, show=5)
    F, O = W.build(); X, M, nm = F["X"], F["M"], F["names"]; use = [nm.index(n) for n in ("snap_l4", "tgt_l4", "car_l4", "xfp_l4", "wsd", "g", "tddep", "imp", "fav", "total", "isQB", "isRB", "isWR")]
    tr = [i for i, m in enumerate(M) if m[5] == 1 and m[10] and 2021 <= m[1] < NOW and i in O]; A = np.array([[O[i][0]] + list(X[i][use]) for i in tr]); y = np.array([M[i][6] for i in tr]); print(f"   my range models: {len(tr)} player-games, 2021-2025, each projected by a fit on earlier seasons")
    byid = {F["g2s"][m[0]]: i for i, m in enumerate(M) if m[5] == 2 and m[0] in F["g2s"]}


    def fit(stop, seed):
        """floors, medians and ceilings around the shown number from one fit. stop "auto" = as the builder runs it (the library stops by itself past 10,000 rows, on a random tenth held out); False = the 300 rounds the words say"""
        Q = [Boost(loss="quantile", quantile=q, max_depth=4, learning_rate=.04, max_iter=300, min_samples_leaf=40, l2_regularization=5., early_stopping=stop, random_state=seed).fit(A, y) for q in (.2, .5, .8)]; o = {}
        for s, i in byid.items():
            v = S1.shown(s, full, tags=False)[0] if (S1.FEED.get(s) or {"stats": {}})["stats"].get("pts_ppr") is not None else PJ["p"].get(s, [None])[0]                       # no line from Sleeper: centred on our number alone, as the file says ("centred_on_ours")
            if v is not None: o[s] = [v] + list(X[i][use])
        P = np.maximum(np.sort(np.column_stack([q.predict(np.array(list(o.values()))) for q in Q]), 1), 0); return dict(zip(o, P)), [q.n_iter_ for q in Q]
    mine, rounds = fit("auto", 42); print("   rounds before it stopped by itself (floor, median, ceiling):", rounds)
    print("   players with a range: the file", len(PJ["r"]), "mine", len(mine)); top = sorted((s for s in mine if s in PJ["r"] and s in S1.FEED), key=lambda s: -S1.shown(s, full, tags=False)[0]); n = lambda s: f"{S1.FEED[s]['player']['first_name']} {S1.FEED[s]['player']['last_name']}"
    for g, lab in ((top[:150], "the 150 highest projections"), (top, "every player")):
        for i, w in enumerate(("floor", "median", "ceiling")): compare("6 floors and ceilings", f"{lab}: {w}, my own models", [(n(s), mine[s][i], PJ["r"][s][i]) for s in g], .3, big=1.5, unit=" points", show=4)
    out_ = []
    for s, g in PJ["r"].items():
        v = S1.shown(s, full)[0] if s in S1.FEED else None
        if v is not None and v > 0 and len(g) > 2 and not fix(g[0]) <= fix(v) <= fix(g[2]): q = S1.FEED[s]["player"]; out_.append((f"{q['first_name']} {q['last_name']}", fix(v), [fix(z) for z in g[:3]], "no line from Sleeper" if S1.FEED[s]["stats"].get("pts_ppr") is None else ""))
    print("   shown number outside its own range, full PPR:", len(out_), out_)
    o1, _ = fit("auto", 1); o2, _ = fit("auto", 2); o3, _ = fit(False, 0)
    for lab, a_, b_ in (("two of my own fits against each other, only the random tenth held out changed", o1, o2), ("300 rounds, as the words say, against the page", o3, {s: np.array(PJ["r"][s][:3]) for s in top[:150]})):
        d = np.abs(np.array([a_[s] - b_[s] for s in top[:150]])); print(f"   {lab}, the same 150 players: floor {d[:, 0].mean():.2f}, median {d[:, 1].mean():.2f}, ceiling {d[:, 2].mean():.2f} on average; at most {d[:, 0].max():.1f} / {d[:, 1].max():.1f} / {d[:, 2].max():.1f}")
    save("ss6")
