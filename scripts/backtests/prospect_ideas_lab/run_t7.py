#!/usr/bin/env python3
"""Test 7 (PLAN.md, filed before the run): RB receiving and explosive-play inputs on top of today's live RB inputs
(log pick, best reception share, nf_d3). Helpers from run_tiers.py (exec'd up to its main loop).
usage: run_t7.py FRAME_DIR SEASONS_PKL OUT"""
import os, sys, pickle, numpy as np, pandas as pd
FD, SP, OUT = sys.argv[1:4]; MYOUT = OUT
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", FD, "/dev/null"]
exec(compile(open(os.path.join(HERE, "run_tiers.py")).read().split('\nfor pos in ["WR", "RB", "TE"]:')[0], "run_tiers.py", "exec"))
from sklearn.metrics import roc_auc_score as AUC
MIN_G, MIN_TG, KB = 6, 10, 5   # PLAN: 6+ games for a best season, 10+ targets for a season's EPA, Bonferroni k
F = pd.read_pickle(f"{FD}/frame_RB.pkl"); F = F[(F.yr <= 2023) & F.b2s.notna()].reset_index(drop=True)
R = RUNGS["RB"]; Y = np.column_stack([(F.b2s >= r).astype(float) for r in R]); yrs = F.yr.values; key = list(zip(F.name, F.yr))
S = pd.DataFrame(pickle.load(open(SP, "rb"))); S = S[S.pos == "RB"].copy()
S["ypg"] = S.yds / S.games.replace(0, np.nan); S["xpg"] = S.expl / S.games.replace(0, np.nan); S["epa"] = S.tepa / S.tg.replace(0, np.nan)
ok = S.tg >= MIN_TG; S.loc[ok, "z"] = S[ok].groupby("season").epa.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
g = S.groupby(["name", "yr"])
car_ypg = g.yds.sum() / g.games.sum().replace(0, np.nan)
best_ypg = S[S.games >= MIN_G].groupby(["name", "yr"]).ypg.max()
epa_z = S[ok].groupby(["name", "yr"]).apply(lambda G: np.average(G.z, weights=G.tg), include_groups=False)
xpg2 = S[S.games >= MIN_G].groupby(["name", "yr"]).xpg.apply(lambda v: v.nlargest(2).mean())
X0 = pd.DataFrame({"lp": F.log_pick, "rs": F.best_rec_share, "nf": F.nf_d3.astype(float)})
for nm, v in [("car_ypg", car_ypg), ("best_ypg", best_ypg), ("epa_z", epa_z), ("xpg2", xpg2)]: X0[nm] = [v.get(k, np.nan) for k in key]
zc = lambda c: (X0[c] - X0[c].mean()) / X0[c].std()
X0["rcomp"] = pd.concat([zc("car_ypg"), zc("epa_z"), zc("rs")], axis=1).mean(axis=1)
say(f"RB classes {yrs.min()}-{yrs.max()}, {len(F)} players; found: " + ", ".join(f"{c} {X0[c].notna().mean():.0%}" for c in ["car_ypg", "best_ypg", "epa_z", "xpg2"]))
def score(X):
    P = np.zeros_like(Y)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c; Xa, Xb = prep(X[tr], X[te]); P[te] = fit_separate(Xa, Y[tr], Xb)
    return P
B = ["lp", "rs", "nf"]; P0 = score(X0[B]); base = rps(P0, Y); k15 = R.index(16) if 15 not in R else R.index(15); hk = R.index(14)
say(f"base (log pick, best reception share, nf_d3): RPS {base.mean():.4f}; Bonferroni k = {KB}")
VAR = {"a) + career rec yards / game": B + ["car_ypg"], "b) + best-season rec yards / game": B + ["best_ypg"], "c) + EPA per target (z, career)": B + ["epa_z"],
       "d) + explosive plays / game (best 2)": B + ["xpg2"], "e) receiving composite for rec share": ["lp", "rcomp", "nf"]}
for nm, cols in VAR.items():
    P = score(X0[cols]); d = rps(P, Y) - base
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    al = 0.10 / KB; lo, hi = np.quantile(bs, [al / 2, 1 - al / 2]); won = int((by < 0).sum())
    rl = max(ll(P[:, j], Y[:, j]).mean() - ll(P0[:, j], Y[:, j]).mean() for j in range(len(R)))
    Xa, _ = prep(X0[cols], X0[cols]); coef = []
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=C, max_iter=2000).fit(Xa, Y[:, hk]); coef = ", ".join(f"{c} {b:+.2f}" for c, b in zip(cols, m.coef_[0]))
    okk = hi < 0 and won > len(cl) / 2 and rl <= 0.005
    say(f"  {nm:38} RPS {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(cl)}; worst rung {rl:+.4f}; AUC 14+ {AUC(Y[:, hk], P0[:, hk]):.3f}->{AUC(Y[:, hk], P[:, hk]):.3f} | 14+ coef {coef} -> {'PASS' if okk else 'no'}")
open(MYOUT, "w").write("\n".join(lines) + "\n")
