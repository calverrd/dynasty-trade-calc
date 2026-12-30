# WR ladder model: final test plan (written before any 2005-2010 result was read)

Owner, Dec 21 2026: "Create the best wr prospect model you can." Offline work; nothing in the repo or on the site changes.

## Rows
- **Development classes 2011-2023** (414 drafted WRs, 57 hits). About 200 model variants and 100 single-input screens were scored on
  them, on top of the ~60 looks already in REGISTER.md. Their scores flatter the new model.
- **Sealed classes 2005-2010** (195 drafted WRs). No college input has ever been scored on them, here or in the repo's labs. (The repo
  used 1999-2010 for draft-position-only checks: prospect_scouts A, B, E.) Class hit totals were seen; no input was compared to a result.
- **Classes 1999-2004:** draft position only, used for training.
- **2024-2026: not scored.** 2024 is the January confirmation class. Their odds are written and hashed here instead.

## Label (January's page label)
Hit = a season of 14+ PPR points a game in Years 1-3, 8+ games. Starter = 12+. Also every rung 4, 6, ... 20 ("the ladder").

## The model, frozen
P(best season reaches rung k | reached k-1): one penalized logistic over all nine rungs (ridge 10, slope tilt 0.7 up the ladder). Inputs:
1. **Draft position:** average of z(log(rank among WRs + 2)) and z(pick / 100).
2. **College seasons played:** FBS seasons with 5+ games (half the schedule in 2020), kept between 2 and 5.
3. **Early production:** average of z(20%+ of team receiving yards by age 20.0) and z(best season of PPR points per team pass attempt,
   adjusted 5.5% per point of schedule strength and 0.35 log points a year for age).
4. **Career catch rate:** within season, shrunk by 60 targets, using only games where at least half of incompletions name the receiver.
Missing college input = the average for his draft position. Every scale and fill comes from training rows.

Seasons before 2004 aren't on file, so for 2005-2007 classes the seasons count adds the chance he also played in the unseen years (from
classes 2008+, no results used), and early production is "unknown" if his first two years out of high school aren't covered.

## Comparators, trained on the same 2011-2023 classes
- **Current model (the one to beat):** one logistic per mark, C 0.2, on log rank, early declare, early breakout; trained on the shipped
  flags. On sealed classes its flags use the corrected inputs (seasons <= 3 or under 21.5; 20% share by 20.0; unknown = training average).
- Also shown: the current model trained on corrected flags; draft rank alone; and, not deciding, the ladder on the current three inputs.

## Rule
The new model wins if, on the sealed classes, trained only on 1999-2004 (draft position) and 2011-2023:
1. headline (14+) log loss is lower than the current model's, and
2. mean log loss over the ladder is lower than the current model's, and
3. it is better on the ladder in at least 4 of the 6 classes.
Scored once. 90% ranges from resampling classes are printed whichever way it goes. If it fails, the owner is told it failed, and the
fallback is the current model with corrected inputs. No change to the model after this file is hashed.

## Where I'd look hardest for my own error
- 2005 and 2006 have mostly unseen careers: 2007-2010 is printed on its own.
- Some of these players' careers are common knowledge. No input was chosen for how it treats a named 2005-2010 player.
- "Seasons played" can't see junior-college, FCS or lower-division seasons.
- Hits are few (22 expected), so the range will be wide.
