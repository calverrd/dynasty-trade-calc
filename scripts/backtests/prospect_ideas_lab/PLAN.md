# Prospect model ideas from a public WR model (pre-registered Dec 20 2026, before any run)

Three ideas from a public, well-documented WR rookie model (its author's name stays out of the repo, Patch 123). Its
college inputs are paid charting only (yards per route run, catch rate above expected, contested catches, avoided tackles), so
they're out (no paid data). These three ideas need only data we already have. Labs only, on `swarm/dec-updates`; no
`data/` file or model script changes. Test 1 runs now; tests 2 and 3 run in the January model window, on the same rows.

## Shared rows, labels and scoring (all three tests)

- **Rows:** each production builder's own frame (`dcd_lab/dump_frames.py`; `/home/claude/work/dcd/frame_{WR,RB,TE}.pkl`),
  drafted players in settled classes. The builders' settled rule today gives classes **2011–2023** (WR 414, RB 283,
  TE 183). Rule 5: every class the frame supports. 2024+ have no final Years 1–3 label; 2026 isn't touched.
- **Label:** best-two-seasons PPG in Years 1–3 (`b2s`, the builders' own column; TE in TE scoring), cut at January's
  B2S rungs (owner, Dec 18): **WR / RB 10 / 12 / 14 / 16 / 18 / 20, TE 8 / 10 / 12 / 14 / 16.** That gives 7 tiers for
  WR / RB and 6 for TE.
- **Validation:** leave one class out (every class), with expanding-window walk-forward from 2015 printed beside it.
- **Metrics (one primary, so there's one answer):**
  - **Primary:** the ranked probability score (RPS): the mean, over the rungs, of the Brier score of "reached this
    rung". It's the proper score for tiered outcomes.
  - **Also printed:** log loss at each rung, the multi-tier log loss, and AUC at the hit rung (WR 14+, RB 15+ is not a
    rung, so 14+; TE 12+) and the elite rung (18+, TE 16+).
- **Uncertainty:** class-cluster bootstrap of the difference, 3,000 draws, 90%.
- **Pass (each test):** the RPS difference range is below 0, the test is better in more than half the classes, and
  no rung's log loss is worse by more than 0.005.

## Test 1: one tiered model vs separate yes / no fits (now)

- **Current way (the bar):** one L2 logistic per rung, C = 0.2 (the WR builder's setting), each fit on its own. Where
  they cross (the 16+ odds above the 14+ odds), the bar is made monotone by taking a running minimum down the rungs.
  The builders fit two rungs now; fitting every rung is the fair version of "separate fits".
- **Test:** one cumulative-logit model with the same inputs: shared slopes, one cutpoint per rung, and the same L2
  penalty on the slopes (1 / (2C), as sklearn's). Fitted with scipy, so no new package.
- **Inputs, the same for both:**
  - WR: the builder's (log class rank, early declare, early breakout = breakout age ≤ 20, missing 21.5).
  - RB: log pick + college reception share (the projection's inputs).
  - TE: log pick + college receiving-yard share.
  - Missing values are imputed with the training median; inputs are standardized on the training fold.
- **Non-degenerate check (rule 4):** the two must differ on at least half the rows by 0.5 points at some rung, or the
  test reports "no difference to measure".

## Test 2: age-weighted peak production (January)

- Each college season's receiving share (WR, TE: yard share; RB: reception share) is multiplied by an age-class factor:
  freshman 1.25, sophomore 1.00, junior 0.80, senior 0.65, super-senior 0.50. These are the public model's numbers,
  hand-set there; they're tested here as given, plus one variant of ours (factors from age at the season, not class
  year).
- The best adjusted season replaces the input it's testing against: WR early breakout, RB reception share, TE yard share.
- Needs per-season college rows with ages (the dataset build has them; the frames keep only best and final). The
  January plan states the source file.

## Test 3: shrink college inputs harder than draft capital (January)

- One L2 penalty for draft capital and a heavier one for college inputs, on the test-1 winner. Three ratios: 1 (today),
  2 and 4. Picked on leave-one-class-out through 2019, then scored on 2020–2023 so the pick isn't graded on its own
  data.
- Each ratio is a hand-set number and gets a NUMBERS row if it ships.

## Where I'd look hardest

- Separate fits made monotone by a running minimum are the fair "current way". Without that, the tiered model wins
  for a cosmetic reason.
- RB 15+ (the live hit line) isn't a rung; 14+ stands in. If test 1 passes, the January rungs decide the lines.
- Small samples at the top rungs (WR 20+ is about 3% of 414). The elite AUC is printed, but RPS decides.

## Test 1 result (Dec 20, `run_tiers.py`, out/tiers_out.txt): no pass at any position. Keep separate fits.

| Pos | Players | RPS, separate → tiered | 90% range | Classes better |
|---|---|---|---|---|
| WR | 414 | 0.0622 → 0.0624 | [−0.0004, +0.0008] | 5 / 13 |
| RB | 283 | 0.0718 → 0.0713 | [−0.0026, +0.0013] | 6 / 13 (walk-forward −0.0026) |
| TE | 183 | 0.0606 → 0.0629 | [+0.0012, +0.0039], worse | 2 / 13 |

- **WR:** a tie. Hit (14+) AUC 0.823 vs 0.821; elite (18+) 0.760 vs 0.765.
- **RB:** leans better (elite AUC 0.844 → 0.858), but the range crosses 0 and it's better in fewer than half the
  classes.
- **TE:** worse at every rung. TE's rungs don't share one slope: college yard share matters more at the low rungs
  than at the top.
- **Where I'd look hardest:** TE 16+ has 2 players in 183. Its separate-fit AUC (0.04) is a degenerate cell, so read
  RPS, not that AUC. The two methods really do differ (85–100% of rows move 0.5+ points at some rung), so this is a
  real tie, not a test that changed nothing.
- **For January:** the B2S rungs can stay as separate fits made monotone. A tiered model is worth a second look only
  for RB, with more inputs, inside test 3.

## Tests 2 and 3 result (Dec 20, moved up from January at the owner's request; `run_t23.py`, out/t23_out.txt): nothing passes

College seasons came from a scratch copy of `scripts/predraft/build.py`: its own matching, with the usage files read as
CSV. It matched 91–94% of drafted players. Class year is counted from a player's first 6+ game season.

**Test 2, age-weighted peak production (RPS change, 90% range, classes better):**

| Pos | Class-year weights (public model) | Age weights (ours) |
|---|---|---|
| WR, in place of early breakout | −0.0006 [−0.0022, +0.0009], 8 / 13 | +0.0002, 6 / 13 |
| RB, in place of reception share | +0.0003, 8 / 13 | +0.0010, 6 / 13 |
| TE, in place of yard share | +0.0015, 5 / 13 | +0.0009, 5 / 13 |

- **WR with class-year weights** is the only one leaning the right way, and it's a weak lead: the range crosses 0.
  It's about as good as our yes / no "broke out by 20", not better.

**Test 3, heavier penalty on college inputs:**
- WR and RB pick ratio 1 (today) on 2011–2019: there's nothing to change.
- TE picks ratio 4 there, but it's worse on 2020–2023: +0.0025 [+0.0012, +0.0033], 0 of 4 classes. A fit that tunes
  well on old classes and fails on new ones is the overfitting this rule was written to catch.

**Reading:** with draft capital already in, our free college inputs are at their limit. These reshapings of the same
receiving share don't add signal. The public model's edge, if it has one, is in its paid charting inputs (yards per route run,
catch rate above expected), which we can't use. Filed: the WR class-year version as a weak lead to recheck in January
on the Years 1–3 labels.

## Test 4: the public model's WR inputs, rebuilt from free data (pre-registered Dec 20, before the run)

The owner asked to dig further into the WR side. That model's edge is its inputs. The usage files we already read
have targets, catches, yards, EPA per target and explosive plays for every college season, so its main inputs can be
approximated without the paid service.

**Rows, labels and scoring:** as tests 1–3, with WR only (414 players, classes 2011–2023), separate fits per rung,
RPS, leave one class out. Each variant is **added** to the WR builder's inputs (log class rank, early declare, early
breakout). Six variants, so the class bootstrap range is Bonferroni-widened (k = 6). Pass: range below 0, better in
more than half the classes, and no rung's log loss worse by more than 0.005.

**Inputs ("peak-gated" as the public model does):**
- Each comes from his best season: his highest receiving-yard-share season with 6+ games and 30+ targets.
- It's multiplied by the class-year factor (1.25 / 1.00 / 0.80 / 0.65 / 0.50).
- If no season qualifies, the training median is used.

| Name | Built as | Stands in for |
|---|---|---|
| `catch_ax` | catch rate minus the catch rate expected at his yards per catch (a straight-line fit over every WR season in the pool) | catch rate above expected; yards per catch stands in for depth of target, which we don't have |
| `catch_comp` | 0.67 × `catch_ax` + 0.33 × his career catch rate above expected, each z-scored | the catch composite (same 67 / 33 weights) |
| `epa_t` | EPA per target | yards per route run (efficiency per opportunity) |
| `ypt` | receiving yards per team target | yards per team pass attempt, the free cousin of yards per route run |
| `expl_t` | explosive plays per target | big-play ability |

**Variants:** +`catch_comp`; +`catch_ax`; +`epa_t`; +`ypt`; +`expl_t`; +`catch_comp` and `catch_comp` × draft rank
(the public model's point is that catching matters through its interaction with draft capital).

**Also printed:** each input's partial correlation with best-two-seasons PPG after draft rank. This is a quick check
of whether it adds anything at all.

**Where I'd look hardest:**
- Yards per catch is a weak stand-in for depth of target.
- Catch rate here includes uncatchable targets, which the paid service removes.
- The expected-catch fit uses every season in the pool, all classes, so it isn't fit fold by fold. Its two
  constants are fit on 2,341 WR seasons, so the leak is small, but it's said here.

## Test 4 result (Dec 20; `run_t4.py`, out/t4_out.txt; checks in `run_t4_checks.py`, out/t4_checks_out.txt)

**Two inputs pass, both from the ESPN college usage files we already read:**

| Added to the WR model | RPS change | Range (Bonferroni k = 6) | Classes better |
|---|---|---|---|
| **EPA per target** (peak season × class-year factor) | **−0.0034** | [−0.0053, −0.0016] | **12 / 13** |
| Explosive plays per target (same) | −0.0021 | [−0.0040, −0.0001] | 10 / 13 |
| Catch composite | −0.0016 | crosses 0 | 8 / 13 |
| Catch rate above expected | −0.0015 | crosses 0 | 8 / 13 |
| Yards per team target | −0.0012 | crosses 0 | 11 / 13 |
| Catch composite × draft rank | −0.0013 | crosses 0 | 7 / 13 |

- With EPA per target, every rung's log loss improves. Hit (14+) AUC goes 0.823 → 0.842, and elite (18+) 0.760 → 0.773.
- Explosive plays per target lifts the elite AUC more (0.830).

**Follow-up checks (written after the result, to try to break it; not pre-registered):**
- EPA per target holds in both eras (2011–16 −0.0034, 6 / 6; 2017–23 −0.0034, 6 / 7) and walking forward from 2015
  (−0.0034).
- Both inputs together are no better than EPA per target alone (−0.0032): they carry the same signal.
- The age factor matters. Raw EPA per target with no class-year factor is half as good (−0.0015). The career
  average is weaker still (−0.0008). It's the public model's peak-gated, age-weighted form that works.
- In the 14+ fit, EPA per target's standardized weight is +0.53, against −0.87 for draft rank. It doesn't replace
  early breakout, which keeps +0.26.
- Held out, the 10% of WRs it raised most hit 14+ 34% of the time, the 10% it cut most hit 12%, and all WRs 10%.
  - Raised most: Waddle +41, Smith-Njigba +24, Bateman +24, Tillman +22, Collins +22.
  - Cut most: D.J. Moore −24 (a hit, the biggest miss), Ross −14, Kirk −13.

**Where I'd look hardest before it ships:**
- The class-year factors are the public model's hand-set numbers, and they do real work here (raw is half as good).
  January should test a fitted age curve against them, and NUMBERS needs a row either way.
- The peak gate (6+ games, 30+ targets, best yard-share season) is ours. A different gate could matter.
- ESPN's EPA model can change between seasons. Check that the 2026 season's file has the same columns and scale
  before the 2027 class is graded on it.
- Labels are best-two-seasons in Years 1–3. Players who broke out in Year 4 (Collins) count as misses here.

**Status:** a real lead for the January WR model refit. It goes through the red-team checklist with the other January
challengers; no live change during the playoffs pause.

## Test 4 previews of two January checks (Dec 20, Gemini's; `run_t4_more.py`, out/t4_more_out.txt; not pre-registered)

| Check | RPS change | 90% range | Classes better |
|---|---|---|---|
| WR, EPA per target as in test 4 | −0.0034 | [−0.0046, −0.0022] | 12 / 13 |
| WR, z-scored within each college season first | −0.0022 | [−0.0035, −0.0010] | 10 / 13 |
| TE, EPA per target (peak, class-year factor, 20+ targets) | −0.0010 | [−0.0019, −0.0001] | 9 / 13 |
| TE, z-scored within season | −0.0000 | [−0.0009, +0.0009] | 5 / 13 |

- **Z-scoring within each season keeps about two-thirds of the WR gain.** It drops more than a scale guard should, so
  the season's level carries some of the signal. Part of that may be the small pool: only drafted players' seasons,
  about 30 WRs a season. January should z-score against every FBS WR season, not just drafted players, before
  choosing.
- **TE:** a weak lead (the range just clears 0, 9 of 13). The 20+ target gate is hand-set here; January tests it
  formally alongside TE's projection check.

## Test 5: which college season EPA is read from, and the QB (filed Dec 20, before the run)

Owner, Dec 20: "Run the test now so we have a better idea for January. That seems like a big drop for Concepcion."
The candidate is test 4's EPA per target z-scored within season, read from the peak yard-share season (6+ games,
30+ targets, class-year factor). It moves some WRs a lot (KC Concepcion 33% → 14% for 14+, read from his 2023
freshman season). This test asks whether the season choice or the QB is causing that.

- **Data:** the same WR frame and seasons (classes 2011–2023, 414 WRs).
  - New: teammates' EPA per target in each college season, from sportsdataverse espn_cfb_usage_players (the file the
    dataset build reads): team target EPA minus his, over team targets minus his.
  - Matched to his season by name, season and targets.
- **Variants:** all are z-scored within season among WRs with 30+ targets, each season × its class-year factor.
  - a) peak yard-share season: the test 4 candidate, as the reference;
  - b) latest qualifying season;
  - c) last two qualifying seasons, target-weighted;
  - d) all qualifying seasons, target-weighted;
  - e) QB-adjusted, peak season: his EPA per target minus his teammates', then z-scored within season;
  - f) QB-adjusted, latest season.
