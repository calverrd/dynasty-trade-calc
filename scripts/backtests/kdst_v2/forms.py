"""K2 and D2 (PLAN.md): the live formulas' own inputs plus the point spread (and, for kickers, late-season outdoor games). usage: RAW_DIR=... LAB_DIR=... python3 forms.py {dev|confirm|2026|fit}"""
import json, os, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ratings import KL, RAW, LAB
K2 = ["dimp", "spread", "dome", "own_k", "cold"]; D2 = ["dimp", "spread", "own_d", "opp_d"]; ALPHA, FIRST = 400.0, 2000


def table():
    """team-weeks 1999 on: the live formula's pieces and number, the line, the place, and the points that followed (as of the week: stats before it, lines through it)"""
    R = pd.read_pickle(f"{LAB}/kd/rows.pkl"); G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & (G.season >= 1999)]; out = []
    tmp = tempfile.mkdtemp(); KL.DATA = tmp; f = lambda v: None if pd.isna(v) else float(v)
    for y in range(1999, 2027):
        K = R["k"][R["k"].season == y].to_dict("records"); D = R["d"][R["d"].season == y].to_dict("records"); KL.load_stats = lambda s, with_players=False: (K, D)
        ka = {(r["tm"], r["w"]): KL.k_points(r) for r in K}; da = {(r["tm"], r["w"]): KL.def_points(r) for r in D}; g = G[G.season == y].sort_values(["week", "gameday", "gametime"])
        rows = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), f(r.spread_line), f(r.total_line), "dome" if r.roof == "dome" else "outdoors", None, None] for r in g.itertuples()]
        out_ = {(KL.tk(t), int(r.week)): float(r.roof == "outdoors") for r in g.itertuples() for t in (r.home_team, r.away_team)}
        for w in range(3, max(r["w"] for r in K) + 1):
            L = {"season": y, "g": [r for r in rows if r[0] <= w]}; json.dump(L, open(f"{tmp}/lines.json", "w")); O = KL.ours(y, w); by, lgi = KL.lines_index(L)
            k = pd.DataFrame([(r["tm"], r["w"], KL.k_points(r)) for r in K if r["w"] < w], columns=["t", "w", "p"]); d = pd.DataFrame([(r["tm"], r["opp"], r["w"], KL.def_points(r)) for r in D if r["w"] < w], columns=["t", "o", "w", "p"])
            lk, ld = k.p.mean(), d.p.mean(); ok = k.groupby("t").p.agg(["sum", "size"]); ok = (ok["sum"] + 8 * lk) / (ok["size"] + 8) - lk; a = d.groupby("t").p.agg(["sum", "size"]); od = (a["sum"] + 16 * ld) / (a["size"] + 16) - ld
            ex = (d.t.map(a["sum"]) - d.p) / (d.t.map(a["size"]) - 1).replace(0, np.nan); e = (d.p - ex.fillna(ld)).groupby(d.o).agg(["sum", "size"]); oe = e["sum"] / (e["size"] + 8)
            for (t, ww), ln in by.items():
                if ww != w or t not in O: continue
                played = (t, w) in da
                out.append((y, w, t, ln["o"], ln["src"], O[t][0], O[t][1], lk, ld, ok.get(t, np.nan), od.get(t, np.nan), oe.get(ln["o"], 0.0), ln["imp"] - lgi, ln["opp"] - lgi, ln["imp"] - ln["opp"], float(ln["dome"]), out_[(t, w)] * (w >= 13), ka.get((t, w), 0.0) if played else np.nan, da.get((t, w), np.nan)))
    c = ["season", "week", "tm", "opp", "src", "live_k", "live_d", "lg_k", "lg_d", "own_k", "own_d", "opp_d", "dimp_k", "dimp_d", "spread", "dome", "cold", "k", "d"]; T = pd.DataFrame(out, columns=c); T.to_pickle(f"{LAB}/kd/table.pkl"); return T


def fit(X, y, a=ALPHA):
    m, s = X.mean(0), X.std(0); s[s == 0] = 1; Z = (X - m) / s; b = np.linalg.solve(Z.T @ Z + a * np.eye(X.shape[1]), Z.T @ (y - y.mean())); w = b / s; return w, float(y.mean() - m @ w)


def design(T, p): return T.assign(dimp=T[f"dimp_{p}"])[K2 if p == "k" else D2].values.astype(float)


def walk(T, p, years):
    """season by season, fit on FIRST..S-1 -> projection. The outcome is measured from the league average, in standard points"""
    out = pd.Series(np.nan, index=T.index); ok = T[p].notna() & T[f"live_{p}"].notna()
    for S in years:
        tr, te = ok & T.season.between(FIRST, S - 1), (T.season == S) & T[f"live_{p}"].notna(); w, c = fit(design(T[tr], p), (T.loc[tr, p] - T.loc[tr, f"lg_{p}"]).values); out[te] = T.loc[te, f"lg_{p}"] + design(T[te], p) @ w + c
    return out


def pairs(d, p, y):
    o = {}
    for k, g in d.groupby(["season", "week"]):
        a, b = g[p].values, g[y].values; i, j = np.triu_indices(len(a), 1); da, db = a[i] - a[j], b[i] - b[j]; m = db != 0; o[k] = ((da[m] * db[m] > 0).sum() + .5 * (da[m] == 0).sum(), m.sum())
    return pd.DataFrame(o, index=["c", "n"]).T


