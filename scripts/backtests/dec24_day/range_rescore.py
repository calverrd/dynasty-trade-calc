#!/usr/bin/env python3
"""Fable's D24-05 and D24-06 on part Y's three sets of ends (PLAN.md, part AA). usage: RAW_DIR LAB_DIR REPO python3 range_rescore.py
Ends and results rounded to a tenth, as the page shows them; a low end is right when at most 23% of weeks fall below it and at least 17% at or below it (the high end mirrored)."""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "range_fix.py")).read(); exec(compile(src[:src.index("R = pd.concat(done); tail =")], "range_fix.py", "exec"))
R = pd.concat(done); A = R[R.season.between(2023, 2025)].copy(); V = R[R.season == 2026].copy(); r1 = lambda v: np.round(np.asarray(v, float) + 1e-9, 1)
BANDS = [("under 5", 0, 5), ("5 to 8", 5, 8), ("8 and up", 8, 99)]
def share(x, n): y, lo, hi = r1(x.ppr), r1(x[n + "_lo"]), r1(x[n + "_hi"]); return (y < lo).mean(), (y <= lo).mean(), (y > hi).mean(), (y >= hi).mean()
okl = lambda s: s[0] <= .23 and s[1] >= .17; okh = lambda s: s[2] <= .23 and s[3] >= .17
def line(lab, x):
    print(f"{lab:<12}{len(x):>6}" + "".join(f" | {n:<4} low {s[0]:5.1%} to {s[1]:5.1%} {'ok ' if okl(s) else 'OUT'} high {s[2]:5.1%} to {s[3]:5.1%} {'ok ' if okh(s) else 'OUT'}" for n in ("live", "B", "C") for s in [share(x, n)]))
print("\n1. The mechanism. 2023-2025, games he was on the field for")
for n in ("live", "B", "C"):
    for p in PO[1:]:
        x = A[(A.position == p)]; f = x[n + "_lo"].values; z = x.ppr.values == 0; b = x.ppr.values < f
        print(f"  {n:<4} {p}: low end exactly 0 {np.mean(f == 0):4.0%}, above 0 but under 0.05 (shown as 0.0) {np.mean((f > 0) & (f < .05)):4.0%} | weeks below it, as part Y counted {b.mean():.1%}; of those, 0-point weeks against a low end shown as 0.0: {np.mean(b & z & (f < .05)):.1%}")
print("  factors for the low end, every year:", {S: {p: round(a, 3) for p, (a, b) in cal(R[R.season < S]).items()} for S in (2023, 2024, 2025, 2026)})
Q = A.copy(); one = {p: (1., 1.) for p in PO}; P1 = move(Q[["B_lo", "B_mid", "B_hi"]].values, Q.now.values, Q.position.values, one); print("  B with a factor of exactly 1 (only the quarter-point minimum distance at work), low end, weeks below:", {p: f"{(Q.ppr.values < P1[:, 0])[(Q.position == p).values].mean():.1%}" for p in PO})
for t, D in (("2. 2023-2025", A), ("3. 2026 Weeks 1-15", V)):
    print(f"\n{t}, rounded, ties counted: weeks below the low end to weeks at or below it; above the high end to at or above it")
    for p in PO: line(p, D[D.position == p])
    for lab, a, b in BANDS:
        print(f" shown {lab}")
        for p in PO:
            x = D[(D.position == p) & (D.now >= a) & (D.now < b)]
            if len(x) >= 100: line("  " + p, x)
print("\n4. A blank (0 points in a week he was on the field), by shown points, 2022-2025"); Z = R[R.season <= 2025]
for lab, a, b in BANDS: print(f"  shown {lab}: " + "  ".join(f"{p} {np.mean(x.ppr.values == 0):.0%} of {len(x)}" for p in PO for x in [Z[(Z.position == p) & (Z.now >= a) & (Z.now < b)]] if len(x) >= 100))
