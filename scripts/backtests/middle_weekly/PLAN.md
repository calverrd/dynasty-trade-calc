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
