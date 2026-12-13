# KTC value adjustment against KeepTradeCut's own calculator (Dec 13 2026)

**Question:** does the calculator's `KTC_ADJ` (NUMBERS.md N78, fitted Nov 23 on three trades) still match
KeepTradeCut's live calculator? Two trades read that morning were 22–31 points off.

**Readings** (`ref_dec13.json`):
- **Where:** 20 trades read from keeptradecut.com/trade-calculator on Dec 13, about 1:55–2:05pm CT.
- **Settings:** superflex, crowdsourced values, 5% variance, future-pick adjustment 0%.
- **The 18 new trades:** 18 players spread from 9,999 down to 597, no tight ends, in every shape: 1-for-1 at six value
  levels, 2-for-1, 3-for-1, 2-for-2, 3-for-2, and small add-ons.
- **Plus:** the morning's two trades, read again.
- **What was recorded:** KTC's "add a player worth X" (and to which side), plus its Value Adjustment where it shows one.

**Method** (`fit.mjs`):
- **Code:** index.html's own `KTC_ADJ`, `ktcRaw` and `evalValues`, read verbatim, with the four constants swappable.
- **Comparison:** our |effA − effB| against KTC's "add X", and the side.
- **Refit:** scaling all four constants together changes nothing, so only three ratios are free. The refit holds `d`
  and fits `a`, `b`, `c` ≥ 0.

**Result** (`fit_out.txt`):

| | RMSE | Largest miss | Wrong side |
|---|---|---|---|
| Shipped constants (Nov 23) | 10.1 | 31 | 0 of 20 |
| Refit on these 20 | 8.6 | 26 | 0 of 20 |

- **Size of the misses:** most are within ±10 points on sides worth 1,000–12,000.
- **The morning's two trades:** the two largest misses (+21 and −31).
- **The refit:** gains 1.5 points of RMSE, measured on the same 20 trades it was fitted to.

**Decision:** keep the shipped constants. The formula still tracks KTC to a fraction of a percent of trade value, and
the refit's small gain isn't worth a hand-set change.

**Where I'd look hardest for my own error:**
- **The readings:** they come from KTC's displayed text (values and "add X"). KTC rounds what it shows.
- **The two morning trades:** read with TE+ on; neither has a tight end.
- **The refit's starting points:** five, Nelder-Mead; a better optimum could exist.
- **What's left over:** the remaining misses are largest on mixed trades with two mid-value pieces (2-for-2, 2-for-1).
  That may be a part of KTC's formula this structure lacks; not tested.
