# Stage 3: modeled weekly range bars (P20 / P50 / P80) lab (pre-registered Dec 17 2026, before any run)

Branch `swarm/proj-lab`, shadow mode. Nothing in `data/`, `scripts/proj/` or `index.html` changes until Gemini has
audited the results. Sources are named by what they are (Patch 123).

## Question

The site shows one weekly number per player, K and D/ST. Can a model give a floor (P20), median (P50) and ceiling (P80)
that are calibrated (about 20% of weeks below P20, 60% inside, 20% above P80) and sharper than a flat band, where the
band is a constant percentage of the projection?

## Centre

The range is built around the projection the lab can rebuild for past seasons:
- **QB / RB / WR / TE:** the live recipe's own model (`pl_base.py`, ridge + boosting 50/50, clipped at 0).
- **K / D/ST:** `kdst_log.ours()` (the Schedule Edge model), with each season's closing lines from `games.csv`.

The live player number blends ours with Sleeper's (`BLEND`, build_proj.py L54). Past Sleeper projections aren't
archived, so the lab can't score ranges around the blend. If ranges go live, they are re-centred on the shown number
(the same quantile offsets, scaled), and that step is flagged as untested.

## Window (rule 5)

- **Scored:** 2022–2026 regular season, every week with results (2026 through the latest graded week), every position.
- **Players:** baseline residuals exist for 2021–2026 only. The live recipe trains from 2020 (`FIRST_TRAIN`, NUMBERS
  N1), so 2021 is its first test season. Range models for season S fit on residuals from 2021 to S − 1 (2022 fits on
  2021 alone).
- **K / D/ST:** `ours()` is hand-set, not fit, so its residuals can go back as far as the stats and lines go. Fit on
  every earlier season the panel has (K rows in data/stats, D/ST rows from `extract_drives.py`'s `build_def()`
  counting, lines from `games.csv`; weeks 3+, as Stage 2). The panel printout states the first season.
- **Weather flags:** the historical forecast source (2022–2026, the Stage 1 forecast test). Earlier rows have no
  weather (missing, not zero).
- Every printout states its seasons, weeks and row counts.

## Models (all walk-forward by season; each predicts P20, P50, P80)

| Name | What | Role |
|---|---|---|
| `flat` | per position, P_q = proj × the q-quantile of actual / proj on training rows (proj > 0) | the bar to beat |
| `scaled` | per position, P_q = proj + sqrt(proj + 1) × the q-quantile of (actual − proj) / sqrt(proj + 1) | challenger: spread grows with the projection |
| `qgbm` | boosted quantile regression on the inputs below, one model per quantile | challenger |
| `qgbm_nowx` | `qgbm` without the weather flags | challenger and ablation (weather's share) |

- `qgbm` uses `pl_base.py`'s boosting settings (depth 4, rate 0.04, 300 rounds, 40 rows a leaf, L2 5): no new
  hand-set fit numbers. Players pool the four positions with position as an input; K and D/ST fit apart.
- Quantiles are sorted after prediction so P20 <= P50 <= P80. Player and K ranges are floored at 0 (D/ST can score
  below 0).

**Inputs (all known before kickoff):**
- Players: projection, position, snap share / targets / carries / xFP (last 4), week-to-week spread of his earlier
  games this season, games played, TD dependency (share of his earlier points this season that came from TDs),
  implied team total, spread, game total, weather flags.
- K / D/ST: projection, implied team total, opponent implied total, spread, game total, indoor, weather flags.
- Weather flags (Gemini's left-tail set): `rain_heavy` (>= 6 mm), `wind_20p` (>= 20 mph sustained), `cold_le20`
  (<= 20 °F, dry), indoor games all 0. The cuts and the flag function are Stage 1's (`run_weather_lab.py flags()`,
  loaded from its source).

## Scoring

- **Coverage** per position and overall: share of weeks below P20 (strictly), inside, above P80 (strictly). Target
  20 / 60 / 20. Also by projection third within position (conditional coverage: a flat band can be right on average and
  wrong at both ends), and by season.
- **Pinball loss** at 0.2, 0.5 and 0.8, and their mean (the headline). Lower is better.
- **Range:** paired week-cluster bootstrap, 3,000 resamples of season-weeks, on the mean-pinball difference
  (challenger − flat). Full-sample point differences are printed apart from bootstrap means (rule 2).
- **Bonferroni:** three challengers, so each range is at 1 − 0.10 / 3.
- **Pass** (per position), all three:
  1. the mean-pinball range is below 0;
  2. it's lower in at least 4 of the 5 seasons;
  3. each tail's coverage is within 3 points of 20% (17–23%).
- **Non-degenerate (rule 4):** each challenger must differ from `flat` on at least one row; the printout counts rows
  whose P20 or P80 moved by more than 0.1 point. A challenger that equals `flat` fails.
- **Failure injection (rule 4):** a weather row with missing values must reach `qgbm` as missing, not zero; the panel
  self-test checks it.

## Hand-set numbers in this plan (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| Quantiles | 0.2 / 0.5 / 0.8 | the Stage 1–3 brief (owner, Dec 17) |
| Coverage tolerance | ±3 points a tail | this plan (no source; on the rework list if anything passes) |
| Seasons won | 4 of 5 | Stage 1's bar |
| Bootstrap | 3,000 season-week resamples, 90%, Bonferroni k = 3 | the lab convention (NOTES section 6) |
| Weather cuts | 6 mm, 20 mph, 20 °F | Stage 1 PLAN (weather research) |
| Boosting settings | depth 4, rate 0.04, 300, 40, L2 5 | `pl_base.py` (the live recipe's) |
| `sqrt(proj + 1)` | the +1 | this plan (keeps 0 projections finite; no source) |

## Correction after the run (Dec 17)

"Past Sleeper projections aren't archived" (Centre, above) is wrong. `data/archive/sleeper-proj-2022…2025.csv.gz`
holds them, and `proj_topdown/blend_groups.py` already uses them. So ranges around the shown (blended) number can be
scored on 2022–2025 (no 2026 archive), and that rerun replaces the "untested" flag. This run's results stand as they
are: ranges around our own number.

**Rerun rules (set before the rerun ran):**
- Players are centred on the blend, scored 2022–2025. K / D/ST keep `ours()`: build_proj.py blends QB–TE only.
- Range models are fit as before, on residuals around ours, with no weather inputs (Gemini's call). They move onto the
  blend two ways: `qgbm_shift` (the shown number plus qgbm's offsets) and `qgbm_swap` (qgbm with its projection input
  set to the shown number).
- Bonferroni k stays 3.
- Seasons won: **3 of 4**, Stage 1's two-thirds rounded up (a new hand-set number for the four-season window).

## Stop

Print the coverage and pinball tables, commit locally, and stop for Gemini's audit before any range or drawer wiring
in `index.html`.
