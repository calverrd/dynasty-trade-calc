#!/usr/bin/env python3
"""Lab 54: QB Year 2-3 odds with recency-blended PPG (0.5 x season PPG + 0.5 x last-4-games PPG). Plan:
lab54_plan_qb_recency_ppg.txt (filed first). Fits exactly as scripts/y2/y2_model.py (QB: pdl, PPG, A, each x t, plus t, t^2;
numpy-std scaling; L2 logistic C 0.03; held out by class; hit odds capped at the starter odds).
Usage: python3 l54.py FRAME_CSV PUBLISHED_rookie-y2.json"""
import sys, json
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, QuantileRegressor
F = pd.read_csv(sys.argv[1]); PUB = json.load(open(sys.argv[2]))
C, HIT, ST, LAST_DONE, NB = 0.03, 20, 16, 2025, 5000
F = F[F.pos == "QB"].copy()
F["l4ppg"] = np.where(F.gp_l4 > 0, F.qbp_l4 / F.gp_l4.clip(lower=1), F.ppg)
F["ppgb"] = 0.5 * F.ppg + 0.5 * F.l4ppg
def X_(D, cols):
    X = D[cols].astype(float).copy(); t = D.t.values
    for c in cols: X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t
    return X.values
def fit(D, y, cols, kind="logit"):
    X = X_(D, cols); mu, sd = X.mean(0), X.std(0) + 1e-9
    if kind == "logit": return LogisticRegression(C=C, max_iter=4000).fit((X - mu) / sd, y), mu, sd, kind, cols
    return QuantileRegressor(quantile=0.5, alpha=0.01, solver="highs").fit((X - mu) / sd, y), mu, sd, kind, cols
def pred(M, D):
    m, mu, sd, kind, cols = M; Z = (X_(D, cols) - mu) / sd
    return m.predict_proba(Z)[:, 1] if kind == "logit" else np.clip(m.predict(Z), 0, None)
def oof(H, y, cols, kind="logit", walk=None):
    p = np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        if walk and c < walk: continue
        tr = (H.yr < c).values if walk else (H.yr != c).values; te = (H.yr == c).values
        p[te] = pred(fit(H[tr], y[tr], cols, kind), H[te])
    return p
P = F[F.scored].reset_index(drop=True)
H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True); N = P[~P.yr.isin(H.yr.unique())].reset_index(drop=True)
yh, ys = (H.best >= HIT).astype(int).values, (H.best >= ST).astype(int).values
SHIP, NEW = ["pdl", "ppg", "A"], ["pdl", "ppgb", "A"]

# ---------------- STEP 0 ----------------
ph, ps = oof(H, yh, SHIP), oof(H, ys, SHIP); pj = oof(H, H.best.values.astype(float), SHIP, "median")
nh, nsv = pred(fit(H, yh, SHIP), N), pred(fit(H, ys, SHIP), N); nj = pred(fit(H, H.best.values.astype(float), SHIP, "median"), N)
A = pd.concat([H.assign(p=np.minimum(ph, ps), p12=ps, proj=pj), N.assign(p=np.minimum(nh, nsv), p12=nsv, proj=nj)], ignore_index=True)
pubq = {p["gid"]: p for p in PUB["pos"]["QB"]["players"] if p.get("now") is not None and p["yr"] <= 2025}
worst = 0.0; nchk = 0
for gid, d in A.groupby("gid"):
    d = d.sort_values("k"); r0 = d.iloc[-1]; q = pubq[gid]; nchk += 1
    v = [None] * 14
    for k, pv in zip(d.k, d.p): v[int(k) - 4] = round(100 * float(pv), 1)
    worst = max(worst, abs(round(100 * r0.p, 1) - q["now"]), abs(round(100 * r0.p12, 1) - q["now12"]), abs(round(float(r0.proj), 1) - q["proj"]),
                max(abs(a - b) for a, b in zip(v, q["v"]) if a is not None and b is not None))
    assert [a is None for a in v] == [b is None for b in q["v"]] and int(r0.gp) == q["gp"]
print(f"LAB 54. QBs: settled classes {H.yr.min()}-{H.yr.max()} {H.gid.nunique()} players ({len(H)} rows), classes 2024-2025 {N.gid.nunique()}")
print(f"STEP 0: {nchk} published QBs (classes 2011-2025, every v, now, now12, proj, gp): max |diff| {worst:.1f} -> {'MATCH' if worst == 0 else 'MISMATCH'}")
if worst != 0 or nchk != len(pubq): sys.exit("STEP 0 failed: stop")

# ---------------- MAIN ----------------
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(1 - np.clip(p, 1e-4, 1 - 1e-4)))
def auc(p, y):
    a, b = p[y == 1], p[y == 0]; return float((a[:, None] > b[None, :]).mean() + 0.5 * (a[:, None] == b[None, :]).mean())
