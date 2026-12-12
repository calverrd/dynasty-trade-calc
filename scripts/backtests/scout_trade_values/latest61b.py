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
def rs1(pos, r, tc):
    M = UTIL_W[pos]; t = tc.get((r["w"], r["tm"])); x = [r["snpp"], (r["car"] / t) if t else 0, r["tsh"], r["aysh"], r["pp"]]
    return max(0, min(100, 100 * (M["b0"] + sum(w * v for w, v in zip(M["w"], x))) / M["top"]))
for season in sorted(up.season.unique()):
    PL = load(season); byid = {p["id"]: p for p in PL}; tc = {}
    for q_ in PL:
        for x_ in q_["rows"]: tc[(x_["w"], x_["tm"])] = tc.get((x_["w"], x_["tm"]), 0) + x_["car"]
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
        rn = rs1(p["pos"], newest, tc); re_ = st.mean(rs1(p["pos"], x, tc) for x in now[:-1])
        rows.append(dict(season=season, W=W, n=r.n, ret=ret, fade=fade, rdrop=rn <= re_ - 15, rdown=rn < re_, nx=st.mean(x["pp"] for x in nx), now=st.mean(x["pp"] for x in now), was=st.mean(x["pp"] for x in before)))
D = pd.DataFrame(rows)
D = D.merge(M[M.h == "6w"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6w"}), on=["season", "W", "n"], how="left").merge(M[M.h == "6m"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6m"}), on=["season", "W", "n"], how="left")
def show(lab, g):
    kept = (g.nx - g.was).sum() / (g.now - g.was).sum()
    v6 = g.ex6w.dropna(); v6m = g.ex6m.dropna()
    print(f"{lab:38} n {len(g):4}  kept {100 * kept:4.0f}% of the jump · next PPG {g.nx.mean():5.1f} (window {g.now.mean():5.1f}, before {g.was.mean():5.1f})"
          f" · value 6w {np.expm1(v6.median()) * 100 if len(v6) else float('nan'):+4.0f}% (n {len(v6)}) · 6m {np.expm1(v6m.median()) * 100 if len(v6m) else float('nan'):+4.0f}%")

V = {"V1 fade or back (shipped)": D.fade | D.ret, "V2 fade or (back and newest role down)": D.fade | (D.ret & D.rdown),
     "V3 newest role 15+ under": D.rdrop, "V4 fade or role 15+ under": D.fade | D.rdrop, "back only, role down": D.ret & D.rdown, "back only, role not down": D.ret & ~D.rdown}
for k, f in V.items():
    show(k, D[f]); show("   rest", D[~f])
    for nm, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]; e, ne = h[f[h.index]], h[~f[h.index]]
        print(f"     {nm}: kept {100 * (e.nx - e.was).sum() / (e.now - e.was).sum():.0f}% (n {len(e)}) vs {100 * (ne.nx - ne.was).sum() / (ne.now - ne.was).sum():.0f}%")
print("--- value by half (6w median excess, n; 6m) ---")
for k, f in {"fade": D.fade, "back": D.ret, "V3 role 15+ under": D.rdrop, "V4 fade or role 15+ under": D.fade | D.rdrop, "V1": D.fade | D.ret}.items():
    for nm, lo, hi in (("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]; e, ne = h[f[h.index]], h[~f[h.index]]
        g = lambda x, c: (np.expm1(x[c].dropna().median()) * 100, len(x[c].dropna()))
        print(f"  {k:26} {nm}: flagged 6w {g(e,'ex6w')[0]:+.0f}% (n {g(e,'ex6w')[1]}) 6m {g(e,'ex6m')[0]:+.0f}% (n {g(e,'ex6m')[1]}) · rest 6w {g(ne,'ex6w')[0]:+.0f}% 6m {g(ne,'ex6m')[0]:+.0f}%")
    e = D[f]; ne = D[~f]
    print(f"  {k:26} share of flagged with 6w excess > 0: {100 * (e.ex6w.dropna() > 0).mean():.0f}% vs rest {100 * (ne.ex6w.dropna() > 0).mean():.0f}%")
print("=== FINAL CATEGORIES ===")
A = D.fade | D.rdrop; B = D.ret & ~A; Cl = ~(A | B)
for k, f in (("A fell off (snaps or role 15+ under)", A), ("B teammate back, didn't fall off", B), ("clean", Cl)):
    show(k, D[f])
    for nm, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]; e = h[f[h.index]]
        print(f"     {nm}: kept {100 * (e.nx - e.was).sum() / (e.now - e.was).sum():.0f}% (n {len(e)})")
    for nm, lo, hi in (("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]; e = h[f[h.index]]
        print(f"     value {nm}: 6w {np.expm1(e.ex6w.dropna().median()) * 100:+.0f}% (n {len(e.ex6w.dropna())}) 6m {np.expm1(e.ex6m.dropna().median()) * 100:+.0f}% (n {len(e.ex6m.dropna())})")
    print(f"     beat peers at 6w: {100 * (D[f].ex6w.dropna() > 0).mean():.0f}%")
print("=== snaps fell, role score didn't ===")
S_ = D.fade & ~D.rdrop
show("snap fade only", D[S_])
print(f"     beat peers at 6w: {100 * (D[S_].ex6w.dropna() > 0).mean():.0f}%")
