# J144: when the two price lists disagree, which one moves?

Filed Jan 1 2027 with its code, before the gap is put beside any later price. Builder: Opus 5.6. The owner, Dec 31: "If we left other things around it untested, test those things." Three things on the page say KeepTradeCut and FantasyCalc are far apart on a player (Trade Chart, player card, Trade Calc); whether that says anything about what comes next was on record as never tested (ACCURACY.md).

**Data.** `data/signal-log`, both superflex prices of some 200 players, a file a day since Nov 27 2026. Under six weeks of one season: a first look, no more. That is the data's limit; no earlier FantasyCalc prices were saved.

**Measure.** Day by day, his gap = log(KeepTradeCut) less what a smooth line through that day's players (log, log squared, position) says for his FantasyCalc price. Players worth 1,000 or more on both.
Fourteen days on: how far did each price move, against the day's line too (a list that rises as a whole isn't moving toward the other). The gap is read two to five days before the start, so a one-day wobble can't look like a move back.

**One look.** Slope of each list's 14-day move on the gap: KeepTradeCut's (under 0 = it comes toward FantasyCalc) and FantasyCalc's (over 0 = it comes toward KeepTradeCut). 97.5% ranges, drawing players. **Shown** = its range leaves out 0, and the same sign for start days in the first half and in the second. Said in plain words: of a 20% gap, how much is gone after two weeks, and who closed it.

**What ships.** Words at most: a line beside the gap, after Week 18, if one list is shown to follow the other. No price, tag or call changes.

**Hand-set numbers (N332).** 14 days, 1,000, two to five days back. No other tried.

**Where I'd look hardest for my own error.** (1) Two or three separate fortnights, all in season: news hits both lists, one a day sooner; that is "who is faster", not "who is right". (2) The site copies FantasyCalc at most every few hours and KeepTradeCut daily: a day's lag either way. (3) 200 players the log follows, not all.

**Result (one run, Jan 1 2027; out/run.txt): not shown, either list.** 35 days, 19 start days, 110 players worth 1,000 or more on both. The middle gap is 4%; 20% or more apart: 2 rows in 100. In 14 days FantasyCalc moved 0.213 of the gap toward KeepTradeCut [97.5% -0.035, +0.477], KeepTradeCut 0.035 away from FantasyCalc [-0.067, +0.152]. So nothing is said on the page about who follows whom. It can be asked once more when a year of days is on file (Nov 2027), same form.
