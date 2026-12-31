# Can the Prospects 2.0 model be made more predictive? (plan, filed Dec 28 2026 with its code, before any idea is scored)

Owner, Dec 28: "take a look at our prospect 2.0 model. look for ways to make it better and more predictive. Work your way through each position. backtest.
don't overfit. double check your work." And: "we have some ideas also saved in our january tests file. look at those as well. see which ones work for the
model and if combining them with anything else makes our prospect 2.0 model better."

Builder: Claude (Fable 5.2). Checker: Claude (Opus 5.6), after the run (AGENTS.md: no agent reviews its own work).

## What is being tested
- **The model:** the one on the Prospects 2.0 Beta tab, which is the live models retrained on B2S (`scripts/backtests/prospects_v3/live_on_b2s.py` on `main`).
  WR: one logistic a mark on log rank in the class, early declare, early breakout. RB: ridge on log pick, reception share and the Day 3 no-forty flag,
  turned into odds. TE: one logistic a mark on log pick and pounds over 258 (yard share above 12). QB: one logistic a mark on log pick and rushing share.
- **A hit:** B2S 14+ (TE 12+ at 1.5 a catch); QB his best season of Years 1-3 at 20+. The tab's own marks.
- **Classes:** 2011-2023, every class the tab trains on (WR 414 players, RB 283, TE 183, QB 150). 2005-2010 never train anything and are a check only.
  **No result of the 2024, 2025 or 2026 classes is read:** the files hold none, and the script stops if one appears.
- **Nothing here changes the tab, the board or any number on the site.** A pass is a recommendation to the owner (see "What a pass buys").

## What is already on record (why this isn't a new search)
These classes have been searched about 700 times (REGISTER.md: 360 looks at WR, 90 RB, 125 TE, 85 QB in prospects_v3 alone, then about 60 more on Dec 25).
Another search would only find luck. So **no new input and no new form is invented here.** Every idea below was filed by somebody before today; this lab
grades them all the same way, against the tab's own model, and asks whether any of them, or any combination, holds up once the search is counted.

