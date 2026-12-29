# Prospects 2.0 at receiver (run once, Dec 28 2026)

**Answer: the model was fine; the sort was wrong.** The tab ranks receivers by the odds of 14+, a mark only 39 of 414 reached. The same odds, added up over all six marks into expected points, put receivers in the right order more often than the tab does now, and a little more often than draft order. Plan, rule and code were filed before the run (PLAN.md). Not yet checked by Fable. Nothing on the site changed.
414 drafted receivers, classes 2011-2023, each class held out, graded on the best two of Years 1-3 averaged.

| Receivers sorted by | Pairs right, against draft order [95%] | Classes better |
|---|---|---|
| Odds of 14+ (the tab today) | -2.4 [-4.0, -1.0] | 2 of 13 |
| **Expected points, six marks (the test)** | **+0.9 [+0.03, +1.6]** | 10 of 13 |
| The tab's "Proj best 2" column | +0.5 [-0.3, +1.4] | 7 of 13 |
| The original model's odds | -0.6 [-2.0, +0.4] | 6 of 13 |

Expected points against the tab today: +3.25 [+1.97, +4.65], better in 12 of 13.

## It passed, but not the way it was meant to
The filed test let each class pick among seven forms. **All 13 picked today's**, so the new odds *are* today's odds. Rules 3 and 4 (no more error) held only because nothing changed: +0.0000 is not a finding. The gain is all from the test's sort, which PLAN.md used without saying it differed from the tab's. The table's other rows were looked at after the run (after.py).
- Read it as a mended fault, not as proof we beat draft capital. The bottom of the range is +0.03, the classes have been used hundreds of times, and it is the best of several sorts looked at.
- It doesn't find more stars: hits in the best 18, 36 and 52 are 8, 14 and 17 by either sort, and 9, 12 and 17 by draft pick. The gain is in placing everyone else, clearest after pick 100.
- At RB the sort can't matter (one score sets every mark). At TE and QB it changes next to nothing.

## What the other analysts' inputs did
The forms with a sliding yards number, true early declare, teammates and size all had more error than today's (+0.006 to +0.011 over six marks). Their form had more error too with the pick alone, so part of that is the form. Added to the pick, college numbers helped the order by about half a pair in 100, more than dealt-out ones do 98% of the time or better, except `shared` (teammates and size), 88%. **So the sliding yards number is real but says about what our two flags already say.** Nothing here is a missing piece.

**One label is wrong.** The site's "early declare" is 3 or fewer college seasons with 6+ games, or under 21.5: 64% of receivers, some of them 23. Three years out of high school or fewer is 25%. It costs nothing in accuracy that shows here, but the words should match.

## Why "better than draft capital" is easy to say
The usual yardstick is one correlation between score and result over all players. By it, ours passes too:
| Receivers | Correlation with the best two |
|---|---|
| Pick number | .622 |
| Log of the pick (the first picks count for more) | .628 |
| Prospects 2.0, held out | .631 |
| Prospects 2.0, having seen the players | .643 |

Two things stretch the gap: grading a model on players it learned from, and using the plain pick number. McFarland prints his: pick .59, pick on a value curve .66, model .68; without draft capital .64. Most of his gain over the pick is the curve. The Late-Round guides say they beat it and don't print how far, or whether on players the model hadn't seen.

## Where I'd look hardest for my own error
1. The sort is a look I didn't name before the run. Fable should judge whether the pass stands.
2. Expected points here is 10 x the odds of 10+ plus 2 x each higher mark's: mostly the 10+ odds, which alone get +0.8.
3. The fault and its fix were found on the same players.
