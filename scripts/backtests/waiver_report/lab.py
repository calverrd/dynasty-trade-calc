"""Waiver order (W1-W4) and Weekly Report forecasts (R1, R2). Rules: PLAN.md, filed first. python3 -W ignore lab.py REPO"""
import collections, json, math, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
ROOT = sys.argv[1]; sys.path.insert(0, os.path.join(ROOT, "scripts/report")); import build_report as br
TOP = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}; rng = np.random.default_rng(1221)
FIRST, LAST = 2006, 2025
played = lambda r: (r["snp"] or 0) > 0 or (r["car"] + r["tgt"] + r["att"]) > 0
mean = lambda v: float(np.mean(v)) if len(v) else np.nan

def load(y):
    d = json.load(open(f"{ROOT}/data/stats/{y}.json")); C = d["cols"]; P = {}
    for pid, p in d["players"].items():
        if p["pos"] not in TOP: continue
        rows = []
        for a in p["rows"]:
            r = dict(zip(C, a)); x = r["xfp"]
            for k in C:
                if k not in ("tm", "opp", "xfp") and r[k] is None: r[k] = 0
            r["xfp"] = x; r["fp"] = br.ppr(r)
            if played(r): rows.append(r)
        if rows: P[pid] = (p["n"], p["pos"], sorted(rows, key=lambda r: r["w"]))
    return int(d["weeks"]), P

def season_ppg(P): return {pid: mean([r["fp"] for r in rows]) for pid, (n, pos, rows) in P.items() if len(rows) >= 8}

def waiver_rows():
    out, prev = [], season_ppg(load(FIRST - 1)[1])
    for y in range(FIRST, LAST + 1):
        last, P = load(y); tw = collections.defaultdict(set)
        for n, pos, rows in P.values():
            for r in rows: tw[r["tm"]].add(r["w"])
        for W in range(4, 14):
            if W + 4 > last: continue
            recs, away = [], collections.defaultdict(float)
            for pid, (n, pos, rows) in P.items():
                past = [r for r in rows if r["w"] <= W]
                if not past: continue
                tm = past[-1]["tm"]; done = sorted(w for w in tw[tm] if w <= W); xs = [r["xfp"] for r in past if r["xfp"] is not None]; mine = [r for r in past if r["tm"] == tm]
                xm = [r["xfp"] for r in mine if r["xfp"] is not None]
                if len(mine) >= 3 and xm and mean(xm) >= 5 and past[-1]["w"] < done[-1]: away[(tm, pos)] += mean(xm)
                games = [w for w in tw[tm] if W < w <= W + 4]
                if not xs or not games: continue
                L = past[-3:]; xl = [r["xfp"] for r in L if r["xfp"] is not None]; g = len(past); x = mean(xs)
                recs.append(dict(y=y, W=W, pid=pid, pos=pos, tm=tm, tot=sum(r["fp"] for r in past), g=g, disc=g / (g + 1), x=x, x3=mean(xl) if xl else x, x1=past[-1]["xfp"] if past[-1]["xfp"] is not None else x,
                    over=mean([r["fp"] for r in past]) - x, sn3=mean([r["snpp"] for r in L]), sn1=past[-1]["snpp"], missed=sum(w > past[-1]["w"] for w in done), pp=prev.get(pid, 0.0), nopp=float(pid not in prev),
                    out=sum(r["fp"] for r in rows if W < r["w"] <= W + 4) / len(games)))
            f = pd.DataFrame(recs); f["rk"] = f.groupby("pos").tot.rank(ascending=False, method="first"); f = f[[a > TOP[b] for a, b in zip(f.rk, f.pos)]]
            f["away"] = [away.get((t, p), 0.0) for t, p in zip(f.tm, f.pos)]; out.append(f)
        prev = season_ppg(P)
    return pd.concat(out, ignore_index=True)

def wf(F, cols, first):
    o = pd.Series(np.nan, index=F.index)
    for y in range(first, LAST + 1):
        for pos in TOP:
            tr, te = F[(F.y < y) & (F.pos == pos)], F[(F.y == y) & (F.pos == pos)]
            if len(te): o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[cols], tr.out).predict(te[cols])
    return o

def cells(F, col):
    r = []
    for (y, W, pos), g in F.groupby(["y", "W", "pos"]):
        if len(g) >= 10: r.append((y, W, pos, g[col].corr(g.out, method="spearman"), g.nlargest(3, col).out.mean()))
    return pd.DataFrame(r, columns=["y", "W", "pos", "rho", "top3"]).set_index(["y", "W", "pos"])

