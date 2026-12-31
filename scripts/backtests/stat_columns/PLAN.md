# J112: which of the Stats tab's columns say anything about the weeks ahead?

Filed Dec 31 2026 with its code, before its run. The owner: "Those are the kinds of things we need to be catching. There are a lot of
things that I don't know of they are actually accurate" and "We probably need to simplify some of the data we are showing." The box-score
columns are facts, so nothing is wrong with them. The question is which of them tell a reader more than points a game already does.

**Rows.** The site's own season files, 2011 to 2025 (the mended ones of `past-seasons`, where a game counts once he plays a snap; 2011 and
2012 have no snap counts, so a game there is a week with a stat). Weeks 1 to 17. After Weeks 4, 8 and 12: QB, RB, WR and TE with 3+
games so far and 3+ after, at 5+ points a game so far. Full PPR. Target: points a game after the cutoff.

**Each column, per position, as the page shows it** (a game, not a total): QB 9, RB 11, WR and TE 14 each, 48 in all. Counts a game;
Snap%, Rush%, Tgt%, AY% and WOPR as averages of his games; aDOT, Y/Tgt, TPRR, YPRR and Tgt/Snap from the sums, 0 without a target. Snap
columns start in 2013 and route columns in 2016 (no data before).

**One look a column.** A straight line on points a game and the column, against points a game alone, on the same rows, fitted per position
on earlier seasons only, three or more of them. Score: average miss. A column **adds something** when the miss is smaller by 3.3 standard
errors (about 1 in 1,000 each way, for 48 columns; players drawn 1,000 times, all of a man's rows together) and it is better in two
seasons of three.

**What comes of it.** An order, by position, for what the page puts in front and what it tucks away. It feeds no model: the weekly
projections and the Role Forecast already read most of these, and re-fitting those has had its looks (REGISTER.md). No column is dropped
for failing: a fact can be worth reading. The owner decides.

**Said before the run.** xFP/G is already known to add (J111, run today on nearly the same rows with another count of games), so it is here
as the yardstick, not as a find. I expect the shares and counts of chances to add and yards, touchdowns, aDOT and Y/Tgt not to.

## Result (Dec 31, one run; out/run.txt, out/columns.csv)

8,907 rows, 1,102 players, 2011 to 2025. Points a game alone misses by 3.26 (QB), 3.41 (RB; 3.45 on the rows with snap counts), 3.27 (WR), 2.77 (TE).

| | Adds, by the rule | Close | Next to nothing |
|---|---|---|---|
| RB | Snap% (miss 3.3% smaller), Rush% (2.8%) | Car, xFP/G, Ru TD | Tgt%, Tgt, Rec, Re Yd |
| WR | Tgt% (3.1%), WOPR (2.8%), xFP/G (2.5%), Tgt (2.2%), Re TD (1.8%), AY% (1.4%) | Snap%, Rec, Y/Tgt, TPRR | aDOT, YPRR, Tgt/Snap |
| TE | Tgt% (4.1%) | xFP/G, WOPR, Re TD, Snap%, Tgt, Rec | aDOT, YPRR, TPRR, Tgt/Snap |
| QB | none | none | all nine, 0.4% at best |

- **In plain points** (signs.py, printed after the run, no rule on it): of two backs with the same points a game, one from the top quarter
  in snap share went on to score 2.5 points a game more than one from the bottom quarter. Two receivers, by target share: 2.2 more. Two
  tight ends: 2.2 more.
- **Touchdowns count against him.** Of two receivers with the same points a game, the one who got there on more touchdowns scored 1.6 less
  afterwards; tight ends 2.3 less, backs (rushing) 1.6 less. An early reader matched men within a point and a half instead: 1.3 less for receivers, 1.2 for backs. Say "about a point and a half less".
  (The other two came out the same his way: snap share +2.5, target share +2.2.)
- **Tgt% does WOPR's job** at both positions, a little better, and a reader knows what it means. The accuracy list already has WOPR as a cut.
- **At quarterback no column cleared the bar.** xFP leans the right way (the reader's quarters differ by 1.2 [0.4, 2.0]); it isn't shown.
- Tight ends have a third of the receivers' rows, so more of theirs land in "close". The order is the same as the receivers'.
- What it doesn't say: anything about a man who stops playing (fewer than three more games, not graded), about next season, or about men under 5 points a game.
- **Where I'd look hardest for my own error:** 48 columns share the same men and seasons, so they stand or fall partly together, and
  WOPR, Tgt, Tgt% and AY% are nearly one number four times. Route columns have only seven graded seasons. Points a game here is
  full PPR at every position.
