# J86. The weekly low and high ends, second repair (filed Dec 30 2026, with lab.py and check.py, before any real result)

**What's wrong today.** Every projection shows a range that should hold three weeks in five, with one in five under it and one in five over. Counting every week he was on the field (part X and Y, 2023-2025, and Dec 28's recheck):
- 27.8% of weeks finish under the low end, most of it players shown under 5 points: tight ends 34%, receivers 28%. The models only learned from weeks he got the ball, and a week on the field without a touch is a 0.
- 23 to 25% of quarterbacks' and tight ends' weeks finish over the high end.

The first repair (J60, form C) came closer and missed its own rule at two low ends, on floors a hair above 0. Fable said how to score a second try (D24-05, D24-06). This is that try, in its two jobs.

## The two forms, one look each
1. **RB, WR, TE.** Keep today's three models as his range for a week he gets the ball. Add one small model for the chance that he gets none (the same inputs, the builder's own tree settings), put right by position from earlier seasons. The low, middle and high end of all his weeks are read off the two together; nothing
   is fit for that step. Then the high end is moved by one factor a position, learned on earlier seasons.
2. **QB.** The models taught on every game he was on the field for, and both ends moved by one factor each (part Y's form C, which already fit quarterbacks: 20-21% / 22-23%).

The number itself doesn't change. The middle of the range does, for players who are often blanked.

## The rule (NUMBERS N287), read once after Week 18
2023-2026, every season by models taught on the seasons before it (2022 only sets the factors), around the number the page shows now. **Each form passes only if all four hold:**
1. **Range error** (how far results fall from the three points, the headline) lower than today's, its 97.5% range by redrawing players wholly below 0.
2. **Every end fits at each of its positions:** ends and results rounded to a tenth, at most 23% of weeks past the end, at least 17% at or past it.
3. **At 8 points and up** the range error isn't worse with its range wholly above 0. Those are the players people start.
4. **2026 Weeks 16 to 18,** which nobody has scored: range error not higher than today's. At quarterback it's printed only: about 90 games.

By shown points (under 5, 5 to 8, 8 and up) everything is printed, no rule hangs on it.
**If a form passes** it goes to the owner with the refit, and the page's words change with it: "in weeks he plays", and a low end of 0 can't promise "1 in 5 weeks below". If it doesn't, the ranges stay and N227's line stays.
**The window:** range models learn from 2021 (N135) and the shown number of today's kind starts in 2022, because experts' ranks start in 2020. Those are data limits; the 2011 floor isn't in play.

## The trial (trial.txt; made-up results on the real players and numbers of 2021 to 2026 Week 15)
- Results drawn from today's ends: nothing passes. Results drawn with blank weeks: the new form passes at RB, WR and TE. With a third more spread above for quarterbacks, QB passes.
- **One thing was changed because of it, before any real result:** the trial also prints how often men really were blanked, and the blank model said 23% at tight end where it was 17%. It's taught with our own number and asked with the shown one. So its odds are now put right by position from earlier seasons, as the ends are.

## Counted
Two looks of the year they're scored in (2027's eight, weekly projections).

## Where I'd look hardest for my own error
1. **2023 to 2025 and 2026 to Week 15 have been read before** for these two faults, and form 1 was designed knowing them. Only Weeks 16 to 18 are fresh: about 900 weeks outside quarterback.
2. **"On the field" is known after the game.** Right for scoring; the page must say "weeks he plays".
3. **A straight line from 0 to the low end** inside the weeks he gets the ball is an assumption. A look at 1 to 3 points shows if it's wrong: the "under 5" row.
4. **The lab's rows need the rebuilt lab of January** (`--rows`). `proj_dec28/cons.py` drops 2026 past Week 15; `rows()` hides the week from it and puts it back, and the shown numbers come out the same to the last digit on Weeks 1 to 15. `sk.py` under it stopped past Week 15 too: since Dec 30 it reads to Week 18
   by itself once `RAW_DIR` holds the whole final season (`season_final.last_week`), so nothing has to be edited after the results are in.
5. **Rule 1 carries the test** (Fable, Dec 30). A low end shown as 0.0 can't fail rule 2, since weeks at 0 count as "at" it; rule 4 is a sign on about 900 weeks.

**What stops a second or an early run (added Dec 30 after Fable's read, before any real result):** `--real ROWS RAW` needs every 2026 game scored and both teams of each in RAW's season files, committed code, and rows that reach Week 18; it stamps the printout and writes `real.txt`, once.
