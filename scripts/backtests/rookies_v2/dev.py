"""One question settled on the older classes only (1999-2010), before any 2011-2023 score at RB, TE or QB: is a rookie judged per healthy game or per game played? python3 dev.py  ->  dev.txt
Draft slot stands in for draft-day odds here (no college file before 2005), and the live tight end inputs can't be built (no targets from 2000 to 2008)."""
import os, warnings
import numpy as np, pandas as pd
import forms as F
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); L = []
def say(s=""): print(s, flush=True); L.append(s)


for pos, S in F.SPEC.items():
    R = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv")); W = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_weeks.csv")); R = R[R.yr.between(1999, 2010)].reset_index(drop=True); W = W[W.yr.between(1999, 2010)]; j = S["rungs"].index(S["head"]); y = (R.hit >= S["head"] - 1e-9).astype(int).values; X = np.log(R.pick.values.astype(float))[:, None]; prior = {}
    for c in sorted(R.yr.unique()):
        o = np.zeros(len(R))
        for k in sorted(R.yr.unique()): a = ((R.yr != c) & (R.yr != k)).values; q = (R.yr == k).values; o[q] = F.lgt(F.chance(X[a], y[a], .3)(X[q]))
        prior[c] = o
    R["prior"] = 0.0; say(f"\n{pos}, classes 1999-2010: {len(R)} drafted, {y.sum()} hits at {S['head']}+")
    for how in ("healthy", "played"):
        Z = S | dict(how=how); E = F.after(R, W, F.FINAL, Z); m = (E.gP >= 2).values; P = F.held(E, F.paths(Z), prior)["main"]; say(f"  the model, per {how:8s} game   2+ games ({m.sum()}): error {F.ll(y, P[:, j])[m].mean():.4f}  AUC {F.auc(y[m], P[m, j]):.3f}  ladder {F.rps(R.hit.values, P, S['rungs'])[m].mean():.4f} | everyone drafted: error {F.ll(y, P[:, j]).mean():.4f}")
    for n, c in (("draft slot + points a game", ["prior", "ppg"]), ("draft slot + points a game + Year 1", ["prior", "ppg", "y1"])): P = F.plain(E, S, c, "hit", prior); say(f"  {n:36s} error {F.ll(y, P[:, j])[m].mean():.4f}  AUC {F.auc(y[m], P[m, j]):.3f}  ladder {F.rps(R.hit.values, P, S['rungs'])[m].mean():.4f}")
open(os.path.join(HERE, "dev.txt"), "w").write("\n".join(L) + "\n")
