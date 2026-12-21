"""Role Forecast: the inputs we don't have (PLAN.md). Windows and v1 formula as role_util_lab.py. Backtest only.
usage: python3 lab.py REPO CATCH_DIR SNAPS_DIR IDS_CSV DRAFT_CSV"""
import json, os, sys, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
warnings.filterwarnings("ignore")
REPO, CA, SN, IDS, DR = sys.argv[1:6]
SEASONS = range(2016, 2026); POS = ("RB", "WR", "TE"); K = 5; rng = np.random.default_rng(7)
UTIL_W = {"RB": (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]), "TE": (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}   # index.html UTIL_W (N59)
R, allc, last = [], [], {}
for y in range(2015, 2026):
    d = json.load(open(f"{REPO}/data/stats/{y}.json")); C = d["cols"]; iw, it, ic = C.index("w"), C.index("tm"), C.index("car")
    for pid, p in d["players"].items():
        allc += [(y, r[iw], r[it], float(r[ic] or 0)) for r in p["rows"]]
        if p["pos"] in POS: R += [dict(zip(C, r), pid=pid, pos=p["pos"], yr=y) for r in p["rows"]]
df = pd.DataFrame(R); num = [c for c in df.columns if c not in ("tm", "opp", "pid", "pos")]; df[num] = df[num].apply(pd.to_numeric, errors="coerce").fillna(0)
df["ppr"] = .04*df.py + 4*df.ptd - 2*df.int + .1*(df.ry+df.cy) + 6*(df.rtd+df.ctd+df.sttd) + df.rec + 2*(df.p2+df.r2+df.c2) - 2*df.fl
tc = pd.DataFrame(allc, columns=["yr", "w", "tm", "car"]).groupby(["yr", "w", "tm"]).car.sum().rename("tcar"); df = df.join(tc, on=["yr", "w", "tm"]); df["rsh"] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)
s = df.groupby(["pid", "yr"]).ppr.agg(["mean", "size"]); last = {(p, y + 1): m for (p, y), (m, n) in zip(s.index, s.values) if n >= 8}
df = df[df.yr >= 2016].copy(); df["silent"] = 0
df["rtsh"] = (df.rt / df.groupby(["yr", "w", "tm"]).rt.transform("max").replace(0, np.nan)).fillna(0)
c = pd.concat([pd.read_csv(f"{CA}/catch_{y}.csv") for y in range(2022, 2026)]).rename(columns=dict(season="yr", week="w", posteam="tm", receiver_player_id="pid")); T = c.groupby(["yr", "w", "tm"])[["c", "cay"]].transform("sum")
c["csh"], c["caysh"] = c.c / T.c.replace(0, np.nan), (c.cay / T.cay.where(T.cay > 20)).clip(-.5, 1.5)
df = df.merge(c[["yr", "w", "tm", "pid", "csh", "caysh"]], on=["yr", "w", "tm", "pid"], how="left"); df[["csh", "caysh"]] = df[["csh", "caysh"]].fillna(0)
dr = pd.read_csv(DR, low_memory=False).dropna(subset=["gsis_id"]).drop_duplicates("gsis_id"); PK, DY = dict(zip(dr.gsis_id, dr.pick)), dict(zip(dr.gsis_id, dr.season))
fs = df.groupby("pid").yr.min().to_dict()
# silent games: 1+ offensive snap, no stat line
ids = pd.read_csv(IDS, low_memory=False).dropna(subset=["pfr_id", "gsis_id"]); m = dict(zip(ids.pfr_id, ids.gsis_id)); pos_of = {(a, b): p for a, b, p in zip(df.pid, df.yr, df.pos)}; have = set(zip(df.pid, df.yr, df.w))
S = pd.concat([pd.read_csv(f"{SN if y >= 2022 else CA}/snaps_{y}.csv", low_memory=False) for y in SEASONS]); S = S[(S.game_type == "REG") & (S.offense_snaps > 0)]; S["pid"] = S.pfr_player_id.map(m); S = S.dropna(subset=["pid"])
Z = [dict(pid=p, yr=y, w=w, tm=t, pos=pos_of[(p, y)], snpp=100 * q if q <= 1 else q, silent=1) for p, y, w, t, q in zip(S.pid, S.season, S.week, S.team, S.offense_pct) if (p, y) in pos_of and (p, y, w) not in have]
print("silent games 2016-2025:", len(Z), "of", len(df) + len(Z), "| by position", pd.Series([z["pos"] for z in Z]).value_counts().to_dict(), "| snap% scale check", round(df.snpp.max(), 1))
full = pd.concat([df, pd.DataFrame(Z).drop_duplicates(["pid", "yr", "w"])], ignore_index=True); nn = [c for c in full.columns if c not in ("tm", "opp", "pid", "pos")]; full[nn] = full[nn].fillna(0)
def v1(pos, a): b0, w = UTIL_W[pos]; return b0 + float(np.dot(w, a[["snpp", "rsh", "tsh", "aysh", "ppr"]].mean().values))
out, sil = [], []
F = {k: g.sort_values("w").reset_index(drop=True) for k, g in full.groupby(["pid", "yr"])}
for (pid, yr), g in df.sort_values(["pid", "yr", "w"]).groupby(["pid", "yr"]):
    g = g.reset_index(drop=True); pos = g.pos[0]
    if len(g) < 8: continue
    f = F[(pid, yr)]; ex = yr - DY.get(pid, fs[pid]); lp = last.get((pid, yr))
    for i in range(3, len(g) - 4):
        a, b = g.iloc[i-3:i+1], g.iloc[:i+1]; r = dict(pos=pos, yr=yr, pid=pid, w=g.w[i], n=i+1, nxt=g.ppr.iloc[i+1:i+5].mean(), vL4=v1(pos, a), vS=v1(pos, b))
        for c_ in ("rtsh", "csh", "caysh"): r[c_ + "4"], r[c_ + "S"] = a[c_].mean(), b[c_].mean()
        r.update(ly=lp if lp is not None else 0., noly=float(lp is None), young=float(ex <= 2), cap=np.log(PK.get(pid, 262)) if ex <= 2 else 0.)
        h, nx = f[f.w <= g.w[i]], f[f.w > g.w[i]].head(4)
        r.update(nxtA=nx.ppr.mean(), zL4=v1(pos, h.tail(4)), zS=v1(pos, h), nsil=int(h.silent.sum())); out.append(r)
