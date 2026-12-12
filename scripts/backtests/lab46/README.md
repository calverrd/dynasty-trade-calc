# Lab 46: challenger models for the best-two-seasons projection (Dec 11 2026)

Question (owner): can a different model predict B2S (best two of the first three NFL seasons, PPR PPG) better than
the shipped projection (scripts/predraft/b2s_proj.py)? Plan and pass rule filed before any run (time and hash in the
builder's lab log); lab only, nothing ships.

**Data.** Settled drafted players, classes 2011-2023: WR 414, RB 283, TE 183 (QB not run: no QB rows in the dataset).
Inputs from data/predraft-{wr,rb,te}.json joined to data/predraft_dataset.csv by name and class (WR 411 of 414
joined; the rest take the training median plus a missing flag). Pre-draft information only.

**Step 0.** The shipped projection (S0) rebuilt: every held-out value matches data/predraft-b2s.json (max difference
0.00 at all three positions; grades 0.675 / 3.17, 0.653 / 3.68, 0.666 / 2.59 reproduced).

**Challengers** (fixed before the run): C1 ridge on every pre-draft input tested so far (28 columns at WR including
lab 45's V3; 29 at RB; 24 at TE; alpha by inner leave-one-class-out); C2 gradient-boosted trees on the same inputs
(fixed settings, draft capital monotone); C3 the shipped inputs with a cubic spline on draft capital; C4 mean of C1
and C2. D0 = draft capital alone, for reference.

**Rule.** Each class held out, B2S mean squared error better than S0 with the 98.75th percentile of the change below
zero (5,000 class resamples; four tests); better walk-forward 2016-2023; within-class rank not worse.

**Result: none passes.** (l46_out_wr.txt, l46_out_rbte.txt)

| | S0 MSE | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| WR | 16.46 | +0.65 | +1.97 | +0.14 | +0.71 |
| RB | 22.16 | +0.00 | +4.28 | -0.59 (8 of 13 classes; 97.5% upper +0.13; walk-forward -0.28) | +1.19 |
| TE | 11.70 | +0.65 | +3.03 | -0.46 (9 of 13; 97.5% upper +0.23; walk-forward -0.70) | +1.12 |

Odds implied by a B2S score (logistic on the held-out score, fitted inside the training classes) did not beat the
site's own held-out odds at any mark (WR 14+ 0.3340 site vs 0.3413; RB 15+ 0.3436 vs 0.3521; TE 12+ 0.3385 vs 0.3539).

**Diagnostics, after the results (not part of the rule).** l46_diag.py, l46_diag2.py:
- C1 is worse than S0 at every alpha in a wider grid (best WR 16.99 at alpha 100 vs 16.46): the extra inputs add
  noise, not signal, at these sample sizes. C2 memorises: WR in-sample MSE 7.5, held out 18.4.
- C3's gain is the top of the draft: 92% of the RB gain from the 9 backs picked in the top 15, 69% of the TE gain
  from 3 tight ends. The straight log line projects a #2-#4 back at 23-28 PPG; the best B2S any back in 2011-2023
  posted is 26.8 (McCaffrey). Today it shows Jeremiyah Love (2026, pick 3) at 24.4; C3 fitted on all settled classes
  says 19.3 (Jeanty 20.4 vs 18.8).
- The Breakout Score percentile (bsp) is a fixed formula ranked across every WR in the file; no NFL outcomes go into
  it, so it gives S0 no head start here.

Files: l46.py (step 0 + run), l46_diag.py, l46_diag2.py and their outputs.
