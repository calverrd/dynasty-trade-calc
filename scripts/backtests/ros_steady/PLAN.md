# The Cheat Sheet's chance to play moves with no news (J31): several fits in place of one (Dec 28 2026)

Filed with its code before the first run (CLAUDE.md rule 10). Owner, Dec 28, on JANUARY_PROCESS section 14's "now, with his yes" row: "fix these". Builder: Opus 5.6. Checker:
Fable 5.2, who reads this before the run. The test is the one NOTES J31 filed on Dec 23: "the average of several fits on random draws of the training rows against today's single
fit, on the seasons and folds of scripts/backtests/ros_tags/PLAN.md: error no worse, and how far a number still moves when one player is left out."

## What is wrong
`_avail` in scripts/proj/ros_model.py is one boosted fit a position. A hair's change in its training data sends it down another path: between two builds on Dec 22-23 with no new
stat the chance to play moved 1.1 points on average and 7.4 at most (NOTES J31).

## The one candidate
**20 fits a position, each on a random half of the player-seasons, averaged.** Everything else is as it is: 150 trees, rate 0.05, 40 a leaf, the inputs, the weights in
ros_coef.json, the tag step, points a game. Which half: one bit a fit from the MD5 of "player id|season", so the draw depends on the player and nothing else. Leaving one man out, or
a new row, touches only the fits he is in, and the same data always gives the same answer. 20 and one half are my choices, no source: enough to divide the wobble by three or four,
few enough to run in a minute or two in the Tuesday build. No other count or share is tried.

## Data and window
- ros_tags/PLAN.md's own: nflverse stats and ffopportunity, after Weeks 4, 6, 8, 10, 12, 14; each season predicted by fits on earlier ones; 2018 is the first predicted (no
  step 2 weights yet, not graded), **2019-2025 graded, 7 seasons**; top 30 QB, 60 RB, 72 WR, 30 TE by PPR points a game, 2+ games.
- Trained from 2016, not 2011: the live model reads 2015 on (`FIRST`), and this test changes one thing, how the fit is done, against the live fit. Whether it should read back to
  2011 is a separate question with its own weights to refit; it goes on January's list and is not answered here.
- Step 2's weights are the single fit's, from earlier seasons, for both sides: ros_coef.json does not change if this ships.
- Graded without injury tags. The tag step comes after and is the same for both.
- 2026 isn't graded: it has been printed before, and it isn't finished. Weeks 1-15 are read as inputs for the movement test only; the script stops on a later row.

## Rules (all three, or today's stays)
Rules 1 and 2 are graded on the numbers the sheet shows for a player with no tag: the chance after step 2 and the no-tag line, the points after step 2 and their scale, all from
ros_coef.json, the same on both sides. That file was fit on 2018-2025 with the single fit in it, so if it leans, it leans toward today's.
1. **Miss no worse.** Average absolute gap to actual PPR points per team game left through Week 17: at most 0.005 higher over the seven seasons together (ros_tags rule 2's own margin).
2. **Chance no worse.** Mean squared gap between the chance and the share of games he played: not higher over the seven together.
3. **It holds still.** On the site's own numbers (`project()`, 2026 after Week 15), the average move and the largest move at most half of the single fit's, in **both** of these:
   (a) one past player-season left out, five fixed draws (impact_ros.py's three and two more), each move averaged over the five. Close to certain by construction: a man is in half the fits;
   (b) every training row changed by a hair: targets a game times 1 + a billionth (impact_ros.py's own), so all 20 fits can move. This is the harder one.

Also printed: rules 1 and 2 on step 2's chance and raw points, before the sheet's last lines; each season, each position, bootstrap ranges by player, how far the numbers on the sheet move on the day it changes, seconds to fit. They decide nothing.

## Checks built in (rule 4)
The candidate must differ from the single fit on every position; the 20 halves must be near half and unlike each other (no pair of fits agreeing on more than 60% or fewer than
40% of player-seasons); leaving a man out must change only fits he was in; each of the five draws, and the hair, must move the single fit, or the test is empty. The movement test runs first, so an empty one stops the run before
anything is graded.

## Where I'd look hardest for my own error
- Averages of fits on half the data are flatter: chances pull toward the middle, and the step 2 weights were fit to a single fit's wider ones. Rules 1 and 2 would show it.
- Five draws, one player each: a small sample of "nothing changed". The real trigger was GitHub's copy of an old season, which can move more than one row.
- One player counts at up to six cutoffs, so rows aren't independent.
- The early folds are hard on the candidate: a QB half has about 250 rows in the 2018 fold, against ten seasons on the site. That leans toward today's.

## Changed before the first run (Dec 28 2026, Fable's read: "fix first")
Nothing had been graded. Rules 1 and 2 moved from step 2's numbers to the sheet's own; rule 3 (b) added; each draw is checked by itself, not their average. In the code: the output folder is made first, and the fits are sent to two
worker processes a season at a time, to spare memory.
**The start year is the owner's to change** (Fable's point, rule 5): the expected-stats files go back to 2010, so 2011 could be read. J69 in JANUARY_PROCESS section 14.
Trial run before the first real one (rule 10): the whole script with 2 fits in place of 20 and every player's results shuffled among the others. It ran to the end; its numbers mean nothing.
