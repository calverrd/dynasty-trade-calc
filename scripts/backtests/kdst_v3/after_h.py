"""After test H's verdict (report only): is K2's miss under a retractable roof the roof or the five home teams' kickers? Actual minus K2 (walk-forward) for the home and the visiting kicker there,
and beside it the same split in fixed domes and outdoors. usage: RAW_DIR=... LAB_DIR=... python3 after_h.py > out/after_h.txt"""
import numpy as np, pandas as pd
import lab as L
T = L.T; L.outdoors(); T["k2"] = L.k2base(range(2004, 2027)); T["ishome"] = (T.tm == T.home).astype(int); d = T[T.k.notna() & T.k2.notna() & T.season.between(2004, 2026) & ((T.season < 2026) | (T.week <= 15))].copy(); d["res"] = d.k - d.k2
d["place"] = np.where(d.ret == 1, "retractable", np.where(d.dome == 1, "fixed dome", "outdoors")); print("# Actual minus K2 (walk-forward), kicker points a game: mean (standard error, n). Weeks 3+; 2026 = Weeks 3-15")
for a, b in ((2004, 2017), (2018, 2025), (2026, 2026), (2004, 2026)):
    print(f"{a}-{b}")
    for pl in ("retractable", "fixed dome", "outdoors"):
        x = d[d.season.between(a, b) & (d.place == pl)]; f = lambda g: f"{g.res.mean():+.2f} ({g.res.std() / np.sqrt(len(g)):.2f}, {len(g)})"
        print(f"   {pl:12s} all {f(x)}   home kicker {f(x[x.ishome == 1])}   visiting kicker {f(x[x.ishome == 0])}")
x = d[(d.place == "retractable")]; print("\nBy stadium's home team, 2004-2026, both kickers: " + "  ".join(f"{t} {g.res.mean():+.2f} ({len(g)})" for t, g in x.groupby("home")))
x = x[x.season >= 2018]; print("By stadium's home team, 2018-2026, visiting kicker only: " + "  ".join(f"{t} {g.res.mean():+.2f} ({len(g)})" for t, g in x[x.ishome == 0].groupby("home")))
