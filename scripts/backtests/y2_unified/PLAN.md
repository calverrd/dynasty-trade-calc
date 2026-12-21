# A rebuilt Year 2-3 model against the current one (filed Dec 21 2026, before any score)

Owner (Dec 21): "try your rookie 2-3 model vs ours". Lab only; the live model doesn't change. This covers the odds shown during and at the end of the
rookie year (y2_model.py), not the live Year 2-3 updates (y2_stage2.py).

## Rows, label, yardstick
- The live builder's own frame: a rookie after each of his team's games from Game 4, 2+ games played, classes 2011-2023 (TE 2013-2023: snaps).
  Label: a season at the headline mark in Year 2 or 3, 8+ games. 2024+ stays shut.
- **To beat:** y2_model.py's own fit (FEAT, C, its hit <= starter cap), leave one class out. It must reproduce data/rookie-y2.json first.

## Why ours may be too confident
A rookie is in the fit once per game, up to 14 nearly identical rows, and each counts as a separate player. The penalty C is then far weaker than it
looks. The Dec 21 retest: slopes 0.81-0.89; the 75%+ band said 87% and did 74%.

## Looks (k = 3)
- **S:** ours with one change: each player's rows share one player's weight, and C 0.3 at every position. Prior 35%.
- **Y:** the rebuild. One penalized fit for all four positions; each player counts once; inputs for everyone: pre-draft log-odds, points per
  game played, usage per team game, share of games played, each also times the point in the season; shared slopes plus shrunk position
  deviations; rungs at 0.7 / 0.85 / 1.0 / 1.15 of the mark. RB usage = carries + 2.5 x targets (N61); the rest as y2_model.py. Settings picked inside each fold by
  leave-one-class-out: shared penalty {1, 3, 10}, deviation penalty {3, 10, 30}, other rungs' weight {0, 0.5}. Trains on Games 4, 7, 10, 13 and his last. Prior 40%.
- **M:** the average of Y's and ours' log-odds. Prior 45%.
- Overlap on record: no new input for WR / QB / TE beyond points per game or usage already in the frame; the filed "usage per game played" looks aren't run here.

## Rule for "better", fixed now
Primary: pooled log loss over every scored week, each player counting once; class bootstrap (20,000 draws), 96.7% two-sided range (90% / 3) below 0; more than half
of the 13 classes; walk-forward 2016-2023 the same way; season-end log loss not worse; no position worse by more than 0.005. Otherwise "not proven" or "no".
A pass is checked once on the 2024 class in January with the model frozen first.

## Where I'd look hardest for my own error
- The pre-draft odds are held out by class but were fit with the other classes, the scored one included in their neighbors' fits. Same for both sides.
- The retest already showed me ours is overconfident on these classes, so S was suggested by this data.
