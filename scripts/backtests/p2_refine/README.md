# Can the Prospects 2.0 model be made more predictive? Results (Dec 28 2026)

Builder: Claude (Fable 5.2). Checker: Claude Opus 5.6. **Its review: the numbers are right; the write-up needed corrections, made below ("The checker's
review"). Its second pass confirmed five of seven and found three wrong sentences; its third pass confirmed those fixes and found one more wrong sentence
(which unscored January ideas were struck), now replaced with the checker's own wording, and a last check of that line confirmed it. The checker has confirmed every fix.**
Plan, pass rule and code were filed first (c8953b4); this is the one scored run (out/lab.txt). Nothing on the site changed.

**Stamp.** Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023 (13 classes, every class the tab trains on), each class held out; forward in
time from 2016; 2005-2010 (WR 195, RB 121, TE 92, QB 75) a check only. Target: B2S 14+ (TE 12+ at 1.5 a catch; QB best season of Years 1-3 at 20+), and
every mark the January exam uses. Snapshot: `main` at 0b3022b (Dec 27 2026). No 2024-2026 result was used ("read" until Dec 28; see the note added at the end of "The checker's review"). Every number below is a **full-sample point
difference** in log loss, new minus the tab's model (below 0 is better); brackets are ranges from 20,000 redraws of whole classes, 90% divided over the
position's looks.

**Dec 28, after the confirmation: the owner set 2011 as the floor (CLAUDE.md rule 5).** The 2005-2010 lines below, and test 6, no longer count for or
against anything; nor does the stand-in for test 7 that `ds`, `logit`, `ys_un` and `ys_cap` used, which was on 2005-2010 too. No verdict changes: the three passes still pass tests 1-5, which are all on 2011-2023 (test 7 was never run for the averages), and no other look failed on
test 6 alone. A pass here is now five tests, not six. This paragraph is new and waits for
the checker.

## The answer
1. **No single idea makes the Prospects 2.0 model better.** 25 ideas already on file (v3's inputs, the Dec 25 shortlist, the January list's that can be
   built from the repo) were each added to the tab's model. None passes. **The January ideas were not fresh:** all eight had been scored early on
   Dec 26 and none passed; seven were struck for 2027 and only WR EPA still runs (REGISTER.md, "closed for 2027 but for WR EPA"). Early declare,
   recruiting rank, shared backfield and QB career starts here are second looks at struck ideas, `ed` and `hs` in another form (each position's own
   weight), TE `ys_cap` likewise (the 22% cap was struck at 12+; here it runs at every mark), and `logit` and `ys_un` come from the "Wait for 2028"
   list. They failed again. **Combining the January ideas with the others didn't help either:** every combination that holds them fails (`all_in`,
   `committee` and `picked` at RB, TE and QB). None of the 15 "adds" ideas beats the luck check: the closest are TE `prog`
   (9% of shuffled lists did as well) and WR `seasons` (15%).
2. **Picking the best inputs makes it worse.** `picked` chooses inputs on the training classes and is then graded on the class it never saw: WR +0.0049,
   RB +0.0029, TE +0.0020 (all worse), QB -0.0068 with a range of -0.0356 to +0.0243. That is what "try them all and keep the winners" costs here.
3. **Averaging the tab's model with v3 helps a little at WR and RB, on the classes v3 was picked on.** Three of 41 looks pass, all three averages,
   none a new input (`committee` averages the tab's model with its one-input variants, built on v3's inputs and one shortlist input, not with v3). **The averages
   are forms made for this lab** (PLAN.md was wrong to say no new form: `half_v3`, `committee` and `picked` first appear in it; they were fixed
   before scoring, so the passes stand). **None of the three got a luck check:** the plan gave the averages none, so a pass here is six tests.

| | All marks | Range | Head mark | Classes | Forward | Without best 3 | 2005-2010 (all / head) | AUC | Hits in first K |
|---|---|---|---|---|---|---|---|---|---|
| RB `half_v3` | -0.0060 (-1.8%) | [-0.0109, -0.0007] | -0.0134 (-4.9%) | 10 of 13 | -0.0087 | -0.0042 | -0.0093 / -0.0157 | .863 to .872 | 19 to 19 of 36 |
| WR `half_v3` | -0.0044 (-1.5%) | [-0.0073, -0.0017] | -0.0036 (-1.4%) | 10 of 13 | -0.0046 | -0.0036 | -0.0017 / -0.0006 | .822 to .834 | 15 to 15 of 39 |
| WR `committee` | -0.0020 (-0.7%) | [-0.0036, -0.0001] | -0.0036 (-1.4%) | 12 of 13 | -0.0016 | -0.0015 | -0.0007 / +0.0009 | .822 to .828 | 15 to 15 of 39 |

   `half_v3` = the tab's odds and v3's odds, averaged in log-odds. `committee` = the tab's odds and its three one-input variants, averaged.
