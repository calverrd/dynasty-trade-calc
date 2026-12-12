"""Role risers split: borrowed role (a teammate at his position with a bigger role before missed 2+ of the riser's
'now' games) vs earned. For borrowed: did the teammate play again in the next 3 weeks (back) or not (still out)?
Value outcome from market_rows_after.csv (start price after the recap week; vs same-position, age, price peers)."""
import json, math, sys, os
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], "/home/claude/rbrepo"]
exec(open("regrade.py").read().split("R = dict(hot=[]")[0])   # reuse load(), pts(), UTIL_W only
F = pd.read_csv("flags.csv"); up = F[(F.list == "up") & (F.season >= 2020)]
M = pd.read_csv("market_rows_after.csv"); M = M[M.list == "up"]
tag = {}
for season in sorted(up.season.unique()):
    PL = load(season); byid = {p["id"]: p for p in PL}
    tcar = {}
    for p in PL:
        for r in p["rows"]: tcar[(r["w"], r["tm"])] = tcar.get((r["w"], r["tm"]), 0) + r["car"]
    def score(p, rows):
        Mw = UTIL_W[p["pos"]]; m = lambda k: sum(float(r[k] or 0) for r in rows) / len(rows)
        rsh = sum((r["car"] / tcar[(r["w"], r["tm"])]) if tcar.get((r["w"], r["tm"])) else 0 for r in rows) / len(rows)
        return 100 * (Mw["b0"] + sum(w * v for w, v in zip(Mw["w"], [m("snpp"), rsh, m("tsh"), m("aysh"), m("pp")]))) / Mw["top"]
    for r in up[up.season == season].itertuples():
        p = byid.get(r.id); W = r.W
        if not p: continue
        rows = [x for x in p["rows"] if x["w"] <= W]; now = [x for x in rows if W - 3 <= x["w"]][-3:]; before = [x for x in rows if x["w"] < now[0]["w"]]
        tm = rows[-1]["tm"]; mine = score(p, before); res = "earned"
        for q in PL:
            if q is p or q["pos"] != p["pos"]: continue
            qb = [x for x in q["rows"] if x["tm"] == tm and x["w"] < now[0]["w"]]
            if len(qb) < 3 or score(q, qb) <= mine: continue
            missed = sum(1 for x in now if not any(y["w"] == x["w"] and y["tm"] == tm for y in q["rows"]))
            if missed >= 2:
                back = any(W < y["w"] <= W + 3 and y["tm"] == tm for y in q["rows"])
                res = "borrowed, starter back" if back else "borrowed, starter still out"; break
        tag[(season, W, r.n)] = res
M["kind"] = [tag.get((s, w, n), "?") for s, w, n in zip(M.season, M.W, M.n)]
for h in ("6w", "6m"):
    g = M[M.h == h]
    print(h, " | ".join(f"{k}: n {len(q)}, {np.expm1(q.ex.median()) * 100:+.0f}%, beat {100 * np.mean(q.ex > 0):.0f}%" for k, q in g.groupby("kind")))
