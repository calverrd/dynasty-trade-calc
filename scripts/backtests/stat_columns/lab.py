"""J112 (PLAN.md): which Stats-tab columns add to points a game. Usage: python lab.py STATS_DIR   (data/stats of the past-seasons branch)
SELFTEST=1: a column of noise must not add, one that knows the answer must."""
import collections, json, os, sys
import numpy as np, pandas as pd
DIR, YEARS, CUTS, FIRST_N, FLOOR, MIN, B, Z = sys.argv[1], range(2011, 2026), (4, 8, 12), 3, 5.0, 3, 1000, 3.3
REC = [("tgt", "Tgt"), ("rec", "Rec"), ("cy", "Re Yd"), ("ctd", "Re TD"), ("tsh", "Tgt%"), ("aysh", "AY%"), ("wopr", "WOPR"), ("adot", "aDOT"), ("ypt", "Y/Tgt"),
       ("snpp", "Snap%"), ("xfp", "xFP/G"), ("tprr", "TPRR"), ("yprr", "YPRR"), ("tps", "Tgt/Snap")]
COLS = {"QB": [("cmpp", "Cmp/Att"), ("py", "Pa Yd"), ("ptd", "Pa TD"), ("int", "INT"), ("ry", "Ru Yd"), ("rtd", "Ru TD"), ("epa", "EPA/G"), ("snpp", "Snap%"), ("xfp", "xFP/G")],
        "RB": [("car", "Car"), ("ry", "Ru Yd"), ("rtd", "Ru TD"), ("tgt", "Tgt"), ("rec", "Rec"), ("cy", "Re Yd"), ("ctd", "Re TD"), ("snpp", "Snap%"), ("rsh", "Rush%"), ("tsh", "Tgt%"), ("xfp", "xFP/G")],
        "WR": REC, "TE": REC}
SNAP, ROUTE = {"snpp", "tps"}, {"tprr", "yprr"}

def rows():
    out = []
    for y in YEARS:
        d = json.load(open(f"{DIR}/{y}.json")); c = d["cols"]
        f = pd.DataFrame([[g, p["pos"]] + r for g, p in d["players"].items() if p["pos"] in COLS for r in p["rows"] if r[0] <= 17], columns=["id", "pos"] + c)
        num = [q for q in c if q not in ("tm", "opp")]; f[num] = f[num].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        f["pts"] = .04 * f.py + 4 * f.ptd - 2 * f["int"] + 2 * (f.p2 + f.r2 + f.c2) + .1 * (f.ry + f.cy) + 6 * (f.rtd + f.ctd + f.sttd) + f.rec - 2 * f.fl
        f["rsh"] = f.car / f.groupby(["tm", "w"]).car.transform("sum").clip(lower=1)
        for k in CUTS:
            a, b = f[f.w <= k], f[f.w > k]; g = a.groupby(["id", "pos"]); s = g[num].sum(); m = g[num + ["pts", "rsh"]].mean(); m["n"] = g.size()
            m["cmpp"] = s.cmp / s.att.clip(lower=1); m["adot"] = s.ay / s.tgt.clip(lower=1); m["ypt"] = s.cy / s.tgt.clip(lower=1)
            m["tprr"] = s.tgt / s.rt.clip(lower=1); m["yprr"] = s.cy / s.rt.clip(lower=1); m["tps"] = s.tgt / s.snp.clip(lower=1); m["rt_sum"] = s.rt
            t = b.groupby(["id", "pos"]).agg(y=("pts", "mean"), ny=("pts", "size")); j = m.join(t, how="inner")
            out.append(j[(j.n >= MIN) & (j.ny >= MIN) & (j.pts >= FLOOR)].reset_index().assign(season=y, k=k))
    return pd.concat(out, ignore_index=True)

def look(R, pos, col, name):
    start = 2013 if col in SNAP else 2016 if col in ROUTE else min(YEARS); R = R[(R.pos == pos) & (R.season >= start)]
    if col in ROUTE: R = R[R.rt_sum > 0]
    parts = []
    for y in range(start + FIRST_N, max(YEARS) + 1):
        tr, te = R[R.season < y], R[R.season == y]; q = te[["id", "season"]].copy()
        for nm, cs in (("a", ["pts"]), ("b", ["pts", col]), ("c", [col])):
            A = lambda f: np.column_stack([np.ones(len(f))] + [f[x] for x in cs]); w = np.linalg.lstsq(A(tr), tr.y, rcond=None)[0]; q[nm] = np.abs(A(te) @ w - te.y)
        parts.append(q)
    G = pd.concat(parts); G["d"] = G.b - G.a; assert (G.d.abs() > 1e-9).mean() > .5, col
    g = G.groupby("id").d.agg(["sum", "size"]).values; r = np.random.default_rng(112); bs = []
    for _ in range(B): q = g[r.integers(0, len(g), len(g))]; bs.append(q[:, 0].sum() / q[:, 1].sum())
    s = G.groupby("season").d.mean(); won = int((s < 0).sum()); z = G.d.mean() / np.std(bs)
    return dict(pos=pos, col=name, base=G.a.mean(), alone=G.c.mean(), both=G.b.mean(), gain=-100 * G.d.mean() / G.a.mean(), z=-z, won=won, of=len(s), rows=len(G), adds=bool(z < -Z and won * 3 >= 2 * len(s)))

if __name__ == "__main__":
    R = rows()
    if os.environ.get("SELFTEST"):
        r = np.random.default_rng(1); R["noise"] = r.normal(size=len(R)); R["answer"] = R.y + r.normal(size=len(R))
        assert not look(R, "WR", "noise", "noise")["adds"] and look(R, "TE", "answer", "answer")["adds"]; print("self-test ok", len(R)); sys.exit()
    print(f"Site season files {min(YEARS)}-{max(YEARS)} ({len(YEARS)} seasons), after Weeks {CUTS}, 3+ games each side, 5+ points a game; {len(R)} rows, {R.id.nunique()} players: " + ", ".join(f"{p} {n}" for p, n in R.pos.value_counts().items()))
    T = pd.DataFrame([look(R, p, c, n) for p in COLS for c, n in COLS[p]])
    for p in COLS:
        q = T[T.pos == p].sort_values("gain", ascending=False); print(f"\n{p}: points a game alone misses by {q.base.iloc[0]:.2f}\n  column      gain   standard errors  seasons   column alone  rows")
        for x in q.itertuples(): print(f"  {x.col:10s} {x.gain:+5.1f}%  {x.z:+5.1f}            {x.won:2d} of {x.of:2d}  {x.alone:.2f}          {x.rows}  {'ADDS' if x.adds else ''}")
    T.round(4).to_csv("out/columns.csv", index=False)
