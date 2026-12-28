# Can the Prospects 2.0 model be made more predictive? Results (Dec 28 2026)

Builder: Claude (Fable 5.2). **Checker's review: pending** (Claude Opus 5.6; AGENTS.md: a task isn't done until the checker has confirmed it).
Plan, pass rule and code were filed first (c8953b4); this is the one scored run (out/lab.txt). Nothing on the site changed.

**Stamp.** Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023 (13 classes, every class the tab trains on), each class held out; forward in
time from 2016; 2005-2010 (WR 195, RB 121, TE 92, QB 75) a check only. Target: B2S 14+ (TE 12+ at 1.5 a catch; QB best season of Years 1-3 at 20+), and
every mark the January exam uses. Snapshot: `main` at 0b3022b (Dec 27 2026). No 2024-2026 result was read. Every number below is a **full-sample point
difference** in log loss, new minus the tab's model (below 0 is better); brackets are ranges from 20,000 redraws of whole classes, 90% divided over the
position's looks.

## The answer
1. **No single idea makes the Prospects 2.0 model better.** 25 ideas already on file (v3's inputs, the Dec 25 shortlist, the January list's that can be
   built from the repo) were each added to the tab's model. None passes. None of the 15 "adds" ideas beats the luck check: the closest are TE `prog`
   (9% of shuffled lists did as well) and WR `seasons` (15%).
2. **Picking the best inputs makes it worse.** `picked` chooses inputs on the training classes and is then graded on the class it never saw: WR +0.0049,
   RB +0.0029, TE +0.0020 (all worse), QB -0.0068 with a range of -0.0356 to +0.0243. That is what "try them all and keep the winners" costs here.
3. **Averaging the tab's model with v3 helps a little at WR and RB.** Three of 41 looks pass, all three averages, none a new input:

| | All marks | Range | Head mark | Classes | Forward | Without best 3 | 2005-2010 (all / head) | AUC | Hits in first K |
|---|---|---|---|---|---|---|---|---|---|
| RB `half_v3` | -0.0060 (-1.8%) | [-0.0109, -0.0007] | -0.0134 (-4.9%) | 10 of 13 | -0.0087 | -0.0042 | -0.0093 / -0.0157 | .863 to .872 | 19 to 19 of 36 |
| WR `half_v3` | -0.0044 (-1.5%) | [-0.0073, -0.0017] | -0.0036 (-1.4%) | 10 of 13 | -0.0046 | -0.0036 | -0.0017 / -0.0006 | .822 to .834 | 15 to 15 of 39 |
| WR `committee` | -0.0020 (-0.7%) | [-0.0036, -0.0001] | -0.0036 (-1.4%) | 12 of 13 | -0.0016 | -0.0015 | -0.0007 / +0.0009 | .822 to .828 | 15 to 15 of 39 |

   `half_v3` = the tab's odds and v3's odds, averaged in log-odds. `committee` = the tab's odds and its three one-input variants, averaged.
4. **It sets odds a little closer. It doesn't pick better names.** The number of hits among the top names doesn't move at either position.
5. **TE and QB: nothing.** The tab's model stays as it is.

## What the three passes are worth
- **RB `half_v3` is the one with clean support.** v3's RB form was fixed before its one look at 2005-2010 (prospects_v3 README), and there the average
  is lower on both measures. It moves a back's odds by 1.9 points on average (largest +16.7 and -9.9) and 47 of 283 backs change tier (14 up, 33 down).
  Round 1 backs average 64% in place of 66% (61% hit).
- **WR `half_v3` passes on 2011-2023, but its 2005-2010 line isn't clean:** v3's WR form was changed after its first version failed on those classes.
  Moves a receiver 1.2 points on average; 46 of 414 change tier.
- **WR `committee` is marginal:** the top of its range is -0.0001, and its head mark on 2005-2010 is slightly worse (+0.0009; test 6 looks at all marks).
- **All three lean on v3 or on v3's inputs, and v3 was picked on these same classes** (about 360 looks at WR, 90 at RB). An average carries half of
  that. Of `half_v3`'s gain, half to two thirds is v3's own lead cut in two (v3 alone: WR -0.0056, RB -0.0061) and the rest comes from averaging two
  models that miss in different places. So these are upper bounds.
- **Both ranges for the two marginal ones sit close to 0:** RB's top end is -0.0007 here and -0.0004 in the second count (another seed).
- By the plan a pass buys **one fair test**, not a change to the tab: lock the form's odds for 2024-2026 and grade it in January beside the entries already
  locked. That needs the owner's say and its own amendment. Nothing was locked here.

