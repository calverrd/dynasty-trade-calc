# Schedule Edge v2: one fitted matchup rating in place of raw points allowed (frozen Dec 22 2026, before any 2014+ score)

Owner (Dec 22): "take a look at ... our schedule edge ... if you can find ways to make them better then do it."

## Why again
Earlier labs (Dec 9-10: 17 ratings; Dec 21: 3) swapped one rating for another. Most tied, the betting line helped, and two came close
(last season's prior; a line estimated from past lines). **Nobody fitted them together.** Each carries a little that the others don't.

## Rows
Every offense, position (QB / RB / WR / TE) and game, 1999-2026 (data/stats, games.csv), rated as of each week 2-17 from games before it. Target:
the position group's PPR points minus that offense's own average so far (the earlier labs' target). Score: rank correlation of the
rating with it across teams, within a week and position.

## Development, 2002-2013 only (se_dev.py, se_dev2.py; each season held out)
No line, 1-3 weeks ahead: page 0.076; all six inputs below 0.116 (12 of 12 seasons). Dropping last season -0.012, home / dome -0.012, line
ratings -0.009; adding a ridge offense / defense fit, plays allowed or the QB rating: nothing. Next game with a line: page 0.110, all six 0.126 (10 of 12).

## Frozen forms (ridge, penalty 2000 on standardized, within-week-centred inputs; one fit per position)
- **No line posted:** points allowed above average x n / (n + 4); last season's points allowed above average x 4 / (n + 4); the market's view of that
  defense (its opponents' average implied total, last 6 lined games, against the league's); home; dome; estimated spread (both teams' ratings
  from their last 6 lines).
- **Line posted:** the first two; the offense's implied total minus its own average; the spread; home; dome.
n = the defense's games so far. The 4 is the builder's own pull (NUMBERS P3), not tuned here.

## Confirmation: 2014-2025, walk-forward (fit on 2002 to S - 1), once. Then 2026 as a veto. k = 2
Against the page: raw points allowed with no line; `SE_LINE` with a line (its weights were fit on 2016-2025, so it has seen most of these
seasons). Each passes if the 95% range of the rank-correlation gain (3,000 draws, season-week clusters) is above 0 and it is better in 8 of 12 seasons,
with no position worse with its range wholly below 0. Printed beside it: the next-4-weeks view (average of the four games, as the page sorts it),
weeks 2-4 / 5-9 / 10+, and the easiest-8 minus hardest-8 gap in real points.

## Where I'd look hardest for my own error
- Closing lines stand in for the lines a Tuesday page has.
- Home is worth points for everyone, so part of the gain is "who is at home", which raw points allowed never showed. That is schedule, but it's worth knowing.
- `SE_LINE`'s edge is in league scoring on the page; the fit here is PPR.

## Result, 2014-2025 (scored once, Dec 22; out/confirm_2014_2025.txt)
- **No line posted: passes.** 0.087 -> 0.111 (+0.024 [+0.015, +0.031]), 12 of 12 seasons, better at every position and 1, 2 and 3 weeks out.
- **Line posted: no.** 0.129 -> 0.137 (+0.008 [-0.001, +0.017]), 7 of 12.
- **The next-4-weeks view (the page's default): not shown.** 0.092 -> 0.100 (+0.007 [-0.006, +0.021]), 7 of 12; WR worse (0.093 -> 0.080).

## Amendment 1 (Dec 22, after that result; so this is a second look at 2014-2025, k = 3 in all, ranges at 98.3%)
**The flaw it showed:** the target is points against the offense's *own average so far*, and that average already has his past schedule in it. A dome team's
average includes its dome games, so "dome" counts them twice; the same goes for home games and for the defenses it has already faced. It
hardly shows in one game and builds up over four. **Fix:** every input is the coming game's value minus the average of the same input over the
games that offense has already played, both rated as of today. Same six inputs, same fit. Developed on 2002-2013 only, on both the single game
and the next-4 view, then scored on 2014-2025, then 2026.

## Amendment 2 (Dec 22, development on 2002-2013 only, before the second look)
- **A trap found on the way (se_rel.py, se_loo.py).** Measured against past opponents, points allowed first looked enormous (next-4 rank correlation 0.078
  -> 0.224). It was contamination: a past opponent's points allowed include what *this offense* scored on it, so the input was
  mostly the offense's own average turned upside down (correlation -0.27), and hot offenses cool off (own average alone: 0.38). That isn't schedule and
  would show good offenses with hard schedules. **Every rating an offense sees now leaves its own games out** (correlation -0.02 to -0.05).
- **Frozen form B:** points allowed and last season's as before, own games left out; the line rating, home, dome and spread as the coming game minus the average of
  the games it has already played. Development: no line 0.076 -> 0.116 (12 of 12), line 0.110 -> 0.127 (11 of 12), next 4 weeks 0.078 -> 0.113 (11 of 12).
- **Scored next on 2014-2025 (second look; three views judged: no line, line, next 4 weeks; k = 3, 98.3% ranges; same bar), then 2026.** The page's sort for a
  window changes only if the next-4 view passes; the one-week sort only if the line view passes.

## Result, second look (Dec 22; out/confirm_b_2014_2025.txt, out/confirm_b_strict.txt), written before 2026 is opened
- **Next 4 weeks, the page's default view: passes.** 0.092 -> 0.133 (+0.041), 12 of 12 seasons, better at every position. Easiest 8 minus hardest 8 schedules, in real points a
  game: QB 1.2 -> 2.1, RB 2.1 -> 2.8, WR 2.4 -> 3.6, TE 0.9 -> 1.2.
- **No line, 1-3 weeks ahead: passes.** 0.087 -> 0.123 (+0.036), 11 of 12.
- **Next game with a line: no** (+0.010, 7 of 12 seasons, 8 needed). The one-week view keeps `SE_LINE`.
- The script first printed 96.7% ranges (the house rule for k = 3); this plan had said 98.3%. Both passes hold at 98.3% (confirm_b_strict.txt).

## 2026 veto (opened once, Dec 22; out/veto_b_2026.txt)
Next 4 weeks 0.103 -> 0.195 (+0.093 [+0.056, +0.140]); no line, 1-3 weeks ahead, better too. Nothing goes the other way. **Form B passes.**

## What ships (se_final.py, out/final_pregame_roofs.txt)
- **Roofs as known before kickoff.** The labs used the roof nflverse posts after the game; a coming game under a retractable roof now counts as indoors either way. Same form,
  refit: next 4 weeks 0.092 -> 0.131 (+0.0385 [+0.0244, +0.0533]), 12 of 12; no line 0.087 -> 0.121, 11 of 12; 2026 0.103 -> 0.186. These are the numbers the page quotes.
- Weights fit on 2002-2025. The page equals this model on 464 offense-games of 2026 (tests/site/check_se_edge.mjs).
- The one-week view with posted lines keeps `SE_LINE`. Raw FPA and PAE stay as choices, unchanged (48 views, 1,536 rows, identical to the page before).
- **The size runs cautious:** the 8 easiest minus 8 hardest next-4 schedules came out at QB 2.1, RB 2.8, WR 3.5, TE 1.2 real points; the rating itself said 1.3, 2.3, 1.9, 0.8.

## Where I'd look hardest for my own error, after the fact
- **It is a second look.** The first form's next-4 view failed on the same twelve seasons. The fix was found and frozen on 2002-2013, but the reader should know the order of events.
- **Contamination is the trap in this problem** (amendment 2). The page's test plants a +30 game and checks that a team's own big game never makes its next meeting with that defense
  look easy.
- Dec 21's lab closed the spread and an estimated line as misses, each added alone to raw points allowed. Here they enter with last season and home, against the games already
  played; I didn't re-test them alone.
