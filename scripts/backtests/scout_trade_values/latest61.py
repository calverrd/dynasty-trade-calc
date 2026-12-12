"""PATCH 61 SHIPPED RULE (returning teammate needs 5+ XFP a game before the window). Role risers (the report's up list), split by the newest game: (a) a teammate at his position who missed 2+ of the
riser's window games played in the newest one (returned); (b) his newest-game snap share 15+ points under his window
average (fading). Points: next 2-3 games vs 'expect next'-style kept share; value: market_rows_after.csv (2020-25)."""
import sys, statistics as st
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], "/home/claude/rbrepo"]
exec(open("regrade.py").read().split("R = dict(hot=[]")[0])
F = pd.read_csv("flags.csv"); up = F[F.list == "up"]
M = pd.read_csv("market_rows_after.csv"); M = M[M.list == "up"]
rows = []
for season in sorted(up.season.unique()):
    PL = load(season); byid = {p["id"]: p for p in PL}
    for r in up[up.season == season].itertuples():
        p = byid.get(r.id); W = r.W
        if not p: continue
        g = [x for x in p["rows"] if x["w"] <= W]; now = [x for x in g if W - 3 <= x["w"]][-3:]; before = [x for x in g if x["w"] < now[0]["w"]]
        tm = g[-1]["tm"]; newest = now[-1]
        ret = False
        for q in PL:
            if q is p or q["pos"] != p["pos"]: continue
            qw = {x["w"] for x in q["rows"] if x["tm"] == tm}
            qb = [x for x in q["rows"] if x["tm"] == tm and x["w"] < now[0]["w"]]
            if len(qb) >= 2 and sum(x["xfp"] for x in qb) / len(qb) >= 5 and len(now) == 3 and all(x["w"] not in qw for x in now[:-1]) and newest["w"] in qw: ret = True; break
        fade = newest["snpp"] <= st.mean(x["snpp"] for x in now[:-1]) - 15
        nx = [x for x in p["rows"] if W < x["w"] <= W + 4][:3]
        if len(nx) < 2: continue
        rows.append(dict(season=season, W=W, n=r.n, ret=ret, fade=fade, nx=st.mean(x["pp"] for x in nx), now=st.mean(x["pp"] for x in now), was=st.mean(x["pp"] for x in before)))
D = pd.DataFrame(rows)
D = D.merge(M[M.h == "6w"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6w"}), on=["season", "W", "n"], how="left").merge(M[M.h == "6m"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6m"}), on=["season", "W", "n"], how="left")
def show(lab, g):
    kept = (g.nx - g.was).sum() / (g.now - g.was).sum()
    v6 = g.ex6w.dropna(); v6m = g.ex6m.dropna()
    print(f"{lab:38} n {len(g):4}  kept {100 * kept:4.0f}% of the jump · next PPG {g.nx.mean():5.1f} (window {g.now.mean():5.1f}, before {g.was.mean():5.1f})"
          f" · value 6w {np.expm1(v6.median()) * 100 if len(v6) else float('nan'):+4.0f}% (n {len(v6)}) · 6m {np.expm1(v6m.median()) * 100 if len(v6m) else float('nan'):+4.0f}%")
show("all risers", D)
show("teammate returned in his newest game", D[D.ret]); show("no return", D[~D.ret])
show("newest-game snaps 15+ under his window", D[D.fade]); show("no fade", D[~D.fade])
show("either", D[D.ret | D.fade]); show("neither", D[~(D.ret | D.fade)])
for nm, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
    h = D[(D.season >= lo) & (D.season <= hi)]
    e, ne = h[h.ret | h.fade], h[~(h.ret | h.fade)]
    print(f"  {nm}: either kept {100 * (e.nx - e.was).sum() / (e.now - e.was).sum():.0f}% (n {len(e)}) vs neither {100 * (ne.nx - ne.was).sum() / (ne.now - ne.was).sum():.0f}% (n {len(ne)})")

for nm, lo, hi in (("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
    h = D[(D.season >= lo) & (D.season <= hi)]; e, ne = h[h.ret | h.fade], h[~(h.ret | h.fade)]
    f = lambda g: (np.expm1(g.ex6w.dropna().median()) * 100, len(g.ex6w.dropna()), np.expm1(g.ex6m.dropna().median()) * 100)
    print(f"  value {nm}: either 6w {f(e)[0]:+.0f}% (n {f(e)[1]}) 6m {f(e)[2]:+.0f}% · neither 6w {f(ne)[0]:+.0f}% (n {f(ne)[1]}) 6m {f(ne)[2]:+.0f}%")
