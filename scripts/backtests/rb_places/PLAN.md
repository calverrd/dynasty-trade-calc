# J118: a back by where his points come from (catches, long runs, runs near the goal line)

Filed Dec 31 2026, before the first run, with the code that scores it (`rb_places.py`).

**The owner's question (Dec 31 2026), with an analyst's public picture:** "Not sure if this helps with our projections." The picture splits 41 backs' full-PPR points a game this season into receiving, long runs and runs from
inside the 10. No number of theirs is used here or written down.

**What is new for us.** The projection already reads a back's expected points from every carry and target (so a goal-line carry and a catch count for what they are usually worth), his recent scoring and the market. Whether the
MIX of what he has scored so far says anything on top has not been tested: a point from a 60-yard run may be worth less next week than a point from catches.

**The parts.** From the play-by-play, for players listed at RB, regular season: **catches** (1 a catch, 0.1 a yard, 6 a touchdown), **near the goal line** (carries that start inside the opponent's 10), **long runs** (other carries of
10+ yards, all of their points; the picture doesn't say its own cut, so 10 is ours, the usual one) and **other runs**. Fumbles and two-point tries are left out. Per game he had a carry or a target in.

**Part A, what a point of each kind is worth later the same season (a fact, no rule).** 2011-2025 (15 seasons), backs with 5+ games and 6+ points a game in Weeks 1-9 and 4+ games in Weeks 10 on. (1) How well each part repeats from the
first stretch to the second (correlation). (2) His points a game in Weeks 10 on against the four parts in Weeks 1-9 together, each season centred: the worth of one point of each, with a 95% range by bootstrap over seasons, and the
gap between catches and long runs.

**Part B, does it help the shown number.** As J116 and J117: the shown number as built for January, fit on earlier seasons only, 2022-2025, Weeks 2 on, backs shown 6+. **miss = a + b1 x catches + b2 x long runs + b3 x near the goal line**,
each a game so far this season, pulled 4 games toward the average back's here (P3's pull). Against miss = a alone; fit on the other three seasons; squared error. **Passes** if the range of the difference is below zero (bootstrap over
season-weeks, 3,000 draws), all 4 seasons are lower, and 2026 Weeks 1-15 (a used veto) isn't higher. **One test (k = 1), counted with J116's and J117's 7 of this morning on the same rows as a family of 8:** 1 - 0.05 / 8 = 99.375%. A
pass goes to January's list; nothing on the site changes before then. No second form on these seasons if it fails.
Beside it, no rule: what the shown number said and what happened for the quarter of rows with the most of each part, and the least.

**Self-tests first:** a planted effect is found, shuffled numbers don't pass, a later game doesn't touch an earlier week, the parts add up to backs' own rushing and receiving points in the weekly file (2024, within 0.5%), every
part changes some number by more than 0.05, and a missing season stops it.

**Where I'd look hardest for my own error:** the 10-yard cut; a back's games without a carry or a target aren't counted; the four parts go together (a good offense lifts them all), so each worth is "of two backs level on the rest".

## Result (Dec 31 2026, one run; `out/run.txt`)

**It doesn't help the projection. Nothing changes.**

- Part B, on the shown number, 2022-2025, 3,090 backs' games: squared error +0.1912 [99.375% +0.0295, +0.3422] (point difference; range by bootstrap), so worse, and lower in 0 of 4 seasons; 2026 Weeks 1-15 -0.0405 (637 rows).
  Beside it, the quarter of games by the backs with the most of each part: catches shown 14.73, did 14.83; long runs 14.79 and 14.78; near the goal line 14.21 and 14.29 (773 rows each). No second form on these seasons.
- Part A, 2011-2025, 697 backs' seasons in 15 seasons: one point a game of it in Weeks 1-9 is worth, in points a game from Week 10 on, catches +0.70 [95% +0.59, +0.81], long runs +0.67 [+0.45, +0.89], near the goal line +0.32
  [+0.13, +0.49], other runs +1.45 [+1.15, +1.74] (they stand for his carries). They repeat at 0.63, 0.48, 0.38 and 0.65. Catches less long runs: +0.03 [-0.22, +0.28], so long runs don't fade faster than catches.
