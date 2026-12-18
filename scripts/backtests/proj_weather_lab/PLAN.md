# Stage 1: residual weather and dome lab (pre-registered Dec 17 2026, before any run)

Branch `swarm/proj-lab`, shadow mode. Nothing in `data/` or `scripts/proj/` changes until Gemini has audited the
results. Sources are named by what they are ("weather research" for the outside study the brief draws on, Patch 123).

## Question

Our weekly projection already uses the betting line: implied team total, opponent total, spread and game total. Does
game-window weather (or a dome) still move player and K / D/ST scoring after that, by position? Only what the line
misses counts.

## Window (rule 5)

Test seasons **2021–2026**, regular season, every week with results (2026 through the latest graded week).
- `build_proj.py` trains from 2020 (`FIRST_TRAIN`, NUMBERS N1, no recorded reason), so 2021 is the first test season
  with a full earlier season to train on.
- Betting totals exist for every regular-season game 2019–2026 (nflverse `games.csv`).
- Weather covers 2021–2026 for realized weather. The forecast sources start later: Historical Forecast from 2022, and
  Previous Runs at fixed leads from 2024 (GFS from 2021).
- Every printout states its seasons, weeks, player-weeks and games.

## Step 0: baseline parity (before any weather term)

- **QB / RB / WR / TE:** the live recipe, walk-forward by season. Use `scripts/backtests/proj_topdown`'s pipeline: the
  `bt` hook in `build_proj.py` gives `train.pkl` / `F.pkl` / `games.pkl`, and `pl_base.py` fits the 50/50 ridge +
  boosting. Rerun it as-is on 2021–2026. Parity: the README's printed 2022–2026 live-recipe MAE (4.729, data through
  Week 12) is reproduced on the same weeks within 0.005 before the window is extended.
- **K / D/ST:** the Schedule Edge model as `kdst_log.py` ports it (`ours()`), with each season's lines taken from
  `games.csv`, not this season's `lines.json`. Parity: its numbers match `data/projlog/*-kdst.json`'s `ours_k` /
  `ours_dst` for the logged 2026 weeks within 0.05 points.
- If either parity fails, stop and report. No weather test runs on an unmatched baseline.

## Weather data (`fetch_weather.py`, run on GitHub Actions; the lab workspace can't reach the host)

- **Stadiums:** `stadiums.json` maps nflverse `stadium_id` to lat / lon and roof type. Dome means a fixed roof (SoFi
  counts as indoor). For retractable roofs, nflverse's per-game `roof` decides. Every game where nflverse's roof
  disagrees with the lookup is printed; for example, several 2026 international open-air venues are listed as dome.
- **Window:** kickoff to kickoff + 3h15m. The window takes the hourly rows it overlaps (from an on-the-hour kickoff, that
  is 4 hours). Rain and snowfall are summed; sustained 10 m wind and temperature are averaged. Gusts are not fetched.
- **Sources:**
  - realized (ERA5 archive);
  - historical forecast: stitched from the first hours of each model run, so near-realized and not a pregame forecast.
    It adds `precipitation_probability`;
  - previous runs at fixed 1- and 2-day leads: the zero-lookahead test.
- **Indoor games** (dome, or retractable listed closed) get no weather terms. They enter only through the dome terms.

## Terms tested (all hand-set from the brief; one family at a time, then all kept terms together)

| Family | Terms | Who | Cut points |
|---|---|---|---|
| Rain | light, heavy | QB, WR, TE, K penalty; RB receiving part only; D/ST boost heavy only | light > 0 and < 6 mm; heavy >= 6 mm |
| Forecast rain | rain probability >= 50% | QB, WR, TE, K | forecast sources only; not when snow > 0 or temp <= 34 °F |
| Snow | light, heavy | RB boost (both); K penalty (both); QB, WR, TE penalty heavy only | light > 0 and < 1.27 cm (0.5 in); heavy >= 1.27 cm |
| Wind (sustained) | 15–19, 20+ mph | QB, WR, TE, K penalty; D/ST boost at 15+ | 15 <= w < 20; w >= 20 |
| Cold | dry and <= 20 °F | QB, WR, K penalty | rain = snow = 0 |
| Dome | `dome`, `road_in_dome` | WR, K boost (every position reported) | `dome`: indoor game; `road_in_dome`: away team whose home stadium is open-air, playing indoors |

**Left out on purpose** (weather research finds no added signal, and leaving them out keeps the number of looks down):
wind gusts; heat > 85 °F; a dome team on the road in bad weather; QB-specific bad-weather skill; RB wind boosts; a
deep-aDOT WR wind term.

**Form:**
- Each term multiplies the baseline projection: `proj × (1 + b)`.
- `b` is fit on training seasons only, by least squares on the residual (actual − baseline), separately per position.
- For RBs the rain term applies to the receiving share of his projection (from his training-season receiving share).
- Walk-forward: fit on seasons before the test season, then score it.
- Cells with fewer than 20 player-weeks in training get b = 0, and the printout says so.

