# The six January ideas the first lab didn't score (filed Dec 28 2026 with its code, before any of them is scored here)

**Owner, Dec 28, after the first lab's report:** "Now test the things that you said haven't been tested. Have model:claudeAgent/claude-opus-5-6 check
your work again."

The first lab (`../p2_refine`) left six January ideas out: three needed college files that aren't in the repo, two were conditional, one had been struck.
This lab scores them against the same model, the Prospects 2.0 tab's (the live forms trained on B2S, `main` at 0b3022b), the same way.

**Window.** Classes 2011-2023 (13 classes: every class the tab trains on) train and are graded, each held out. Forward in time from 2016. 2005-2010 are a
check. **No 2024, 2025 or 2026 result is read:** those classes are the January exam.

## What these ideas already have on record
None is fresh. Against the live models (not the tab's), on the same classes:
- **QB sack rate:** scored Dec 26, +0.0062 [+0.0043, +0.0082], better in 0 of 13 classes. Struck for 2027.
- **WR breakout from games played:** scored Dec 26, +0.0018 [-0.0023, +0.0053] after a repair. Struck.
- **WR pick against rank:** scored Dec 26, +0.0051 [+0.0012, +0.0104], 4 of 13. Struck.
- **Pooled pick slope:** never scored in its own form. Partly seen in the one-model fit (Dec 21, didn't pass). QB's was struck Dec 26 as below what the QB
  frame can see; TE's waits for 2028.
- **RB no-forty removal:** never scored. Conditional on a shuffle test that hasn't been run as filed. Waits for 2028.
- **WR expected points (EPA), the frozen form:** -0.0013 [-0.0025, -0.0000] ranked probability score on Dec 26, not a pass; +0.0030 on 2005-2010.
  **It still runs in January as frozen. Nothing here changes that test, its form or its locked odds.** A score here is one more look at the same
  classes; it can't be January evidence.

So six more looks on classes already searched about 740 times. **Expect none to pass.** The owner asked for them; they are scored once, in one form each.

## The ideas, one form each

| Pos | Name | Form | How it differs from what was filed |
|---|---|---|---|
| WR | `epa` | adds the frozen input and its missing flag: the all-FBS percentile of EPA per target in his peak season (best yard share, 6+ games, 30+ targets; `prospect_ideas_lab/out/epa_input_fbs.csv.gz`) times d^(college year - 1). d is picked from 0.8, 1.0, 0.9, 0.7, 0.6 inside each fold, on the training classes alone | The base is the tab's model, so the measure the decay is picked on is this lab's (log loss over every mark), not the spec's RPS on six rungs |
| WR | `bo_gp` | the tab's early-breakout flag replaced by one from games played: his yards / his team's in the games he played, 20% and 6 games, by age 20.0, with the Dec 26 repair (a game with a target and no catch counts as played) | Where no age can be worked out the tab's own flag stays (the Dec 26 run set it to "not early"). Classes 2005-2010 keep the tab's flag: no birth dates on file |
| WR | `pvr` | adds log pick minus the usual log pick at his class rank: a straight line of log pick on log rank, fit on the training classes | As the Dec 26 run read it. Scored without its trigger (the class-total check), on the owner's request |
| QB | `sack` | adds sacks / (attempts + sacks) in his last 6+ game season as a share of that season's FBS passers (200+ attempts; 50+ for a passer under that), and a flag where there is none | As Dec 26. Seasons 2004-2022 here, so 2007-2010 classes have values too |
| RB | `no_nf` | the tab's RB model without the Day 3 no-forty flag | Filed as "`nf_d3` vs round dummies", one line. Two readings, both scored. Scored without its trigger |
| RB | `rounds` | the flag replaced by round bands (Rounds 2-3, Day 3) | The other reading |
| TE, QB | `pool` | the tab's fit with the penalty on the log-pick slope pulling toward the four positions' average slope, not toward 0. Each position's slope comes from its own inputs at the mark the same number of steps from its head mark, each on its own scale. WR's uses log pick in place of rank; RB's is a logistic on the tab's three inputs. The pull is each model's own penalty (C 0.3): no new number | **The definition is mine.** The filed text is one sentence ("each position's log-pick slope shrunk toward the four-position average") |

Looks here: WR 3, RB 2, TE 1, QB 2 (8). Entered in `scripts/backtests/REGISTER.md` in this commit. Scored in 2026, at the owner's request, so outside 2027's
eight. **Nothing comes off the January list or changes it.**

- **If two or more pass at a position,** their joint form is scored once more, as one more look, and this plan is amended first.
- **If one passes,** it is also scored once averaged with v3 the way the first lab's `half_v3` was (the tab's model with the idea in it, and v3, in
  log-odds), as one more look, and this plan is amended first. That answers "does it combine with anything".

## The inputs (inputs.py; reads no result)
College box scores, usage and play-by-play, seasons 2004-2022, from the public sportsdataverse files the Dec 26 run used. The matching and the rules are
that run's, written again because its scripts score results as they go. The check that the copy is right is its own printed counts, and all match
(out/inputs.txt): sack rate on file for 129 of 150 quarterbacks, none of the 2014 class (2013's play-by-play has 29 sacks marked); breakout seen for
377 of 414 receivers, 26 newly early and 1 newly late before the repair, 16 and 1 after; expected points for 378 of 414.

## The pass rule
The first lab's, unchanged (`../p2_refine/PLAN.md`, tests 1 to 7): the 90% range of the all-marks difference below 0; no worse at the head mark; better in
8 of 13 classes; no worse forward in time; no worse without its best three players; no worse on 2005-2010; and the luck check.
- **The range is divided over every look at the position in both labs:** WR 9 + 3 = 12, RB 12 + 2 = 14, TE 12 + 1 = 13, QB 8 + 2 = 10. The top of the
  range over all 49 looks is printed beside it (the first lab's checker asked for it).
- **Test 6** isn't run where under half of 2005-2010 has the input (`bo_gp`: none; `epa` and `sack`: printed). 2005-2010 without its best three and the
  count of those six classes that are lower are printed for every idea, since the first review found a 2005-2010 line carried by three players.
- **Test 7, the luck check:** `epa`, `bo_gp`, `pvr` and `sack` are built from an input that can be moved between players. The position's new inputs are
  moved together between players of the same class and round band, 300 times; every such idea is graded again on each (`epa` picking its decay again
  inside the folds), and the best gain is kept. An idea must beat 95% of those. `no_nf`, `rounds` and `pool` have nothing to move: the first lab's
  stand-in applies, lower on 2005-2010 on **both** measures.
- **RB's two are removals.** The rule above asks whether taking the flag out makes the model better. The filed rule was the other way round ("removal is
  kept if the incumbent isn't better"); the printout gives the range, so both readings can be seen. Only the rule above gives a verdict.

**What a pass buys:** what it bought in the first lab. One fair test (odds locked for 2024-2026, on the owner's say, with its own amendment), not a
change to the tab. For `epa` it buys nothing new: January already runs it.

## Hand-set numbers (all on file before today, none chosen here)
| Number | Where it comes from |
|---|---|
| Everything in the pass rule | `../p2_refine/PLAN.md` |
| Decay choices 1.0, 0.9, 0.8, 0.7, 0.6; 0.8 unless another is strictly better | JANUARY_SPEC.md step 1 |
| 6 games, 30 targets (EPA peak season); n0 = 195 (inside the percentile file) | JANUARY_SPEC.md; `freeze_epa_form.py`; `build_epa_input.py` |
| 20% of team yards, 6 games, age 20.0 (breakout) | the live rule (`wr_model.py`), as jan_ideas_lab filed it |
| 200+ and 50+ attempts; a season counts with 2,000+ sacks marked | the Dec 26 run (`phase2_qb_sacks.py`; 2,000 is `qb_model.py`'s) |
| Round bands 1 / 2-3 / Day 3 for `rounds` | the first lab's bands. No source for bands over single rounds beyond that; RB has 36 hits |
| The pull in `pool` | each model's own C (0.2 WR, 0.3 others); nothing added |
| College seasons 2004-2022 | the first on file to the last before the 2023 draft |

## Trial runs
Before this commit, and nothing else:
- **`inputs.py`** (reads no result; out/inputs.txt). Its counts match the Dec 26 run's, all of them.
- **`lab.py --selftest`**, on results scrambled within each class (out/selftest.txt). It stopped three times on its own mistakes before it finished
  (this file not yet written; a blank flag compared as a number; a comment that cut a line of code short), each before anything was graded. The run
  that finished: step 0 prints the tab's own error at all four positions (0.2519, 0.2744, 0.2132, 0.3296, largest gap to its odds 0); **0 of the 8 ideas
  pass on scrambled results; the planted input passes at all four.** The pooled-slope solver with no pull gives the tab's own odds to 0.0002. A
  blanked input moves its player's odds and breaks nothing.
- **`recheck.py --selftest`** (out/recheck_selftest.txt): agrees with `lab.py` to 0.00007 on every point. Its first run stopped on one class count: the
  pooled slope moves odds so little that two solvers disagreed on the sign of one class's difference. The count is now allowed to differ by the number
  of classes within 0.00005 of zero; no other tolerance changed.
- Both self-tests were run once more after this note was written, so their printouts carry this file's hash.
- **Seen along the way, not a result:** the tab's frame has no early-breakout flag for 93 of the 195 receivers of 2005-2010; its fit fills the middle
  value. That is `main`'s frame as it stands and it only touches the 2005-2010 check lines, here and in the first lab. Nothing is changed for it.

**No idea has been scored on real results.**

## Where I'd look hardest for my own error
- **The copy of the Dec 26 rules.** Its counts match, but a count can match while a few players differ.
- **`pool` is my definition.** A different reading of one sentence could score differently. It is one form, fixed here.
- **`epa` isn't January's test.** Different base model, different measure for the decay. Don't read it as a preview of January.
- **Thin older classes.** The college files start in 2004, so 2005-2010 values are partial and a class year counted from 2004 can be too low.
- **Name matching.** Players are matched to the college files by name inside a six-season window, as on Dec 26.