- **Scoring:** as test 4 (RPS, leave one class out, class-cluster bootstrap, 90%).
  - Each variant vs the base without EPA: Bonferroni k = 6.
  - Each of b–f paired against a: k = 5.
- **Rule:** a variant replaces a only if it passes vs the base AND its paired range against a is below 0. Otherwise a
  stays the January candidate, and the others are reported.
- **Also printed:**
  - 14+ odds for the 2024–2026 classes under each variant (Concepcion, Tate, Tyson and the biggest movers);
  - class means, as a drift check.
- **Where I'd look hardest:**
  - name matching across transfers (the match rate is printed by class);
  - teammates' EPA for low-target teams (gate: 100+ other targets, else missing);
  - six variants on one sample, so the Bonferroni bar matters.

## Test 6: class-year weight on a signed z-score (filed Dec 20, before the run)

Gemini (Dec 20, relayed by the owner): multiplying a within-season z-score by the class-year factor (1.25 for a first
season … 0.50 for a fifth) makes a freshman's below-average season count 2.5× as hard against him as a fifth-year's.
The weight was built for raw EPA, which is always positive. Same frame, scoring and peak season as test 5.

- **Variants:**
  - a) z × factor: today's candidate, as the reference;
  - g) within-season percentile (0–1) × factor, which never goes negative;
  - h) raw EPA × factor, then z-scored within season;
  - i) unweighted z plus the class-year factor as its own input (additive).
