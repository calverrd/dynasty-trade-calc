#!/usr/bin/env python3
"""Two repairs to the low and high ends (PLAN.md, part Y).
usage: RAW_DIR LAB_DIR REPO python3 range_fix.py
live: scripts/proj/ranges.py as it is. B: the same models, taught on every game he was on the field for, the ones without a touch included. C: B, then each end moved in or out by position so that a fifth of past games fell outside it.
Scored on games he was on the field for, around the number the page shows today. C's factors come only from earlier seasons, so 2022 sets them up and 2023-2025 is scored; 2026 Weeks 1-15 is a veto."""
import json, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
warnings.filterwarnings("ignore"); LAB, REPO = os.environ["LAB_DIR"], os.environ["REPO"]; sys.path.insert(0, os.path.join(REPO, "scripts/proj"))
import ranges as RG
K = ["player_id", "season", "week"]; PO = ["QB", "RB", "WR", "TE"]; rng = np.random.default_rng(24)
fr = pd.read_pickle(LAB + "/frame.pkl"); F = fr["df"][K + ["td_dep"]].drop_duplicates(K); BT = fr["train"][K].assign(built=True)
H = pd.read_pickle(LAB + "/stack.pkl"); H = H[H.season >= RG.RANGE_FIRST].merge(F, on=K, how="left").assign(proj=lambda d: d.ours); H = H[H.proj.notna() & H.ppr.notna()].merge(BT, on=K, how="left"); H["built"] = H.built.fillna(False).astype(bool)
ON = H[H.built | H.onfield.astype(bool)].copy(); ON["yj"] = ON.ppr + np.random.default_rng(7).uniform(0, 1e-3, len(ON))   # a hair of noise: with a fifth of the games at exactly 0 the low-end model starts at the lowest value there is and never splits
T = pd.read_pickle(LAB + "/wk_page.pkl")[K + ["now"]].merge(ON, on=K, how="inner"); T = T[T.now.notna()]
def ends(M, te):
    X = te[RG.PX].copy(); X["proj"] = te.now.values; return np.maximum(np.sort(np.column_stack([m.predict(X) for m in M]), axis=1), 0.)
def factor(y, c, e, up):   # how far out the end has to sit, as a multiple of its distance from the shown number, for a fifth of games to land past it
    d = np.maximum((e - c) if up else (c - e), .25); r = ((y - c) if up else (c - y)) / d; return float(np.clip(np.quantile(r, .8), .5, 2.))
def move(P, c, pos, A):
    Q = P.copy()
    for p, (a, b) in A.items(): m = pos == p; Q[m, 0] = c[m] - a * np.maximum(c[m] - P[m, 0], .25); Q[m, 2] = c[m] + b * np.maximum(P[m, 2] - c[m], .25)
    return np.maximum(np.sort(Q, axis=1), 0.)
pin = lambda y, P: np.mean([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(RG.QS)], axis=0)
def cal(past): return {p: (factor(x.ppr.values, x.now.values, x.B_lo.values, False), factor(x.ppr.values, x.now.values, x.B_hi.values, True)) for p, x in past.groupby("position")}
put = lambda te, n, P: te.assign(**{n + "_lo": P[:, 0], n + "_mid": P[:, 1], n + "_hi": P[:, 2], n + "_pin": pin(te.ppr.values, P)})
done = []
for S in sorted(T.season.unique()):
    te = T[T.season == S].copy(); L = RG.fit_quantiles(H[(H.season < S) & H.built]); B = [HGB(loss="quantile", quantile=q, **RG.HGB).fit(ON[ON.season < S][RG.PX], ON[ON.season < S].yj) for q in RG.QS]
    te = put(put(te, "live", ends(L, te)), "B", ends(B, te))
    if done: A = cal(pd.concat(done)); print(S, "factors from earlier seasons (low, high):", {p: (round(a, 2), round(b, 2)) for p, (a, b) in A.items()}); te = put(te, "C", move(te[["B_lo", "B_mid", "B_hi"]].values, te.now.values, te.position.values, A))
    done.append(te)
R = pd.concat(done); tail = lambda x, n: ((x.ppr < x[n + "_lo"]).mean(), (x.ppr > x[n + "_hi"]).mean())
def rows(lab, x, a=.0125):
    s = f"{lab:<12}{len(x):>6} | " + " | ".join(f"{n} {tail(x, n)[0]:.1%} / {tail(x, n)[1]:.1%}" for n in ("live", "B", "C")); r = {}
    for n in ("B", "C"):
        d = x[n + "_pin"] - x.live_pin; g = d.groupby(x.player_id).agg(["sum", "size"]).values; i = rng.integers(0, len(g), (3000, len(g))); z = g[i, 0].sum(1) / g[i, 1].sum(1); r[n] = (d.mean(), np.quantile(z, a), np.quantile(z, 1 - a)); s += f" | {n} range error {d.mean():+.4f} [{r[n][1]:+.4f}, {r[n][2]:+.4f}]"
    print(s + f" | width {', '.join(f'{(x[n + chr(95) + chr(104) + chr(105)] - x[n + chr(95) + chr(108) + chr(111)]).median():.1f}' for n in ('live', 'B', 'C'))}"); return r
print("\nshare of games below the low end / above the high end (20% / 20% is right); range error against live, 97.5% ranges by player")
A = R[R.season.between(2023, 2025)]; V = R[R.season == 2026]; W = {}
print("\n2023-2025, every game he was on the field for"); W["all"] = rows("all", A); W.update({p: rows(p, A[A.position == p]) for p in PO})
print("\nshown at 8+ points"); [rows(p, A[(A.position == p) & (A.now >= 8)]) for p in PO]; print("shown under 5"); [rows(p, A[(A.position == p) & (A.now < 5)]) for p in PO[1:]]
print("\nonly games with a touch"); [rows(p, A[(A.position == p) & A.built]) for p in PO]
print("\n2026 Weeks 1-15 (veto)"); X = rows("all", V); [rows(p, V[V.position == p]) for p in PO]
miss = lambda x, n: np.mean([abs(t - .2) for p in PO for t in tail(x[x.position == p], n)])
for n in ("B", "C"):
    c = [all(.17 <= t <= .23 for p in PO for t in tail(A[A.position == p], n)), W["all"][n][2] < 0, all(W[p][n][1] <= 0 for p in PO), miss(V, n) < miss(V, "live") and X[n][1] <= 0]
    print(f"\n{n}: average miss of the eight ends {miss(A, 'live'):.1%} -> {miss(A, n):.1%} (2026: {miss(V, 'live'):.1%} -> {miss(V, n):.1%}); every tail 17-23%, range error lower, no position worse, 2026 agrees: {c} => {'PASS' if all(c) else 'NO PASS'}")
F_ = cal(R[R.season <= 2025]); print("\nfactors from 2022-2025 (what a live version would carry):", json.dumps({p: [round(a, 3), round(b, 3)] for p, (a, b) in F_.items()}))
