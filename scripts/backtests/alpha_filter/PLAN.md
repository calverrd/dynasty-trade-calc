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

## Result (run once, Dec 30 2026, on 5bca50c6; out/run.txt)
**The look passes; the filter doesn't earn a place.** 414 drafted receivers of 2011-2023, 367 with a size on file (47 without, 3 hits).
- Alphas' odds of a hit were 2.3 times what 2.0 said beside the rest [95% 1.3, 4.7]; log loss -0.0046 class held out [-0.0136, +0.0042], better in 8 of 13; -0.0082 walking forward.
- 26 of 192 alphas hit (2.0 said 20.9), 10 of 175 others (15.8). Nearly all of it is picks 33-105: 15 of 72 against 2 of 54 (8.5 and 5.7 said). In round 1 and after pick 105 the two groups did as 2.0 said.
- **Not on average.** On 2.0's sort alphas scored -0.25 a game [95% -1.28, +0.83]; moving them up by the weight put pairs of receivers in a worse order (-2.35% [-4.07%, -0.94%]), and that weight had seen every class.
- **As a filter it loses:** its 192 men hold 26 of the 36 hits, the 192 that 2.0 likes best hold 31.
- After the run, no part of the rule (`after.py`, out/after.txt): the groups are level at 8 and 10 points and drift apart from 12 up (19% against 13% at 12+, 7% against 4% at 16+). The hits it throws out are Nacua, Smith-Njigba, Garrett Wilson, Lamb, Diontae Johnson, Ridley, Cooks, Bryant, Hilton and Green.

**What it may be worth:** a sign of a higher top end for receivers of rounds 2 and 3, not a better player on average. **What speaks against it:** the lines are from a sheet of classes 2006-2025, so they may have been drawn with these men in view; size failed in three other forms; picks 33-105 were singled out after the fact. No change to 2.0. A lead: read once on the class of 2024 when January opens it (about 30 receivers: it can lean, not settle), with these lines and no others.

## After Fable's read (Dec 30 2026): the numbers hold, the sizes didn't
Fable got every number of the run again with its own code, and found the pass weaker than it reads:
- **Whole inches.** 43 men sit within half an inch of the BMI line. Nacua (6'1 5/8") and Smith-Njigba (6'0 5/8") are alphas; the list of hits "it throws out" above has them wrong.
- **The 47 men with no size hold 3 hits,** Tyreek Hill, Waddle and DeVonta Smith, none an alpha.
- **Class mix.** Alphas were 56-58% of sized receivers to 2020 and 36% in 2021-2023, when rounds 2-3 hit 1 of 29. Dealing the label out at random inside each class and part of the draft gives a weight as big in about 1 of 10 tries.
- The first draft of the pass rule and its dry run aren't in git, only told in the text.

**The same look with the right labels** (`corrected.py`, out/corrected.txt; `../alpha_ceiling/labels.csv`; a repair, not a second test): all 414 men, 217 alphas. Hits 28 of 217 (2.0 said 22.0) against 11 of 197 (16.4); both 5.5 a game on average. Odds x2.23 [95% 1.20, 4.38], log loss -0.0036 [-0.0117, +0.0044], better in 7 of 13, -0.0069 walking forward: passes as filed. Dealt out at random inside class and part of the draft: 4.4%. Picks 33-105: 15 of 71 against 2 of 58. As a filter it would have thrown out 11 of 39 hits: Garrett Wilson, Waddle, DeVonta Smith, Lamb, Diontae Johnson, Ridley, Hill, Cooks, Bryant, Hilton, and A.J. Green by a hair (BMI 25.9).
**The word stays "a lead":** January reads the class of 2024 with exact heights and the same lines.

**The repair checked (Fable, Dec 30 2026: READY).** The 17 changed labels are right, read one by one against the saved tables. It passes as filed with A.J. Green as an alpha (x2.47 [1.32, 5.10]), with Nacua as not one (x1.93 [1.08, 3.36]) and without the sheet-only men who missed (x2.16 [1.11, 4.36]). "The right labels" is a little strong: 43 of 414 still rest on the sheet alone.

## January, the read (filed Dec 31 2026 with its code, `january.py`, before any run; no result of the class of 2024 past its rookie year has been read)
"Read once on the class of 2024" had no code, no sizes and no rule. Now:
- **Sizes, exact for all 35** (the owner's three lines, unchanged): each man's own pre-draft table on Wikipedia, Combine or pro day, CC BY-SA. Only the size table was kept; the rest of the page was dropped unread. `out/locked_2024.csv`, sha256 `0d863daaee4c1d76de929c70cb43c1852364f06fe0d0b9ccd61f027cdf674fe2`: 17 alphas, 18 not. **Marvin Harrison Jr. (BMI 25.95) and Jalen McMillan (25.99) miss the line by a hair** and count as not; the printout says what changes with them the other way.
- **Odds:** the ones locked for J107 (`../short_career/out/locked_2024_both.csv`), the site's count, the same model J92 was read on. The right count is printed beside it.
- **J92's own thirteen classes** as they stand today, so the rebuild can't move them: `out/rows_2011_2023.csv`, sha256 `e24db916b36c071c6d45e7d5545413a1b110e00a287558406c33d5be4f09d084`.
- **One read,** in step 3 of JANUARY_PLAN.md, before the rebuild: `python -W ignore scripts/backtests/alpha_filter/january.py RAW`.
- **The rule: the lead goes on only if** (1) in the class itself alphas come out ahead of the rest beside what 2.0 said, and (2) J92's look still passes with the class in. Anything else: dropped, and not read again. **Going on changes nothing on the site:** it means one more read, on the class of 2025, a year later.
- **What it can say: very little.** 2.0 expects about three hits in the whole class (1.7 and 1.5). On made-up results the lead goes on in 43% of worlds with nothing in it, and in 71% if alphas' odds really are 2.23 times as good. It is a cheap way to drop a bad lead, not a proof of a good one.
- The self-test turns the class the wrong way round and checks the lead stops even when the look over all classes passes.
