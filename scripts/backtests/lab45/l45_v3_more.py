"""Lab 45, follow-ups on V3 asked by the owner AFTER seeing its result (exploratory, not a test):
(1) V3 against the single-test 90% bar F2 was written with; (2) "would it have passed in prior seasons": the same
test run as of each past year with only the classes settled then; (3) what V3 would change for current WRs."""
import json, os
import numpy as np, pandas as pd
import l45_run as L

w, yrs = L.w, L.yrs
V3 = L.VARS["V3"][1]


def bar(mask_cls, walk_from=2016, q=(5, 95)):
    """LOCO on the classes in mask_cls only; walk-forward from walk_from inside them."""
    keep = np.isin(yrs, mask_cls)
    sub = {"b": {}, "n": {}}
    out = {}
    W = L.w; Y = L.yrs
    # restrict by temporarily swapping the module's frame
    L.w, L.yrs = W[keep].reset_index(drop=True), Y[keep]
    try:
        b14, b12 = L.held(); n14, n12 = L.held(V3, base=("log_rank", "early_declare"))
        wf = [c for c in mask_cls if c >= walk_from]
        res = {}
        for lab, b, n, yc in (("14+", b14, n14, "up"), ("12+", b12, n12, "safe")):
            res[lab] = L.cmp(b, n, yc, *q)
        if len(wf) >= 2:
            wb14, _ = L.held(walk_from=walk_from); wn14, _ = L.held(V3, base=("log_rank", "early_declare"), walk_from=walk_from)
            res["wf14"] = L.cmp(wb14, wn14, "up", *q)
        return res
    finally:
        L.w, L.yrs = W, Y


print("(1) V3 against F2's single-test rule (90% range), all settled classes 2011-2024:")
r = bar(list(range(2011, 2025)))
d, lo, hi, bt, nc, b0 = r["14+"]
print(f"    14+ held out {d:+.4f} (90% {lo:+.4f} to {hi:+.4f}), {bt} of {nc}; 12+ {r['12+'][0]:+.4f}; walk-forward 14+ {r['wf14'][0]:+.4f} (90% {r['wf14'][1]:+.4f} to {r['wf14'][2]:+.4f})")
print(f"    F2's rule (14+ range clears zero, walk-forward better, 12+ not worse): {'PASS' if hi < 0 and r['wf14'][0] < 0 and r['12+'][0] <= 0 else 'not shown better'}")

print("\n(2) As of each past draft (only classes settled then; 'settled' = 2+ NFL seasons, so as of the 2019 draft the")
print("    newest settled class is 2017). 90% and 97.5% ranges; walk-forward from 2016 where 2+ classes exist:")
for last in range(2016, 2025):
    cl = list(range(2011, last + 1))
    r90 = bar(cl, q=(5, 95)); r975 = bar(cl, q=(1.25, 98.75))
    d, lo, hi, bt, nc, _ = r90["14+"]; hi975 = r975["14+"][2]
    wf = r90.get("wf14")
    ok90 = hi < 0 and (wf is None or wf[0] < 0) and r90["12+"][0] <= 0
    ok975 = hi975 < 0 and (wf is None or wf[0] < 0) and r90["12+"][0] <= 0
    print(f"    classes 2011-{last} ({len(cl)}): 14+ {d:+.4f} (90% {lo:+.4f} to {hi:+.4f}; 97.5% upper {hi975:+.4f}), {bt} of {nc}; "
          f"12+ {r90['12+'][0]:+.4f}; walk-forward {'n/a' if wf is None else f'{wf[0]:+.4f}'} -> single bar {'PASS' if ok90 else 'no'}, four-test bar {'PASS' if ok975 else 'no'}")

print("\n(3) Per class, held out (2011-2024): V3 minus shipped log loss at 14+ (negative = V3 better):")
b14, _ = L.held(); n14, _ = L.held(V3, base=("log_rank", "early_declare"))
y = w.up.astype(float).values
for c in sorted(set(yrs)):
    k = yrs == c
    print(f"    {c}: {np.mean(L.ll(n14[k], y[k]) - L.ll(b14[k], y[k])):+.4f}  ({int(k.sum())} WRs, {int(y[k].sum())} hits)")
