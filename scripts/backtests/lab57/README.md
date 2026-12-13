# Lab 57: a monotone curve on the Role Forecast's PPG (Dec 13 2026)

Plan filed first: `lab57_plan_rf_calibration.txt` (7:31am Central, commit 120a7a2). A 7:21am draft went to Gemini, and its
review was folded in before filing. Run: `python3 l57.py <repo> ../lab55/step0_role_forecast_blend_out.txt`, about 20
seconds. Printout: `l57_out.txt`.

**Window:** seasons 2016-2025 (10). RB 5,707 windows / 906 player-seasons / 305 players, WR 9,455 / 1,498 / 471,
TE 4,404 / 777 / 247. Target: PPR PPG over the next 4 games. Walk-forward from 2018 (RB, WR) and 2019 (TE).

**Step 0:** exact. RF reproduces role_forecast_blend.py's printout, all weeks are regular season, and the site's
UTIL_W2 constants reproduce from UTIL_W on these windows.

**Curves** on RF's held-out forecast:
- Q, a quadratic.
- H, a bend above the training 75th percentile.

Both are fit on inner out-of-fold forecasts, so the curve never sees the season it's scored on.

## Systematic decile bias (forecast − actual, PPG, equal-season mean; decile 1 = lowest forecasts)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | MADB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WR RF | −0.72 | −0.20 | +0.09 | +0.29 | +0.42 | +0.42 | +0.34 | −0.33 | −0.03 | −0.39 | 0.323 |
| WR Q | −0.20 | −0.07 | +0.01 | +0.10 | +0.15 | +0.15 | +0.10 | −0.47 | −0.00 | +0.11 | 0.137 |
| WR H | −0.49 | −0.08 | +0.13 | +0.27 | +0.32 | +0.26 | +0.11 | −0.58 | −0.07 | +0.02 | 0.233 |
| WR SITE (in-sample) | −0.73 | −0.19 | +0.10 | +0.30 | +0.39 | +0.50 | +0.33 | −0.30 | −0.08 | −0.40 | 0.331 |

At WR the problem isn't only the top: the Role Forecast reads low at both ends and high in the middle (a bowl shape).
The live site's constants show the same shape. RB and TE are in `l57_out.txt`. Their bottom and top deciles also read
low (RB −0.38 / −0.26, TE −0.42 / −0.31), with noisier middles.

## Pass rule results

| | G (MADB gain) | Jackknife t (needs 2.262) | Halves | Walk-forward | Top decile \|B_10\| | MAE / RMSE change | Verdict |
|---|---|---|---|---|---|---|---|
| WR Q | +0.187 | 3.96 | +0.051 / +0.153 | +0.207 | 0.386 → 0.111 | −0.009 / −0.011 | **PASS** |
| WR H | +0.090 | 2.43 | +0.030 / +0.078 | +0.101 | 0.386 → 0.020 | −0.002 / −0.003 | **PASS** |
| RB Q | +0.072 | 0.62 | +0.106 / −0.122 | −0.062 | 0.259 → 0.129 | +0.005 / −0.004 | no |
| RB H | +0.046 | 0.43 | +0.109 / −0.159 | −0.119 | 0.259 → 0.201 | +0.005 / −0.004 | no |
| TE Q | +0.077 | 1.28 | +0.107 / +0.001 | −0.021 | 0.306 → 0.038 | +0.003 / +0.000 | no |
| TE H | +0.069 | 0.85 | +0.107 / −0.046 | −0.034 | 0.306 → 0.007 | +0.004 / +0.001 | no |

- All curves were strictly increasing in every fold.
- Within-week Spearman is unchanged (same ranks), as expected.
- The calibration slope was already near 1 for RF (0.998 at WR). The miss is in the curve's shape, not its tilt.

**Verdict:** WR Q and WR H pass. Q is the stronger of the two: larger G, higher t, and the only one that also lowers
MAE and RMSE noticeably. RB and TE: no. Their curves improve the earlier seasons and lose the later ones and the
walk-forward view.

