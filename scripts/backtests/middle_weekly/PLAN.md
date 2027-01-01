# J134: the weekly number's middle, for a contest scored on points off

Filed Dec 31 2026 with its code, before any middle is fit.

**Where it comes from.** The scoreboard (scoreboard/weekly.txt, an hour earlier) has our weekly number ahead of Sleeper's in putting players in order, in squared error, and ahead of the experts on everything. On the plain miss, points off, it is level with Sleeper's (4.22 each) and worse at running back (4.36 against 4.30, 4 of 4 seasons). That was seen before this was written.
**Why, probably.** Our number is an average, fit to squared error. Most weeks are under a player's average and a few are far over: 61 to 63 in 100 games by backs, receivers and tight ends finish under our number. The guess with the fewest points off is the middle, which sits lower. Sleeper's leans low at back. So this may be the yardstick and not the forecast.
**What it is for.** A contest or a comparison scored on points off. **The page keeps its average:** a lineup's total is the sum of its players' averages, and nobody's order changes here, so no start, sit, tag or value can move. If the owner enters the weekly numbers anywhere, this says which number to send.

**The form.** One straight line a position, middle = a + b x our number, never under 0, by least absolute error on the seasons before (out-of-fold rows, proj_dec28's `season`, 2022 on). The same is done to Sleeper's number, so that the two are compared middle against middle: that is the fair question of who knows more. Nothing else is tried.

**Two parts.**
1. **A rehearsal on 2023, 2024 and 2025** (each by lines from the seasons before it; 2022 only trains). These seasons are long used up, so this can't pass anything. It shows whether the idea does what it says, and how often Weeks 16-18 alone would show it.
2. **The exam: 2026 Weeks 16-18,** once final, lines fit on 2022-2025, run once in January (`lab.py --jan ROWS.pkl`, rows by the same `season` with 2026's weeks in). Passes if our middle has fewer points off than (a) our average and (b) Sleeper's number, each with its 90% range (week and player clusters, the wider) below 0. Our middle against Sleeper's middle is printed, no rule.
   Until then the answer for a contest on points off is "send the middle, tested only on seasons we already knew".

**Where I'd look hardest for my own error.** The line is fit on games a man played; a man ruled out after the number was made isn't in the rows, for either side. Three weeks may be too few (the rehearsal prints how often they would do). Rows are the games Sleeper projected.

## The rehearsal (Dec 31 2026, one run; `out/rehearse.txt`)

2023-2025, 17,225 player-games, each season by lines from the seasons before. Points off:

| | our middle | our average | Sleeper's number | Sleeper's middle |
|---|---|---|---|---|
| All four | 4.09 | 4.23 | 4.22 | 4.15 |
| QB | 6.05 | 6.01 | 6.05 | 6.14 |
| RB | 4.18 | 4.33 | 4.28 | 4.22 |
| WR | 4.14 | 4.33 | 4.34 | 4.21 |
| TE | 3.09 | 3.20 | 3.21 | 3.14 |

It does what it says. Our middle is 0.14 closer than Sleeper's number [90% 0.11, 0.16] and, middle against middle, 0.06 closer [0.05, 0.07], at every position. So on points off ours does know more; the tie came from sending an average. Quarterbacks need nothing: their average is their middle (51 in 100 finish under it) and the line makes them a hair worse.
The lines on 2022-2025: a back 1.1 off, a receiver 1.15 off and 3%, a tight end 0.7 off and 5%, a quarterback 0.2 off and 1%.
Three weeks of these seasons, picked at random, show both (a) and (b) 170 times in 200. The exam is 2026 Weeks 16-18 in January, with the quarterbacks' line in, as filed.

## After the checker's read (Dec 31 2026), before any 2026 week after 15 is in
- **The rows for January are built by `jan_rows.py`, filed now.** `proj_dec28/cons.py` stopped 2026 at Week 15, so the plan's "rows by the same `season`" would have held none of the exam. Its stop is a name now (`W26`, 15 as before) and `jan_rows.py` is the only file that moves it.
- **What counts as whole:** all three weeks over in the schedule file, and every team that played in one has rows in it. The old check (three weeks, 600 rows) would have passed with a week missing.
- "Nobody's order changes" holds inside a position. Across positions each has its own line: of pairs of a back, receiver or tight end within 2 points of each other, about 1 in 12 swap. So the page keeps its average for lineups on that ground too; the middles of a lineup also add up about 10 points short.
- (b) sets our middle against Sleeper's average. Whether ours knows more rests on middle against middle, which has no rule: 0.06 in the rehearsal.
