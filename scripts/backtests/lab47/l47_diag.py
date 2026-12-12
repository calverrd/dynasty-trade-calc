"""Lab 47 diagnostic, AFTER the results: where the two-stage fit's 14+ held-out loss sits (per class and by era)."""
import numpy as np
import l47 as L
s14, _ = L.held(L.SHIP, "direct")
for name, spec in (("B1", L.SHIP), ("B2", ["log_rank", "early_declare", "v3"])):
    n14, _ = L.held(spec, "two")
    d = L.ll(n14, L.UP) - L.ll(s14, L.UP)
    per = {int(c): d[L.yrs == c].mean() for c in sorted(set(L.yrs))}
    era = {e: d[(L.yrs >= a) & (L.yrs <= b)].mean() for e, (a, b) in {"2011-15": (2011, 2015), "2016-19": (2016, 2019), "2020-24": (2020, 2024)}.items()}
    print(f"{name} 14+ held out, change by class: " + ", ".join(f"{c} {v:+.4f}" for c, v in per.items()))
    print(f"   by era: " + ", ".join(f"{e} {v:+.4f}" for e, v in era.items()))
