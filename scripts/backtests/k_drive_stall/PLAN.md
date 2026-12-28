# Kicker "where drives stall" lab (January, shadow): plan filed Dec 21 2026, revisions 1 and 2 the same day, before any run

**Run Dec 21 2026, early, at the owner's request (kdst_new/PLAN2.md, kdst_new/out/kick_lab.txt): no block passed.** The 2026 holdout wasn't used. Don't re-run in January.

**Revision 1** follows Fable's review 8c (Dec 21; owner: adopt all of it before any run). Fable measured the inputs
on 2021–2025 play-by-play, using no kicker points. Changes:
- **Shrinkage:** W is estimated per input, not set to 20 for all.
- **Block A:** close games only, with last season's rate as the prior all year.
- **Block B:** plays from scrimmage only (kickoffs sit at the 35).
- **The incumbent** is refit walk-forward too.
- **Block D** runs either way; the stop rule and "moves either way" are gone, and its week split is decided inside
  each fold.
- **Look count** stated.

**Revision 2** follows Fable's review 8d (Dec 21). Changes:
- Make rates pool each kicker's career to date.
- Spread is measured around each season's league rate.
- The gap from the league rate is shrunk, not the level.
- Block B counts any row with a down.
- The pair-order definition is back in its place.

Owner (Dec 21) passed on a write-up asking for a pre-registered January kicker lab. It asks whether the K projection
can rank weekly kickers better by modeling where a team's drives stall, as an outside streaming model the owner
follows does. The inputs it proposes:
- fourth-down aggressiveness;
- red-zone stall rates for the offense and the opponent's defense;
- game script;
- a component model (field goal and extra point attempts by distance) in place of direct points.

**Nothing live changes during the Week 18 freeze.** The lab runs in January on `swarm/dec-updates`, in shadow, and
nothing ships without the owner's call after the bar below.

**Not checked from the write-up** (said once here, not used below):
- **The Week 15 comparison** with the outside model (about 1.5 PPG better in the top 5 and top 10). That model's
  numbers aren't logged anywhere on our side.
