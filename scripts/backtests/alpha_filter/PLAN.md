# J92: the "alpha" size filter for receivers (filed Dec 30 2026 with alpha.py, before its run)

**Owner (Dec 30):** "Have we tried applying an 'alpha' filter to wide receivers? Alpha is 5'11+, 195+ lbs, and 26+ BMI for wrs."

## What is on record
- The three lines are the Alpha label of the owner's old Hit Rates sheet (NOTES, "Profile Buckets reverse-engineering", Nov 27). There it was graded only as part of the sheet's whole player types, against the draft pick alone, classes 2011-2021: no gain.
- Height, weight, BMI and Speed Score were each an input of lab 46's big receiver model (Dec 11): worse than ours. Size was also dropped one by one when the models were built.
- **Never tried:** this filter by itself, on top of Prospects 2.0.
- These classes have been read many times, and size has already failed in other forms. A pass here would be a lead, not a change.

## Who and what
- Drafted receivers of 2011-2023 (13 classes; 2024 on stay shut: the lab stops if one gets in) whose height and weight are in `data/predraft-wr.json` (whole inches). The rest are counted and left out of the look.
- **Hit:** 2.0's own: the best two seasons of Years 1-3 averaged at 14+ PPR points a game.
- **Base:** Prospects 2.0's odds of that, each class held out (`data/prospects-beta.json`).
- **Alpha:** 71 inches or more, 195 pounds or more, and 703 x pounds / inches² of 26 or more. All three are the owner's.

## The one look
Do alphas hit more often than 2.0 said they would? One weight for "alpha" beside 2.0's odds (a logistic on their log-odds, whose own weight stays at 1, with a level).

**Passes** if all three hold: the weight's 95% range (20,000 redraws of the classes) is above zero; log loss with it is lower than with the level alone, each class held out; and lower walking forward too (classes 2016-2023, each fit on the earlier ones). No second set of size lines on these classes, whatever comes out.

*Changed before the run, on made-up results only:* the first draft asked the range of the log loss itself to be below zero. With 37 or so hits among these men that passed in 13% of worlds where alphas' odds were three times as good, so a miss would have meant nothing.

## Reported, no rule
- Alphas and the rest: how many, how many hit, and what the draft pick alone and 2.0 said to expect of them; the same inside round 1, rounds 2-3 and rounds 4-7.
- Used as a filter: how many of the hits it would have thrown out, and whether the men it keeps hit more than as many picked by 2.0's odds.
- In points: how much more alphas scored than 2.0's sort says, in the same measure.
- Whether the filter would put men in a better order (`swap_check`'s pairs), alphas moved up by the fitted weight.

## Self-tests, before the run
Made-up results only (`--check`), on the 367 real men with a size on file (192 alphas): with no lift the look passes in 3% of worlds; with alphas' odds 1.5 times as good in 20%, 2 times 42%, 3 times 70%. So a miss rules out a big edge, not a small one. The weight's range is read for that.

## Where I'd look hardest for my own error
- Whole inches: a man of 5'10 7/8" counts as 5'11" here. About 1 in 12 of the sheet's labels came out the other way for that.
- Men with no height or weight on file are mostly late picks; leaving them out makes the group look better than all draftees, on both sides of the line.
- 2.0's odds are held out by class but its form was picked on these classes, so the base is a little flattered and the filter a little hard done by.