W = pd.DataFrame(out); W["lyxn"] = W.ly / W.n; W["nolyxn"] = W.noly / W.n
FAM = {"A routes": ["rtsh4", "rtshS"], "C catchable": ["csh4", "cshS", "caysh4", "cayshS"], "T last season": ["ly", "noly"], "D last season + draft": ["ly", "noly", "young", "cap"]}
def fp(tr, te, cs, y="nxt"):
    X, Q = tr[cs].values.astype(float), te[cs].values.astype(float); mu, sd = X.mean(0), X.std(0) + 1e-9; return Ridge(alpha=10.).fit((X - mu) / sd, tr[y].values).predict((Q - mu) / sd)
def line(lab, X, e, y="nxt", ref="control"):
    a, b = np.abs(X[e] - X[y]).values, np.abs(X[ref] - X[y]).values; gi = pd.factorize(X.pid + X.yr.astype(str))[0]; q = pd.Series(a - b).groupby(gi).agg(["sum", "count"]).values; d = rng.integers(0, len(q), (3000, len(q))); z = q[d, 0].sum(1) / q[d, 1].sum(1); lo, hi = np.percentile(z, [10 / K / 2, 100 - 10 / K / 2])
    wins = sum(np.abs(g[e] - g[y]).mean() < np.abs(g[ref] - g[y]).mean() for _, g in X.groupby("yr")); ns = X.yr.nunique(); sp = spearmanr(X[e], X[y]).statistic - spearmanr(X[ref], X[y]).statistic; b1, b0 = (X[e] - X[y]).mean(), (X[ref] - X[y]).mean()
    ok = hi < 0 and wins >= (6 if ns == 8 else 3) and sp >= 0 and abs(b1) - abs(b0) <= .05
    print(f"{lab:<24} n {len(X):>5} MAE {b.mean():.3f} -> {a.mean():.3f} ({(a-b).mean():+.4f} [{lo:+.4f}, {hi:+.4f}]) {wins}/{ns} seasons, Spearman {sp:+.4f}, bias {b0:+.2f} -> {b1:+.2f}, RMSE {((X[ref]-X[y])**2).mean()**.5:.3f} -> {((X[e]-X[y])**2).mean()**.5:.3f}  {'PASS' if ok else 'no'}")
print("windows:", W.groupby("pos").size().to_dict(), "players", W.groupby("pos").pid.nunique().to_dict(), "| scored walk-forward 2018-2025 (C: 2023-2025)\n")
keep = []
for pos in POS:
    X = W[W.pos == pos]; P = []
    for t in range(2018, 2026):
        tr, te = X[X.yr < t], X[X.yr == t].copy(); te["control"] = fp(tr, te, ["vL4", "vS"])
        for k, cs in FAM.items():
            if k[0] != "C": te[k] = fp(tr, te, ["vL4", "vS"] + cs)
        te["ctlA"] = fp(tr, te, ["vL4", "vS"], "nxtA"); te["S"] = fp(tr, te, ["zL4", "zS"], "nxtA"); P.append(te)
    P = pd.concat(P); keep.append(P)
    for k in FAM:
        if k[0] != "C": line(f"{pos} {k}", P, k)
    Q = []
    for t in range(2023, 2026):
        tr, te = X[(X.yr < t) & (X.yr >= 2022)], X[X.yr == t].copy(); te["control"] = fp(tr, te, ["vL4", "vS"]); te["C"] = fp(tr, te, ["vL4", "vS"] + FAM["C catchable"]); Q.append(te)
    line(f"{pos} C catchable", pd.concat(Q), "C"); line(f"{pos} S silent games", P, "S", "nxtA", "ctlA"); z = P[P.nsil > 0]; print(f"{'':<4}(report) windows with a silent game: n {len(z)}, bias {(z.ctlA - z.nxtA).mean():+.2f} -> {(z.S - z.nxtA).mean():+.2f}, MAE {np.abs(z.ctlA - z.nxtA).mean():.3f} -> {np.abs(z.S - z.nxtA).mean():.3f}")
    for nm, q in (("rookies", P[P.young.eq(1) & P.noly.eq(1)]), ("after 4-6 games", P[P.n <= 6]), ("after 10+ games", P[P.n >= 10])): print(f"{'':<4}(report) {nm}: n {len(q)}, control {np.abs(q.control-q.nxt).mean():.3f}, T {np.abs(q['T last season']-q.nxt).mean():.3f}, D {np.abs(q['D last season + draft']-q.nxt).mean():.3f}")
    print()
P = pd.concat(keep); print("said vs did, control, 2018-2025 (PPG):"); P["bin"] = pd.cut(P.control, [0, 5, 8, 11, 14, 17, 40]); print(P.groupby(["pos", "bin"], observed=True).agg(n=("nxt", "size"), said=("control", "mean"), did=("nxt", "mean")).round(1).unstack(0).to_string())
P.to_pickle("/home/claude/work/role/P.pkl")
