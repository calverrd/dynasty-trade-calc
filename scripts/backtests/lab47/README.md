# Lab 47: WR odds fitted through B2S first (Dec 11 2026; Gemini's spec)

Question (Gemini, sent on by the owner): fit the WR hit odds the way the RB / TE odds are fitted (ridge alpha 5 on
log(1 + B2S), then a one-input logistic to each mark: rbte_model.calibrated, reused as is) instead of straight to
the 71 14+ hits. Plan and rule filed before the run (time and hash in the builder's lab log). Lab only.

Step 0: the shipped WR odds rebuilt for all 449 settled WRs, max difference 0.00. B2S known for 414 (2011-2023).

| | 14+ held out | 12+ held out | 14+ walk-forward 2016-2024 | pass |
|---|---|---|---|---|
| B1 two-stage, shipped inputs | +0.0037 (97.5th pct +0.0092), 6 of 14 | -0.0023 (90% -0.0036 to -0.0011), 13 of 14 | -0.0072 (90% -0.0106 to -0.0036), 8 of 9 | no |
| B2 two-stage, V3 for early breakout | +0.0021 (+0.0114), 5 of 14 | -0.0046, 10 of 14 | -0.0127 (90% -0.0211 to -0.0049), 7 of 9 | no |

Rule: 14+ held out with the 97.5th percentile below zero, walk-forward 14+ better, 12+ not worse. Both fail the
first condition (worse at 14+ held out).

Diagnostic after the results (l47_diag.py): the 14+ loss sits in the older classes (B1 by era: 2011-15 +0.0066,
2016-19 +0.0104, 2020-24 -0.0040; B2 +0.0145, +0.0005, -0.0084). The 14+ mark counts any season so far, so older
classes include late bloomers that B2S (Years 1-3) never sees; on recent classes the two-stage fit is better. A
guess that fits the pattern, not a tested claim.

Secondary, B2S itself (414 WRs): within-class rank held out log_rank 0.660, + early_declare 0.658, + early breakout
0.675 (raw-scale fit 0.679), + V3 0.662; walk-forward 0.641 / 0.638 / 0.662 / 0.639. On B2S the 20.0 cutoff ranks
better than V3; RMSE / MAE are level between them (raw fit 4.05 / 3.17 vs 4.04 / 3.18).

Files: l47.py, l47_out.txt, l47_diag.py, l47_diag_out.txt.
