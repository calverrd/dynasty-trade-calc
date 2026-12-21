# The eight planned Year 2-3 looks, on top of today's average model (filed Dec 21 2026, before any score)

Owner (Dec 21): "can you try those january tests alongside what we already have to see if it beats what you just came up with?" So the eight looks in
REGISTER's "Year 2-3 odds" order run now, on today's pre-draft odds. **They are scored in 2026.** Any winner is scored again in January after the refit;
a loser isn't re-run there as a fresh look.

**Baseline:** M (PLAN.md), the average of the current model and the one-fit rebuild. **Challenger t:** the same average with the input added to both halves.
The rebuild keeps the settings each fold already chose for Y, so nothing is re-tuned. Also printed: the current model + t against the current model (the
comparison January planned). Rows, label, weights and folds as PLAN.md.

## Forms (the register names these; the forms were not on file, so they are set here)
1. **Late-season usage:** usage per team game over his last 4 team games (season to date before Game 8), added.
2. **Usage per game played, form 1:** in place of usage per team game (WR, TE); added at RB, QB.
3. **Target and air-yard share:** both, averaged over his games played, added (WR, RB, TE).
4. **Usage per game played, form 2:** added beside usage per team game.
5. **TE prior:** pre-draft odds in place of log pick in the current model's half. The rebuild already uses them.
6. **Routes at season end, form 1:** share of team dropbacks he was on the field for, per team game. Season-end rows, classes 2016-2023 (data starts 2016),
   both sides refit on those classes.
7. **Routes, form 2:** targets per route, pulled toward the position's average with 50 routes (hand-set, no source). Same rows as 6.
8. **TE start at Game 8:** before Game 8 a TE gets a prior-only fit (each half on its own prior).

## Rule (k = 8)
Pooled log loss, each player counting once (6 and 7: season end), against M: class bootstrap 98.75% two-sided range (90% / 8) below 0, more than half the classes,
walk-forward the same direction, no position worse by more than 0.005. If two or more pass, they are stacked and checked once. A near miss is a miss.

**Known going in:** stage-2 versions of 1 and 3, and usage swaps of 2, lost in earlier labs (y2_stage2/y2lab/ev1.txt; NOTES Nov 26).
**Where I'd look hardest:** 6 and 7 have 8 classes; 5 and 8 touch 118 TEs, 21 hits; routes here count pass-blocking snaps.