- **The "Dec 18 Stage 2 kicker lab" numbers** (bias −0.6, recalibrated −0.23; RMSE 4.664 vs 4.669; top-10 8.74 vs
  8.59). A search of the repo finds none of them. The kicker labs on record are:
  - Fable's Dec 9–10 refit check (NOTES: 4,311 kicker games, 2016–25);
  - the dome / wind lab (scripts/backtests/k_dome_wind/, Dec 18: `wind_lin` and `wind15` passed, `nodome` didn't);
  - jan_prework Lab F (the early-season prior; run Dec 18, failed. This said "never run" until Dec 28).
  The incumbent is taken from those, and the lab prints its own numbers for it.

**The Dec 20 call** dropped the weekly second looks. This is a new lab the owner asked for, with a new kind of input
(drive outcomes and fourth-down decisions), so it's registered as new looks, not a second look. Inputs already
tested and stopped aren't re-run (Block C below).

## The incumbent

The live K projection (index.html `kProjector`; scripts/proj/kdst_log.py, ported 1:1):

`pts = lgK + 0.396 (own − lgK) + s (0.155 (implied − league implied) + 0.573 dome − 0.28)`, with s = lgK / 7.81.

- It's scored in standard kicker scoring (K_STD_SC).
- If the January weekly work ships the dome / wind result first, that version is the incumbent instead, and the
  run says which.
- **Parity check:** the lab's copy reproduces kdst_log.py's `ours` K number exactly on 2023–2026 snapshots before
  anything is scored.
- **Refit walk-forward too (Fable 8c):** the live coefficients were fit on seasons being scored, while the
  challengers only see earlier seasons. The incumbent's own terms (0.396, 0.155, 0.573, −0.28) are therefore refit
  walk-forward on the same seasons the challengers use. **That refit incumbent is what every challenger is
  scored against.** The live-coefficient version is printed beside it.

## Data and window (rule 5)

| Data | Source | Seasons | Use |
|---|---|---|---|
| Kicker team-weeks | data/stats (k rows) | 1999–2026 | the actual points, the incumbent's inputs |
| Lines, roof, wind | nflverse games.csv (REG) | 1999–2026 | implied totals, dome, spread |
| Play-by-play | nflverse `pbp/play_by_play_<season>.csv.gz` | 1999–2026 | Blocks A, B and D |

**Play-by-play columns used** (all 30 below are in the 2025 file, checked Dec 21, 372 columns):
- play and down: `game_id`, `season_type`, `week`, `posteam`, `defteam`, `qtr`, `down`, `ydstogo`, `yardline_100`,
  `play_type`;
- fourth downs: `fourth_down_converted`, `fourth_down_failed`;
- kicks: `field_goal_attempt`, `field_goal_result`, `kick_distance`, `extra_point_attempt`, `extra_point_result`,
  `two_point_attempt`;
- drives: `fixed_drive`, `fixed_drive_result`, `drive_end_transition`, `drive_inside20`;
- game state: `score_differential`, `game_seconds_remaining`, `wp`, `spread_line`, `total_line`;
- conditions: `roof`, `wind`, `temp`.

**Local vs fetched (Dec 21):**
- Cached in this workspace: 2016 and 2020–2025 (`/tmp`, scratch), plus a drive table built earlier,
  `proj_raw/drives.csv.gz` (1999–2026, 169,089 drives; result, end yard line, field goal distance; untracked).
- Fetched: every other season, from the nflverse release (reachable from the shell, about 20 MB a season).
- Disk is tight (about 850 MB free), so each season is read once, reduced to fourth-down plays and drive ends, and
  the raw file deleted.
- The drive table's builder isn't in the repo. The lab rebuilds it from play-by-play with its own code, checks it
  against `proj_raw` row for row, and commits the builder.

**Rows and window:**
- Kicker team-weeks, Weeks 3+ (as the dome / wind lab), REG only.
- **Scored seasons 2002–2025** (24 seasons). Walk-forward fits use every season from 1999 up to the one scored, so
  2002 is the first with three seasons behind it, as in the dome / wind lab.
- **2026 is the holdout:** scored once after Week 18, with everything frozen.
- The write-up asked for 2022–2025 selection only. That would drop 20 seasons the data supports, so it's not used
  (rule 5). The era question it raises is handled with an era split (below).
- **No lookahead:** every team rate uses plays from games before the one projected, plus the prior season.

## Inputs, one form each (shrinkage and lags fixed now)

**Team rate form.** What's shrunk is a team's **gap** from this season's league rate, not its level (Fable 8d).
Shrinking the level toward last season's rate would drag every team below a rising league rate (go rates and long
makes rise year over year):

`gap = (team count − team opportunities × league rate + W × prior gap) / (team opportunities + W)`, and the input is
`league rate + gap`.

- The league rate is season-to-date (last season's in Weeks 1–2).
- **The prior gap is last season's team gap, all season** (itself shrunk toward 0 with the same W).
  - Fable 8c: a team's go rate correlated 0.44 from one season to the next, but 0.04 between halves of the same
    season, so switching to the league rate after a few weeks throws away the better information.
  - After a head-coach change (nflverse games `home_coach` / `away_coach`), the prior gap is 0 (the league rate).
- **W is estimated for each input from the training seasons**, not set by hand. Fable 8c found the right W
  differs twentyfold across these inputs (go rate about 28–54, stall shares 255–421, make rates 27–112), and at
  W = 20 a team's own stall share would get about 80% of the weight by season's end, where the data support
  16–24%.
  - **Method:** within each walk-forward fold, W = chance variance ÷ true between-team variance, both from
    team-season rates on the fold's training seasons (method of moments: observed variance minus the average
    binomial variance gives the true part).
  - **Spread is measured around each season's league rate** (Fable 8d). Otherwise the year-over-year rise counts as
    team spread and W comes out too small.
  - **Unit by input:** team rates (go rate, stall shares) by team-season, usable from three training seasons on
    (Fable 8d: 1–4% of folds find no spread at three seasons). Make rates by kicker career to date (below).
  - It uses no kicker points, so it isn't a look. It's printed per input per fold, with its 90% range.
  - A fold whose true variance estimate is ≤ 0 gets the prior alone (no team weight), flagged.
- Every input enters as `s × (team rate − league rate)`, the same scaling as the live terms.

**Block A, fourth-down aggressiveness (k = 1):**
- **The rate:** the share of a team's fourth downs at `ydstogo ≤ 5` and `yardline_100 ≤ 40` where it ran a play
  (`play_type` run or pass) rather than kicked or punted.
  - **Close games only:** win probability (`wp`) 20–80% at the snap, excluding the last 2 minutes of each half.
  - Fable 8c: teams went for it 77% of the time with a win chance under 20%, 48% in close games and 38% when well
    ahead. The rate follows the scoreboard, and in close games it shows more real team spread.
