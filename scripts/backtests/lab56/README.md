# Lab 56: volume inputs or an unfrozen blend against Role Forecast v2 (Dec 13 2026)

Plan filed first: `lab56_plan_volume_unfrozen.txt` (7:04am Central, commit d58ac07). Spec: Gemini's Lab 56 draft, with
the edits listed at the bottom of the plan, made before filing. Run: `python3 l56.py <repo>
../lab55/step0_role_forecast_blend_out.txt`, about 25 seconds. Printout: `l56_out.txt`.

**Window:** seasons 2016-2025 (10). RB 5,707 windows / 906 player-seasons / 305 players, WR 9,455 / 1,498 / 471,
TE 4,404 / 777 / 247. Target: PPR PPG over the next 4 games.

**Step 0:** exact. The lab's RF reproduces role_forecast_blend.py's printout line for line, and every season's weeks
are 1-17 or 1-18 (regular season only).

**Challengers:**
- RF10: the five inputs, last 4 and season to date fit jointly (10 inputs), with alpha chosen inside each fold.
- RF_VOL: the shipped structure with carries, targets and receptions per game added.

The gain is RF's miss minus the challenger's, so positive = the challenger is closer. "Equal-season mean" is the
mean of the 10 season gains, and the t-statistic is computed from those 10 seasons. "Pooled" is the window-weighted
full-sample difference.

| Position | Challenger | Equal-season mean gain | t (needs 2.262) | Seasons better | Halves | Earlier seasons only | Verdict |
|---|---|---|---|---|---|---|---|
| RB | RF10 | +0.0000 | 0.00 | 5 of 10 | +0.0052 / −0.0052 | +0.0015 | no |
| RB | RF_VOL | −0.0049 | −1.50 | 3 of 10 | +0.0024 / −0.0121 | −0.0103 | no |
| WR | RF10 | +0.0144 | 1.74 | 8 of 10 | −0.0028 / +0.0315 | +0.0124 | no (t, first half) |
| WR | RF_VOL | −0.0000 | −0.01 | 6 of 10 | +0.0024 / −0.0025 | −0.0015 | no |
| TE | RF10 | −0.0014 | −0.32 | 5 of 10 | +0.0041 / −0.0068 | −0.0106 | no |
| TE | RF_VOL | −0.0058 | −1.64 | 3 of 10 | −0.0055 / −0.0061 | −0.0077 | no (also rank) |

**Verdict: nothing passes.**
- Volume inputs make the forecast slightly worse at every position. The shares and PPG already carry what carries,
  targets and catches know.
- Unfreezing the blend does nothing at RB or TE.
- At WR, unfreezing the blend is the closest call. It was closer in 8 of 10 seasons by about 0.014 PPG, but its t of
  1.74 is short of the 2.262 needed, and it lost 2016-2020 overall.

**Seen after the run (descriptive; not part of the pass rule):**
- **RF runs low on its top tenth.** On the 10% of windows with the highest RF forecasts, RF averages below what
  happened, by 0.395 PPG at RB, 0.351 at WR and 0.274 at TE.
- **RF10 closes most of that gap at WR.** WR goes from −0.351 to −0.083; RB goes to −0.351 and TE to −0.238. This could
  be a target for a separately planned calibration lab.
- **RB and TE alpha choices sat at the top of the grid.** Inner CV picked 100, the largest value offered, in every
  held-out fold. A wider grid might have chosen more shrinkage. With the grid fixed in the plan, that would be a new
  test.

## Where I'd look hardest for my own error

1. **Overlapping windows.** Windows within a season overlap, so the t-test across 10 season gains is the honest unit,
   not the window counts.
2. **The grid edge at RB / TE** (above): RF10 there was tested with an alpha the CV wanted to push past.
3. **Top-decile reading:** the windows are picked by RF's own highest forecasts. That selection tilts toward RF looking
   too high, yet it reads too low, so the shortfall isn't a selection artifact. The challengers are scored on RF's
   windows, not their own top tenth. A fair calibration test bins every model by its own forecast and needs its own
   plan.
4. **Window:** 2016-2025 only. The 2013-2015 stats files aren't built yet (next stats refresh).

## Gemini's review (Dec 13, after the run; checked here)

- **Verdict unchanged.** Gemini read l56.py against the plan and found nothing that flips a call.
- **The RF10 alpha grid was too small for these sample sizes.** scikit-learn's Ridge penalty doesn't scale with the
  number of rows. With about 5,000 windows and the last-4 / season inputs correlated at about 0.85, alpha 100 keeps
  99% of their shared direction and 88% of their difference, which is barely any shrinkage. Checked: 0.989 / 0.882.
  Any future ridge lab should scale the grid with the row count. RF_VOL's fixed alpha 1 is close to plain least
  squares for the same reason.
- **WR RF10 misses even a single-test bar.** Without the two-challenger adjustment the bar would be t 1.833, and RF10
  got 1.74. A one-sided signed-rank test on the 10 season gains gives p 0.13.
- **After looking:** all four WR folds where inner CV picked alpha 100 came out positive. The two big losing seasons,
  2017 and 2020, both had alpha 10.
- **Correction to Gemini:** Gemini said a recalibration would only matter "if you ever surface raw PPG forecasts".
  The site already shows one: the "≈ PPG" number beside Role Fcst on the Stats tab, the phone cards and the player
  card. So the top-decile shortfall is visible to users.
