"""Lab 50, AFTER the run (Fable's pre-run points arrived once it had run; reported only, no verdict changes):
P50-1 the table baseline smoothed as Fable's lab did ((hits + base rate) / (n + 1)) against the raw cells used;
P50-3 QB against stronger baselines than the flat rate (one-input logistic on PPG; PPG + last season).
Usage: python3 l50_fable.py RAW_DIR"""
import sys
import numpy as np
SRC = open("l50.py").read()
ns = {"__name__": "l50_fable"}
exec(compile(SRC[:SRC.index("F1 = [")], "l50.py", "exec"), ns)
frame, held, change, ll, L, SEAS = ns["frame"], ns["held"], ns["change"], ns["ll"], ns["L"], ns["SEAS"]


def table_smooth(B, pos, walk=False):
    keys = [L.cell_key(pos, a, p) for a, p in zip(B.age, B.ppg)]
    p = np.full(len(B), np.nan)
    for s in (ns["WALK"] if walk else SEAS):
        te = (B.season == s).values; tr = (B.season < s).values if walk else (B.season != s).values
        T = B[tr].assign(key=[k for k, t in zip(keys, tr) if t]); base = T.y.mean()
        rate = {k: (g.y.sum(), len(g)) for k, g in T.groupby("key")}
        p[te] = [(rate.get(k, (0, 0))[0] + base) / (rate.get(k, (0, 0))[1] + 1) for k, t in zip(keys, te) if t]
    return p


F1 = ["ppg", "age", "prev", "noprev"]
for pos, ch in (("RB", {"A1": F1, "A2": F1 + ["recsh"], "A3": F1 + ["career"]}), ("TE", {"B1": F1, "B2": ["ppg_notd", "age", "prev_notd", "noprev"]})):
    B = frame(pos); y = B.y.values; pct = 100 - 5 / len(ch)
    raw, sm = held(B, "table", pos), table_smooth(B, pos)
    print(f"{pos}: table baseline log loss raw cells {np.mean(ll(raw, y)):.4f} | smoothed (Fable's) {np.mean(ll(sm, y)):.4f}; "
          f"cells at 0% or 100% in any fold: {int(((raw == 0) | (raw == 1)).sum())} rows")
    for name, spec in ch.items():
        a = change(B, sm, held(B, spec, pos), y)
        print(f"   {name} against the smoothed table: {a[0]:+.4f} (90% {np.percentile(a[1], 5):+.4f} to {np.percentile(a[1], 95):+.4f}; "
              f"{pct:.2f}th {np.percentile(a[1], pct):+.4f}), {a[2]} of {a[3]} seasons")
B = frame("QB"); y = B.y.values
c1 = held(B, F1, "QB")
for lab, base in (("PPG alone", ["ppg"]), ("PPG + last season (+ flag)", ["ppg", "prev", "noprev"])):
    bb, bw = held(B, base, "QB"), held(B, base, "QB", True)
    a, w = change(B, bb, c1, y), change(B, bw, held(B, F1, "QB", True), y)
    print(f"QB C1 (PPG, age, last season, flag) against {lab}: {np.mean(ll(bb, y)):.4f} -> {np.mean(ll(c1, y)):.4f} ({a[0]:+.4f}; "
          f"90% {np.percentile(a[1], 5):+.4f} to {np.percentile(a[1], 95):+.4f}), {a[2]} of {a[3]} seasons | walk-forward {w[0]:+.4f}, {w[2]} of {w[3]}")
