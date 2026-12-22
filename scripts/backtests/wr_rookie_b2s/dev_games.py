"""The same comparison part-way through a rookie year, older classes only (1999-2010). python3 dev_games.py  ->  dev_games.txt"""
import os, warnings
import numpy as np, pandas as pd
import forms as F
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); L = []; KS = [4, 6, 8, 10, 12, 14, 16]
def say(s=""): print(s, flush=True); L.append(s)


R = pd.read_csv(os.path.join(HERE, "rookies.csv")); W = pd.read_csv(os.path.join(HERE, "weeks.csv")); R = R[R.yr.between(1999, 2010)].reset_index(drop=True); W = W[W.yr.between(1999, 2010)]; R["prior"] = F.slot_prior(R); y = (R.b2s >= 14 - 1e-9).astype(int).values
A = {k: F.after(R, W, k) for k in range(4, 17)}; live = F.pooled(A, ["prior", "ppg", "A"]); tot = {}
NAMES = {"live shape (one fit, all weeks)": None, "logistic, slot + pulled points": F.logit(F.cols("prior", "talent")), "arithmetic, Year 1 carried on": F.in_season(), "arithmetic, Year 1 not carried on": F.in_season(carry=False)}
for k in KS:
    m = (A[k].gP >= 2).values; say(f"after game {k}: {m.sum()} receivers with 2+ games, {y[m].sum()} hits")
    for n, f in NAMES.items():
        P = live[k] if f is None else F.held_out(A[k], f); e = (F.ll(y, P[:, 2])[m].mean(), F.auc(y[m], P[m][:, 2]), F.rps(R.b2s.values, P)[m].mean()); tot.setdefault(n, []).append(e); say(f"    {n:34s} error at 14+ {e[0]:.4f}  AUC {e[1]:.3f}  ladder {e[2]:.4f}")
say("\naverage over these games")
for n, v in tot.items(): v = np.mean(v, 0); say(f"    {n:34s} error at 14+ {v[0]:.4f}  AUC {v[1]:.3f}  ladder {v[2]:.4f}")
# season end, class by class, against the live shape
P, Q = F.held_out(A[16], F.in_season()), live[16]; m = (A[16].gP >= 2).values; d = (F.ll(y, P[:, 2]) - F.ll(y, Q[:, 2])); lo, hi = F.boot(d[m], R.yr.values[m]); c = pd.Series(d[m]).groupby(R.yr.values[m]).mean()
say(f"\nseason end, arithmetic minus live shape: {d[m].mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes")
open(os.path.join(HERE, "dev_games.txt"), "w").write("\n".join(L) + "\n")
