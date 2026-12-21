# Kicker "where drives stall" lab (January, shadow): plan filed Dec 21 2026, before any run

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
  - jan_prework Lab F (the early-season prior, never run).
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

**Team rate form.** A team's season-to-date rate is shrunk toward the league's season-to-date rate:

`(team count + W × league rate) / (team opportunities + W)`

- In Weeks 1–4 the prior season's team rate stands in for the league rate.
- **W = 20 opportunities.** It's hand-set, no source, and goes on the rework list with a NUMBERS row.
- Every input enters as `s × (team rate − league rate)`, the same scaling as the live terms.

**Block A, fourth-down aggressiveness (k = 1):**
- **The rate:** the share of a team's fourth downs at `ydstogo ≤ 5` and `yardline_100 ≤ 40` where it ran a play
  (`play_type` run or pass) rather than kicked or punted, excluding the last 2 minutes of each half.
- **Why:** going for it on 4th-and-short removes a field goal try.
- **Era:** go rates rose sharply after 2017. The fitted coefficient and the rate are printed by season, and the
  pass rule (below) requires the result in both 2002–2017 and 2018–2025.

**Block B, red-zone stall (k = 1, two terms):**
- **Offense:** the share of its drives reaching `yardline_100 ≤ 35` that end in a field goal attempt (made or
  missed).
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
  - Each band gets a make rate: the kicker's season-to-date rate shrunk toward the league band rate, W = 20 tries,
    the same form.
  - Points: 1 per extra point; 3, 4 and 5 by band in standard scoring; minus 1 a miss.
  - Dome and wind keep their live treatment.
- **Week split (inside D, not a separate look):** Weeks 3–5 and Weeks 6+ get separate attempt fits only if the
  pooled fit's residuals differ by more than 0.25 points a game between the two (hand-set, no source). That check
  is outcome-free on training seasons only.
- **Stop rule (from the write-up):** Blocks run in order A, A + B, D. If neither A nor A + B moves the within-week
  pair order (either way), D doesn't run and the lab ends.

**Looks:** 3 (A, B, D), registered in REGISTER.md under the weekly dataset before scoring. Bonferroni k = 3.

## The bar

Scored against the incumbent on all scored rows (2002–2025), with each challenger shifted to the incumbent's mean
before grading (bias-matched, JANUARY_PROCESS §7). Every result prints raw bias as well.

**Primary (ranking, the write-up's goal): the within-week pair order.** That's the share of same-week kicker pairs
the projection orders right (kdst_log.py's metric).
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
| W = 20 opportunities | no source: rework list |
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
  can describe a coach who's gone. The weeks after a head-coach change are printed separately (from the nflverse
  games file's coach fields).
- **Block B partly double-counts the implied total.** Teams that reach the red zone often have high totals already.
  The coefficient printout shows whether B adds anything past the implied total.
- **Bias matching can hide a level problem.** A component model that gets the level wrong passes the shifted test.
  That's why raw bias is a guard, not only a printout.
- **Rebuilt drive table vs proj_raw.** A silent difference in how drives are cut (end of half, penalties) would change
  B's rates. The row-for-row check is the guard.