- **Why:** going for it on 4th-and-short removes a field goal try.
- **Era:** go rates rose sharply after 2017. The fitted coefficient and the rate are printed by season, and the
  pass rule (below) requires the result in both 2002–2017 and 2018–2025.

**Block B, red-zone stall (k = 1, two terms):**
- **Offense:** the share of its drives reaching `yardline_100 ≤ 35` **on any row with a down** (`down` not empty),
  that end in a field goal attempt (made or missed).
  - That keeps a drive whose first snap inside the 35 is the field goal try, the stalls that matter most, and it's
    how Fable measured the 38%.
  - It still excludes kickoffs, which have no down (Fable 8d; revision 1's "never a field goal row" wording dropped
    those drives).
  - Fable 8c: 13,557 of 13,784 kickoffs carry `yardline_100` = 35, so counting them makes every drive after a
    kickoff "reach the 35". With kickoffs in, the share read 24%, not 38%.
  - The drive-table check below confirms the rebuilt table counts scrimmage plays only.
- **Opponent defense:** the same share for drives it allows.
- Added on top of Block A's model if A passed, else on top of the incumbent.

**Block C, game script: not run.**
- Spread, total, home and last-4 pace were tested on kicker games in Fable's Dec 9–10 refit check, and none did
  better in more than 7 of 10 seasons (NOTES). The implied total is already live.
- This is a stopped line without a new kind of data. Its one new piece, a late-game "trailing teams pass up field
  goals" effect, is folded into Block B's rates, which count what teams actually did.

