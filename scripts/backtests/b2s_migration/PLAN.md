# B2S migration: rookie / prospect odds on one continuous Best-2-Seasons distribution — plan

Filed Dec 18 2026 (owner's direction), before any fit or run; scope settled the same day (below). Work starts after Week 18 (the 2024 class's Year 3 is
the 2026 season). Nothing in this folder changes the site until a pass below and the owner's go.

## The decision (owner, Dec 18)

- Standardise the rookie / prospect odds on **B2S**: the average of a player's best two of his first three NFL
  seasons, PPR PPG (the definition `scripts/predraft/b2s_proj.py` already uses: 7+ games, Weeks 1-17, a shorter
  season counts 0; TE +0.5 a catch, i.e. 1.5 PPR, the site's TE premium).
- Rungs: **WR / RB 10, 12, 14, 16, 18, 20**; **TE 8, 10, 12, 14, 16, 18** (P(B2S ≥ rung); TE at 1.5 PPR, where 18+ is
  reachable for elite early TEs).
- **Tiers anchor on 14+ B2S** at all three positions (TE at 1.5 PPR); the full ladders are shown beside them.
- **One continuous B2S distribution per position**, so every rung comes from the same curve: the rungs can't cross
  and the upper rungs stay calibrated (no separate thin fit at 18+ or 20+).
- The **career hit-rate matrix** (the Hit Rates sheet / "hit by Year N" tiers) stays as **read-only display context**:
  shown, not modelled, not fed back into the odds.

## Scope (owner, Dec 18)

1. **Positions: WR, RB, TE.** QB stays out. Checked in code (`scripts/predraft/qb_model.py`): QB's targets are already
   in Years 1-3, but on his **best single season** (`max(y3)` at 20+ / 16+, 6-point passing TDs), not B2S (the average
   of his best two) and not any-season. The Dec 14 four-tier calibration rests on that target, so QB keeps it; a QB
   who sits Year 1 isn't penalised by the best-single-season target the way a two-season average could.
2. **Models: the pre-draft Prospect Models (wr_model, rbte_model) and the Year 2-3 odds and rookie trackers
   (`scripts/y2/`)**, so Years 1-3 sit on one target. After Year 1 the Year 2-3 odds condition on what's known: Year 1's
   season enters as an input, and B2S still averages the best two of Years 1-3.
3. **Tiers:** 14+ B2S, WR / RB / TE. Today's cuts (Blue Chip 70+ ...) are kept on the new probability; whether the cuts
   themselves move is decided on the grade's tier counts, reported before the page change.

## Model (one change from today: the target)

- Mean (pre-draft): today's B2S projection inputs per position (b2s_proj.py SPEC: WR log rank + Breakout Score + early breakout;
  RB log pick + reception share; TE log pick + receiving-yard share), ridge as shipped. No new inputs in this pass.
- Spread: the held-out residuals of that fit, as a distribution around the mean, in three forms filed now:
  - **D1** Normal, sd as a straight line in the projected mean (fit on held-out residuals), floored at 0;
  - **D2** the empirical held-out residual quantiles, scaled by the same sd line (allows skew);
  - **D3** a log-scale version: log(1 + B2S) Normal (the RB model's scale today), back-transformed.
  P(B2S ≥ r) for every rung comes from the chosen form. One form is picked on the grade below, then frozen.
- Year 2-3 version: the same distributional fit with Year 1's PPG (0 under 7 games) and games added to the mean's
  inputs, graded on the classes with a finished Year 3.
- Every class scored by a fit that never saw it (leave one class out), as the site does today.

## Window (rule 5)

Settled classes 2011-2024 once Week 18 is final (2024's Year 3 = 2026; `lcs = 2026` set explicitly, as
p04_years13/PLAN.md step 2 does); 2011 = the first class with full college data. Walk-forward from 2015.

## Grade and pass rules (filed now; can't move after a look)

Per position, held out by class:
1. **Calibration at every rung:** within 5 points at each rung (said vs did, pooled), and no rung's said-did gap
   outside the 90% class-bootstrap range of zero. Rungs with fewer than 15 hits get reported, not graded
   (WR / RB 20, TE 18 may be thin).
2. **Ranked probability score** across the rungs (one number for the whole ladder) better than a per-rung baseline:
   separate L2 logistic fits on today's inputs at each rung, made monotone by sorting. Range (class bootstrap, 90%,
   Bonferroni k = 3 forms) below 0.
3. **Not worse where today's odds live:** at the tier rung (14+ B2S) against today's headline (WR P(14+ any season),
   RB P(15+ any season), TE P(12+ any season)), the B2S rung's AUC on its own target is reported beside today's; any drop over 0.02
   in AUC goes to the owner before shipping, since the targets differ (Years 1-3 vs any season).
4. Walk-forward from 2015: rule 2 holds.

On record, so the bar is honest: lab 46 found odds made from a B2S score lost to the site's own odds at every mark,
and lab 47 found WR odds fitted through B2S first lost on 14+ held out (+0.0037), with the loss in the older classes
(any-season marks count late bloomers that Years 1-3 never sees). Those labs graded against the any-season targets;
this plan changes the target itself, so rule 3 reports the comparison but doesn't gate on it.