def look(name, F, new, base, k):
    a, b = cells(F, new), cells(F, base); d = (a - b).dropna(); per = d.groupby("y").mean(); ys = per.index
    bs = np.array([per.loc[rng.choice(ys, len(ys)), "rho"].mean() for _ in range(5000)]); lo, hi = np.percentile(bs, [5 / k, 100 - 5 / k]); up = int((per.rho > 0).sum())
    t0, t1 = b.top3.mean(), a.top3.mean(); ok = lo > 0 and up >= 0.75 * len(ys) and t1 >= t0
    print(f"{name}: Spearman {b.rho.mean():.4f} -> {a.rho.mean():.4f} ({per.rho.mean():+.4f} a season, k={k} range {lo:+.4f} to {hi:+.4f}), better {up} of {len(ys)} seasons ({ys.min()}-{ys.max()}, {len(d)} position-weeks, "
          f"{len(F)} player-weeks, {F.pid.nunique()} players); top 3's points a game {t0:.2f} -> {t1:.2f}: {'PASS' if ok else 'fail'}")
    print("    by position: " + "; ".join(f"{p} rho {b.xs(p, level='pos').rho.mean():.3f} -> {a.xs(p, level='pos').rho.mean():.3f}, top 3 {b.xs(p, level='pos').top3.mean():.2f} -> {a.xs(p, level='pos').top3.mean():.2f}" for p in TOP))

print("## Part W: waiver order (pool A, Weeks 4-13; outcome = points per team game over the next 4 weeks)")
A = waiver_rows(); A["ctl"] = A.x * A.disc; A["w1"] = (0.5 * A.x + 0.5 * A.x3) * A.disc; ACT = A[A.missed < 2].copy()
look("W1 recent weight vs the page", ACT, "w1", "ctl", 4)
S = ACT[ACT.y >= 2013].copy(); B = ["x", "x3", "x1", "over", "sn3", "sn1", "disc"]
S["w2"] = wf(S, B, 2016); S["w3"] = wf(S, B + ["pp", "nopp"], 2016); S["w4"] = wf(S, B + ["away"], 2016); T = S[S.y >= 2016]
look("W2 fitted forecast vs the page", T, "w2", "ctl", 4); look("W3 + last season's PPG vs W2", T, "w3", "w2", 4); look("W4 + teammate out vs W2", T, "w4", "w2", 4)
print(f"    W4 rows with a teammate out: {(T.away > 0).mean():.1%}")
print("  Self-test, order changes: " + ", ".join(f"{c} {(T.groupby(['y', 'W', 'pos'])[c].rank() != T.groupby(['y', 'W', 'pos'])[b].rank()).mean():.0%} of rows" for c, b in (("w1", "ctl"), ("w2", "ctl"), ("w3", "w2"), ("w4", "w2"))))
M = A[(A.missed >= 2)]; rat = []
for (y, pos), m in M.groupby(["y", "pos"]):
    c = ACT[(ACT.y == y) & (ACT.pos == pos)]
    if len(c) > 20:
        q = np.interp(m.ctl, np.sort(c.ctl), c.sort_values("ctl").out.rolling(41, center=True, min_periods=5).mean()); rat.append((y, pos, m.out.sum(), q.sum(), len(m)))
rat = pd.DataFrame(rat, columns=["y", "pos", "got", "exp", "n"])
print(f"  Report, missed 2+ team games (the page's x0.3): {rat.n.sum()} player-weeks scored {rat.got.sum() / rat.exp.sum():.2f} of what active players with the same usage value did; " + ", ".join(f"{p} {g.got.sum() / g.exp.sum():.2f}" for p, g in rat.groupby("pos")))

print("\n## Part R: Weekly Report (movers, recap Weeks 5-13)")
H, K = 5, {"RB": 24, "WR": 24, "TE": 12}; cut = lambda v, k: sorted(v, reverse=True)[k - 1] if len(v) >= k else None
rows, prev = [], season_ppg(load(2012)[1])
for y in range(2013, LAST + 1):
    d, P = br.load_stats(ROOT, y)
    for i, p in P.items(): p["id"] = i
    SK = [p for p in P.values() if p["pos"] in K]; tc = br.team_carries(P); by = collections.defaultdict(list)
    for p in SK: by[(p["n"], p["pos"])].append(p)
    for W in range(5, 14):
        mg = max(3, math.ceil(W / 2)); now, fut = {}, {}
        for pos, k in K.items():
            a = [mean([r["fp"] for r in g]) for p in SK if p["pos"] == pos for g in [[r for r in p["rows"] if r["w"] <= W]] if len(g) >= mg]
            b = [mean([r["fp"] for r in f]) for p in SK if p["pos"] == pos for f in [[r for r in p["rows"] if W < r["w"] <= W + H]] if len(f) >= 2]
            now[pos], fut[pos] = cut(a, k), cut(b, k)
        for m in br.movers(SK, W, tc):
            if abs(m["d"]) < 8 or now[m["pos"]] is None or fut[m["pos"]] is None: continue
            cand = [p for p in by[(m["n"], m["pos"])] if any(r["w"] <= W and r["tm"] == m["tm"] for r in p["rows"])]
            if len(cand) != 1: continue
            p = cand[0]; g = [r for r in p["rows"] if r["w"] <= W]; f = [r for r in p["rows"] if W < r["w"] <= W + H]; n3 = [r for r in p["rows"] if r["w"] > W][:3]; pp = prev.get(p["id"])
            nw = g[-m["g_now"]:]; be = g[:len(g) - m["g_now"]]
            rows.append(dict(y=y, W=W, pid=p["id"], pos=m["pos"], up=m["d"] > 0, x1=m["exp"] - now[m["pos"]], x2=mean([r["fp"] for r in g]) - now[m["pos"]], x6=(m["now"] - 50) / 10,
                pp=(pp - now[m["pos"]]) if pp is not None else 0.0, nopp=float(pp is None), hit=float(mean([r["fp"] for r in f]) >= fut[m["pos"]]) if len(f) >= 2 else np.nan,
                exp=m["exp"], xb=m["xfp_was"], xn=m["xfp_now"], fb=m["fp_was"], fn=m["fp_now"], xl=g[-1]["xfp"], sb=mean([r["snpp"] for r in be]), sn=mean([r["snpp"] for r in nw]), rb=float(m["pos"] == "RB"), te=float(m["pos"] == "TE"),
                nxt=mean([r["fp"] for r in n3]) if len(n3) >= 2 else np.nan))
    prev = {i: mean([r["fp"] for r in p["rows"]]) for i, p in P.items() if len(p["rows"]) >= 8}
