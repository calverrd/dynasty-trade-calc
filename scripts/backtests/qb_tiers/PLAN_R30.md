# R30, QB tiers: four (TE's 50 / 25 / 10) against five (70 / 40 / 20 / 10). Plan, filed Dec 14 2026 before the new numbers

Owner (Dec 14): "Gemini proposed consolidating the qb matrix down to four categories instead of five ... I want you to
investigate that." Read-only: nothing on the site changes; tier lines are N53 (no source, R30) and a change is the
owner's call in January (fantasy-playoffs rule).

## What has already been seen (so it can't be a test here)

From qb_tiers.py (Dec 14) and verify_gemini.py (Gemini's proposal, reproduced): on the 150 QBs, five tiers give
10 / 17 / 17 / 26 / 80 QBs with 70 / 71 / 24 / 12 / 5% hitting 20+ in Years 1-3; four give 24 / 14 / 32 / 80 with
71 / 43 / 9 / 5%; resampling players, the top tier beats the second in 48% of draws (five) and 96% (four). Those numbers
suggested the question, so they are context, not evidence. Everything below is new.

## Population, targets, odds

- QB: the 150 drafted QBs with a Years 1-3 result, classes 2011-2023 (13 classes; 30 hit 20+, 38 hit 16+); odds = the
  held-out `ph` (20+) and `p2` (16+) in data/predraft-qb.json; the file's tiers are on `ph`.
- Context, the other positions on their own tiers and headline outcome (a season at the mark at any point, sc6, the
  Hit rates column): WR (70 / 40 / 20 / 10, 14+), RB (the same, 15+), TE (50 / 25 / 10, 12+), each the Prospects page's
  tier-table rows (`m.hist`: held out, tiered, 3+ finished seasons).

## Candidates (fixed now)

- T5: today's QB cuts, 70 / 40 / 20 / 10 (Blue Chip, Cornerstone, Contributor, Upside, Longshot).
- T4: TE's cuts, 50 / 25 / 10 (Blue Chip, Cornerstone, Upside, Longshot). No other cut set is tried: picking lines on
  these 150 QBs is what R30 is meant to avoid.

## Measures

1. Separation: for each pair of neighbouring tiers, the share of 5,000 class resamples (the 13 classes drawn with
   replacement, seed 7) in which the higher tier's hit rate is above the lower one's (a draw where either tier is empty
   counts as not above). On the 20+ target and the 16+ target.
2. Calibration: each tier's actual rate minus its mean odds, with a 90% range from the same class resamples.
3. Size: players per tier (N113's line is 15).
4. Resolution: each player's forecast is his tier's hit rate in the other 12 classes (leave one class out), scored by
   Brier score and log loss against the outcome; beside it the raw held-out odds and the base rate (the other classes'
   overall rate). Reported: each tiering's share of the odds' skill, (base - tiers) / (base - odds), and T4 - T5 with a
   90% class-resample range.
5. Impact, described, not scored: the 2027 QBs (the file's current rows) by tier under T5 and T4; and the strategy tags'
   young-player BUY check ("a Blue Chip / Cornerstone prospect-model tier", index.html, before 2 NFL games), which
   follows the tier names: how many QBs it would let in under each, today and in 2011-2023, and how the QBs between 25%
   and 40% odds (the band T4 adds to the gate) did.

## Reading the result (written before the run)

T4 is the January starting point if, on 20+ in Years 1-3: every neighbouring pair separates in 90%+ of class resamples
under T4, the top pair does not under T5, every T4 tier has 15+ QBs, and T4's leave-one-class-out Brier score is not
worse than T5's beyond its 90% range. Anything else is reported as found. The BUY gate is decided separately: if QBs move
to four tiers, the gate either follows the names (25%+ for QBs, as TE today) or keeps a 40% line for QBs; the impact
numbers go to the owner, who picks.

## Where I'd look hardest

- 13 classes, 30 hits: class resamples are coarse (a class with 2 hits moves a tier rate a lot), and the top tiers hold
  10-24 QBs.
- T4 was suggested after seeing T5 fail; it isn't tuned on QBs (it's TE's), but it isn't a blind choice either.
- The BUY gate was graded (STRAT_TRACK.live, +8.2 points kept minus dropped) with today's tiers; widening it for QBs is
  untested on that grade.
