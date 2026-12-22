# RB and TE prospect models: test plan
Written Dec 21 2026 (late evening, Chicago), before any candidate input or form was scored on RB or TE results. Seen before writing: the repo's notes on past RB and TE tests, an outside
model's published inputs and hit-rate tables, and bench.py (the four comparison models only).

## Target
B2S: his best two seasons of Years 1-3 averaged, PPR a game (7+ games, weeks 1-17; a shorter season = 0; a TE's catch counts 1.5). The site's own rule and the owner's switch.
Marks: RB 4 to 20 by 2, tier mark 14+. TE 4 to 18 by 2, tier mark 12+ (the owner's Dec 18 rule for TE). Any-year best season is shown beside it and never picks anything.
"Any score" below = log loss at the tier mark, and the average log loss over all marks.

## Players
Drafted RBs and TEs. Build on classes 2011-2023 (283 RBs, 36 at 14+; 183 TEs, 14 at 12+). Classes 2005-2010 (121 RBs, 92 TEs) are sealed for every candidate: looked at once, after the form is fixed.
2024-2026 results aren't read anywhere; their odds are locked for January.

## What it has to beat (same players, same target, each class held out)
1. Draft slot alone (log pick, one logistic a mark).
2. The current model's inputs and form, moved to B2S (RB: log pick, reception share, no forty on Day 3, ridge then logistic; TE: log pick, pounds over 258, capped yard share above 12).
3. January's plan (b2s_migration/PLAN_permark.md: log pick + reception share for RB, log pick + yard share for TE, C 1, sorted).
4. The outside model: its published table at the same group sizes (it was built on these classes, ours are held out), and its scores for the 2022 and 2023 RB classes, which came out before those players' results.
   It has no TE scores for a finished class.

## Candidate inputs (one form each, with the sign it must have)
RB: rs = final-season reception share, the site's (+); rec_adj = best reception share, adjusted for schedule and age (+); pts_adj = best PPR points per team play, adjusted (+); yds_adj = best yards per team play,
adjusted (+); tds_best = best share of team touchdowns (+); seasons (-); age (-); ed3 = drafted within three years of high school (+); wt (+); ss = speed score (+); no_forty (-); nf_d3 (-); mates = drafted backs he
shared with (+); log_hs = recruiting rank (+).
TE: ms = final-season yard share, the site's (+); ryd_adj = best yards per team pass attempt, adjusted (+); pts_adj = best PPR points per team pass attempt, adjusted (+); rs_best = best reception share (+);
seasons (-); age (-); ed3 (+); wt (-); ss (+); no_forty (-); mates = drafted WRs and TEs he shared with (+); log_hs (+); breakout_age = age at a 20% yard share (-).
Draft forms: log pick; the receiver model's (log positional rank and square root of pick, averaged); all three averaged. A missing input is the average for his draft score.
The schedule and age constants were set from college players only (growth.py). They aren't tuned on NFL results.

## Procedures (each scored as a whole: every choice inside it is remade without the held-out class)
A. Transfer: the receiver model as it is (draft average, seasons, early production = pts_adj; C 0.2). Nothing chosen on RB or TE.
B. Stepwise: start from draft; add the input that lowers the inside-held-out error most if it helps at the tier mark and on all marks, has its sign, and helps in over half the classes; stop at four. Draft form and C (0.1, 0.2, 0.5, 1) picked the same way.
C. Average: every model with up to three inputs, weights averaged in proportion to exp(-n x inside-held-out all-marks loss). Inputs with the wrong sign are dropped from that model.
D. Everything, shrunk: all inputs at once, each with a quarter of the draft score's prior variance.

## Picking
The lowest average of (tier-mark error, all-marks error), each as a share of January's plan, on 2011-2023 with each class held out. It is called better than a comparison model only on both scores, and the 90% range by class is printed.
Then the sealed look: the picked procedure, fitted on 2011-2023, against draft slot and the current model on 2005-2010. If it is worse than draft slot on both scores there, the next procedure is NOT tried; the result stands as "not shown" and January's plan stays the recommendation.
Forward in time (2015 on, earlier classes only) is printed for all.

## Where I'd expect to fool myself
- 36 hits and 14 hits. A 5% gain is inside the noise; the range will say so.
- The repo already found RB and TE near their ceiling for college inputs, and I read those notes before choosing candidates, so 2011-2023 isn't clean even for a nested score.
- The average (C) can look good by hedging. The tier-mark score and the top-group counts are there for that.

## Amendment 1 (Dec 21, 11:50 pm Chicago, still before any candidate was scored)
The owner pointed to a second public rookie model. Its write-up was read; its film and charting inputs aren't free data, so they're out. Four of its ideas can be built from what's on file and join the candidate list, one form each:
RB: wyd_adj = best yards per team play with receiving yards counted twice, adjusted (+); wyd_car = the same over his career, adjusted for schedule only (+); td_pg = career touchdowns a game (+); prog = how much draft capital his
college's backs, receivers and tight ends drew in the ten drafts before his (+).
TE: ryd_car = yards per team pass attempt averaged over every year since high school, a year he didn't play counting zero (+); prog (+).
Its draft value chart is 34.6 - 6.4 x log(pick) to within a few tenths, which is the log-pick form already listed. Everything else in the plan is unchanged.

## Amendment 2 (Dec 22, about 12:20 am Chicago): what happened, and the forms fixed before the sealed look
- TE round 1: none of A-D beat January's plan on 2011-2023 (best C, 3.6% worse at 12+, 1.1% worse on all marks). By the plan's own rule that is "not shown".
- After seeing that, two more rounds were run on 2011-2023 only: about 60 TE looks and 80 RB looks (round2_te.py, round3_te.py, round2_rb.py, round3_rb.py; every one is printed). The idea that worked at both positions is the plain one:
  put the current model's inputs and January's inputs in one fit, in the receiver model's form. RB also takes one new input, wyd_car. RB's round 1 was still running when these were picked.
- An input with the wrong sign was not taken (TE early declare: helps, but with leaving early as a minus).
- **RB, fixed now:** draft score (log pick, log positional rank and square root of pick, each standardised, averaged) + rs + nf_d3 + wyd_car. **TE, fixed now:** log pick + ms + heavy (pounds over 258).
  Both: C 1, each mark's weights averaged with the marks one step either side, level reset to the training hits.
- Sealed look next, once: fitted on 2011-2023, scored on 2005-2010 against draft slot, the current model and January's plan. Same rule as above.

## Amendment 3 (Dec 22, 12:20 am Chicago): the results
Clock times in amendments 1 and 2 were guesses. By the files' own times, amendment 2 was written at 11:40 pm on Dec 21 and the sealed look ran a second later. The January odds were locked at 11:50 pm on Dec 21.
- **RB passed the sealed look** (121 backs, 2005-2010, 16 at 14+): error at 14+ / all marks .2812 / .3218, against draft slot .3150 / .3378, the current model .3015 / .3329 and January's plan .3347 / .3464. Lower than all three on both scores.
  The 90% ranges against draft slot and the current model include zero, and the order wasn't better: AUC at 14+ .887, against .894 for draft slot and .898 for the current model. The gain there is in the size of the odds.
- **RB round 1 finished after the form was fixed.** The best nested procedure (C, the average) came out level with January's plan: .999 of its score. So part of the fixed form's 5.6% lead on 2011-2023 is from picking after looking. The sealed look is the cleaner evidence.
- **TE failed the sealed look at 12+** (92 tight ends, 7 at 12+): .2710 against .2230 for draft slot, .2292 for the current model and .2607 for January's plan. Final-season yard share is what failed: it helped on 2011-2023 and hurt on 2005-2010.
  By this plan's rule that is "not shown", and **January's plan stays the TE recommendation**.
- After that, two more TE rounds on all 19 classes together (round4_te.py, round5_te.py, about 60 looks). The form that came out: the three-way draft score + one receiving score (the average of ms, ryd_adj and rs_best) + heavy, C 0.5, one step of averaging.
  Averaging three measures of the same thing leans less on the one that failed. It still trails draft slot at 12+ on 2005-2010 (.2379 against .2230). Every class has now been seen, so nothing before January can test it.
- **What January decides.** january_exam_pos.py has the rule and the locked odds (sha256 c03836ea63250f7478c963a5750481b34ecc1d735570de1d4a8151072b71c30b). A position that fails keeps its current model.
- Tier cuts were set once, not searched: half the site's cuts, the ratio already used for receivers on this target.


## Amendment 4 (Dec 22, 5:32 am Chicago): after the review
- **RB's pass came from the draft score, not the college inputs.** On 2005-2010 v3's own form with no college input got .2835 / .3233 against v3's .2812 / .3219. Read it as "a better-calibrated draft score; college inputs unproven", not "passed".
- **TE:** on the same classes its form with no college input got .2159 at 12+, against .2379 for the form here.
- The exam rule changed before Week 18: EXAM_AMENDMENT.md. RB can become a candidate only past a margin; TE is graded for the record. The models and the locked odds don't change.
- RB's Blue Chip line moved from 35% to 50%, QB's line, after the owner saw how many backs in it busted (README, top_tier.txt). The odds didn't change.