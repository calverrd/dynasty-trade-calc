"""Amendment 12 (PLAN.md): the class of 2023, which no error in this folder has been read on. python3 fresh23.py  ->  fresh23.txt"""
import json, os
import numpy as np, pandas as pd
import forms as F, grade as G
from nextup import against, future, pairs
HERE = G.HERE; NEW = os.path.join(HERE, "mean_run"); J = {w: json.load(open(os.path.join(w, "ahead.json"))) for w in (HERE, NEW)}; L = []; A = []; O = ([], [])
def say(s): print(s); L.append(s)
say("The class of 2023 on its Years 2 and 3 (best two of them averaged; QB the better one), odds by fits that never saw it: the averaged forms against the odds the page shows now. Error: log loss over the six marks, Game 1 to the season's end")
for pos, S in F.SPEC.items():
    C, B = (pd.read_csv(os.path.join(w, f"{pos.lower()}_ahead.csv")) for w in (NEW, HERE)); v = future(pos, C.merge(pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv"))[["yr", "pick", "y2", "y3"]], on=["yr", "pick"], how="left", validate="1:1"))[0]; q = (C.yr == 2023).values; assert q.any() and (C[["yr", "pick"]].values == B[["yr", "pick"]].values).all() and not np.isnan(v[q]).any(); Y = (v[q][:, None] >= np.array(S["rungs"]) - 1e-9) * 1; o = np.r_[S["rungs"][0], np.diff(S["rungs"])]
    P = {w: [X[[f"{'d' if k != 'e' and k < J[w]['start'][pos] else k}_{r}" for r in S["rungs"]]].values[q] / 100 for k in list(range(1, 16)) + ["e"]] for w, X in ((NEW, C), (HERE, B))}; e = {w: np.mean([F.ll(Y, p).mean(1) for p in P[w]], 0) for w in P}; d = e[NEW] - e[HERE]; A.append(d); z = [[pairs(p @ o, v[q], C.yr.values[q], np.ones(q.sum(), bool)) for p in P[w]] for w in (NEW, HERE)]; O[0].extend(z[0]); O[1].extend(z[1]); x = against(*z); h = S["rungs"].index(S["head"])
    say(f"  {pos}: {q.sum()} rookies, {int(Y[:, h].sum())} at {S['head']}+; error {e[HERE].mean():.4f} to {e[NEW].mean():.4f} ({d.mean():+.4f}), lower for {int((d < 0).sum())}; order {x['was']:.1%} to {x['now']:.1%}; at the end it said {P[HERE][-1][:, h].sum():.1f} at {S['head']}+, averaged {P[NEW][-1][:, h].sum():.1f}")
d = np.concatenate(A); x = against(*O); r = np.random.default_rng(12); b = d[r.integers(0, len(d), (20000, len(d)))].mean(1); say(f"All four: {len(d)} rookies, error {d.mean():+.4f} [90% {np.quantile(b, .05):+.4f}, {np.quantile(b, .95):+.4f}, redrawing rookies]; order {100 * (x['now'] - x['was']):+.2f} pairs in 100\nTHE RULE (Amendment 12): " + ("holds, the averaged forms go to the owner" if d.mean() < 0 else "FAILS, the averaged forms are dropped")); open(os.path.join(HERE, "fresh23.txt"), "w").write("\n".join(L) + "\n")
