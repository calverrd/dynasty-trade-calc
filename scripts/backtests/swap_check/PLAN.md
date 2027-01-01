# J85. The 2.0 pages beside the pages they replace (filed Dec 30 2026, with lab.py and check.py, before any run)

**The question.** The owner decided on Dec 28 that Rookies 2.0 and Prospects 2.0 replace the original pages in January, after a double check. This is that check: the same men, the same weeks, both pages, on the numbers a reader sees.
**It picks nothing and fits nothing.** It says whether something is wrong enough that the swap should wait. It is not a contest 2.0 has to win: the case for 2.0 is one meaning on every page (a best two seasons, averaged), and that was the owner's call.

## What is compared
- **Rookies:** classes 2011 to 2022 today, the classes with a finished Year 4; in January 2023 too. Men both pages have odds for (the original starts at 2 games played, tight ends at 2013). After each of team games 4 to 15, every game counting the same, and at the season's end.
- **Prospects:** classes 2011 to 2023 today; in January 2024 too. Drafted men. 2.0 by the order its page opens on, the original by its odds.
- **Order:** of two men in one class and position, is the one who did better rated higher? Pairs count by the points between them. Beside draft order.
- **On both pages' own ground,** so that neither is favoured by the question. Rookies: best two of Years 2-4 averaged (2.0), best single season of Years 2-3 (original). Prospects: best two of Years 1-3 (2.0), best season so far (original); Years 2-4 is printed as well, so
  that the two 2.0 pages can be read on the same years. Quarterbacks: the best one season instead of two.
- **Do the odds come in as said:** each page on the label it claims, in five bands.
- Every class is held out by both pages. Each page's odds come from its own file; 2.0's weekly odds from the lab's file before rounding, checked row by row against the page.

## What stops the swap
Any one of these sends that position, or that page, to the owner with "keep the original there" as a choice. Otherwise it goes ahead.
1. **2.0's order is behind the original's** at a position: behind on both targets, and on one of them further than luck does 1 time in 200 (N285 `STOP`).
2. **2.0's order is behind draft order,** the same way.
3. **2.0's odds of 70% and more don't come in as said,** all four positions together: a count that right odds would miss by as much less than 1 time in 20.
4. **Someone the original page shows isn't on 2.0,** other than a class held back on purpose (2024, today). In January nobody may be missing: a run whose file is called `january...` stops on any class still held back.
5. **The second build disagrees** (Fable, January step 5): any rookie or prospect more than 1 point apart at the main mark. Not in this file.

A lead that isn't shown doesn't stop it, either way. **No refitting to make a stop go away and running again on the same classes.** A mend goes to the owner with the stop beside it.

## What it can see
- The run ends with it: how often stops 1 and 2 fire when neither page is better (each class's leads turned round at random), and how much worse 2.0 would have to be before they do.
- On made-up pages: they fire by luck in 7 of 100 tries on the rookie side, and nearly always once 2.0's odds are a little noisier than the original's.
- **The rule was changed once before any real run.** The first draft cut on 95% ranges by redrawing classes. On made-up pages that fired by luck in 57 of 100 tries: too few classes for such ranges. The ranges are still printed, for reading.

## When
- **Today, once, on the finished classes.** They have been read many times, and both 2.0 pages were built on them, so this flatters 2.0 a little. It is run now so that a problem shows while there is time.
- **In January, once, after the refit** (JANUARY_PLAN step 5): `python3 lab.py --run january.txt`. One class more on each page. The new class is a small part of it: about one in 13.

## Where I'd look hardest for my own error
1. **2.0 was built on these classes and the original's inputs were picked on them too.** Held out by class isn't the same as unseen.
2. **Stop 3 is about few men.** Bands at 70% and more hold a few dozen; a page that says 85% and gets 70% could pass.
3. **"Best season so far" is still open for young classes,** for both pages alike.
4. **A man with fewer than two rookie games isn't in the rookie comparison,** because the original has no odds for him. 2.0 does, and nothing here grades those.

## Result on the finished classes (Dec 30 2026, today.txt; filed in c5ccb31a)
**No stop fired.** 2.0 is level with the page it replaces or ahead of it at every position, with one lean the other way: quarterbacks during the season.

| Rookies, classes 2011-2022, pairs in the right order on Years 2-4 | 2.0 | Original | Draft order | 2.0 minus original, 95% range |
|---|---|---|---|---|
| WR (284), Games 4 to 15 / season's end | 87.1 / 88.7 | 86.3 / 88.2 | 77.8 / 79.1 | +0.8 [+0.1, +1.7] / +0.5 [-0.8, +1.7] |
| RB (208) | 84.4 / 85.9 | 83.4 / 83.6 | 80.1 / 79.7 | +1.0 [-0.4, +2.4] / +2.3 [+0.6, +4.2] |
| TE (106, from 2013) | 80.5 / 80.6 | 79.2 / 79.7 | 76.9 / 76.9 | +1.3 [-7.0, +8.7] / +0.9 [-5.1, +8.0] |
| QB (75) | 81.6 / 87.4 | 84.0 / 87.4 | 69.6 / 75.2 | -2.4 [-9.6, +4.8] / 0.0 [-4.6, +5.9] |

- **On the original's own target** (best season of Years 2-3) the picture is the same: WR +0.8 / +0.6, RB +1.1 / +2.5, TE -0.3 / -0.3, QB -3.2 / -0.2.
- **Quarterbacks during the season:** 2.0 holds a quarterback at his draft-day odds until his 12th game (the owner's choice), the original moves him from his 4th. Luck puts 2.0 that far behind about 1 time in 4, so it isn't shown. January's read of the class of 2024 prints both starts
  (`rookies_v2/PLAN.md`, Amendment 14).
- **The highest odds:** at 70% and more, 2.0 said 82% and 77% did (27 of 35). The original said 85% and 71% did (27 of 38), which luck does about 1 time in 25.
- **Prospects, classes 2011-2023, 2.0 by its page's sort:** receivers 85.0% of pairs against the original's 83.5% and draft order's 84.1% (+1.5 [+0.7, +2.3] and +0.9 [0.0, +1.6]). That is on the inputs of Dec 30; with the college seasons counted right the lead on draft order is +0.4 and not clear (`../inputs_check/HELD.md`), and this is run again after the refit. Backs, tight ends and quarterbacks are the original's order to within 0.2.
  This replaces the older line that Prospects 2.0 puts hits in order slightly worse: that was before the page changed its sort (Dec 29).
- **What it can see:** neither page better, a stop still fires in 16% of tries, both pages counted. 2.0 made worse by 3.5 pairs in 100 at the season's end is caught 20 times in 20; worse by 0.4 is not caught.
- **Mended after the first printout, which had the same numbers everywhere else:** stop 4 listed 171 prospects of 2027 that neither page has odds for (they are on no mock board), and it didn't know that Prospects 2.0 also holds back the class of 2024. It now counts only men the original has odds for.
  The original does list those 171 as Pending, without odds; Prospects 2.0 leaves them out. That is something the swap would lose (JANUARY_PLAN step 5).
- Not checked by anyone else yet. Fable reads it with JANUARY_PLAN.
