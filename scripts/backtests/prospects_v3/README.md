# The Prospects 2.0 Beta tab, and the prospect models v3 lab (WR, RB, TE, QB)

**The tab shows the live models, retrained on B2S** (owner, Dec 22: "Yes. Just on the beta page."). `live_on_b2s.py` takes the live files, the live inputs and the live code and changes one thing, what counts as a hit; `make_beta_json.py` writes data/prospects-beta.json from it. QB already ran on
his best season of Years 1-3, so its odds are the live file's. Numbers in live_on_b2s.txt: on 2011-2023 (each class held out) the retrained models put B2S hits in about the order the live odds do (AUC WR .822 against .833, RB .863 against .870, TE .869 against .884), and about where plain draft order does (.820, .857, .877). It said "a little better than draft slot" until the confirmation pass: that was against a fitted slot, which loses up to .022 to the fit (../beta_confirm/README.md).

**Since Dec 28 each position opens in our order** (owner: "I want to be able to check it with draft capital"): his odds at the six marks added up in points, not the odds of one mark, which put receivers in the right order less often than plain draft order. `order.py`, `order.txt`, plans/order.md (filed before its run), NUMBERS.md N255.
On drafted players of 2011-2023, each class held out, 95% ranges, pairs of one class in the right order: all four positions 85.4% against draft order's 84.3 (+1.1 [+0.2, +2.1]); WR 85.0 / 84.1 (+0.9 [+0.0, +1.6]; with the mended college seasons 84.6 / 84.2, +0.4, not clear: `../inputs_check/HELD.md`); RB, TE and QB lean the same way and their ranges take in 0. **The fault and its fix were found on these same classes,**
so the page calls it about level with the draft. Each row says "Ours WR3 · Draft WR5", and "Vs draft" sorts by the difference.

**v3 is a finished lab, not shown anywhere.** Built Dec 21-22 2026 at the owner's request ("Create the best wr prospect model you can", then RB, TE and QB, "same goals as before"). It sets odds a little closer than the live models retrained on the same target, and doesn't pick out better names: 55 hits each in 103 top names.
The live board, tiers, cards, tags and odds don't read anything here. **It's a side project (owner, Dec 22: "Don't pull anything from our January list. This is a side project I wanted you to work on.").** JANUARY_PROCESS.md, its queue,
its label and its looks stand as filed. Nothing here replaces a live model without the owner's go.