## Build order (after Week 18)

1. Dataset: B2S for every settled class 2011-2024 from one script (the Profile Buckets / b2s_proj numbers), checked
   against the shipped `predraft-b2s.json` finished-class values row by row.
2. Fit D1-D3, grade, pick one form, freeze. 3. Gemini audit of the run. 4. Page change (Prospects / Profile Buckets
   odds read the rungs; the hit-rate matrix stays as context), its own audit and Playwright checks.

## Hand-set numbers (rule 6)

| Number | Value | From |
|---|---|---|
| Rungs | WR / RB 10-20 by 2; TE 8-18 by 2 (1.5 PPR) | owner, Dec 18 |
| Tier rung | 14+ B2S, WR / RB / TE | owner, Dec 18 |
| Calibration bar | 5 points a rung; 15 hits to grade a rung | the age-formula convention (5 points); 15: no source |
| Forms | D1 / D2 / D3 | this plan (no source) |
| Windows | classes 2011-2024; walk-forward from 2015 | rule 5; b2s_proj.py's walk-forward start |

## Where I'd look hardest for my own error

- A shorter season counts 0 in B2S, so a rookie hurt in Year 1 gets a low B2S even if he hits later; the upper rungs
  can look calibrated while missing the players the career matrix catches. Rule 3 is where that shows.
- Thin top rungs (WR 20+, TE 16+) can pass calibration by having almost nothing in them; the 15-hit floor reports them
  rather than letting them pass.
- The residual spread is fit on the same held-out projections it's graded on; D2 especially needs its quantiles taken
  in-fold (from the classes the fold trained on), never from the scored class.

## Step 1 run (Dec 18, early: classes 2011-2023; 2024 joins with lcs = 2026 in January)
`b2s_dataset.py` (written apart from scripts/predraft/build.py) -> `b2s_dataset.csv` (880 drafted WR / RB / TE) and
`b2s_dataset_out.txt`. Against the shipped b2s in data/predraft-{wr,rb,te}.json, joined on class + pick: 868 of 880
agree to 0.05 PPG. Of the 12 that don't:
- 10 are a rule difference in the shipped build: build.py gives the TE premium by the weekly file's position label, and
  nflverse labels every season with a player's latest position, so a WR who later became a TE gets +0.5 a catch on his
  WR years (Jordan Matthews 13.5 -> 16.0 as a WR; N'Keal Harry, Elijah Higgins, Waller, Niles Paul, Ausberry; RB Rhett
  Ellison), and drafted TEs labelled RB / FB / LB lose it (Jaylen Samuels 10.6 -> 9.0, Connor Heyward, Jordan Thomas).
  The migration uses the drafted position (the model's position). Whether build.py changes too is the owner's call:
  it would move these 10 shipped labels, including the WR model's training labels.
- 2 were open, both 2011 class, both higher in the shipped file: Mark Ingram 8.3 vs 7.67, Titus Young 9.6 vs 9.48.
  Checked Dec 18: nflverse has revised 2011 since. Young's shipped value is exactly what nflverse's legacy 2011 file
  (player_stats_2011.csv: 151.1 PPR in 16 games vs 148.2 in today's stats_player_week) gives. Ingram's 2011 differs in
  all three versions (91.4 today, 97.4 legacy, and the shipped value implies 104.7 in his 10 games), so it is a 2011
  stat revision too, not a rule difference. The migration reads today's files; the 2 rows move with them.
- Owner (Dec 18): build.py stays as it is until the January migration replaces these values (no label shift before the
  freeze); the migration uses the drafted position.

## Step 2 preview (filed before it runs, Dec 18)
Owner asked to go on to step 2 now. It runs as a preview on the settled classes 2011-2023 with every rule above
unchanged. The form is picked and frozen only on the January run that adds the 2024 class (lcs = 2026); the preview
can't change a rule, a rung or a form.

## Step 2 preview result (Dec 18; b2s_step2_out.txt; nothing frozen)
No form passes the filed rules at any position on 2011-2023. Rule 2 (beat a per-rung logistic on ranked probability
score) is where all three fall: WR D1 +0.0004 / D2 −0.0010 (ranges through 0), RB D1 +0.0017, TE every form worse
(+0.020 to +0.062, ranges above 0). D1 and D2 also read low at the lower rungs (WR 10+ said 19 did 22, RB 10+ said 23
did 27): a Normal-shaped spread around a ridge mean misses the pile of near-zero B2S and the long right tail. D3 (log
scale) overshoots the upper rungs. The per-rung baseline, sorted so rungs can't cross, is calibrated within a point
at every rung at all three positions (reported for context; it isn't a candidate in this plan).
What this means for January: unless the 2024 class changes it, the plan's "one continuous distribution" rule doesn't
ship as filed. The rules can't move after this look; the choice of what to do instead (for example the monotone
per-rung fits, under a new plan filed before the January run) is the owner's.
