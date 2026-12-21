# One prospect model for all four positions, Years 1-3 hits (filed Dec 21 2026, before any score)

Owner (Dec 21): "try rebuilding one model for all four positions on the years 1-3 definition. Goal is to make it better than
our current version. If it is, we will create a seperate page to host it on for the time being." The live models don't change.

## Rows, label, yardstick
- Drafted WR / RB / TE / QB, classes 2011-2023 (1,030 players), as prospect_scouts. Label: a season at the headline mark in
  Years 1-3, 8+ games with a stat line (WR 14, RB 15, TE 12 at +0.5 a catch, QB 20). 2024+ stays shut.
- **To beat:** the current four models refit on the same label (prospect_scouts/lab.py's incumbent), leave one class out.

## The model
One penalized logistic fit on every player at once. For player i, position p, rung r:
logit P(best season / mark >= r) = cut[p, r] + sum over inputs of (shared slope + position's own deviation) x input.
- **Rungs:** 0.7, 0.85, 1.0 and 1.15 of the position's mark, so near-misses and stars teach the fit too. Slopes are the same at every rung.
- **Inputs,** standardized inside the position on the training classes: log pick; log rank at the position; one college signal per position
  (WR early breakout, RB reception share, TE yard share capped at 22%, QB rushing share); early declare (none for QB). Two inputs only
  one position has: RB no forty on Day 3, TE pounds over 258. Missing = the position's training mean.
- **Settings picked inside each fold** (leave one class out within the training classes, headline log loss), never on the held-out
  class: shared-slope penalty {1, 3, 10}, deviation penalty {3, 10, 30}, weight of the other rungs {0, 0.5}, classes 1999-2010 as
  pick-only rows with their own level {no, yes}. 36 combinations, scored as one procedure.

## Looks (k = 2)
- **U:** the unified model. **M:** the plain average of U's and the current model's log-odds (two views of the same
  player often beat either). Priors: U 25%, M 35%.
- **Overlap, on record:** U shares pick slopes and an early-declare slope across positions, so two filed 2027 looks (early declare pooled, pooled
  pick slope) are partly seen here. Whoever runs them should say so.

## Rule for "better", fixed now
Pooled headline log loss below the current models', class bootstrap (20,000 draws) 95% two-sided range (90% / 2) below 0; more than half of
the 13 classes; walk-forward 2016-2023 the same way; no position worse by more than 0.005. If the average is better but the range crosses 0, that is
"not proven", and the owner is told so in those words before any page is built.
A pass is then checked once on the 2024 class in January, when its Year 3 is final, with the model frozen before that.

## Where I'd look hardest for my own error
- The nested choice is only honest if the held-out class touches nothing: scaling, settings, incumbent.
- The inputs were chosen by earlier labs on these same classes, for both sides. That flatters both, not the difference, except for early
  declare at RB / TE, which the current models don't have.
- 1999-2010 has fewer QB hits for its era; its own level per position is meant to absorb that.
