# Dec 24 day lab: rookies, prospects, the usage score and the weekly projections

Owner (Dec 24 2026): "Continue to refine our rookie and prospect models if you can find ways to make them better. Refine our usage score and projections. Make sure
to backtest and double check your work." Lab only: nothing here changes a live file. Each part's plan, rule and code are committed before its first score (CLAUDE.md
rule 10). **Nothing comes off the January list, and the 2024, 2025 and 2026 classes stay shut.**

The 2011-2023 draft classes have been searched hundreds of times (REGISTER), so parts R and P add **players nobody has scored or trained on** instead of new inputs.

## Part R. The rookie (Year 2-3) models and the 1999-2010 classes (filed before any score)
**Data.** The live builder's own frame (rookie_frame.py) back to the 1999 class. Two gaps: (1) nflverse has no targets for 2003-2008; targets.py reads them from the play text and
matches the feed on 99.2 / 100.0 / 99.5% of player-games in 2002 / 2009 / 2010, where both exist (out/targets.txt). (2) There are no pre-draft odds before 2011; both
sides get the odds his pick usually carries, a curve of the live odds on log pick, by position, from 2011-2023. TE is left out: snap share starts in 2012-13. Games are games with a
target, carry or pass (no snap counts), as the 2011-12 classes already are.

**R1 (1 look; a check, not a new form): does M hold up on classes it never saw?** M (y2_unified) beat today's model on 2011-2023, where it was picked. Fit on 2011-2023, scored once on
1999-2010, WR / RB / QB. *Holds* = pooled log loss over every week, each player counting once, below today's model with its 90% range (12 classes resampled) below 0, better in more than
half the classes, season end not worse. *Leans* = below but the range reaches 0. *Fails* = not below. M's January gate and its 2024 tripwire stay as filed whatever this says.
Shuffled results are run first to check the grader.

**R2 (2 looks): more classes in training.** Today's model and M, each with the 1999-2010 WR, RB and QB classes added to the fit (own level for the era, one 0/1 column), scored on
2011-2023, each class held out. Pass for each = every-week log loss below the same model without them, 95% range below 0, more than half of 13 classes, walk-forward 2016-23 below 0,
season end not worse, no position worse by more than 0.005.

**Where I'd look hardest for my own error:** the pick-curve prior is weaker than real pre-draft odds, so R1 leans on rookie production more than the live page does; a gain there could
come from M using points per game for WRs, not from its shape. And scoring was lower before 2011, so said-versus-did there can run high for both.

