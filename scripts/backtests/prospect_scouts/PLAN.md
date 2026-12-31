# Prospect models: retest, and four new angles (filed Dec 21 2026, before any score)

Owner (Dec 21): "retest prospect. See if you can find any edges that will make them better" and "look at things from
different angles to rule out everything". Lab only: no `data/` file or model script changes, and nothing ships before
the January refit. `jan_ideas_lab` says none of its eight tests runs before that refit; none of them is run here, and
their inputs (sack rate, early declare for RB / TE, games-played breakout, career starts, recruiting, shared
backfield, pooled pick slope, pick vs rank) are kept out of every variant below.

## Rows and label
- Drafted WR / RB / TE / QB, classes **2011-2023** (13): every class with full college data and a finished Year 3. The
  2024 class stays shut (the B2S confirmation class); the lab stops if a 2024+ row reaches a fit or a score.
- **Label:** January's page label (JANUARY_PROCESS 1): a season at the headline mark in Years 1-3, 8+ games: WR 14,
  RB 15, TE 12 (+0.5 a catch), QB 20 (6-point passing TDs). From data/stats. The shipped label (`up`, TE `safe`) is
  used only for the retest.
- **Incumbent:** the production fits (wr_model.fit, rbte_model.calibrated, TE and QB L2 logistic C 0.3), refit on this
  label. Leave one class out.

## Part 1: retest (no look; the shipped odds, as written in data/predraft-*.json)
Log loss, AUC (pooled and inside a class), said vs did by tier, round, era; against a pick-only logistic.

## Part 2: four looks (k = 4)
- **A. Scouting grades vs the pick (the archive jan_ideas_lab said was missing).** Two public files of pre-draft grades:
  ESPN's (2004-2021) and NFL.com's (2011-2023, 2021 missing). In each source and class, players at the position are ranked by
  grade; x = the mean over sources of log(rank + 2), minus log(rank by actual pick + 2). x above 0 = scouts were lower
  on him than the team that picked him. No grade = 0 (no opinion). The NGS "draft grade" in the same file is left out:
  it is a model that may have been fit on later outcomes. One coefficient shared by the four positions, added to the
  incumbent's log-odds (offset fixed at 1; x centred by position on training rows). Prior: 35%.
  - **Unseen check, scored once:** classes 2004-2010 (ESPN only). Pick-only base and the coefficient are both fit on
    2011-2023, then applied. Must go the same way.
- **B. Older classes for the pick curve.** Classes 1999-2010 added to each fit with a "before 2011" indicator, their
  college inputs filled at the training median. Doubles the hits for TE and QB. Prior: 15%.
- **C. Search of every unused column, selection inside the fold.** For each held-out class, forward selection (up to 2
  columns, chosen by leave-one-class-out inside the training classes, kept only if the inner log loss improves by more
  than 0.002) over the frame's unused college and combine columns. Scored as one procedure, so trying many columns
  can't inflate the answer. Prior: 7%. Its use is to rule things out.
- **D. Rookie market after the draft (landing spot, camp, analysts).** Classes 2020-2023 only (the ranking archive
  starts Dec 2019): x = log(rookie's position rank in the late-August expert rankings + 2) minus log(rank by pick + 2), same
  offset form as A. Prior: 30%, low power.

## Pass
Pooled log loss over the positions, class-cluster bootstrap (20,000 draws), 90% range with Bonferroni 4 (97.5% two-sided) below 0;
better in more than half the classes; walk-forward (2016-2023) the same way; A also on the unseen classes. No position worse by
more than 0.005. A pass is a preview: it goes on the January list behind the refit, and is scored again there on the refit baseline.
Failures are filed as failures.

## Where I'd look hardest for my own error
- **Leakage:** were grades edited after the draft? Check A with ESPN alone and NFL.com alone; a post-draft edit would pull
  a grade toward the pick, which hides an effect rather than inventing one. An edit after NFL results would invent one:
  look for grades that track outcomes among players with the same pick far better in one source than the other.
- Name joins (the match rate by class is printed); ESPN lists fewer players in some years, which shifts ranks.
- C can still only see the columns in the frame.
- 1999-2010 scoring was lower at QB and TE, so B's indicator carries an era shift and may not carry a slope change.

## Follow-ups (filed Dec 21 2026 after A-D were read, before E or F was scored; k = 2 more, 6 in all)
- **E. WR Day 3 step.** Seen in the retest: WR said 28 / 14 / 6% in Rounds 2 / 3 / Day 3 and did 33 / 21 / 3%. Form: the
  shipped inputs plus one flag, pick after 105. Because 2011-2023 suggested it, those classes can't confirm it. **The test is
  1999-2010**: rank only against rank + flag, both fit on 2011-2023. Pass = 95% one-sided bootstrap bound below 0 there, and
  held-out 2011-2023 not worse. Prior 30%.
- **F. Odds shown before the draft.** The page puts the board rank where the pick goes (WR: the board's position rank). Never
  graded, since past boards weren't kept; ESPN's overall ranks 2011-2021 allow it. Rows: every ranked QB / RB / WR / TE,
  **undrafted ones included** (a hit is looked up by name and rookie year for them). F0 (report, no look): said vs did with the
  pick curve fed the board rank. F1 (one look): the same log-odds times a slope plus a shift, one pair for all four positions,
  leave one class out, against F0. Pass = the plan's bar at Bonferroni 6 (a 98.3% two-sided range). Prior 60%.
  - College inputs are left out on both sides: they exist only for drafted players, so using them would leak who got drafted.
  - One outlet's board is noisier than the consensus board the page uses, so the size of any correction is an upper bound.
