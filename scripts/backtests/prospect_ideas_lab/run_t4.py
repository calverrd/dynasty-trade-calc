#!/usr/bin/env python3
"""Test 4 (PLAN.md): free stand-ins for the public WR model's inputs. usage: run_t4.py FRAME_DIR SEASONS_PKL OUT"""
import sys, os, pickle, numpy as np, pandas as pd
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_tiers.py")).read().split("\nfor pos in [")[0]
FD, SP, OUT = sys.argv[1:4]
sys.argv = ["x", FD, "/dev/null"]; exec(compile(src, "run_tiers.py", "exec"))
CLASS_F = [1.25, 1.00, 0.80, 0.65, 0.50]; MIN_TG, KB = 30, 6
S = pd.DataFrame(pickle.load(open(SP, "rb"))); S = S[S.pos == "WR"].copy()
S["cy"] = S.groupby(["name", "yr"]).season.rank(method="dense").astype(int); S["f"] = S.cy.map(lambda k: CLASS_F[min(k, 5) - 1])
S["cr"] = S.rec / S.tg.replace(0, np.nan); S["ypc"] = S.yds / S.rec.replace(0, np.nan)
ok = (S.tg >= MIN_TG) & S.cr.notna() & S.ypc.notna()
b, a = np.polyfit(S.loc[ok, "ypc"], S.loc[ok, "cr"], 1)
S["cax"] = S.cr - (a + b * S.ypc)
S["epa_t"] = S.tepa / S.tg.replace(0, np.nan); S["ypt"] = S.yds / S.ttg.replace(0, np.nan); S["expl_t"] = S.expl / S.tg.replace(0, np.nan)
car = S.groupby(["name", "yr"]).apply(lambda g: pd.Series({"rec": g.rec.sum(), "tg": g.tg.sum(), "yds": g.yds.sum()}), include_groups=False)
car["cr"] = car.rec / car.tg.replace(0, np.nan); car["cax_car"] = car.cr - (a + b * car.yds / car.rec.replace(0, np.nan))
Q = S[ok].sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])   # peak gate: best yard-share season, 30+ targets
peak = pd.DataFrame({k: Q[k] * Q.f for k in ["cax", "epa_t", "ypt", "expl_t"]})
peak = peak.join(car.cax_car)
z = lambda s: (s - s.mean()) / s.std()
peak["catch_comp"] = 0.67 * z(peak.cax) + 0.33 * z(peak.cax_car)
F = pd.read_pickle(f"{FD}/frame_WR.pkl"); F = F[(F.yr <= 2023) & F.b2s.notna()].reset_index(drop=True)
R = RUNGS["WR"]; Y = np.column_stack([(F.b2s >= r).astype(float) for r in R]); yrs = F.yr.values
X0 = inputs(F, "WR"); key = list(zip(F.name, F.yr))
for c in peak.columns: X0[c] = [peak[c].get(k, np.nan) for k in key]
say(f"WR, classes {yrs.min()}-{yrs.max()}, {len(F)} players; peak season found (6+ games, {MIN_TG}+ targets) for {X0.cax.notna().mean():.0%}; expected catch rate = {a:.3f} {b:+.4f} x yards per catch (2,341-season pool)")
# partial correlation with b2s after draft rank
from numpy.linalg import lstsq
def resid(v, x): m = ~np.isnan(v) & ~np.isnan(x); A = np.c_[np.ones(m.sum()), x[m]]; r = np.full(len(v), np.nan); r[m] = v[m] - A @ lstsq(A, v[m], rcond=None)[0]; return r
rb = resid(F.b2s.values.astype(float), X0.lr.values)
for c in ["catch_comp", "cax", "epa_t", "ypt", "expl_t"]:
    rc = resid(X0[c].values.astype(float), X0.lr.values); m = ~np.isnan(rc) & ~np.isnan(rb)
    say(f"  partial corr with best-two PPG after draft rank: {c:10} {np.corrcoef(rc[m], rb[m])[0, 1]:+.3f} (n {m.sum()})")
def score(X):
    P = np.zeros_like(Y)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c; Xa, Xb = prep(X[tr], X[te]); P[te] = fit_separate(Xa, Y[tr], Xb)
    return P
P0 = score(X0[["lr", "ed", "eb"]]); base = rps(P0, Y)
say(f"\nbase (log class rank, early declare, early breakout): RPS {base.mean():.4f}; Bonferroni k = {KB}")
VAR = {"+catch_comp": ["catch_comp"], "+catch_ax": ["cax"], "+epa_t": ["epa_t"], "+ypt": ["ypt"], "+expl_t": ["expl_t"], "+catch_comp x rank": ["catch_comp", "cc_x_lr"]}
X0["cc_x_lr"] = X0.catch_comp * (X0.lr - X0.lr.mean())
for nm, ex in VAR.items():
    P = score(X0[["lr", "ed", "eb"] + ex]); d = rps(P, Y) - base
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    al = 0.10 / KB; lo, hi = np.quantile(bs, [al / 2, 1 - al / 2]); won = int((by < 0).sum())
    rl = [ll(P[:, k], Y[:, k]).mean() - ll(P0[:, k], Y[:, k]).mean() for k in range(len(R))]
    hk, ek = R.index(14), R.index(18)
    from sklearn.metrics import roc_auc_score as AUC
    okk = hi < 0 and won > len(cl) / 2 and max(rl) <= 0.005
    say(f"  {nm:20} RPS {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(cl)}; worst rung log loss {max(rl):+.4f}; AUC 14+ {AUC(Y[:, hk], P0[:, hk]):.3f}->{AUC(Y[:, hk], P[:, hk]):.3f}, 18+ {AUC(Y[:, ek], P0[:, ek]):.3f}->{AUC(Y[:, ek], P[:, ek]):.3f} -> {'PASS' if okk else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
