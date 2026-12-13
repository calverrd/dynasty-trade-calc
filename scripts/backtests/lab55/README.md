# Lab 55: does the usage score (Role Forecast) beat xFP/G? (Dec 12 2026)

Plan filed first: `lab55_plan_usage_vs_xfp.txt` (8:50pm Central). Run: `python3 l55.py <repo> step0_role_forecast_blend_out.txt`,
printout `l55_out.txt` (about 20 seconds). Windows and fits exactly as `../role_forecast_blend.py`, seasons 2016-2025.

**Step 0:** exact (the lab's Role Forecast reproduces role_forecast_blend.py's printout line for line).

| Position | Usage score miss | xFP/G (fitted the same way) | Usage score closer by | Seasons better | + xFP as a 6th input |
|---|---|---|---|---|---|
| RB (5,707) | 3.390 | 3.508 | +0.118 (90% +0.074 to +0.164) | 9 of 10 | -0.001: no |
| WR (9,455) | 3.163 | 3.216 | +0.053 (+0.021 to +0.084) | 7 of 10 | +0.008, first half worse: no |
| TE (4,404) | 2.454 | 2.540 | +0.086 (+0.050 to +0.120) | 9 of 10 | 0.000: no |

- **The usage score beats xFP/G at every position.** Raw season xFP/G (3.53 / 3.24 / 2.54) and raw season PPG (3.58 / 3.33 /
  2.64) are further off still.
- **xFP adds nothing once the five inputs are in**: the shares and actual points already carry what it knows.