**What it predicts.** WR, RB and TE: B2S, his best two seasons of Years 1-3 averaged (7+ games, weeks 1-17, a shorter season = 0; a TE's catch counts 1.5). Tier mark 14+ (TE 12+).
QB: his best single season of Years 1-3 (8+ games, 6-point passing touchdowns), 20+, as the owner ruled Dec 18. "Any year of his career" is shown beside it and sets nothing (owner, Dec 21: "I want b2s to be first").
**Players.** Drafted players, classes 2011-2023 (owner, Dec 21: start at 2011). 2005-2010 never train anything. No result of the 2024, 2025 or 2026 classes was read.

## Results
Full sample, classes 2011-2023, each class held out. "Error" is log loss at the tier mark / averaged over all marks; lower is better. The change is new minus the comparison, with the 90% range from resampling the 13 classes. Printed Dec 22 2026 from scorecard_*.txt.

| | Players, hits | v3 error | AUC | Change against the current model's inputs | Against January's plan | Against draft slot alone |
|---|---|---|---|---|---|---|
| WR 14+ | 414, 39 | .2481 / .2938 | .833 | -1.5% [-.0112, +.0040] / -1.9% [-.0096, -.0016] | -5.7% [-.0252, -.0049] / -2.7% [-.0145, -.0019] | -4.7% [-.0240, +.0002] / -3.9% [-.0190, -.0037] |
| RB 14+ | 283, 36 | .2549 / .3281 | .874 | -7.0% [-.0381, -.0017] / -2.4% [-.0156, -.0005] | -5.6% [-.0396, +.0044] / -3.0% [-.0185, -.0020] | -11.7% [-.0607, -.0082] / -4.9% [-.0296, -.0032] |
| TE 12+ | 183, 14 | .1914 / .2517 | .883 | -10.5% [-.0438, -.0026] / -0.1% [-.0089, +.0084] | -4.8% [-.0315, +.0096] / -1.6% [-.0153, +.0070] | -12.3% [-.0537, -.0019] / -3.3% [-.0218, +.0050] |
| QB 20+ | 150, 30 | .3228 / .3174 | .873 | -2.0% [-.0139, +.0015] / -0.5% [-.0087, +.0081] | the same model (the owner kept QB's target) | -7.4% [-.0543, +.0024] / -5.4% [-.0412, +.0060] |

These flatter v3: every form was picked with these classes in view. The cleaner evidence is the one sealed look each position had at 2005-2010:

| | Sealed look, 2005-2010 | What it means |
|---|---|---|
| WR | The first version **failed** (14+ error 3.0% worse than the current model, better in 2 of 6 classes). v3 came after, with these classes in view. | Unproven |
| RB | **Less error, but not from the college inputs**: .2812 / .3219 against .3015 / .3329 for the current model, .3347 / .3464 for January's plan and .3150 / .3378 for draft slot. Its own form with no college input got .2835 / .3233. The order was no better (AUC .887 against .898 and .894). | A better-calibrated draft score. College inputs unproven |
| TE | The first fixed form **failed** at 12+ (.2710 against .2292 for the current model and .2230 for draft slot). The form here was picked after that. | Unproven |
| QB | The first fixed form (with completion rate) **failed** (all marks .3017 against .2743 for the current model). The form here was picked after that. | Unproven |

By the plans' own rules the recommendation for WR, TE and QB stays with the current model or January's plan.

**What RB's sealed look shows** (Fable's review, Dec 22; every number recomputed and matched):
- The college inputs were worth .0251 at 14+ on 2011-2023, the classes they were picked on, and .0023 on 2005-2010 (90% range by player -.0318 to +.0270). The gain came from the draft score: three ways of reading the pick, averaged, instead of log pick alone.
- It's a Round 1 effect. The 20 first-rounders of 2005-2010 hit 45%. v3 said 60%, the current model 69%, January's plan and draft slot 73%.
- Three busts carry the lead over the current model: without Cadillac Williams, Cedric Benson and Jonathan Stewart it goes from -.0203 to +.0033. The lead over January's plan holds without its three biggest helpers (-.0536 to -.0157).
- **For picking out backs it isn't shown to be better than what's live** (top_tier.txt). Its Blue Chip backs hit 13 of 15 on 2011-2023, against 10 of the current model's first 15 and 11 of January's plan's. On 2005-2010 they hit 5 of 13, against 7 and 7.
- **All four positions together:** the top tiers hold 103 names (68 from 2011-2023, 35 from 2005-2010). v3's had 55 hits and 29 busts. The same number from the top of the current models, retrained on the same target, had 55 and 29. Draft slot alone had 53 and 31.
  Over all marks v3's error on 2005-2010 is 1.8% to 4.6% lower than theirs, but WR, TE and QB were changed after a look at those classes. So converting the live models to B2S would get nearly all of this.
- Late picks: the backs of 2011-2023 at 35% or better were given 71%, 44% and 42% (Round 1, Round 2, Round 3 or later) and hit 10 of 14, 7 of 13 and 2 of 5. Few late picks get that high, so those odds rest on very little.
- TE on the same classes: the form here got .2379 at 12+, its own form with no college input .2159.

**RB's Blue Chip line moved from 35% to 50% (Dec 22).** The owner: "I'm seeing a lot of rb busts in the blue chip tier." At 35%, WR's line, it held 32 backs with 19 hits and 11 busts, and January's plan had 21 hits and 7 busts in its first 32.
Between 35% and 50% there were 17 backs with 6 hits. RB now uses QB's cuts (50 / 25 / 10) plus a 5% step. The odds didn't change, and the locked files don't carry tiers.

**The repo's red-team checks** (red_team.txt). The current-model form, refit on the live target, lands within 1.5 points of the live files' held-out odds for every WR, RB and TE (the live fits also train on the 2024 class, kept shut here) and within 0.11 for QBs.
TE's lead over January's plan rests on one player: without Kyle Pitts it is zero. RB's shrinks by two thirds without Trent Richardson but holds. Inside Rounds 1-3 the AUCs are WR .689, RB .751, TE .776, QB .839 (current: .677, .711, .704, .830).
The results hold at 6-, 7- and 10-game gates.

**Looks.** About 360 on WR, 90 on RB, 125 on TE and 85 on QB, against a cap of 8 a year in REGISTER.md, so the 2011-2023 grades above flatter these forms. looks/ has the printouts.
Some inputs on the January list were looked at here too: WR EPA, early declare, recruiting rank, shared backfield, career starts (QB), pick against rank, TE yard share uncapped, RB direct logistic. The list doesn't change (owner, Dec 22).

## This project's own exam
Odds for the 141 RBs, TEs and QBs and the 102 WRs of 2024-2026 were locked Dec 21 2026, and the no-college-input odds Dec 22. Each script refuses to run before Week 18 is in, or if a file has changed.
**It runs once, after the January list's own tests are finished, so it can't steer them.**
- `january_exam.py grade RAW` (WR; frozen_2024_2026.csv, sha256 2ea54c06966eae51fcbdaa20a49cc4eb57b602de5e09e8552646c4f58b8288a9)
- `january_exam_pos.py grade RAW` (RB, TE, QB; frozen_pos_2024_2026.csv, sha256 c03836ea63250f7478c963a5750481b34ecc1d735570de1d4a8151072b71c30b)
- right_flags_2024_2026.csv: RB and TE with a few wrong Combine inputs put right, printed after the exam for the record only (Amendment 3, sha256 92075777e5589d28bcffc41c724a5de61a8d5fd94661fa4f642f69621f76f91f)
- frozen_draft_score_2024_2026.csv: v3's form with no college input, RB, TE and WR (sha256 7fb290c7991e94f9fbfd0b733072cfb44e89561e76c7940c6d97306992d9d44f)
- **The rule was amended Dec 22, before Week 18 and with no 2024-2026 result read** (plans/EXAM_AMENDMENT.md, filed text sha256 37eb6be4337a39b0d6cee90d57e7b47fbe02d5bcf1f26d6a1efaffd6db7bc9cc; with Amendment 2, 34a5e705f834b78421ecfe8259ac613313f6d2c7855efa9d64251fe3fbf5f19d; with Amendment 3, 3abe291ee172fc57bfeb9b128708b656fa017e7afb4b31a033532a3ebdf20a24; with Amendment 4, 491cfca82b8b3ed676966db37eb9c94b6cffb41939d8d5959544eed4c6721549).
  The first rule passed a model that is no better about 4 times in 10. Now a lead counts only past a margin such a model reaches 1 time in 10 (simulate_exam.py, from the locked odds alone): RB .0156 over the current model and .0219 over January's plan, WR .0083, TE .0197, QB .0118.
  - **RB:** lower by the margin and in 2 of 3 classes, it goes to the owner as a possible replacement; the comparison that counts is with whichever model is live at RB once the January list's tests are finished (Amendment 2). Lower but inside the margin, nothing changes and it's graded again next January. Not lower, it's withdrawn. It's also graded against its own form with no college input.
  - **WR, TE and QB:** for the record only; their live models stay. QB is withdrawn as a candidate, because the exam can't see a lead the size it could have (.003 expected against noise of .010).
  - An RB model that is exactly right still clears the margin only about 3 times in 10.

## Where I'd look hardest for my own error
1. **The search.** Hundreds of looks on 14 to 39 hits. TE and QB leads are inside what that alone can make.
2. **College links.** Names are matched to ESPN box scores (91-95% of drafted players found). A missing match reads as average for his pick. Checked Dec 22: of 1,629 linked players, 2005-2026, the matched team is the drafted school for all but 11, and those 11 changed schools (check_links.txt). Link rules: wr_build_inputs.py `NAMES`, pos_build_inputs.py `NAMES`.
3. **Two hands on one input.** RB reception share, TE yard share and the QB rushing share come from the site's own files from 2011 on, and from this folder's estimate before that. The sealed look mixes the two.
4. **12 of 880 best-two results differ from the live page, Jordan Matthews 2014 most (16.0 there, 13.5 here), and it isn't the owner's sheet.** (This line used to say it was; corrected Dec 22 after Fable's third review.) The NFL file lists every season under a player's latest position, so a receiver
   who later moved to tight end gets the tight end's extra half point a catch on the live page, and a tight end now listed elsewhere loses it: 10 of the 12. The other two (Ingram and Young, 2011) are stat corrections made since. The owner settled it Dec 18: score the position he was drafted at, from January
   (b2s_migration/PLAN.md, step 1). The tab already does: it matches that file on all 880.
5. **A few Combine rows were missed** (Fable's third review). The Combine file has no id for some players and the lab looks rows up by id, so 13 Day 3 backs since 2005 who ran a forty are flagged as having none, five of them in the locked odds (Marks, Blue, Isaiah Davis, Laube, Miller), and a few weights come from
   rosters. The inputs stay as locked. Put right, RB error moves by less than .002 at every mark, those five gain 0.5 to 3.9 points, and nobody else moves more than 0.35 (looks/combine_ids.txt; plans/EXAM_AMENDMENT.md, Amendment 3). The tab uses the live file's flags, which don't have this fault. They have the opposite
   one: six fullbacks of 2011-2013 who ran are flagged as having no forty. That was found Dec 17, is fixed in build.py since Dec 18 and reaches the data in the January rebuild (p04_years13/PLAN.md, Decisions). On the tab it holds those six 2 to 6 points low and moves nobody else by more than half a point.
6. **A 2027 prospect isn't a drafted player.** His pick is the consensus board, his last season isn't always finished, his weight and forty aren't known. The odds treat the board pick as if it were real.
7. **The label.** JANUARY_PROCESS.md's new game rule (1+ offensive snap) isn't in these labels; they count games with a stat line, as the live B2S does.
8. **Level by era.** RB odds run high early and low late (2011-2016 said 17 hits, did 9; 2017-2023 said 19, did 27), the same drift R64 has on file for the live model.

## Files
- `wr_build_inputs.py`, `wr_model_v3.py`: WR inputs, then fit, scorecard and odds. `college_pool.py` (writes pool.parquet), `growth.py`, `pos_build_inputs.py`, `qb_build_inputs.py`, `pos_model.py RB|TE|QB`: the same for the rest. RAW is a folder of public files; the scripts download what's missing.
- `<pos>_inputs.csv`, `<pos>_odds.csv`, `scorecard_<POS>.txt`, `*_model*.json`: what they wrote. Each script's `--selftest` checks the grader can say no (shuffled results, a planted signal, hidden classes).
- `recheck.py`, `recheck_pos.py`: the same models from separate code, no shared functions; largest gap 0.07 points.
- `live_on_b2s.py`, `live_on_b2s.csv`, `.json`, `.txt`: the live models retrained on B2S, their odds and their grades. `make_beta_json.py`: writes data/prospects-beta.json for the page from those. It leaves the 2024 class out and rounds odds and points down. Since Dec 31 also his chance at each of the six marks, for his best two seasons (`b1`..`b6`; the page's `b6`) and for any year (`c1`..`c6`; `c6`): J127 (`../strip_odds/`) tested them against his tier's record.
- `capture.csv`: the share of college incompletions whose play-by-play names the receiver, by season: 72% in 2020, 20% in 2024, 94% in 2026. College EPA per target moves with it, whatever the player did.
- `top_tier.py`, `top_tier.txt`, `top_tier.json`: hits and busts in each position's top tier beside the same number from every other model, on both sets of classes. `check_links.py`, `check_links.txt`: the college links.
- `simulate_exam.py`, `simulate_exam.txt`: what the exam can and can't show, from the locked odds alone. `red_team.py`: the RED_TEAM_CHECKLIST checks. `plans/`: the test plans and the exam amendment, with each version's hash (cut a file at an "## Amendment" heading, drop the last newline, and it matches the line above). `looks/`: every round's script and printout, and the WR side checks.

## How far off the projected points are (Dec 31 2026)
**Now (J130, `../b2s_forms/`):** the points are read off the odds (`curve` and `project` in live_on_b2s.py, N321), no longer a straight line of their own: his middle outcome (`pb`), and for a quarterback his chance of a season that counts (`pl`) and his points if he has one (`pi`). Average miss, same men, each class held out: WR 3.0 (62% within 3), RB 3.5 (57%), TE 2.5 (71%), QB 3.9 (67%); the quarterbacks who did have a season landed 4.3 from their `pi`. `grade.miss` in the file carries these, and the page says them.

**Until then**, a straight line (b2s_proj.py's ridge), which this table and Fable's read are about. Projected B2S (`pb`), classes 2011-2023, every drafted man, each class held out, against the file's own result; full-sample averages from `data/prospects-beta.json`, which carries them now (`grade.miss`, make_beta_json.py):

| | Men | Average miss | Within 3 | Draft slot alone misses by (Fable) |
|---|---|---|---|---|
| WR | 414 | 3.2 | 58% | 0.22 more [+0.07, +0.38], worse in 9 of 13 classes |
| RB | 272 | 3.7 | 50% | 0.06 more [-0.02, +0.12] |
| TE | 183 | 2.6 | 69% | the same |
| QB | 150 | 5.1 | 39% | 0.18 more [-0.17, +0.51] |

Fable built the number again from its description, before opening this code (high, Dec 31): the same misses (WR 3.21, RB 3.68, TE 2.60, QB 5.10), and with this folder's own fit, each class left out, every man to rounding. What it added:
- **Quarterbacks miss by 5, not 3.** The builder had said "about 3 at every position" from the older page's number, which is about his best two seasons. Of 62 projected between 3 and 11, 42 never had a season and the rest averaged 16.5: the number stands between two kinds of men and is right for neither. The page says so now.
- At the very top it may run high: quarterbacks at 24 or more came in 3.6 lower (8 men), all positions at their top marks 2.8 lower (19 men). Picked after seeing the table, one look: not a rule, and nothing was changed for it. To be counted again with the class of 2024 in.
- Men projected 13.5 to 15.5 at the other three positions (18) averaged 13.4; half landed between 11.4 and 15.9.
