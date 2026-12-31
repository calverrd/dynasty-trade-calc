# J70, third set: can the usage forecast be better, and can it say how likely a move is to last? (filed Dec 29 2026 with its code, before scoring)

The owner (Dec 29): "explore different variations of things."

## How the search is kept honest
- **Explore on 2016–2021 only** (walk-forward, trained from 2013). Any number of variants; every one is printed in out/dev.txt and counted in REGISTER.md.
- **Then one test on 2022–2025** of one challenger, chosen by this rule: every input group that, on 2016–2021, lowers the forecast's squared miss **and** raises the list's gain **and** wins 4 of 6 seasons on the list, all put together;
  if a different model form does the same it is used too. If no group qualifies, nothing is tested and the second set's forecast (E) stays.
- 2022–2025 has been scored for C and E (sets one and two), never for any of these inputs.

## Input groups tried on top of E's fifteen (three windows: earlier games, last 3, newest)
1. **mates**: the best absent same-position teammate's usual workload; the target share and carry share left by absent teammates in his newest game; a teammate who came back in it.
2. **redzone**: share of team carries inside the 10; share of team end-zone targets.
3. **clean**: carry and target share leaving out plays when the game was decided (second half, win chance under 5% or over 95%).
4. **passdown**: share of team targets on third and fourth down and in the last two minutes of a half.
5. **halves**: his share of team carries and targets after halftime minus before it, newest game and last 3.
6. **volume**: his team's plays a game and dropback rate, last 3 and earlier.
7. **last2**: the five usage measures over his last 2 games.
8. **prior**: last season's PPG (8+ games) and a flag for none; draft pick; years in the league.
9. **points**: PPR points a game in the three windows.
Model forms: a boosted-tree model (scikit-learn's HistGradientBoosting, 200 rounds, depth 3, step 0.05, 40 rows a leaf: ordinary starting settings, not tuned) and its average with the ridge, on E's inputs.

## Look 5: the challenger on 2022–2025
Against E. **Pass:** the list's gain higher with its 90% range above 0 (list-weeks resampled in blocks of 4 weeks inside a season, 10,000 draws), better in 3 of 4 seasons, real points not lower. Prior 35%.

## Look 6: "chance it lasts"
For every listed riser or faller: the chance that his next 3 games' workload stays on the right side of his season average (above it for a riser, below it for a faller). Logistic on the forecast and how far
his season average is from his position's average, walk-forward, risers and fallers apart, on E's lists. **Pass:** 2016–2025 (first scored season trained on 2013–2015's own lists), Brier score better than the same logistic knowing only how far his average is from the position's (no forecast), 90% range below 0 (players resampled, 3,000 draws), better in
75%+ of seasons, and every fifth of the players within 7 points of what happened. Prior 70%.

## Look 7: quarterbacks
The report has no QBs. List A-QB: the change in expected points a game (passing and rushing), last 3 games against earlier ones, top 5 each way. List C-QB: a ridge on expected passing points, expected rushing points, carries, attempts and
snap share in three windows, walk-forward from 2013 (scored 2016–2025), usage having moved the same way. Outcome as the other lists (expected points beyond what his average predicts).
**Pass:** C-QB better than A-QB with its 90% range above 0 (seasons resampled), 75%+ of seasons, and its own gain above 0. Prior 45%. (One analyst says publicly that no QB usage score beat points a game, so real points are printed beside it.)

## Where I'd look hardest for my own error
- Four seasons is a thin test for look 5; a real but small gain can fail.
- Groups are picked one at a time, so two that only help together are missed.
- A "chance it lasts" is about workload, not points; the page has to say so.
- FTN's first-read and catchable targets start in 2022, too late for this design. Not tested here.

## Trial runs before filing
Shuffled runs only, no real score. They changed two things. (1) Look 6 first had to beat one flat rate, and it passed on shuffled outcomes (0.236 -> 0.190), because a player above average falls back whatever his usage did; it now has to
beat a version that knows his average. (2) An input named `back` shared its name with a column of lab.py that holds what happened afterwards; pandas refused the join, the input was renamed, and the code now asserts no shared names.

## Rerun
`feats.py` (one season per call), then `python3 -W ignore lab3.py REPO FEATS RAW --dev`, then `--confirm`, `--last`, `--qb`. `--dry` shuffles the outcomes.