4. **It sets odds a little closer. It puts no more hits in the first K names** (15 of 39 at WR, 19 of 36 at RB, before and after). The order
   improves slightly by AUC (WR .822 to .834 and .828, RB .863 to .872).
5. **TE and QB: nothing.** The tab's model stays as it is.

## What the three passes are worth
All three pass the rule as filed. None is strong. In order of how well they hold up (out/after_review.txt, written after the run and the review):

| | Top of range as filed | Top of range over all 41 looks | 2005-2010, all marks / head | Same, without its best three | 2005-2010 classes lower |
|---|---|---|---|---|---|
| WR `half_v3` | -0.0016 | -0.0011 | -0.0017 / -0.0006 | -0.0001 / +0.0040 | 3 of 6 |
| RB `half_v3` | -0.0004 to -0.0008 | **+0.0004** (checker, 200,000 redraws: +0.0002) | -0.0093 / -0.0157 | -0.0033 / -0.0030 | 4 of 6 |
| WR `committee` | -0.0001 | **+0.0003** | -0.0007 / +0.0009 | +0.0002 / +0.0023 | 3 of 6 |

RB's filed top end is -0.0007 in `lab.py`, -0.0004 in the second count, and -0.0005 to -0.0008 over 100 other seeds. WR `committee` on 2005-2010 is
-0.0007 in `lab.py` and -0.0006 in the second count (a rounding edge).

- **WR `half_v3` is the sturdiest on 2011-2023:** its range stays below 0 even when divided over all 41 looks. 2005-2010 is its weak spot: no
  better without three players (Braylon Edwards, Brandon Marshall and Greg Jennings at 14+), lower in 3 of 6 classes, and v3's WR form was changed
  after its first version failed on those classes. Moves a receiver 1.2 points on average; 46 of 414 change tier.
- **RB `half_v3` is thin on 2011-2023 and rests on a few busts on 2005-2010.** Its range clears 0 only when divided over RB's 12 looks, not over the
  lab's 41. On 2005-2010 about four fifths of its lead at 14+ is three players (Cadillac Williams, Cedric Benson, Jonathan Stewart: -0.0157 over
  121 backs to -0.0030 over the other 118), the same three v3's own README names; over all marks it is about two thirds (-0.0093 to -0.0033, with
  LeSean McCoy in Stewart's place); v3 alone is no better without them (checker: +0.0001 all marks, +0.0034 at 14+). v3's README says its RB gain is
  "a better-calibrated draft score" with the college inputs unproven. Its RB form was fixed before its one look at 2005-2010, and after about 80 RB
  looks on 2011-2023 (the checker's count; v3's README counts about 90 RB looks in all). It moves a back's odds by 1.9 points on average (largest +16.7 and -9.9); 47 of 283 change tier (14 up, 33 down); Round 1 backs
  average 64% in place of 66% (61% hit).
- **WR `committee` is marginal:** the top of its range is -0.0001 (over 100 other seeds, -0.0002 to -0.0001, never above 0), above 0 over 41 looks,
  and on 2005-2010 it is the weakest of the three: its head mark is slightly worse (+0.0009; test 6 looks at all marks) and it is no better over
  all marks without its best three (+0.0002).
- **All three lean on v3 or on v3's inputs, and v3 was picked on these same classes** (about 360 looks at WR, 90 at RB). An average carries half of
  that. Of `half_v3`'s gain, half to two thirds is v3's own lead cut in two (v3 alone: WR -0.0056, RB -0.0061) and the rest comes from averaging two
  models that miss in different places. So these are upper bounds.