- **Scoring:** each vs the base, k = 4; g, h and i paired against a, k = 3.
- **Rule:** a fix replaces a if it passes vs the base and its paired range against a is not above 0. It doesn't have
  to beat a, because it removes a known flaw. Among those that qualify, the best vs the base is chosen.
- **Report only:** the chosen fix applied to the QB-adjusted peak (test 5's e), plus 2024–2026 odds for the named players.

## Test 7: RB receiving and explosive-play inputs (filed Dec 20, before the run)

Owner, Dec 20: a public RB rookie model's write-up says receiving ability is the strongest college signal for RBs and
rushing stats add little. It also says athleticism adds nothing once pick and production are in, which matches ours:
no forty only, Day 3. Its routes and grades are paid charting, which we don't use. These are the free stand-ins from the
sportsdataverse usage files the dataset build reads (seasons with 1+ games).

- **Frame and scoring:** the RB frame, classes 2011–2023 (283 RBs); rungs 10–20; the test 4 scoring and pass rule.
  Bonferroni k = 5.
- **Base:** today's live RB inputs: log pick, best reception share and nf_d3.
- **Variants:**
  - a) career receiving yards per game (all college seasons);
  - b) best season's receiving yards per game (6+ games);
  - c) EPA per target, z-scored within season among RBs with 10+ targets, target-weighted over his seasons;
  - d) explosive plays per game, best two seasons (6+ games);
  - e) receiving composite: the z-average of a, c and best reception share, in place of best reception share.