A pass is a January candidate for WR's "≈ PPG" only. Nothing ships during the playoffs, and the 0–100 score is the
owner's call.

## Where I'd look hardest for my own error

1. **These are the seasons that raised the question.** Lab 56 saw the top-decile shortfall on these same 10 seasons.
   Every curve was scored on a season it never saw, but the decision to test came from looking at this data. The first
   unseen check is the 2026 season once it's final; the 2013–2015 seasons, once built, are another.
2. **The year-to-year noise in the top decile stays large.** The systematic top-decile bias falls from 0.386 to 0.111,
   but the mean per-season |bias_10| only moves from 0.614 to 0.573. In any one season the top tenth still misses by
   about half a point either way. The curve removes the average lean, not the noise.
3. **Decile 8 at WR gets worse under Q** (−0.33 → −0.47). The full-curve gain outweighs it, but it's a real cost.
4. **Shipping on the site's own weights.** The site's forecast uses the Dec 4 UTIL_W weights, not this lab's refit. Its
   decile shape is nearly the same (WR MADB 0.331 vs 0.323), so the curve should carry over. A January ship should refit
   the curve on the site's own out-of-fold forecasts, or settle the UTIL_W gap first (NUMBERS.md).
5. **Q above the observed range.** A quadratic keeps bending past the highest forecast it was fit on. A January ship
   should cap it at the highest fitted forecast, and check it's increasing down to 0 (the plan's scope note).

## Gemini's review (Dec 13, after the run; checked here)

**No change to the WR verdict.** Gemini read l57.py against the plan: step 0, the leak-free inner out-of-fold fit,
tie-breaks, the monotone check and the jackknife all match. Its points:

- **The bowl shape has a plausible cause.** A straight line through a floored, right-skewed target under-reads both
  ends. That's a hypothesis, not tested.
- **The snooping risk is smaller than README point 1 made it sound.** Lab 56 looked only at decile 10; deciles 1-9 were
  first seen in this run. That's correct.
- **The decile 8 dip looks like noise.** Agreed as a reading. It's not tested.
- **January order: refit the base weights in one reproducible script first, then fit Q on top.** Don't layer Q onto
  the orphaned Dec 4 UTIL_W constants. Agreed.
- **Ship Q, not H, and cap the bend, not the output.** Above a cap point, keep Q's bonus fixed and continue at slope
  1, so ranks stay strict. Agreed, with the numbers below.

**Corrections, from `q_shape_after.py` (after the run, descriptive; printout `q_shape_after_out.txt`):**

- **The real WR curve bends a little harder than Gemini's back-solved one.** Fit on out-of-fold RF forecasts over all
  10 seasons: Q = 1.056 + 0.711 y + 0.0156 y². Gemini estimated 0.96 + 0.73 y + 0.0144 y².
  - At the 99th-percentile forecast (18.27) Q adds +0.99, not +0.85. At 22 it adds +2.26.
  - Its vertex is −22.7, so Q is increasing from 0 up (slope 0.71 at 0).
- **Uncapped, Q over-corrects the very top.** In the top 1% of WR forecasts (95 windows, 20 players), RF reads −0.53,
  and Q would flip that to +0.70. The 95-99th percentile bands read −0.89 and −0.95, and Q leaves −0.32 and −0.10.
  These bands are small (20-47 players). The cap point should be chosen in the January plan before 2026 is looked at.
- **The noise floor (Gemini's note on `noise_floor_check.py`).** Both its corrections are right:
  - the oracle carries its own averaging noise (about 1.2-1.3× a fixed-level floor);
  - drawing with replacement understates the floor by about 4%.

  The 4% puts the floor near 2.5 (RB), 2.4 (WR) and 2.0 (TE), not 2.6 for RB / WR. The conclusion stands: RF has
  little room left from in-season box scores alone.