## The ideas that didn't pass (out/lab.txt has every line)
- **WR:** `prod` -0.0006, `seasons` -0.0014, `tm2` -0.0009, `ds` -0.0008: all ranges through 0. `v3` alone -0.0056 [-0.0116, +0.0005]: fails test 1 only.
- **RB:** `wyd` -0.0018 and `td` -0.0013 (luck 18% and 26%); `mates` +0.0014 and `ed` +0.0014 (worse, 4 of 13 classes); `hs` -0.0001; `ds` -0.0011;
  `logit` -0.0022 but worse on 2005-2010 (+0.0021 / +0.0120); `v3` alone -0.0061 [-0.0161, +0.0048]: fails test 1 only.
- **TE:** `ryd` -0.0006, `prog` -0.0021 (luck 9%), `ed` +0.0021, `hs` +0.0014, `ds` +0.0019. Yard share uncapped looks good at 12+ (-0.0182) and is
  worse there on 2005-2010 (+0.0279); capped at every mark the same (+0.0255). `v3` -0.0005. `all_in` beats the luck check (4%) and fails four others.
- **QB:** `cmp_starts` is -0.0359 at 20+ (-10.9%) and -0.0058 over all marks with a range of -0.0343 to +0.0262; worse without its best three (+0.0027)
  and on 2005-2010 (+0.0085); 31% of shuffled lists did as well. It lives at one mark and in three players, as the Dec 25 audit found. `starts` +0.0019,
  `hs` +0.0005, `v3` -0.0015.
- **January ideas not scored here** (PLAN.md says why): WR EPA frozen form, QB sack rate, WR breakout from games played, pick against rank, no-forty
  removal, the pooled pick slope. **WR EPA still runs in January as frozen.**

## Where the tab's odds miss (said / did at the head mark; a description, not a test)
- **RB by era:** 2011-2016 said 13%, 7% hit; 2017-2023 said 13%, 18% hit. Rounds 2-3 said 20%, 28% hit. The drift is on record (R64, prospects_v3 README
  item 8). No fix was tried here.
- **WR, TE, QB:** within 4 points by round band and by era, except TE Round 1 (said 43%, 5 of 10 hit).

## Checks
- **Step 0:** with nothing added, the lab's fit equals `live_on_b2s.py`'s odds for every player (largest gap 0) and prints the tab's own error at all four.
- **The grader can say no and yes** (out/selftest.txt, before the scored run): 0 of 41 pass on scrambled results; a planted input passes at all four.
- **A second count** (`recheck.py`, filed with the plan; its own solver, folds and inputs): the tab's error and all 25 single-idea and `all_in`
  differences agree with `lab.py` to 0.00001. v3's odds equal the file v3's own lab saved, to the third decimal, for all 1,030 players.
- **The three passes counted again** (`recheck_passes.py`, **written after the run**, since `recheck.py` didn't cover the averages; nothing new is scored
  in it): every point within 0.00003, range ends within 0.0003, the same class counts and the same seven test results.

## Where I'd look hardest for my own error
1. **The search before this lab.** The pass rule counts this lab's 41 looks. It can't count the 700 that came before, and v3 is their product. The honest
   reading of a pass is "worth a fair test", which is what the plan says it buys.
2. **Test 1 is close for two of the three.** WR `committee` clears 0 by 0.0001 and RB `half_v3` by 0.0004 to 0.0007. A different seed can't flip them
   (checked with one), but a range that near 0 is a thin pass.
3. **2005-2010 isn't an unseen set** for anything here except v3's RB form. The older classes also use the lab's own estimates for some inputs
   (reception share, yard share, rushing share), not the site's.
4. **No 2005-2010 values for three inputs** (RB `mates`, RB `ed`, TE `ed`): test 6 wasn't run for them. None came close on the other tests.
5. **WR EPA wasn't tested,** and it is the January list's strongest idea on record. "No January idea helps" covers the ones that could be built here.
6. **The shuffle keeps class and round band** but still loosens the tie between an input and the exact pick, so it is a little kind to inputs that
   follow the pick closely.
7. **The `picked` result depends on the stop rule** (add while the inner error falls at all). A stricter rule would pick fewer inputs and land nearer 0;
   it can't turn into a gain the single ideas don't have.
8. **A 2027 prospect isn't a drafted player.** v3 needs its own inputs built for the board (prospects_v3's files were last built Dec 23), so an average
   on the tab would need that build kept current.

## Files
- `PLAN.md`: the plan and pass rule, filed before the run. `lab.py`: the test. `recheck.py`, `recheck_passes.py`: the second counts.
- `out/lab.txt`, `out/lab.json`: every line and number. `out/lab_odds_<POS>.csv`: held-out odds at the head mark for every player of 2011-2023, the
  tab's and each idea's. `out/selftest.txt`, `out/recheck*.txt`: the checks.
