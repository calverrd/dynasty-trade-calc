# Stage 2.5: feature and component ablations (DRAFT for Gemini's review, Dec 17 2026; nothing run)

Branch `swarm/proj-lab`, shadow mode. Free nflverse data only; no outside analyst or site names (Patch 123). Nothing
in `data/` or `scripts/proj/` changes until Gemini has audited the results and the playoffs pause is over.

## What's already in the live recipe (so these are variants, not new ideas)

From `build_proj.py`'s 45 inputs (F.pkl):
- **Recency:** `*_ew` inputs, an exponentially weighted mean with a half-life of 4 games (L255), next to last-3,
  last-4, season and prior-season inputs.
- **Opponent:** `sched_edge`, this week's opponent's points allowed to the position, shrunk (n + 4) (L275). There's no
  adjustment of a player's own past games for the defenses he faced.
- **Injuries:** `vacated_target_share` / `vacated_carry_share` (teammates Out or Doubtful) as inputs (L287-312), and
  `questionable`. There's no direct reallocation of the missing usage.

Left out on purpose, tested before (projections lab README):
- Scaling to the Vegas team total. It is the live `top_down` test: −0.028 on ours, −0.017 to −0.027 on the blend.
- Pace and pass-rate inputs: 4.729 → 4.736, better in 0 of 5 seasons.

Either may come back only as a frozen control column.

## Window (rule 5)

- **Scored:** walk-forward 2022–2026 (2026 through its latest graded week).
- **Training:** each test season trains on 2020 to S − 1, the live recipe's start (`FIRST_TRAIN`, NUMBERS N1, no reason
  on record, rework R1).
- **Step 0 also asks why N1 is 2020.** The cached expected-points files start at 2019, and the prior-season xFP inputs
  need the season before. If the nflverse release goes back further, the baseline is rerun from the earliest season the
  inputs support, and that becomes the bar. Otherwise the reason is written into N1 (a data limit).
- **Play-by-play inputs** (EPA, pass rate over expected, red-zone and inside-10 usage) come from the local nflverse
  play-by-play, which covers 1999–2026.

## Step 0: baseline parity

`pl_base.py` on the same frame reproduces 4.729 (2022–2026 through 2026 Week 12) before any variant runs. Every variant
is scored on the same rows as the baseline.

## Ablations (one change at a time, against the live recipe; QB / RB / WR / TE unless noted)

| # | Idea | Variants | New inputs and where they come from |
|---|---|---|---|
| A1 | Recency half-life | `_ew` half-life 6, 8 (4 is live); `_ew` in place of the last-3 / last-4 inputs | the same stats |
| A2 | Early-season ramp | a shrunk season-to-date rate, (n × season + k × prior season) / (n + k), with k ∈ {2, 4, 6}, k picked on 2021 only | the same stats |
| B | Opponent-adjusted history | the player's last-4, `_ew` and season points, each week minus what that week's opponent allowed to the position up to then; team offense EPA a play adjusted for the defenses faced | play-by-play, stats |
| C1 | QB components | pass points and rush points modeled apart, summed | stats |
| C2 | RB components | rush points (carries, inside-10 carry share) and receiving points (targets) apart; spread allowed to tilt each | stats, play-by-play |
| C3 | WR / TE components | targets × shrunk yards per target and catch rate, plus TDs from red-zone target share, regressed | stats, play-by-play |
| D | Run / pass funnel | team pass rate over expected (rolling, shrunk) × the opponent's EPA allowed per dropback minus per rush | play-by-play |
| E | Vacated usage | the Out teammate's targets / carries handed to healthy teammates by their own shares, with a fitted pass-through (walk-forward) as an input, next to or in place of the vacated shares | nflverse injuries, stats |
| F | K / D/ST early prior | see note | data/stats, games.csv |

**Note on F.** The brief says to shrink toward "the trailing season instead of multi-year history". `kdst_log.ours()`
has no multi-year history: it shrinks each team toward this season's league average (16 team-games of prior). Stage 2's
drift recalibration (`kcurve_recent`) was a different model and failed on rank. The test that fits `ours()` is a prior
from each team's previous season in place of the league average for Weeks 3–8, with the prior's weight picked on 2021
only. It is scored on 2022–2026 (Weeks 3+) like Stage 2.

## Scoring

- **Measures:** MAE (primary), RMSE, bias, and Spearman rank within week. Reported overall, by position, and by week
  slice: W1–4, W5–8, W9–12, W13–18 (Week 18 is in the regular season from 2021).
- **Range:** paired week-cluster bootstrap, 3,000 resamples of season-weeks, 90% range on the MAE difference
  (variant − baseline). Full-sample point differences are printed apart from bootstrap means (rule 2).
- **Bonferroni:** k = every variant scored at that position. About 12 now; the run prints the exact k.
- **Pass:** all three of these hold:
  1. the MAE range is below 0;
  2. it's better in 4 of 5 seasons;
  3. rank isn't worse (Spearman difference ≥ 0 on the full sample).
- **Non-degenerate (rule 4):** every variant must change at least one prediction by more than 0.1. Each new input
  prints its coverage (share of rows non-missing) by season.
- **Lookahead check:** every new input is built from weeks before the game. A self-test shifts one input by a week and
  must see the merge keys reject it (or its value change), and a player's Week 1 must use no same-season games.
- **Failure injection (rule 4):** a play-by-play season or injury week that is missing must leave the input missing,
  not zero.
- **The shown number:** any variant that passes on ours is rerun on the blend (2022–2025, Sleeper archive, BLEND
  weights), as `blend_groups.py` does. The page shows the blend, and our share of it is only 0.25–0.6.

## Hand-set numbers in this plan (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| Half-lives | 6, 8 games | the Stage 2.5 brief (Dec 17); 4 is live (build_proj.py L255, no NUMBERS row yet; added with this lab) |
| Ramp k grid | 2, 4, 6 games | this plan (no source); picked on 2021 only |
| F prior weeks | Weeks 3–8 | this plan (no source) |
| Week slices | 1–4, 5–8, 9–12, 13–18 | the brief |
| Bootstrap / seasons won | 3,000, 90%, 4 of 5 | the lab convention (NOTES section 6), Stage 1's bar |

## Stop

Print one ranked table (each variant, by position: MAE Δ, range, seasons won, rank Δ, pass / hurt / noise), commit
locally, and stop for Gemini before anything is promoted.
