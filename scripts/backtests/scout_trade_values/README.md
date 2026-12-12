# Scout and Weekly Report signals on trade values (committed Dec 11 2026, patch 124; Fable R41-05)

What these grade: How it works' report card line "Weekly Report and Scout signals" (role risers 69% / 70% gained on
similar players' trade values at 6 weeks / 6 months; running hot 70%, running cold 39%), the BUY / HOLD / SELL-LEAN
cards, "mostly priced", and WAIT A GAME (risers whose newest game fell off: 56% against 73%). The numbers are counts
on 2020-2025 DynastyProcess values, shown for both halves (2020-22, 2023-25); nothing was refit on one half and scored
on the other (the report card says "A count of past players, not refit").

Committed as they were written in the builder's sandbox, so they can be read and rerun; they are not yet one-command
reproducible. Paths like /home/claude/rbrepo are the sandbox's (point them at your clone). Saved inputs (flags.csv,
market_rows*.csv, rows_*.csv, *.pkl, *.npy) are not committed: rebuild them with the scripts named below.

The report card's numbers rerun from a clone (checked by Fable, brief 42): regrade.py reproduces regrade.txt from
the repo alone; m3.py reproduces m3_out.txt (69% / 70% / 70% / 39%) with flags.csv from regrade.py, a clone of
github.com/dynastyprocess/data, and map_x.npy / map_y.npy from make_identity_maps.py (no committed script wrote the
map, and the printed numbers don't use it). latest61b.py is not yet checked this way.

The four sandbox folders were merged here (identical copies kept once):
- regrade.py: re-grades the Weekly Report lists on data/stats (2016-2025, recap weeks 5-13); writes flags.csv
  (regrade.txt). latest.py / latest61*.py: the newest-game rule (WAIT A GAME) on the same flags. market.py,
  market_after.py: trade value after a flag (DynastyProcess value_2qb, same-position / age / price peers; market.txt,
  market_after.txt). usage_sig.py, borrowed.py, t4_helpers.py: helpers and the usage-signal counts.
- m2.py, m3.py: the start-price-after-the-recap-week version (m3_out.txt is the shipped one).
- The Nov-Dec signal backtest (sig_backtest.py, usage_value*.py, legacy_signals.py, seam_recheck.py,
  extra_checks.py, gemini_checks*.py) and its printouts.
- The patch 61 newest-game check: fit61*.py, latest61*.py, latest61c.py (a blowout check); rpt.mjs drew the report
  screenshots (not committed).
DynastyProcess history is public (github.com/dynastyprocess/data, files/values-players.csv by commit).
