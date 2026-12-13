# Lab 61 — the calculator's ungraded rules (plan, filed Sun Dec 13 2026, before any run)

Three rules on the trade card and League tab were set by hand and never graded as cut points: R42, R43 and R44 in
NUMBERS.md's rework list. None is a bug, since each tag's record already shows on the page (STRAT_TRACK, the card's
disclosed weights, the team-type note). The tests need history this workspace doesn't have today, so this plan names
the data, the method and the pass rule for each, so each one runs as written.

## R42 — strategy-tag cut points (N85)
- **Data:**
  - **To rebuild:** the 2020–2025 backtest `scripts/backtests/strategy_tags/ctags_backtest.py`. Its inputs were built
    in a sandbox that's gone: the FantasyPros rest-of-season rank archive (`rp_archive.csv`, `rp25_*.csv`), the id map
    and the nflverse weekly files.
  - **Already here:** DynastyProcess's history (values-players.csv by commit) and its FantasyPros archives are in the
    local clone of github.com/dynastyprocess/data, which this workspace can reach.
  - **The first step:** rebuild the inputs into `scripts/backtests/lab61/inputs/` (gitignored), regenerate
    `ctags_trim.pkl`, and reproduce `cuts_out.txt` to the digit (Step 0). No Step 0 match, no test.
- **Grid** (fixed now): rank gap 4 / 5 / 6 / 8 (per position as shipped: QB, TE vs RB, WR); starter ranges ±20%;
  young ages ±1 year.
- **Method:** each tag's edge at its own horizon (as `cuts.py`), walk-forward. Pick on 2020–2022, score on 2023–2025.
- **Pass rule:**
  - Change a cut only if its 2023–2025 edge beats the shipped cut's, with a 95% interval (bootstrap by player) that
    excludes 0, and the tag keeps at least 60% of its shipped count.
  - Otherwise keep it.
  - One change at a time, in the order the tag's count is largest.

## R43 — trade card weights (N86)
- **Why no history:** the card reads each team's lineup, timeline and fit, so grading it needs rosters at the trade
  date. The trade log has no rosters or league ids, by design.
- **Data, forward:** add to the Tuesday prediction log (`pred-log.yml`; not built yet) a record, for every real trade
  in the owner's four leagues that week, of:
  - the card's call for each side and the four reads (Market, Hold, This season, Hit);
  - both sides' assets, with KTC and FantasyCalc values that day.
- **Grade:** at 6 and 12 months, against what the assets' values did (the same target as the Hold read's 58% / 61%).
- **Pass rule:**
  - Before a call can change, a weight must beat the card's current call on at least 60 graded trades, with the
    right-rate difference's 95% interval (bootstrap by trade) above 0.
  - Until then the card keeps saying its weights are judgment.
- **First grade:** June 2027 (6 months).

## R44 — team types (N94)
- **Data:** run in GitHub Actions, the only place Sleeper is reachable from (as Lab 59 did), with pooled output only.
  - **Seasons:** the owner's leagues' 2023–2025 seasons.
  - **From Sleeper:** each team's roster at Week 5 and its final standings.
  - **Values:** DynastyProcess values on that date (the local clone's history, uploaded as an artifact).
- **Method:** label each team as the page does (`teamArchetype`, the same thresholds: 55 / 58 / 60% and 36 / 40%).
  - **"Right" for Contender:** a top-half finish that season.
  - **"Right" for Rebuild:** a bottom-half finish, or the team's value rising over the next 12 months.
  - **Then:** the thresholds ±3 points.
- **Pass rule:**
  - Change a threshold only if a variant's right-rate beats the shipped one by 5+ points on the pooled seasons, with
    the difference's 95% interval (bootstrap by team-season) above 0.
  - Fewer than 60 labelled team-seasons means no test.

## Order
R42 first: its data is already local and it only needs a rebuild. Then R44: it needs a new Actions runner. R43 only
gathers data from now on.
