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
4. **Someone the original page shows isn't on 2.0,** other than a class held back on purpose (2024, today). In January nobody may be missing.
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
