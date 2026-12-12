"""Weekly Report lists vs trade value (2020-2025 seasons). For each flagged player-week (flags.csv from regrade.py):
DynastyProcess value_2qb on the Tuesday after the recap week, then +6 weeks and +6 months; excess = his log change
minus the median of peers (same position, value within +/-25%, age within +/-2 years, not on that list that week).
Also: the flagged players' points edge vs PPG-matched controls, with a season bootstrap (from regrade's numbers)."""
import sys, csv, datetime as dt
import numpy as np, pandas as pd
import t4_helpers as H
XS, YS = np.load('map_x.npy'), np.load('map_y.npy')
KT = lambda v: np.interp(v, XS, YS)
H.DP = sys.argv[1]; rng = np.random.default_rng(4)
F = pd.read_csv("flags.csv"); F = F[F.season >= 2020].copy(); F["key"] = F.n.map(H.norm)
rows = []
for (season, W), grp in F.groupby(["season", "W"]):
    d0 = H.week_date(season, W)   # the Tuesday after the recap week
    # start price: the first snapshot ON OR AFTER that Tuesday (so it already reflects the recap week's games)
    v0, w0 = H.snapshot(d0 + dt.timedelta(days=7))
    if v0 is None or v0.empty or pd.Timestamp(w0).date() < d0: continue
    d0 = pd.Timestamp(w0).date()
    for h, days in (("6w", 42), ("6m", 182)):
        v1, w1 = H.snapshot(d0 + dt.timedelta(days=days))
        if v1 is None or v1.empty or pd.Timestamp(w1).date() < d0 + dt.timedelta(days=days - 14): continue
        a = v0[["key", "pos", "age", "value_2qb"]].merge(v1[["key", "pos", "value_2qb"]], on=["key", "pos"], suffixes=("0", "1"))
        a = a[a.value_2qb0 > 0]; a["lr"] = np.log(a.value_2qb1.clip(lower=1) / a.value_2qb0)
        for lab, g in grp.groupby("list"):
            on = set(g.key)
            for r in g.itertuples():
                me = a[(a.key == r.key) & (a.pos == r.pos)]
                if me.empty: continue
                v, ag = me.value_2qb0.iloc[0], me.age.iloc[0]
                pe = a[(a.pos == r.pos) & ~a.key.isin(on) & (a.value_2qb0.between(0.75 * v, 1.25 * v)) & ((a.age - ag).abs() <= 2)]
                if len(pe) < 3: continue
                v1 = me.value_2qb1.iloc[0]; lk = np.log(KT(max(v1, 1)) / KT(v)); pk = np.log(KT(pe.value_2qb1.clip(lower=1).values) / KT(pe.value_2qb0.values))
                rows.append(dict(list=lab, h=h, season=season, W=W, n=r.n, pos=r.pos, v0=v, kt0=float(KT(v)), age=ag, ex=me.lr.iloc[0] - pe.lr.median(), exk=lk - np.median(pk), beat=float(me.lr.iloc[0] > pe.lr.median()), peers=len(pe)))
M = pd.DataFrame(rows)
print("START PRICE AFTER THE RECAP WEEK. Trade value after a Weekly Report flag (DynastyProcess value_2qb; vs same-position, same-age, same-price peers)\n")
for lab in ("hot", "cold", "up", "down"):
    for h in ("6w", "6m"):
        g = M[(M.list == lab) & (M.h == h)]
        if g.empty: continue
        seasons = g.season.unique()
        bs = [np.median(pd.concat([g[g.season == s] for s in rng.choice(seasons, len(seasons))]).ex) for _ in range(2000)]
        half = lambda lo, hi: f"{np.expm1(g[(g.season >= lo) & (g.season <= hi)].ex.median()) * 100:+.1f}%"
        print(f"{lab:5} +{h}: n {len(g)}  median excess {np.expm1(g.ex.median()) * 100:+.1f}% (90% {np.expm1(np.percentile(bs, 5)) * 100:+.1f}% to {np.expm1(np.percentile(bs, 95)) * 100:+.1f}%)  beat peers {100 * np.mean(g.ex > 0):.0f}%  halves 2020-22 {half(2020, 2022)} / 2023-25 {half(2023, 2025)}")
M.to_csv("rows_k.csv", index=False)