**Block D, component model (k = 1):**
- **The structure:** project extra point attempts and field goal attempts in three bands (under 40, 40–49, 50+).
  - Attempts per band come from a walk-forward linear fit on the same inputs as the best model so far (the
    incumbent's, plus A and B where they passed).
  - Each band gets a make rate. **The kicker's career to date pools every season** (all his tries before the game),
    and its gap from the league band rate is shrunk with that band's own W.
  - W is estimated in the fold from kicker careers, not kicker-seasons. Fable 8d: with about 6 tries a season at 50+
    yards, by-season estimates flip between "prior alone" and a small W in early folds, while careers pooled give a
    W of 21–46 with no fold finding zero spread. Kickers keep their jobs for years.
  - A kicker with no tries in a band gets the league band rate.
  - Points: 1 per extra point; 3, 4 and 5 by band in standard scoring; minus 1 a miss.
  - Dome and wind keep their live treatment.
- **Week split (inside D, not a separate look):** Weeks 3–5 and Weeks 6+ get separate attempt fits only if the
  pooled fit's residuals differ by more than 0.25 points a game between the two (hand-set, no source). It's decided
  **inside each walk-forward fold**, on that fold's training seasons only, never once on all seasons (Fable 8c).
- **D's inputs:** the refit incumbent's inputs plus whichever of A and B passed. If neither passed, D uses the
  incumbent's inputs only.
- **Order:** A, then B on top of the model with A if A passed, then D. **D runs either way** (Fable 8c): it tests the
  kicker and the distance, which A and B don't touch, and its look is already counted. The write-up's stop rule and
  its "moves either way" wording are dropped.
- Make rates use the per-input W (above): the under-40 band, 40–49 and 50+ each get their own.

**Looks:** 3 (A, B, D), registered in REGISTER.md under the weekly dataset before scoring. Bonferroni k = 3.
- These are the weekly dataset's only new looks for January. After the Dec 20 call, January's other weekly work is
  re-scoring items that already passed, plus the active-odds lab's registered stages.

## The bar

Scored against the incumbent on all scored rows (2002–2025), with each challenger shifted to the incumbent's mean
before grading (bias-matched, JANUARY_PROCESS §7). Every result prints raw bias as well.

**Primary (ranking, the write-up's goal): the within-week pair order.**
- **Why pair order decides (Fable 8c's simulation of one real improvement):** pair order passed 90% of the time over
  24 seasons against 44% for top-10 points, and 25% vs 8% over the write-up's 4 seasons. That improvement was worth
  about 0.1 points a game in the top 10, while one week's top-10 gap swings about a point by chance.
- **The metric:** the share of same-week kicker pairs the projection orders right (kdst_log.py's metric).
- **Bias matching doesn't change pair order** (a shift keeps the order). It matters only for the guards.
- The 90% week-cluster bootstrap range of the difference (3,000 draws, Bonferroni k = 3) must be above 0.
- The challenger must be better in at least two-thirds of scored seasons (16 of 24), and in at least half of the
  seasons in each era (2002–2017 and 2018–2025).

**Guard (accuracy and totals must not get worse):**
- bias-matched MAE and squared error no worse than the incumbent's (point estimates);
- raw bias within 0.05 points a game of the incumbent's (matchup and lineup totals use these numbers).

**Reported, not deciding:**
- within-week Spearman;
- top-5 and top-10 actual points per game of each projection's top picks each week, among kickers who played;
- the same on 2022–2025 alone, the write-up's window, for comparison.

**The 2026 holdout** is scored once, after Week 18, and can only veto. It vetoes if the pair-order difference on 2026
is below 0 by more than its own 90% range.

## Checks before scoring
- **Parity:** the incumbent matches kdst_log.py exactly.
- **The drive table:** the rebuild matches `proj_raw/drives.csv.gz` row for row, and differences are listed.
- **No lookahead:** a test that moves one future game's play-by-play changes no earlier projection.
- **Non-degenerate:** each block moves at least one row's projection, and its coefficients are printed by season.
  A block whose coefficient fits to 0 in every season is reported as such, not as a pass or fail.
- **Failure injection:**
  - A season whose play-by-play fetch fails, or a game missing from play-by-play, gets the incumbent's number for
    that game, flagged, never 0.
  - The run counts those games and fails if any scored season loses more than 2% of its rows.

## If a block passes
- It ships in both kdst_log.py and index.html `kProjector`, which must stay the same model, with its NUMBERS rows
  (W, the 4th-and-5 and 40-yard-line cuts, the fitted coefficients).
- The site needs each team's running rates every week. That's a new data step from play-by-play in the Tuesday
  refresh, so a pass means building that step, not a one-line change.
- If none passes, NOTES records it next to Fable's Dec 9–10 finding.

## Hand-set numbers (NUMBERS.md rows with the code)

| Number | Source on record |
|---|---|
| W per input, estimated in each fold (method of moments) | Fable review 8c; not hand-set, but the method is printed |
| close games: win probability 20–80% | Fable review 8c |
| prior = last season's team gap from the league rate; 0 after a coach change | Fable reviews 8c and 8d |
| make rates by kicker career to date | Fable review 8d |
| team rates usable from three training seasons | Fable review 8d |
| 4th-down cuts: `ydstogo ≤ 5`, `yardline_100 ≤ 40` | the write-up's example cuts |
| excluding the last 2 minutes of each half | no source |
| red-zone line `yardline_100 ≤ 35` | the write-up ("inside the 35") |
| field goal bands 40 / 50 | standard kicker scoring's bands |
| the 0.25-point week-split check | no source |
| eras 2002–2017 / 2018–2025 | the rise in go rates after 2017 (to be printed by the run) |
| 2% missing-row limit | no source |
| Weeks 3+ | the dome / wind lab, reused |

## Where I'd look hardest for my own error
- **Small signal.** Kicker scores are close to a coin flip week to week. The dome / wind lab's passing variants moved
  MAE by 0.001–0.004 points. A pair-order gain will be small, and the bar is set so a small but steady gain can pass
  while noise can't.
- **Fourth-down rates are about the coach.** Coaches change mid-season and between seasons, so a prior-season rate
  can describe a coach who's gone. After a change the prior falls back to the league rate (above). The weeks after a
  change are printed separately.
- **W estimates are noisy.** Fable's ranges on five seasons were wide (stall share, defense: 203 and up). A W that
  swings between folds moves every projection, so the per-fold W and its range are printed. A fold with an
  undefined W is flagged rather than given a hand-set number.
- **Block B partly double-counts the implied total.** Teams that reach the red zone often have high totals already.
  The coefficient printout shows whether B adds anything past the implied total.
- **Bias matching can hide a level problem.** A component model that gets the level wrong passes the shifted test.
  That's why raw bias is a guard, not only a printout.
- **Rebuilt drive table vs proj_raw.** A silent difference in how drives are cut (end of half, penalties) would change
  B's rates. The row-for-row check is the guard.
