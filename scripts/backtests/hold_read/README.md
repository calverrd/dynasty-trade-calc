# Trade card: the Hold read (58% / 61%), and the value age curves (AGE_2Y) (committed Dec 11 2026, patch 124; R41-05)

bt3.py, bt3b.py, bt3c.py: 54,000 simulated near-even trades (1-3 for 1-3 within 15%, Market within 5 points) on real
2020-2025 values; does the side the Hold read favours end up ahead after 1 and 2 years (bt3_a/b/c.txt; bt3_c.txt row 7 =
curves refit without the test season, the report card's 58% / 61%). Input M / T pickles (not committed) come from the
signal backtest's market table (../scout_trade_values/sig_backtest.py) and the age fits below.
Age fits: dp_hist.py reads DynastyProcess history by git commit; fit_age.py, fit2.py, fit2b.py, shape.py, tail.py fit
the 2-year value curves the site ships as AGE_2Y.
Paths are the builder's sandbox; saved inputs are not committed.

## Hold + Hit together (Dec 19 2026; hold_hit.py, hold_hit_out.txt)
bt3's same 108,000 simulated trades (same seed; run from a scratch folder holding M.pkl / T.pkl), read with the card's new
headline (2-year edge = Market + Hold) and Hit split at ±0.15 hits. 24 months, trades with a positive 2-year edge
(n 45,072): ahead 62.4%; with Hit plus 70.3% (+16.8 pts), Hit even 61.1%, Hit minus 55.5% (+3.9 pts). Hit plus vs minus
+14.8 points [+11.5, +18.7] (snapshot bootstrap, 90%). Near-even trades: 67.5% / 59.2% / 53.9%. A negative 2-year edge
with Hit plus: 44.6%. Hit here is the Year 2 model's held-out odds for WR / RB / TE in Years 1-2 (the card counts more).