- **Also printed:** each variant's coefficient, and 15+ AUC with and without.
- **Where I'd look hardest:**
  - the usage files' RB rows can miss transfers (the match rate is printed);
  - "explosive" counts rushing plus receiving plays, so (d) partly measures workload.

**Test 7 results (Dec 20, run_t7.py, out/run_t7_out.txt): nothing passes.** Base RPS 0.0714, 14+ AUC 0.873.
- Career receiving yards per game: +0.0003, 6/13.
- Best season's receiving yards per game: +0.0002, 6/13.
- EPA per target: +0.0003, 7/13.
- Explosive plays per game: +0.0004, 4/13.
- Receiving composite in place of reception share: +0.0002, 3/13.

Every one has a positive coefficient, so receiving does matter, but best reception share already carries it.

## Test 8: early breakout vs EPA when they disagree (filed Dec 20, before the run)

Owner, Dec 20: the page put Malik Nabers (early breakout, below-average EPA) ahead of Marvin Harrison Jr. (late
breakout, strong EPA), and so far Nabers hit. The question is which input was right more often when they point
opposite ways.

- **Data:** settled WR classes 2011–2023, on the page's own hit definition (the file's `up`: a 14+ season, 8+ games).
  Inputs are the live file's (log WR rank, early declare, early breakout) plus EPA from test 6 (raw × class-year
  factor, then z-scored within season).
