#!/usr/bin/env python3
"""Leads lab, lead 3: rookie-season expected points (xFP, ffopportunity's ep_weekly) in the Year 2-3 model. The model's
own frame (dump_y2.py) and its own recipe (y2_model.py: inputs x checkpoint-time interactions, L2 logistic, C 0.3 / QB
0.03, every checkpoint row, each class held out); target his headline mark in Year 2 or 3. One look: a lead is worth a
filed plan only if the held-out log loss drops with a class-bootstrap range below 0 (Bonferroni k = 2) at a position.
xFP per team game = his rookie-season expected PPR points through the checkpoint's last team week / team games (k).
usage: python3 -I y2_xfp.py Y2F_PKL EP_DIR[,EP_DIR...] OUT_TXT
"""
import glob, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
FP, EPD, OUT = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
rng = np.random.default_rng(17); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
FEAT = {"RB": ["pdl", "ppg", "A"], "WR": ["pdl", "U", "A"], "TE": ["lp", "U", "A"], "QB": ["pdl", "ppg", "A"]}   # y2_model.py L64
HIT = {"WR": 14, "RB": 15, "TE": 12, "QB": 20}; CP = {"QB": 0.03}; C = 0.3
F = pd.read_pickle(FP)
eps = {}
for d in EPD:
    for f in glob.glob(os.path.join(d, "ep_*.csv")):
        y = int(os.path.basename(f)[3:7]); eps.setdefault(y, f)
E = pd.concat([pd.read_csv(f, usecols=["season", "week", "player_id", "total_fantasy_points_exp"]) for y, f in sorted(eps.items()) if y <= 2025])
E = E.groupby(["player_id", "season", "week"]).total_fantasy_points_exp.sum().reset_index()
ys = sorted(E.season.unique())
cum = {}
for (g, s), d in E.groupby(["player_id", "season"]): cum[(g, s)] = d.sort_values("week")[["week", "total_fantasy_points_exp"]].values
def xfp_through(g, s, w):
    a = cum.get((g, s))
    if a is None: return 0.0 if s in ys else np.nan   # a season the file covers: no row = 0 expected points; not covered = missing
    return float(a[a[:, 0] <= w, 1].sum())
F["X"] = [xfp_through(g, int(s), int(w)) / max(int(k), 1) if not pd.isna(w) else np.nan for g, s, w, k in zip(F.gid, F.yr, F.wlast, F.k)]
def Xmat(D, cols):
    X = D[cols].astype(float).copy(); t = D.t.values
    for c in cols: X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t; return X.values
def loco(H, cols, y, pos):
    p = np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        tr, te = (H.yr != c).values, (H.yr == c).values
        Xtr, Xte = Xmat(H[tr], cols), Xmat(H[te], cols); mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
        p[te] = LogisticRegression(C=CP.get(pos, C), max_iter=4000).fit((Xtr - mu) / sd, y[tr]).predict_proba((Xte - mu) / sd)[:, 1]
    return p
ll = lambda y, p: -(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
LAST_DONE = 2025
say(f"# Leads lab, lead 3: rookie xFP in the Year 2-3 model. ep files {min(ys)}-{max(ys)}; frame classes {F.yr.min()}-{F.yr.max()}")
for pos in ["WR", "RB", "TE", "QB"]:
    P = F[(F.pos == pos) & F.scored & (F.snapdata | (pos != "TE"))]
    H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True)
    H = H[H.X.notna()].reset_index(drop=True)
    y = (H.best >= HIT[pos]).astype(int).values
    base = FEAT[pos]; use = "ppg" if pos in ("RB", "QB") else "U"
    V = {"base": base, "add_xfp": base + ["X"], "xfp_for_" + use: [c if c != use else "X" for c in base]}
    P_ = {k: loco(H, v, y, pos) for k, v in V.items()}
    fin = H.fin.values.astype(bool)
    say(f"\n## {pos} {HIT[pos]}+ in Year 2-3: {H.gid.nunique()} players, classes {H.yr.min()}-{H.yr.max()}, {len(H)} checkpoint rows; "
        f"base log loss {ll(y, P_['base']).mean():.4f} (season-end rows {ll(y[fin], P_['base'][fin]).mean():.4f}); corr(xFP/g, {use}) {np.corrcoef(H.X, H[use])[0,1]:.2f}")
    for k in list(V)[1:]:
        d = ll(y, P_[k]) - ll(y, P_["base"]); cls = H.yr.values; keys = sorted(set(cls))
        byc = {c: d[cls == c] for c in keys}; bs = []
        for _ in range(3000):
            pick = rng.choice(len(keys), len(keys)); bs.append(np.concatenate([byc[keys[i]] for i in pick]).mean())
        lo, hi = np.percentile(bs, [2.5, 97.5])   # 90% with Bonferroni k = 2
        won = sum(1 for c in keys if byc[c].mean() < 0)
        dfin = d[fin].mean()
        say(f"  {k:14} Δlog loss {d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] better in {won}/{len(keys)} classes; season-end rows {dfin:+.4f} -> "
            f"{'LEAD' if hi < 0 else 'no lead'}")
open(OUT, "w").write("\n".join(lines) + "\n")
