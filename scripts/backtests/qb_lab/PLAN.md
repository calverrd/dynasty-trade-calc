# QB college-input lab: plan (filed Dec 14 2026, before any candidate was computed or run)

NOTES J21 (owner, Dec 14: "Finding out how to differentiate where to place our bets at QB should be one of the biggest
things we focus on"). Gemini reviewed J21's candidate list the same day and ran the inputs already in
data/predraft-qb.json. Its results were reproduced here before this plan was written (scripts/backtests/qb_lab/
verify_gemini.py, output beside it). Read-only: nothing on the site or in data/ changes, and the fantasy-playoffs rule
holds. A candidate that passes is a lead for the January refresh (with P-04), not a change.

## Already settled (Gemini's runs, reproduced here)

- Baseline, qb_model.py's own fit (`fitp`): L2 logistic, C = 0.3, inputs log(pick) and final-season rushing-yard
  share, standardized inside each training fold, missing values filled with the training fold's median, leave one
  draft class out. The replica matches the shipped held-out odds (`ph`) to within 0.11 points. 20+ log loss 0.3296,
  AUC 0.868, Round 1 AUC 0.794 (41 QBs), top-27 AUC 0.618; 16+ log loss 0.3407.
- Rejected, not re-run: rushing share x log(pick), x (pick <= 12), x (pick <= 32); log(pick + 10); QB class rank;
  a capped rushing share; C = 0.1 / 1.0 / 3.0; pick only. None beats the baseline. The rushing gap inside the top 27
  (24.6% for hits against 15.4% for misses) comes from picking that group by the model's own odds: a later pick only
  clears 40% with a high rushing share.
- Tiers (R30): TE's 50 / 25 / 10 cuts on the QB odds give 24 / 14 / 32 / 80 QBs with 71% / 43% / 9% / 5% hitting 20+
  in Years 1-3; the top tier leads the second in 96% of 5,000 player resamples (48% with today's 70 / 40 / 20 / 10).
  This is an R30 candidate for January, filed separately; this lab doesn't change it.

## Population and window

Every drafted QB the file scores whose Years 1-3 have finished: 150 QBs, classes 2011-2023 (13 classes; 30 hit 20+, 38
hit 16+). 2011 is the file's first class (data limit: the prospect inputs start there). 2024-26 have no Years 1-3
result yet.

College data (the cached files qb_model.py reads, .cache/cfb, nothing downloaded): ESPN player and team box scores
2004-2026, ESPN play-by-play sack counts 2010-2026 (the 2013 season doesn't mark sacks), nflverse draft picks (age at
draft, whole years) and the nflverse Combine file (height, weight).

## Targets and scoring

- Primary: a 20+ PPG season in Years 1-3 (`up`). Secondary: 16+ (`safe`), reported for every candidate.
- Each candidate is added to the baseline, one at a time, in the baseline's own fit (same C, scaling, median fill,
  leave one class out). C1 replaces the final-season share instead.
- Printed for each: non-missing count of 150; 20+ log loss and its change from the baseline, with a 90% range from
  3,000 paired class resamples (seed 7: the 13 classes drawn with replacement, the same draws for every candidate) and
  the share of resamples it beats the baseline in; AUC over all 150, in Round 1 (pick 32 or earlier, 41 QBs) and in the
  top 27 (shipped odds 40%+); the 16+ log-loss change; the noise-floor percentile.
- Noise floor: the candidate's values shuffled among the players of each draft class, 200 times (seed 11); the real
  change in log loss is ranked against those 200.

## Pass rule (all three)

1. The 90% range of the 20+ log-loss change lies entirely below 0.
2. Round 1 AUC goes up.
3. The real change beats at least 95% of its 200 shuffles.

15 candidates are tested, so about one could pass rule 3 by chance alone. A pass is a lead to confirm on a season
it hasn't seen (the 2024 class once its Year 3 finishes) and walk-forward by class, before the owner decides. A
candidate that fails is recorded as tested and rejected, with its numbers.

## Candidates (named before any was computed)

Seasons: a college season counts for a share or a rate when he played 6+ games in it (qb_model.py's rule). "Final" is
his last such season, the one qb_model.py's rushing share uses. Rushing shares take sacks out of his yards and his
team's exactly as qb_model.py `carry_share` does, including its estimate for seasons whose sacks aren't marked.

- C1 rushing share, replacing the final-season share: (a) best 6+-game season; (b) career, the games-weighted mean of
  his 6+-game seasons.
- C2 experience: (a) log(career pass attempts), every college game in the box scores; (b) college games with 15+ pass
  attempts; (c) 6+-game seasons.
- C3 final-season passing: (a) sack rate, sacks / (attempts + sacks), missing where his season's sacks aren't marked;
  (b) yards per attempt; (c) adjusted net yards per attempt, (yards + 20 x TD - 45 x INT - sack yards) / (attempts +
  sacks), missing as (a); (d) TD rate, TD / attempts; (e) INT rate, INT / attempts. Raw, not adjusted for conference
  (no conference table for the older seasons in the cache). qb_model.py's docstring says passing efficiency and draft
  age "added nothing" in earlier tests with no numbers kept; these runs are the record.
- C4 (a) age at draft (nflverse, whole years); (b) early declare, the WR builder's rule (build.py, NUMBERS N50):
  3 or fewer college seasons with a game played, or draft age under 21.5.
- C5 size (Combine attendees; missing otherwise): (a) height; (b) weight; (c) weight under 210 lbs.

## Self-checks before the results are read

- The lab's final-season rushing share equals qb_model.py `carry_share`'s output for every QB (same value, same
  missing QBs), so the college rows are matched to players the way the model matches them.
- Every candidate has spread (not constant) and at least 100 non-missing QBs, or is reported as thin.
- A QB whose final season is 2013 (sacks not marked) reads missing on C3a / C3c, never 0.
- The baseline in this run reproduces 0.3296 / 0.3407.

## Where I'd look hardest

- Name matching between the file and ESPN's box scores (the first self-check covers the final season; career totals
  also need the earlier seasons under the same athlete id).
- Transfers: career totals sum every team he played for; experience counts can read low for a QB whose early seasons
  are missing from the box scores (FCS, before 2004).
- 15 candidates on 150 QBs and 30 hits: a pass is a lead, not a finding, until an unseen class confirms it.
