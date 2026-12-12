"""Owner's question (Dec 11): does breakout age matter? Raw 14+ hit rates by breakout age, the same inside each
draft band, and the shipped model with vs without its breakout flag, each class held out, by era. Descriptive."""
import numpy as np, pandas as pd
import l45_run as L
w = L.w.copy(); ba = w.breakout_age.astype(float)
w["g"] = np.select([ba <= 19.5, ba <= 20.0, ba <= 21.0, ba < 23.9, ba >= 23.9], ["19.5 or younger", "19.5-20.0", "20.0-21.0", "21.0+", "none found"], "no data")
w["band"] = np.select([w.pick <= 32, w.pick <= 64, w.pick <= 105], ["Round 1", "Round 2", "Round 3"], "Day 3")
print("Raw 14+ hit rate by breakout age (449 settled drafted WRs, no model):")
for g in ["19.5 or younger", "19.5-20.0", "20.0-21.0", "21.0+", "none found", "no data"]:
    m = w.g == g; print(f"  {g:>16}: {int(m.sum()):3d} WRs, 14+ {w.up[m].mean():4.0%}, median pick {w.pick[m].median():.0f}")
print("\nInside each draft band, 14+ hit rate: breakout at 20.0 or younger / later / none found or no data:")
for b in ["Round 1", "Round 2", "Round 3", "Day 3"]:
    m = w.band == b; e = m & (ba <= 20.0); l = m & (ba > 20.0) & (ba < 23.9); nf = m & ((ba >= 23.9) | ba.isna())
    print(f"  {b:>8}: early {w.up[e].mean():4.0%} (n {int(e.sum())})  later {w.up[l].mean():4.0%} (n {int(l.sum())})  none / no data {w.up[nf].mean():4.0%} (n {int(nf.sum())})")
b14, _ = L.held(); n14, _ = L.held(base=("log_rank", "early_declare"))
d = L.cmp(n14, b14, "up", 5, 95)
print(f"\nShipped WITH its breakout flag vs WITHOUT any breakout input, each class held out, 14+: {d[0]:+.4f} (90% {d[1]:+.4f} to {d[2]:+.4f}), better in {d[3]} of {d[4]}")
y = w.up.astype(float).values
for lo, hi in ((2011, 2015), (2016, 2019), (2020, 2024)):
    k = (L.yrs >= lo) & (L.yrs <= hi)
    print(f"  classes {lo}-{hi}: with minus without {np.mean(L.ll(b14[k], y[k]) - L.ll(n14[k], y[k])):+.4f}")
