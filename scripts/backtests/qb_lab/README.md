# QB college-input lab (Dec 14 2026): result

Plan: PLAN.md, committed in 13981e1 before any candidate was computed. Script: qb_lab.py; full output: qb_lab_out.txt.
Gemini's earlier runs, reproduced: verify_gemini.py / verify_gemini_out.txt. Read-only; nothing on the site changed.

**Window:** 150 drafted QBs, classes 2011-2023 (13 classes; 30 had a 20+ season in Years 1-3, 38 a 16+ season),
held out one class at a time in qb_model.py's own fit (C = 0.3).

## Result: none of the 15 passes

| Candidate | n | 20+ log-loss change (90% class range) | Round 1 AUC (base 0.792) | Beats shuffles |
|---|---|---|---|---|
| C1a best-season rushing share (replaces final) | 142 | +0.0032 (-0.0146 to +0.0175) | 0.734 | 100% (trivial for a replacement) |
| C1b career rushing share (replaces final) | 142 | +0.0103 (-0.0086 to +0.0258) | 0.742 | 97.0% (trivial) |
| C2a log(career pass attempts) | 149 | +0.0054 (-0.0046 to +0.0210) | 0.763 | 26.0% |
| C2b college games with 15+ attempts | 149 | -0.0013 (-0.0068 to +0.0048) | 0.773 | 83.5% |
| C2c 6+-game seasons | 149 | -0.0017 (-0.0066 to +0.0034) | 0.768 | 80.5% |
| C3a final-season sack rate | 129 | +0.0006 (-0.0050 to +0.0069) | 0.766 | 71.0% |
| C3b final-season yards / attempt | 142 | +0.0065 (-0.0039 to +0.0179) | 0.763 | 13.5% |
| C3c final-season adjusted net yards / attempt | 129 | -0.0002 (-0.0197 to +0.0222) | 0.763 | 78.5% |
| C3d final-season TD rate | 142 | -0.0069 (-0.0282 to +0.0154) | 0.806 | 94.5% |
| C3e final-season INT rate | 142 | -0.0040 (-0.0215 to +0.0178) | 0.780 | 93.0% |
| C4a age at draft | 150 | +0.0041 (+0.0020 to +0.0065) | 0.761 | 52.5% |
| C4b early declare | 150 | +0.0053 (+0.0018 to +0.0095) | 0.761 | 32.0% |
| C5a height | 139 | +0.0033 (-0.0026 to +0.0106) | 0.766 | 44.5% |
| C5b weight | 139 | +0.0021 (+0.0004 to +0.0040) | 0.775 | 62.5% |
| C5c weight under 210 | 139 | +0.0105 (-0.0006 to +0.0252) | 0.785 | 36.5% |

Negative is better. The changes are full-sample point differences; the ranges are from 3,000 paired class resamples.
Pass = range entirely below 0, Round 1 AUC above 0.792, and beating 95% of 200 within-class shuffles.

- Nothing separates Round 1 QBs beyond what draft pick and final-season rushing share already do. Best-season and
  career rushing are worse than the final season; experience, sack rate and passing efficiency are inside the noise;
  age at draft, early declare and weight are worse out of sample (their ranges sit above 0).
- Closest: final-season TD rate (Round 1 AUC up to 0.806, beats 94.5% of shuffles) but its range runs from -0.028 to
  +0.015 and it makes the 16+ odds worse (+0.0094). With 15 candidates, one near miss is what chance gives. Not a
  lead to act on; the only fair check left is a class it hasn't seen (2024, once its Year 3 finishes).
- So, at QB, the January work is the tiers (R30), not a new input. Gemini's proposal, reproduced: TE's 50 / 25 / 10
  cuts on the QB odds (24 / 14 / 32 / 80 QBs; 71% / 43% / 9% / 5% had a 20+ season in Years 1-3; the top tier leads
  the second in 96% of resamples, against 48% today). Filed as R30's starting point; the owner decides in January.

## Where I'd look hardest for my own error

- One file was fetched during the first run (Dec 14 16:14): qb_model.carry_share, the real helper the first
  self-check calls, needed the 2009 college sack season for the 2011 class and fetched it, as the model does. The lab's
  own reading had run before it and estimated 2009's sacks, so C1a / C1b (the only inputs that read seasons before the
  final one) moved slightly in the rerun (+0.0022 -> +0.0032, +0.0092 -> +0.0103); no verdict changed. The script now
  runs carry_share first, and two more runs match qb_lab_out.txt exactly. PLAN.md's "nothing downloaded" was wrong
  for that one file.

- The baseline here uses carry_share's recomputed final share (self-check 1: identical to the helper for all 150).
  For 10 of 142 QBs it differs by more than 0.05 points from the stored history in data/qb-cs.csv (the cache has moved
  since it was written), so this run's baseline AUCs are 0.001-0.006 off the shipped file's (Round 1 0.792 against
  0.794); log loss matches to four decimals. Every candidate was scored against this run's baseline.
- The 2014 class's final college season (2013) doesn't mark sacks: 13 QBs have no sack rate or ANY/A and were filled
  with the fold median.
- Coarse inputs: seasons with 6+ games has 5 values, age at draft 6 (whole years in the nflverse file), so a finer
  age (birth dates) wasn't tested.
- Experience counts only the six seasons before the draft that the box-score files carry, as carry_share reads them;
  FCS seasons ESPN doesn't carry read low.
- 150 QBs and 30 hits: a real effect of the size of the TD-rate near miss would need many more classes to show.
