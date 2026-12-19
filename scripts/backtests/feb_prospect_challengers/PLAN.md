# February prospect challengers, run early in shadow (filed Dec 18 2026, before any run)

Owner (Dec 18): "If these are ideas that we can test ahead of time, like we've been doing all day, then let's do it."
Two of the three ideas from the Elequin / SHARK review need only finished classes, so they run now in shadow. Nothing
ships from these runs: the shipping decision is the February rerun on the B2S per-mark target (JANUARY_RUNBOOK step 16,
b2s_migration/PLAN_permark.md), with the same rules as below. The third idea (an agreement flag across two models) waits:
it needs a second model's grades, and none are on file.

## Window (CLAUDE.md rule 5)

- Classes 2011-2023: every class the college data supports (college rows start in 2006, so the 2011 class has full
  college careers) and whose Years 1-3 are finished (the 2023 class's Year 3 is 2025).
- Held back on purpose: the 2024 class, which is the B2S plan's unseen confirmation class; the 2025-2026 classes are not
  finished. The labs refuse to run if any 2024+ row reaches a fit or a score (an assert, plus a failure-injection test).
- Walk-forward starts with 2016 (five earlier classes to train on): 2016-2023, 8 classes.
- Drafted players only, as the shipped fits are (wr_model.py, rbte_model.py). Each printout states its window, classes and
  player counts per position.

## Targets (rule 2)

Today's shipped targets, from the same dataset rows the builders use (`data/predraft_dataset.csv`, `safe` / `up`):
WR 14+ (headline) and 12+; RB `up` 15 (headline) and `safe` 12; TE 12+ and 17+ at 1.5 TEP. Each run prints its target
definition next to every number.

## Baselines (rule 3: the production code, not a copy)

The labs import the fit functions from scripts/predraft/wr_model.py and rbte_model.py and change only the input columns.
WR: L2 logistic C 0.2 on log_rank + early_declare + early_breakout. RB: ridge (alpha 5) on log_pick + rs + nf_d3, then a
logistic per mark. TE: L2 logistic, 12+ on log_pick + lbs over 258; 17+ adds the capped yard share.

## Lab A: college competition level, RB and TE

Schedule strength = the mean rating of a team's opponents that season, from the same ridge rating the WR Breakout Score
uses (wr_model.py `current_class`: margin capped at 28, home edge, ridge 1; sportsdataverse espn_cfb_schedules).
Variants (added to the shipped inputs, one at a time):

1. A1: final college season's schedule strength.
2. A2: career schedule strength, weighted by his games each season.
3. A3 (RB only): reception share times exp(0.15 x (schedule strength - 4)), the WR adjustment's form, in place of rs.
   For TE, the same form on the capped yard share in the 17+ fit.

Missing data: a player whose college team can't be matched gets the position pool's median, and the run prints how many
did per class. Failure injection: one fixture row with no college match must come out at the median and with its other
inputs unchanged.

## Lab B: seasons in college vs draft age, WR (R28 preview)

`college_seasons` counts his college seasons with 6+ games in the ESPN data. It is not years since high school: redshirt
and injury seasons don't count, and 33 of 414 drafted WRs have no value. The run says so in its header. Variants (each
in place of early_declare):

1. B1: draft age, as a number.
2. B2: college seasons, as a number (1-5).
3. B3: both, as numbers.
4. B4: early_declare's neighbours: 2 or 4 seasons in place of 3; age 21.0 or 22.0 in place of 21.5 (four sub-variants).

Missing values: the class median, plus a missing flag only if 10+ rows in a class are missing. Non-degenerate check
(rule 4): every variant must change at least one player's odds. One that doesn't is reported as failed, never as +0.0.

## Scoring and pass rule (the same for both labs)

- Primary: log loss at the headline mark, each class held out (2011-2023). Also printed: log loss at the second mark,
  Brier, AUC, and calibration by era (2011-16 vs 2017-23).
- Ranges: 3,000 class bootstrap draws, 90% ranges, Bonferroni across that lab's variants (Lab A: 5 = A1, A2 for RB and
  TE, plus A3 counted once; Lab B: 7). Full-sample differences and bootstrap means are printed in separate columns.
- A variant passes only if all of these hold:
  1. Headline log loss improves and the adjusted range is below 0.
  2. The second mark doesn't get worse by more than 0.002.
  3. Walk-forward headline log loss is better in at least 6 of 8 classes (2016-2023).
  4. Neither era's calibration gap (said minus happened) gets worse by more than 2 points.
- Ties: the simpler form wins (fewer inputs, then a number over a cutoff).
- No pass: today's inputs stay, and the result is filed (NUMBERS R28 for Lab B; a new R row for Lab A).
- A pass is a preview only: it goes to the February B2S rerun, which must pass the same rule before anything changes.

## Where I'd look hardest for my own error

- Team matching: the college team ID behind each player's seasons. A wrong school gives a wrong schedule; the run
  prints the match rate per class and the 10 largest schedule ratings for a spot check.
- College seasons isn't years since high school. If B2 wins, it may be because redshirts are counted as missing.
- Early declare already uses college seasons and age, so B1 to B3 overlap with it by construction. A small gain is the
  likely result, and the Bonferroni bar is meant to keep noise out.
- Classes are small (TE 183 drafted in 2011-2023), so the 17+ mark has few positives; it's printed, not a gate.
- 2024 leakage: the assert and the injected 2024 row are the guard.

## Amendments before the run (Dec 18, after Gemini's review of b14627d; no result seen)

- Missing values (Gemini): any variant that uses college seasons or draft age as a number also gets a missing flag
  (1 = no value), always, not only when a class has 10+ missing. The missing rows get the class median in the number
  itself, so they are never read as 0 or as an early declare. The run prints the missing count per class. This
  replaces the "flag only if 10+ rows" line above.
- How it runs (rule 3): the shipped builders run unchanged in a scratch git worktree (`build.py` for each player's
  college team-seasons; `wr_model.main` and `rbte_model.build` for the fits). Each challenger only changes the input
  columns, plus a dataset limited to the 2011-2023 classes. The schedule rating moves out of
  `wr_model.current_class` into a named function, `schedule_ratings`, so the lab calls the same code. The check: the
  WR builder's output is identical before and after that move. TE's fit has fixed columns, so the lab adds a column
  to a copy of `te_odds`. The check: with the added column empty, the copy matches production exactly.
- Parity check before any challenger is scored: with the 2024 class put back in, each baseline must reproduce the
  committed file's held-out odds (`data/predraft-wr/rb/te.json`, oof rows) to 0.1 points.