def compare(d, a, b, y, level=95, seed=1, nb=3000):
    rng = np.random.default_rng(seed); A, B = pairs(d, a, y), pairs(d, b, y); q = pd.DataFrame({"q": (d[a] - d[y]) ** 2 - (d[b] - d[y]) ** 2, "n": 1.0}).groupby([d.season, d.week]).sum(); ix = rng.integers(0, len(A), (nb, len(A)))
    dp = 100 * (A.c.values[ix].sum(1) / A.n.values[ix].sum(1) - B.c.values[ix].sum(1) / B.n.values[ix].sum(1)); dq = q.q.values[ix].sum(1) / q.n.values[ix].sum(1); e = (100 - level) / 2
    s = lambda D: D.groupby(level=0).sum(); by = 100 * (s(A).c / s(A).n - s(B).c / s(B).n); bq = s(q).q / s(q).n; mm = lambda c: np.abs(d[c] - (d[c] - d[y]).mean() - d[y]).mean(); top = lambda c, n: d.sort_values(["season", "week", c], ascending=[1, 1, 0]).groupby(["season", "week"]).head(n)[y].mean()
    return dict(n=len(d), pa=100 * A.c.sum() / A.n.sum(), pb=100 * B.c.sum() / B.n.sum(), dp=100 * (A.c.sum() / A.n.sum() - B.c.sum() / B.n.sum()), boot=dp.mean(), lo=np.percentile(dp, e), hi=np.percentile(dp, 100 - e), up=int((by > 0).sum()), yrs=len(by), dq=q.q.sum() / q.n.sum(), qlo=np.percentile(dq, e), qhi=np.percentile(dq, 100 - e),
                qup=int((bq < 0).sum()), mm=(mm(a), mm(b)), mae=(np.abs(d[a] - d[y]).mean(), np.abs(d[b] - d[y]).mean()), top5=(top(a, 5), top(b, 5)), top12=(top(a, 12), top(b, 12)), rho=tuple(d.groupby(["season", "week"]).apply(lambda g: g[c].corr(g[y], method="spearman")).mean() for c in (a, b)))


def line(lab, r):
    return (f"{lab:30s} n {r['n']:5d} | pairs {r['pa']:.2f}% vs {r['pb']:.2f}%  {r['dp']:+.2f} (boot mean {r['boot']:+.2f}) [{r['lo']:+.2f}, {r['hi']:+.2f}], better in {r['up']} of {r['yrs']} seasons | squared error {r['dq']:+.3f} [{r['qlo']:+.3f}, {r['qhi']:+.3f}], {r['qup']} of {r['yrs']}\n"
            f"{'':30s} mean-matched miss {r['mm'][0]:.3f} vs {r['mm'][1]:.3f}, miss {r['mae'][0]:.3f} vs {r['mae'][1]:.3f} | weekly rank corr {r['rho'][0]:.3f} vs {r['rho'][1]:.3f} | top 5 scored {r['top5'][0]:.2f} vs {r['top5'][1]:.2f}, top 12 {r['top12'][0]:.2f} vs {r['top12'][1]:.2f}")


if __name__ == "__main__":
    mode = sys.argv[1]; T = table() if mode == "dev" else pd.read_pickle(f"{LAB}/kd/table.pkl"); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
    if mode == "fit":   # constants for the page, by the fit through 2025
        for p in "kd":
            t = T[T.season.between(FIRST, 2025) & T[p].notna() & T[f"live_{p}"].notna()]; w, c = fit(design(t, p), (t[p] - t[f"lg_{p}"]).values); print(p, len(t), dict(zip(K2 if p == "k" else D2, w.round(4))), "intercept", round(c, 4), "league average (mean over seasons)", round(t.groupby("season")[f"lg_{p}"].mean().mean(), 2))
        sys.exit()
    blocks = {"dev": [("2004-2017", range(2004, 2018))], "confirm": [("2018-2025", range(2018, 2026)), ("2004-2025", range(2004, 2026))], "2026": [("2026 Weeks 3-15", [2026])]}[mode]
    say(f"# K2 and D2 against the live formulas ({mode}); {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; pairs = of two teams the same week, the one projected higher scored more; ranges 95%, week clusters, 3,000 draws")
    for p, nm in (("k", "Kickers"), ("d", "D/ST")):
        for lab, ys in blocks:
            t = T[T.season.isin(list(ys)) & (T.week <= (15 if mode == "2026" else 18))].copy(); t["new"] = walk(T, p, ys)[t.index]; t = t[t[p].notna() & t.new.notna()]; r = compare(t, "new", f"live_{p}", p); say(line(f"{nm}, {lab}", r))
            if mode != "dev" and len(list(ys)) > 1: s = [compare(g, "new", f"live_{p}", p, nb=2)["dp"] for _, g in t.groupby("season")]; say(" " * 31 + "pairs gain by season " + " ".join(f"{a}:{b:+.1f}" for a, b in zip(ys, s)))
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"forms_{mode}.txt"), "w").write("\n".join(L) + "\n")
