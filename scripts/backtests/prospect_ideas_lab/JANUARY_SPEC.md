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

- **Which gain counts (pinned Dec 26, before any January run; Fable):** the one with the decay **picked inside each training fold** (section 1, and step 2's "January re-chooses d inside each fold"). On today's inputs that is −0.0013 RPS. The −0.0022 is the decay fixed at 0.7, which was picked on
  these same classes; it's printed, never used against the bar. Every shuffle picks its decay the same way, inside its own folds. Scoring the form again on 2011–2023 (Dec 26, reviews/prospect_shadow_2) added no evidence.

## 5. Shortened-label vetoes (January; a veto, not proof)
- **How the 2024 and 2025 classes are read (filed Dec 26):** the play-by-play names the receiver on 72% of incompletions in 2020, then 55, 48, 42 and 20% (2024), then 88 and 94% (`out/capture_by_season.csv`). A percentile fixes level and spread, not which targets were counted. The 2024 class peaks in
  2021–2023 and the 2025 class in 2024. So the capture table is printed beside both. **The veto rule below doesn't loosen:** a worse result in either still counts toward the two of three, and a better one isn't quoted as support. (Claude's wording, on Fable's ask to settle it now; Fable to confirm.)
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

## Step 1 results (Dec 20, label-free; build_fbs_pool.py, build_epa_input.py, audit_class_year.py)
- **Pool:** the usage files have no positions before 2014, so the pool is every FBS player-season with 30+ targets, any
  position (10,242 seasons, 2006–2026; 354–614 a season). From 2014 it is about 78% WR, 10–15% TE and 8–12% RB every
  season. Source hash in `out/epa_input_fbs.txt`.
- **Drift:**
  - **Level:** the pool's EPA per target averages 0.39–0.53 through 2020, then rises to 0.59 / 0.60 / 0.66 / 0.83
    (2021–2024) and falls back to 0.36 / 0.35 (2025–2026).
  - **Spread:** it widens too, from 0.25–0.31 before 2021 to 0.30–0.36 in 2021–2024.
  - **Cause:** that looks like the source changing its EPA calculation, not football, and it's why the drafted-only
    z-scores drifted. Within-season percentiles remove both the level and the spread.
- **n0 = 195,** not Fable's 50–100. EPA per target barely repeats: r = 0.23 at a harmonic mean of 60 targets, and the
  same in each era (n0 179–208). A 60-target season keeps about 24% of its distance from the season mean; 120 targets
  keep 38%. r also includes real year-to-year change (QB, role), so 195 is an upper bound on the noise; frozen anyway.
  Shrinkage moves the percentile a median 0.03.
- **Class-year audit:** for the 482 WRs with a birth date, the first season in the dump vs the age-implied first fall
  breaks down as:
  - 197 at or before it;
  - 158 one year later (mostly redshirts);
  - 127 two or more years later.

  The 127 include real JUCO / FCS starts (Cordarrelle Patterson, Kelvin Benjamin, Tyreek Hill, Dede Westbrook, Kenny
  Golladay) but also late enrollers and age-rule noise (A.J. Green). Age can't fix the count reliably.
- **Change to step 1:** test **age at the peak season** (birth date known for 80%; class year as the fallback) against
  the class-year factor. It's one comparison, inside the folds, replayed by the shuffle test. List:
  `out/class_year_audit.txt`.

## Step 2 done (Dec 20, freeze_epa_form.py)
- **Frozen form:** today's three inputs, plus the all-FBS EPA percentile (n0 = 195) of the peak season ×
  d^(college year − 1), plus a missing-EPA flag.
- **d = 0.7,** picked from {1.0, 0.9, 0.8, 0.7, 0.6} by leave-one-class-out RPS on the 2011–2023 training classes:
  0.0611 / 0.0598 / 0.0589 / 0.0586 / 0.0587.
  - Those five are in-sample choices for the frozen odds, **not** an out-of-sample gain.
  - January re-chooses d inside each fold, and the shuffle test replays that choice.
- **Matching:** the all-FBS percentile was found for 87% of the training WRs and 88% of 2024–26, joined on name and
  season.
  - The frame has no ESPN ids, so the join is by name. The 10 duplicate name-seasons in the pool take the higher.
  - Join by ESPN id once the dataset build carries it.
- **Frozen odds:** `out/frozen_2024_26.csv`, 102 WRs, today's and the frozen form's odds at every rung.
  SHA-256 `d06ee5319d65d4e4adf8fa5e1c95e3d309bca9b2657c8bc70dee36a517fc9d15`. Any later change to this file breaks the freeze.