R = pd.DataFrame(rows)

def verdict(name, D, new, base, truth, k, lim, what):
    e = (new - base); per = e.groupby(D.y).mean(); ids = D.pid.values; u = np.unique(ids); s = pd.Series(e.values).groupby(ids).agg(["sum", "size"]).loc[u].values
    bs = [(lambda q: q[:, 0].sum() / q[:, 1].sum())(s[rng.integers(0, len(u), len(u))]) for _ in range(3000)]; lo, hi = np.percentile(bs, [5 / k, 100 - 5 / k]); up = int((per < 0).sum())
    return e, per, lo, hi, up
def show(name, D, pn, pb, y, loss, k, lim, unit):
    a, b = loss(pn, y), loss(pb, y); e, per, lo, hi, up = verdict(name, D, a, b, y, k, lim, unit); bn, bb = (pn - y).mean(), (pb - y).mean()
    ok = hi < 0 and up >= 0.75 * len(per) and abs(bn) <= abs(bb) + lim
    print(f"{name}: {unit} {b.mean():.4f} -> {a.mean():.4f} ({e.mean():+.4f}, k={k} range {lo:+.4f} to {hi:+.4f}), better {up} of {len(per)} seasons ({per.index.min()}-{per.index.max()}, {len(D)} rows, {D.pid.nunique()} players); average miss {bb:+.3f} -> {bn:+.3f}: {'PASS' if ok else 'fail'}")
Q = R[R.hit.notna()]
for pos in ("RB", "WR", "TE"):
    D = Q[Q.pos == pos]; c0 = ["x1", "x2"] + (["x6"] if pos == "TE" else []); out = {c: pd.Series(np.nan, index=D.index) for c in "ab"}
    for y in range(2016, LAST + 1):
        tr, te = D[D.y < y], D[D.y == y]
        for c, X in (("a", c0), ("b", c0 + ["pp", "nopp"])): out[c].loc[te.index] = LogisticRegression(C=1.0, max_iter=500).fit(tr[X], tr.hit).predict_proba(te[X])[:, 1]
    E = D[D.y >= 2016]; pb, pn = out["a"][E.index], out["b"][E.index]; show(f"R1 starter odds + last season's PPG, {pos}", E, pn, pb, E.hit, lambda p, t: (p - t) ** 2, 5, 0.01, "Brier")
    print(f"    no-skill Brier {(E.hit.mean() - E.hit).pow(2).mean():.4f}; no last season on file: {E.nopp.mean():.0%}")
X = ["xb", "xn", "fb", "fn", "xl", "sb", "sn", "rb", "te"]; Z = R[R.nxt.notna() & R.xl.notna()]
for lab, u in (("risers", True), ("fallers", False)):
    D = Z[Z.up == u]; o = pd.Series(np.nan, index=D.index)
    for y in range(2016, LAST + 1):
        tr, te = D[D.y < y], D[D.y == y]; o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[X], tr.nxt).predict(te[X])
    E = D[D.y >= 2016]; show(f"R2 fitted expect next, {lab}", E, o[E.index], E.exp, E.nxt, lambda p, t: (p - t).abs(), 5, 0.15, "MAE")
    print("    by position: " + "; ".join(f"{p} {(E.exp - E.nxt).abs()[E.pos == p].mean():.3f} -> {(o[E.index] - E.nxt).abs()[E.pos == p].mean():.3f}" for p in ("RB", "WR", "TE")))
