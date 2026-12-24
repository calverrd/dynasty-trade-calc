# Dec 24 day lab: rookies, prospects, the usage score and the weekly projections

Owner (Dec 24 2026): "Continue to refine our rookie and prospect models if you can find ways to make them better. Refine our usage score and projections. Make sure
to backtest and double check your work." Lab only: nothing here changes a live file. Each part's plan, rule and code are committed before its first score (CLAUDE.md
rule 10). **Nothing comes off the January list, and the 2024, 2025 and 2026 classes stay shut.**

The 2011-2023 draft classes have been searched hundreds of times (REGISTER), so parts R and P add **players nobody has scored or trained on** instead of new inputs.

## Part R. The rookie (Year 2-3) models and the 1999-2010 classes (filed before any score)
**Data.** The live builder's own frame (rookie_frame.py) back to the 1999 class. Two gaps: (1) nflverse has no targets for 2003-2008; targets.py reads them from the play text and
matches the feed on 99.2 / 100.0 / 99.5% of player-games in 2002 / 2009 / 2010, where both exist (out/targets.txt). (2) There are no pre-draft odds before 2011; both
sides get the odds his pick usually carries, a curve of the live odds on log pick, by position, from 2011-2023. TE is left out: snap share starts in 2012-13. Games are games with a
target, carry or pass (no snap counts), as the 2011-12 classes already are.

**R1 (1 look; a check, not a new form): does M hold up on classes it never saw?** M (y2_unified) beat today's model on 2011-2023, where it was picked. Fit on 2011-2023, scored once on
1999-2010, WR / RB / QB. *Holds* = pooled log loss over every week, each player counting once, below today's model with its 90% range (12 classes resampled) below 0, better in more than
half the classes, season end not worse. *Leans* = below but the range reaches 0. *Fails* = not below. M's January gate and its 2024 tripwire stay as filed whatever this says.
Shuffled results are run first to check the grader.

**R2 (2 looks): more classes in training.** Today's model and M, each with the 1999-2010 WR, RB and QB classes added to the fit (own level for the era, one 0/1 column), scored on
2011-2023, each class held out. Pass for each = every-week log loss below the same model without them, 95% range below 0, more than half of 13 classes, walk-forward 2016-23 below 0,
season end not worse, no position worse by more than 0.005.

**Where I'd look hardest for my own error:** the pick-curve prior is weaker than real pre-draft odds, so R1 leans on rookie production more than the live page does; a gain there could
come from M using points per game for WRs, not from its shape. And scoring was lower before 2011, so said-versus-did there can run high for both.
