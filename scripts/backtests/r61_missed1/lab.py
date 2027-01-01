"""R61, the missed-1 free agent. Rules: PLAN.md, filed first. usage: python3 -W ignore lab.py REPO RAW (RAW has ros_<y>.csv, inj_<y>.csv, snaps_<y>.csv)"""
import ast, collections, json, math, os, sys
import numpy as np, pandas as pd
ROOT, RAW = sys.argv[1:3]; SRC = open(os.path.join(ROOT, "scripts/backtests/waiver_report/lab.py")).read()
sys.path.insert(0, os.path.join(ROOT, "scripts/report")); import build_report as br
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
NS = dict(br=br, np=np, pd=pd, json=json, collections=collections, Ridge=Ridge, make_pipeline=make_pipeline, StandardScaler=StandardScaler, ROOT=ROOT, TOP={"QB": 30, "RB": 60, "WR": 72, "TE": 24}, FIRST=2013, LAST=2025, rng=np.random.default_rng(1226))
keep = [n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in ("load", "season_ppg", "waiver_rows", "wf", "cells") or isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("played", "mean")]
exec(compile(ast.Module(body=keep, type_ignores=[]), "waiver_report/lab.py", "exec"), NS); rng = NS["rng"]
B = ["x", "x3", "x1", "over", "sn3", "sn1", "disc"]; POOL = {"A": dict(NS["TOP"]), "deep": {"QB": 53, "RB": 92, "WR": 118, "TE": 50}}

def rows(top): NS["TOP"].update(top); r = NS["waiver_rows"](); NS["TOP"].update(POOL["A"]); r["ctl"] = r.x * r.disc; return r
def cells(F, col, k):
    r = [(y, W, p, g[col].corr(g.out, method="spearman"), g.nlargest(3, col).out.mean(), g.nlargest(5, col).out.mean()) for (y, W, p), g in F.groupby(["y", "W", "pos"]) if len(g) >= 10]
    return pd.DataFrame(r, columns=["y", "W", "pos", "rho", "top3", "top5"]).set_index(["y", "W", "pos"])
def cmp(name, F, new, base, q=(5, 95)):
    a, b = cells(F, new, 3), cells(F, base, 3); d = (a - b).dropna(); per = d.groupby("y").mean(); ys = per.index; bs = [per.loc[rng.choice(ys, len(ys))].mean() for _ in range(5000)]; bs = pd.DataFrame(bs)
    s = "; ".join(f"{m} {b[m].mean():.{4 if m == 'rho' else 2}f} -> {a[m].mean():.{4 if m == 'rho' else 2}f} ({per[m].mean():+.{4 if m == 'rho' else 2}f} [{np.percentile(bs[m], q[0]):+.4f}, {np.percentile(bs[m], q[1]):+.4f}], {int((per[m] > 0).sum())} of {len(ys)})" for m in ("rho", "top3", "top5"))
    mv = (F.groupby(["y", "W", "pos"])[new].rank() != F.groupby(["y", "W", "pos"])[base].rank()).mean(); assert mv > 0, name
    print(f"  {name} [{ys.min()}-{ys.max()}, {len(F)} player-weeks, order moves on {mv:.0%}]: {s}", flush=True); return per, bs, a, b
def ratio(m, act):
    got = exp = n = 0
    for (y, p), g in m.groupby(["y", "pos"]):
        c = act[(act.y == y) & (act.pos == p)].sort_values("ctl")
        if len(c) > 20: got += g.out.sum(); exp += np.interp(g.ctl, c.ctl, c.out.rolling(41, center=True, min_periods=5).mean()).sum(); n += len(g)
    return n, got / exp if exp else np.nan

A = rows(POOL["A"]); DP = rows(POOL["deep"])
st, inj, sp = {}, {}, {}
for y in range(2013, 2026):
    r = pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False); r = r[r.game_type == "REG"] if "game_type" in r else r
    st.update({(y, int(w), g): s for w, g, s in zip(r.week, r.gsis_id, r.status) if isinstance(g, str)}); g2p = {p: g for p, g in zip(r.pfr_id, r.gsis_id) if isinstance(p, str) and isinstance(g, str)}
    i = pd.read_csv(f"{RAW}/inj_{y}.csv", low_memory=False); inj.update({(y, int(w), g): s for w, g, s in zip(i.week, i.gsis_id, i.report_status) if isinstance(g, str) and isinstance(s, str)})
    s = pd.read_csv(f"{RAW}/snaps_{y}.csv", low_memory=False); sp.update({(y, int(w), g2p[p]): float(t or 0) for w, p, t in zip(s.week, s.pfr_player_id, s.st_snaps) if p in g2p})
for F in (A, DP):
    k = list(zip(F.y, F.W, F.pid)); F["st"] = [st.get(z, "none") for z in k]; F["inj"] = [inj.get(z, "") for z in k]; F["sts"] = [sp.get(z, -1) for z in k]; F["m1"] = (F.missed == 1).astype(float); F["ppgr"] = 0
    F["fpg"] = F.tot / F.g; F["gone"] = F.st.isin(["RES", "PUP", "NFI", "SUS", "RSN", "NWT", "CUT", "RET", "EXE", "TRC", "TRD", "TRT"]) | F.inj.eq("Out")
    for m, n in ((.3, "c3"), (.5, "c5"), (.7, "c7")): F[n] = F.ctl * np.where(F.missed == 1, m, 1)
