"""J114 (PLAN.md): Waiver Breakouts on WOPR, on xFP, or by xFP alone. Usage: python lab.py STATS_DIR   (data/stats of the past-seasons branch)
SELFTEST=1: made-up answers, no real score printed."""
import json, os, sys
import numpy as np, pandas as pd
YEARS, WEEKS, N, B, Q = range(2011, 2026), range(4, 14), 5, 4000, 1.25
POOLS = {"12 teams": dict(QB=30, RB=60, WR=72, TE=24), "deep leagues": dict(QB=53, RB=92, WR=118, TE=50)}
FLOOR = dict(QB=("att", 15.0), RB=("xfp", 4.0), WR=("tsh", .06), TE=("tsh", .06))   # the page's own (index.html uvAgg)

def load(DIR, y):
    d = json.load(open(f"{DIR}/{y}.json")); c = d["cols"]
    f = pd.DataFrame([[g, p["pos"]] + r for g, p in d["players"].items() if p["pos"] in FLOOR for r in p["rows"] if r[0] <= 17], columns=["id", "pos"] + c)
    num = [q for q in c if q not in ("tm", "opp")]; f[num] = f[num].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    f["par"] = .04 * f.py + 4 * f.ptd - 2 * f["int"] + .1 * (f.ry + f.cy) + 6 * (f.rtd + f.ctd) + f.rec   # what xFP covers
    f["pts"] = f.par + 2 * (f.p2 + f.r2 + f.c2) + 6 * f.sttd - 2 * f.fl
    return f

def lists(g, x, trend):
    """the page's rule: at or above the middle man's usage and below the line, furthest below first"""
    fit = np.polyval(np.polyfit(g[x], g.ppg, 1), g[x]) if trend and len(g) >= 3 else g[x]; res = g.ppg - fit; s = np.sort(g[x].values)
    for q in (.5, .25):
        m = g.fa & (g[x] >= s[int(np.floor(q * (len(s) - 1)))]) & (res < 0)
        if m.any(): return list(res[m].sort_values(kind="stable").index)
    return list(g[g.fa].sort_values(x, ascending=False, kind="stable").index[:5])

def week(f, W, pool):
    past, last, nxt = f[f.w <= W], f[(f.w <= W) & (f.w > W - 4)], f[(f.w > W) & (f.w <= W + 4) & (f.w <= 17)]
    a = last.sort_values("w").groupby(["id", "pos"]).agg(n=("w", "size"), tm=("tm", "last"), ppg=("par", "mean"), pts=("pts", "mean"), att=("att", "mean"), xfp=("xfp", "mean"), tsh=("tsh", "mean"), wopr=("wopr", "mean")).reset_index()
    games = nxt.groupby("tm").w.nunique(); got = nxt.groupby("id").pts.sum()
    R = past.groupby(["id", "pos"]).pts.sum().reset_index(); R["rk"] = R.groupby("pos").pts.rank(ascending=False, method="first"); a["rk"] = a.id.map(R.set_index("id").rk)
    a["y"] = a.id.map(got).fillna(0) / a.tm.map(games); a = a[(a.n >= 2) & a.y.notna()]; out = {}
    for p, (c, v) in FLOOR.items():
        g = a[(a.pos == p) & (a[c] >= v)].reset_index(drop=True); g["fa"] = g.rk > pool[p]
        if p == "QB": g = g[g.xfp > 0]
        if g.fa.sum() == 0: continue
        out[p] = g
    return out

