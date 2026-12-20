# WR EPA challenger: January spec (amended Dec 20 after Fable's design review; supersedes the January note's form)

Fable reviewed tests 4–8 and the January plan (owner relayed, Dec 20). The verdict: the signal is probably real
(test 4 won 12/13 classes), but the January candidate is the best of about 20 looks at the same 414 WRs, and it can't
be built for the 2027 class the way it was backtested. These changes are made **before** any January run. Steps 1–3
use no outcomes, so they're done now; steps 4–7 are January's.

## 1. Build the input on the all-FBS pool (label-free; before Week 18)
- **Pool:** every FBS WR season with 30+ targets in the sportsdataverse usage files, not only drafted WRs. Today's
  drafted-only pool has about 105–120 WRs a season for 2020–2023, but 83 for 2024 and 47 for 2025. Recent classes are
  measured against a thinner, older pool, which is likely part of why 2024–26 means rose to 10–11%.
- **Shrink:** each season's EPA per target is shrunk toward that season's all-FBS mean by targets / (targets + n0).
  n0 comes from EPA per target's own year-to-year repeatability (same player, consecutive seasons, all FBS). It is
  computed once, recorded and frozen. Fable expects 50–100.
- **Scale:** the within-season percentile of the shrunk value, against all FBS. It is chosen now on robustness, not
  score: percentile is non-negative, so the class-year factor can't flip the sign (test 6), and it handles a change in
  spread that a z-score's residual misses.
- **Class-year factor:** applied to the percentile, as one decay number d (1, d, d², …). d is chosen inside each
  training fold from {1.0, 0.9, 0.8, 0.7, 0.6}, and stays 0.8 (today's 1.25 / 1.00 / 0.80 / 0.65 / 0.50 ≈ 0.8 a step)
  unless another value beats it in the folds.
- **Class-year audit:** today the count starts at the first 6+ game season in ESPN's files, so JUCO, FCS, unmatched
  and short-2020 seasons undercount it and inflate the factor. Before January, list every WR whose first FBS season
  isn't his first college season (birth year vs first season, transfers in the usage files). Fix the count from age
  where it's wrong, and print the list. Fable named Jalen Royals and a second raised WR as likely cases.
- **Drift check (no outcomes):** plot the all-FBS mean and spread of EPA per target by season, 2010–2026, to see
  whether 2022 is a level shift or a scale shift.
- **Code fixes:**
  - join teammates' EPA on ESPN player id, not name (the 2018 match is 85%, 2019 is 79%);
  - assert every `exec`/`split` marker exists;
  - assert no peak season has a missing yard share (none today);
  - give a missing EPA its own flag as well as the median.
- **Snapshot:** hash the usage files used. The 2026 college season is built after the national title game in January.

## 2. Freeze one form and its odds (before Week 18)
- **Form:** the base inputs (log WR rank, early declare, early breakout) plus the step 1 input. Nothing else.
- **Odds:** the 2024–2026 classes' odds under today's model and the frozen form are written to
  `out/frozen_2024_26.csv`, with its SHA-256 recorded in this file, before Week 18.
- **The claim, until January says otherwise:** about −0.002 RPS, not the search's best −0.0034.

## 3. Primary label (decided now)
- **The best-two-seasons rungs** (best two of Years 1–3 averaged; 10 / 12 / 14 / 16 / 18 / 20), scored by RPS. That's
  what tests 4–6 used, and every class gets the same three-year window.
- **"A 14+ season ever"** is printed beside it as secondary. It gives the 2011 class up to 15 seasons to hit and 2023
  three.
- **Separate January item (owner's call):** the live WR / RB / TE models train on that "ever" label
  (scripts/predraft/build.py, best season of the whole career). Whether the page's hit should be Years 1–3 is its
  own decision, not part of this challenger.
- **Owner's decision (Dec 20, with Gemini's review):** WR, RB and TE Hit and Starter move to **Years 1–3** in the
  January refit, matching QB and Proj best 2. It is staged, not live: during the freeze the live models, tier track
  records and page labels keep "ever". In January, all of these change together in one commit:
  - build.py's `up` / `safe` labels;
  - the three model files;
  - the tier track records;
  - the Prospects Result legend.
  The challenger's secondary metric then becomes that Years 1–3 hit.

## 4. The search-replay shuffle test (January)
- Shuffle each WR's EPA among WRs in his class and draft-round band, then rerun every variant from tests 4–6 on the
  shuffled data and keep the best gain.
- 1,000 shuffles. The real frozen form's gain has to beat 95% of those bests.
- An exact sign-flip test on the 13 class means is printed beside the bootstrap range. In Fable's simulation the
  13-class bootstrap's nominal 90% covered about 85%.

## 5. Shortened-label vetoes (January; a veto, not proof)
- Refit both models on 2011–2023 with a Years 1–2 label and score the 2025 class, then with a Year 1 label and score
  2026. Also score the 2024 class on its full Years 1–3 once Week 18 is final.
- **Veto:** the frozen form is worse than today's on two or more of the three.
- These classes are below 2 standard errors, so they can only stop adoption, not prove it.

## 6. Ablation (January)
- Base plus the class year of the peak season, with no EPA. Raw EPA was always positive, so raw × factor partly
  measured how young a player peaked.
- If class year alone earns most of the gain, the finding is breakout age, and the challenger is written up that way.

## 7. Top-of-board calibration (January, report only)
- One overall calibration-slope check and, if it's off, one global shrink. These replace test 8's by-type gate, since
  5 hits in 11 is common at a true 60%.

## Dropped (Fable's review, agreed)
- **The QB-adjusted challenger:** its "teammates" are mostly the other WRs, so it punishes good WR rooms.
- **TE EPA:** about zero once z-scored.
- **By-type calibration at 40%+ as a gate.**

## Where I'd look hardest for my own error
- **n0 and the decay grid are new tuning.** Both are chosen without outcomes (n0) or inside training folds (d), and
  the shuffle test must replay them too.
- **The all-FBS pool depends on usage-file coverage** for small schools in early seasons. Print the pool size by season.
