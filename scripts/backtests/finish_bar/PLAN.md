# J115: is the player card's rest-of-season bar right, and right for every number of weeks left?

Filed Dec 31 2026 with its code, before its run. The owner, of the bar (Top 6 / 7-12 / 13-24 / 25-36 / 37+ / Missed half): "I kind of like
the rest of season bar to stay but not sure if that is accurate or been backtested."

**What is on record.** It was graded on Dec 8 (`scripts/report/build_ranges.py --grade`): 10.0 to 10.3% better than base rates, every season;
top-12 odds within 5 points. Three things weren't looked at:
1. **Weeks left.** One table covers 2 to 5 weeks left. Two weeks are far more of a coin toss than five, and "Missed half" with two left means he missed
   either one (the rule is half the weeks but at least two games).
2. **Plain points a game.** Nobody asked whether the Role Forecast picks better comparisons than his average does.
3. **This season's files.** The table was built on season files that leave out most games without a touch; this season's file has them, and so do the
   mended files of the branch `past-seasons`.

**Rows.** Every RB, WR and TE after each of Weeks 4 to the last but two, 3+ games, played in one of his team's last two weeks: the builder's own rule.
Seasons **2013 to 2025, 13 seasons** (snap counts start in 2013), the mended files. 2026 isn't read. Every season is graded by tables built without it.

**The bars compared:**
- **live**: the shipped recipe on the shipped files (2016 to 2025 but for the season graded), read as the page reads it this season;
- **mended**: the same recipe on the mended files, 2013 on;
- **ppg**: mended, but with his season's PPR points a game in the forecast's place;
- **near**: mended, but with 2 to 5 weeks left the 100 come from the same number of weeks left, one more or one less.

**Is it honest?** (live, at 2, 3, 4, 5, 6-9 and 10+ weeks left.) For top 6, top 12, top 24 and missed half: said against did in 20-point steps with 100+
player-weeks. Honest = 5 points off or less on average, and no step more than 10 off.

**Three looks (98.3% ranges, seasons drawn 4,000 times), squared error over the six parts:**
1. **mended against ppg**, all weeks. If its range lies wholly below 0 and it is better in at least 9 of 13 seasons, the Role Forecast earns its place in it. If the range lies
   wholly above 0, points a game takes it over in January. Otherwise: level, and the list says so.
2. **near against mended**, 2 to 5 weeks left. Takes its place in January if its range lies wholly below 0 and it is better in at least 9 of 13.
3. **mended against live**, all weeks. The table is rebuilt in January anyway; it goes on the mended files unless the range lies wholly above 0.

**What happens if it isn't honest at a number of weeks left:** the bar January builds (after the looks) is read the same way there. Still not honest: it isn't shown
at that number of weeks left. Nothing on the live page changes before Week 18 is over.

**Said before the run.** Honest from 4 weeks on; with 2 left too sure at the top and "Missed half" too low. Look 1 passes by a little, look 2 too, look 3 level.

**Not shown by this:** the page hides the bar for a man on IR, and the past rows hold men hurt in their last game, so "Missed half" should run high for a healthy
man; it is printed for men who played in their team's last game, not judged. Points are full PPR, not the league's.
**Where I'd look hardest for my own error:** the same man is in a row every week, so rows aren't independent (hence seasons are drawn; 13 is few).

Run: `python3 finish_bar.py OLD_ROOT NEW_ROOT` (roots with data/stats: the shipped files, the mended ones). `--selftest` first.

## Result (one run, Dec 31 2026; out/run.txt)
55,309 player-weeks, 13 seasons (2013-2025), 5,781 player-seasons, the mended files, every season graded by tables built without it.

| Weeks left | Top 6 / 12 / 24: average miss, live | Missed half: said, did (men who played last game) | January's bar |
|---|---|---|---|
| 2 | 1.1 / 1.7 / 1.9 points (48 said, 39 did at top 12) | 26, 21 | not honest: not shown |
| 3 | 0.3 / 0.7 / 0.6 | 26, 11 | honest |
| 4 | 0.2 / 0.6 / 1.5 | 26, 8 | honest |
| 5 | 0.2 / 0.8 / 1.1 | 26, 12 | honest |
| 6-9 | 0.2 / 0.1 / 0.7 | 23, 13 | honest |
| 10+ | 0.3 / 0.7 / 0.6 | 23, 14 | honest |

| Look | Difference in squared error | 98.3% range | Better in | Rule |
|---|---|---|---|---|
| 1. mended against plain points a game | -0.01052 | -0.01324 to -0.00774 | 13 of 13 | **the Role Forecast earns its place** |
| 2. near against mended, 2-5 weeks left | -0.00352 | -0.00489 to -0.00202 | 12 of 13 | **passes** |
| 3. mended against live | -0.03369 | -0.03891 to -0.02866 | 13 of 13 | **January's rebuild goes on the mended files** |

**The finish odds are right; "Missed half" isn't, by about double.** The shipped table was built on files that leave out most games without a touch, so a man who
played without one counted as missing. It is what makes the live bar fail at every number of weeks left. The mended files put it right.
**Two weeks left:** the new bar misses the rule by a tenth of a point (missed half 5.1 off on average, 5 allowed). The rule was filed, so it isn't shown there.
**My guesses:** right on look 1 (by more than "a little") and look 2; wrong on look 3 (not level) and on where the bar is honest: I put the fault at two weeks only.

**January:** `build_ranges.py` builds it this way from Dec 31 on (branch cuts-january): seasons from 2013, 10+ and 6-9 as before, 5, 4 and 3 weeks left each with a table
of its own, none for 2. It is to be run after the mended season files are in and 2026 is final, with `--grade`, and the card's sentence gets the new numbers.
