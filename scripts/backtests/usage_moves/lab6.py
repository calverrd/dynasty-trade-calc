"""J70 fifth set (PLAN6.md, filed with this file). python3 -W ignore lab6.py REPO FEATS RAW [--dry]"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv.insert(4, "--dev"); __file__ = os.path.join(HERE, "lab3.py")
exec(compile(open(__file__).read().split('\nif MODE == "--dev":')[0], "lab3.py", "exec"))
ROUTES, SC6 = 2016, range(2019, 2026)
def routes(y):
    _, P = br.load_stats(ROOT, y); T = pd.read_pickle(f"{FEATS}/f_{y}.pkl")[1]; db = {(t.tm, t.w): t.db for t in T.itertuples()}; o = []
    for t in D[D.y == y].itertuples():
        rs = P[t.id]["rows"]; g = [r for r in rs if r["w"] <= t.W]; now = [r for r in g if t.W - 3 <= r["w"]][-3:]; be = g[:len(g) - len(now)]; e = dict(ix=t.Index)
        def pair(rows):
            z = [r for r in rows if r["rt"] and db.get((r["tm"], r["w"]))]; a, b = sum(r["rt"] for r in z), sum(db[(r["tm"], r["w"])] for r in z); return (min(1., a / b) if b else 0., sum(r["tgt"] for r in z) / a if a else 0., len(z))
        for k, rows in (("b", be), ("n3", now), ("n1", now[-1:]), ("e1", g[:-1]), ("nx", [r for r in rs if t.W < r["w"] <= t.W + 4][:3])): e[f"{k}_ros"], e[f"{k}_tprr"], e[f"{k}_rn"] = pair(rows)
        o.append(e)
    return pd.DataFrame(o).set_index("ix")
D = D[D.y >= ROUTES].copy(); D = D.join(pd.concat([routes(y) for y in range(ROUTES, LAST + 1)])); NEW = [f"{w}_{k}" for w in ("b", "n3", "n1") for k in ("ros", "tprr")]; assert D[NEW].notna().all().all() and (D.b_rn > 0).mean() > .97 and .3 < D.b_ros[D.pos == "WR"].mean() < .95, D[NEW].describe()
def fit6(cols):
    o = pd.Series(np.nan, index=D.index)
    for s in SC6:
        t = fc[s].reindex(D.index)
        for p in ("RB", "WR", "TE"): tr, te = D[(D.y < s) & (D.pos == p) & t.notna()], D[(D.y == s) & (D.pos == p)]; o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[cols], t[tr.index]).predict(te[cols])
    return o
b, q = fit6(X), fit6(X + NEW); lb, l = lists(b, SC6), lists(q, SC6); rng = np.random.default_rng(1229); same = l.index.isin(lb.index).mean(); assert same < .99
d = gain(l, "bx") - gain(lb, "bx"); per = d.groupby(level="y").mean(); pp = (gain(l, "bp") - gain(lb, "bp")).mean(); s = sq(q, SC6) - sq(b, SC6); lo, hi = np.percentile([np.concatenate(z).mean() for z in (lambda B: [[B[i] for i in rng.integers(0, len(B), len(B))] for _ in range(20000)])([g.values[i:i + 4] for _, g in d.groupby(level="y") for i in range(0, len(g), 4)])], [.5, 99.5])
print(f"{'DRY RUN' + chr(10) if DRY else ''}Look 10, routes, scored {SC6[0]}-{SC6[-1]}, trained from {ROUTES}: list gain {gain(lb, 'bx').mean():+.3f} -> {gain(l, 'bx').mean():+.3f} ({d.mean():+.3f}, k=10 range {lo:+.3f} to {hi:+.3f}), better in {(per > 0).sum()} of {len(per)} seasons; real points {pp:+.3f}; squared miss {s.mean():+.3f}, better in {(s < 0).sum()} of {len(s)}; {same:.0%} same names: "
      f"{'PASS' if lo > 0 and (per > 0).sum() >= 5 and pp >= 0 else 'fail'}")
for p in (("WR",), ("TE",), ("WR", "TE"), ("RB",)): g = lambda L: (L.bx * L.sg)[L.pos.isin(p)].mean(); z = D[D.y.isin(SC6) & D.pos.isin(p) & D.floor & D.bx.notna()]; print(f"  {'/'.join(p)}: listed players moved {g(lb):+.2f} -> {g(l):+.2f}; squared miss over everyone {((z.bx - b[z.index]) ** 2).mean():.3f} -> {((z.bx - q[z.index]) ** 2).mean():.3f}")
J = D[(D.nx_rn >= 2) & (D.e1_rn >= 3) & (D.n1_rn > 0) & D.pos.isin(["WR", "TE"])]
for lab_, up in (("up", 1), ("down", -1)): z = J[(J.n1_ros - J.e1_ros) * up >= .15]; print(f"  WR/TE one-game jumps {lab_} of 15+ points of route share, 2016-2025: {((z.nx_ros - z.e1_ros).sum() / (z.n1_ros - z.e1_ros).sum()):.0%} still there over the next 3 ({len(z)}); the same games' snaps {((z.nx_snap - z.e1_snap).sum() / (z.n1_snap - z.e1_snap).sum()):.0%}")
