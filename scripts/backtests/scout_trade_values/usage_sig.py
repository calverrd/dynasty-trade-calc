"""(A) Role risers split by what moved: workload (expected points per game up 3+) vs points only (expected points up
under 1). (B) The Stats tab's +/- Usage flags: season-to-date PPR PPG vs the PPR PPG his Role Forecast points to
(Over: +3 and 20%+; Under: the reverse; 4+ games, 40%+ snaps, 5+ forecast PPG), recap weeks 5-13. Both on trade value:
DynastyProcess, first snapshot on or after the Tuesday after the recap week, +6 weeks / +6 months, vs same position,
age +/-2, value +/-25% peers (2020-2025). Points for (B): next 2-4 games vs season PPG."""
import sys, math, datetime as dt, statistics as stt
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], "/home/claude/rbrepo"]
exec(open("regrade.py").read().split("R = dict(hot=[]")[0])
import t4_helpers as H
H.DP = "/tmp/dp"; rng = np.random.default_rng(8)
ev, pts_out = [], []
for season in range(2016, 2026):
    PL = load(season); tcar = {}
    for p in PL:
        for r in p["rows"]: tcar[(r["w"], r["tm"])] = tcar.get((r["w"], r["tm"]), 0) + r["car"]
    def feat(p, rows):
        Mw = UTIL_W[p["pos"]]; m = lambda k: sum(float(r[k] or 0) for r in rows) / len(rows)
        rsh = sum((r["car"] / tcar[(r["w"], r["tm"])]) if tcar.get((r["w"], r["tm"])) else 0 for r in rows) / len(rows)
        x = [m("snpp"), rsh, m("tsh"), m("aysh"), m("pp")]
        pred = Mw["b0"] + sum(w * v for w, v in zip(Mw["w"], x))
        return max(0, min(100, 100 * pred / Mw["top"])), pred, m("xfp"), m("pp"), m("snpp")
    for W in range(5, 14):
        mov = []
        for p in PL:
            g = [r for r in p["rows"] if r["w"] <= W]
            now = [r for r in g if W - 3 <= r["w"]][-3:]
            if len(now) >= 2 and now[-1]["w"] >= W - 1:
                before = [r for r in g if r["w"] < now[0]["w"]]
                if len(before) >= 3:
                    a, b = feat(p, now), feat(p, before)
                    if max(a[0], b[0]) >= 35: mov.append((p, a[0] - b[0], a[2] - b[2]))
            if len(g) >= 4:   # +/- Usage
                s, pred, xf, pp, sn = feat(p, g)
                if sn >= 40 and pred >= 5:
                    gap = pp - pred
                    lab = "u_over" if gap >= 3 and gap >= 0.2 * pred else "u_under" if -gap >= 3 and -gap >= 0.2 * pred else None
                    if lab:
                        ev.append(dict(list=lab, season=season, W=W, n=p["n"], pos=p["pos"]))
                        nx = [r for r in p["rows"] if W < r["w"] <= W + 5][:4]
                        if len(nx) >= 2: pts_out.append(dict(list=lab, season=season, nx=stt.mean(r["pp"] for r in nx), f=pp, pred=pred))
        up = sorted([m for m in mov if m[1] >= 8], key=lambda m: -m[1])[:15]
        for p, dd, dx in up:
            lab = "up_workload" if dx >= 3 else "up_points" if dx < 1 else None
            if lab: ev.append(dict(list=lab, season=season, W=W, n=p["n"], pos=p["pos"]))
E = pd.DataFrame(ev); P2 = pd.DataFrame(pts_out)
print("Counts:", E.groupby("list").size().to_dict())
for lab in ("u_over", "u_under"):
    g = P2[P2.list == lab]
    print(f"{lab} points (2016-25): n {len(g)}, season PPG {g.f.mean():.1f}, forecast {g.pred.mean():.1f}, next {g.nx.mean():.1f}; next closer to forecast than to season PPG {100 * np.mean((g.nx - g.pred).abs() < (g.nx - g.f).abs()):.0f}%")
E = E[E.season >= 2020].copy(); E["key"] = E.n.map(H.norm); rows = []
for (season, W), grp in E.groupby(["season", "W"]):
    d0 = H.week_date(season, W); v0, w0 = H.snapshot(d0 + dt.timedelta(days=7))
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
                pe = a[(a.pos == r.pos) & ~a.key.isin(on) & a.value_2qb0.between(0.75 * v, 1.25 * v) & ((a.age - ag).abs() <= 2)]
                if len(pe) >= 3: rows.append(dict(list=lab, h=h, season=season, ex=me.lr.iloc[0] - pe.lr.median()))
M = pd.DataFrame(rows)
for lab in ("up_workload", "up_points", "u_over", "u_under"):
    for h in ("6w", "6m"):
        g = M[(M.list == lab) & (M.h == h)]
        if g.empty: continue
        ss = g.season.unique(); bs = [np.median(pd.concat([g[g.season == s] for s in rng.choice(ss, len(ss))]).ex) for _ in range(2000)]
        hf = lambda lo, hi: f"{np.expm1(g[(g.season >= lo) & (g.season <= hi)].ex.median()) * 100:+.0f}%"
        print(f"{lab:12} +{h}: n {len(g):4}  median {np.expm1(g.ex.median()) * 100:+5.1f}% (90% {np.expm1(np.percentile(bs, 5)) * 100:+.0f}% to {np.expm1(np.percentile(bs, 95)) * 100:+.0f}%)  beat {100 * np.mean(g.ex > 0):.0f}%  halves {hf(2020, 2022)} / {hf(2023, 2025)}")
