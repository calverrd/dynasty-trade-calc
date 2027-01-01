# January plan (Dec 30 2026, after a practice run; read by Fable that night, its points taken)

This is meant to be the one current order for January. Once the owner agrees, it replaces the "Go" checklist in CLAUDE.md, sections 1 to 3 of JANUARY_PROCESS.md and the order in scripts/backtests/JANUARY_RUNBOOK.md. All three
were written before the 2.0 pages became the ones that stay (owner, Dec 28). JANUARY_PROCESS sections 2 (the bar), 7, 12 to 18 still hold; where a rule there and this order differ, say so
and stop. Every test keeps its own PLAN.md, and that file's rule decides the test.

"Practised" means the command ran on this Mac on Dec 30, on made-up files for the end of the season, with the internet blocked. It shows that the step runs, not what it will say.

## For the owner: what happens, and what I need from you

| When | What happens | You |
|---|---|---|
| Before Jan 10 | The tests that read the end of 2026 are written down first, so nobody can fit a rule to the answer | Read the calls below |
| Thu Jan 14 | Last week's stat corrections are in. Tests that can only be run once start here, not on Sunday night. (No script holds anyone to the Thursday: each one opens as soon as the last game has a score. It is on whoever runs them) | |
| First | The two branches are joined. In practice nothing on the site changed | type `push` |
| Second | The one-time tests on the class of 2024 and on Weeks 16-18 | read the results |
| Third | Projections, usage and schedule are refit with 2026 in them | `push` |
| Fourth | Rookies 2.0 and Prospects 2.0 are checked against the originals, side by side, and then replace them | yes or no, then `push` |
| Fifth | Trade Calc's January version, Trade Chart tags, Scout and Waivers | your calls, then `push` |
| By April 10 | Draft night: real picks on the page as they're made. Practice by April 17 | your draft is Sat May 1, 7 pm |

**Hard date: March 1, and before `DONE = 2026` goes to `main`, whichever is first.** From March the live jobs count the class of 2024 as finished and refit the old models on it by themselves; with `DONE = 2026` (step 5) they do it the day it is pushed. Every one-time test on that class has to be done before then. The builders refuse an early `DONE` while one of the eight printouts is missing (`seasons.py` `READ`). **Commit each printout before anything else:** that file is what stops a second reading, and another checkout on the same Mac doesn't see it until it is committed.

