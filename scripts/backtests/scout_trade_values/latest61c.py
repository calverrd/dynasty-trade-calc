"""PATCH 61 FOLLOW-UP was a fell-off newest game just a blowout? Final margin from nflverse games.csv. PATCH 61 SHIPPED RULE (returning teammate needs 5+ XFP a game before the window). Role risers (the report's up list), split by the newest game: (a) a teammate at his position who missed 2+ of the
riser's window games played in the newest one (returned); (b) his newest-game snap share 15+ points under his window
average (fading). Points: next 2-3 games vs 'expect next'-style kept share; value: market_rows_after.csv (2020-25)."""
import sys, statistics as st
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], "/home/claude/rbrepo"]
exec(open("regrade.py").read().split("R = dict(hot=[]")[0])
F = pd.read_csv("flags.csv"); up = F[F.list == "up"]
M = pd.read_csv("market_rows_after.csv"); M = M[M.list == "up"]
rows = []
import csv as _csv
MG = {}
for _g in _csv.DictReader(open("/tmp/nfl/games.csv")):
    if _g["game_type"] != "REG" or _g["home_score"] in ("", None): continue
    _h, _a = float(_g["home_score"]), float(_g["away_score"])
    MG[(int(_g["season"]), int(_g["week"]), _g["home_team"])] = _h - _a; MG[(int(_g["season"]), int(_g["week"]), _g["away_team"])] = _a - _h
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
        rows.append(dict(mg=MG.get((season, newest["w"], newest["tm"])), pos=p["pos"], season=season, W=W, n=r.n, ret=ret, fade=fade, rdrop=rn <= re_ - 15, rdown=rn < re_, nx=st.mean(x["pp"] for x in nx), now=st.mean(x["pp"] for x in now), was=st.mean(x["pp"] for x in before)))
D = pd.DataFrame(rows)
D = D.merge(M[M.h == "6w"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6w"}), on=["season", "W", "n"], how="left").merge(M[M.h == "6m"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6m"}), on=["season", "W", "n"], how="left")
print("margin found for", int(D.mg.notna().sum()), "of", len(D))
def show(lab, g):
    kept = (g.nx - g.was).sum() / (g.now - g.was).sum() if len(g) else float("nan")
    v6 = g.ex6w.dropna(); v6m = g.ex6m.dropna()
    print(f"{lab:44} n {len(g):4}  kept {100 * kept:4.0f}% · value 6w {np.expm1(v6.median()) * 100 if len(v6) else float('nan'):+4.0f}% (n {len(v6):3}) · 6m {np.expm1(v6m.median()) * 100 if len(v6m) else float('nan'):+4.0f}% · beat peers {100 * (v6 > 0).mean() if len(v6) else float('nan'):3.0f}%")
A = D.fade | D.rdrop
for k, f in (("fell off", A), ("clean", ~A)):
    for lab, m in (("won by 17+", D.mg >= 17), ("lost by 17+", D.mg <= -17), ("within 16", D.mg.abs() < 17)):
        show(f"{k} · newest game {lab}", D[f & m])
for k, f in (("fell off, RBs", A & (D.pos == "RB")), ("fell off, WR/TE", A & (D.pos != "RB"))):
    for lab, m in (("won by 17+", D.mg >= 17), ("not a 17+ win", D.mg < 17)):
        show(f"{k} · {lab}", D[f & m])
for lab, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
    h = D[(D.season >= lo) & (D.season <= hi)]; a = h.fade | h.rdrop
    show(f"  {lab} fell off · won by 17+", h[a & (h.mg >= 17)]); show(f"  {lab} fell off · not a 17+ win", h[a & (h.mg < 17)])
