# The six January ideas the first lab left out: results (Dec 28 2026)

Builder: Claude (Fable 5.2). Checker: Claude Opus 5.6. **Its review: every number and "none passes" hold; the write-up needed eight corrections, made
below ("The checker's review"). Its second pass confirmed most and found four more things to fix, made below; its third pass confirmed those four and found two more
wording slips, fixed. The checker has confirmed every fix (fourth pass, on commit ea6d683)** (AGENTS.md: a task isn't done until the checker has confirmed the fixes).
Plan, pass rule, inputs and code were filed first (024b480); this is the one scored run (out/lab.txt). Nothing on the site changed. Nothing was locked.

**Stamp.** Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023 (13 classes, every class the tab trains on), each class held out; forward
in time from 2016; 2005-2010 (WR 195, RB 121, TE 92, QB 75) a check only. Target: B2S at every mark the January exam uses (head marks: WR and RB 14+,
TE 12+ at 1.5 a catch, QB best season of Years 1-3 at 20+). Snapshot: `main` at 0b3022b (Dec 27 2026); college files fetched Dec 28. No 2024-2026 result
was used (main's frame carries some for 2024; see Checks). Every number below is a **full-sample point difference** in log loss, new minus the tab's
model (below 0 is better); brackets are ranges from
20,000 redraws of whole classes, 90% divided over the position's looks in both labs (WR 12, RB 14, TE 13, QB 10).

**Dec 28, after the confirmation: the owner set 2011 as the floor (CLAUDE.md rule 5).** The 2005-2010 lines below, and test 6, no longer count for or
against anything. The stand-in for test 7 (`pool`, `no_nf`, `rounds`) used 2005-2010 too and goes with them. No verdict changes: every look
fails a test on 2011-2023. WR expected points reads as failing test 1 only (its range runs through 0 on
2011-2023), not "two in substance". This paragraph is new and waits for the checker.

## The answer
**None of the eight looks passes. The Prospects 2.0 model stays as it is.**

| Pos | Idea | All marks | Range | Head mark | Classes | Forward | Without best 3 | 2005-2010 (all / head) | Luck | Tests failed |
|---|---|---|---|---|---|---|---|---|---|---|
| WR | `epa`, expected points (frozen form) | -0.0037 (-1.2%) | [-0.0092, +0.0015] | -0.0037 | 8 of 13 | -0.0023 | -0.0009 | +0.0090 / -0.0001 | 1.3% | 1 (and see below) |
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
  beats the luck check (1.3%). Its range runs through 0, so it fails test 1. **It is also worse on 2005-2010: +0.0090 over all marks, +0.0119 without
  its best three.** Test 6 wasn't applied, by the plan's rule, because the input is on file for 47% of those receivers (under half). Had it been
  applied it fails that too. So read it as failing one test by the rule and two in substance, with this caution on the second:
  - **The 2005-2010 line is weaker evidence than it looks.** Each of the six classes is worse, but the 2005 and 2006 classes have no receiver with the
    input, so only four classes test it. And about half the damage falls on receivers with no input at all: +0.0086 for the 92 who have it, +0.0093
    for the 103 who don't (out/after_review.txt).
  - **The earlier record, said properly** (both are ranked probability scores against the live model, a different measure from this lab's log loss):
    Dec 21-22, decay fixed at 0.7, -0.0022 on 2011-2023 and +0.0030 on 2005-2010; Dec 26, decay picked inside the folds, -0.0013 on 2011-2023.
    PLAN.md and my first draft ran those two together.
  - Each held-out fold picked one of the two steepest decays on offer (0.7 in 7 folds, 0.6 in 6; 0.6 is the end of the list). Forward in time the
    first two folds picked 0.9 and 0.8.
  - Without its three biggest helpers (Stefon Diggs, T.Y. Hilton, Amon-Ra St. Brown) the gain is -0.0009.
  - Hits in the first 39 names: 16, against the tab's 15. AUC .825 against .822.
  - **It isn't quite the frozen input.** This lab finds a percentile for 91% of the receivers; the freeze found 87% (JANUARY_SPEC.md).
  - **For whoever runs January:** four receivers are missed by name here and on Dec 26, though the percentile file has them under another spelling:
    Will Fuller (William Fuller V), Marquise Brown (Hollywood Brown), Josh Palmer (Joshua Palmer), D'Wayne Eskridge (Dee Eskridge).
  - **This isn't January's test.** A different base model, and the decay picked on a different measure. January still runs the frozen form as filed.
    Nothing here is January evidence, and nothing here changes that test.
- **WR breakout from games played: worse.** It changes the flag for 16 of 414 receivers (all newly "early"), and the model is worse for it, in 10 of 13
  classes. 99% of shuffled lists did as well. The plan said test 6 wouldn't run for it (no 2005-2010 receiver's flag changes); the code ran it,
  because a model refit on changed flags moves the older classes' odds a little (+0.0001). It fails every other test, so nothing turns on this.
- **WR pick against rank: worse,** as on Dec 26.
- **QB sack rate: no help. It costs about what a random input costs.** The whole range is above 0 (+0.0083), but the middle shuffled list cost +0.0058
  and 79% of shuffles did at least as well as the real one: most of the loss is the price of two more columns on 150 quarterbacks. Dec 26 found the
  same (random columns did as badly 41% of the time). Its record also has a Dec 14 look that PLAN.md left out: +0.0006 at 20+, fail
  (qb_lab/qb_lab_out.txt).
- **Pooled pick slope: the form I built doesn't test the filed idea, and what it does measure is small.** The filed idea is to pull each position's
  pick slope toward the four-position average. My form centres the penalty on an average of slopes that are themselves already shrunk toward 0, so
  moving the centre mostly **loosens** the penalty on the pick. At QB the slope it lands on is further from the average than the tab's own slope
  at 9 of 9 marks (at 20+: no penalty -1.50, the tab's -1.23, the average -1.03, `pool` -1.39); at TE at 5 of 8, and only TE 14+, 16+ and 18+ (6, 2
  and 1 hits) really move toward it. So QB -0.0035 and TE -0.0013 are right as numbers, and they mostly say "a slightly weaker penalty on the pick
  does no measurable harm". Neither range is near clearing 0, QB is worse on 2005-2010, and TE's 2005-2010 line needs three players. **The pooled
  pick slope as filed has still not had a clear test.** The checker found this; the solver itself is right.
- **RB no-forty flag: nothing here says remove it, and nothing here proves it.**
  - Taking it out costs +0.0064 (worse in 9 of 13 classes, forward in time and on 2005-2010). Round bands in its place cost +0.0041 over all marks,
    though they are better at 14+ (-0.0059) and on 2005-2010 (-0.0026 all marks, -0.0270 at 14+).
  - **The flag was chosen on these same classes.** PLAN.md was wrong to say it was never scored: `scripts/backtests/rb_no_forty.py` (Dec 9, NUMBERS.md
    N54) compared the RB model with and without it, each class held out, and that test is why it shipped. So "better with it" here is partly the
    same evidence seen twice.
  - **All of the cost sits on the 52 flagged backs,** none of whom reached 14+: +0.0377 on them, -0.0007 on the other 231.
  - **Six of those 52 carry the flag by a known data fault:** fullbacks whose Combine rows were dropped though they ran a forty
    (p04_years13/PLAN.md). A seventh fullback lost his row too, but he didn't run, so his flag is right. The fix is coded on this branch; the data is
    rebuilt in January, not before. With the six left out of the average the cost is +0.0044 over 277 backs (+0.0041 over 276 with all seven out).
  - **The rule as filed isn't in force yet.** The January list files this idea as "runs only if the within-round shuffle check fails", and then
    "removal is kept if the incumbent isn't better" (jan_ideas_lab/PLAN.md). That shuffle check hasn't been run, here or anywhere, so the rule
    decides nothing yet. If it did apply, the flag's lead isn't proven (the range is [-0.0023, +0.0150], through 0), so it could favour the removal.
    By this lab's rule (new must beat the tab's) the removal fails. Which reading counts is the owner's and January's call.
  - **The flag has already seen part of January's exam.** The Dec 9 test's forward-in-time view ran over the 2015-2024 classes (NOTES.md, the Dec 9
    entry). This lab read none of that; I note only the window.

## Checks
- **Inputs** (`inputs.py`, no result read): every count the Dec 26 run printed is matched: sack rate on file for 129 of 150 quarterbacks and none of
  the 2014 class; breakout seen for 377 of 414 receivers, 26 newly early and 1 newly late before the repair, 16 and 1 after; expected points for 378
  of 414 (out/inputs.txt).
- **Step 0:** with nothing added the fit equals `live_on_b2s.py`'s odds for every player (largest gap 0) and prints the tab's own error at all four.
- **The grader can say no and yes** (out/selftest.txt, before the scored run): 0 of 8 pass on scrambled results; a planted input passes at all four.
  The planted input goes through the "add an input" route only; nothing planted goes through the stand-in route `pool`, `no_nf` and `rounds` use.
  PLAN.md says both self-test printouts carry its hash; only out/selftest.txt prints one.
- **A missing input is handled:** a player with his input blanked gets different odds and nothing breaks.
- **The pooled-slope solver with no pull** gives the tab's own odds to 0.0003.
- **A second count** (`recheck.py`, filed with the plan; its own solver, folds, decay choice and pooled fit): every point agrees with `lab.py` to
  0.00005, every range end to 0.0004, the same class counts (out/recheck.txt).

- **2024-2026:** no result of those classes is used in any fit or score. But "the files hold none", as the first lab put it, isn't true: main's
  frame has the live any-year hit columns (`up`, `safe`) filled for 2024 players (WR 35 rows, RB 19, TE 12). They come in with the frame and are
  never used; `inputs.py` drops them; the stop check reads only the `best_*` columns, which are blank (out/after_review.txt, counts only).

## The checker's review (Claude Opus 5.6, Dec 28; its scripts were left outside the repo)
**Its verdict: right with corrections.** I tested each point before changing anything (CLAUDE.md rule 8); all eight hold, except the count of fullbacks in (3), which the second pass put right; `after_review.py`
(out/after_review.txt, written after the run and the review, no new form) reproduces its numbers for 1, 3 and 6.
- **Confirmed by the checker:** on its own fresh download, `lab.json`, the four odds files, the inputs files and `recheck.txt` came back
  byte-identical. Its own fit, folds, loss and 200,000 redraws match seven of the eight in full (points within about 0.0001, range ends within
  0.0002) and `rounds` on three points. It ran the Dec 26 scripts' own input lines and compared player by player for 2011-2023: sack rate 0 of 150
  differ, breakout age 0 of 414, the EPA percentile 0 of 414 (the breakout flag differs for one receiver, by my stated fallback; the college year for
  one, from starting in 2004). No leakage. No 2024-2026 result used. The plan, code and inputs are identical in the plan commit and the results commit.
- **Corrected here on its findings:** (1) `pool` loosens the pick penalty more than it pools; (2) the RB flag was scored before, on these classes;
  (3) fullbacks carry the flag by a data fault (six, not the seven the first pass and I both said); (4) the filed RB rule's reading; (5) the EPA record ran two runs together; (6) "6 of 6 classes"
  for EPA on 2005-2010 overstated it; (7) "clearly worse" oversold sack rate, and a Dec 14 look was left out; (8) "every January idea has been
  scored" was too strong.
- **Its second pass (a fresh Opus 5.6, on commits e2d0acc and da0b536):** it reran `after_review.py` in its own clone (byte-identical), checked
  every row of the table against out/lab.txt, and confirmed points 1, 2, 5, 6 and 7 and the notes. It found four things still wrong, each of which
  I checked against the repo before changing anything; all four hold and are fixed above: **six** fullbacks are flagged wrongly, not seven (an
  error the first pass made and I copied; +0.0044 over 277 backs); the filed RB rule has a condition I left out, so it isn't in force; "three not
  in the form filed" was an undercount; and SWARM_BOARD said both labs' "read" now says "used" when only a note had been added.
- **Its third pass (a fresh Opus 5.6, on commit cebf822):** all four fixes confirmed, `after_review.py` rerun byte-identical. Two wording slips
  left, both checked and fixed: REGISTER's first-lab result line still said "read", and a pointer in `../p2_refine/README.md` named the wrong
  section. Older board entries, `out/lab.txt` and PLAN.md still say "read"; they are filed records and stay as they were.
- **Its fourth pass (a fresh Opus 5.6, on commit ea6d683): "CONFIRMED: every fix is made and right."** Both slips fixed, no new wrong sentence, the
  plan, code and result files unchanged since the results commit. It reran nothing and relied on the earlier passes for the numbers.
- **What the checker didn't cover:** the luck check in separate code (it reran mine); the 2005-2010 inputs player by player; the tab's own input
  table (taken from main's `frame()`); the frozen form's original season file, which isn't in the repo.

## Where I'd look hardest for my own error
1. **The `epa` test-6 rule.** 47% on file is a hair under the plan's half, and that spared it a test it fails. I've reported it as failing. If the rule
   had been "40%", the table would say so itself.
2. **The copy of the Dec 26 input rules.** Counts match; a count can match while a few players differ. The checker should look at players, not totals.
3. **`pool` was a poor reading of one sentence.** It mostly loosens a penalty. A form that pools the unshrunk slopes would be the filed idea; it
   wasn't scored, and scoring it now would be one more look chosen after seeing this one.
4. **`epa`'s 2005-2010 line is on thin data.** College files start in 2004, so the 2005 and 2006 classes have no values and the college year can be
   counted too low for the rest. A worse result there may be partly the data. It matches the earlier record's sign.
5. **The luck check moves inputs within class and round band.** For `pvr` that moves a number made from the pick itself, which is a rough stand-in.
6. **Both labs share one frame and one grader.** `recheck.py` is separate code but reads the same inputs files.
7. **The tab's frame has no early-breakout flag for 93 of 195 receivers of 2005-2010** (its fit fills the middle value). It touches only the WR
   2005-2010 lines, here and in the first lab. Not changed here.
8. **49 looks now, on classes searched about 700 times before.** A near miss here is not a lead.

## What this means with the first lab
- 49 looks in the two labs. No input passes. Three averages passed the first lab, none strongly (`../p2_refine/README.md`).
- **Every January prospect idea has now been scored against the tab's model in some form, and none passes.** Few were scored exactly as filed:
  - Early declare and recruiting rating were filed pooled across positions. The first lab scored them with each position's own weight (recruiting
    not at WR).
  - The pooled pick slope hasn't had a clear test (above).
  - `epa` isn't quite the frozen input, and its decay was picked on a different measure.
  - `pvr`, `no_nf` and `rounds` were scored without their filed triggers (PLAN.md).
  - `bo_gp` keeps the tab's own flag where no age can be worked out, which the Dec 26 run didn't.
  WR expected points is the nearest, and it already has its January test.
- Nothing comes off the January list or changes it.

## Files
- `PLAN.md`: the plan and pass rule, filed before the run. `inputs.py`: the college inputs (no result read). `lab.py`: the test. `recheck.py`: the
  second count. `after_review.py`: the eight looks described further, after the review.
- `out/inputs.txt`, `out/inputs_WR.csv`, `out/inputs_QB.csv`: the inputs and their counts. `out/lab.txt`, `out/lab.json`: every line and number.
  `out/lab_odds_<POS>.csv`: held-out odds at the head mark for every player of 2011-2023, the tab's and each idea's. `out/selftest.txt`,
  `out/recheck*.txt`: the checks.
