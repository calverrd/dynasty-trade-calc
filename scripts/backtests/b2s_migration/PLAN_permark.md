# B2S migration, the January candidate: per-mark fits made monotone — plan filed Dec 18 2026, before the January run

Owner (Dec 18), after the step 2 preview (b2s_step2_out.txt): the single-curve forms D1-D3 didn't pass at any
position, and the per-mark comparison model won, so it becomes the January candidate under its own plan. The parent
plan (PLAN.md) still governs the decision, the rungs, the window and the dataset; this file replaces only its "Model"
and "Grade" sections.

**Honesty note:** this model was chosen after seeing its 2011-2023 numbers, so those classes can't test it. The
January run's 2011-2023 grade is a confirmation of the recipe; the 2024 class (its Year 3 finishes with Week 18, unseen
by anyone) is the only fresh evidence, and it is small (about 30 WRs, 20 RBs, 12 TEs). The bar below says what each part
can and can't show.

## Model (fixed now; nothing tuned in January)
- Inputs (b2s_proj.py's): WR log(rank among the class's WRs + 2), Breakout Score percentile, early breakout; RB log(pick),
  college reception share; TE log(pick), college receiving-yard share. Missing = the training median; inputs
  standardised on the training rows.
- One L2 logistic per rung (C = 1.0, sklearn defaults otherwise): P(B2S ≥ rung), B2S from b2s_dataset.py (drafted
  position for the TE premium, today's nflverse files).
- Monotone across rungs by sorting each player's probabilities high to low (what the preview's baseline did), so a
  higher rung never reads above a lower one.
- Rungs: WR / RB 10-20 by 2, TE 8-18 by 2 (1.5 PPR), as the owner set. A rung with fewer than 15 hits in its training
  classes isn't fit; the page shows "under X%" for it, X = the next lower fitted rung's probability (a bound, not a
  number). On 2011-2023 that leaves out WR 18+ and 20+, RB 20+, and TE 12+ and up (preview counts: WR 18+ 9, 20+ 3;
  RB 20+ 7; TE 12+ 14, 14+ 6, 16+ 2, 18+ 1).
- **TE's tier rung (owner, Dec 18, decided before the run):** 12+ B2S (1.5 PPR) if the settled classes 2011-2024 hold
  15 or more TEs at 12+ (14 through 2023); if they hold 14 or fewer, TE keeps today's tiers and only the fitted rungs
  ship. WR and RB stay on 14+. The 12+ rung is then fitted like the others (it clears the 15-hit floor by definition).

## Window and runs (rule 5)
Settled classes 2011-2024 (lcs = 2026, set explicitly as p04_years13/PLAN.md step 2). Each class scored by fits that
never saw it (leave one class out); walk-forward from 2015 (fits on earlier classes only).

## Bar (filed now)
1. **Calibration, every fitted rung, held out, 2011-2024:** said vs did within 5 points, and the gap inside the 90%
   class-bootstrap range of 0. (A confirmation: the preview already met it on 2011-2023.)
2. **Against draft capital alone:** the same per-rung recipe on the anchor input only (WR log rank, RB / TE log pick).
   Ranked probability score over the fitted rungs, 90% class-bootstrap range of the difference below 0. Draft capital is
   the bar because the preview never ran this comparison, so it is a real test even on 2011-2023.
3. **Walk-forward from 2015:** rule 2 holds (the mean difference below 0).
4. **The 2024 class, fresh:** its ranked probability score not worse than draft capital alone's on the same 2024 players
   and its tier rung (WR / RB 14+, TE 12+) said vs did reported. Too small for a range; a loss here sends it to the owner
   rather than failing it outright.
5. **Reported, no rule:** AUC at the tier rung beside today's headline odds on their own any-season target (as the parent
   plan's rule 3; a drop over 0.02 goes to the owner), and the tier counts under today's cuts on the new probability.
Ship = 1-3 pass at the position, 4 is no worse, and the owner's go. Then the Year 2-3 version runs under its own plan
(same recipe plus Year 1 PPG and games), before any page change.

## Checks (CLAUDE.md rule 4)
- Parity: the 2011-2023 part of the January run reproduces the preview's baseline numbers (b2s_step2_out.txt) exactly.
- Monotone: no player's probabilities rise with the rung after sorting (asserted).
- Failure injection: a rung with under 15 training hits is not fit and is printed as a bound; a class with no hit at a
  rung still scores (its probability is the fit's, not 0).

## Hand-set numbers (rule 6, rows in NUMBERS.md when it ships)
C 1.0 (the per-rung baseline's in the parent plan; no comparison on record), the 15-hit fitting floor (the parent plan's
"reported, not graded" line), sorting for monotone (the preview's).
