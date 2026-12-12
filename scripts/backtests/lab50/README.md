# Lab 50: veteran next-year odds, RB / TE / QB, and missed-season veterans (Dec 12 2026)

Owner: "yes" to the plan (January J3 / J4 plus Gemini's Dec 12 ideas); amendment 1 before any run (owner: "how come we
don't grade it back to 2011?"): base seasons 2011-2024, each held out; walk-forward 2016-2024. Plan, amendment and
times are in the builder's lab log. Lab only: nothing ships before January.

Step 0 (l50_step0.py): every RB, WR and TE sell-table cell recounts exactly on 2015-2024, and the WR next-year
formula refits to the shipped coefficients (471 seasons, 288 repeated).

Grade: log loss each base season held out against the baseline (RB / TE: the sell table recounted without that
season; QB: the base rate, since QBs have no next-year odds today); pass = Bonferroni percentile below zero,
walk-forward better, top band within 5 points of what happened.

| | change vs baseline (held out) | Bonferroni pct | seasons better | walk-forward | top band said / did | pass |
|---|---|---|---|---|---|---|
| RB A1 formula | -0.0136 | +0.0290 | 9 of 14 | -0.0232 | 88 / 83 | no |
| RB A2 + receiving share | -0.0124 | +0.0301 | 10 of 14 | -0.0226 | 88 / 83 | no |
| RB A3 + career touches | -0.0164 | +0.0272 | 10 of 14 | -0.0256 | 88 / 83 | no |
| TE B1 formula | -0.0350 | +0.0118 | 8 of 14 | -0.0259 | 87 / 79 | no |
| TE B2 formula, PPG without TDs | -0.0515 | +0.0039 | 8 of 14 | -0.0411 | 88 / 79 | no |
| QB C1 formula (16+, 6-pt TDs) | -0.0597 | -0.0229 | 12 of 14 | -0.0596 | 89 / 86 | PASS |
| QB C2 + passing EPA per dropback | -0.0605 | -0.0209 | 12 of 14 | -0.0573 | 89 / 89 | PASS |
| QB C3 + rushing PPG and x age | -0.0588 | -0.0177 | 12 of 14 | -0.0609 | 89 / 86 | PASS |

QB at 20+ (reported): the C1 form against the base rate -0.0604 (90% -0.0880 to -0.0333), 11 of 14 seasons.
C2 and C3 add nothing measurable over C1 (-0.0008, +0.0009), so C1, the WR formula's form, is the simplest pass.

Missed-season veterans (D1, J3): 87 graded (12+ the season before, 1-7 games this season; 23 posted 12+ the next
season, 26%), fitted on all 935 veteran rows; 24 more played no games (25% posted 12+; not graded). Brier
0.1988 -> 0.1844 (skill +0.072; 90% -0.0540 to +0.0231), walk-forward -0.0185; 10-point bins hold 1-28 players and
miss by up to 91 points. No: the line keeps no percent.

Files: l50_common.py, l50_step0.py, l50.py, l50_out.txt.

## After the run: Fable's pre-run points (P50-1 to P50-7)

Fable read the plan as first filed (before amendment 1) at 7:28am; the run had started at about 7:16am, so these are
answered after the fact. l50_fable.py (reported only; no verdict changes):
- P50-1 (table smoothing): no held-out cell was 0% or 100%; Fable's smoothed table ((hits + base) / (n + 1)) scores
  RB 0.6409 (raw 0.6415), TE 0.6594 (raw 0.6606). Against it: RB A1-A3 -0.0129 / -0.0117 / -0.0157, TE B1 -0.0338,
  B2 -0.0502 (97.5th +0.0061). Same verdicts. Log loss was clipped at 1e-4 in both.
- P50-2 (rows with a SELL badge): QBs have no SELL table or badges, so the QB pass covers every row it would show
  on; RB and TE did not pass, so the badge split can't change a verdict.
- P50-3 (low bar for QB): most of the QB gain is this season's PPG. C1 against a one-input PPG logistic: -0.0086
  (90% -0.0203 to +0.0027), 9 of 14 seasons, walk-forward -0.0154 (7 of 9); against PPG + last season: -0.0056
  (90% -0.0153 to +0.0062), 11 of 14, walk-forward -0.0076. Age and last season help a little, not clearly.
- P50-4 (Part D, who counts): handled as amended: 1-7 games graded (87), 0 games reported (24; 25% posted 12+ the
  next season, so not "nearly always a miss").
- P50-5 (Part D bins): agreed, that rule can't be met at this size; record the bin part as "can't tell". Part D fails
  anyway on its Brier range (90% -0.0540 to +0.0231).
- P50-6 (rules 2 and 3): "better" is the point value; rule 3 was dropped by amendment 1.
- P50-7 (top band): the said / did figures are from the held-out predictions (each season by a fit that never saw it).
- Smaller: 14 seasons after amendment 1; seasons won are printed. C2 (EPA) did not add anything, so its data cost is moot.