- **The nearest thing on file didn't pass:** the unified model averaged with the live ones (M, Dec 21) scored -0.0008 [-0.0045, +0.0030].
- By the plan a pass buys **one fair test**, not a change to the tab: lock the form's odds for 2024-2026 and grade it in January beside the entries already
  locked. That needs the owner's say and its own amendment. Nothing was locked here. **That test is weak:** v3's own simulation says a v3 that is
  truly better clears its margin about 1 time in 3, at RB and at WR (prospects_v3/simulate_exam.txt, 56 backs and 102 receivers). My first guess, that an
  average does no better, was wrong. The checker simulated it with v3's own method (locked odds only, no result; the locked "current" model standing
  in for the tab's; 12,000 draws; I reran its script and got the same): **if v3 is the true model, the average clears its own margin about half the
  time** (RB 48-49%, WR 50-52%: about three quarters of v3's lead with half the noise); **if the average itself is the true model, about 1 time in
  5** (RB 19-20%, WR 20%). Weak either way.

## The ideas that didn't pass (out/lab.txt has every line)
- **WR:** `prod` -0.0006, `seasons` -0.0014, `tm2` -0.0009, `ds` -0.0008: all ranges through 0. `v3` alone -0.0056 [-0.0116, +0.0005]: fails test 1 only.
- **RB:** `wyd` -0.0018 and `td` -0.0013 (luck 18% and 26%); `mates` +0.0014 and `ed` +0.0014 (worse, 4 of 13 classes); `hs` -0.0001; `ds` -0.0011;
  `logit` -0.0022 but worse on 2005-2010 (+0.0021 / +0.0120); `v3` alone -0.0061 [-0.0161, +0.0048]: fails test 1 only.
- **TE:** `ryd` -0.0006, `prog` -0.0021 (luck 9%), `ed` +0.0021, `hs` +0.0014, `ds` +0.0019. Yard share uncapped looks good at 12+ (-0.0182) and is
  worse there on 2005-2010 (+0.0279); capped at every mark the same (+0.0255). `v3` -0.0005. `all_in` beats the luck check (4%) and fails three others (tests 1, 5 and 6).
- **QB:** `cmp_starts` is -0.0359 at 20+ (-10.9%) and -0.0058 over all marks with a range of -0.0343 to +0.0262; worse without its best three (+0.0027)
  and on 2005-2010 (+0.0085); 31% of shuffled lists did as well. It lives at one mark and in three players, as the Dec 25 audit found. `starts` +0.0019,
  `hs` +0.0005, `v3` -0.0015.
- **January ideas not scored here** (PLAN.md says why): WR EPA frozen form, QB sack rate, WR breakout from games played, pick against rank, no-forty
  removal, the pooled pick slope. QB sack rate, WR breakout, pick against rank and the QB pick slope were struck on Dec 26; RB no-forty removal and
  TE's pick slope wait for 2028. **WR EPA still runs in January as frozen.**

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
  in it): every point within 0.00003, range ends within 0.0003, the same class counts and the same test results. Test 7 is a fixed "Y" for the
  averages in both files (the plan gives them no luck check), so that is six real tests.
- **The self-test's plan hash (56ffc7d1) isn't the filed one (eb340b7a):** the self-test ran before PLAN.md's trial-run note was written and the file
  committed. The planted input passes by the "adds" route; nothing planted goes through the averages' route.

## The checker's review (Claude Opus 5.6, Dec 28; its scripts were left outside the repo)
**Its verdict: right with corrections.** I tested each point before changing anything (CLAUDE.md rule 8). All of them hold.
- **Confirmed by the checker:** a rerun gives `lab.json` and the four odds files back identical. Its own count (its own solver, inputs, v3 and folds)
  matches the tab's error at all four positions, the three passes, nine single ideas, `v3` at WR and RB and `picked` at WR and RB, each within about
  0.0001. It rebuilt the tab's inputs from the raw files: no cell differs. No leakage found. No 2024-2026 result is used. The code matches the pass
  rule. PLAN.md, lab.py and recheck.py are byte-identical in the plan commit and the results commit.
- **Corrected here on its findings:** (1) the averages are new forms, not filed ones; (2) the January ideas were already struck; (3) RB `half_v3` was
  oversold, and WR `half_v3` is the sturdier of the two on 2011-2023; (4) the pass rule divides over the position's 9 or 12 looks, not the lab's 41;
  (5) the three passes had no luck check; (6) TE `all_in` fails three other tests, "a different seed" was one seed, "better names" was one count;
  (7) the January test a pass buys is weak. My own check of 3, 4 and 6: `after_review.py`, out/after_review.txt.
