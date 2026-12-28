# The six January ideas the first lab left out: results (Dec 28 2026)

Builder: Claude (Fable 5.2). **Checker's review: pending** (Claude Opus 5.6; AGENTS.md: a task isn't done until the checker has confirmed it).
Plan, pass rule, inputs and code were filed first (024b480); this is the one scored run (out/lab.txt). Nothing on the site changed. Nothing was locked.

**Stamp.** Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023 (13 classes, every class the tab trains on), each class held out; forward
in time from 2016; 2005-2010 (WR 195, RB 121, TE 92, QB 75) a check only. Target: B2S at every mark the January exam uses (head marks: WR and RB 14+,
TE 12+ at 1.5 a catch, QB best season of Years 1-3 at 20+). Snapshot: `main` at 0b3022b (Dec 27 2026); college files fetched Dec 28. No 2024-2026 result
was read. Every number below is a **full-sample point difference** in log loss, new minus the tab's model (below 0 is better); brackets are ranges from
20,000 redraws of whole classes, 90% divided over the position's looks in both labs (WR 12, RB 14, TE 13, QB 10).

## The answer
**None of the eight looks passes. The Prospects 2.0 model stays as it is.**

| Pos | Idea | All marks | Range | Head mark | Classes | Forward | Without best 3 | 2005-2010 (all / head) | Luck | Tests failed |
|---|---|---|---|---|---|---|---|---|---|---|
| WR | `epa`, expected points (frozen input) | -0.0037 (-1.2%) | [-0.0092, +0.0015] | -0.0037 | 8 of 13 | -0.0023 | -0.0009 | +0.0090 / -0.0001 | 1.3% | 1 (and see below) |
| WR | `bo_gp`, breakout from games played | +0.0029 | [-0.0028, +0.0089] | +0.0019 | 3 of 13 | +0.0055 | +0.0044 | +0.0001 / +0.0018 | 99% | all |
| WR | `pvr`, pick against rank | +0.0026 | [-0.0003, +0.0063] | +0.0054 | 5 of 13 | +0.0037 | +0.0031 | -0.0024 / -0.0003 | 97% | 1-5, 7 |
| QB | `sack`, sack rate | +0.0083 | [+0.0013, +0.0172] | +0.0055 | 4 of 13 | +0.0047 | +0.0112 | +0.0026 / -0.0076 | 79% | all |
| QB | `pool`, pooled pick slope | -0.0035 | [-0.0124, +0.0083] | -0.0019 | 10 of 13 | -0.0021 | -0.0019 | +0.0012 / +0.0031 | none to run | 1, 6, 7 |
| TE | `pool`, pooled pick slope | -0.0013 | [-0.0055, +0.0026] | -0.0012 | 8 of 13 | -0.0023 | -0.0002 | -0.0029 / +0.0009 | none to run | 1, 7 |
| RB | `no_nf`, no-forty flag taken out | +0.0064 | [-0.0023, +0.0150] | +0.0048 | 4 of 13 | +0.0097 | +0.0093 | +0.0048 / +0.0079 | none to run | all |
| RB | `rounds`, flag replaced by round bands | +0.0041 | [-0.0086, +0.0184] | -0.0059 | 5 of 13 | +0.0088 | +0.0082 | -0.0026 / -0.0270 | none to run | 1, 3, 4, 5 |

"Luck" is the share of 300 shuffled lists whose best gain was at least as good. "None to run": nothing to move between players, so the stand-in applies
(lower on 2005-2010 on both measures).

## One at a time
- **WR expected points is the only one that helps, and it doesn't pass.** It is lower on 2011-2023 by 1.2%, in 8 of 13 classes, forward in time, and it
  beats the luck check (1.3%). Its range runs through 0, so it fails test 1. **It is also worse on 2005-2010: +0.0090 over all marks, worse in all 6
  of those classes, +0.0119 without its best three.** Test 6 wasn't applied, by the plan's rule, because the input is on file for 47% of those
  receivers (under half). Had it been applied it fails that too. So read it as failing two tests, not one.
  - The earlier record said the same: -0.0013 on 2011-2023 and +0.0030 on 2005-2010 against the live model (Dec 26).
  - Every fold picked the steepest decays on offer (0.7 in 7 folds, 0.6 in 6), the edge of the list.
  - Without its three biggest helpers (Stefon Diggs, T.Y. Hilton, Amon-Ra St. Brown) the gain is -0.0009.
  - Hits in the first 39 names: 16, against the tab's 15. AUC .825 against .822.
  - **This isn't January's test.** A different base model, and the decay picked on a different measure. January still runs the frozen form as filed.
    Nothing here is January evidence, and nothing here changes that test.