def score(DIR, pool, answer=False):
    out = []
    for y in YEARS:
        f = load(DIR, y)
        for W in WEEKS:
            for p, g in week(f, W, pool).items():
                L = dict(A=lists(g, "wopr", True) if p in ("WR", "TE") else None, B=lists(g, "xfp", False), C=list(g[g.fa].sort_values("xfp", ascending=False, kind="stable").index), D=list(g[g.fa].sort_values("pts", ascending=False, kind="stable").index))
                if answer: L["C"] = list(g[g.fa].sort_values("y", ascending=False).index)
                r = dict(y=y, W=W, pos=p, fa=int(g.fa.sum()), all=g[g.fa].y.mean())
                for k, (u, v) in dict(BA=("B", "A"), CB=("C", "B"), DB=("D", "B")).items():
                    if L[u] is None or L[v] is None: continue
                    n = min(N, len(L[u]), len(L[v])); r[k] = g.y[L[u][:n]].mean() - g.y[L[v][:n]].mean(); r[k + "_same"] = len(set(L[u][:n]) & set(L[v][:n])) / n; r[k + "_" + v] = g.y[L[v][:n]].mean(); r[k + "_" + u] = g.y[L[u][:n]].mean()
                out.append(r)
    return pd.DataFrame(out)

def look(R, k):
    t = R.dropna(subset=[k]).groupby(["y", "pos"])[k].mean().unstack().mean(axis=1); v = t.values; r = np.random.default_rng(114)
    bs = v[r.integers(0, len(v), (B, len(v)))].mean(1); return v.mean(), np.percentile(bs, Q), np.percentile(bs, 100 - Q), int((v > 0).sum()), len(v)

if __name__ == "__main__":
    DIR = sys.argv[1]
    if os.environ.get("SELFTEST"):
        YEARS = range(2011, 2014)
        g = pd.DataFrame(dict(xfp=[10., 9, 8, 2, 1], ppg=[12., 4, 7, 1, 0], fa=[False, True, True, True, True])); assert lists(g, "xfp", False) == [1, 2]                       # middle man 8, furthest below first
        assert lists(g.assign(ppg=[12., 9.5, 8.5, 1, 0]), "xfp", False) == [3], lists(g.assign(ppg=[12., 9.5, 8.5, 1, 0]), "xfp", False)                                  # nobody at 8+: the 25th percentile (2)
        assert lists(g.assign(ppg=[12., 9.5, 8.5, 3, 2]), "xfp", False) == [1, 2, 3, 4]                                                                                   # nobody at all: the most usage
        R = score(DIR, POOLS["12 teams"], True); m, lo, hi, w, n = look(R, "CB"); assert lo > 0 and w == n                                                                 # a list that knows the answer wins
        assert (R.BA_same.dropna() < 1).mean() > .3 and (R.DB_same < 1).mean() > .3, "the lists hardly differ"
        r = np.random.default_rng(0); R["Z"] = r.normal(0, 1, len(R)); m, lo, hi, w, n = look(R.assign(Z=R.Z - R.groupby("y").Z.transform("mean") + r.normal(0, .1, len(R))), "Z"); assert lo < 0 < hi     # noise doesn't
        print("self-test ok", len(R)); sys.exit()
    print(f"Site season files {min(YEARS)}-{max(YEARS)} ({len(YEARS)} seasons), after Weeks {min(WEEKS)}-{max(WEEKS)}, first {N} of each list, points a team game over the next four weeks (missed = 0), full PPR")
    for nm, pool in POOLS.items():
        R = score(DIR, pool); print(f"\n== {nm} (past {pool}): {len(R)} position-weeks, {R.fa.mean():.1f} free agents with enough usage on average, {R['all'].mean():.2f} a game among all of them")
        for k, t in dict(BA="1. xFP list (B) against today's WOPR list (A), WR + TE", CB="2. most xFP (C) against the xFP list (B), all four", DB="printed: most points (D) against the xFP list (B)").items():
            m, lo, hi, w, n = look(R, k); print(f"  {t}: {m:+.2f} [{lo:+.2f}, {hi:+.2f}], better in {w} of {n}")
            u, v = k[0], k[1]; T = R.dropna(subset=[k]).groupby("pos")[[f"{k}_{u}", f"{k}_{v}", k, k + "_same"]].mean()
            for p, x in T.iterrows(): print(f"       {p}: {x.iloc[0]:5.2f} against {x.iloc[1]:5.2f}  {x.iloc[2]:+.2f}   ({x.iloc[3]:.0%} the same men)")
