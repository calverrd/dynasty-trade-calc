"""A check on the K2 verdict (no decision filed on it): the live kicker formula's weights were fit on 2016-2025, so on those seasons it had seen the answers. Here both sides are fit on earlier seasons
only: K2 against the live formula's own inputs (implied total, dome, own pace) refit the same way, and K2's pieces one at a time."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forms
from forms import *
T = pd.read_pickle(f"{LAB}/kd/table.pkl"); T = T[T.week <= np.where(T.season == 2026, 15, 18)].copy(); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t))); FULL = list(K2); yrs = range(2004, 2027)
P = {}
for lab, F in (("K2", FULL), ("live inputs", ["dimp", "dome", "own_k"]), ("+ spread", ["dimp", "dome", "own_k", "spread"]), ("+ cold", ["dimp", "dome", "own_k", "cold"])):
    forms.K2[:] = F; T[lab] = walk(T, "k", yrs)
say("# K2 against the live kicker formula's inputs, both refit on earlier seasons only; ranges 95%")
for lab, a, b in (("2004-2025", 2004, 2025), ("2004-2015", 2004, 2015), ("2016-2025", 2016, 2025), ("2018-2025", 2018, 2025), ("2026", 2026, 2026)):
    t = T[T.season.between(a, b) & T.k.notna() & T["K2"].notna()]
    for c in ("K2", "+ spread", "+ cold"): say(line(f"{c} vs live inputs, {lab}", compare(t, c, "live inputs", "k")).split("\n")[0])
    say(line(f"live weights vs refit, {lab}", compare(t, "live_k", "live inputs", "k")).split("\n")[0])
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fair.txt"), "w").write("\n".join(L) + "\n")