- **The checker's own extra counts, not rerun by me:** `committee` with its inputs shuffled 300 times: 1.3% did as well as -0.0020, so it would have
  passed a luck check. With the tab's odds taken as the truth and results drawn from them about 200 times, tests 1-6 passed 0 of 201 times for WR
  `half_v3`, 1 of 201 for RB `half_v3`, 3 of 200 for WR `committee`: averaging alone rarely makes a pass. That doesn't cover the search behind v3.
- **Second pass (another Opus 5.6 checker, on the corrections):** five of seven confirmed. Three sentences of mine were wrong and are fixed above:
  "two thirds" of RB's 2005-2010 lead at 14+ (it is about four fifths; two thirds is the all-marks figure); WR `half_v3` "the weakest on 2005-2010"
  (`committee` is); and the guess that an average does no better in January (its simulation above). It also asked for `ys_cap` among the second
  looks, a plain line on combining the January ideas, and the run note in `after_review.py`. Its rerun of `after_review.py` gave the printout back
  exactly.
- **Third pass (Opus 5.6, on the second round):** all eight points confirmed. Its own simulation of the January test agrees (the average clears its
  margin 49% at RB and 50-51% at WR if v3 is the true model, 19-20% and 18-21% if the average is). One sentence was wrong and had been since the
  first corrections: "All but WR EPA were already struck on Dec 26". RB no-forty removal and TE's pick slope weren't struck; they wait for 2028.
  Fixed in its wording. It saw no need for another full pass.
- **What the checker didn't cover with its own code:** TE and QB v3, their averages and `picked`; `cmp_starts`, `prog`, `mates`, `ed`, `ds`, `logit`,
  `ys_*`. For those there is my rerun and `recheck.py`. It also read pre-2005 classes in a first pass at the older-class check, by mistake, and used
  none of it.

- **Added Dec 28, from the second lab's review (`../p2_more`):** "No 2024-2026 result was read" should say **used**. Main's frame carries the live
  any-year hit columns (`up`, `safe`) filled for 2024 players (WR 35 rows, RB 19, TE 12). They come in with the frame and no fit or score touches
  them; this lab's stop check reads only the `best_*` columns, which are blank (`../p2_more/out/after_review.txt`, counts only).

## Where I'd look hardest for my own error
1. **The search, before this lab and in it.** The pass rule divides over the position's looks (9 at WR, 12 at RB), not the lab's 41, and it can't
   count the 700 that came before, of which v3 is the product. Over all 41, only WR `half_v3`'s range stays below 0. The honest reading of a pass is
   "worth a fair test", which is what the plan says it buys.
2. **Test 1 is close for two of the three.** WR `committee` clears 0 by 0.0001 and RB `half_v3` by 0.0004 to 0.0008. Over 100 other seeds neither
   flips (out/after_review.txt), but a range that near 0 is a thin pass, and a t range on the 13 class averages puts RB's top end above 0.
3. **2005-2010 isn't an unseen set** for anything here except v3's RB form, and there three busts carry most of the lead. The older classes also use the lab's own estimates for some inputs
   (reception share, yard share, rushing share), not the site's.
4. **No 2005-2010 values for three inputs** (RB `mates`, RB `ed`, TE `ed`): test 6 wasn't run for them alone. None came close on the other tests.
   It does run for RB and TE `all_in` and `committee`, with those inputs filled at the middle value.
5. **WR EPA wasn't tested,** and it is the January list's strongest idea on record. "No January idea helps" covers the ones that could be built here.
6. **The shuffle keeps class and round band** but still loosens the tie between an input and the exact pick, so it is a little kind to inputs that
   follow the pick closely.
7. **The `picked` result depends on the stop rule** (add while the inner error falls at all). A stricter rule would pick fewer inputs and land nearer 0;
   it can't turn into a gain the single ideas don't have.
8. **A 2027 prospect isn't a drafted player.** v3 needs its own inputs built for the board (prospects_v3's files were last built Dec 23), so an average
   on the tab would need that build kept current.

## Files
- `PLAN.md`: the plan and pass rule, filed before the run. `lab.py`: the test. `recheck.py`, `recheck_passes.py`: the second counts.
  `after_review.py`: the three passes described further, after the review.
- `out/lab.txt`, `out/lab.json`: every line and number. `out/lab_odds_<POS>.csv`: held-out odds at the head mark for every player of 2011-2023, the
  tab's and each idea's. `out/selftest.txt`, `out/recheck*.txt`: the checks.
