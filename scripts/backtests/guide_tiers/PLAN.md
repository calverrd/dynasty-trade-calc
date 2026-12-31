# J93: does drafting by tiers help? (the draft guide, part 5)

Filed Dec 30 2026 with its code (`lab.py`, `look.c`), before its run. For the redraft guide only: nothing on the dynasty site reads it, and nothing on the live redraft site changes from it.

## Why
The guide's mock-up tells the reader "When a tier is about to run out, take from it. When it's deep, wait." Nobody has tested that. The live draft board shows "what waiting costs" by position, from tested odds of who will still be there, but whether acting on it helps wasn't tested either. The guide's next parts, the plan by round and the one-page sheet, lean on both.

## The rules
Our team picks from the tab's order (price moved by the call, at most a round), as in `simulate.py`'s draft plans. Each rule may only choose between **the next man at each position who is within a round of the top of the order**, so it never reaches further than the calls do.
1. **Tiers.** If a man's tier at his position is more likely than not to be empty at our next pick, it's running out. Take from the one with the biggest step down to its next tier; if none is running out, take the next man in the order. Tiers are the page's own (`engines/preseason.js`).
2. **What waiting costs.** Take the position whose best man left loses the most points a week between this pick and our next (`engines/availability.js` waitCost, with its odds, fitted on 1,625 real drafts).
3. *A coin* between the same men: no rule, it shows what straying costs by itself.

## Who and what
J87's rows: **2012-2026 (15 seasons; prices start in 2012)**, 2026 Weeks 1-15; the tab's two league shapes (12 teams, PPR, one flex; 10 teams, half PPR, three flexes); 200 drafts from each slot; the other teams draft by ADP with 18% noise; the season is played with real weekly scores. Calls and price curves come from the other 14 seasons, as for the tab's draft plans.

**A rule is "better"** if the average of the two shapes is above taking the next man with its whole 95% range over the seasons (two rules, 90% between them), and above 0 in both shapes; **"worse"** if the range is all below 0; otherwise **"about level"**.

What the guide does with it:
- better: the sentence stays, with the number.
- about level, or worse: the sentence goes. Tiers stay on the page as a picture of where the drops are, and the guide says to take the next man in the order.
- the live draft board's "what waiting costs" line is a fact, not advice; if rule 2 is worse, its wording goes on the redraft list for a look.

Report only: the same with calls from earlier seasons only, 2016-2026.

## Self-tests, before the run
`--selftest`: rule 0 gives the original simulator's numbers to the last digit; tiers and odds are the page's own (checked against the two engines); a second copy of the rules in Python picks the same man in every one of 1,836 picks; the rules change 18% and 22% of picks; the word comes out right on planted results.
`--power` (out/power.txt), 8 made-up worlds in which every price is right on average: tiers -1.08 a week, waiting -0.38, a coin -1.88. **So even where the prices are right these rules lose a little:** the order already prices the drops in, and straying from it costs. A range is about 1 to 1.4 points either way, so only a big gain or loss can be told from none.

## Where I'd look hardest for my own error
- **One shape of the rule each.** "Within a round" and "more likely than not" are my choices (NUMBERS N303); a person would also look at what he already has.
- **The odds are from real rooms, the simulated teams draft with a flat 18% noise.** The rule may be a little too sure or too shy about who will be left.
- The same 15 seasons have been read by J87, J89, J90, J91 and the tab's draft plans.
- Year-to-year swings are big: "about level" isn't "the same".

## Files
`look.c` (the tab's `draft_sim.c` with the rules added), `lab.py --selftest`, `--power`, `--run` once: `out/lab.txt`.

## Result (run once, Dec 30 2026, on 95ed77a2; out/lab.txt)
**About level, both rules, in both views.** Points a week against taking the next man in the order, both shapes together:
- **Tiers +0.71** [95% -0.94, +2.36]; from earlier seasons only, 2016-2026, **-0.29** [-1.87, +1.29].
- **What waiting costs +0.50** [-0.80, +1.81]; from earlier seasons only -0.03 [-1.93, +1.86].
- A coin between the same men -0.76 [-1.81, +0.30] and -1.86 [-3.38, -0.34]. So the two rules know something a coin doesn't, but not more than the order already does.

**What the guide does:** the sentence "When a tier is about to run out, take from it" goes, as filed. Tiers stay as a picture. The plan by round goes by the order: who is likely to be there at your picks, and who the next man would be. The draft board's "what waiting costs" line can stay as the fact it is.

**Checked (Fable, Dec 30 2026: READY).** The run came out again to the digit. Two runs of the checker's own: with hindsight the same choices could gain 9.8 a week [8.2, 11.4], so there was room to find something; and letting the rules look past the round comes out the same (+0.31 and +0.44).