## The ideas (fixed here; one form each, copied from where it was filed)
"Adds" means the tab's form with one more input; a missing value is filled the tab's way (the training classes' middle value).

| Position | Idea | Form | Filed in |
|---|---|---|---|
| WR | `prod` | adds his best season of PPR points per team pass attempt, schedule and age adjusted | prospects_v3 (its input) |
| WR | `seasons` | adds college seasons with 5+ games | prospects_v3 (its input) |
| WR | `tm2` | adds log(0.1 + draft capital of WRs from his school drafted in his year or the one before); capital = exp(-(pick - 1) / 60) | Dec 25 shortlist |
| WR | `ds` | his draft score (log rank and square root of pick, standardised, averaged) in place of log rank | prospects_v3 (its draft score) |
| WR | `v3` | the v3 model as built | prospects_v3 |
| RB | `wyd` | adds career yards per team play, receiving yards twice, schedule credited | Dec 25 shortlist; prospects_v3 |
| RB | `td` | adds touchdowns a game | Dec 25 shortlist |
| RB | `mates` | adds `teammate_dc` (shared backfield), the live frame's column | January list 6 |
| RB | `ed` | adds `early_declare`, the live frame's column, with RB's own weight | January list 2 (filed pooled with TE) |
| RB | `hs` | adds the recruiting rank, -log(rank + 20), unrated at the middle | January list 5 (filed pooled) |
| RB | `ds` | draft score (log pick, log rank, square root of pick) in place of log pick | prospects_v3 |
| RB | `logit` | one logistic a mark (C 0.3) on the tab's three inputs, in place of the ridge | waits-for-2028 list; P-04 step 4 |
| RB | `v3` | the v3 model as built | prospects_v3 |
| TE | `ryd` | adds best receiving yards per team pass attempt, age and schedule adjusted | Dec 25 shortlist |
| TE | `prog` | adds log(0.1 + draft capital of his school's TEs in the ten drafts before his) | Dec 25 shortlist |
| TE | `ed` | adds `early_declare` with TE's own weight | January list 2 |
| TE | `hs` | adds the recruiting rank | January list 5 |
| TE | `ds` | draft score in place of log pick | prospects_v3 |
| TE | `ys_un` | yard share with no cap, at every mark | waits-for-2028 list |
| TE | `ys_cap` | yard share capped at 22%, at every mark (the tab uses it above 12 only) | 2027 list, struck Dec 26 |
| TE | `v3` | the v3 model as built | prospects_v3 |
| QB | `starts` | adds log college starts (games with 15+ passes) | January list 4 |
| QB | `cmp_starts` | adds final-season completion rate against the three classes before his, and log starts | Dec 25 shortlist |
| QB | `hs` | adds the recruiting rank | January list 5 |
| QB | `v3` | the v3 model as built | prospects_v3 |

**Combinations, the same four at every position (also fixed here):**
- `all_in`: every "adds" input of the position at once.
- `committee`: the tab's odds and each single "adds" model's odds, averaged in log-odds with equal weights. Nothing is chosen.
- `half_v3`: the tab's odds and v3's, averaged in log-odds.
- `picked`: inputs picked inside the folds. For each held-out class the script adds, one at a time, the "adds" input that most lowers error on the *other*
  classes (each of those held out in turn), stops when none helps, and only then scores the held-out class. This is the honest price of "try them all and
  keep the best": it is graded as one procedure.
- **If two or more single ideas pass at a position,** their joint form is scored once more under the same rule, as one more look, and the plan is amended
  first.

**January ideas that can't be built from the repo, so they aren't scored here (their record stands):**
- WR EPA, frozen form: its season file isn't in the repo. On record (Dec 26, exact form): -0.0013 [-0.0025, -0.0000] ranked probability score, not a
  pass; +0.0030 on 2005-2010. **January still runs it as frozen; nothing here touches that test.**
- QB sack rate (Dec 26: +0.0062, 0 of 13) and WR breakout from games played (+0.0018): need college play-by-play.
- WR pick against rank and RB no-forty removal are conditional; their conditions haven't been checked the way they were filed (REGISTER, rule 3).
- The pooled pick slope: struck Dec 26 as below what the frame can see.

Looks: WR 9, RB 12, TE 12, QB 8 (41), entered in REGISTER.md in this commit. Scored in 2026, at the owner's request, so outside 2027's eight.
**Nothing comes off the January list or changes it.**

## How each is graded
Against the tab's model on the same players, as a point difference in log loss (new minus the tab's; below 0 is better). Two measures:
- **all marks:** log loss averaged over every mark the January exam uses (WR and RB 4 to 20, TE 4 to 18, QB 10 to 26). The main measure: it is what
  the exam grades and it is steadier than one mark.
- **head mark:** log loss at the tab's own mark (14+, TE 12+, QB 20+), with the odds worked out the way the tab shows them.

**Step 0.** With no idea added, the script's fit must equal `live_on_b2s.py`'s odds for every player to 1e-9, and print the tab's own error
(WR 0.2519, RB 0.2744, TE 0.2132, QB 0.3296). No match, no test.

## Pass rule (all of it; written before any score)
1. **All marks, 2011-2023, each class held out:** lower, with the whole range below 0. The range comes from 20,000 redraws of whole classes, at 90%
   divided over the position's looks (Bonferroni).
2. **Head mark:** not higher.
3. **Classes:** lower in at least 8 of the 13 (all marks).
4. **Forward in time:** each class of 2016-2023 from earlier classes only: not higher (all marks).
5. **Without its best three players:** still not higher (all marks).
6. **2005-2010,** from a fit on 2011-2023: not higher on all marks. A veto only, since every idea here has been seen against these classes.
   RB `mates` and `ed` and TE `ed` come from the live frame, which starts in 2011, so they have no 2005-2010 values: test 6 can't be run for them
   and is marked so (it can't veto, and it is no evidence either).
7. **The luck check.** The position's "adds" inputs are moved together between players of the same class and round band (Round 1, Rounds 2-3, Day 3);
   picks, the tab's inputs and results stay. Every "adds" idea and `all_in` is graded again on each of 300 such shuffles, and the best gain is kept. An
   idea's gain has to beat 95% of those bests.
   - `ds`, `logit`, `ys_un`, `ys_cap`: nothing to shuffle. In place of 7 they must be lower on 2005-2010 on **both** measures.
   - `v3`, `half_v3`, `committee`, `picked`: no shuffle. v3's luck is in its own lab; `picked` already pays for its search; the two averages choose nothing.
     They stand on 1 to 6.

**Reported, not a bar:** AUC, hits among the first K names (K = the number of hits), the difference inside Rounds 1-3, and where the tab's odds miss
by round and by era.

**What a pass buys.** Not a change to the tab. These ideas were picked on these classes, so a pass here says "worth one fair test": the form is written
down, its odds for 2024-2026 are locked, and it is graded in January beside the entries already locked (prospects_v3's exam). Locking is a separate
step with its own amendment, on the owner's say. **What a fail means:** the idea is recorded as not helping the Prospects 2.0 model, and isn't tried in
another form on these classes.

**What I expect before running it:** few passes or none. The Dec 25 audit already found most of the shortlist no better than luck once the search was
counted, and v3 picked no better names than the tab's model. Written down so the result can be held against it.

## Checks on the grader itself (`lab.py --selftest`, run before the scored run; no real result is read by it)
- Results scrambled within each class: the count of passes is printed (it should be 0 or close to it).
- A planted input built from the results (B2S plus noise) must pass tests 1 to 5 and 7.
- Every idea must change at least one player's odds, or the run stops.
- A second script (`recheck.py`), written apart from `lab.py` and sharing no function with it (it takes only the tab's input table from
  `live_on_b2s.py`; the fits are its own, by a different solver), recomputes the tab's error, every single idea's all-marks difference and `all_in`'s;
  the two must agree to 0.0005. v3 isn't refit there: `lab.py`'s v3 odds are held against the odds v3's own lab saved on Dec 22 (`<pos>_odds.csv`).

## Hand-set numbers (all for this lab; nothing on the site reads them, so no NUMBERS.md row)
| Number | Where from |
|---|---|
| 20,000 redraws, 90% range, Bonferroni | the house's (prospects_v3 `compare`; JANUARY_PROCESS §2) |
| 8 of 13 classes | shadow2_check's bar for the same classes |
| 2016 forward start | CLAUDE.md's checklist; the Dec 25 lab's |
| best three players | the Dec 25 lab's and audit's `no3` |
| 300 shuffles; round bands 1 / 2-3 / Day 3 | the Dec 25 audit used 200; JANUARY_SPEC step 4's bands. No source for 300 beyond "more than 200" |
| C 0.3 for `logit` | the site's own strength for TE and QB (N49) |
| exp(-(pick - 1) / 60), 0.1 | the Dec 25 lab's, from the WR teammate test |
| 15 earlier QBs for the completion-rate scale | the Dec 25 lab's. Below 15 the value is left missing here, not raw as it was there (the audit's fault 3) |
| 0.5 / (n + 1) when no training player reached a mark | prospects_v3 `plain` |
| 1e-4 clip on odds in the log loss | prospects_v3 `loss` |

## Files and how to run
- `lab.py`: reads `main` at the commit named in it (inputs, the live files and the live code are taken from git, so the run doesn't depend on which
  branch is checked out) and the public draft list (nflverse `draft_picks.csv`; only season, pick, position, school and name are read, never its career
  columns). `python3 lab.py --selftest`, then `python3 lab.py`. Writes `out/`.
- `recheck.py`: the second, separate count.

## Trial runs
Before this commit, and nothing else: step 0 (the tab's own error, no idea in it: WR 0.2519, RB 0.2744, TE 0.2132, QB 0.3296, each equal to the tab's
file, largest gap to its odds 0) and `--selftest`, three times while the code was being written, on results scrambled within each class.
What that showed (out/selftest.txt, out/recheck_selftest.txt): 0 of 41 ideas pass on scrambled results; the planted input passes at all four positions;
`recheck.py` agrees with `lab.py` to 0.00002. How much of each input is on file was printed too (no result in it): WR `prod` 93% of 2011-2023 and 52% of
2005-2010; QB `cmp` 95% and 57%; the live frame's columns 100% and 0%. **No idea has been scored on real results.**
