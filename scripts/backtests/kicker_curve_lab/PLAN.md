# Stage 2: drive-outcome kicker curves and D/ST sub-models (pre-registered Dec 17 2026, before any fit)

Branch `swarm/proj-lab`, shadow mode. Nothing in `data/` or `scripts/proj/` changes until Gemini has audited the
results. Data: `extract_drives.py`, which reads nflverse play-by-play 1999–2026 and writes 169,089 drives and 14,344
team-games to gitignored `proj_raw/`. Its D/ST lines come from `build_stats.py`'s own `build_def()`; on 2026 they match
the site's stats file exactly (416 of 416 team-games).

## Window (rule 5)

- **Fit window: 2018–2026** (owner, Dec 17), for a data reason. The kicking environment changed: 50+ yard attempts were
  about 1% of drives in 1999–2010 and are 4.5–4.8% in 2024–2026; TD drives went from about 17% to about 23%
  (`extract_out.txt`). Older seasons would pull the long-FG curve toward kicking habits that no longer hold.
- **Walk-forward scored: 2022–2026**, matching Stage 1. Each test season is fit on 2018 through the season before it.
- **Sensitivity check:** a fit window of 2011–2026, which starts at the jump in long attempts. It's reported beside the
  main window; it is not a second test.
- Every printout states its seasons, games and team-games.

## Baselines (Step 0)

- **K:** `kdst_log.ours()` (the Schedule Edge K model), with each season's closing lines from `games.csv`. This is the
  Stage 1 K panel.
- **D/ST:** the same `ours()`. It reads D/ST rows from the stats files, which carry them for 2026 only. For earlier
  seasons the lab writes temporary copies of `data/stats/<season>.json` with the extracted rows added; `data/` itself
  is never written.
  - Parity: the 2026 projections from those copies equal `ours()` on the real 2026 file within 0.01 points.
- **Scoring:** standard (`K_STD_SC` / `DEF_STD_SC`), as the live K / D/ST scorecard uses.

## Challengers

### 1. Drive-outcome kicker curve

- **Model:** a multinomial logistic on each drive's ending: Punt, FG50, FG40, FG30, FG20, TD. Inputs, all known before
  kickoff:
  - the offense's rolling share of each zone (games before this one; shrunk toward the league share with a prior worth
    N_PRIOR drives);
  - the opponent defense's rolling zone shares allowed (same shrinkage);
  - the offense's rolling 4th-down go rate;
  - implied team total and spread.
- **Expected K points:**
  - drives a team gets: from implied pace (that season's rolling drives a game for the two teams);
  - × zone probabilities;
  - × the kicker team's shrunk make rate by distance band (rolling, shrunk toward the league band rate);
  - plus PATs from expected TDs × the shrunk PAT rate;
  - in standard K scoring.
- **Favorite / underdog split:** the same model with a spread-sign interaction on the zone terms. A separate family.
- **Report by week slice:** Weeks 1–4, 5–8, 9–12, 13–17/18, since early-season rolling rates are thin.

### 2. D/ST sub-models

Each component is fit separately, then combined into standard D/ST points:
- **Sacks:** Poisson. Inputs: the defense's rolling sack rate, the opponent offense's rolling sacks-allowed rate, and the
  spread.
- **Turnovers (INT + FR):** Poisson. Inputs: rolling takeaway rate, the opponent's rolling giveaway rate, the spread.
- **Points allowed:** the opponent's implied total, plus a residual model on the opponent's rolling scoring and this
  defense's rolling points allowed. The points-allowed scoring buckets are taken over a fitted distribution:
  - normal, with its spread fit on the training residuals.
- **Yards allowed:** fit and reported, but not scored (standard DEF scoring has no yards key).
- **TDs, safeties, blocks:** league rolling rates (rare events: no team model).
- **Comparison:** against the single-target baseline (`ours()` D/ST).

## Scoring

- **Per family:** walk-forward MAE, RMSE, bias and within-week Spearman rank. Reported overall and on the
  **top-10 streaming picks**: each week's 10 highest projections among teams under 80% rostered, or simply the top 10
  when there's no rostered data (the backtest has none).
- **Range:** paired week-cluster bootstrap, 3,000 resamples, 90%, Bonferroni across the families tested at a position.
- **Pass:** all three of these hold:
  - the MAE range is below 0;
  - the challenger is better in at least 4 of the 5 test seasons;
  - its Spearman rank is not worse.
  Each family must move at least one prediction (rule 4).

## Hand-set numbers (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| Fit window | 2018–2026 (sensitivity 2011–2026) | owner, Dec 17; the long-FG shift in extract_out.txt |
| Zone cut points | FG distance 50 / 40 / 30 | drive-outcome kicker curve brief |
| Shrinkage prior N_PRIOR | chosen once on 2018–2021 by log loss, from {10, 20, 40} drives, then frozen | this plan |
| Make-rate shrinkage | 20 attempts a band toward the league rate | this plan (no source; rework list if it passes) |
| Streaming pool | top 10, under 80% rostered | the live Streamers rule |
| Bootstrap / bar | 3,000, 90%, 4 of 5 seasons | the Stage 1 plan |

## Amendments, set before results were read (Dec 17), and what the run showed

- **Rolling window:** the previous 17 team-games (one season's worth), across season lines. It's a hand-set number: NUMBERS
  row on promotion, no source.
- **Make rates:** league rates by band from the training seasons. The extract has no kicker ids, so the PLAN's
  kicker-specific shrunk rate wasn't possible; it's deferred.
- **N_PRIOR grid is degenerate (rule 4):** 10, 20 and 40 give the same 2021 drive log loss to 4 decimals (1.1712). With
  about 200 drives in a 17-game window, the prior barely moves the shares. The grid is reported as not differentiating,
  not as a choice.
- **Baseline D/ST for 2022–2025:** `ours()` read temporary stats copies whose D/ST rows came from `build_def()` on that
  season's play-by-play. 2026's rows are identical to the site's file (416 of 416 in `extract_out.txt`).

## Stop rule

Report and stop. Results go to `out/`; nothing goes live until Gemini's audit. Stage 1's pregame-forecast results join
the same handoff when that file lands.

## Where I'd look hardest for my own error

- **Leakage in rolling rates:** each rolling rate must use only games before the target game, including across a season
  boundary, where it carries the prior season shrunk.
- **Drive counts:** `fixed_drive` splits, and end-of-half drives counted as punts. The Punt zone is "everything else",
  and its share moves with clock rules.
- **Kicker continuity:** make rates belong to the team's kicker, not the team. A mid-season kicker change resets the
  rate toward the league band rate.
- **Points-allowed buckets:** the scoring is a step function, so a distribution with the wrong spread biases expected
  points even when the mean is right.
- **The baseline's past seasons:** `ours()` reads temporary stats files built from extracted rows. A mismatch there
  would make the baseline look worse than it is; the 2026 parity check guards it.
