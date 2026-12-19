# R12: the lines stand-in's window and home edge (shadow) — plan filed before any run, Dec 18 2026

## What's under test
NUMBERS N17 (rework item R12): when a game has no posted line yet, Schedule Edge's D/ST and K projections use a stand-in
implied total (scripts/proj/kdst_log.py `lines_index`; index.html `linesIdx` does the same): league implied average +
the team's offense rating + the opponent's defense rating, from each team's **last 6 posted lines**, **+0.8 for the home
team** (−0.8 away), 22.5 when the season has no lines yet. Neither the 6 nor the 0.8 was ever compared with anything.

## Question
Do other windows or home edges estimate the real implied totals better for games not yet posted?

## Data and window (rule 5)
- nflverse games.csv, regular season, posted spread and total for every game 1999-2025 (100% coverage); 2026 is
  unfinished and left out of scoring (88% posted so far). The site's lines.json is built from the same file
  (scripts/proj/build_lines.py).
- Scored: 1999-2025, 27 seasons. The stand-in uses only that season's earlier lines (as the site's one-season file does),
  so nothing is fit across seasons.
- Simulation: for each season and each as-of week W = 1..17, the lines of weeks <= W are "posted"; the stand-in estimates
  every game in weeks W+1 .. W+4 (horizons 1-4, Schedule Edge's Next 4 window); the target is that game's real implied
  totals (home = (total + spread) / 2, away = total − home, spread as nflverse signs it). Every team-game estimate is a
  row (about 27 x 17 x 4 x 32 ≈ 58,000 team-estimates before byes and season ends).

## Variants (pre-registered grid; k = 19 Bonferroni)
- Window: 4, 6 (live), 8, 10, all season so far.
- Home edge: 0.0, 0.8 (live), 1.2, 1.6 points.
- 5 x 4 = 20 cells, live is one of them: 19 comparisons.

## Primary metric and bar
- MAE of the stand-in implied team total vs the real one, all rows, against live (6, 0.8).
- Pass: the MAE difference's 90% bootstrap range (3,000 draws, clusters = season x as-of week, Bonferroni k = 19)
  entirely below 0, and better in at least two-thirds of seasons (18 of 27). If more than one cell passes, the one with
  the lowest MAE is the candidate, and the printout shows the whole grid so a lone lucky cell stands out; owner's call.
- Secondary (report only): the same by horizon (1-4 weeks out), and the downstream D/ST and K projection MAE against
  fantasy points for the winning cell vs live (scripts/proj/kdst_log.py `ours` with the variant's lines_index), on
  2002-2025, Weeks 3+, so the change is seen where users see it.

## Checks (CLAUDE.md rule 4)
- Parity: the live cell computed by the lab equals kdst_log.py `lines_index` output exactly on a sample of as-of weeks.
- Non-degenerate grid: every cell changes at least one estimate versus live (a cell that moves nothing fails the run).
- Failure injection: an as-of week with no posted lines at all (W = 0 style) must fall back to 22.5 + home edge in every
  cell, and a team with fewer lines than the window must use what it has (both asserted on fixtures).
- Counts printed with the window: seasons, as-of weeks, rows per horizon.

## If a cell ships
N17's row and comment change in the same commit (value, what it does, this lab as the source); index.html `linesIdx` and
kdst_log.py change together, with a parity check between them.

## Where I'd look hardest for my own error (to fill after the run)
- Closing lines are the target; earlier in the week the posted line can differ, so "the real one" is the closing number.
- Early as-of weeks have 1-3 lines per team: the "all season" and 4-game windows are the same there.
- Byes and the 17/18-game schedule change (2021) change how many lines fit in a window.

## After the run (Dec 18; results in r12_out.txt)
- The bar's pick, 10 games / +1.2, wins on 1999-2025 but loses to live in 2021-2025 (+0.021 MAE): the real home edge in
  the lines has fallen to about 0.75-0.85 a team since 2019, so the 1.2 is carried by older seasons. Not shipped.
- Window alone: 8 / +0.8 and 10 / +0.8 pass the filed bar too; 8 / +0.8 is also better in 2021-2025 (−0.014). That
  comparison was added after the first printout, so it is labelled post hoc in the output. Owner's call.
- Not run yet: the downstream D/ST and K check (secondary), waiting for the owner's pick.
- A follow-up worth its own plan: a home edge read from the season's own posted lines instead of a fixed number.
