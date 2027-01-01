# Weekly projections: train and grade on every game a player was on the field (filed Dec 21 2026, before any run)

Runs in January after Week 18, in shadow. Built on Fable's conditions (Dec 21). **One look.** No live number changes before the owner's call.

**Revision 1 (Dec 21, Fable review 12, before any run):** fullbacks out of the screen and the added rows; condition 2 shifts both sides to the actual average; graded on players both
models project; the veto is Weeks 16-18; a sixth condition (the retrain alone isn't worse); player clusters; condition 4 needs no hand-set number.

## The problem
- `build_proj.py` starts from the weekly stats file. A game with offensive snaps and no stat line has no row, so it is in neither the training rows nor a player's
  last-4, season or last-year averages. A row with no touch and no points is in the averages but not in training (`played`). A special-teams-only game
  with a stat row counts in the averages as a 0.
- So our half learns "what he scores if he gets the ball" and is shown as what he'll score.
- **Outcome-free screen (`screen.py`, `out/screen.txt`), 2012-2025, games with an offensive snap that training never sees:** RB 9%, WR 17%, TE 31%, QB 2% (2022-2025: 11 / 19 / 33 / 2).
  Not only cameos at TE and WR: 481 TE and 199 WR games had over half the snaps, against 20 RB. The first version said RB 20%: it counted snap-file fullbacks, whom the builder never
  carries (Fable).
- **What pointed here (Dec 21 scan; in the register as a peek):** Weeks 13-15, everyone with a snap and both numbers. Sleeper under 6: the page's blend misses by 2.61 against
  Sleeper's 2.43 (+0.18 [+0.12, +0.24], 451 games), our half 1.35 too high. Sleeper 6+: 5.36 against 5.40, even.

## Step 0: the grading set, first, for every weekly test
- **A graded row:** RB / WR / TE / QB with 1+ offensive snap, projected by us and by Sleeper (more than 0 in the archive) before kickoff. No stat line = 0 points. This is
  the live scorecard's rule (20f7488).
- Snap ids are matched with the builder's map plus nflverse's players file (99.8% -> 100%).
- **The current model is re-scored on this set before anything is compared to it.** The games it never had rows for go in as upcoming rows, the way
  active_odds_lab/build_frame_ph.py does it, so their averages are exactly what the live page would have shown.
- The other weekly tests (REGISTER's list, the ESPN blends, garbage-free shares) are scored on this set too. Results on the old set aren't compared across.
- **Players both models project** are graded. The new rows also give numbers to players who had none; those are counted and printed with their error against Sleeper, not judged.
- A snap is known only after the game, so every number here means "if he gets on the field". Players who dress and never play aren't graded on either side.

## The look: one change, two parts, judged together
1. **Rows.** For RB, WR and TE a game is one with an offensive snap (or a touch or points, for the ~120 rows with a snap gap). Games with no stat row are added as zeros before the
   averages are built; special-teams-only rows leave the averages; training uses every game. The owner's January rule for a game played, applied here. QB is unchanged.
   **An added row takes its position from the stats file, the builder's own source, and a player the builder doesn't carry (a fullback) gets none.**
2. **Weights.** `BLEND` for RB, WR and TE is refit on the new model: each scored season uses the weights that were best on earlier seasons only, 0.05 grid, picked by
   **squared error**. QB keeps 0.6. If it ships, the weights come from 2022-2025. **Weeks 13-15 of 2026 never pick a weight.**
- Same inputs, fit settings, 2013 start, TE split and RB tier as live. Reported, not judged: part 1 with today's weights.

## Window
- Trained from 2013. Sleeper's archive starts in 2022, which is needed to pick the first weights, so **2023, 2024 and 2025 are scored**: a data limit. Our half alone is also
  printed for 2016-2025.
- **2026 can only veto, on Weeks 16-18** (Sleeper from the snapshots). Weeks 13-15 pointed here, so they are printed beside it and decide nothing.

## Rule, fixed now (revision 1)
Passes if all six hold, for the page's blend against today's blend. **Ranges are 90%, clustered by player or by season-week, whichever is wider** (3,000 draws): the same player leans the
same way every week, so team-week clusters come out too narrow (Fable: 1.6 times).
1. **Squared error**, RB + WR + TE pooled: the range is below 0. It is lowest at the true average, which is what the model is fit to and what adds up to team totals.
2. **Average miss, both sides first shifted to the actual average by position:** not worse. (JANUARY_PROCESS 7's shift is to the current model's average, and that average is the error here.)
3. **Too high or too low on average:** closer to 0 for players Sleeper has under 6, and no position further from 0 overall by more than 0.05.
4. **Players Sleeper has at 6+:** squared error no worse than Sleeper alone, and against today's blend the range doesn't sit wholly above 0, for squared error and for wrong start/sit calls.
5. Better squared error in 2 of the 3 seasons (printed as plain numbers), and 2026 Weeks 16-18 don't go the other way with their range clear of 0.
6. **The retrain with today's weights isn't worse than today's blend** on squared error, so a pass can't be the weights alone.
Printed beside it: raw average miss, bias by position and by projection band, team totals (sum of the players who played, against the real sum), rows gained, the most-moved players.
**Say in the output:** today's weights were fit on 2025, so scoring 2025 slightly favors today's blend.

## Tests that must fail when they should
- With the added rows removed, part 1 reproduces today's projections exactly.
- A made-up receiver with a snap and no stat line appears as a 0 in training and in his next game's last-4 average; a special-teams-only player doesn't.
- A fullback the builder doesn't carry (Juszczyk) gets no row.
- No added row's own game leaks into its averages.

## If it passes
Recomputed, not re-tested: the P20 / P50 / P80 ranges (coverage 17-23% a side, by projection band), the start/sit divisor (9.6, from residuals), Streamers' usable chances, the top-down
constants, README and NUMBERS (`BLEND` N6). The page would also list players who had snaps but no stat line in the last four weeks; the count is printed first.
Then Gemini's audit, and the owner's call.

## Register
Takes the place of "'teammate out' from the reserve list" (30%, the lowest of the eight). Fable's estimate for this one: about 60% (70% before revision 1; a wider range and more conditions). It runs right after step 0, because every later weekly
test needs the model it leaves behind.

## Where I'd look hardest for my own error
- **The added rows may change good players' averages.** A starter hurt on his second snap now carries a 0. That is true to what happened, but it could drag him for four weeks. No snap floor: Fable found 13 such games by regular starters in 5,441 over four seasons, and snap share is an input beside the averages. The most-moved list is the check.
- **Three scored seasons.** The weights rest on one season for 2023 and two for 2024.
- **Part 2 could do the work alone** by leaning on Sleeper. Condition 6 is there for that.
- **Sleeper's archive** probably holds its last pre-kickoff number, inactives known; ours is a rebuild.
- **I saw** Weeks 13-15 and the best weights on 2022-2025 for a rough version of this before writing it.