## Scoring

- **Per position** (QB, RB, WR, TE, K, D/ST): MAE, RMSE, bias and Spearman rank correlation within week. Shown twice:
  for all games, and for weather-affected games only (any term non-zero). Baseline vs each family vs all kept terms.
- **Range:** paired week-cluster bootstrap, 3,000 resamples of season-weeks, 90% range on the MAE difference
  (challenger − baseline). Point differences on the full sample are printed apart from bootstrap means (rule 2).
- **Bonferroni:** across families within a position, each family's range is at 1 − 0.10 / k.
- **Pass:** a family passes at a position only if all three hold:
  - its MAE range is below 0 on all games;
  - it isn't worse on weather-affected games;
  - it's better in at least 4 of the 6 test seasons.
  Families that pass are combined once, and the combination must pass the same bar.
- **Non-degenerate (rule 4):** every family must move at least one player-week (b ≠ 0 somewhere). A family that moves
  nothing is reported as failed, not passed.
- **Each source** (realized, historical forecast, previous runs d1 / d2) is scored separately. A term goes live only if
  it passes on a forecast source (previous runs, or historical forecast where previous runs is too short). The live
  site only has forecasts.

## Hand-set numbers in this plan (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| Rain cuts | 0 / 6 mm | weather research (owner's brief, Dec 17) |
| Snow cut | 1.27 cm (0.5 in) | same |
| Wind cuts | 15 / 20 mph | same |
| Cold cut | 20 °F, dry | same |
| Forecast rain | 50%, not at <= 34 °F | same |
| Window | kickoff + 3h15m | the brief (a game's length) |
| Min cell | 20 player-weeks | this plan (no source; on the rework list if anything passes) |
| Bootstrap | 3,000 season-week resamples, 90% | the lab convention (NOTES section 6) |
| Seasons won | 4 of 6 | this plan (two-thirds, as other labs' bars) |

## Amendments before the first run (Dec 17, after Step 0, before any weather term was scored)

- **Step 0 passed.**
  - Players: the live recipe reproduces the README's 4.729 exactly on its weeks (2022–2026 through 2026 Week 12,
    24,562 player-weeks); it is 4.724 through 2026 Week 14 (25,131).
  - K / D/ST: `ours()` with each snapshot run's own lines (data/lines-log.csv) matches every team within 0.05 for
    Weeks 14 and 15, first and last snapshot. Week 13 misses on some teams; that week has the duplicate snapshot fixed
    in Batch A (a second write under the same stamp, taken with other lines), so its two copies can't both match one
    set of lines.
- **Weather is scored on 2022–2026, not 2021–2026** (data limit). The terms are fit walk-forward on earlier seasons'
  baseline residuals. 2021 is the first season the baseline itself can score (trained on 2020), so it has no earlier
  residuals to fit on: it is used for fitting only. **Seasons-won bar: 4 of 5** (the plan's two-thirds, rounded up).
  The baseline is still reported on 2021–2026.
- **Forecast sources fit and score only where they have data.** Historical forecast from 2022 scores 2023–2026.
  Previous runs is mostly 2024 on, so it may score 2025–2026 only; the printout states it, and a term needs that
  source's own pass.

## Forecast-source limit (Dec 17, after the pregame run)

The previous-runs (pregame) source returned weather only from 2024 (457 games), so its terms are fit on about 64 games
and scored on 2025–2026: too little to judge. A GFS-only request was considered and dropped. Open-Meteo's docs give GFS
a March 2021 start for 2 m temperature only, put most models from January 2024, and don't mention precipitation
probability. The forecast test is therefore the **2022–2026 historical forecast** (stitched short-lead runs, so close to
realized weather). Read a pass there as "rain the forecast already knew at kickoff", not as a multi-day pregame
forecast. The live wiring has to use a same-day forecast for the same reason.

## Stop rule

The run reports and stops: the results table, written to `out/`, and this PLAN. No promotion, no live forecast
plumbing and no page pills until Gemini has audited Stage 1. Stage 2 (drive-outcome kicker curves) and Stage 3
(component projections with team scaling and simulations) are separate plans.

## Where I'd look hardest for my own error

- Kickoff times: nflverse's `gametime` is US Eastern for every game, international ones included. A wrong offset
  would shift the window.
- ERA5's grid cell versus the stadium itself. Rain totals in particular can be off for one stadium.
- Retractable roofs: nflverse's per-game `roof` is the only source, and 11 games have none.
- Forecast leakage: the historical forecast source is near-realized. Only previous runs is a true pregame forecast,
  and before 2024 only one model (GFS) has it.
- Few heavy-snow and 20+ mph games: their ranges will be wide, and a pass there needs the seasons-won bar too.