**Your calls** (nothing waits on the ones marked *can wait*):
1. ~~Strike the work on the old rookie and prospect models?~~ **Yes** (Dec 30). Struck, row by row, further down.
2. **The calculator:** J51 (flag thin lineups only), J53 (the offer check's line at 44% / 36%), J54 (KTC trades graded at KTC's own strength: **yes**, Dec 31, as one of the cuts), J56 (the 1.01 at 1.30 times KTC's Early 1st, in January or
   after the spring's trades), J59 (stop naming a "best source for your league"). All built on `calc-january-3`.
3. **R68**, kickers under a retractable roof: keep the frozen form, refit from 2011, or drop it.
4. **R70**, D/ST points about an eighth too wide: fix or leave. The builder said leave, the checker said wait.
5. **J62**, one plain weight in place of five for the usage forecast: as good on the average miss, a little behind on big misses. *Can wait.*
6. **J69**, how far back the Cheat Sheet's rest-of-season model learns. It starts in 2016 and no reason is on file; the data goes back to 2011. J83 tests it: by your rule on seasons 2011 goes in unless it's shown worse. Tell me if you'd rather have it the other way round.
7. **J3, J4 and half of J2** (age tests): results already on file say they will probably fail. Run them anyway, or drop them. I'd drop them.
8. **171 prospects of 2027 on no mock board:** the original Prospects page lists them as Pending, 2.0 leaves them out. Add them, or let them go? I say let them go: 2.0 has no odds for a man nobody has mocked, and he comes in once a board lists him and the page's file is made again.
9. **Usage 2.0 instead of Movers?** After J84 has graded it on 2026 (step 6.5).

*Settled already, no call needed:* kickers, Schedule Edge and the weather table are refit from 2011 (your floor, Dec 28; step 4.3).

## Step 0. Before Jan 10: file what will be tested on the end of 2026
A rule written after the answer is no test. These have a reason to run and no filed plan yet:
- [x] **Usage 2.0 against Movers on 2026**: J84, filed Dec 30 (`scripts/backtests/usage_moves/PLAN9.md`, `jan2026.py`). Two looks. Runs in step 4, before the stats files are rebuilt.
- [x] **2.0 against the originals,** both pages, side by side (step 5), with what would stop the swap: J85, filed Dec 30 (`scripts/backtests/swap_check/`). A check, not a look: it picks nothing.
- [x] **Old Out tags** on the Tuesday runs of Weeks 14-18: J29, filed Dec 30 (`scripts/backtests/ros_tags/PLAN_3.md`, `leftover_count.py --jan`). No look: it picks between two rules the site already has.
- [x] **The ranges repair** (J60 with the TE and WR floors): J86, filed Dec 30 (`scripts/backtests/range_fix2/`). Two looks, step 4.
- [x] **The weather shares** on the number shown now (J45 a): **moved to August.** Nothing reads them between Week 18 and September, the weather table has to be recounted from 2011 first (R79), and it needs a finished 2026 and the refit number, not an early start. File it with its code by August 1.
- [x] **The rest-of-season model from 2011**: J83, filed Dec 30 (`scripts/backtests/ros_start/`). One look.
- [x] **Second- and third-year players on 2.0's question**: J88, filed Dec 30 (`scripts/backtests/y24_update/`). **Run once, Dec 30: doesn't pass** (better odds than today's update, a worse order of receivers). Today's Year 2-3 update stays for those men, labeled as the old question; nothing is run for this in January.
- [x] A count of the looks against the year's eight a dataset (REGISTER):

  | Dataset | Planned for 2027 | Of 8 |
  |---|---|---|
  | Weekly player projections | J67 one, ESPN one, J86 two, weather shares one (August); J34's part B only if its part A calls for it | 5, perhaps 6 |
  | Usage 2.0 against Movers | J84 two | 2 |
  | Rest of the season | J83 one | 1 |
  | Waivers and injury fill-ins | the unseen look each is owed | 1 each |
  | Contenders and rebuilders | J50 one | 1 |
  | The class of 2024 | five questions in `open_2024.py`, three for the draft list, J81's buys (they passed Dec 30), four v3 exams | 12 or 13 on **one** class |
  | The class of 2023, Years 2-4 | ~~J88's stop~~ not needed, J88 didn't pass. (Amendments 12 and 14 of Rookies 2.0 read its Years 2 and 3) | 0 |
  | The classes of 2025 and 2026 | the same four v3 exams, for the record | 4 on what little they have played |

  No dataset is over. **The class of 2024 is the one to be careful with:** it isn't a dataset with eight looks but one class asked a dozen things, 77 drafted men. At that count one or two will come out well by luck. So each can only confirm or stop what was chosen before, as their plans say.
  J85 and J29 pick between things already on the site or already decided; they are checks, not looks.

**Two that January can't decide, whatever it shows,** so they get a running count and a verdict after the 2027 season:
- **The experts' ranks in the projection** (S4-fresh). The number without the ranks is in the run logs only since Dec 28, so 2026 has two weeks of it (17 and 18, about 430 men each). On four seasons the gain was 0.137 with a range of 0.08 either way; on two weeks
  the range would be about six times as wide.
- **The point off for a missed last practice** (N260), logged since Dec 29: 259 games in eleven seasons were like that, one or two a week.
**Built Dec 30:** `scorecard.py` keeps both counts beside "weather", in the blocks `ranks` and `missed_practice` (the shown number against the same without it, on the men it moved).

## Step 1. The data
| | Command | Practised |
|---|---|---|
| a | Get the season again, whole: the lab folders on this Mac were cut to Week 15 by hand. RAW is build_proj.py's folder plus `stats_1999..2026.csv`, `draft_picks.csv` (steps 3 and 7 need it; the old list left it out) | - |
| b | Check the season is final and **whole**: `python3 scripts/backtests/season_final.py RAW REPO`. Every game has its score, and every season file (stats, ep, snaps, rosters, any other copy of the stats in the folder, the page's own `data/stats/2026.json`) is there with both teams of every game; injuries, every week. Each one-time lab names the files it reads and asks the same of them, whatever they're called (Fable, Dec 30: a folder cut to Week 15 would have passed the old guard and spent the test's one run) | Yes, on 2011-2025: whole every season; on this Mac's cut files it stops |
| c | `python3 -I tests/proj/check_asof_leakage.py RAW` | Yes. **It would have stopped here every time**: once the season is over the builder has nothing to project. Mended Dec 30 |
| d | the unit suites in `tests/proj`, `tests/age`, `tests/refresh`, `tests/report` | Yes, 35 of 38; the other three need arguments or pytest |

## Step 2. Join the branches
Practised on `january-merge`: ten files clashed and all are solved there. It adds the lab folders, the notes, the 2011 floor in three scripts, one college data job and a fix to the props log. **That branch changes no page.**
**`inputs-mended` and `step-five` are not like it: join them at step 5, not here** (Fable, Dec 31). They touch `wr_model.py` and `rbte_model.py`, and a push to main that touches those starts `wr-model.yml`, which counts the class on the boards again with the mended inputs (three ranked receivers and four backs move, `inputs_check/HELD.md`); `rookies-beta.html` would say "A game counts once he plays a snap" over numbers that still count the stat line; and 13 site checks fail until the 2.0 data are rebuilt. Everything that holds them (`cuts-january`, `prospect-cards`, `board-job`, `switch-two`) waits with them. Step 3's tests are run from the branch.
Do it again on the day (main will have moved), with the same solutions; then the site suites; then the owner's `push`. Three one-time tests that sat on stray branches are now in it: `p2-average-january`,
`year2-price-fresh`, `rk-v3-prior`. **The page branches after it, in this order** (practised Dec 30): `small-fixes`, `mine-new`, `scout-january` (it holds `scout-labs`), `trade-outlook`, `calc-january-3`; `draft-live` (odds at the pick for draft night; started Dec 30, off `small-fixes`); and `board-two` (the Draft Board on Prospects 2.0 all year; off `draft-live`). Only NUMBERS.md clashes: keep both sides' rows, and N281 from `mine-new`. The syntax
and quick checks pass on the joined tree. What of these goes live when is steps 5 and 6. Take the unused `JAN` switches (J17) out of index.html here.
**Practised again Dec 31 with everything built since** (branch `all-in-trial`, a throwaway to look at, never to be pushed to main), in this order: `inputs-mended` (it holds `one-place` and all of the above), `take-it`, `swarm/dec-updates`, `fixes-dec31`, `first-cuts`,
`second-source` (it holds `past-seasons`; never without it). What clashed, and the answer: NUMBERS N44 and N148 (`one-place`'s words with dec-updates' source note added); REGISTER, the workflow list and index.html's report card: keep both; `fixes-dec31` in index.html: its tested words for
Contender and Retool, January's for the ⚑, Pick ownership and "Value adjustment"; prospects.html: the redraw, with the sentence "It replaces the live board after the season"; `first-cuts`: its own version of check_calc_tests, "If you wait until …" on the Draft Board, and the "30d riser" line in What changed goes.
`board-list` was left out: one clash in draft-board.html ("Best available"), after the owner has seen it. On the joined tree check_rookies_beta (12) and check_prospects_beta (1, "no fullback is on the tab") fail until the 2.0 data are rebuilt with the mended inputs (step 5); the other suites pass on the saved prices.

## Step 3. The class of 2024, once each, before any refit takes the class in
The odds and lists were locked in December. **Order matters:** what decides something first, the exams for the record last, so that they can't steer the others.
| | Test | Command | Practised |
|---|---|---|---|
| a | Prospects 2.0 averaged with v3 (WR, RB); an August order for Year 2; Rookies 2.0 averaged against picked, and tight ends' one move | `python3 -I scripts/backtests/open_2024.py --check RAW`, then `open_2024.py RAW` | Yes. **Until Dec 30 none of the three could have run:** the lab's builder leaves the class of 2024 blank and is locked by its hash. This opens it in a scratch copy, checks itself on 2011-2023, runs all three graders once and brings back only their printouts. If one of them stops, mend it and start again: only what has no printout runs. None of the three can be run by hand, or twice (Dec 31, after the checker's second read) |
| b | The draft list, superflex and one QB (J65) | `python3 -I scripts/backtests/draft_list/lab.py --jan RAW` | Yes, Dec 31, on made-up seasons (2026 made whole first): it scores all four leagues and prints a verdict for each kind |
| c | One QB, half and half (J72) | `python3 -I scripts/backtests/draft_list_v2/jan_oneqb.py RAW` | Yes, Dec 31, on made-up seasons. Its check of the thirteen finished classes stopped it there, rightly: the made-up 2025 moves what a replacement was worth. With that check eased in the throwaway copy only, it scores and prints its verdict |
| d | Rookies' **buys** off the 2.0 odds (J81, part 3). On 2019-2023 they passed: 83% of 81 beat similar men a year on when flagged after Games 4 to 10, 53% of 47 later. Sells and the 30-day chip didn't pass. The class of 2024 stops the card or lets it through, by moments and by rookies; it would start in the season of 2027 | on `scout-labs`: `rookie_prices/class2024.py REPO PRICES RAW --real` (joined and mended Dec 31: its `require_final(...)` has the second argument it needed), after bringing the saved price files up to date (PLAN_2.md) | Its road was walked with the class of 2023: 14 checks pass |
| d2 | Receivers' "short college career", counted right (J107, Dec 31; Fable reads it first). On 2011-2023 the right count beats the site's at every mark. The odds it gives the class of 2024 were locked before any result was read | `python3 -W ignore scripts/backtests/short_career/january.py RAW`. Both sets of odds are locked (`out/locked_2024_both.csv`, Dec 31): once the mended inputs are in, the site's count can't be made again. The right count goes in unless it's worse there by more than 0.0010 over every mark **and** the owner says to take it out (`short_career/PLAN.md`; 3 of the 13 finished classes were worse by that much though it is better overall). It prints the order beside it: on 2011-2023 the order leans the other way, inside luck, and the receivers' lead on draft order is no longer clear | Yes, Dec 31. There was no code for it until then |
| d3 | The owner's "alpha" receivers, 5'11"+, 195+ lb, BMI 26+ (J92, Fable READY Dec 30; this read is newer, Fable reads it first). On 2011-2023 they hit more often than 2.0 said | `python3 -W ignore scripts/backtests/alpha_filter/january.py RAW`. Exact heights and odds are locked: 17 alphas, 18 not. It goes on as a lead only if alphas are ahead in the class too and the look over all classes still passes; else it's dropped. **Nothing on the site changes either way,** and with about three hits expected it can say very little | Yes, Dec 31. There was no code for it until then |
| e | Last: the v3 exams | `prospects_v3/january_exam.py grade RAW`, `january_exam_pos.py grade RAW` | Yes, Dec 31, both, on 2024 to 2026 with every man's lines dealt to another man. **They only asked that the file hold a line from Week 18, which is true from that Saturday night on;** both now ask for the whole season, like the other tests (Amendment 4). Only RB can change anything, and only by going to the owner. **It also reads the classes of 2025 and 2026** (Years 1-2 and Year 1), the only thing in January that does; everything else keeps them shut, so it goes last and nothing after it may use what it prints. Each files its printout (`exam_wr.txt`, `exam_pos.txt`) before it shows it and runs once (Amendment 6) |

After b, whatever it says: `draft_list/lab.py --build RAW data/draft-list.json`, then `draft_list_v2/record.py RAW`.

## Step 4. The weekly numbers, with 2026 in
Runs beside step 3; the two share nothing. **Order inside it** (Fable, Dec 30): item 2's tests score the number as it was, on lab files built by today's builders. So item 1 is scored on copies, item 2 is run and read, and only then do item 1's fixes go into the builders, in time for item 3's refit.
1. **The bug fixes, tried on copies:** neutral fields and old team codes (J39, J30: in `ros_model.py` since Dec 30, still to do in the projection's builders: `j39_neutral/lab.py --prep RAW`, `--check RAW`, `--score RAW OUT`; `--prep` practised), two-way
   players (J42), a traded player's new team (J68).
2. **Tests that need the number as it was:** J67 (`j67_jan/j67.py selftest`, `ours`, `score`), J29 (`ros_tags/leftover_count.py --jan`), the ranges (J86: `range_fix2/lab.py --rows ROWS.pkl`, then `--real ROWS.pkl RAW`; the lab under it reads to Week 18 by itself once RAW is whole), ESPN (J24).
   **ESPN (J24), rewritten Dec 31:** it is tested on top of today's number (S4) since tonight, and passed on 2022-2025 (`third_source/`). Its one exam is 2026, Weeks 1-18. In order: fetch ESPN's 2026 file the way 2018-2025 were (`scripts/backtests/espn_proj_lab/` and its Actions job, branch `swarm/proj-lab`);
   `third_source/lab.py --check --jan` on it, which reads no result and names any week the file has no numbers for; then `third_source/lab.py --jan`, once (written and practised Jan 1; the rule is Amendment 1 at the end of its PLAN.md). A pass still needs the owner's yes. **The morning build is written and off (Jan 1): `scripts/proj/espn_week.py`, `mix.MODEL_ESPN`, `build_proj.ESPN_ON`.** After a pass and a yes: `third_source/export_espn.py scripts/proj/mix_model_espn.json --jan` (it refuses before the exam's answer is saved), with the refit of the other three model files; `ESPN_ON = True`; the page's words on its sources; `test_mix_espn.py`'s `test_held` turned round. ESPN also passed on 2018-2021 (J153, `espn_lines/`): 8 of 8 seasons.
   **Fable read the held build on Jan 1 (check 35): off changes nothing, on is the model that was tested. To settle before it's turned on:** (1) *A man without an ESPN number* comes out 0.39 points lower than today (QB 0.95, WR 0.39, TE 0.30, RB 0.25), learned mostly from the one week ESPN's
   page was a hole (2023 Week 1: 331 of the 406 such rows). Rare in the lab (0.4% of its rows), 3.5% of this week's men, more in September before rookies are in the id table. It is the form that was tested, so it's a decision: keep it, or give those men today's number and test that form first. (2) *The time of day:* the lab
   read ESPN's last number of a week, a build reads that morning's. To measure without a result: the release's Dec 19 snapshot of weeks not played yet against the 2026 file fetched for the exam. (3) *A wild number* has no bound: 30 points too many at ESPN move ours by 5.4 on average, 7.5 at most. (4) Done the same morning: a
   log number that fails no longer takes the shown one down; the scorecard has an `espn` block, and `ranks` compares two numbers without ESPN; each run prints who has no number there and who stands at 0.
   **The middle for the weekly number (J134):** `middle_weekly/jan_rows.py --check`, then `jan_rows.py ROWS.pkl`, then `lab.py --jan ROWS.pkl`, once, on Weeks 16-18. Rebuild `ecr.pkl` and `tc_rows.pkl` with the rest first; it stops if either is old.
   Also J34 part A, the betting lines on each build day (`j34_line_days`; `--step0` practised). J67 needs stack_lab's working files (so does runbook step 14, if it stays): rebuild those first (its README).
   **Two runbook steps (found practising, Dec 30):** step 4, the tight ends' low end, is out: it's J86's job now (its rule 2 asks it of every end at every position, 2026 in). Step 14, the start / sit words on Weeks 16-18, **I'd drop, and that is the owner's call, since it was filed**: it can't decide anything: cut into
   three-week blocks, the seasons already seen give 11.2 over 9.6 in 16 of 29, a coin flip, and the share won strays up to 7 points from the chance shown by luck alone (`startsit_shown/blocks.py`, out/blocks.txt). The words stay; ask again after a whole season.
3. **The refit, once, with what passed:** stack_lab's README has the order (`fetch.py`, the build steps, `export_model.py`, `role_v3/role_export.py`, `sched_edge_v2/se_final.py`, `kdst_v2/forms.py fit`, then the three fixtures). By the floor,
   `se_final.py` and `forms.py fit` start in 2011. Then R67's leftover, the weather table from 2011 (R79), and the K and D/ST range constants from 2011 (R74).
4. **The rest-of-season model.** First J141's exam on the model as it is: `RAW_DIR=RAW scripts/backtests/next_number/prep.py --jan`, then `lab.py --jan`, once (the projections heard; practised Jan 1). Then from 2011 against 2016 (J83: `ros_start/lab.py RAW OUT --real`), then its refit with 2026 in it.
5. J84 (`usage_moves/jan2026.py REPO --real RAW/games.csv`), then **rebuild the stats files of 2016-2025** (`scripts/build_stats.py RAW data/stats --rebuild`), then the player card's rest-of-season bar (J115, `scripts/backtests/finish_bar/`): `scripts/report/build_ranges.py . --grade`, its numbers into `GRADE` and into
   index.html's "Rest-of-season finish ranges" line (13.5% / 14.0% on 2013-2025; "Missed half" said against did is in the printout now), then `build_ranges.py .`. **Only on the mended files:** on the old ones "Missed half" runs about double. The page reads the weeks left from the file, so it shows no bar with 2 weeks left.
6. **Reports, no pass or fail:** the injury rules (J5), the signal log (J14), the Strong role split (J10): runbook steps 12, 13 and 15, all practised. PropLine: step 2, practised.

## Step 5. The 2.0 pages replace the originals
1. **Rebuild the lab on the finished season: one file to edit, one command** (built ahead Dec 31 on `step-five`, off `inputs-mended`; not read by Fable yet). Ten files had the dates typed in; now `scripts/predraft/seasons.py` has them all. Once step 3's eight tests on the class of 2024 are read (a to d3):
   `NOW = 2026`, `DONE = 2026`, `SHUT = 2025`, `HELD = ()`, then `python3 scripts/predraft/refit.py RAW --dry` and `python3 scripts/predraft/refit.py RAW` (two minutes; it needs what `refresh.py fetch` brings). It runs every step of both models in order, then the draft list that reads their odds (its worths, its record, the page's test cases), and won't start while the season isn't final, a raw file is short, one of the eight tests' answers is missing, or the live prospect files (`scripts/predraft/build.py` and the rest, which come before it) were built before 2026 was in. **The dates guard themselves** (Fable, Dec 31): `DONE` can't move alone or be forgotten, a class with no list of tests can't be opened, and the live builders stop on a `DONE` set before January 11. **The same line moves the originals:** from that push on they learn from the class of 2024 too, not from March 1; once `use` says "two" no page reads their odds.
   Prospects 2.0 then learns from 2011-2024, Rookies 2.0 from 2011-2023, the career number from 2011-2021. The classes of 2025 and 2026 stay shut. The files' hashes change, so every grader that checks them has to be finished first. **In September set `NOW = 2027` and nothing else** (`season.py` fills in a rookie's Year 1 in December by itself; Fable's point of Dec 30; practised Dec 31, item 7 of step 5).
   **Practised from start to finish on made-up data** (`inputs_check/HELD.md`, "The rebuild, practised"): it found two steps that stopped dead and one number still borrowed from the original model.
   **The owner's rule for a game (Dec 21), which this plan had lost:** a back, receiver or tight end has played when he had an offensive snap. `rookies_v2/build.py` `rule()` and `prospects_v3`'s results still ask for a stat line. Change both in this rebuild, and the points a game the Rookies page prints with them (20 of this season's 42 rookie receivers and tight ends
   read 0.3 or more off their player card). No hit changes at 14+ (12+ for tight ends) on the finished classes (`inputs_check/label.py`).
   **All of item 1's rule and item 2's mends are built ahead on `inputs-mended`** (`inputs_check/HELD.md`: what, where, the order to run it in, and what it did on a copy; not read by Fable yet).
2. **Refit both 2.0 models** with the class of 2024 in, and with whatever step 3 settled. Mend the Combine forty flags in the same rebuild (section 16), with the eight late backs whose time is a pro-day one (J108, `forty_flag/lab.py` `PRO`), and the wrong birthdays (`inputs_check/`). **Fullbacks come out of the running back sample** (the owner, Dec 11; J109, `no_fullbacks/lab.py` `FB`: it costs nothing and gains nothing). **And the receivers' "short college career"** (J107): `prospects_v3/live_on_b2s.py` `frame("WR")` takes `flag_early_declare` from `wr_inputs.csv` wherever that file has one, instead of the live file's `ed`, which misreads 93 of 550 receivers since 2011. **A class still on the mock boards has no `flag_early_declare` there, so its rows need it by name** (three of 2027's are misread, Reed Harris at 27th on the board among them), from a `wr_inputs.csv` built on the board of the day. And nicknames: four 2027 backs have no share of catches because the college file spells them another way (`inputs_check/`).
   Everything that hangs on the receivers' odds is rebuilt after it: the points order, projected B2S, Rookies 2.0's starting odds, the draft list, `export_fit.py`, the pages' own facts. The words "early declare" become "short college career (one to three seasons at the top level with a catch or a carry, or under 21 and a half; a man with none, like Cooper Kupp, isn't short)" on index.html and prospects.html.
   The blanks (`inputs_check/README.md`): the catch share of five backs is filled (`mended.CATCH_SHARE`). The rushing share of eight quarterbacks from small schools is found (J155, `small_school_qbs/`, their schools' own totals) and **doesn't go in yet**: it made the odds worse by 0.0027, over the rule's 0.0010, nearly all of it Trey Lance. Ask once more with the class of 2024 in (`LAST = 2024` there, same rule). After the refit rerun `before_draft/read.py` by hand: it gives the small print's usual misses before a class is drafted.
   Not needed until September 2027: a rookie quarterback's two numbers until his team's 12th game (J132, `rookie_qb_two/`, "What gets built"); the class of 2027 reaches the Rookies page with its first finished week.
   Not needed until September 2027 either, each on the owner's say: the League tab's playoff odds by the redraft formula (J143, `one_odds/`) with a trade counted in full (J148, `move_worth/`), and with them this year's picks priced at the played-out place instead of today's standings (J146, `slot_ahead/`). **J146 is off the list (Fable, Jan 1): with the finished 1.01 at the page's own final price it is only 1 to 2% closer.** **J152 (`first_chance/`) takes its place:** the chance at every slot times its price, the 1.01 at its own, 20% closer after Weeks 4 to 12 and 7% after Weeks 1 to 3 on 1,127 new league seasons. The odds and the trade held on 1,179 league seasons not read before (J149, `fresh_leagues/`). The redraft power rankings by the same formula (J150, `power_rank/`) are built on its branch. **A question for then, not a fault today:** `solveLineup` seats a man of the team's before a free man at the same spot even when the free man projects higher, so giving a player away for nothing raised the lineup in 2 of 225 made-up trades at 12 teams (Fable, Jan 1).
3. **The side-by-side check for the owner** (J85: `python3 scripts/backtests/swap_check/lab.py --run january.txt`, once, after the refit; its PLAN.md says what would stop the swap): the same rookies, the same weeks, both pages graded on the label they claim, and both against
   draft order. Run on the finished classes Dec 30: **no stop.** Rookies 2.0 is level with the original or ahead of it (backs +2.3 pairs in 100 at the season's end, receivers +0.8 during it), except a lean the other way for quarterbacks during the season (-2.4, not shown), who are held
   until Game 12. Prospects 2.0 is ahead at receiver (+1.5) and the same order elsewhere (before the mended inputs: with the college seasons counted right its receivers are 0.4 ahead of draft order, inside luck, where the page says 0.9 and clear; `inputs_check/HELD.md`). **The original also lists 171 prospects of 2027 on no mock board, as Pending; 2.0 leaves them out.** Add them, or let the owner say they can go.
4. **A second build by someone else.** `beta_confirm/rookies.py` is a second build of the **old** Years 1-3 odds and now refuses. `rookies_y24_asbuilt.py` is Fable's second build of the odds before the forms were averaged.
   So what's live has no second build yet. Fable, before the swap.
5. **What reads the old files** (all in one commit): `scripts/backtests/swap_check/SWITCH_LIST.md`, 116 places on Dec 30, held against the code by `readers.py` beside it. Six of them aren't a swap of files and need work first, set out at its top: second- and third-year players
   (2.0 has no odds that move for them), "already hit", the pick-odds table, the bars set on the old odds, facts 2.0's file lacks, the 171 prospects on no mock board. Keep the old files for one offseason, so that it can be undone.
   **The Draft Board** (owner, Dec 30: "i want it switched over to show the 2.0 model", then "sounds good" to doing it with the rest) is built ahead on `board-two` (off `draft-live`; Fable: ready, Dec 30; Gemini reads it at the switch). It goes live together with item 7's refresh job: without it the board's odds stay at the file's pick when the big board moves.
   **One place for it all** (the owner, Dec 30: "How come we don't put our model numbers in one place and they get pushed out to any place that needs them?" and "It seems silly that we should have to be updating them in so many places."). The odds already come from one file a model; what is copied from page to page is what they mean: the hit marks, the tier lines and names, "Years 2-4", the words. Built ahead on `one-place` (Dec 30;
   not read by Fable yet): they are set once, in `model-facts.js`, for the original models and for 2.0. The six pages and eight scripts read it; `check_facts.py` fails on a page or a script that types in its own. With the old numbers in it nothing on the site changed by a word or a pixel. At the switch its `use` line
   goes to `"two"`, together with the data files; SWITCH_LIST's second section says what that covers and what it doesn't. It can't spare the rules
   built on an odds number (the BUY line, the report's 10, 25 and 40): when the meaning changes, those are tested again.
   **The new Prospects page is built: cards, on `prospect-cards`** (Dec 31, the owner chose them from pictures: "I like that for the prospect page."; they replace Dec 30's table on `one-place`). At the switch the cards are the page: the original list
   and the switch between the two go, "Tier track records" stays. `refit.py` rebuilds their numbers with the rest (the file's `b6` and `c6`).
   **The look of the Draft Board when it's redone** (owner, Dec 30, about a graphic made from a table of Prospects 2.0: "This graphic is really clean. When we update, we should do something a little closer to this. It's easier to read and we'd just need to out a hit rate bar on it."): a count tile for
   each tier; one card per position; six short columns, rank, player, pick, tier (pills all one width), hit odds with a bar, B2S; one clean value in a cell. The colours and marks stay DESIGN.md's.
6. **The Hold card** adds up the old Year 2-3 odds. Years 2-4 is a different sum, but hardly moves the card: 4.0 points at most on Dec 31's files (N154, SWITCH_LIST). Its numbers stay, marked untested on 2.0; count the movers again on the day.
7. **A refresh job for Prospects 2.0, and `current.py`'s wait for a fourth game.** Both built ahead and practised Dec 31 (branch `board-job`, off `prospect-cards`; Fable's read outstanding):
   - `prospects_v3/refresh_board.py`, a step in `wr-model.yml`: the class on the boards at each new board's picks, by the weights on file (no fit), and at the real picks once `draft_latest.json` says the draft is all in. The same numbers as a whole rebuild (`tests/predraft/test_refresh_board.py`), and if that test fails the old files go back and the run ends red. It goes in with the switch.
   - `current.py` runs from Week 1: before a rookie's team has played four, his Years 1-3 odds and the career number are blank and his Years 2-4 odds start from the draft. `refresh.py` lets a new season's first run through its "does this look odd" check, and ends red with "Set NOW = ..." if a season has begun and seasons.py is still on the last one.
   - September 2027 was run on a made-up class after Weeks 1, 2, 3 and 4 (last season's real games under other names). Without the mends it stopped in three places in Week 1, and two of the pages' checks went red the first time a board moved. **What's left for September: `NOW = 2027`, once, before the first Tuesday.**
8. Tiers, track records, "How it works", the pinned scorecard, NUMBERS. Fable, Gemini, then `push`.

## Step 6. The trade pages and the lists
0. **The nine held cuts** (the owner's yes to the list of 54, Dec 31: "Yes. You can make the cuts"; four of them they then kept; 37 went first, on `first-cuts`, 4 go with step 5): built on `cuts-january`, which holds `step-five` and `first-cuts`. They change grades, calls and trade ideas, so they go live after Week 18 with items 1 to 3, not before. What they are and what holds them: NOTES, Audit status. `card_replay.mjs` (item 1) has to run with them in: J54's strength moves grades in every league with trades. Waiver Breakouts opens on expected points at every position (J114: as good a list as the WOPR one). The ideas list's points for a partner's fit (up to 15) went with the score nobody sees now; tell the owner (39 of 70 searches on a made-up league open on another idea).
1. **Trade Calc:** the owner's calls above, one replay of real trades with each change alone and all together (`scripts/log/card_replay.mjs`), then `calc-january-3`. The 2.0 odds go in after step 5. **"Ask for this" on the trade card** (Dec 31, on `take-it`): the pick it names is now one that does what the line says; it did 3 times in 10 (`scripts/backtests/flip_ask`). With it on `take-it`, from the same check of what the card promises: **"Balance by adding"** (N316; 1 in 4 pieces didn't make the trade fair, 45 in 100 were picks that team doesn't own), **the copied trade note** (N317) and **the best lineup in leagues with a W/R slot beside a W/T slot** (missed on about 6 rosters in 100). Fable reads all four first.
   **The card as a chance (J102), one read on the summer of 2024,** after step 3 (its leagues hold that class) and before March 1: `python scripts/backtests/trade_outlook/summer24.py RAW LAB`, LAB = `~/trade_lab24` (its files are locked by hash). It answers hold, stopped, or the owner decides; the card's new form goes live only on a hold or the owner's word. **"The owner decides" is the likeliest answer** (Fable, Dec 31): in the builder's own count the forms held in 4 of 9 past summers and were stopped in 1, and a rebuilder's total of today barely beats the base rate (21.44 against 21.71). Its RAW needs `stats_2010.csv` to `stats_2026.csv`.
2. **Trade Chart:** the tags' own records in their tooltips (J79). Four of the six hold: contender BUY and SELL, and the rebuilder's age and price sells. Not shown: the young BUY and the 28+ receiver and tight end SELL.
3. **Scout and Waivers:** the table in `scripts/backtests/scout_audit/EVIDENCE.md` says what to add, keep and reword. The waiver order and the injury fill-ins each get their one unseen look at 2026 first.
4. **My Players and the card's Overview** (built on `mine-new`), if they aren't live by then; the page's order for the rest of the season and dynasty comes from J82.
5. **Usage 2.0:** the owner decides whether it replaces Movers, after J84. What reads the Movers list moves with it.

## Step 7. Ages and next season
`build_sell_table.py RAW --parity` (passed on real data Dec 30), then without `--parity`; `next_year_qb.py RAW --check` (J11); J2, J3 and J4 if the owner keeps them. The pick-odds table from the class of 2011 on 2.0's label (R75, N297: `build_pick_odds.py --two`, built Dec 30),
then J33 (`j33_rookie_order`). J50, `winter_types.py --jan`, one look.

**The pre-season guide's spring refit** (`fit_model.py` in the redraft site) reads this site's season files of 2009-2025, so `past-seasons` has to be live first (J110: with the mended files nothing the guide says changes).
- **The price in the backs' and tight ends' "12+ again next season" (J113, Dec 31; Fable reads it first).** It failed on all positions together, but ordered backs and tight ends of the same season 5 to 7 pairs in 100 better than the table (7 to 9 across seasons, which flatters it). One read on base season 2025: `python scripts/backtests/next_year_price/freeze.py RAW PRICES.csv DP_DIR REPO --jan`. It refuses until 2026 is final, and goes after step 3 (it shows the class of 2024's second seasons). About 35 men: it can stop the idea, not prove it. The owner decides, also on a hold (Fable, Dec 31: with prices dealt at random the bar holds 11 to 14% of the time, and the two positions were picked after the table).

**How far a winter board misses (from Dec 31).** The Prospects page's odds hang on a projected pick, and no public archive of old December and January boards was found, so nobody knows how far they miss. `data/archive/predraft-snapshots/` has kept ours since December. After the April 2027 draft: each week's projected pick against the real one,
by position and by round, and how many players change tier on the real pick. It says how much to trust the page in January 2028; it can't change 2027's odds.

## Step 8. Draft night (JANUARY_PROCESS section 17), live by April 10, practised by April 17
Built so far, on `draft-live`: the page can work out Prospects 2.0's odds for any pick by itself (`beta-odds.js`, checked against the builder on 296 men). Run `prospects_v3/export_fit.py` after every `make_beta_json.py`, or it stops. Since then, on the same branch: typing the picks in, and the live picks from Wikipedia's page (`draft-feed.js`). Still to do: Fable's and Gemini's checks, the practice on 2026's saved pages after step 5, a look at the 2027 page's template in April.
**Lock our picks again that night** (`scripts/backtests/challenge/`, NUMBERS N327). Once the draft is whole and the page's file holds the real picks: `python3 lock.py SITE 2027-05-01`, then `score.py --rivals SITE 2027-05-01`, then `score.py --selftest`, commit and push the backup the same night, so the date is public before anybody has practised. On June 1: `python3 lock.py --adp 2027 SITE/data/rookie-adp.json 2027-06-01` (a file built June 1 to 7; another day's is refused). If the lock stops because the page doesn't have the draft's picks yet, run the refresh job first; if it is only a spelling, one line in `names.csv` (class,pos,name,other,same) lets it go on. Without the first there is no clean class to quote in 2030.

**Four checks only know a class before its draft** (found Dec 31, running them on a made-up draft's files): `check_draft_live`, `check_draft_night`, `check_draft_board` and `check_prospects` type picks into the board, so from the first real pick GitHub's daily run would have been red on all four and hidden a real fault. Since then `prices.mjs` runs them on a saved board (`tests/site/fixtures/board-2027`, `BOARD`) once the class has a real pick; all of them pass on the practice draft's files. **Save it again (`node tests/site/prices.mjs board`) after step 5's rebuild and by April 28;** `check_prices.mjs` goes red if the saved one isn't built like the day's files.

## Struck: the work on the old models (owner, Dec 30 2026)
The owner: "Yes. Drop January work on the old models. Everything will be switched over to 2.0". None of these runs. The plans stay in the repo as they were filed.
| Item | Why it can go |
|---|---|
| The switch of the old models to Years 1-3, `labels.py`, `p04_lab.py` | 2.0 has its own label on both pages. Neither script was ever written |
| R30's tiers, the 15+ cap for backs, R64's check by era, the move to best two seasons (runbook 16) | For the old odds. 2.0 already is best two, with tiers of its own |
| Challenger M, its gate and its 2024 tripwire | It replaces the old rookie-year odds, which 2.0 replaces. The Hold card moves to 2.0 with the rest (step 5, item 6), so nothing waits for M |
| The shared Year 2-3 update (`y2_shared`) | It would improve the old update. That one keeps running as it is for second- and third-year men (below); nobody works on it |
| The Hold card's rookie-odds test (`hold_read/ROOKIE_PLAN.md`) | Written for M's odds. Asking it of the 2.0 odds would be a new plan |
| WR EPA (JANUARY_SPEC) | It challenges the old receiver odds. Asking it of Prospects 2.0 would be a new look with its own plan |
| J17, J13, J7's old rule, the garbage-free shares, P1 / R4 / R2, J64 | Closed or recommended closed already (section 14) |

**What 2.0 has nothing for: second- and third-year players.** Rookies 2.0's odds stop moving after the rookie year. J88 tried to carry them on through Years 2 and 3 and didn't pass (better odds, a worse order of receivers). Until something does, the old update goes on for those men (73 in Year 2, 63 in
Year 3 on Dec 30), labeled as the old question. So `y2_model.py`, `y2_stage2.py`, the old models under them and their weekly jobs keep running after the switch. The owner was told Dec 30.

## New since the lists were written
- **J83, the rest-of-season model's first season.** `scripts/proj/ros_model.py` learns from 2016 (N195) and no reason is on file. The files it reads exist from 2011, and rule 5 asks for every season. Test: from 2011 against from
  2016, the same form, each season predicted from earlier ones, 2018-2026. File it before the refit.

## What the practice run found
| Found | Done |
|---|---|
| Step 1c stopped every time once the season was over. GitHub's own copy of it (`proj-leakage.yml`, on any push that touches the projections) would have gone red from Jan 11 | Mended, for a full folder and for an empty one as GitHub has |
| Nothing could open the class of 2024 for its three locked tests | `open_2024.py` |
| Three of those tests were only on this Mac, on branches nobody would have merged | Merged into `january-merge` |
| Five scripts crash at the very end if OUT is a folder: it has to be a file name | Said in the runbook |
| `scripts/predraft/labels.py` and `p04_lab.py` don't exist, though CLAUDE.md's checklist runs them | This plan |
| J64's first step needs a file (`wk_page.pkl`) that isn't on this Mac | Closed: "Struck" |
| The second build for Rookies 2.0 is for the old odds | Step 5, item 4 |
| Runbook steps 4 and 14 ran two scripts with 2022-2025 written into them: they would have run, said something, and never read 2026 | 4 out, 14 the owner's call: step 4.2 |

**Practised later that day:** J67's self-test and its dry run on 2022-2025 (equals the figure on record, -0.0123 on 23,144 player-games), and `jan_oneqb.py --dry` on the class of 2023 (-24.7 against -23.1 on record, with fewer draws there).

**Not practised:** J33 (it downloads), J7, J64's second part, `winter_types.py --jan` (it needs 2026's finished leagues), the v3 exams' grading, and every refit in
step 4.3 (step 5's was, on Dec 31). The practice season was made up, so a surprise in the real files (a new column, a game moved) is still possible.

## Where I'd look hardest for my own error
1. **What was struck.** I read each plan for what it feeds; a page I missed that still reads an old file would be left with a stale number. Step 5, item 5 is a search of the code for the file names, not a reading of every line.
2. **The order in step 3.** I put the tests that can change a page first. If one of them prints something about the class as a whole, it is seen before the later ones run.
3. **Thursday Jan 14** is my judgement for "final". The league's corrections usually come midweek; nothing in the repo records when nflverse has them.
4. **The count of looks** in step 0 is mine, from each plan's own words. A plan that calls a question a "check" isn't in it.
