# R42 Step 0 (Dec 19 2026): the tag backtest reproduced to the digit

`strategy_tags/ctags_backtest.py`, unchanged except its four input paths, then `strategy_tags/cuts.py`. The output
(`step0_cuts_reproduced.txt`) equals `strategy_tags/cuts_out.txt`: 0 of 74 lines differ.

Inputs, rebuilt:
- DynastyProcess values history: the local clone of github.com/dynastyprocess/data (its git history), read through the
  commit log the original run used.
- FantasyPros rest-of-season ranks: DynastyProcess `db_fpecr.csv.gz` rows with `ecr_type` 'rp' (Dec 2019 – Aug 2025),
  plus `db_fpecr_latest.csv` at each weekly commit from Aug 2025 to Jan 2026, 'rp' rows (one file per scrape date).
- Player ids: DynastyProcess `db_playerids.csv` at its last commit on or before Dec 2 2026.
- nflverse weekly stats 2019–2025 and games.csv (today's files).
- The site as of the afternoon of Dec 2 2026: commits f37eb6b, fd28ea7 and 37deadf all reproduce it (ktc.json, the
  age-curve sell table, bucket-stats.json, index.html's bucket tiers). 2d3f4a0, from that morning, gives 35 differing
  lines, so the original run used an afternoon snapshot.

Rebuilding: the inputs are about 80 MB and live outside the repo (`scripts/backtests/lab61/inputs/` in the plan's
wording, gitignored); the steps above make them again.