## Part P. The prospect models and the 2005-2010 classes (filed before any score)
**P1 (1 look): more classes in training.** The live forms on B2S, exactly as the Prospects 2.0 Beta tab has them (main: prospects_v3/live_on_b2s.py; QB's best single season), each with the
2005-2010 classes added to the fit (483 more drafted players; inputs from that folder's files) and one 0/1 column for the era. Scored on 2011-2023, each class held out, all four positions
together at the headline marks (WR 14+, RB 14+, TE 12+, QB 20+). Those older classes were only ever a sealed test for that project, never training data.
Pass = pooled log loss below the same forms without them, 90% range (13 classes resampled) below 0, better in more than half the classes, walk-forward 2016-23 below 0, no position worse by
more than 0.005. Printed beside it, not part of the rule: three marks averaged, AUC, hits among the top names. Shuffled results first.
**Expected:** small. The Dec 21 look that added 1999-2010 to the pick curve alone gave -0.0010 [-0.0048, +0.0026].

### Results of parts R and P (written after the runs; out/)
- **R1: M holds.** On 457 WR / RB / QB rookies of 1999-2010 that no version had seen: every-week log loss 0.3680 -> 0.3598, -0.0082 [90% -0.0118, -0.0047], better in 9 of 12 classes; season end
  0.3643 -> 0.3521, -0.0122 [-0.0161, -0.0082], 11 of 12; better at WR, RB and QB. On shuffled results it had no edge (+0.0065). S and Y are better there too (-0.0049, -0.0132).
- **R2: no.** Adding those classes to the fit: today's model -0.0009 [95% -0.0080, +0.0053], M -0.0002 [-0.0057, +0.0045].
- **P1: no.** -0.0005 [90% -0.0036, +0.0020], 7 of 13 classes; same hits among the top names at WR, RB and TE, one fewer at QB.

## Part W. The weekly projection: team context (filed Dec 24 before any 2022+ score)
**Idea.** The live number corrects each player on his own inputs. Sleeper projects players one by one, and nobody checks that a team adds up. New inputs, all known before kickoff:
- **teammates** (wkfeat.py): target and carry share normally held by teammates ruled out of this game (Out / Doubtful on the final report, or a reserve list), the same averaged over his own last 4 games, and
  the difference, so a teammate coming *back* counts (the live inputs only see one leaving); the difference again within his position;
- **Sleeper's own numbers added up by team** (wk_lib.py `context`): touchdowns against the betting line's team total, passing yards and touchdowns against the receivers' sum, team sums, his share of
  targets, carries and points, and how far that is from his real recent share;
- **his place in the group**: his rank at his position on his team, the points of the others there; **his QB**: the same one as last game, his number against this team's QBs so far;
- **rest** days, each side.
**Development, 2018-2021 only, each season held out** (wk_dev.py, wk_dev2.py; 9 kinds of input, 8 combinations, 9 strengths of fit). Against the shipped form's -0.070: the four and rest, -0.227 squared error,
4 of 4 seasons, every position. Tried and left out: hurt exits, defenders and linemen ruled out, the Schedule Edge, the other team's sums (nothing, or no more once these are in).
- **A leak found and dropped in development:** one more input, our own numbers added up by team, was made from players who ended up on the field, so it knew who sat. It's gone; every team input is now made from Sleeper's
  whole feed (wk_lib.py `feed`), whoever played.
- **What Sleeper's archive knows:** it's the number at kickoff. Of players it has at 5+ points 0.1-0.8% a season didn't play, and 2-11% of the Questionables who sat still have a number: late scratches are out of the feed. So the
  gain was split in development: team-weeks where no Questionable teammate sat, -0.22 to -0.23 on 14,705 rows; the others -0.13 to -0.26 on 4,665. It isn't about late scratches.
**Frozen form.** stack_lab's own-model form (ridge penalty 3000 by position and trees, averaged, on what the fixed blend missed), its inputs plus `NEW` in wk_lib.py. Nothing else changes. No expert ranks.
**Score (1 look; 2022-2025 walk-forward, once).** Against **the live number** (E+ fit with the ranks in and served with them blank, as the site runs it). Passes if:
1. squared error lower with its 95% range (3,000 draws, the wider of player and season-week clusters) below 0;
2. better in 3 of 4 seasons, and no position worse with its range wholly above 0;
3. bias-matched miss not higher;
4. start/sit pairs not lower;
5. still lower on team-weeks where no Questionable teammate sat.
**Then** 2026 Weeks 1-15 once, as a veto only: it fails if its range is wholly above 0. Those weeks were used once before for this tool, so they aren't fresh; Weeks 16-18 aren't touched.
**Then, early in the week** (`--early`): every projected player moved back by a real first-run-to-last-run move, each team's sums made again. If it doesn't hold there (range below 0, 3 of 4 seasons), the new inputs are for game-day runs only.
Before all of it, `--shuffle`: the new inputs handed to other players of the same position and week must not help.
**Where I'd look hardest for my own error:** 2022-2025 has now been read by several weekly labs (this form isn't one of them, and nothing here was chosen on it). Rows are players who were on the field, for every column alike.
Reserve-list status comes from nflverse's weekly rosters; the live build has to get the same from what it can download that morning.

### Results of part W (written after the runs; out/)
- Shuffled inputs: +0.034, no help. **2022-2025, once: passes all five.** Against the live number -0.166 [95% -0.214, -0.118], 4 of 4 seasons (-0.159, -0.184, -0.105, -0.214); QB -0.30, RB -0.24, WR -0.16, TE -0.06;
  bias-matched miss -0.005; start / sit 57.37% against 57.00%; -0.130 on team-weeks with no late scratch.
- **2026 Weeks 1-15: not vetoed,** -0.046 [-0.147, +0.041]: about a quarter of the earlier gain, not told from chance. Start / sit level (57.79% against 57.86%).
- **Early in the week: holds,** -0.285 [-0.337, -0.235], 4 of 4. Read it as "holds", not as a bigger gain: the moves were drawn player by player, which itself makes team sums disagree, and that is what the inputs mend.
- **As the site builds it** (wk_module.py; no play-by-play, the builder's carry share): -0.150 [-0.198, -0.101], 4 of 4. With only reserve lists known, as on a Tuesday: -0.149. With "no Sleeper number" as the test for out: -0.151.

## Part U. The usage forecast (≈ PPG) with his next game's projection (filed Dec 24 before any 2022+ score)
**Development, 2013-2019 and 2018-2021** (role_dev.py, rf_dev.py). Tried: his own hurt exits read out of play-by-play (exits.py: averages without those games, a flag), teammates missing or hurt (mates.py), the
Schedule Edge of his next 1-4 games, and Sleeper's number for his next game moved back to early in the week.
- **Hurt exits and teammates: too small.** Over all forecasts RB -0.04 squared error, WR -0.02, TE +0.03. After a game a back left hurt the forecast ran 0.57 a game low and the flag mends it (miss 3.05 -> 2.78), but that is 222
  forecasts in 33,030. Not carried on.
- **Schedule: nothing** at WR and TE, -0.05 at RB.
- **His next game's number:** miss RB 3.394 -> 3.353, WR 3.052 -> 3.013, TE 2.061 -> 2.044.
**On record:** another chat scored a close relative on Dec 23 (forecast + one weight x (Sleeper's next game - forecast); 2020-2025 and 2026: passed at each position, about half as big on early-week numbers) and set it aside for January.
NOTES (J46c) has a third. So this is a repeat on seen seasons with a slightly fuller form, not fresh evidence.
**Frozen form:** forecast + a (gap) + b (gap x thin) + c (no number) + d (no number x forecast), gap = Sleeper's early-week number - forecast; ridge 30 by position, on RF3 forecasts from fits without that season.
**Score:** 2022-2025 walk-forward once (k = 3 positions, 98.3% ranges by player): miss lower with its range below 0, 3 of 4 seasons, squared error the same, rank order not lower, bias not worse by more than 0.05. Then 2026 as a veto.
**The 0-100 score doesn't change whatever this says** (owner, Dec 13: it stays a read of usage).

### Results of part U (written after the runs; out/rf_confirm.txt, rf_veto.txt, rf_export.txt)
- **Passed at all three positions, 2022-2025** (21,188 forecasts): miss RB 3.124 -> 3.054 (-0.069 [98.3% -0.098, -0.042]), WR 2.874 -> 2.804 (-0.070 [-0.092, -0.050]), TE 1.959 -> 1.916 (-0.043 [-0.063, -0.025]), 4 of 4 seasons
  each; squared error -0.550, -0.473, -0.289, every range below 0; rank order up a little.
- **2026 through Week 15, once, as a veto:** RB -0.079, WR -0.080, TE -0.004 (its range through 0). Not vetoed. WRs' lean went from 0.08 to 0.23 low.
- Next-game numbers shuffled between players (out/rf_shuffle.txt): miss +0.003, -0.003, +0.015, no pass, so the grader is not handing it out.
- Shipped as `RF4_W` in index.html, fit on 2018-2025 (rf_export.py; tests/site/fixtures/rf4.json holds the page to the fit). One plain weight did about as well (squared error -0.536 at RB against -0.550).

## Beside the plan: first downs and yardage bonuses (first_downs/; a bug fix, not a model test)
The redraft site's rates (its scripts/backtests/scoring_extras) carried over. `counts.py`: our finished games against Sleeper's own first-down counts, and what Sleeper projects over what players get. `bonuses.mjs`: in the two
built-in leagues that score yardage bonuses or 50-yard touchdowns, the points added on 2026 Weeks 1-15 against the real ones. Both read files saved from Sleeper's public stats and projections pages.

## Part S. The Year 2-3 odds after the rookie year (stage 2), and the 1999-2010 classes (filed Dec 24 before any score, commit 0b02249)
**Why.** Part R tested the end-of-rookie-year odds on classes nobody had scored. The update those players get in Years 2 and 3 (scripts/y2/y2_stage2.py: F, a hit this season; N, a hit next season for a player who misses this one) has only
ever been read on the classes it is fit on. Its fits are thin: N learns from 5 to 20 hits a position.
**Data.** The live builder's own panel and inputs (after team games 4, 8, 12 and the end of each season), on end-of-rookie-year odds held out by class: 1999-2010 by the fit on 2011-2023 (part R), 2011-2023 each class by the
others. WR, RB, QB before 2011 (no TE: snaps). QBs who sat as rookies are left out on both sides. A player counts once. Outcome: a season at the mark in Year 2 or 3 (8+ games), as the page says it. Classes after 2023 aren't loaded.
- **S1 (a check, no look at a new form):** today's update, fit on 2011-2023, scored once on 1999-2010, against the frozen end-of-rookie-year odds. *Holds* = log loss lower with its 90% range (12 classes resampled) below 0 and lower in more than half the classes.
  Said against did is printed beside it.
- **S2 (1 look): one fit for all positions,** the idea that made M better: point gaps as a share of the mark, shared slopes, each position's own level. F and N each pick from 7 forms (today's; one fit at strength 0.1, 0.3, 1.0; its average with today's at the same
  three) **inside 1999-2010 only,** by lowest held-out log loss there. If both pick today's, there is nothing to confirm. The picked pair is scored once on 2011-2023, each class held out.
- **S3 (1 look): more classes in training.** Today's form with 1999-2010 added and one 0/1 column for the era.
**Pass, S2 and S3 alike:** log loss below today's, 97.5% range (two looks) below 0; better in more than half of the 13 classes; lower when only classes two or more years older are trained on (2018-2023); no position worse by more than 0.005.
Results shuffled between players of a position are run first and must not pass. A pass changes nothing on the page now: model definitions are frozen until after Week 18, so it goes to Fable for January.
**My odds:** S1 holds 90%; S2 25%; S3 20% (R2 and P1 both said no).
**Where I'd look hardest for my own error:** the old classes' starting odds rest on the pick's usual prior (part R), so S1's "frozen" side is a little weaker than the page's; and 2011-2023 has been read many times for stage 1, once for stage 2's strength C.

**Amendment 1 (Dec 24, after S1 and the development runs, before any score on 2011-2023).** A player counted once over all his rows. Someone who hits in Year 2 has 3 rows and someone who misses has 7, so each row of a hit weighed more than
twice a miss's, and that rewards any form that says more. Seen in S1's said-against-did line (said 34%, "did" 53%). Now he counts once in each part (in Year 2, after Year 2, in Year 3), where everybody has the same number of rows. S1 is
printed again with it. The development runs weren't affected (F is weighed by player and season, N among players who missed). The rule doesn't change.
**S1 shuffled** says nothing: the frozen side isn't refit, so on shuffled results any fit near the average beats it. S2 and S3 refit both sides, so their shuffles count.
**Development picks (out/stage2_dev.txt):** F the average of today's and one fit at strength 1.0 (-0.0015 [-0.0048, +0.0021], 8 of 12); N one fit at 0.3 (-0.0114 [-0.0215, -0.0018], 6 of 12).

### Results of part S (written after the runs; out/stage2_*.txt)
- **S1: today's update holds.** On 457 WR / RB / QB of 1999-2010 it cuts the error of the frozen end-of-rookie-year odds by a third: 0.3215 -> 0.2048, -0.1167 [90% -0.1348, -0.0994], better in 12 of 12 classes and at every position. It ran a little low
  in the middle there (said 34%, 41% hit; said 61%, 75% hit).
- **S2: better in 12 of 13 classes, but not a clean pass.** 2011-2023, each held out: 0.1628 -> 0.1559, -0.0069 [97.5% -0.0100, -0.0033]; WR -0.003, RB -0.003, TE -0.020, QB -0.013; better in all three parts; -0.0116 with only older classes in
  training, 6 of 6. All four conditions met. **The rule also said shuffled results must not pass, and they did** (-0.0031, first seed). With eight more shuffles (out/stage2_shuffles.txt; run after the score, to size it) noise gives -0.0011 to -0.0050,
  -0.0030 on average, and passes 2 times in 9. Four separate fits on few hits overfit more than one shared fit does, so a pooled form gains on noise too. The real gain is bigger than all nine, by about 0.004 over the average. So: less error on
  players it hadn't seen, part of it from overfitting less, and the control I filed was the wrong one for a form like this. By the letter it isn't a pass.
- **S3: no, by a hair.** -0.0022 [97.5% -0.0048, +0.0003], 8 of 13; -0.0056 with only older classes in training, 5 of 6. Shuffled: -0.0027, no pass.
- **For Fable.** Is S2 worth a gate next to M's? The clean test is the 2024 class once Year 3 is over (after Week 18): this form, fit on 2011-2023, against today's, once. Nothing here has read a class after 2023, and nothing live changes.

## Part T. Rookies 2.0 with its fits shared by the four positions (filed Dec 24 before any run; the owner, 10:06 am: "If you haven't taken a look at the 2.0 prospect and 2.0 rookie, those would be good places to look")
**Prospects 2.0 already had its turn:** part P is its forms on its own target, and one model for all four positions was tried on the prospects on Dec 21 (prospect_unified: no). So this is Rookies 2.0 only.
**Idea.** Rookies 2.0 works his best two seasons out from Years 1, 2 and 3 as spreads. Each step (does he play enough games, at how many points a game, how wide the misses run) is fit for each position by itself, on 84 to 327 rookies. Here
they are fit once for all: points as a share of the position's mark, shared slopes, each position's own level. That is what helped in part S, on another target.
**Development, 1999-2010 only, season end** (draft slot stands in for draft-day odds, as in rookies_v2/dev.py): one fit for all four; one for WR, RB and TE with QB on its own; and each averaged with 2.0's own form in log-odds. Lowest log loss at the hit mark is the form.
**Score (1 look), 2011-2023, each class held out, rookies with 2+ games, all positions together, each counting once,** against what the beta tab shows today: 2.0's own form at WR and TE, the live rookie model converted at RB and QB; a finished 20+
year is a QB's hit on both sides. Pass, all six:
1. season-end log loss at the mark at least 0.003 lower (the margin rookies_v2's README asks for), its 95% range (13 classes resampled) below 0;
2. better in more than half the classes; 3. lower over Games 4-15 too; 4. no position worse by more than 0.005; 5. the whole ladder of marks not worse;
6. **a control that fits the form** (part S's lesson: shared fits gain on noise as well): the season-end gain is bigger than the biggest of 10 runs with Years 2 and 3 shuffled between rookies of a position.
**What a pass means:** nothing goes on the tab by itself. It goes to Fable and the owner; 2024-2026 stay shut (the files hold those classes; they are dropped as they are read).
**My odds:** 25%. WR's own form was already strong, and TE's lead rests on 13 hits.
**Where I'd look hardest for my own error:** 1999-2010 also picked one setting of 2.0 (per healthy game), and 2011-2023 has been read by 2.0's own test, its review and part S; pooling was chosen after seeing it help in part S on nearly the same players.

### Result of part T
**Stopped in development; 2011-2023 wasn't scored.** On 1999-2010 none of the four forms beats a fit for each position: one for all +0.0080 [90% +0.0016, +0.0148], three together +0.0039, the averages +0.0021 and +0.0010 (out/rookies2_dev.txt). RB is worse in every one.
2.0's steps are fit on points, which every rookie has, not on a handful of hits, so its separate fits don't overfit the way part S's did.

## Part T2. Rookies 2.0 at RB and QB: averaging the two models (filed Dec 24 before any run)
**Why.** The tab shows 2.0's own form at WR and TE, and the live rookie model converted at RB and QB, where 2.0's own form didn't beat it (error 0.2919 against 0.2885 at RB; 0.4424 against 0.4240 for quarterbacks still open). Two different models that are about level often beat both
when averaged; that is M's idea on the old target. RB's own form lost on two backs it was nearly certain about, and an average can't be that sure. At WR the average was tried on Dec 22 and lost (+0.0103), so WR and TE aren't in this.
**Form, no choices:** the mean of the two, in log-odds. A finished 20+ year is a QB's hit on every side.
**Gate:** 1999-2010, each class held out, draft slot for draft-day odds. If the average isn't below the live one there at season end, it stops.
**Score (1 look):** 2011-2023, the same six conditions as part T, on RB and QB together, against the live one converted. The shuffles are 10 again.
**Seen already:** both models' own scores on 2011-2023 (rookies_v2/scorecard.txt), so an average doing well there is no surprise. **My odds:** 45%.

### Result of part T2
- **Gate passed:** on 1999-2010 the average beat the live one converted by -0.0087 [95% -0.0181, -0.0014], 9 of 12 classes (out/rookies2_avg_old.txt).
- **Score: no.** 2011-2023, 312 rookies, 64 hits: 0.3100 -> 0.3093, -0.0008 [95% -0.0183, +0.0204], better in 9 of 13; RB -0.0009, QB -0.0003. Games 4-15 -0.0031, through 0; the ladder of marks -0.0185. The first condition fails, so the shuffles weren't run.
- **Why it's closer than its record of classes:** the sure ones. At 95% and up the average said 99% and 88% hit (16 rookies); the same two backs of 2012 that sank 2.0's own form at RB are in it. The tab stays as it is.

### Part S, after the score: where the gain sits (out/stage2_redteam.txt)
Rebuilt with separate code for the fits: -0.0069 both ways. Each class left out: -0.0064 to -0.0079. Each position left out: -0.0042 (without TE) to -0.0099. 620 of 739 players get closer odds, 119 don't; the ten that help most carry -0.0037
and the ten that hurt most +0.0026; without the ten best the rest still gives -0.0032. On rows where either form said 5-95%, -0.0143.

## Part V. Is it sharing, or only holding the fits tighter? (filed Dec 24, late morning, before any run)
**Why.** Part S's shared fit gained on shuffled results too, so part of its gain is from overfitting less. If holding today's four separate fits tighter (a smaller strength C) gains as much, that is the smaller change to bring in January, and the shared
form needs a better reason than its score.
**What.** `stage2_old.py shrink`, inside 1999-2010 only: today's separate fits at 0.03, 0.1, 0.3 and 3 times their strength, beside the two shared forms part S picked there (N one fit at 0.3, F the average at 1.0). Each class held out, WR / RB / QB, the same rows.
**This can't pass or fail anything.** It is a third read of the development classes, and 2011-2023 isn't scored. It only words the question for Fable:
- *sharing matters* if the best tighter separate fit gives less than half of the shared fit's gain on N (part S: -0.0114);
- *mostly shrinkage* if it gives three quarters or more; anything between is "both".
Run once more with results shuffled (seed 7), to see how much each gains on noise. **My odds:** mostly shrinkage 45%, both 30%, sharing 25%.
**Where I'd look hardest for my own error:** N has few hits here, so the forms may not be told apart; the split above is on point estimates.

### Results of part V (written after the runs; out/stage2_shrink.txt, out/stage2_shrink_shuffle.txt)
- **Sharing matters.** Next season (N), 1999-2010: today's separate fits held tighter gain -0.0011 [90% -0.0061, +0.0035] at best (0.3 times the strength) and lose at 0.1 and 0.03 times (+0.0053, +0.0196). One shared fit gains -0.0114 [-0.0217, -0.0019]. A tenth of the gain, so by the rule
  above it's the sharing.
- **On shuffled results tighter fits do help** (-0.0024 to -0.0041), as they should where there is nothing to learn, and the shared fit gains more (-0.0065). On real results tighter doesn't help and sharing still does. So the shuffle that part S failed doesn't mean the shared
  form is only a tighter one; it also doesn't say how much of the gain is luck. The 2024 class does.
- **This season (F): today's fits may be held a little tight.** At 3 times the strength -0.0038 [90% -0.0053, -0.0023], 10 of 12 classes, and worse on shuffled results. Not taken further: the lab that chose the strength (y2_stage2/, C 0.1 / 0.3 / 1.0) has already shown strength 1.0
  about level with 0.3 on 2011-2023, so there is nothing fresh left to confirm it on. If F is refit in January, 0.3 and 1.0 for F alone is a fair pair to file.

## Part X. Do the low and high ends still fit the new number? (filed Dec 24, before any run)
**Why.** Every projection shows a range (P20 to P80) around the number. The range models were passed on Dec 18 around the blend, and again on Dec 22's learned mix by nobody: the centre has moved twice since. Part W went live today and moved it a second time. If a
number now knows more about his team, its ends could be too wide, too narrow or off to one side.
**What.** `range_check.py`: the production code (scripts/proj/ranges.py) on 2022-2025, each season's range models fit on 2021 to the season before, centred on the page's number before today and on today's, the same rows.
**Rule (the lab's own bar, NUMBERS N136):** at each position 17-23% of games land below the low end and 17-23% above the high end, on 2022-2025 together. If a tail is outside, the ranges need a fix and the page a note until then. The range error (mean pinball loss) now
against before is printed with it; it isn't part of the rule. 2026 Weeks 1-15 and players who moved a point or more are printed beside it.
**My odds:** still inside at all four 75%; WR or TE high end the likeliest to slip.
**Where I'd look hardest for my own error:** `td_dep` comes from another copy of the builder's frame; the weather percent isn't in either centre; 2022-2025 rows are the ones part W was scored on.

**Amendment 1 (after a first run that was wrong; out/range_check_run1.txt).** The first run taught the range models on every player who was on the field, 0-point games without a touch included. The live builder learns only from games with a target, a carry or a pass
(`train` in build_proj.py). With a fifth of the rows at exactly 0 the low-end model never moves off 0 (every game is at or above it, so no split helps), and its low ends came out at 0 for WR and TE. That is my rows, not the page's. Seen in that run: the high ends, 22.7-23.4%, about
the same before and after. Now the models learn from the builder's own rows and the rule is read on those, as on Dec 18. The games without a touch are printed beside it, for a question the first run raised: the page's low end leaves them out. The bar doesn't change.

### Results of part X (out/range_check.txt)
- **Today's change didn't move the ranges.** 2022-2025, the builder's own rows, below / above: before 18.2% / 22.1%, now 18.1% / 22.3%; no tail moved by more than 0.4 points; the range error is a hair lower (-0.0019 [-0.0036, -0.0002]).
- **By the bar two positions are outside, before today as after:** QB 16.7% / 23.3%, TE 17.1% / 24.0%. On Dec 18, around the older blend and on more rows (2,620, some without a Sleeper number), QB was 22.3% / 20.1%. Nobody had read the ranges around Dec 22's mix; whether the mix moved them isn't tested here.
- **The page's low end leaves out games without a touch.** It says "1 in 5 weeks below"; counting the weeks he was on the field and never got the ball it's 24% (RB), 29% (WR) and 38% (TE), nearly all of it players shown under 5 points. At 5+ points it's 17-19%.

## Part Y. Two repairs to the low and high ends (filed Dec 24, before any run)
**What** (`range_fix.py`): **B** teaches the same models on every game he was on the field for. **C** is B with each end moved in or out by position, by the factor that would have put a fifth of earlier seasons' games past it (between 0.5 and 2). The middle and the shown number don't change.
**Rule, two looks (97.5% ranges):** 2023-2025, walk-forward, games he was on the field for: (1) every tail at every position 17-23%; (2) range error below live's with its range below 0, all positions together; (3) no position worse with its range wholly above 0; (4) 2026 Weeks 1-15:
the eight ends miss 20% by less on average than live's, and the range error isn't worse with its range above 0. If both pass, C only if its eight ends miss by less on 2023-2025, else B.
**If it passes** it goes to the owner as a change to the weekly ranges (ranges.py, build_ranges, the factors with a NUMBERS row), not onto the page by itself. **My odds:** B 40% (its high end stays at 22-24%), C 65%.
**Where I'd look hardest for my own error:** 2022-2025 is where parts W and X were read. On the field means a snap count above 0, which is known after the game: right for scoring, and the page says "weeks", so its words have to say "weeks he plays".

### Results of part Y (written after the run; out/range_fix.txt)
- **By the rule neither passes.** Three of the four conditions hold for both. The first doesn't: B leaves WR and TE low ends at 23.1% and 29.8%, and C leaves RB's at 16.8% and TE's at 24.4%.
- **C is much closer than live all the same.** 2023-2025, every game he was on the field for: 27.8% under and 19.1% over today, 20.4% and 20.1% with C; the eight ends miss 20% by 1.4 points on average, was 4.9 (2026: 1.9, was 6.7). Range error -0.0530 [97.5% -0.0626, -0.0445], and
  -0.0618 in 2026.
- **Nearly all of it is players shown under 5 points.** There 33% (RB), 43% (WR) and 48% (TE) of weeks end under today's low end. At 8 or more it's 15-18%, and neither repair is told from live there.
- **What a second try has to settle first, in writing:** a low end near 0 can't be met to the point (many of these weeks end at exactly 0, and the page rounds the end to a tenth). It isn't rescored here with rounded ends: I've seen the numbers.
- **What went to the page's branch:** one line in the range drawer for RB / WR / TE shown under 5 points (N227). The ranges stay as they are; J60 on the January list.

## Part Z. What could the 2024 class alone say about the shared second-year fit? (filed Dec 24, before the run)
**Why.** Part S left its clean test to the 2024 class. One class has about 60 rookies and a handful of hits, so before anybody files that test: how often would one class show the gain if it's real, and how often if there's nothing there?
**What** (`stage2_power.py`): part S's pair against today's update, class by class on 2011-2023, each held out, on real results and on eight shuffles (seeds 1 to 8). No new form and no new decision: the same comparison, split by class. Reported: the share of single classes that come out better, and by how
much, real against shuffled.
**Read it so:** if a single shuffled class comes out better nearly as often as a real one, the 2024 class can only stop the form (a clear loss), not confirm it, and January's plan should say that.

### Results of part Z (written after the run; out/stage2_power.txt)
- **One class can stop this form, not confirm it.** A single class comes out better 92% of the time on real results (12 of 13) and 68% on shuffled ones (71 of 104). A gain of 0.005 or more: 62% against 29%; 0.01 or more: 31% against 12%.
- So a win on the 2024 class alone would move the odds by about a third. January's plan for it should say what a loss does (the form is dropped) and what a win doesn't do (prove it), and lean on the held-out classes, the older classes and Fable's read for the rest.

## Part AA. Two checks Fable asked for (filed Dec 24, after its review and before either run)
Fable read `Dec_24_review.zip` that afternoon (findings D24-01 to D24-14). It had no data, so two of its points are arguments from the code. Both are run here. **Neither can pass or fail a form**: they say how far to trust two results already on record.
**AA1. The ranges' low ends (D24-05, D24-06; `range_rescore.py`).** Its claim: part Y's shares for B and C turn on whether a low end came out at 0 or a hair above it, since a 0-point week counts as below 0.0004 and not as below 0. Printed: how many low ends sit there and how much of each share is that; C's
factors; B with a factor of exactly 1. Then all three sets of ends again its way: ends and results rounded to a tenth, the low end right when at most 23% of weeks are below it and at least 17% at or below it (the high end mirrored), by position and by shown points (under 5, 5 to 8, 8 and up).
*D24-05 holds* if, at WR or TE, a quarter or more of B's "below" weeks are 0-point weeks against a low end the page would show as 0.0. I've seen the unrounded shares, so B and C don't get a second verdict from this; J60's plan takes the scoring over.
**AA2. The stand-in odds (D24-12; `standin_check.py`).** Its claim: 1999-2010 has the pick's usual odds in place of real pre-draft odds, and if today's model leans on those harder than M, part of M's -0.0082 there is the swap. On 2011-2023, each class held out, both models are scored on the real odds and on the
stand-ins. *The discount:* M's margin on real odds over its margin on stand-ins (at most 1) times -0.0082 is how R1 should be read. If the change in margin has a 90% range that takes in 0, say it can't be told. No new form, and M's gate doesn't move.
**No tenth shuffle for part S:** part Z ran eight more (seeds 1 to 8), so there are seventeen. The biggest gives -0.0050 (seeds 2 and 11), the real gain is -0.0069.
**My odds:** D24-05 holds 85%; the stand-ins flatter M 55%.

### Results of part AA (written after the runs; out/range_rescore.txt, out/standin_check.txt)
- **AA1: D24-05 holds.** Half of B's "below" weeks at WR (11.9 of 23.1 points) and three quarters at TE (22.6 of 29.8) are 0-point weeks against a low end the page would show as 0.0. So "TE's floor at 24.4%" said little about how far C misses. Live's floors don't have this (0.3 to 1.1 points).
  **One detail differs from the review:** what moves C's TE share from B's 29.8% isn't the quarter-point minimum (B with a factor of exactly 1 gives 29.0%). It's a low-end factor a hair above 1 (1.0001 to 1.0002), which pushes a floor of 0.0004 to 0. Same lesson: noise.
- **Scored its way** (rounded, ties counted), 2023-2025: C is inside at every position; live is outside at WR, TE and QB. By shown points it's plainer: under 5, live fails and C passes; **at 8 and up neither repair helps the low end** (TE 15% live, 13-14% with C), and at 5 to 8 C's RB and TE floors are too low. At QB C is right everywhere (20-21% / 22-23%).
  2026: the same picture, but C's WR high end is at 23.5-23.9%. No verdict from this: I'd seen the shares. J60 takes it as two jobs, quarterbacks and players shown under 5.
- **Blank weeks** (on the field, 0 points), 2022-2025, shown under 5: RB 22%, WR 46%, TE 49%; 5 to 8: 3%, 14%, 9%; 8 and up: 0-4%.
- **AA2: the stand-in odds don't flatter M.** 621 WR / RB / QB of 2011-2023, each class held out: M's margin is -0.0059 on real odds and -0.0056 on stand-ins; the swap changes it by +0.0003 [90% -0.0002, +0.0008]. Nor Y (-0.0084 and -0.0078). The swap costs all three about the same (+0.005). So R1's -0.0082 needs no discount on this
  account. **What it can't show:** the curve is fit on 2011-2023 picks, and may fit 1999-2010 worse.

### After Fable's review (Dec 24): how to read parts S, U, W and Z
- **S:** by the letter not a pass, and it stays recorded so. The plain shuffle was the wrong control for a shared form; its -0.0030 isn't luck to subtract. "Better in all four positions" is true in sign; the sizes to trust are WR and RB, about -0.003 each. The walk-forward row (-0.0116) starts from rookie-year odds that hold out one class at a
  time, so later classes are in them, on both sides. January's gate is drafted in ../y2_shared/PLAN.md.
- **U:** one plain weight does as well on average miss (RB 3.031, WR 2.811, TE 1.908, against 3.054, 2.804, 1.916). J62 files it as the default at January's refit. In 2026 the shipped form's lean at WR went from 0.08 to 0.23 low.
- **W:** the nearest number to what a weekday page gets is -0.13 (team-weeks without a late scratch), not -0.166, and 2026's -0.046 is smaller than each of the four earlier seasons. Read the real edge nearer to that.
- **Z:** 68% isn't the rate with nothing there, since the shared form really is better on shuffled results; for two level forms it would be 50%.

