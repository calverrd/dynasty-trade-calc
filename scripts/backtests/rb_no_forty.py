#!/usr/bin/env python3
"""RB prospect model, the no-forty input (Dec 9 2026): the backtests behind shipping it as a Day 3 flag.

Uses the RB model's own fitting code (scripts/predraft/rbte_model.py: ridge on log(1 + best two-year PPG), calibrated
to P(15+) and P(12+) on held-out scores) on the repo's data only (data/predraft_dataset.csv, data/rb-rs.csv), drafted
RBs from settled classes. Compares, each class held out in turn:
  base        log(pick) + reception share (the model before Dec 9)
  linear      + no_forty (1 = no Combine forty on file)
  Day 3       + nf_d3 = no_forty for picks after 105 only (what shipped)
Then, for the Day 3 version: a walk-forward test (each class predicted from earlier classes only), within-class AUC,
calibration of the flagged group, the cutoff (64 / 105 / 140 / 176), and a permutation test (the flag moved to random
Day 3 RBs of the same class, same count, 200 times: how often does a random flag do as well?).
Fable's lab also checked the linear flag on 2006-2010 classes the fit never saw (needs a PD_FIRST=2006 dataset build;
not run here): 15+ 0.867 -> 0.878.
Usage: python3 scripts/backtests/rb_no_forty.py [repo root]
"""
import os, sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, log_loss

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import rbte_model as M   # noqa: E402

ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
w = ds[(ds.pos == "RB") & ds.pick.notna() & ds.up.notna()].copy().reset_index(drop=True)
rsh = pd.read_csv(os.path.join(ROOT, "data", "rb-rs.csv"))
w["rs"] = (w.name.map(M.norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(rsh.name.map(M.norm) + "|" + rsh.yr.astype(str), rsh.rs)))
w["log_pick"] = np.log(w.pick.astype(float)); w["d3"] = (w.pick > M.D3_FROM).astype(float); w["nf_d3"] = w.no_forty * w.d3
yrs = w.yr.values.astype(int)
b2 = np.where(w.b2s.notna(), np.log1p(w.b2s.fillna(0).values), np.nan)
ys = [w.up.astype(float).values, w.safe.astype(float).values]


def run(cols, mode="loco"):
    X = w[cols].astype(float).values; ph = np.full(len(w), np.nan); p2 = np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        te = yrs == yr; tr = (yrs != yr) if mode == "loco" else (yrs < yr)
        if mode == "fwd" and len(set(yrs[tr])) < 4:
            continue
        (a, b), _, _, _ = M.calibrated(X, b2, yrs, ys, tr, te); ph[te], p2[te] = a, b
    return ph, p2


def score(p):
    k = ~np.isnan(p[0])
    return (roc_auc_score(ys[0][k], p[0][k]), roc_auc_score(ys[1][k], p[1][k]),
            log_loss(ys[0][k], np.clip(p[0][k] / 100, 1e-4, 1 - 1e-4)), log_loss(ys[1][k], np.clip(p[1][k] / 100, 1e-4, 1 - 1e-4)))


base, lin, d3 = run(["log_pick", "rs"]), run(["log_pick", "rs", "no_forty"]), run(["log_pick", "rs", "nf_d3"])
print(f"{len(w)} drafted RBs, classes {yrs.min()}-{yrs.max()}; {int(w.no_forty.sum())} with no Combine forty, {int(w.nf_d3.sum())} of them Day 3 "
      f"(15+ hits among those: {int(w.up[w.nf_d3 == 1].sum())}; 12+: {int(w.safe[w.nf_d3 == 1].sum())})")
for nm, p in (("base", base), ("linear flag", lin), ("Day 3 flag", d3)):
    s = score(p); print(f"  {nm:12s} 15+ AUC {s[0]:.3f}  12+ AUC {s[1]:.3f}  log loss {s[2]:.4f} / {s[3]:.4f}")
early = (w.no_forty.values == 1) & (w.pick.values <= M.D3_FROM)
print("  early picks with no forty (" + ", ".join(w.name[early]) + "): 15+ odds base / linear / Day 3 = "
      + "; ".join(f"{b:.0f}/{l:.0f}/{d:.0f}" for b, l, d in zip(base[0][early], lin[0][early], d3[0][early])))
fb, fd = run(["log_pick", "rs"], "fwd"), run(["log_pick", "rs", "nf_d3"], "fwd"); k = ~np.isnan(fb[0])
print(f"Walk-forward (each class from earlier classes only; {yrs[k].min()}-{yrs[k].max()}, {k.sum()} RBs): 15+ {score(fb)[0]:.3f} -> {score(fd)[0]:.3f}, "
      f"12+ {score(fb)[1]:.3f} -> {score(fd)[1]:.3f}; log loss {score(fb)[2]:.4f} -> {score(fd)[2]:.4f}, {score(fb)[3]:.4f} -> {score(fd)[3]:.4f}")
pairs = []
for yr in sorted(set(yrs)):
    m = yrs == yr
    for i in (0, 1):
        if ys[i][m].min() != ys[i][m].max():
            pairs.append(roc_auc_score(ys[i][m], d3[i][m]) - roc_auc_score(ys[i][m], base[i][m]))
print(f"Within class (class x target): better {sum(x > 1e-9 for x in pairs)}, worse {sum(x < -1e-9 for x in pairs)}, same {sum(abs(x) <= 1e-9 for x in pairs)}")
f = w.nf_d3.values == 1; g = (w.d3.values == 1) & ~f
for lab, m in (("Day 3, no forty", f), ("Day 3, ran", g)):
    print(f"Calibration, {lab} ({m.sum()}): 15+ said {base[0][m].mean():.1f}% -> {d3[0][m].mean():.1f}%, got {100 * ys[0][m].mean():.1f}% | "
          f"12+ said {base[1][m].mean():.1f}% -> {d3[1][m].mean():.1f}%, got {100 * ys[1][m].mean():.1f}%")
for cut in (64, 105, 140, 176):
    w["nf_c"] = w.no_forty * (w.pick > cut); s = score(run(["log_pick", "rs", "nf_c"]))
    print(f"Cutoff pick > {cut}: 15+ {s[0]:.3f}, 12+ {s[1]:.3f}, log loss {s[2]:.4f} / {s[3]:.4f}")
B, D = score(base), score(d3); obs = [D[i] - B[i] for i in range(4)]
rng = np.random.default_rng(11); G = []
d3ix = {yr: np.where((yrs == yr) & (w.d3.values == 1))[0] for yr in sorted(set(yrs))}
for _ in range(200):
    perm = np.zeros(len(w))
    for yr, ix in d3ix.items():
        n = int(w.nf_d3.values[ix].sum())
        if n:
            perm[rng.choice(ix, n, replace=False)] = 1
    w["nf_p"] = perm; s = score(run(["log_pick", "rs", "nf_p"])); G.append([s[i] - B[i] for i in range(4)])
G = np.array(G)
print(f"Permutation, 200 random Day 3 flags: 15+ AUC gain observed {obs[0]:+.3f} vs random 95th pct {np.percentile(G[:, 0], 95):+.3f} "
      f"(as good {np.mean(G[:, 0] >= obs[0]):.1%}); 12+ {obs[1]:+.3f} vs {np.percentile(G[:, 1], 95):+.3f} ({np.mean(G[:, 1] >= obs[1]):.1%}); "
      f"log loss 15+ {obs[2]:+.4f} vs best random {G[:, 2].min():+.4f}")
