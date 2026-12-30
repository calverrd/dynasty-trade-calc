"""Choosing the form on the older classes only (1999-2010), before any 2011-2023 result was scored. python3 dev.py  ->  dev.txt

These classes have no college file before 2005 and no targets from 2000 to 2008, so everything here runs on draft slot and rookie-year points. Each class is graded by a fit that never saw it.
"""
import os, sys, warnings
import numpy as np, pandas as pd
import forms as F
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); L = []
def say(s=""): print(s, flush=True); L.append(s)


D = pd.read_csv(os.path.join(HERE, "rookies.csv")); D = D[D.yr.between(1999, 2010)].reset_index(drop=True); D["prior"] = F.slot_prior(D); D["smooth"] = D.pts - 6 * D.tds + 6 * (.5 * D.tds + .5 * D.yards * D.tds.sum() / D.yards.sum()); y = (D.b2s >= 14 - 1e-9).astype(int).values
say(f"classes 1999-2010: {len(D)} drafted receivers, {y.sum()} with B2S 14+, {int((D.b2s >= 12).sum())} at 12+; {int((D.gP >= 2).sum())} played 2+ games as rookies ({int(y[(D.gP >= 2).values].sum())} of the hits)")
k, sw, sb = F.shrink(D); say(f"points per game: spread game to game {sw:.1f}, spread between rookies past the draft slot {sb:.1f}, so a rookie year is worth its own number after about {k:.1f} games")


def show(name, P):
    q = np.clip(P[:, F.RUNGS.index(14)], 1e-3, 1 - 1e-3); m = (D.gP >= 2).values
    say(f"  {name:58s} all: error at 14+ {F.ll(y, q).mean():.4f}  AUC {F.auc(y, q):.3f}  ladder {F.rps(D.b2s.values, P).mean():.4f} | 2+ games: {F.ll(y, q)[m].mean():.4f}  {F.auc(y[m], q[m]):.3f}  {F.rps(D.b2s.values, P)[m].mean():.4f}")


say("\nError at 14+ is log loss; the ladder is the ranked probability score over 10, 12, 14, 16, 18, 20 (lower is better for both)")
for name, f in F.FORMS.items(): show(name, F.held_out(D, f))
open(os.path.join(HERE, "dev.txt"), "w").write("\n".join(L) + "\n")
