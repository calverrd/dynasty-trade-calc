# Prospects 2.0 at receiver (run once, Dec 28 2026)

**Answer: no new form beat today's odds; the sort is what trails draft order.** The tab ranks receivers by the odds of 14+, a mark only 39 of 414 reached. The same odds added up over all six marks put receivers in the right order more often than the tab does now, and **about level with draft order**. Plan, rule and code were filed before the run (PLAN.md). Nothing on the site changed.
**Fable's check (Dec 28): every number reproduces, but this is a finding, not a pass,** and an earlier version of this file oversold it. Corrected below.
414 drafted receivers, classes 2011-2023, each class held out, graded on the best two of Years 1-3 averaged.

| Receivers sorted by | Pairs right, against draft order [95%] | Classes better |
|---|---|---|
| Odds of 14+ (the tab today) | -2.4 [-4.0, -1.0] | 2 of 13 |
| **Expected points, six marks (the test)** | **+0.9 [+0.03, +1.6]** | 10 of 13 |
| The tab's "Proj best 2" column | +0.5 [-0.3, +1.4] | 7 of 13 |
| The original model's odds | -0.6 [-2.0, +0.4] | 6 of 13 |

Expected points against the tab today: +3.25 [+1.97, +4.65], better in 12 of 13.

## Why run.txt's "PASSES" doesn't count
The filed test let each class pick among seven forms. **All 13 picked today's**, so the new odds *are* today's odds. Rules 3 and 4 (no more error) held only because nothing changed: a row that can't move is never a passing check (CLAUDE.md rule 4). Rule 1 compared the new odds in one sort with the tab's in another, so it couldn't tell form from sort. The gain is all from the test's sort, which PLAN.md used without saying it differed from the tab's. The table's other rows were looked at after the run (after.py).
- **The gain on today's sort is solid** in every reading Fable tried: forward in time +3.5 [+2.4, +4.7], 8 of 8 classes; players redrawn too [+1.1, +5.8].
- **The edge on draft order isn't shown.** Forward in time it is -0.3 [-1.7, +0.8]; picks 1-64, -0.6; players redrawn too [-0.75, +2.5]; each class counted once [-0.2, +1.9]. It is the best of several sorts looked at, and it puts receivers back near draft order (0.94 the same way inside a class, against 0.83 today).
- It doesn't find more stars: hits in the best 18, 36 and 52 are 8, 14 and 17 by either sort, and 9, 12 and 17 by draft pick. The gain is in placing everyone else, clearest after pick 100.
- At RB the sort can't matter (one score sets every mark). At TE and QB it changes next to nothing.

## What the other analysts' inputs did
The forms with a sliding yards number, true early declare, teammates and size all had more error than today's (+0.006 to +0.011 over six marks). Their form had more error too with the pick alone, so part of that is the form. Added to the pick, college numbers helped the order by about half a pair in 100, more than dealt-out ones do 98% of the time or better, except `shared` (teammates and size), 88%. **So the sliding yards number is real but says about what our two flags already say.** Nothing here is a missing piece. This lab changed the inputs and the fitting method together, which wasn't fair to the inputs. Fable put them into today's own method: +0.0007 to +0.0035 more error, order -0.1 to -1.1. Same answer.

**One label is wrong.** The site's "early declare" is 3 or fewer college seasons with 6+ games, or under 21.5: 64% of receivers, some of them 23. Three years out of high school or fewer is 25%. It costs nothing in accuracy that shows here, but the words should match.

## "Better than draft capital" by the usual yardstick
That is one correlation between score and result over all players. By it the new sort sits beside the pick, and today's sort below it:
| Receivers | Correlation with the best two |
|---|---|
| Pick number | .622 |
| Log of the pick (the first picks count for more) | .628 |
| Square root of the pick | .641 |
| Prospects 2.0 as sorted today (14+), held out | .571 |
| Prospects 2.0, new sort, held out | .631 (+.003 on the log of the pick, 95% -.032 to +.032) |
| Prospects 2.0, new sort, having seen the players | .643 |

The other positions, held out against the log of the pick: RB .626 and .653, TE .585 and .651, QB .716 and .723.

Grading a model on players it learned from stretches the gap (.631 to .643 here), and so does setting it against the plain pick number. McFarland's figures: pick .59, pick on a value curve .66, his model .68, his model without draft capital .64. **His own yardstick is the curve, so his claim is .02.** The Late-Round guides say they beat it and don't print how far. We don't know whether either was graded on players the model hadn't seen.

## Where I'd look hardest for my own error
1. The sort is a look I didn't name before the run. Fable judged: not a pass.
2. Expected points here is 10 x the odds of 10+ plus 2 x each higher mark's: mostly the 10+ odds, which alone get +0.8.
3. The fault and its fix were found on the same players.
