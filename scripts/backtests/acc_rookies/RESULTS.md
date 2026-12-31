# J99: results (run once, Dec 30 2026; plan and code bfc7b8e5)

Printouts: `out/part1.txt` to `part6.txt` (the run), `out/after.txt` (looked at afterwards, no verdict rests on it). Numbers are full-sample differences; the ranges are in the plan. The pages' own functions at 304e74c7, the 2.0 odds at 43db5ab4.

| Number | Does it come true? | Does it beat the simple thing? | Keep, tuck away or cut |
|---|---|---|---|
| **Statistical comps**, 791 men, classes 2014-2023, 155 hits | Loosely: with 3 of 3 comps a hit, 79% hit (39 men); with none, 9% (498). His odds already said 70% and 9% | **No.** On top of his odds one step of comps is worth x1.26 [0.95, 1.68]; with every other class to pick from, as today, x0.89; on the 2.0 odds x1.03. It adds to the bare draft slot (x1.46 [1.06, 2.02]), but not when picked from all classes | **Tuck away**, called what it is: for fun |
| **"Of the 10 closest"**, 739 men, classes 2011-2023 | Yes, roughly | **No**, and the page says so: it ranks worse than the odds, by 0.038 of AUC [95% 0.009, 0.068]. The claim is right | **Tuck away** |
| **Tier runout**, 138 real drafts, classes 2021-2023, 6,860 moments | **Yes.** "About 1" left 1.03 on average and exactly one 80% of the time; "about 2" 1.90; "0.3 to 0.7" 0.47 | **Barely.** Crossing off the next names says 1.00 where the page says about 1. Closer on the squared miss in 3 of 3 classes (the filed rule: passes), further off on the plain miss in 3 of 3 (0.32 men against 0.26) | **Tuck away.** The count is honest; the list of names already shows it |
| **"If you wait: -1,200 WR"**, 880 drafts, classes 2021-2026, 6,046 moments | **Yes**, off by about 200 of value a position, no lean to speak of | **No** by the filed rule: crossing off is off by 170, closer in 6 of 6. On the squared miss, seen afterwards, the page is closer in 6 of 6. Call it level | **Tuck away** |
| **"Costs most"** | Right 75% of the time | **No:** crossing off is right 75% too | Take the red off. Seen afterwards: right 92% when it leads by 500 or more, 65% when by less |
| **"~ value"**, classes 2020-2026 | In the right area: typically off by a factor of 1.57 (a man shown at 3,000: roughly 1,900 to 4,700), 892 of value on average | **Yes.** The slot's price is off by 1.69; the estimate is closer in 7 of 7 classes. Pairs in the right order 85.6% against 83.4%. Last class's Nth rookie for the Nth taken comes close (1.60) | **Keep.** Say how far off it runs |
| **"Cheap for his odds"**, 247 men, classes 2020-2023, 707 pairs | **Yes, with a real gap.** A year on the cheaper man of two was worth more 52% of the time when tagged, 33% when not | **Yes:** +17 points at the same gap in price [90% +5, +30], 4 of 4 classes. Price, not hits: the tagged man hit no oftener | **Keep, for gaps of 10 points or more** (J81's line, not one searched here): those ended ahead 67% of 86 times. Under 10 points 45% of 177, and the range takes in 0 (+8 points [-6, +22]) |
| **"PPG ahead of odds"** | Can't be tested: 12 men in 13 classes | - | **Cut** |
| **"± / Biggest rise / Biggest drop"**, 588 men, classes 2011-2023 | It is news. The next move goes a quarter of the way again (10 points up, then +2.6 [+1.8, +3.5]; 2.0: +1.1 [+0.5, +1.6]), and the typical move is 1.6 points | **No:** given his odds now, the last move says nothing about whether he hits (x1.04 [0.96, 1.13]; 2.0 x1.04 [0.98, 1.11]) | **Tuck away**; no buy or sell in it |
| **QB label**, 142 men, classes 2011-2023 | 12 of 27 Konami, 14 of 41 Scramble and 10 of 74 Pocket QBs had a 20+ season | **Can't tell.** On top of the draft slot a step is worth x1.86 [0.93, 3.73]; the test finds a fourfold edge only a third of the time. The odds carry his running already (R50) | **Tuck away**, as a fact |
| **"Konami QBs in Blue Chip: x of y"** | - | **Worse than the tier's own rate** (squared error 0.149 against 0.127, clear of 0) | **Cut** |
| **"Best 2 yrs avg (tier)"**, 1,030 men | True of the tier | **No:** as a guess at his own best two it is off by a little more than a line on his draft slot, closer in 3 of 13 classes | **Tuck away** |

## Why the odds keep going (seen afterwards)
Part of it is missed games: they come in runs (62% of men who missed one missed the next), and each one lowers his share of games. Played both games: still +2.1 for each 10. It is small: a typical move of 1.6 points is followed by 0.4.

## After January
The comps stay on the facts file and were tried on the 2.0 odds. The runout will count the 2.0 tiers; the same test without any model (the board's first 24 names, 2021-2026) reads the same way, "about 1" was 1.05. The value parts read no model. "Cheap for his odds" was tested on today's odds; the 2.0 odds passed the same idea in J81.

## Slips
- **A wrong hit in the 2.0 lines of part 5.** The printed "does he hit" and "Biggest rise / drop" lines read the fourth season alone in place of the best two of Years 2-4. No verdict used them. The right ones are in `out/after.txt` (said 39%, 40% hit; said 34%, 31% hit), the code is mended, and `check.py` now counts the 2.0 hits against that lab's own totals.
- **Before filing,** two rows of the class of 2025 (odds and rookie points) were seen while reading a file's layout. Nothing used them.
- Part 1's printout was committed before parts 2 to 6 ran, because the run guard wants a clean folder. No code changed in between.

## Where I'd look hardest for my own error
1. **"Cheap for his odds" is the one I trust least:** four classes, prices that are expert ranks and not trades, and draft-day odds whose form was chosen with these classes in view. Experts who read the same games late would flatter it (J81's point 6 asks that; this test doesn't).
2. **The miss I filed decides part 2.** The page shows an average, and an average looks better squared, a whole count plain. Both are given.
3. **Real drafts of the first weeks are missing** (556 of 1,436): no list was saved right after some NFL drafts. That is when most rooms draft.
4. **The estimate got his real pick.** Before the NFL draft the page only has a big-board place, so it is further off then than 1.57.