ACT = A[A.missed < 2].copy(); D2 = DP[DP.missed < 2].copy()
# the pool A line by points a game: every player-week's PPG rank needs the players pool A dropped, so rank over a pool with no cut
ALL = rows({p: 0 for p in POOL["A"]}); ALL["pr"] = (ALL.tot / ALL.g).groupby([ALL.y, ALL.W, ALL.pos]).rank(ascending=False, method="first"); pr = dict(zip(zip(ALL.y, ALL.W, ALL.pid), ALL.pr)); ACT["pr"] = [pr[z] for z in zip(ACT.y, ACT.W, ACT.pid)]
print(f"## Part A. Rows 2013-2025, Weeks 4-13, missed 0 or 1: pool A {len(ACT)}, deep {len(D2)}; missed exactly 1: {int(ACT.m1.sum())} ({ACT.m1.mean():.0%}), deep {int(D2.m1.sum())}")
act = ACT[ACT.missed == 0]; m1 = ACT[ACT.missed == 1]; n, q = ratio(m1, act); per = {y: ratio(m1[m1.y == y], act)[1] for y in range(2013, 2026)}
print(f"1. Points against active players with the same usage value: missed 1 {q:.2f} ({n}); by season " + " ".join(f"{y % 100}:{v:.2f}" for y, v in per.items()) + f"; missed 2+ {ratio(A[A.missed >= 2], act)[1]:.2f}")
dq = ratio(D2[D2.missed == 1], D2[D2.missed == 0]); print(f"   deep pool {dq[1]:.2f} ({dq[0]})")
why = np.where(m1.gone & m1.inj.ne("Out"), "IR / PUP / suspended / cut", np.where(m1.inj.eq("Out"), "ruled Out", np.where(m1.inj.isin(["Doubtful", "Questionable"]), "Doubtful / Questionable", np.where(m1.st.eq("ACT") & (m1.sts > 0), "played special teams only", np.where(m1.st.eq("ACT"), "active roster, no snap of any kind", np.where(m1.st.eq("INA"), "inactive, no tag", np.where(m1.st.eq("DEV"), "practice squad", "other")))))))
for w in pd.Series(why).value_counts().index: k = m1[why == w]; n, q = ratio(k, act); print(f"   {w:38s} {len(k):5d} {len(k) / len(m1):4.0%}  {q:.2f} of the same-usage points; 0 points in all four weeks {(k.out == 0).mean():.0%}")
print(f"   (active players: 0 points in all four weeks {(act.out == 0).mean():.0%})")
print("2. The page's value against it with a cut for missed 1, pool A"); [cmp(f"x {l}", ACT, c, "ctl") for l, c in (("0.7", "c7"), ("0.5", "c5"), ("0.3", "c3"))]
print("3. x 0.5 in narrower pools"); cmp("deep pool", D2, "c5", "ctl"); N = ACT[ACT.pr > ACT.pos.map(POOL["A"])]; cmp("outside the line by points a game too", N, "c5", "ctl"); cmp("no IR, cut or Out", ACT[~ACT.gone], "c5", "ctl"); cmp("deep, no IR, cut or Out", D2[~D2.gone], "c5", "ctl")
ACT["shuf"] = ACT.groupby(["y", "W", "pos"]).m1.transform(lambda v: rng.permutation(v.values)); ACT["cs"] = ACT.ctl * np.where(ACT.shuf == 1, .5, 1); cmp("self-test, the flag shuffled", ACT, "cs", "ctl")

print("\n## Part B. The forecast frozen for January (W2), with and without the missed game; walk-forward, 2016-2025, pool A")
wf = NS["wf"]; ACT["w2"] = wf(ACT, B, 2016); ACT["wm"] = wf(ACT, B + ["m1"], 2016); T = ACT[ACT.y >= 2016].copy(); T["w5"] = T.w2.clip(lower=0) * np.where(T.missed == 1, .5, 1)
c = cells(T, "ctl", 3).rho.mean(), cells(T, "w2", 3).rho.mean(); print(f"  self-test: page {c[0]:.4f} (lab.txt 0.4602), W2 {c[1]:.4f} (0.4862)"); assert abs(c[0] - .4602) < 6e-4 and abs(c[1] - .4862) < 6e-4
cmp("report: W2 against the page", T, "w2", "ctl"); cmp("report: the page x 0.5 against the page", T, "c5", "ctl"); cmp("report: W2 against the page x 0.5", T, "w2", "c5")
per, bs, a, b = cmp("M1: W2 + missed 1 against W2", T, "wm", "w2"); ok = np.percentile(bs.rho, 5) > 0 and (per.rho > 0).sum() >= 8 and a.top3.mean() >= b.top3.mean(); print("  M1:", "PASS" if ok else "fail")
print("    by position: " + "; ".join(f"{p} rho {b.xs(p, level='pos').rho.mean():.3f} -> {a.xs(p, level='pos').rho.mean():.3f}, top 3 {b.xs(p, level='pos').top3.mean():.2f} -> {a.xs(p, level='pos').top3.mean():.2f}" for p in POOL["A"])); cmp("report: W2 x 0.5 against W2", T, "w5", "w2")
# deep pool: fit on pool A, scored on the deep rows
def fit_on(tr0, te0, cols):
    o = pd.Series(np.nan, index=te0.index)
    for y in range(2016, 2026):
        for p in POOL["A"]:
            tr, te = tr0[(tr0.y < y) & (tr0.pos == p)], te0[(te0.y == y) & (te0.pos == p)]
            if len(te): o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[cols], tr.out).predict(te[cols])
    return o
D2["w2"], D2["wm"] = fit_on(ACT, D2, B), fit_on(ACT, D2, B + ["m1"]); cmp("check, deep pool: W2 + missed 1 against W2", D2[D2.y >= 2016], "wm", "w2")
