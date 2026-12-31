#!/usr/bin/env python3
"""Written after the result (Dec 28 2026). Reports only, classes 2011-2023. Same environment as lab.py; python3 after.py -> out/after.txt
  1. is Years 2-4 really a different answer from Years 2-3, and do the two lines differ?  2. what the TE pass rests on  3. where each position's gain comes from: the question asked, the points target or the draft slot"""
import importlib.util, os, sys; sys.argv = ["lab.py", ""]; import numpy as np, pandas as pd
_s = importlib.util.spec_from_file_location("v5lab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.py")); O = importlib.util.module_from_spec(_s); sys.modules["v5lab"] = O; _s.loader.exec_module(O)      # rookies_v4 has a lab.py too
M, F, say = O.M, O.F, O.say; O.UU = UU = None
if __name__ == "__main__":
    M.D0 = M.Z.load(); O.UU = UU = dict(zip(O.POS, M.go(O.setup, O.POS))); d = pd.read_csv(os.path.join(O.HERE, "out", "order.csv")); say("# 1. Years 2-4 against Years 2-3")
    for p in O.POS:
        U = UU[p]; u = U["use"] & (U["yr"] <= 2022); a, b = U["fut"][u], U["f23"][u]; g = d[d.pos == p]; k = [(c, (h.line23.rank().values != h.line24.rank().values).mean()) for c, h in g.groupby("yr")]; say(f"  {p}: the answer differs for {np.mean(np.abs(a - b) > 1e-6):.0%} of {u.sum()} rookies, by {np.abs(a - b).mean():.1f} a game on average, tie {np.corrcoef(a, b)[0, 1]:.2f}; the two lines tie {np.corrcoef(g.line23, g.line24)[0, 1]:.4f}, and place {np.mean([x for _, x in k]):.0%} of rookies differently within a class")
    say("\n# 2. The TE pass"); g = d[d.pos == "TE"].reset_index(drop=True); R = []
    new, old, fut, yr = (g[c].values for c in ("new", "today", "future", "yr")); on = np.ones(len(g), bool); a, b = (O.pairs(v, fut, yr, on) for v in (new, old)); say("  by class, pairs right today -> new (points at stake): " + "; ".join(f"{c} {b[c][0] / b[c][1]:.0%} -> {a[c][0] / a[c][1]:.0%} ({b[c][1]:.0f})" for c in a)); full = O.share(a) - O.share(b)
    for i in range(len(g)): on = np.arange(len(g)) != i; R.append(full - (O.share(O.pairs(new, fut, yr, on)) - O.share(O.pairs(old, fut, yr, on))))
    i = np.argsort(R)[::-1]; say(f"  gain {full:+.1%}; it leans most on " + ", ".join(f"{g['name'][k]} {g.yr[k]} ({R[k]:+.1%})" for k in i[:4]) + "; and is held back most by " + ", ".join(f"{g['name'][k]} {g.yr[k]} ({R[k]:+.1%})" for k in i[-3:])); on = ~np.isin(np.arange(len(g)), i[:3]); say(f"  without the three it leans on most {O.share(O.pairs(new, fut, yr, on)) - O.share(O.pairs(old, fut, yr, on)):+.1%}"); on = on & ~np.isin(np.arange(len(g)), i[-3:]); say(f"  without those and the three that hold it back most {O.share(O.pairs(new, fut, yr, on)) - O.share(O.pairs(old, fut, yr, on)):+.1%}")
    say("\n# 3. Where the gain comes from: pairs right against today, each class held out (range 90%, classes redrawn)")
    for p in O.POS:
        U = UU[p]; yr, u = U["yr"], U["use"]; j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); T = U["T"][:, j]; slot = -np.log(U["a"].pick.values.astype(float)); W = {"draft-day odds and points": (0, 1), "with draft slot": (0, 1, 2), "points and draft slot": (1, 2), "draft-day odds alone": (0,), "draft slot alone": (2,), "points alone": (1,)}; o = []
        for n, cols in W.items():
            s = np.full(len(yr), np.nan)
            for c in O.CL: B = np.column_stack([U["base"][c], slot])[:, list(cols)]; m = (yr != c) & u; s[yr == c] = F.line(B[m], U["f23"][m])(B)[yr == c]
            z = O.compare(p, s, T, al=.05); o.append(f"{n} {z['d']:+.1%} [{z['lo']:+.1%}, {z['hi']:+.1%}] {z['up']}")
        say(f"  {p}: " + "; ".join(o))
    open(os.path.join(O.HERE, "out", "after.txt"), "w").write("\n".join(O.L) + "\n")
