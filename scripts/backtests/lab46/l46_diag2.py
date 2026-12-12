"""Lab 46 diagnostic, run AFTER the results: where the spline's (C3) error change against the shipped projection (S0)
comes from, by draft-slot band. Usage: python3 l46_diag2.py"""
import numpy as np
import l46

for pos in ("RB", "TE", "WR"):
    S = l46.frame(pos); l46.frame_cache[pos] = S
    y = S.b2s.values
    s0, c3 = l46.held(S, pos, "S0"), l46.held(S, pos, "C3")
    slot = (S.rk.astype(float) if pos == "WR" else S.pk.astype(float)).values
    bands = ((1, 3), (4, 8), (9, 16), (17, 40), (41, 99)) if pos == "WR" else ((1, 15), (16, 40), (41, 80), (81, 150), (151, 300))
    tot = np.sum((c3 - y) ** 2 - (s0 - y) ** 2)
    out = []
    for lo, hi in bands:
        k = (slot >= lo) & (slot <= hi)
        dd = np.sum((c3[k] - y[k]) ** 2 - (s0[k] - y[k]) ** 2)
        out.append(f"{lo}-{hi}: n {k.sum()}, {dd:+.0f} ({dd / tot:.0%} of the total)")
    print(f"{pos} ({'slot among WRs' if pos == 'WR' else 'overall pick'}), summed squared-error change C3 - S0 = {tot:+.0f}: " + "; ".join(out))
    if pos != "WR":
        k = slot <= 15
        print("   top-15 picks, B2S actual | S0 | C3: " + "; ".join(f"{r.n} {int(r.yr)} #{int(r.pk)}: {a:.1f} | {b:.1f} | {c:.1f}" for r, a, b, c in zip(S[k].itertuples(), y[k], s0[k], c3[k])))
