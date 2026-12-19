# Draft-capital delta lab: our profile vs where they were drafted (pre-registered Dec 19 2026, before any run)

Lab only, on `swarm/dec-updates`: no `data/` file, model script or page changes. The owner asked on Dec 19 whether
"how our model viewed a player vs where he was actually drafted" means anything. This lab is the same idea as P-04's
Draft Capital Delta (p04_years13/PLAN.md section 5), run now on today's labels. P-04 reruns it on the Years 1–3 labels
in January.

## Question

When our college-profile view of a drafted player disagrees with his draft slot, who is right more often? Do players
we liked more than their pick beat their pick's hit rate, and do the ones we liked less fall short? Asked per position,
and at the extremes, not just on average.

## Why profile-only

Before the draft, the live models use the consensus board rank in place of the pick. Past classes' boards aren't kept,
so the pre-draft view can't be rebuilt. A fit on the profile alone (no pick, no board rank) is the honest stand-in for
"our model's view of the player".

## Data and window (rule 5)

- **Source:** each production builder's own frame, taken right before it writes its file (`dump_frames.py` runs a
  temporary copy with a hook): `wr_model.py`, `rbte_model.py` (RB, TE) and `qb_model.py`. Labels, inputs and imputation
  are exactly the builders'.
- **Rows:** drafted players in every settled class. Settled is the builders' rule (Dec 2026: classes through 2023); the
  printout states each position's first and last class and its count.
- **Label:** each position's headline mark, the builders' own: WR 14+ (`up`), RB 15+ (`up`), TE 12+ (`safe`, TE's
  headline), QB 20+ (`up`).

## Fits (leave one class out, every class)

- **pick:** log overall pick.
- **profile:** the builder's non-pick inputs.
  - WR: early declare and early breakout.
  - RB: reception share and the no-forty flag.
  - TE: weight over 258 lb (production's term).
  - QB: rush yard share.
- **full:** both together.

Each is an L2 logistic on standardized inputs, C = 1.0 (this plan, no source), the same for all three fits so they
compare fairly. Production's own held-out odds are printed beside the full fit for reference.

**Delta** = profile odds − pick odds, in percentage points, per player.

## Scoring

- **Does the profile add to the pick?**
  - The held-out log-loss difference, full − pick, with a class-cluster bootstrap (3,000 resamples, 90% range).
  - AUC for each fit.
- **Who's right when they disagree:**
  - Split by thirds of delta: profile well below the pick, about the same, well above.
  - For each third: the actual hit rate vs the pick fit's mean odds, and the gap with a class-bootstrap 90% range.
  - The same for the top and bottom 10% of delta (the extremes).
- **The biggest gaps:** the 10 largest positive and negative deltas per position, with whether each player hit.
  Player names only (Patch 123 is about analysts and sites, not players).
- **Non-degenerate (rule 4):** the profile fit's odds must differ from the pick fit's on every position's rows (spread
  of delta > 1 point). A position whose profile has no spread is reported as untestable.

## Hand-set numbers (lab only)

| Number | Value | From |
|---|---|---|
| C | 1.0 | this plan (no source) |
| Delta splits | thirds; top / bottom 10% | this plan (no source; report only) |
| Bootstrap | 3,000 class resamples, 90% | the lab convention (NOTES section 6) |

## Amendment after the first run (Dec 19; post-hoc, flagged as such)

The planned delta in raw odds points mostly restates the pick. A top pick's profile-only odds can never reach his pick
odds, so the "liked far less" group was just the top picks, and "liked far more" was day-3 picks. Two views were added
after seeing that:
- **Rank delta:** each fit's odds as a percentile within the position, profile minus pick.
- **Inside each third of the draft:** early, middle and late picks; the profile's top half vs its bottom half.

Both are post-hoc. The cells have no Bonferroni, so only a finding that holds across views and windows counts.

## Results (out/dcd_out.txt; classes through the builders' settled rule, and out/dcd_out_thru2023.txt)

- **Does the profile add to the pick?** (held-out log loss, full − pick)
  - RB: −0.020 [−0.035, −0.003]; AUC 0.777 → 0.826. **Yes.**
  - WR: −0.015 [−0.029, −0.000]; through 2023 the range crosses 0. Borderline.
  - QB: −0.020, range crosses 0.
  - TE: −0.011, range crosses 0.
- **RB, the one solid finding.** When our profile and the draft disagree, the profile is right about half the gap.
  - Ranked far above their pick (top 10% of rank delta): hit 16%, where their pick says 5% (+11 points [+3, +17]).
  - Ranked far below: hit 19%, where their pick says 30% (−11 points [−17, −3]).
  - Holds through 2023.
  - Inside the draft's thirds:
    - Early picks: profile top half 53% vs 42%; bottom half 20% vs 29% (−9 points [−15, −2]).
    - Late picks: top half 12% vs 5% (+7 points [+1, +12]).
- **WR:** rank disagreements don't predict (gaps about 0 either way).
- **QB:** suggestive only at early picks (profile top half 64% vs 48%, +16 points [+2, +31], n 25). Too small to act on.
- **TE: untestable as a "profile view".** Weight over 258 alone ranks TEs worse than chance held out (AUC 0.35). Weight
  only means something given the pick, which is how production uses it.
- **The biggest "liked more" gaps are day-3 players at every position,** and they hit 0–1 of 10 at WR / RB / TE. A
  late pick with a good profile is still a long shot. The profile matters most when choosing among early picks.

## Where I'd look hardest for my own error

- The rank view and the draft-thirds view were chosen after seeing the raw-points table (above).
- The 2024 class's Year 3 (2026) isn't finished. The through-2023 rerun gives the same answers.
- The "profile" is just production's own non-pick inputs: two each for WR and RB, one for QB and TE. A richer profile
  could disagree with the draft in other ways.
- C = 1.0 is hand-set, and the same for every fit.
- **Input selection (Gemini, Dec 19).** The live RB model's two college inputs were chosen on these same classes.
  The leave-one-class-out refit doesn't undo that, so the RB log-loss range is somewhat optimistic.

## For January (P-04), if an RB note goes on Prospects

Gemini's framing, which the results support: an early-pick warning and tiebreaker only. Flag weak-profile Day 1–2 backs
(20% hit vs 29% expected). Show no "profile likes him" badge on Day 3 backs, since the biggest positive gaps hit 0–1 of
10.

## Stop

Print the tables, commit locally, report. Nothing goes on a page from this lab.