- **WR breakout from games played: worse.** It changes the flag for 16 of 414 receivers (all newly "early"), and the model is worse for it, in 10 of 13
  classes. 99% of shuffled lists did as well. The plan said test 6 wouldn't run for it (no 2005-2010 receiver's flag changes); the code ran it,
  because a model refit on changed flags moves the older classes' odds a little (+0.0001). It fails every other test, so nothing turns on this.
- **WR pick against rank: worse,** as on Dec 26.
- **QB sack rate: clearly worse.** The whole range is above 0, as on Dec 26.
- **Pooled pick slope: small, and inside its own noise.** QB -0.0035 in 10 of 13 classes, but worse on 2005-2010 on both measures. TE -0.0013, and its
  2005-2010 line needs three players (+0.0003 without them). Neither range is near clearing 0. The form's definition is mine (PLAN.md).
- **RB no-forty flag: the model is better with it.** Taking it out costs +0.0064 (worse in 9 of 13 classes, worse forward in time, worse on
  2005-2010). Round bands in its place cost +0.0041. Neither range clears 0 in the other direction, so this is "no reason to remove it", not proof the
  flag works. The filed test of the flag (its own shuffle within round) wasn't run here.

## Checks
- **Inputs** (`inputs.py`, no result read): every count the Dec 26 run printed is matched: sack rate on file for 129 of 150 quarterbacks and none of
  the 2014 class; breakout seen for 377 of 414 receivers, 26 newly early and 1 newly late before the repair, 16 and 1 after; expected points for 378
  of 414 (out/inputs.txt).
- **Step 0:** with nothing added the fit equals `live_on_b2s.py`'s odds for every player (largest gap 0) and prints the tab's own error at all four.
- **The grader can say no and yes** (out/selftest.txt, before the scored run): 0 of 8 pass on scrambled results; a planted input passes at all four.
- **A missing input is handled:** a player with his input blanked gets different odds and nothing breaks.
- **The pooled-slope solver with no pull** gives the tab's own odds to 0.0003.
- **A second count** (`recheck.py`, filed with the plan; its own solver, folds, decay choice and pooled fit): every point agrees with `lab.py` to
  0.00005, every range end to 0.0004, the same class counts (out/recheck.txt).

## Where I'd look hardest for my own error
1. **The `epa` test-6 rule.** 47% on file is a hair under the plan's half, and that spared it a test it fails. I've reported it as failing. If the rule
   had been "40%", the table would say so itself.
2. **The copy of the Dec 26 input rules.** Counts match; a count can match while a few players differ. The checker should look at players, not totals.
3. **`pool` is one reading of one sentence.** Another definition could score differently. Its result is small either way.
4. **`epa`'s 2005-2010 line is on thin data.** College files start in 2004, so the 2005 and 2006 classes have no values and the college year can be
   counted too low for the rest. A worse result there may be partly the data. It matches the earlier record's sign.
5. **The luck check moves inputs within class and round band.** For `pvr` that moves a number made from the pick itself, which is a rough stand-in.
6. **Both labs share one frame and one grader.** `recheck.py` is separate code but reads the same inputs files.
7. **The tab's frame has no early-breakout flag for 93 of 195 receivers of 2005-2010** (its fit fills the middle value). It touches only the WR
   2005-2010 lines, here and in the first lab. Not changed here.
8. **49 looks now, on classes searched about 700 times before.** A near miss here is not a lead.

## What this means with the first lab
- 49 looks in the two labs. No input passes. Three averages passed the first lab, none strongly (`../p2_refine/README.md`).
- **Every January prospect idea has now been scored against the tab's model at least once, and none passes.** WR expected points is the nearest, and it
  already has its January test.
- Nothing comes off the January list or changes it.

## Files
- `PLAN.md`: the plan and pass rule, filed before the run. `inputs.py`: the college inputs (no result read). `lab.py`: the test. `recheck.py`: the
  second count.
- `out/inputs.txt`, `out/inputs_WR.csv`, `out/inputs_QB.csv`: the inputs and their counts. `out/lab.txt`, `out/lab.json`: every line and number.
  `out/lab_odds_<POS>.csv`: held-out odds at the head mark for every player of 2011-2023, the tab's and each idea's. `out/selftest.txt`,
  `out/recheck*.txt`: the checks.
