#!/usr/bin/env python3
"""Test 1 (PLAN.md): one tiered (cumulative-logit) model vs separate yes / no fits per rung. usage: run_tiers.py FRAME_DIR OUT"""
import sys, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
FD, OUT = sys.argv[1:3]
C, NB, LEVEL, FIRST_WF = 0.2, 3000, 0.90, 2015
RUNGS = {"WR": [10, 12, 14, 16, 18, 20], "RB": [10, 12, 14, 16, 18, 20], "TE": [8, 10, 12, 14, 16]}
HIT = {"WR": 14, "RB": 14, "TE": 12}; ELITE = {"WR": 18, "RB": 18, "TE": 16}
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(20)

def inputs(F, pos):
    X = pd.DataFrame(index=F.index)
    if pos == "WR":
        X["lr"] = F.log_rank; X["ed"] = F.early_declare.astype(float); X["eb"] = (F.breakout_age.fillna(21.5) <= 20.0).astype(float)
    elif pos == "RB":
        X["lp"] = F.log_pick; X["rs"] = F.best_rec_share
    else:
        X["lp"] = F.log_pick; X["ys"] = F.best_yard_share
    return X

def prep(tr, te):
    med = tr.median(); a = tr.fillna(med); b = te.fillna(med); mu, sd = a.mean(), a.std().replace(0, 1)
    return ((a - mu) / sd).values, ((b - mu) / sd).values

def fit_separate(Xa, Y, Xb):
    out = np.zeros((len(Xb), Y.shape[1]))
    for k in range(Y.shape[1]):
        y = Y[:, k]
        if y.min() == y.max(): out[:, k] = y.mean(); continue
        m = LogisticRegression(C=C, max_iter=2000).fit(Xa, y); out[:, k] = m.predict_proba(Xb)[:, 1]
    return np.minimum.accumulate(out, axis=1)   # monotone down the rungs (PLAN: the fair current way)

def fit_ordinal(Xa, Y, Xb):
    K = Y.shape[1]; p = Xa.shape[1]
    base = np.clip(Y.mean(0), 1e-3, 1 - 1e-3); a0 = np.log(base / (1 - base))
    def unpack(th):
        w = th[:p]; a = np.empty(K); a[0] = th[p]; a[1:] = th[p] - np.cumsum(np.exp(th[p + 1:]))
        return w, a
    def nll(th):
        w, a = unpack(th); z = Xa @ w
        P = expit(z[:, None] + a[None, :])                       # P(reach rung k), decreasing in k
        cls = np.c_[1 - P[:, 0], P[:, :-1] - P[:, 1:], P[:, -1]]
        lab = Y.sum(1).astype(int)
        return -np.log(np.clip(cls[np.arange(len(lab)), lab], 1e-12, 1)).sum() + 0.5 * (w @ w) / C
    th0 = np.r_[np.zeros(p), a0[0], np.log(np.clip(-np.diff(a0), 1e-3, None))]
    r = minimize(nll, th0, method="L-BFGS-B")
    w, a = unpack(r.x)
    return expit((Xb @ w)[:, None] + a[None, :])

def rps(P, Y): return ((P - Y) ** 2).mean(1)
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return -(y * np.log(p) + (1 - y) * np.log(1 - p))

for pos in ["WR", "RB", "TE"]:
    F = pd.read_pickle(f"{FD}/frame_{pos}.pkl"); F = F[(F.yr <= 2023) & F.b2s.notna()].reset_index(drop=True)
    R = RUNGS[pos]; Y = np.column_stack([(F.b2s >= r).astype(float) for r in R]); X = inputs(F, pos); yrs = F.yr.values
    Ps, Po = np.zeros_like(Y), np.zeros_like(Y)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c; Xa, Xb = prep(X[tr], X[te])
        Ps[te] = fit_separate(Xa, Y[tr], Xb); Po[te] = fit_ordinal(Xa, Y[tr], Xb)
    # walk-forward
    wf = yrs >= FIRST_WF; Ws, Wo = np.full_like(Y, np.nan), np.full_like(Y, np.nan)
    for c in np.unique(yrs[wf]):
        tr, te = yrs < c, yrs == c; Xa, Xb = prep(X[tr], X[te])
        Ws[te] = fit_separate(Xa, Y[tr], Xb); Wo[te] = fit_ordinal(Xa, Y[tr], Xb)
    rs, ro = rps(Ps, Y), rps(Po, Y); d = ro - rs
    by = pd.Series(d).groupby(yrs).mean(); classes = by.index.values
    G = {c: d[yrs == c] for c in classes}
    bs = [np.concatenate([G[c] for c in rng.choice(classes, len(classes))]).mean() for _ in range(NB)]
    lo, hi = np.quantile(bs, [(1 - LEVEL) / 2, 1 - (1 - LEVEL) / 2]); won = int((by < 0).sum())
    moved = (np.abs(Po - Ps).max(1) >= 0.005).mean()
    rung_ll = [ll(Po[:, k], Y[:, k]).mean() - ll(Ps[:, k], Y[:, k]).mean() for k in range(len(R))]
    hk, ek = R.index(HIT[pos]), R.index(ELITE[pos])
    auc = lambda P, k: roc_auc_score(Y[:, k], P[:, k]) if 0 < Y[:, k].sum() < len(Y) else float("nan")
    wdiff = np.nanmean(rps(Wo[wf], Y[wf])) - np.nanmean(rps(Ws[wf], Y[wf]))
    ok = hi < 0 and won > len(classes) / 2 and max(rung_ll) <= 0.005 and moved >= 0.5
    say(f"## {pos}: classes {yrs.min()}-{yrs.max()}, {len(F)} players; rungs {R}; share reaching each: " + " ".join(f"{r}+ {Y[:, k].mean():.0%}" for k, r in enumerate(R)))
    say(f"  RPS separate {rs.mean():.4f}, tiered {ro.mean():.4f}; difference {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] (90% class bootstrap); better in {won}/{len(classes)} classes; walk-forward from {FIRST_WF} {wdiff:+.4f}")
    say(f"  log loss by rung (tiered - separate): " + " ".join(f"{r}+ {v:+.4f}" for r, v in zip(R, rung_ll)))
    say(f"  AUC hit {HIT[pos]}+: separate {auc(Ps, hk):.3f} tiered {auc(Po, hk):.3f}; elite {ELITE[pos]}+: separate {auc(Ps, ek):.3f} tiered {auc(Po, ek):.3f}")
    say(f"  rows where the two differ by 0.5+ points at some rung: {moved:.0%}" + ("" if moved >= 0.5 else "  (non-degenerate rule: under half)"))
    say(f"  -> {'PASS' if ok else 'no'}\n")
open(OUT, "w").write("\n".join(lines) + "\n")