fin, g8, g12 = H.fin.values, (H.k == 8).values, (H.k == 12).values
s20 = np.minimum(ph, ps); n20h, n16 = oof(H, yh, NEW), oof(H, ys, NEW); n20 = np.minimum(n20h, n16)
w20 = np.minimum(oof(H, yh, SHIP, walk=2016), oof(H, ys, SHIP, walk=2016)); wn20 = np.minimum(oof(H, yh, NEW, walk=2016), oof(H, ys, NEW, walk=2016))
rng = np.random.default_rng(54)
def boot(mask, pb, pn, y):
    d = pd.DataFrame({"c": H.yr.values[mask], "e": ll(pn[mask], y[mask]) - ll(pb[mask], y[mask])})
    s, n = d.groupby("c").e.sum(), d.groupby("c").size(); cl = s.index.values
    bs = np.array([s.loc[x].sum() / n.loc[x].sum() for x in (rng.choice(cl, len(cl)) for _ in range(NB))])
    return s.sum() / n.sum(), bs, s / n, s, n
g1, b1, per, S1, N1 = boot(fin, s20, n20, yh)
best = per.idxmin(); drop = (S1.sum() - S1[best]) / (N1.sum() - N1[best])
wm = fin & (H.yr >= 2016).values; g2 = boot(wm, w20, wn20, yh)[0]
g3 = boot(fin, ps, n16, ys)[0]
g4 = 0.5 * (boot(g8, s20, n20, yh)[0] + boot(g12, s20, n20, yh)[0])
top_s, top_n = fin & (s20 >= 0.5), fin & (n20 >= 0.5)
gap_s, gap_n = 100 * (s20[top_s].mean() - yh[top_s].mean()), 100 * (n20[top_n].mean() - yh[top_n].mean())
G = dict(G1=g1 < 0 and np.percentile(b1, 95) < 0, G2=g2 < 0, G3=g3 <= 0, G4=g4 <= 0, G5=abs(gap_n) <= 5 or abs(gap_n) <= abs(gap_s),
         G6=int((per < 0).sum()) >= 7 and drop < 0)
print(f"\nSeason end, 20+ (n {fin.sum()}, hits {yh[fin].sum()}): shipped {ll(s20[fin], yh[fin]).mean():.4f} -> {ll(n20[fin], yh[fin]).mean():.4f} ({g1:+.4f}; "
      f"90% {np.percentile(b1, 5):+.4f} to {np.percentile(b1, 95):+.4f}), better in {int((per < 0).sum())} of {len(per)} classes; without the best class ({best}) {drop:+.4f}")
print(f"  G2 walk-forward 2016-2023 {g2:+.4f} | G3 16+ {g3:+.4f} | G4 games 8 / 12 {g4:+.4f} | G5 50%+ band: shipped said {100*s20[top_s].mean():.1f} did {100*yh[top_s].mean():.1f} (n {top_s.sum()}), "
      f"new said {100*n20[top_n].mean():.1f} did {100*yh[top_n].mean():.1f} (n {top_n.sum()})")
print("  per class: " + " ".join(f"{c}:{v:+.4f}" for c, v in per.items()))
print(f"  -> {'PASS' if all(G.values()) else 'no'} ({', '.join(k for k, v in G.items() if not v) or 'all met'})")
nt = fin & (H.gp > 5).values; mid = fin & H.gp.between(6, 10).values
print(f"\nReported: AUC {auc(s20[fin], yh[fin]):.3f} -> {auc(n20[fin], yh[fin]):.3f}; 6+ games (n {nt.sum()}) {auc(s20[nt], yh[nt]):.3f} -> {auc(n20[nt], yh[nt]):.3f}; "
      f"6-10 games (n {mid.sum()}, {yh[mid].sum()} hit) said {100*s20[mid].mean():.0f}% -> {100*n20[mid].mean():.0f}%")
for lo, hi in ((0, .1), (.1, .25), (.25, .5), (.5, 1.01)):
    a, b = fin & (s20 >= lo) & (s20 < hi), fin & (n20 >= lo) & (n20 < hi)
    print(f"  {int(100*lo)}-{int(100*min(hi, 1))}%: shipped n {a.sum()} said {100*s20[a].mean():.1f} did {100*yh[a].mean():.1f} | new n {b.sum()} said {100*n20[b].mean():.1f} did {100*yh[b].mean():.1f}")
E = H[fin].assign(sp=100 * s20[fin], np_=100 * n20[fin], d=(ll(n20, yh) - ll(s20, yh))[fin], y=yh[fin])
for lab, d in (("biggest gains", E.sort_values("d").head(6)), ("biggest losses", E.sort_values("d", ascending=False).head(6))):
    print(f"  {lab}: " + "; ".join(f"{r.n} {int(r.yr)} {r.sp:.0f}->{r.np_:.0f}% ({'hit' if r.y else 'miss'})" for r in d.itertuples()))
fh, fs = fit(H, yh, SHIP), fit(H, ys, SHIP); nh_, ns_ = fit(H, yh, NEW), fit(H, ys, NEW)
L = N.sort_values("k").groupby("gid").tail(1)
print("\n2024-2025 classes, rookie-end odds (inputs only; outcomes need 2026-2027): " + "; ".join(
    f"{r.n} '{str(int(r.yr))[2:]} {100*min(a, b):.0f}->{100*min(c, d):.0f}% (PPG {r.ppg:.1f}, last 4 {r.l4ppg:.1f})"
    for r, a, b, c, d in zip(L.itertuples(), pred(fh, L), pred(fs, L), pred(nh_, L), pred(ns_, L))))
