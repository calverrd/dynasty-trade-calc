"""Lab 46 diagnostics, run AFTER the results (not part of any pass rule): why the larger models lost, and where the
draft-capital spline (C3) departs from the straight log line. Usage: python3 l46_diag.py"""
import numpy as np
import l46
from sklearn.linear_model import Ridge

for pos in ("WR", "RB", "TE"):
    S = l46.frame(pos); l46.frame_cache[pos] = S
    y, yrs = S.b2s.values, S.yr.values.astype(int)
    allc = l46.FEATS[pos]["cap"] + l46.FEATS[pos]["prod"] + l46.FEATS[pos]["other"]
    every = np.ones(len(S), bool)
    # C1: alpha the inner leave-one-class-out picks on all classes, and its in-sample vs held-out error
    X, nm = l46.design(S, pos, allc, every); X = l46.with_flags(X, nm, pos)
    errs = {}
    for a in (0.3, 1, 3, 10, 30, 100, 300, 1000):
        e = 0.0
        for c in sorted(set(yrs)):
            e += ((np.maximum(l46.ridge_fit_pred(X, y, yrs != c, yrs == c, a), 0) - y[yrs == c]) ** 2).sum()
        errs[a] = e / len(S)
    print(f"\n{pos}: C1 ({X.shape[1]} columns) held-out MSE by alpha: " + ", ".join(f"{a}: {v:.2f}" for a, v in errs.items())
          + f"  (S0 {np.mean((l46.held(S, pos, 'S0') - y) ** 2):.2f}; alphas 300 and 1000 were NOT in the plan's grid, shown only to see the trend)")
    # C2: in-sample vs held-out
    p_in = np.maximum(l46.model_pred(S, pos, "C2", every, every), 0)
    print(f"{pos}: C2 trees in-sample MSE {np.mean((p_in - y) ** 2):.2f} vs held-out {np.mean((l46.held(S, pos, 'C2') - y) ** 2):.2f}")
    # C3 vs S0 fitted on all classes, by draft slot, other inputs at their medians
    a = l46.ANCHOR[pos]
    picks = [3, 10, 20, 32, 50, 75, 100, 150, 200] if pos != "WR" else None
    T = S.copy()
    for c in l46.SHIP[pos][1:]:
        T[c] = np.nanmedian(S[c].astype(float))
    if pos == "WR":   # WR uses the slot among WRs (rank); show ranks 1..30
        grid = [1, 2, 4, 6, 9, 13, 18, 24, 30]; vals = np.log(np.array(grid) + 2.0); lab = "WR slot"
    else:
        grid = picks; vals = np.log(np.array(grid, float)); lab = "pick"
    G = T.iloc[:len(grid)].copy(); G[a] = vals
    import pandas as pd
    SS = pd.concat([S, G], ignore_index=True); SS["b2s"] = np.r_[y, np.zeros(len(G))]
    tr = np.r_[every, np.zeros(len(G), bool)]; te = ~tr
    l46.frame_cache[pos] = SS
    s0 = l46.model_pred(SS, pos, "S0", tr, te); c3 = l46.model_pred(SS, pos, "C3", tr, te)
    l46.frame_cache[pos] = S
    # actual mean B2S near each slot (+-30% band) for context
    slot = (S.rk.astype(float) if pos == "WR" else S.ep.astype(float)).values
    act = [np.mean(y[(slot >= g * 0.7) & (slot <= g * 1.3)]) if ((slot >= g * 0.7) & (slot <= g * 1.3)).sum() >= 5 else np.nan for g in grid]
    print(f"{pos}: projected B2S by {lab}, other inputs at median - straight log | spline | actual mean near that {lab}:")
    print("   " + "; ".join(f"{g}: {u:.1f} | {v:.1f} | {w:.1f}" for g, u, v, w in zip(grid, s0, c3, act)))