- **Scoring:** each class's odds come from a fit without that class. C = 0.2, and 14+ is capped at 12+, as the live
  model does.
- **Groups:**
  - EB+ / EPA−: early breakout, EPA below 0.
  - EB− / EPA+: no early breakout, EPA above 0.
  - Both +.
  - Both −.
- **Printed for each group:** n, average odds today and with EPA, actual hit rate, Brier for both models, and the
  players with the highest odds today.
- **Reading:** in the two disagreement groups, the model whose average odds sit closer to the actual rate, with the
  lower Brier, was right. If early breakout wins its group, the January challenger also tests an early breakout ×
  EPA term (k grows by one).
- **Not a pass test:** it only shapes the January plan. The groups are small, so a 95% interval on each group's hit
  rate is printed.

**Test 8 results (Dec 20, run_t8.py, out/run_t8_out.txt).** Overall Brier: today 0.1044, with EPA 0.0975.
- EB+ / EPA− (48 WRs): hit 19%. Today's odds averaged 27%, EPA's 18%. EPA was closer.
- EB− / EPA+ (132 WRs): hit 16%. Today 13%, EPA 16%. EPA was closer.
- At the top of the board (today 40%+), both disagreement groups hit 45% (11 WRs each):
  - Nabers-type: today 58%, EPA 43%;
  - Harrison-type: today 52%, EPA 60%.

So early breakout didn't win its group, and by the plan's rule no interaction term is added. At the top of the board
the two signals tied, and EPA overstated the Harrison-type WRs by about 15 points. January: the challenger's
calibration in the 40%+ band is checked by group before adoption.
