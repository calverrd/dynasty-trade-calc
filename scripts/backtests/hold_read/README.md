# Trade card: the Hold read (58% / 61%), and the value age curves (AGE_2Y) (committed Dec 11 2026, patch 124; R41-05)

bt3.py, bt3b.py, bt3c.py: 54,000 simulated near-even trades (1-3 for 1-3 within 15%, Market within 5 points) on real
2020-2025 values; does the side the Hold read favours end up ahead after 1 and 2 years (bt3_a/b/c.txt; bt3_c.txt row 7 =
curves refit without the test season, the report card's 58% / 61%). Input M / T pickles (not committed) come from the
signal backtest's market table (../scout_trade_values/sig_backtest.py) and the age fits below.
Age fits: dp_hist.py reads DynastyProcess history by git commit; fit_age.py, fit2.py, fit2b.py, shape.py, tail.py fit
the 2-year value curves the site ships as AGE_2Y.
Paths are the builder's sandbox; saved inputs are not committed.
