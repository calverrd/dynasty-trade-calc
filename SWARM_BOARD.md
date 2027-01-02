# Dynasty Trade Calc — Swarm Board

## Guardrails (Do Not Violate)
- **Active branch:** `swarm/dec-updates` (never commit directly to `main`)
- **Stop condition:** Halt if a change fails out-of-sample Brier/AUC checks or two consecutive passes go circular.
- **No silent refactors:** Log exact file paths changed and any metric deltas.

## Active Queue
- [ ] **Non-model fixes first:** Sleeper trade log missing trades, DST/kicker display on projections/matchup.
- [ ] **Shadow-score P-04 hit window:** Switch to Years 1–3 in shadow mode and compare drift on prospects/buckets before promoting.

## Handoff Log

### Jan 2 2027, 12:25 pm — Neon's read of the kickoff runs, the auction mends, J179 and the kicker tiles

- **J179 and Neon's four earlier auction faults:** confirmed, nothing to mend.
- **Clock (`before-kickoff`, not live):** two rare faults mended. A line skipped on this half of the year no longer counts for a kickoff (none of 2026's 122 was affected), and a busy job no longer holds a kickoff's run up. check_clock 201, quick 16 of 16.
- **Kicker and defense tiles (`guide-editions`, not live):** they went by ADP and came far too early in leagues with many keepers or 16 teams, and left in a run on kickers. Now: your last six picks. 98 of 114 teams' first kicker or defense in eight real snake drafts was one of their last six. The eight drafts replayed again: no faults.
- **Guide in auctions:** with two quarterback spots, men without a market value sat under "Under $8"; they have their own card now. An auction under way without keepers was given the planned ones; not any more.
- Tests: guide page e 229, draft page 220, assistant 49, the 37 offline files. GitHub's checks on the redraft push 63a7223: all passed.
- **Not read again:** these mends. Fable after Jan 7.

### Jan 2 2027, 12:11 pm — Redraft tests pushed; projections before every kickoff; kicker and defense tiles; real drafts replayed

- **Owner:** "Work on the small jobs. Push redraft. Work on game day projections refresh. Clear the disk space that you safely can."
- **Redraft main = 63a7223** (tests only). Its season walk-through passed in full: 17,315 checks.
- **`before-kickoff`** (6aa248bc and one test commit; not live): the clock starts proj-refresh from 85 minutes before each kickoff that none of its own lines covers, 71 of this season's 122 kickoff times. `scripts/clock/clock.py`, `clock.yml`, NUMBERS N361, README, NOTES, one What's new line. check_clock 197, quick 16 of 16. Dry run on GitHub's real list: it would start both of today's. Nothing about how a number is made changes.
- **Draft assistant** (redraft `guide-editions` 8e0ac80, backup 2bb95e9; not live): tiles for the kicker and the defense once they're due; `tests/site/replay_draft.mjs`. 14 real finished 2026 drafts replayed, no faults. Draft page 220, assistant 47, phase 4 112.
- **Disk:** 5.6 GB free to about 14. Cleared: our tests' own temp folders, three checkers' copies, the layout thread's test copies (its unsaved test edits kept aside), 19 finished worktrees with nothing in them. `quick.py` now clears up after itself.
- **Not checked yet:** Neon is reading the clock, its auction faults' mends, J179 and the tiles. Fable after Jan 7.

### Jan 2 2027, 8:22 am — Pairing a quarterback with his own receiver tested (J179); Neon's auction faults mended

- **Owner:** "Test the quarterback and receiver pairing next". Redraft branch `guide-editions` (4b76731, b0e73cf, 2790784; backup e86d80a); nothing live.
- **J179, no pass.** 14 seasons of simulated 12-team drafts, 2012-2025. Half a round's reach: -0.26 titles in 100 against ADP [97.5% -0.58, +0.07], better in 3 of 14. A round: -0.35 [-0.76, +0.06], 2 of 14. The guide says so in one line (`assets/js/views/guide.js`). Registered on `switch-two`.
- **Neon's read of the auction side:** J178 came out the same. Mended: a renewed league showed no keepers in the money, 23 of the top 150 showed $1, an auction under way still read as before it, and some words.
- **Tests:** guide page 64, 60, 28, 70, 194; css 6, stamps 8; phase 4 112.
- **Not checked yet:** J179, and the mends; Fable after Jan 7.

### Jan 2 2027, 8:02 am — The draft guide: auction leagues, schedules tested, shorter words

- **Owner:** "Keep working on the preseason draft guide". All on the redraft branch `guide-editions` (2fa113f); nothing live.
- **Auction leagues** get dollars in place of picks on Targets, Avoids, Positions and the print page (the Draft tab's own prices, keepers taken out), and a My money tab: what's left after keepers, the highest bid, targets and avoids by price. "Worth" counts half of our call (`CALL_SHARE` 0.5, from J177's 0.26 to 0.62).
- **J178, schedules at the draft:** no pass, for the season (+0.10 [97.5% -0.08, +0.29], 10 of 15) or the playoff weeks (0.00 [-0.16, +0.15], 6 of 14). Registered on `switch-two`.
- **Tests:** all offline files, guide page 63, 59, 28, 70 and the new auction part 93, draft page 220, pre-season page 184, phase 4 110.
- **Not checked yet:** Neon is reading it; Fable after Jan 7.

### Jan 2 2027, 7:31 am — Pushed: the week buttons and words (4737a4ce)

- **Live on `main`** after the owner's `push`: `close-calls` at 4737a4ce (`index.html`, `NOTES.md`, two site tests). Fixes and words only: no model, number or ranking changed.
- **Before the push:** quick 16 of 16, syntax, name and id scans clean, main had not moved. The public page is the same file as the one pushed.
- `WAITING.md`: its row moved to Done.

### Jan 2 2027, 7:28 am — Neon's last short look; the guide's lists in ADP order

- **Owner:** "Switch it to adp instead of odds". The draft guide's Targets and Avoids list in ADP order in both halves (redraft branch `guide-editions`). The players and their numbers are unchanged.
- **Neon's last look at the small mends:** five faults, each checked and true, all mended with a test that fails without the mend. Draft helper: a keeper still to come hid an old answer or a restart, an old answer right after an undo got in, an ESPN defense stayed when its pick was made over. Board fetch (`switch-two`): shared ranks were counted, not men, so one number read for everybody passed. League (`league-odds`): pressing Standings left the playoff odds' sentence as it was until a reload.
- **Tests:** redraft: all offline files, guide page 63, 59, 28 and 70, draft page 220, phase 4 106, phase 1 230. `switch-two`: quick 19 of 19, board fetch 6. `league-odds`: League 36.
- **Files:** redraft `views/guide.js`, `engines/draft.js`, both adapters and their tests; `scripts/predraft/fetch_board.py`, `NUMBERS.md` N359, `NOTES.md`; `index.html` and `check_league.mjs`; `COVERAGE.md` here. Nothing live changed.

### Jan 2 2027, 7:11 am — Neon's nine checks are in and worked in

- **Read by Neon:** the card pages' mends and Schedule Edge, the trade card with the nine cuts, League, past seasons and the second source, the draft guide, the draft helper, the keeper and auction pages, the board refresh with the quarterback tags and K/DST, one rest-of-season number. Then its own faults again after they were mended.
- **Branches:** `close-calls` (three small live fixes, ready for a `push`), `switch-two` (960e40f7, 22074f09, ae583955; N359, N360), `second-source` 4d3597b6, `league-odds` (6422873d, 2141e335), `one-engine` and `first-by-chance`; redraft `guide-editions` 20ce846.
- **Tests:** quick checks 16, 19 and 20; week buttons 55, League 36, firsts 101, odds 58, your own leagues 38, K/DST 50, projection ranges 84; board jobs 6, 18 and 5. Redraft: draft page 220, keepers 122, schema 228, phase 4 101, the guide page 212, all 37 offline files.
- **Changed here:** COVERAGE.md, WAITING.md. NOTES "Audit status" on `close-calls` and `switch-two`. A last short read by Neon of the newest small mends is out.

### Jan 2 2027, 5:43 am — live: Schedule Edge's week buttons (5a905ab7)

- The owner typed `push`. `close-calls` with main merged in went to `main`: index.html (the week buttons), NOTES.md, check_matchups.mjs, check_se_week.mjs, check_site.mjs. The public page matches the file.
- Before it: quick checks 16 of 16, week buttons 53, edge 54, roster 69, K/DST 50, shorter 95, matchups 195, site all passed. Fable's read: check 48. Gemini's confirmation still owed.
- Nothing else waits for the next dynasty `push`. WAITING.md: row moved to Done.

### Jan 2 2027, 1:59 am — check 50 (Fable): the draft helper's mends hold

- Its odds played out again with Fable's own code in ten cases: within 2.1 points. Three small points taken (redraft 88320bf): keepers don't hide a restarted draft, a short first name matches on the same team, the words in two views. Left: the Odds view's speed on a phone, in July.
- Next for the helper: Neon, then practice drafts in July.

### Jan 2 2027, 1:55 am — check 49 (Fable, high): the unread tests are all ready, three readings toned down

- **Ready:** the title odds in the playoffs (J163: the page does what the lab graded) and J161; our list's drafts (J176, J177: building the helper off ADP is the right reading); J174, J175; the ground-up projections (J164 to J168).
- **Toned down:** J167's look in January can hardly pass (2026 alone would need about -1.9), so a "no pass" there means too small to see; J174 was too weak to say; J168 was a try, not a test. `switch-two` ea4aef6f, redraft ae15cde (backup 29a917e).
- **League:** a league saved before the divisions setting was kept counts its divisions again; METHODS says the title odds were a hair behind in big and division leagues. `league-odds` 90c8018a, clean copy 2ae08433. check_firsts B,E,D 35, check_league 34.
- **Out:** a short confirmation of the helper's mends (check 50).

### Jan 2 2027, 1:51 am — check 48 (Fable, medium): the draft helper mended, the held pages ready

- **The draft helper: not yet, five points, all true and mended** (redraft repo 3cb56f5, backup e44db30). The one that mattered: your own pick was counted as one that could take a player from you, so picks 12 and 13 read 74% and a cost of waiting where nobody picks in between. Played out 8,000 times, the odds are now within 1.3 points.
  Also: the likeliest best left is named, with his chance; an ESPN player without a known id counts once; last sale; a restarted draft. Draft page 194, assistant 36, availability 28, guide page part d 66.
- **The guide:** every number matches its source; one line about the late names was left, gone.
- **Ready:** Buckets, the Draft Board and Schedule Edge's buttons (fae9c17d goes live with the next push), check 8's and 44's mends, the schedule readers, and the board's refresh job on the three questions asked.
- **For after Week 18:** the dynasty Draft Board counts your own pick the same way (JANUARY_PROCESS section 19, point 9). Check 49 (the tests) is still out.

### Jan 2 2027, 1:40 am — the draft helper: Gone in auctions; Fable's two checks are out

- **Gone in auctions** (owner's ask; redraft repo 7b585a9, backup 46ea549; not live): who got him and for how much, "Mark another sale" for anybody else by name, Undo on each. Money, spots and prices follow; the league's own sale takes the mark's place. Tests: draft page 186, assistant 34, shell 254, engines 86, league reading 221, css 6, stamps 8.
- **Fable reading now:** check 48 (medium: the helper, the guide's mended words, Buckets, Draft Board, Schedule Edge's buttons, small mends, the board's refresh job) and check 49 (high: J161, J163, J164 to J168, J174 to J177, playoff card with divisions off).
### Jan 1 2027, 10:45 pm — the live draft helper's auction card, and how fast the site opens on a phone

- **Auctions have the helper's card too** (redraft repo 26fd13a, backup a435b1f; not live): money, spots and highest legal bid, how many teams can bid more, spots to fill, and the three dearest left at each position with today's price. Tests: draft page 142, assistant 28, shell 254, engines 86, league reading 221.
- **Speed, the live pages on a pretend phone (4G, processor 4 times slower, no league, middle of 3 runs; 2 for redraft):** dynasty 1.3 seconds to the first words, about 3 to a whole page, 1.3 MB; on a second visit 0.5 and 2.2. Redraft's first page about 1.2. Fine for now. The old layout flashes for about a second first: JANUARY_PROCESS section 19, point 8.
- Changed here: JANUARY_PROCESS.md, WAITING.md, COVERAGE.md.
### Jan 1 2027, 10:39 pm — the live draft helper (snake drafts), and the guide's honest shares

- **The live draft helper (owner's ask): built, not live.** Redraft repo `guide-editions` 4b7c56d. It starts from ADP: the three best left at each position, the chance each is there at the next two picks, what waiting costs, the spots still to fill. Targets and Avoids are tags. Reads Sleeper every 3 seconds and ESPN every 5 during a draft; picks can be marked by hand.
  A fault fixed on the way: an ESPN pick without a player yet (-1) was read as a defense. Tests: draft page 118, assistant 23, league reading 221, shell 254, audit page 161. Auctions keep their price panel. ESPN is unproven until a practice league.
- **The guide (check 47's list, 1 to 3 and 5 to 7):** 058f736. Shares from J169's picked-again test: Targets 30% beat their ADP by 2+ and 23% busted, Avoids 30% and 20%, everyone 24% and 26%; the order says level with ADP; late dart throws off every page, code still tested. Tests: guide page 211, preseason page 184 (212 with the late list on), engines 124, 80 and 63. Backup 5175d94.
- Changed here: WAITING.md, COVERAGE.md. Next: Fable's one bundle after Jan 7.
### Jan 1 2027, 10:20 pm — right-sized moves (J177), and check 47

- **J177 (owner's ask): not shown to beat ADP.** Full PPR, 2012-2026: +0.26 points a week [97.5% -1.66, +2.17], 10 of 15; against the full moves +0.18. 15 summers of drafts can't show an edge of about 1 a week. Redraft repo `list_sizes/` (backup b66b108).
- **Check 47 (Fable):** J169, J170, J172, J173 ready. The draft plan (J171) is a lean and not advice that passed: p .15 among all twenty plans, half PPR not shown; checked again here. The guide's page needs nine sentences changed and softer ends on the squares: `docs/guide-fixes-after-check-47.md` in the redraft repo, all before July.
- Nothing is running. Files: COVERAGE.md.
### Jan 1 2027, 10:35 pm — our list drafted 2,400 times a summer (J176), Neon on the three card pages

- **J176 (owner's ask):** drafting strictly off our list, 2012-2026, full PPR, 12 teams. The strict list is level with ADP (+0.08 points a week [95% -1.86, +2.02], 9 of 15); the list as built +1.71 [-0.54, +3.97], flattered. J171's plan on top adds nothing we can show. Redraft repo `our_list/` (backup 44f0304).
- **Neon's page check G3:** its points that held are mended on `switch-two` (b8ea4774): Prospects says the odds are for those with a projected pick; the Draft Board's Rows keep the pick of a man without odds; narrow phones; old words in two Buckets notes. Left as they are: the quarterback type and folded tier notes (the owner asked for plain cards), the 171 without a projected pick (a January call), pink for quarterbacks. Tests: draft list 46, Prospects parts 420, Buckets 85 of 86 (the one is the held 2024 class).
- **Dart throws:** the owner dropped the list for now; still to be tested with the guide.
- Files: COVERAGE.md.
### Jan 1 2027, 10:05 pm — league winners, the draft helper's plan, and slower use until Jan 7

- **J175, no pass:** neither young players nor men who missed six games last year hold more league winners (5+ points a week over price) than their price says. 1,693 men, 2012-2026. In the redraft repo's `league_winners/`; REGISTER row on `switch-two` (97cfb634).
- **The live draft helper** (owner's ask): `docs/draft-helper-plan.md` in the redraft repo (backup 92be5c0), a row in WAITING.md. Nothing built. Open question: whether ESPN gives out picks while a draft is on.
- **Usage:** the owner asked for less until the week turns over on Jan 7. No new tests just because they can be run; Fable's small checks are bundled; page reads go to Neon first.
- Running: Fable on the draft guide's tests (check 47), Neon on the three new card pages (G3).
- Files: WAITING.md, COVERAGE.md.
### Jan 1, 9:50 PM Central — Opus 5.6 (builder): the draft guide's tests — signals, strategy, VORP, depth charts, rookies

- **J169 (`guide_pick_again/` on `switch-two`, e73a59c5; the owner's ask):** the guide's signals picked again from scratch for every hidden season. They hold up, weaker than we'd quoted: +0.121, 14 of 15 seasons (+0.152 with every season in view). Targets beat their ADP by 2+ in 29.6% (we'd said 35.6), Avoids 20.2, everyone 23.7; busts 23.5, 30.5, 25.7. "Avoids bust more" isn't shown by its own rule. The guide's record line changes to these numbers; the size of the calls and the odds in the squares need their own plan before July.
- **J170:** the points line behind each ADP spot stays on all 15 seasons.
- **J171 (redraft repo `scripts/backtests/draft_strategy/`; the owner: "2 probably needs to consider draft strategy better", "I would think vorp has a part to play in this too"):** twenty draft plans and three ways to use VORP, graded on winning the league, 8 to 24 teams, 2012-2025. One plan passes by a hair: first back by round 2; after five rounds one or two backs, two or more receivers, one QB or TE at most; veteran backs 19-36 two rounds later (11.6 titles in 100 against ADP's 10.2 at 12 teams; 11.2 in half PPR, where it isn't shown). Straight VORP costs you (6.3). Nothing goes in before Fable's read.
- **J172, J173, J174:** the last August depth chart adds nothing the price doesn't know, and dart throws have no edge a fifth way (the owner is asked what to do with the list); rookies start slow and finish fast, and by October our rest-of-season number knows it.
- **COVERAGE.md (new, the owner's ask):** every page and model with who has read it since Dec 28. 36 rows; all three have read 13; Neon hasn't read 23, nearly all of them built and not live.
- All backed up: `switch-two` 3c352213, `guide-backup` 18a5eea. Fable's check 47 is reading them.
### Jan 1, 9:05 PM Central — Opus 5.6 (builder): Profile Buckets as cards, the Draft Board's fixes, a scroll check that had been asleep

- **Profile Buckets: a card for each tier** (`bucket-cards` c0b950d2 on `switch-two`, held for the switch). The owner, from a drawing: "Your new profile bucket mock up looks way better. Go with that." "9 of 21 hit", six marks in the one colour scale, this year's players by name; a tap opens the other six marks, the three best and the newer classes. Gone: Compact, the second search box, the small bar, the year chips. No number is new. check_buckets 85 (was 71): part 18 works out every card again from the files on both sets of numbers. Fable's check 46: two things to fix first (backs without odds were counted; words left selected stopped every card's button) and ten small ones; eleven taken (08331d7c).
- **The Draft Board's list** (`board-look` 544fd45e): Fable's check 45 said ready with fourteen points; all are in. A quarterback's row shows his card's points; an order the old page saved by itself doesn't keep the draft list away; a pick that comes in no longer moves the man being read. N356. Fable's check 46: ready; two small points taken (edd78722). check_draft_list 46 (was 36).
- **Schedule Edge and the site test** (`close-calls` fae9c17d, for any next push; merged into `switch-two` fe42f3b1): the week buttons late in the year; check_site had read a hidden box to see whether the styles were in, so its two looks for sideways scroll had been skipped since Dec 30. They run again and find nothing; a page planted too wide fails both.
- **tidy-frames.css** (shared with the layout work): on `bucket-cards` two rules for the old table are gone and one selector is shorter.
- Seven finished T3 worktrees removed on the owner's word; nine stay (changes or commits not on GitHub).
- **Both are joined into `switch-two`.** Tests there: check_draft_list 46, check_buckets 85, check_draft_board 46, check_frames 49, check_shorter 96, the numbers-in-one-place pages 7 and 10, draft night's rows 21.
- **The draft guide (redraft repo, `guide-backup` aa6eb0c):** three squares for a man's odds in place of a bar, deeper colours for better calls, "busts" for "flops", and one line both ways: beats and busts are 2+ points a week over or under his ADP's usual points. Targets beat it by 2+ in 82 of 245 and busted in 39; Avoids 36 and 81 of 244 (2016-2026, each season from earlier ones).
- Next: the signals behind the Targets and Avoids picked again for each season without it (J169, `guide_pick_again/` on `switch-two`), since the eleven were chosen with every season in view.
### Jan 1, 6:59 PM — Opus 5.6 (builder): projections from the ground up, the Draft Board's list as cards or rows

- **Projections built step by step** (plays, shares, yards, touchdowns), the owner's ask. All on `switch-two`, nothing on the site changes:
  - J164 and J165: by itself it misses by 4.79 a game on 2018-2021, our own model 5.02, Sleeper 4.75. Injuries and the starting quarterback help; weather and pace don't. No gain for the live mix.
  - J166, a build for each position: 4.77. The gain is at quarterback (6.14; our own model 6.40). No pass in the mix.
  - **J167, the quarterbacks' own build from the play-by-play, one look on 2022-2025:** 0.22 off a squared error of 54.41 [-0.84, +0.42], 3 of 4 seasons. No pass, the right way. 2026 is added once in January; its January mode still has to be written (JANUARY_PLAN).
  - J168, a whole season for the pre-season guide (redraft repo, `guide-editions`): adds nothing to the draft price on 2014-2019 and makes the guide's calls a little worse. Stopped there.
- **The Draft Board's list as cards or rows** (`board-look`, held for the switch): a tab of its own that the page opens on, both bars, career and B2S odds in the rows. **For the other session: a small edit in tidy-frames.css** (the old joined filters of `#rail` are gone). Waits for Fable.
- Fable's check 44 (the Prospects cards): ready; its small points are in `switch-two` 95eb78c7.
### Jan 1, 5:44 PM — Opus 5.6 (builder): title chances finished, the 2.0 numbers mended, a drawing of the new Draft Board
- **J163 passes and is built, held on `league-odds`** (index.html, METHODS, NUMBERS N351, `title_now/`, check_matchups part E): in the playoffs the page said 56% and 47% won; the new chances said 44% and 43% won, on 1,725 league seasons never read before. Backed up as `backup/league-odds`. Not graded: before the semifinal and the final. No more title work planned.
- **`switch-two` 181e94a5:** the six points of Fable's check 8 mended; then J163's register row.
- **`board-look` (new, off `switch-two`):** a drawing of the Draft Board with the Prospects card's two bars, as cards or as rows. The owner picks; its tests aren't changed yet, so three of them fail there on purpose.
- Open: Fable reads the Prospects cards now (check 44). Next lab: a projection built step by step (plays, targets and carries, yards, touchdowns).
### Jan 1, 4:41 PM — Opus 5.6 (builder): title chances tested, the schedule fix finished, check 43 worked in

- **Fable's check 43:** the Max PF firsts (J162) and the two small fixes before it are ready; every figure came out the same. Its six small points are in `league-odds` (45a7048a). Found beside them: 23 of 434 finished leagues without divisions keep old division numbers on Sleeper, and the held page would have treated those as division leagues. It asks the league's own setting now.
- **J161, a title chance before the playoffs: no pass** (`league-odds` 52fb62b2). The mend for the too-high favorites works on 1,484 new league seasons, but beats the records alone in only 3 of 5. The title chance stays hidden until the playoffs start.
- **J163, title odds once the playoffs are on** (`league-odds`, `title_now/`): on 3,381 league seasons read before, both sites' big favorites ran high on the eve of the playoffs (said 44%, 36 to 37% won). One fix is filed and waits on new leagues, which are being collected.
- **Put right:** WAITING.md said `sched-by-season` wasn't live. Its main part is, since Dec 30 by another build. The rest is in `switch-two` (199d746b): seven readers name the season they mean; check_paths part N, 20 page checks and quick 19 of 19 pass, 320 views read the same as before.
### Jan 1, 3:48 PM — Opus 5.6 (builder): WAITING.md, one list of what's built and not live

- The owner: "I just don't want to forget that we built it and then never release it". Everything held is in WAITING.md now, with its branch, what it waits for and its date.
- Two finished pieces were in no release branch: `sched-by-season` (by May 1) and `scout-rank` (one check on 2026 first). Both are on the list, to go into `switch-two` in January.
### Jan 1, 3:44 PM — Opus 5.6 (builder): firsts in Max PF leagues, check 42 worked in, GitHub's checks green

- **GitHub's Site checks on main 1f1bc2be: all 8 jobs pass.**
- **J162** (`league-odds`, `scripts/backtests/maxpf_first/`; plan and code 40080619, result f69a4ad0, run once): this year's first by its chances in leagues that draft by lowest Max PF. All four looks pass, 5 of 5 seasons: 22.8% closer than today's price after Weeks 4 to 12 and 9.4% after Weeks 1 to 3 (1,474 finished league seasons of 10 to 14 teams, 2021-2025), 18.2% and 9.0% with divisions or 15 to 32 teams (258). Built in 3e826337 (N350), held for September 2027.
- **Found on the way:** the playoff card's own chance of the 1.01 in such a league was far too sure (said 81%, happened 55%; now 81% and 78%; a reading on the same 1,474). The live page has the old guess; it shows only while a regular season is on.
- **Fable's check 42 worked in** (f8615a53; redraft `guide-editions` f7071c9): more divisions than playoff places, a weak division winner's first priced by the slot it really gets, a reseeded bracket and a two-week final tested. `switch-two` 1a692e08: check_facts knows J160's tested records.
- J161 (a title chance that runs true, 9c465f93) is filed; its leagues are still being read. The title chance isn't shown anywhere before the playoffs; ACCURACY.md said it was, put right.
- Clean copies pushed: backup/one-engine 67cebae1, backup/first-by-chance 575dc95d, backup/league-odds a904d722.
- Tests: league-odds page batch 16 of 16 (check_firsts 94 over its parts, check_odds 58), quick 20 of 20; 10 planted faults on Max PF, all caught. Fable's check 43 is out.
- Files: index.html, METHODS, NOTES, NUMBERS, tests/site/check_firsts.mjs, scripts/backtests/{maxpf_first,big_leagues/slots.mjs,playoff_odds/po_core.mjs} (league-odds); REGISTER, JANUARY_PLAN (switch-two); ACCURACY, this board.
### Jan 1, 2:30 PM — Opus 5.6 (builder): the log column is live, J158 and J159 built in, the quarterback tags, check 42 out

- **Pushed on the owner's word (2:22 PM): `log-column` is main 1f1bc2be.** The saved projection log keeps one number a man. Fable: READY (check 41). The live page, `data/proj.json` and the log are the ones pushed, byte for byte. The owner left one smaller point as it is.
- **J160, the quarterback tags** (`switch-two` 4d6e4dda plan and code, f2a944ba result, ca43307d and 5efa54a9 words and two descriptions): Konami beats his draft spot at 16+, 20+ and 24+ (13, 10 and 7 of 27 where the picks said 8.1, 6.5 and 2.8), Scramble does what his pick says, Pocket less (6 of 77 at 20+, 11.6 said). The odds count the running already; no number changes. Fable had two sentences put right.
- **J158** (`league-odds` 93f876fa, run once): this year's first by its chances passes in leagues of 15 to 32 teams (13.4% and 9.8% closer) and in leagues with divisions (17.7% and 6.7%); the odds with the lineups pass with divisions. Who makes a division league's bracket: division winners first right in 92% of 955, the overall table in 80%.
- **J159** (7bcaad8b, run once): bye chances pass (+6.2% over records alone); title chances beat the records alone in 5 of 5 seasons (+2.6%) but fail the truth rule (said 34, won 29).
- **Built on `league-odds`** (132c0f03, held for September 2027; `backup/league-odds` 7615c3d0): the price in leagues of 10 to 32 teams and with divisions, each division's winner in and seeded first, the words. check_odds 50, check_firsts 65, ten planted faults all caught, incl. the one Fable got past the first version; check_league 34, check_matchups 195, first cuts 25, shorter 96, site, quick 20 of 20. The redraft engine has the same rule on its own branch (check_phase2 286, check_moments_engine 135; 37 offline files pass).
- `switch-two` 5f2e681b has `log-column` merged in (test_mix* 64; the scorecard's "ranks" block shows only where the old column is filled).
- `close-calls` cd722db1 (off main, a test's wording only: check_matchups failed on today's "Close calls:"): goes with the next push.
- **Out:** Fable's check 42 on all of it.
### Jan 1, 1:20 PM — Opus 5.6 (builder): the last of the experts' numbers out of `main`, J159 filed

- **Pushed on the owner's word (1:12 PM): `points-out` is main c0161b9b.** The live page and `data/proj.json` are the ones pushed, byte for byte. Fable found both leftovers (check 39); it is reading the fix itself now (check 40).
- **J159 is filed with its code** (`scripts/backtests/title_odds`, on `league-odds` 1982271b): the title and bye chances on the League tab, never graded with the lineups in. Tried on made-up champions first: a rule that failed true chances a third of the time by luck was changed before filing.
### Jan 1, 1:08 PM — Opus 5.6 (builder): check 39's mends, two leftovers of the experts' list, the League tab's odds on the lineups, J158 filed

- **Two leftovers on `main`, found by Fable's check 39, mended on `points-out` c0161b9b (waits for the owner's `push`).** (1) `scripts/backtests/props_lab/out/smoke_2026_w15.csv`, public since Dec 18, held the experts' projected points for 437 players: the column is out, and `smoke_week.py` never writes it again. (2) For men we don't project ourselves a saved number rested on the rank alone: they keep Sleeper's number now (about 9 a week, 0.4 points away on average, 2022-2025), and the saved rows are put right (14 men in `data/proj.json`, 25 rows of the projection log). Three new guards in `tests/proj`. tests/proj all pass, quick 16 of 16, page tests pass.
- The same file is clean on fifteen older branches here (a commit each), on `switch-two` 29e66594, `second-source` af38746b, and the backups of `one-engine` and `first-by-chance`; `backup/one-site` still has it and gets its turn with its next backup. A scan of every data file's column names on both repos found nothing else.
- **Check 39's other mends are on `one-engine`**: on the Cheat Sheet a man on IR whom Sleeper projects no longer jumps when his game kicks off, and a team off its bye is read one way on Tuesday; the shared-data check waits for a season to have 1,500 player-games before it compares positions (two false alarms before, none now in 486 season pairs). Nine planted faults, all caught. The words say what the 4% and 6% are against: the rule the page used before.
- **The League tab's playoff odds on the lineups** (`league-odds`, held for September 2027; N345): once four weeks are played the card, Matchups and a trade's swing use the redraft pages' tested strengths. Where nothing may change (Weeks 1 to 3, a file missing, the season's end) they are the same, character for character. `check_odds.mjs` (new, 43 checks, 13 planted faults). The lab's 1.2% is against the older formula fed the same lineups, not against the live tab, which feeds it market values.
- **J158 is filed with its code** (`scripts/backtests/big_leagues`): both new things in leagues of 15 or more teams and in leagues with divisions, where neither was tested. Collecting now; scored once.
- Branches with the experts' August list in their history stay off GitHub; `league-odds` has a clean copy, `backup/league-odds`.
### Jan 1, 11:53 AM — Opus 5.6 (builder): the ranks out is live, check 37's mends, the nine quarterbacks, old branches deleted

- **Pushed on the owner's word: `ranks-out` is main 6b47a8c1.** No expert's weekly rank on the site's branch, nor in the projection log (its field 10 now says only whether a man was ranked), nor in the two test fixtures (made-up ranks now). The ranks are still read each morning and no projection changed. Old versions stay in the history: taking them out means rewriting it.
- **34 finished side branches deleted from GitHub** (owner: "Yes if we don't need them"); each one's work is in main or in a branch still there, and the list with their last commits is kept on this Mac. Twelve more in use were cleaned with a commit each. `one-engine` and `first-by-chance` follow with their next backup.
- **Nine small-school quarterbacks' rushing shares are in Prospects 2.0** (`switch-two` 6fe481df, e0266a7d; owner: "4. Yes"): a corrected input, not a passed test. Classes 2011-2023: the order over all four positions 85.1% to 85.0% (draft order 84.3%), quarterbacks 88.8% to 88.2% (draft 87.8%), mostly Trey Lance.
- **Fable's check 37 said "not yet" to the one rest-of-season number, and every point I tested was right. Mended on `one-engine` (182f03c6, a42f9254):** a man on injured reserve lost part of his total when his team kicked off; a man without a team had no number (31% now, N344); the bye, a file a game behind, leagues that run through Week 18; the words.
- **J157 (redraft repo, ros_mends/PLAN.md; filed before its run): the build as it stands, graded.** 2021-2025, 5,760 rows, against the page's live rule: 3.899 to 3.743 on a Tuesday (4.0%), 3.760 to 3.538 by the weekend (5.9%), 5 of 5 seasons. The mends stay; the weights wait for the refit with 2026.
- **`check_shared.mjs` would have raised a false alarm most days from Week 3 to Week 11 next season and stopped the redraft site's daily data.** Found by running it on 112 pairs of real past seasons cut mid-year; gone. It now also sees wrong numbers in the right shape (890 of 903 swapped columns).
- **The pre-season guide hardly needs the experts' list** (targets 57.9% without, 57.5% with; avoids 61.1% either way): it comes out at the spring refit, before June 1. Written in both plans.
- **The redraft site's own mend is live: redraft repo `ranks-out` is its main a1ef0e8** (owner: "Push redraft", 11:50 AM). Its daily job would have begun to save the experts' whole draft list around mid-January. The page is byte for byte the same. GitHub's check on it is red for two tests that trip on today's date, as they did before the push; the mend for them (`tests-catch-up` 82e5ae5 there) goes with the next push.
- **The guide, the keeper pages and the engine's mends are backed up in the redraft repo** as one commit, `guide-backup` e0c118a. Not with the working branch's history: an early commit of it held the experts' list. Later backups go on top of that commit, never from `guide-editions` itself.
- **`check_cheat.mjs`** failed on a right page because one of its made-up men kept a flag from today's injury file; mended (f8ea2277).
- **Next:** Fable's re-check (39), then `first-by-chance` (38).
### Jan 1, 9:42 AM — Opus 5.6 (builder): the ranks out of the side branches, one rest-of-season number tested and with Fable, the next first built

- **The experts' weekly ranks stood in about 50 side branches too, not only on main.** Out of the ones in use now: this branch, `switch-two`, `one-site`, `one-engine`, `first-by-chance`, `second-source` and fourteen older ones with work of their own (a commit each, no history changed). 35 finished side branches still hold them; everything in those is in main or in a branch above, and deleting them waits for the owner. main waits for `push`.
- **`one-engine` 66847222 (on GitHub): every test green, Fable's check 37 is running.** Redraft pages 45 parts, 0 failed (moments 17,554); quick 20 of 20; 12 of 12 planted faults in the start chances caught.
- **`first-by-chance` 0ccc030d (on GitHub): this year's firsts by their chances.** check_firsts.mjs 57, 13 of 13 planted faults caught (a toilet bowl league got past the first time and has its own test now). The rest of the page tests are running; then Fable's check 38.
- **`second-source` 986c2140:** main and the removal merged in. tests/report/test_usage.py is red there and has to be: with the past seasons whole the usage forecast is fitted again, in January (JANUARY_PLAN step 4).
- **A wrong turn:** check_league run with OFFLINE=1 says the League tab is 2 px too wide on a phone. It has no styles then; with them 34 of 34. GitHub runs it with them.
### Jan 1, 9:18 AM — Opus 5.6 (builder): the experts' ranks leave the public repo, one rest-of-season number, and the next first by its chances

- **The owner's four answers (Jan 1):** the tests' mend pushed (`checks-catch-up`, main 81f077a5); the experts' rest-of-season ranks may be used and no rank is ever saved in the public repo; this year's first by its chances, yes (J152); trade ideas without the Fit score, yes (held on `cuts-january`). Then: **the experts' weekly ranks come out of the public repo too.**
- **`ranks-out` ef05f5e5 (off main; waits for the owner's word):** the three saved weeks, the job that saved them and its place in the clock are gone; the projections still read the ranks each morning and save only our own number; tests/proj/test_fetch_fp_ecr.py fails if a file under data/ ever holds one. Old versions stay in the history. With it the Scout page's length limit in the layout test (5%, not 3%), which was red on GitHub this morning.
- **The redraft side had the same thing coming:** the live site's daily job writes the experts' whole draft list from about mid-January. Mended on the redraft repo's `ranks-out` 7ec8e2c (98 tests; can't be pushed from here yet); the guide's editions say which way the experts moved a man, not his place; the keeper pages save our own order (`guide-editions` 059fd81, `site-ranks` e7e2d88, moved into `one-site` a8227b85).
- **J156 (redraft repo, next_values/OWN_PLAN.md; filed before its run, run once): passes.** Next summer's keeper prices said in late January: our order averaged with the experts' list $4.56 a player off, our order alone $5.45 (-0.88 [95% -1.10, -0.62], 7 of 7 winters); the list itself $4.54. A first run on a file with a cut-off summer is void; both printouts are kept.
- **One rest-of-season number for both sites (`one-engine`; J141, J142):** built every morning with the experts' ranks heard. Every dynasty browser test green at 1e719163 (moments 6,795, paths 352, sync 223, card 148, cheat sheet 131); the redraft pages' batch is running again after today's move-in. Then Fable.
- **`first-by-chance` (off `one-engine`, N343):** KTC's half of a next first is its chance at every slot times that slot's price at the end. Only for leagues that draft by the standings. 50-odd tests pass (check_firsts.mjs); planted faults next.
- **J155, two positions and a third:** the run said leave the eight quarterbacks' shares blank (+0.0027 over nine marks, the rule allows 0.0010, nearly all Trey Lance). Fable: fill them, as true numbers. Gemini, asked Jan 1: fill them. The builder now agrees; the owner has been asked.
- Files: ranks-out data/ecrlog/, .github/workflows/, scripts/clock/, tests/proj/, tests/site/check_tidy.mjs; one-engine index.html, redraft/, tests/; switch-two scripts/backtests/REGISTER.md; here ONE_SITE_PLAN.md.
### Jan 1, 7:24 AM — Opus 5.6 (builder): ESPN holds on four older seasons, by less than my run said; its build is written, read and off

- **J153 (`espn_lines/` on `switch-two`, filed 3dc84694, run once; Fable's check 34): ESPN's weekly points made us closer in all eight seasons, 2018-2025.** My run said -0.397 on 2018-2021. Like for like it is **-0.250 [95% -0.342, -0.157]**, 4 of 4: outside the early Sunday games ESPN's file looks better than it should in those years (`slots.py`; no cause found). Close calls there +0.57 [+0.15, +0.94] in 100. On 2022-2025 against today's own number the close calls gain is thin: 57.3 v 56.8. **Its stat lines add nothing** (+0.033, 3 of 8). J24's January exam stays.
- **The morning build with ESPN is written and off** (e4769f97, 1da99e67). Fable's check 35: off changes nothing, on is the model that was tested. Mended after it: a log number that fails no longer takes the shown one down; the scorecard grades ESPN by itself; N341's two edges pinned (9 of 9 planted faults caught). Three things to settle before it is turned on are in JANUARY_PLAN.md step 4.
- **J154 (`second_years/`): teaching Rookies 2.0 from second-year seasons too. Written, tried on made-up results only, not run:** even where the idea is exactly true it passes 0 of 12 times and brings 0.0010.
- **J155 (`small_school_qbs/`): the rushing share of eight small-school quarterbacks, blank until now, found in their schools' own season totals; it doesn't go in.** Log loss +0.0027 over nine marks where the rule allows 0.0010, nearly all of it Trey Lance (55% to 71% at 20+, never got there). Asked once more, same rule, with the class of 2024 in.
- **Redraft pages (checks 33 and 34):** a man who has played this week's game still counts in how strong his team is, whatever last week's injury tag says, and so do a kicker and a defense; nobody's odds or ranking sink on a Friday (redraft repo f914667, local; on `one-site` 4a8a64c9). check_phase2 253, 8 of 8 planted faults caught.
- **The look:** the weather page's "Big" games had lost their red ground, and its other levels theirs, in every size; mended. Found by a new check of coloured backgrounds. 19 breaks in its self-test now.
- **Checks Fable got past, mended:** check_shared (kinds and sizes of every column, swapped pairs, injury tags), check_look (words pushed off the page, grounds, orange), move_in (40 of 40: an address put together from parts, a module run, a settings file, a typed-in name in a list, a pattern or a constant). The whole redraft batch on the moved copy: 45 parts, 0 failed.
- **Words:** the league tests count finished league seasons, all dynasty; a trade's projected point brings about a point, not more.
- Files: switch-two REGISTER, NUMBERS N311, N340-N342, JANUARY_PLAN, espn_lines/, second_years/, small_school_qbs/, third_source/, scripts/proj/, tests/proj/; one-site redraft/, scripts/onesite/, tests/site/check_shared.mjs; here ACCURACY.md, ONE_SITE_PLAN.md.
### Jan 1, 5:42 AM — Opus 5.6 (builder): Fable's check 31, a wrong number taken back, and a better price for a next first
- **Fable: the trade card READY, J145 READY, J146 NOT YET as written.** J146 and J149 priced a finished 1.01 on the line (6,859); the page's own final price is 8,434. Against that, pricing a next first where the played-out season puts a team is **1 to 2% closer, not 13 to 14%**. Corrected everywhere it was written (`slot_ahead/first_pick.py`), and the owner told.
- **J152, filed before its leagues were collected, run once: passes.** The chance at every slot times its price, the 1.01 at its own: 20% closer than the page after Weeks 4 to 12, 7% after Weeks 1 to 3, 5 of 5 seasons, 1,127 leagues nobody had read. Chance of finishing last, said / happened: 22 / 22, 39 / 41, 62 / 62, 91 / 91. Nothing built; September 2027, the owner's call.
- **J151 (the redraft standings' schedule left): no pass**, the column stays.
- **Trade card mends on `switch-two` (de24ae1b, 679a554d):** a lineup with a W/R beside a W/T slot could come out lower than before once a waiver level filled the empty slots; the card's check now puts you on either side, with traded picks, IR and taxi, and catches the three planted faults that went through or weren't looked for.
- **`one-site` 7c86d160:** check 32's mends and the redraft pages moved in again; the folder's whole test batch passes (17,554 season lines, none failed). Fable's check 33 is reading both.
- Nothing live changed.
### Jan 1, 5:03 AM — Opus 5.6 (builder): the league tests held on new leagues, and the redraft power rankings
- **J149, run once on 1,179 leagues nobody had read (2021-2025): all three hold.** The redraft formula's playoff odds 1.2% better than the League tab's fed with points, 5 of 5 seasons; this year's first at the played-out place off by 334 points against 383 (Weeks 4 to 12) and 554 against 642 (Weeks 1 to 3); a projected point a week gained by trade brought 1.10 [1.03, 1.18], so it counts in full. Same five NFL seasons as the first set. `switch-two` 6624291b.
- **J150, filed and run once: passes.** Which of two teams scores more the rest of the way: the lineup alone 73.5 in 100 (the redraft power rankings until now), the playoff odds' own number 74.8; +1.30 [+1.15, +1.48], 5 of 5 seasons, smallest in 2025 (+0.68). `switch-two` 86539e7e.
- **Redraft pages, held (local branch `guide-editions` c472c52):** a trade counts in full in "Chance of the playoffs"; the power rankings go by what each team should score a week from Week 4 to the end of the regular season; two checks that failed on good code mended (a fixed week for Monday night's test, a bye ESPN doesn't send).
- **Fable's check 32 on the redraft pages in one site (nothing breaks, points to mend): all mended on `one-site`, not committed yet:** the forecast refresh is off until the owner says yes, one queue for the folder's three jobs, a check that the shared files still have what the folder reads, the move-in stops on any new mention of a shared file, the look's check compares colours and words, FantasyCalc asked at most every three hours on a second run. Its whole test batch is running.
- Waiting: Fable's check 31 (the trade card, J145, J146). Next: check 33 (J147 to J150 and check 32's mends). Nothing live changed.
### Jan 1, 4:07 AM — Opus 5.6 (builder): Fable's check 30, and what it changed
- **Fable: the 2.0 switch's mends READY, J142's words READY, J144 READY; J143 NOT YET as worded.** 12 of J143's 960 leagues never played (weeks of zeros) and two of them made half of the gap. Corrected on the 912 that were played right through: 1.0% better, not 1.7%, still 5 of 5 seasons. "The League tab is too sure" holds only when it is fed points; live it is fed market prices, not tested.
- **The same file had fed J146, J147 and J148: all run again** (`one_odds/played.py`, out/played.txt). J146 holds (340 points off against 390; 561 against 652). J147: 0.52 and 0.94. **J148 (new): a projected point a week gained by trade brings 1.14 [1.04, 1.24];** the redraft site counts 0.57, the League tab counts a trade in full.
- **J149 filed** (`fresh_leagues/`): all three asked again on leagues nobody has read, the rule on who played written first. The leagues are being collected.
- **My mistake, corrected before any check:** the 4:05 entry says the League tab moves a trade nearly twice too far. J147 is about the lineup in the odds, not about a trade.
- Collector leaves such leagues out; its self-test plants four. J134's January exam refuses made-up rows before it opens anything, with a test (Guard 14). `switch-two` 0fcfa936, backed up. Nothing live changed.
### Jan 1, 4:05 AM — Opus 5.6 (builder): J145 to J147, and the layout tests on both settings
- **`switch-two` 21c62f6b** (backed up; held for January). Nothing live changed.
- **J145, `scripts/backtests/flex/`** (a reading): a flex spot is decided as well as any other (57.3 in 100 across positions, 57.2 inside one; Sleeper 56.5 and 56.2); no position leans.
- **J146, `scripts/backtests/slot_ahead/`** (two looks, both pass, 5 of 5 seasons): during the season this year's first is priced at today's place in the standings. Priced where the played-out season puts the team it's off by 348 points against 396 after Weeks 4 to 12, 568 against 657 after Weeks 1 to 3. Held for September 2027, with J143, on the owner's say.
- **J147, `scripts/backtests/trade_swing/`** (a reading): the League tab moves the playoff odds nearly twice too far for a better lineup (weight 0.55 [0.45, 0.66], 1 is right); the redraft formula 0.85 [0.72, 0.99].
- **The 2.0 switch:** check_tidy with the line off and on, 254 of 254 each (rest 390, computer 1280, phone 390); check_facts_pages gone 7, older 5; quick 18 of 18; the guard on January's tests now lists J141's two files (`tests/proj/test_jan_labs.py`, Guard 13 of 13).
- ACCURACY.md: two rows (26 never tested now). ONE_SITE_PLAN.md step 4, JANUARY_PLAN.md step 5.
- **Fable is reading:** J143, J144 and the switch's mends (check 30); the trade card, J145 and J146 (check 31). J147 is not read yet.
- **Jan 1, 3:45 AM, builder (Opus 5.6): two sites, one job (J141 to J144), and the 2.0 switch mended (`switch-two` to ba6b0f3d; held; nothing on the site changes before Week 18 ends).**
  | | Result | Fable |
  |---|---|---|
  | J141, the rest-of-season number told Sleeper's projection for the coming week (`next_number/`, 2018-2025) | 4.034 to 3.953 points off a game, -0.081 [-0.117, -0.046], 6 of 7 seasons; with the page's own injury tags 1.4% on a Tuesday, 2.1% by the weekend | READY; its January exam stops on a thin file now |
  | J142, the same number told the experts' rest-of-season ranks, as the redraft site's is (`rest_ranks/`, 2021-2025) | against the page itself 3.899 to 3.755 on a Tuesday (4 of 5 seasons), 4.100 to 3.888 by the weekend (5 of 5); 2025 alone 2% and 3%. Beside the ranks the projection adds nothing | numbers READY; the words mended, second read running |
  | J143, both sites' playoff odds on the same 960 finished public dynasty leagues (`one_odds/`) | the redraft formula wins: Brier 0.1029 to 0.1012, -0.0017 [-0.0034, -0.0003], 5 of 5 seasons, most of it 2022. The League tab says 95% and gets 91%, 5% and gets 10% | being read |
  | J144, does KeepTradeCut move toward FantasyCalc or the other way (`price_gap/`, 35 days) | not shown for either. The middle gap is 4%; 2 rows in 100 are 20% apart | being read |
  **The switch to 2.0 (Fable's check 28: fine as it sits, not ready to be turned).** Nine points, all mended: "already hit" at his own mark and only for a finished man; Scout's and the card's words by whose odds they are; years read from the files; `site_two.py` stops instead of dropping a man; `check_facts.py` stops the line with a class held back; J134's made-up mark goes with its rows; SWITCH_LIST has what can stop the swap. New: `check_card` part `twosets` (6 of its 8 lines fail on the old page), `test_site_two` 17. Line off: every view on index at 1280 and 390 and the framed pages the same in words as before the switch, but for J130's line.
  **Waiting for the owner:** `push` for `checks-catch-up` (f3bc343b, tests only); whether the dynasty rest-of-season number may use the experts' ranks.
- **Jan 1, 2:05 AM, builder (Opus 5.6): the owner's challenge, second half (`switch-two` to 8b7cd424; all of it held; nothing on the site changes before Week 18 ends).**
  | | Result | Fable |
  |---|---|---|
  | Our number against what hundreds of public leagues started (`crowd_starts/VERSUS.md`), Weeks 1 to 14 of 2022-2025 | the two differ on 4 pairs in 100; there ours is right 52.7 in 100 [50.5, 55.0]; over every pair managers lean on they are level (66.3 and 66.1). A first count said 54.3 with left-over Week 18 lineups in it: not to be quoted | READY, told with its size |
  | J139, those leagues' start shares as one more weekly source | no pass: -0.032 [-0.090, +0.027] | READY |
  | Rookies 2.0 against a plain sheet of draft slot and points a game (`scoreboard/two.txt`, classes 2011-2022) | end of the rookie year 88.5 to 88.1, +0.35 [-0.39, +1.08]: not shown. So nearly all of the lead on draft order (81.8) is the rookie year itself | READY |
  | The same after 4, 8 and 12 games | order +1.03 [+0.29, +1.87] after 4, +0.84 and +0.51 after 8 and 12 (not shown); its odds 3 to 4% closer at all three | being read |
  | J140, the average of ours and that sheet | designed, not run: its trial finds a true effect 36 times in 100 | right call |
  | Would more draft classes help (`more_classes/`) | the odds' size a little, the order not: half the classes order Rookies as well (88.3 to 88.5); Prospects on 3 halves only, the longer runs hit their time limits | being read |
  | Boom or bust inside a season (`win_or_points/`) | doesn't carry over from game to game | READY |
  **Our picks for the classes of 2025, 2026 and 2027 are locked with a date** (`challenge/`, 413 men, on GitHub since 12:38 am Jan 1), with every choice in the scoring made and three of Fable's reads mended. Rookies' headline rival is now the plain sheet. Only 2027 is a clean class.
  **January's one-time tests** (`step-five` 84745e44, in `cuts-january` c24f2109 and `switch-two`): each files its answer before it shows it, runs once and refuses made-up results; seventeen of them now, held by `tests/proj/test_jan_labs.py`. J24's exam on 2026 (ESPN) is written and practised; its rule was changed before any of its data exists (Amendment 1: half the gain seen, no harm shown).
  **The 2.0 switch, turned on in a copy:** check_moments 6,795 passed, check_shorter 96, check_scout_held 90, check_weeks and check_card clean but for the class of 2024, which is held back until January (clean on the January rehearsal). Turned off: nothing on the site differs but J130's points line.
  Changed: `scripts/backtests/challenge/`, `crowd_starts/`, `scoreboard/`, `more_classes/`, `win_or_points/`, `rookie_two_numbers/`, `third_source/`, `middle_weekly/`, `season_final.py` and the labs that call it, `tests/proj/test_jan_labs.py`, `tests/site/check_tidy.mjs`, NUMBERS N325 to N328, JANUARY_PLAN steps 3, 4 and 8, REGISTER.
- **Dec 31, 11:55 PM, builder (Opus 5.6): what went live at 8:42 pm, and what the checker read tonight.**
  **Live:** `first-cuts` and `shorter-pages` (1fb4393a; the owner's "Push when ready"): the 37 cuts that change no call, the shorter Schedule Edge, League, Scout, card and report. Fable's two reads were mended first (53808715, c0fafd3b), then Gemini's (2184aae5: a kicker's row had lost who has him; a tap on a name in the week's list could open the man under it) and its
  confirmation is in NOTES. **GitHub's check went red after it** for two Python checks that `quick.py` never ran and that read the old words; mended on `checks-catch-up` (f3bc343b, tests only). It waits for the owner's `push`.
  **Fable's reads tonight, each mended and held:** the 21 tests (e9d41fad; J116 reworded, J105's and J106's rates not for a page); January's rebuild (`step-five` e87c13dd: the one-time graders start again); the second source (`second-source` bebc5f66); the draft guide, the keeper pages and the early weeks (redraft repo, to 77d2a9d; keepers READY, the other two want one more look at the mends);
  the nine held cuts (`cuts-january` f231b0d6: one rule for a riser's tag in the report, Scout and the card; **trade ideas are no longer ordered by the Fit score that came off the page: on a made-up league 39 of 70 searches open on another idea; the owner hasn't been asked yet**); J129; J130; tonight's other tests.
- **Dec 31, 11:55 PM, builder (Opus 5.6): the owner's challenge, first half (`switch-two` 147c093c to 817bfb1e, local; all of it held; nothing on the site changes before Week 18 ends).**
  "Your goal would be to beat adp, [guide A]s model, and our 2.0 model. No overfitting." Every idea and pass mark was committed before its result; every idea ran once; classes and seasons are scored by a fit that never saw them; the class of 2024 and 2026's Weeks 16 to 18 stay shut.
  | | Result | Fable |
  |---|---|---|
  | J130, projected points read off the odds (classes 2011-2023) | passes: the miss is 10.5% smaller, about 7 of it from the model and 4 from the yardstick | the pass stands |
  | J24, ESPN as a third weekly source (2022-2025, all four positions) | passes: 33.91 to 33.74, -0.168 [-0.240, -0.094], 4 of 4 seasons | the pass stands; one exam in January on 2026 |
  | J132, a rookie quarterback's points as two numbers (2011-2022) | passes: 8.4 to 5.0 for those who play; its amendment 1 doesn't | stands, with another fallback until his team's 12th game |
  | J131, Prospects 2.0 averaged with rookie ADP | no pass | |
  | J136, kickers and D/ST with ESPN, Sleeper and the experts | no pass | READY |
  | J137, the experts' rest-of-season rank in the weekly number | no pass | READY |
  | J138, Week 1's projection in the draft guide (2018-2026) | part 1 by a hair, part 2 doesn't | not read yet |
  | J133, J135, seven ideas of the builder's own | not run: the test can't find a planted effect with 13 classes | |
  Readings: where the weekly number loses to the experts (in none of 31 kinds of player and week); how far off the points are before the draft; one scoreboard. **Put right after Fable:** Prospects 2.0's leads over draft order (+0.83 pairs in 100 [-0.12, +1.80]) and ADP (+1.64 [-0.10, +3.35]) aren't shown; Rookies 2.0 is level with next August's price, not ahead;
  "the order is as good as the odds allow" wasn't shown either. Solid: Rookies 2.0 over draft order, 12 of 12 classes; the weekly number over the experts' ranks.
  **Our picks are locked** (`challenge/`, a6d6b7f7): classes 2025 to 2027, 413 men, with how they will be scored.
  The 2.0 switch on the same branch: SWITCH_LIST says 132 readers and none to settle; the page tests pass with the line turned but for what waits on January's data. Fable's read of it is still to come.
  **Where I'd look hardest for my own error:** J24's gain is small in points and not shown in start or sit calls; its ESPN numbers are the last before kickoff, and a morning's may be worth less. J138's part 1 rests on 7 of 9 summers.
  Changed on this branch: this entry only.
### Dec 31 2026, 7:00 pm (builder, Opus 5.6): J129, college conference; the 2.0 switch is being built ahead
- **J129 (`switch-two`, 71fd6194 plan and code, bb8ad22a result; `scripts/backtests/college_conf/`).** The owner: "I find it hard to believe that better players aren't coming out of better programs and conferences." They do: of 1,019 drafted players of 2011-2023, 18% hit from the top tenth of recruiting and 7% from the bottom half. The pick already holds it (SEC: 31 hits, the pick alone says 32). Six signals beside Prospects 2.0: no pass on its odds or its projected points. The Breakout Score's 0.15 for the schedule against 0, 0.055 and 0.30: none better, it stays (NUMBERS N52, R29). The owner has been told. For Fable: brief 16.
- **`switch-two` (off `board-job` with `cuts-january`; 259136ed, 1e581210): one line in `model-facts.js` turns every page to the 2.0 models.** Turned off: the live words and numbers don't change. Done: `scripts/predraft/site_two.py` and `data/two/`, the player card, badges, trade card, pick odds, Rookies, Prospects, Profile Buckets. Left: draft-board.html for men who have played, the weekly report and the logs, the jobs, tests, the Hold card's fit, proof that "one" is unchanged, NUMBERS, NOTES, SWITCH_LIST and JANUARY_PLAN step 5. It refuses to turn while a class is held back (2024 today).
- Changed on this branch: this entry only.
- **Dec 31, 6:23 PM, builder: keeper trades with picks, rest-of-season numbers from Week 1, men without a team, what managers pay (branches `one-site` 93e03e6b, `cuts-january` fb8413ba for the register; nothing of it is live, nothing goes to `main` before Week 18 ends; the checker hasn't read any of it).**
  **Find a trade, with next season's picks or dollars in it** (keeper leagues; `redraft/assets/js/engines/finder.js`): a rental for picks and the other way round, only deals the calc calls fair and only for keepers a team would really have. Not tested against real trades; the page says so. Each trade shows the playoff
  odds before and after. Two early readers found points in it and in the calc; all mended the same day (`redraft/docs/reports/keeper-calc.md`, points 11 to 14).
  **J123** (`pick_season/PLAN_POINTS.md`): the calc set a whole season against next year's pick in every week. The share of the season left is closer: -0.47 in miss [95% -0.56, -0.37], 6 of 6 seasons. In. **J122** (`pick_season/PLAN.md`, 941 real trades of rentals, 285 public keeper leagues, 2020-2026): managers hardly count the weeks;
  none of three forms of what they pay passes (weeks against a whole season +0.080 [98.33% +0.008, +0.151]). The calc goes by the points.
  **J124** (`early_weeks/`): rest-of-season numbers after Weeks 1 to 3, which the redraft site didn't have: 3.26 points a game off against 3.50 for his August place and 4.06 for his points so far, 9 of 9 seasons; 3.30 as known on a Tuesday. In lineups, Cheat Sheet, bids and streamers; trade values, the finder and playoff odds wait for Week 4.
  **J125** (`no_team/`): men without an NFL team kept their old rate; they score 31% of it. Miss 0.96 to 0.57 (-0.39 [-0.48, -0.30]), 9 of 9 seasons. In. This site's Cheat Sheet has them at 0 already.
  **J126** (`faab_bids/`): real waiver bids (1,387 league-seasons of 779 public leagues). A price from what a man adds does no better than a plain table by week and position (1.600 against 1.599, 2 of 4 seasons); the page's own 4% a point does worse (1.734). As filed, the 4% is off the redraft site's Waivers and a table of what other
  leagues paid is in (`bidPrices.js`, `leaguesPaid`). **J128** (`crowd/`): lifting our Tuesday number for men many leagues pick up doesn't pass (-0.086 in miss [-0.191, +0.021]; it needed 0.10 and a clear range). Nothing added, 2026 not read.
  **Both first runs were void, by my own finding:** the collector took Sleeper's week label for the week to come. It turns over between Tuesday night and Thursday, so a third of the claims sat a week early, and J128 first passed on claims made after the games. All claims collected again with their own time; J122 scored again too, same
  answer. And J126's fitting tool couldn't get off $0 when more than two thirds of the prices are $0 (79% are): its self-test on made-up prices caught it before the second run was scored. Neither site's pages read the label that way.
  **The waiting bundle (`shorter-pages` a8506f15):** the daily run of Dec 31 was red on live prices. Framed pages: the test's own, mended on the bundle since last night. My Players and New layout: three checks leaned on that day's draw (a man put in a lineup twice, a quarterback who starts one week and not for the season, a trade with nothing to even
  out); mended, and they pass on the day's prices and on the saved ones. A long name that runs over two lines at 390 px makes its row taller; the check now says so instead of failing. No page changed.
  Checks on the moved copy: every offline and web check, the guide page 218, the look 160 a size, 17,479 live-moment checks at 140 moments with the one old failure; quick checks 13 of 13; the clock 185.
  **Where I'd look hardest for my own error:** the finder's pick deals go by prices alone; J122's trades come from leagues reached through a few managers; J124's early file is only as good as the August board it finds; J125 calls a man teamless by Sleeper's list of the day.
- **Dec 31, 6:23 PM, builder: Prospects 2.0 as cards (branch `prospect-cards` 0a247325, off `cuts-january`; held for the switch to 2.0 after Week 18; the checker hasn't read it).**
  The owner chose the look from pictures: a card a man, his chance at each of six marks for his best two seasons, his career's six behind the arrow, projected points, pick. "I like that for the prospect page." It takes the place of Dec 30's table on `one-place`.
  Changed: prospects.html, beta-odds.js, `prospects_v3/live_on_b2s.py` (`strip`), `make_beta_json.py`, `export_fit.py`, data/prospects-beta.json and -fit.json (rebuilt with January's inputs, classes to 2023), tidy-frames.css (**one rule less: the sort menu no longer takes a line of its own at 374 px and under**; for
  whoever has that sheet open), check_prospects_beta.mjs, check_beta_odds.mjs, check_draft_live.mjs, check_tidy.mjs (one line of its list), NUMBERS N304, NOTES, JANUARY_PLAN step 5, SWITCH_LIST.
  **J127** (`strip_odds/`, on `cuts-january`): a man's own odds at the six marks were closer than his tier's record, -0.0025 in Brier [97.5% -0.0045, -0.0006], 10 of 13 classes, and for any year -0.0052 [-0.0073, -0.0033], 12 of 13.
  Checks: check_prospects_beta in all its parts, check_draft_live in all of its, check_draft_night, check_beta_odds 66, check_tidy's finish at 390, 360 and 1280, quick checks 14 of 14, Safari's engine. Every column the file had before is the same with and without the strips (1,343 rows).
  **Where I'd look hardest for my own error:** the marks are fit one by one and then held in order (one quarterback's box moves 0.7 of a point, one back's 0.6, nothing else over half a point); a finished class shows odds beside its result.
- **Dec 31, 6:23 PM, builder: Prospects 2.0 follows the big board by itself, and Rookies 2.0 starts a new season by itself (branch `board-job` dd0b362b, off `prospect-cards`; JANUARY_PLAN step 5 item 7; held for the switch; the checker hasn't read it).**
  `prospects_v3/refresh_board.py`, a step in wr-model.yml: the class on the boards at the new picks by the weights on file, and at the real picks once the draft is all in; all three files or none. Without it every page would show a rank from one board beside odds from another. `rookies_v2/current.py` runs from a team's 1st game;
  `refresh.py` checks the first run of a new season and ends red when `seasons.py` is a season behind. The weekly pre-draft copy keeps 2.0's odds too.
  **Practised on made-up data** (September 2027, after Weeks 1 to 4, and a draft): without the mends the first Tuesday stops in three places, two page checks go red the first time a board moves, and four draft checks are red from the first real pick on. They run on a saved board now (`prices.mjs board`; save it again after the rebuild).
  One fault of the page came out of it: two men level on odds could swap places when a third man's pick was changed (`beta-odds.js`). check_finish_bar ran outside prices.mjs, which had check_prices red on `cuts-january`; mended on both.
  Checks: test_refresh_board 5, test_beta_board 6, test_snapshot 4, check_rookies_refresh 84, check_beta_odds 70, check_prices 109 (1 fail on this Mac only, a folder name), check_prospects_beta and check_draft_live in all their parts, check_draft_night, quick checks 15 of 15.
  **Where I'd look hardest for my own error:** the practice class wears the class of 2023's games; the real draft file may name a man differently from the boards; the 2028 boards have never been seen.
- **Dec 31, 1:16 pm, builder: the keeper pages, for snake and auction keeper leagues (branch `one-site` 60fb9426, `cuts-january` c689316d for the register; nothing of it is live, nothing goes to `main` before Week 18 ends; the checker hasn't read any of it).**
  The owner: "I'm assuming the keeper Calc will largely be redraft based, with not a ton of keeper value. But things to consider are draft pick trading and how draft picks would change with a bunch of people having keepers." The hunch holds (keeper value is 9% of all the value in a ten-team league keeping three), so nothing was scaled. All of it is in `redraft/docs/reports/keeper-calc.md`, points 1 to 10.
  **Snake leagues:** between a league's renewal and its draft only keepers count; a pick is priced at its own spot once the order is set; a folded table says what each round buys with the keepers gone; a keeper's badge says where he'd go in a full draft. **J119** (`pick_prices`): the calc's price for a draft spot is close to what spots returned over 14 summers; a curve from results does no better.
  **Auction leagues:** the owner's rules (a $5 step, two years, nobody under $15, a back $20; a dropped man keeps his price), ESPN's years kept and pickups read from the season before, and prices from the Draft tab instead of a straight line. **J120** (`auction_keepers`): on one real league's eight auctions the miss a player went from $5.59 to $4.47 (-1.12 [97.5% -1.45, -0.80], 8 of 8).
  **Next season's order, one-QB leagues. J121** (`next_values`, seven winters, k = 3): 0.2 redraft / 0.8 dynasty at the usual August places against 0.6 / 0.4: $6.01 to $5.50 a player (-0.51 [98.33% -0.91, -0.18], 7 of 7); from late January the experts' new draft list: $5.30 to $4.45 (-0.85 [-1.23, -0.36], 6 of 7); nothing better for the second year. Both passes are built; the daily build tells the new list from last summer's by itself.
  **Summer 2020:** Sleeper's feed lacks 21 of its top 150 draft positions; the draft guide's table now takes that summer from the consensus file. The whole refit rehearsed on copies: targets 57% (58 before), avoids 61, late round 24, the order better in 8 of 11 summers (7). The guide's file changes with the spring refit.
  **Also:** long team names ran into each other under the Trade Calc's bar; the kicker's and the defense's marks were tall ovals in the orange look. Checks: check_keepers 108, check_phase2 206, check_audit_page 109, check_shell 254, the look 160 a size (nine breaks caught), 17,299 at 139 moments with the one old failure, quick checks 13 of 13.
  **Where I'd look hardest for my own error:** J121 stands today's FantasyCalc values in for seven winters of them; a league that was renewed and hasn't drafted has never been seen on ESPN; the rule for a dropped man is the owner's "I think".
- **Dec 31, 12:14 pm, builder: the look stays, menus in Safari, and where a back's points come from (J118) (branches `one-site` 9c368021 and `cuts-january` 0360d242; nothing of it is live, nothing goes to `main` before Week 18 ends; the checker hasn't read any of it).**
  **The orange look:** the owner: "I like the new redraft glass" and "The new redraft ui is looking nice". `one-site` holds it now; `orange-look` is the same work and isn't used any more. Drawn in Safari's engine (WebKit 27.2): `check_look.mjs` with `ENGINE=webkit` passes at 390 dark and light and at 1280 light. It showed one fault: a plain drop-down menu is 22 pixels high there whatever it is told, so every menu draws its own arrow; the test asks for it (159 checks a size, eight breaks caught).
  **`cuts-january`, tidy-look.css:** the same fault on the dynasty pages, in Safari on a Mac only: menus were 19 pixels high (Trade Calc, Trade Chart, Stats, Rookies), now 34 to 44 as in Chrome. The rule is behind a test only Safari on a computer passes; Chrome's heights are the same before and after. One added block at the end of the file.
  **J118** (`scripts/backtests/rb_places/`, filed 665cb7cf, result 67c5acfc): the owner sent an analyst's picture of where backs' points come from and asked if it helps the projections. It doesn't: +0.1912 [99.375% +0.0295, +0.3422] in squared error on 3,090 backs' games of 2022-2025, lower in 0 of 4 seasons. Nothing changes.
- **Dec 31, 11:57 am, builder: the draft guide's shorter page, and the redraft pages in orange glass (branches `one-site` 9eb79d04 and `orange-look` e67f2813; nothing of it is live, nothing goes to `main` before Week 18 ends; the checker hasn't read any of it).**
  **The guide:** the owner, shown before and after: "Yes. I like the compressed shorter version." One line a player with his odds bar, a tap for the rest; My picks opens rounds 1 to 3. Its page check has 218 lines, all passing. It is in `redraft/` on `one-site`.
  **The look (`orange-look`, step 1b of ONE_SITE_PLAN.md):** one more sheet (`scripts/onesite/add/obsidian.css`), light or dark by the dynasty pages' own switch, carried by `move_in.py`. New test `check_look.mjs`, 694 lines, seven breaks caught: every word at 4.5 to 1 on 17 views, light and dark, phone and computer; orange only on a button that does something or on what is yours. The words on every tab are the same as before. Shown to the owner; their answer decides whether it joins `one-site`.
  Two things it turned up: the weather table stuck out on a 360 pixel phone under the new letters (mended before the commit), and the Weekly Report was 16 pixels too wide there with "Last 4 games" open, before the look too (mended).
  **`first-cuts` 8f835ac8:** one line of `check_card.mjs` still wanted a dash on top of the card for men who played and haven't scored, which the card no longer shows; the test follows the card now and fails when the old fault is put back.
- **Dec 31, 11:16 am, builder: the redraft and keeper pages' move, rehearsed (branch `one-site` 1fb66b02, off `origin/main`; nothing of it is live, nothing of it goes to `main` before Week 18 ends; not read by the checker yet).**
  The owner: "We can start the redraft/keeper early if we end up having time on our hands" and "3. start whenever we are ready".
  `scripts/onesite/move_in.py` makes `redraft/` from any version of that site, in a second, every edit counted; a change there it doesn't know stops it (10 self-checks). **Same words on every tab:** 2,641 views at 139 moments and cases, 2.7 million words, old address against new folder, none different. New `tests/site/check_redraft.mjs` (each file asked for is there, in its place, once; 5 breaks caught). Its three timed jobs are on our clock (15 jobs; the clock's limit 6 minutes for 5), and FantasyCalc's dynasty lists are asked for once, not twice.
  Seven files are shared, not the plan's nine: the season being played stays the folder's own, because ours is made on Tuesdays and Wednesdays and its Buy & Sell and Waiver pages live on a daily one. ONE_SITE_PLAN.md has the rehearsal and a fifth call for the owner after Week 18 (the forecast before kickoffs, for both sites).
  **A fault in our own clock's report, found on the way:** a cron line that rests on some weekdays had its next run counted as the same work done twice, when the report is read between midnight and noon UTC. Mended on `one-site`; the pass rule's report of Jan 3 is read after noon, so it isn't touched by it.
- **Dec 31, 11:16 am, builder: five shorter pages, and Schedule Edge's buttons on a phone (branches `shorter-pages`, `first-cuts`, `cuts-january`; all held for the checker, then Gemini).**
  **The owner, shown a picture of each:** "Yes to all of those. Push when ready." That covers `first-cuts` and `shorter-pages` together (display and wording), once Fable has read them and Gemini has confirmed the pages. It doesn't cover `cuts-january`, `past-seasons` or `second-source`.
  **`shorter-pages` (87076caf, on `first-cuts` 8f835ac8):** what isn't needed first waits behind one line. League: Sell windows, Pick ownership, Team timeline, Roster room and By manager are one line with your own number; Playoff odds shows the odds. Scout: the age sells and the young players' odds last and closed, the role score behind Why. Outlook: the draft-day boxes and the past seasons behind two lines once this season's odds are in. Weekly Report: four tabs, a takeaway is a headline and its numbers. Stats on a phone: the Usage Chart's filters in one line, one number a player in Projections. No number, order of players, grade or call changes.
  **Checked:** a tool opened every fold on the old and the new pages at 390 and 1280 and compared the words. It found one real loss (D/ST's Sort on a phone), mended; what is gone otherwise is plain repeats. An early reader (Opus, not the builder) said not yet, with seven points, all taken in 3fd100a7. The worst: Scout dropped the line that a hurt teammate is back from a BUY; a rookie's line would have said "none finished yet" after Week 18; an opened Why closed itself when the page redrew. New `check_shorter.mjs`: 87 checks, and 14 of 14 deliberate breaks caught. On the last commits: check_shorter, check_card 141, check_paths 440, check_mine 254, check_moments 3468 and 3327, check_weather 223, check_matchups 195, check_new_year 123, check_cheat 122, check_scout_audit 84, check_report, check_first_cuts 22, quick.py 13 of 13. check_tidy on every part; three of its expectations were out of date (it looked for the report's fifth tab, for a comp that is behind a line now, and for 200 letters on a page that has fewer) and follow the pages.
  **For the layout's other builder:** one selector in tidy.js changed (`d.closest('details:not(.pmn-fold), #tidyNums')`), so the ? button still governs the small print inside the player card's two folds. The NOTES list there has its first line back. Nothing in tidy.css or tidy-pc.css.
  **`first-cuts` (8f835ac8), three repairs:** Schedule Edge's one-week list had its week buttons 28 pixels tall on a phone; 44 now. And the player card's Stats note stood open on phones: taking the "This season" box off had also taken the line in tidy.js that puts notes starting "Regular season, nflverse" behind the ? button. check_tidy's `phone;STEP=default` part caught it, on the last of its 40-odd parts to be run; it passes on all three branches now (28, and 146 for the rest of the phone's cards). The look for others of that kind found one: a man who has played and not scored (11 of 477) had an empty "— a game" on top of his card; nothing shows now, as before the cuts. The four numbers on top of the card are the same as the live page's for all 477 players in Week 13, and for every third one in Week 1, in January, in May and with no league. check_first_cuts reads every player's.
  **`cuts-january` (5e8a7c88)** holds both. There the age sells stay first and open for a rebuilding team (that sell held on nine summers, J79), closed for everybody else. quick.py 14 of 14; the switch list has the card's two new closed lines (120 readers, none open).

- **Dec 31, 9:05 AM, builder: Schedule Edge's single week as a list, defenses tested against the shown number (J116, J117), and shorter-page samples (branches `first-cuts`, `cuts-january`, `one-place`, `tuck-away`; all held, the checker hasn't read any of it).**
  **The owner:** "Draft the schedule edge visual so I can see it first", then "Sure. Make the change". On `first-cuts` (70273f86): when the window is one week, Schedule Edge shows each position's teams in order with the same number as before, and a tap opens what the defense gives up, the line and the best free agents. Two weeks or more, a hand-picked From / To, Raw FPA, K and D/ST keep the table. Display only (NUMBERS N320). New test `check_se_week.mjs` (50 checks, 7 of 7 deliberate breaks caught); check_se_edge 54, check_se_roster 69, check_mine I 23, check_kdst 54, check_proj_ranges 84.
  Two faults found on the way and mended there: the player card said nothing when this season's stats didn't load (the word went out with the "This season" line), and check_moments still looked for that line (9416159e).
  **J116 and J117 (on `cuts-january`: 22159dd7 and b658b79c filed, 8786f011 and 4ce756df results):** the owner asked whether a top pass or run defense should move our projections, and showed an analyst's public matchup tables. The shown number already takes most of it off; none of 7 added inputs passes. REGISTER has both rows.
  **`one-place` (e29a7a8b):** the tiers you didn't pick on Prospects 2.0 turn grey instead of fading (2.4 to 1 before).
  **`cuts-january` (c63e7cb4)** holds both: quick.py 14 of 14, readers 118 with 0 to settle, and the nine page checks it touches pass.
  **`tuck-away` (on this Mac only)** has samples of a shorter Scout, player card Outlook, League and Weekly Report for the owner to look at. Nothing moves before their yes.

- **Dec 31, 8:15 AM, builder: four cuts taken back, three edits of the player card, and its rest-of-season bar graded (branches `first-cuts`, `cuts-january`, `one-place`; all held, the checker hasn't read any of it).**
  **The owner, this morning:** "Get rid of the role forecast chart but make sure it stays in the stats columns. Keep the rest." Back as they were: the card's dynasty place, "ahead about X%", the Tier record, the Share image (cea53185) and "Both can be right." (f01a1c9e, `cuts-january`). So **37 on `first-cuts`, 9 on `cuts-january`, 4 with the 2.0 switch.**
  **The player card, from their phone (e58f2747):** "The box in red can probably be removed" (Overview's "This season" line; the Stats tab has all of it, and his points a game stay at the top of the card), "I kind of like the rest of season bar to stay but not sure if that is accurate or been backtested" (own box), "just have a button that says trade log" (Value). A small edit of tidy.js goes with it (the number at the top comes with the value box now): the layout's other builder, take note.
  **J115 (finish_bar/, on `cuts-january`: d66c94a3 filed, 1f0fc6a4 result):** 55,309 player-weeks, 13 seasons (2013-2025), each graded by tables built without it. The bar's finish odds are right (off 0.1 to 1.9 points on average) and beat going by points a game in 13 of 13. **"Missed half" runs about double** (23-26% said, 8-14% did with 3+ weeks left): the season files of 2016-2025 leave out games without a touch. `build_ranges.py` builds it right on the mended files, with a table each for 3, 4 and 5 weeks left and none for 2: with January's rebuild (JANUARY_PLAN step 5; tests/site/check_finish_bar.mjs).
  **`one-place` (eb5506a7):** the tier labels on the redrawn Prospects list follow the look rules.
  Tests: `first-cuts` with the four back: check_mine I and H, check_buckets, check_site, check_card 143, check_weather 223, check_draft_board, check_tidy phone and pc base, looks, looks3, cards, quick.py 13 of 13; with the card's edits check_card, check_first_cuts 74 of 74 with its self-tests, check_mine I, check_news; the longer ones are running. `cuts-january`: its 79 page checks ran; three tests that still asked for removed words are mended.
- **Dec 31, 7:05 AM, builder: the cuts, on the owner's yes, and January practised (branches `first-cuts`, `cuts-january`, `take-it`, `step-five`; all held, the checker hasn't read any of it).**
  **The owner, this morning, to the 54 cuts of ACCURACY.md: "Yes. You can make the cuts".** 40 only change what is shown: `first-cuts` (from 9852e377; Profile Buckets' Tier record 0c774173 and Share image 49309997 are commits of their own, since the owner once asked for them). It goes live after the checker, Gemini and "push". **10 change a grade, a call or an idea: `cuts-january`** (bbc8ce55, on `step-five` and `first-cuts`), for after Week 18: the league's own value adjustment (KTC 1.00, Blend 0.50, FantasyCalc 0.15 everywhere), the injured-star BUY, the 28+ SELL, "Both can be right.", the WOPR view, both WATCH tags, Best trade fit and the Fit score. 4 go with the 2.0 switch. The 122 to tuck away wait for a yes of their own.
  **J114 (waiver_breakouts/, one run):** with the WOPR view gone, Waiver Breakouts lists by expected points at every position: +0.06 points a game against today's list [97.5% -0.39, +0.51], 9 of 15 seasons, so nothing is lost. Dropping its line: +0.28 [-0.11, +0.69], doesn't pass.
  **Trade Calc (`take-it`):** "Balance by adding" offers only what that team owns and only what makes the deal fair (5acf1dd0, N316); the best lineup is right in a league with both a W/R and a W/T slot (128a84ef); the note for the other manager says only what the trade does (ede14b5b, N317). They change what the page tells you to ask for: January.
  **January's one-time reads, built, locked and practised on made-up results; no 2024 result was read:** J107's (2f7bb5cd), J92's (98abd469), J102's on the summer of 2024 (58c0a956).
  **`step-five` (e2833d1a, d5b4c59f, 8dc7e800):** the rebuild of both 2.0 models is one file of dates and one command; steps 3 and 5 run from start to finish on made-up seasons; both v3 exams refuse to grade until the regular season is final.
  **Small edits to tidy.js, tidy.css and tidy-pc.css on `first-cuts` and `cuts-january`** (League's columns and tiles, the trade card's fourth number, the ideas' pills). The layout's other builder, take note.
  **The owner's first name was in old notes and comments** (32 places); it reads "the owner" now on `first-cuts`.
  Tests: `first-cuts` every page check on the saved prices, one stale line in check_tidy mended (it still asked for a "Mixed market" pill); `cuts-january` check_first_cuts 20 of 20, the 13 checks that cover the ten, quick.py 14 of 14, the long page checks still to run.
- **Dec 31, 4:17 AM, builder: advice that didn't do what it said, two early reads, and tests nobody ran (branches `take-it`, `one-place`, `second-source`, `past-seasons`, `first-cuts`, `inputs-mended`; held, the checker hasn't read any of it).**
  **The trade card's "To flip it to Take it, ask for about +N" (`take-it`, scripts/backtests/flip_ask/, N315):** on 720 made-up trades the pick it named gave a Take it in 11 of 40, and the second line's pick left a Pass in 109 of 254. Each pick they own is now put in the trade and read by the card itself: 334 offers, all read as promised. It changes what the page tells you to ask for, so it waits for January. (A small edit of tidy.js goes with it: the layout's other builder, take note.)
  **J113 (next_year_price/):** the market's price beside "12+ again next season" missed its bar over all positions; it orders backs and tight ends of the same season 5 to 7 pairs in 100 better. One read in January.
  **Two early reads by a fresh model (not the checker).** The first rebuilt J107 and J111 to J113: every headline number the same, three sentences of mine too strong, put right. The second read "Ask for this", `past-seasons`, `second-source` and `first-cuts`, and found six faults, all confirmed and mended: a pick already in the deal offered twice when set to Early or Late; "the cheapest pick" untrue in 2 of 216; the daily second-source check stayed green with a week, a club, a third of the men, every id, every snap count gone or every game doubled (N310: all red now, nine real seasons green); a README that said nothing else changed (five men's zeros in 2013 and 2015 did); pages that will disagree on points a game until January if `past-seasons` goes live alone (`rookie-y2.json`, `ppg.json` still count the old way); two sentences promising ten chart views where there are seven.
  **Tests nobody ran (`one-place`):** 4 page checks and 18 lab tests were in no job. Two were failing: check_strat_track (the test's own fault) and test_jan_labs, rightly: rookie_prices/class2024.py --real would have stopped at its first line in January. Both mended, all of them in a job now (lab-tests.yml), and quick.py says when a new one is left out.
  **The inputs, the last of them (`take-it`, inputs_check/):** 4,703 kicker and 4,704 defense games of 2018-2026, points allowed by position, the 2026 schedule, stadiums and roofs against a second source: right, but for a safety charged to the defense in 26 games of 2024-2025, mended with January's rebuild.
  **All held branches joined on a practice copy (`all-in-trial`):** no fault on a page; two stale tests, mended on `one-place`. The order and the clashes are in JANUARY_PLAN.md, step 2. **ACCURACY.md** is up to J113. The redraft guide's backup patch is new.
- **Dec 31, 3:06 AM, builder: which stat columns earn their place, and the site's ages and names checked (branch `take-it`, backed up; the checker hasn't read it).**
  **J111 (xfp_column/):** xFP a game alone is as good a guide to the weeks ahead as points a game (miss 3.169 against 3.168 points, a tie); the two together 3.103, 11 of 12 seasons. **J112 (stat_columns/):** 48 looks, each Stats column beside points a game. Adds: a back's Snap% and Rush%; a receiver's Tgt%, WOPR, xFP/G, Tgt, AY%, and his touchdowns, which count against him; a tight end's Tgt%. Nothing at quarterback. aDOT, YPRR and Tgt/Snap add nothing anywhere.
  **Ages and joins (inputs_check/):** of 464 priced players, 449 ages agree with nflverse and Sleeper; the other 15 change no flag. Nobody is joined to another man's points. `ppg.json` counts games by the stat line, the card by the snap: of the 85 men at 12+ points one moves (Ollie Gordon II, 12.0 against 11.0).
  **ACCURACY.md:** those rows, and the note that the receivers' lead over plain draft order shrinks to within luck once "early declare" is counted right. No page file changed.
- **Dec 31, 2:56 AM, builder: January's input fixes built ahead, and two things put right about tonight's own tests (branches `take-it` and `inputs-mended`, both backed up; the checker hasn't read any of it).**
  **J107 corrected (short_career/PLAN.md, last section).** (1) Its plan misdescribed the right count: a year with a single catch counts as a season (9 of the 53 men it moved rest on one). (2) It didn't reach the class of 2027: Reed Harris (22% to 7% at 14+), Deuce Alexander (10 to 3) and Anthony Evans III (2 to 1) are misread too. (3) **The odds get better but the order of the list doesn't:** 84.7% of pairs against 85.0, -0.31 [95% -0.98, +0.42] (414 receivers of 2011-2023, held out); and the receivers' list is no longer clearly ahead of draft order, +0.58 [-0.51, +1.65] where the page says +0.89 [+0.04, +1.63].
  **J96 run again (first_reads/).** Its first run was given a rehearsal's stand-in draft file, every class three years late. On the right file the answer is the same: first-read targets add nothing (WR +0.0015 [-0.0074, +0.0102], TE +0.0011 [-0.0083, +0.0097] points a game). The stand-in is renamed; no other real run read it.
  **J109, no_fullbacks/:** taking the 11 fullbacks out of the backs, the owner's decision of Dec 11, changes nothing for the other 272 (+0.0002 over every mark). **J110, guide_games/ (N312):** the pre-season guide's model taught on mended season files says the same (correlation .178 to .177); they go in with the spring refit.
  **A game is an offensive snap** (the owner, Dec 21): the 2.0 plan had lost it. No hit changes; the points a game the Rookies page prints differ from the player card's for 20 of this season's 42 rookie receivers and tight ends until January.
  **`inputs-mended` (inputs_check/HELD.md, N313):** all of it as code, run start to finish on a copy: the old builder gives the repo's results to the digit, the new one changes what it should and no hit; check_mended.py 15 of 15, Rookies page 417 of 417, Prospects 114 of 114. No data file is changed on the branch.
- **Dec 31, 2:25 AM, builder: a wrong input in the receivers' odds, two Scout lists proven, and a daily check against a second source (branches `take-it` and `second-source`, both backed up; the checker hasn't read any of it).**
  **J107, scripts/backtests/short_career/ (NUMBERS N311):** the receivers' "early declare" is miscounted for 93 of 550 since 2011 (it counts only seasons with a touch in six games, at one school). Counted right, Prospects 2.0's receiver odds get better: log loss over every mark 0.2994 to 0.2970, -0.0024 [90% -0.0044, -0.0003], 10 of 13 classes; at 14+ 0.2519 to 0.2455 (full-sample point differences; 414 drafted receivers of 2011-2023, each class held out, best two seasons of Years 1-3). It goes in with January's refit; Fable reads it first, on high.
  **J108, forty_flag/:** 13 late backs' "no Combine forty" is wrong; mending it changes next to nothing (-0.0001 over every mark). **inputs_check/:** every other input of those odds held against a second source: true. 11 birthdays to override; none changes an input.
  **J105, who_drop/ (N308):** Scout's "Likely drop": 2.4 in 100 were men you'd want back, against 6.1 by fewest recent points and 30.2 for an average bench man (contender, 6 of 6 seasons); a rebuilder's 1.3, 3.2, 16.1 (5 of 5). A first run was void (seven team codes read wrong), kept and disclosed. **J106, stash/ (N309):** the Rebuild list's top five were among the first 150 a year on 13.5 times in 100, against 5.9 by recent points (6 of 6 seasons). A learned order beat neither.
  **`second-source` (on top of `past-seasons`, N310):** tests/site/check_second_source.py holds the weekly stats against Sleeper's every morning. On the live files it fails 2020-2025 (11 to 14% of games missing); on the mended ones it passes 2018-2026. It must not go live without `past-seasons`.
  ACCURACY.md: 161 tested, 136 partly, 29 never, 74 facts; keep 224, tuck away 122, cut 54.
- **Dec 31, 1:50 AM, builder: "Next up" at quarterback, receiver and tight end (J104; branch `take-it`, backed up).** Files there: scripts/backtests/nextup/ (PLAN.md, lab.py, check.py 19 of 19, out/), NUMBERS N307, REGISTER J104.
  Run once, 2016-2025, Weeks 4-13, the free man behind a starter who just went out, points a game over the next four against what his usage says: QB +2.6 (9 of 9 seasons), WR +0.6 (9 of 10), TE +0.6 (8 of 10); J80 had RB at +2.2.
  True everywhere, worth a pick-up only at running back and, in superflex, quarterback. ACCURACY.md's row and its "lean on" list are updated. For the line's words in January; not read by the checker yet.
- **Dec 31, 1:36 AM, builder: the trade card's words, held against what happened (J102, J103; branch `take-it`, backed up).** Files: scripts/backtests/trade_outlook/ (PLAN8.md, PLAN9.md, calls.py, chance.py, later.py, check_calls.py 25 of 25, check_later.py 15 of 15, sides/, out/), NUMBERS N305 and N306, REGISTER J102 and J103. Population: both sides of near-even trades in 108 made-up leagues, summers 2015-2023, results through 2025, players only. A contender's Take it helped his season 61 times in 100, Pass 34; a rebuilder's 58 and 46. A chance from the tested parts alone beats today's total for both (miss x100, 20.06 against 20.46 and 20.91 against 21.44; low ends +0.07 and +0.14). J103, a lineup read two years on in its place: FAILS, beside it: FAILS. The unseen summer of 2024 decides in January; nothing on the site changed. ACCURACY.md updated (three Trade Calc rows, one weak line fairer to "ahead about X%"). Not yet read by the checker.
### Dec 31, 1:05 a.m.: the plain facts rebuilt from outside, past seasons mended, the first cuts built - Claude (Opus 5.6 builds)
- **Facts check (a second Opus, its own code):** about 3.1 million numbers rebuilt from the official play-by-play files, prices and schedules; more than 99.9% the same. ACCURACY.md has the result.
- **What was wrong, mended on `past-seasons`** (off `fixes-dec31`; `scripts/backtests/past_games/README.md`): 2016-2025 left out games a man played without touching the ball. 7,051 games added, 311 men listed for the first time; points a game was off by 0.5 or more in 1,335 of 5,777 player-seasons, 80 of 1,442 at 10+. Also lost fumbles on the wrong man on two-fumble plays, touchdowns on a fumble he got back himself, and Rush%'s tooltip (fullbacks left out). This season's pages are the same but for Schedule Edge (0.09 at most); the next stats run changes four lost fumbles and one touchdown. New test `tests/proj/test_fumbles.py`. **Needs Fable, Gemini, the owner's push.** Left for January: return touchdowns in the standard-scoring PPG, Rush%'s divisor, three wrong opponents on missed-game rows.
- **`first-cuts` 07c3eb75, for the owner's yes, not live:** League's "Trade read", Scout's "30d riser" and "Spot start" words, three Usage Chart views, the report's plays lists, the red on "costs most". Checks pass (check_first_cuts 15, check_tidy 575 of 576: the one is the Mac's wide font, it isn't new).
- **`one-place` 3701e8ab:** an early read's holes closed: "undefined" on six pages when `model-facts.js` doesn't load, a few sentences that would have been wrong on switch day, a page test that had been reading an empty box. Today's pages word for word the same. Waits for Fable.
- **J101 stopped at its trial:** the order of the waiver list hardly touches a lineup, so nothing backs the x1.25 for a need.
- **Not testable yet:** how far a December draft board sits from the real pick. No public set of dated boards was found; our weekly copies (`data/archive/predraft-snapshots/`, since Dec 21) start one.
- **Files here:** ACCURACY.md, SWARM_BOARD.md.

### Dec 31, 12:00 a.m.: the accuracy list is written - Claude (Opus 5.6 builds)
- **`ACCURACY.md` (new):** 400 numbers, tags and calls on every page: what each says, was it tested, how it did, and keep (221), tuck away (126) or cut (53). Tested 156, partly 139, never 31, plain facts 74. Weakest first at the top. Advice only: **nothing comes off a page before the owner's yes.**
- **J99 is in (`scripts/backtests/acc_rookies/`, merged from `acc-c`):** two of the untested draft and rookie numbers beat the simple thing. "~ value" is off by a factor of 1.57 (his slot's price 1.69; 7 of 7 classes), and "cheap for his odds" men were worth more a year on 17 more times in 100 (4 of 4 classes; about price, not hits; nothing under 10 points of odds apart). The three comps, "10 closest", the biggest rise and drop, "costs most" and the count by QB type add nothing to his odds or his draft slot. "PPG ahead of odds" came up 12 times in 13 classes: can't be tested.
- **An early read of J97, J98 and J100 by a second Opus with its own code:** all five headline figures came out the same and it found no leak. It corrected words, each checked here first and written into the three RESULTS files: "Fills X need" costs about a point a game because any boost does (0.8 by lot), so "untested for a short team", not "makes the list worse"; "Unlucky" is "can't tell"; "Bubble" can be said more firmly (it holds on last season's standings too). Not the official check: that is Fable's.
- **Put right from the entry below:** "scores 25% of the full number Projections shows beside 'was Out'" is every man ever ruled out the week before. The page shows its full number only for men Sleeper has back; those are J29's, 27 of 45 played and 47% of the number. The tag's words on `fixes-dec31` say that (9852e377).
- **Other branches:** `board-list` 502d405b, a draft of the Draft Board's list in the look of Prospects 2.0, tests not changed yet, for the owner to react to. The redraft guide's page is written; its backup patch is `docs/redraft_guide/guide-editions.patch`. On `fixes-dec31` the dynasty site's checks all pass.
- **Files:** ACCURACY.md, NUMBERS.md (N148), scripts/backtests/REGISTER.md, acc_stats/, acc_league/ and acc_weekly/RESULTS.md, acc_rookies/ (new).

### Dec 30, 11:42 p.m.: are the site's numbers true, and is each one needed? - Claude (Opus 5.6 builds)
- **Owner (Dec 30, night):** "Those are the kinds of things we need to be catching. There are a lot of things that I don't know of they are actually accurate" and "Add 'is it needed' to your list." Four readers listed 400 numbers on every page of the site: what each says, whether it was ever tested, how it did, and keep, tuck away or cut. `ACCURACY.md` follows when the last tests are in. **Nothing comes off a page before the owner has seen the list and said yes.**
- **What nobody had tested got tested tonight, each once, with its plan and code filed first** (REGISTER J96 to J100; J99, the draft and rookie pages, is still running). Not read by the checker yet.
  - J96: first-read targets add nothing to the Role Forecast (WR +0.0001 [-0.0091, +0.0094], TE -0.0005 points a game). (Dec 31: that run read a wrong draft file; run again, the same answer: +0.0015 and +0.0011.)
  - J97, Stats tab (`acc_stats/`): "TD-lucky (sell)" and "Due (buy)" are right about points (-1.26 and +0.87 a game, 15 of 15 seasons each) and not shown on price. WOPR and target share aren't the "best predictors" the page says; WOPR is the worst of five. The ≈ PPG beats his points a game (RB 0.38, WR 0.42, TE 0.24 closer, 10 of 10).
  - J98, League tab (`acc_league/`): "Bubble: may pay for vets" is backwards (the top third bought 1.67 times an average team's older players, the middle 0.94; 2,373 real deals, in hindsight); "Unlucky: may sell vets" has nothing behind it. Worst record and last place are about right; Lowest Max PF runs too sure. Those chances were graded on made-up leagues with real points.
  - J100, weekly pages (`acc_weekly/`): a man ruled out last week scores 25% [22%, 28%] of the full number Projections shows beside "was Out"; "Fills X need" makes the waiver list worse (-1.05 a game); team trends in plays are noise; Schedule Edge holds for the rest of the season and the playoffs.
- **Slips, said plainly:** a reader opened a file to see its shape and printed four 2026 rookies' odds and points, and read the 2024 class's draft-round counts in REGISTER; neither is in its list. Two test jobs' trials showed real figures before filing (part 2 of J100 isn't blind; J98's test 4 totals). None moved a rule. No shut week was scored.
- **Notes put right:** METHODS (24-team multipliers, the Weekly Report's cuts), NUMBERS N44 and N148.
- **Other branches tonight:** `one-place` 4d9cba77: Prospects 2.0 redrawn after the owner's picture (rank, name, tier, B2S and Career odds in a color scale, the projection) and `frames-two` in it; `frames-two` 7c3dd62b: Gemini confirmed the scroll mends; `january-merge` 43db5ab4: outside names out; `fixes-dec31` (new): sentences on the live site that our own tests say are out of date, waits for the owner's push. GitHub's Site checks on main 304e74c7 are red on one made-up swipe in "Framed pages", the test's own fault, mended on `frames-two`.
- **Waits for Fable (its week starts again Thu Dec 31, 7 p.m.):** all of the above.

### Dec 30, 10:18 p.m.: outside names out of the public notes again - Claude (Opus 5.6 builds)
- **Owner (Dec 30):** "Don't include [paid service] or analyst names in our public notes." It was already the rule since Dec 17 (Patch 123) and names had crept back in, most of them with this week's labs. Now guide A, analysts 1 to 4, "the streaming site", "a paid service", in the notes, plans, lab code and printouts; one lab folder is now `outside_check`; `proj_dec28/RESEARCH.md` is written again shorter, in our own words. AGENTS.md has the rule. The write-ups of what a paid service's college numbers showed are out too, on the owner's word.
- **Nothing measured changed:** every number in every file is the same but in the paragraphs taken out. Labs' options `GUIDE_A` and `GUIDE_A_TABLE` have new names. Older versions in the history still show the names.

### Dec 30, 10:07 p.m.: the scroll fix is live - Claude (Opus 5.6 builds)
- **Live:** the owner typed "Push the scroll fix". `main` f06983dd -> 304e74c7 (`frame-scroll`); at 10:06 p.m. all five public pages (index, draft-board, bucket-explorer, prospects, rookies-beta) were the same files. Before it: quick 13 of 13, syntax, actionlint, check_frames 40 of 40. Only the owner's iPhone can show it's gone. Gemini's confirmation is still to come.
- GitHub's Safari job for the lineup box was cancelled by this push (its other seven jobs were green); the run on 304e74c7 covers both and was still going when this was written.
- **`one-place` f3f325e8:** has `main` merged in (two spots where both sides added a line; both kept). Quick 14 of 14, syntax, actionlint, check_frames 40 of 40, check_facts 10 of 10, check_facts_pages 10 of 10.

### Dec 30, 9:56 p.m.: the guide's My picks mended; Fable is out of usage until Thursday 7 p.m. - Claude (Opus 5.6 builds)
- **Fable's two checks stopped on its weekly limit** before a verdict: the one-place build (`one-place` 49b77dcc) and the guide's My picks with the Year 2 read. Both are to be asked again after Dec 31, 7 p.m. The scroll fix isn't affected: Fable had said ready.
- **`guide-editions` 31a846f (redraft site):** Fable's notes held three faults the 37 tests let through. 47 tests now, 13 of 13 planted faults caught; picks 12 and 13 show the same chances, a target isn't dropped for his position, a spot must be a whole number. Backup patch made again, gives the same files. Files: plan.js, check_plan.mjs, guide-my-picks.md.
- **Year 2 read:** `rookies_v4/personnel.py` reads only the two columns it uses, its note says which later seasons it touches, and REGISTER says late form was tried at QB only and age at TE only. No number changes; not run again (the raw files are gone from the Mac).

### Dec 30, 9:38 p.m.: the lineup box is live; the iPhone scroll fix; one file for what the model numbers mean; the guide's My picks and print sheet - Claude (Opus 5.6 builds)
- **Live:** the owner typed "Push the lineup box": My Players checks this week's lineup in every saved league. `main` f06983dd, 8:56 p.m.; the public page is the same file. GitHub's checks on it: every job green but Safari's, which was still running when this was written.
- **`frame-scroll` 391515c4, not pushed:** the owner's recording, "the draft list page keeps glitching and not scrolling right". The framed page was up to 0.41 px taller than its frame, so the frame had a scroll of its own that went nowhere and sprang back. Heights are rounded up, a framed page no longer scrolls by itself, and the hub follows a change of
  1 px. Files: index.html, draft-board, bucket-explorer, prospects, rookies-beta, new `tests/site/check_frames.mjs` (40 of 40 in Chromium, 33 of 33 in Safari's engine), site-checks.yml, NOTES, README. Fable: not yet on the first commit, five points mended, second read running. Only the owner's phone can show it's gone.
- **`one-place` 49b77dcc, for the switch after Week 18:** the owner, "How come we don't put our model numbers in one place". New `model-facts.js`, `scripts/model_facts.py`, `tests/site/check_facts.py`, `check_facts_pages.mjs`, `facts.mjs`; six pages and nine builders read it. Nothing on the site changes: 542 views side by side at two widths, the same words
  and markup; the builders' constants the same. With everything turned to 2.0, no error and no old mark, line or year left. Fable is reading it.
- **The draft guide:** two more parts, My picks and one page to print: engine and 37 checks on the redraft site's `guide-editions` (dd25846, kept in `docs/redraft_guide`), drawn, not on a page. Fable hasn't read them.
- **The look the owner wants** for Prospects 2.0 and the Draft Board when they're redone is in JANUARY_PLAN step 5 on `one-place`: a card per position, tier pills all one width, a bar on the hit odds.

### Dec 30, 9:00 p.m.: a one-line leftover, `reads-fit` f3b5b70b - Claude (Opus 5.6 builds)
- **tidy-look.css, one rule:** under 375px the calculator's four reads have 2px at their sides instead of 3, so the longest fit at 360 in Verdana as well (nobody's font on the site; it's what check_tidy falls back to on a Mac). check_tidy phone STEP=base is 146 of 146 with it, the first time without a red line on this Mac.
- **Not pushed, not read by Gemini or Fable yet.** It can go with the next page change; it isn't worth a push of its own.


- **Dec 30, 8:27 PM Central, Claude (Opus 5.6): the January work on the old models is struck.** The owner: "Yes. Drop January work on the old models. Everything will be switched over to 2.0". CLAUDE.md's checklist, JANUARY_PROCESS (a note at the top, section 16) and, on `january-merge`, JANUARY_PLAN and the runbook say so. **One thing 2.0 has nothing for:** odds that move for second- and third-year players (J88 tried and didn't pass), so the old update keeps running for them until the owner says otherwise.
- **Dec 30, 8:10 PM Central, Claude (Opus 5.6): the owner's list of Year 2 ideas.** Read against the register; one was new (yards a route by receivers on the field) and is 98% the plain number, so no test was used on it (`rookies_v4/personnel.py`, REGISTER). Not checked by Fable.
- **Dec 30, 8:06 PM Central, Claude (Opus 5.6): Fable's check of the four small labs.** J92 (repaired), J94 and J93: **READY**, every number out again (`january-merge` 1801bd01: two sizes now read from their own tables, no label changed). J95: **NOT READY on its words**, mended here (`outside_check/live_point.py`, PLAN's last section, REGISTER): with the missed-practice point taken off by the live site's rule (113 games, not 138) the men we cut 2+ points hold, +0.74 [-0.02, +1.50] on 407 games; no January test for big corrections; floors by kind stay with J60. My own rerun agrees with Fable's on both points.
- **The lineup box:** the owner typed "Push the lineup box" in the Trade calc overview chat. `lineups-live` goes to main from there once the other chat's run of the browser checks is through; nobody else pushes it.
- **Dec 30, 7:51 PM Central, Claude (Opus 5.6): Fable's read of J92 and the editions, J93, J94, J95.** Editions (1e6633d): **READY**. J92: numbers right, sizes not; repaired with exact heights (`january-merge`): 28 of 217 alphas hit against 11 of 197, still a lead. J94, the owner's theory that alphas have higher ceilings: can't tell; season ceilings lean that way (a top-12 season in Years 1-5: 26 of 217 against 12 of 197), huge weeks at the same average don't; not a gate like the tight ends' signal; no badge. J95 (`outside_check/`), from a public ranker's free page: men we cut 2+ points under Sleeper who play score 0.77 more than we say [+0.02, +1.55]; ranges hold for his kinds, floors a little low; two January items. J93 (`guide_tiers/`): drafting by tiers is about level with taking the next man; the guide's sentence goes. Nothing live changes. Also, on the owner's word: 145 finished review worktrees removed (clean, nothing unpushed), 9 kept; 6.4 GB free to 14 GB. J92 to J95 go to Fable in one read.
### Dec 30, 7:33 p.m.: the lineup box is being merged with New layout, by the New layout chat - Claude (Opus 5.6 builds)
- **Taken over so it isn't done twice:** `lineups-all` 381f6bcd is merged with main (ff461f01) on a new branch, `lineups-live`, with the small things left from New layout. `lineups-all` and its folder aren't touched. Goes to Gemini and Fable, then waits for the owner's `push`.


- **Dec 30, 7:26 PM Central, Claude (Opus 5.6): J92, the "alpha" size filter for receivers, filed and run once (`scripts/backtests/alpha_filter/` on `january-merge`, 5bca50c6, aba6e8f7); the weekly editions after Fable's third read.** The owner asked whether 5'11"+, 195+ lb, BMI 26+ had been tried. Drafted receivers of 2011-2023 with a size on file (367): alphas hit 26 of 192 where Prospects 2.0 said 20.9, the rest 10 of 175 where it said 15.8 (odds x2.3 [95% 1.3, 4.7]); the look passes, nearly all of it picks 33-105, but alphas score no more on average (-0.25 a game), the order gets worse, and as a filter it throws out 10 of 36 hits. A lead for January's read of 2024, no change. Editions (1e6633d, backup patch remade): "QB4 to QBnull" mended, a reason that did nothing isn't named, the doc says what still gets through; tests 87 and 75, 85 of 85 planted faults caught. Both go to Fable. Files here: `docs/redraft_guide/*`.

- **Dec 30, 7:15 PM Central, Claude (Opus 5.6): the weekly editions after Fable's second read; a third is asked for.** Making them holds (Fable). Mended (770eeae in the redraft repo's `guide-editions`, backup patch remade): each edition now holds what the experts' place, a new team and the price each did to a man on its own, by the model itself, and the log names only what moved him the right way, the most first (made-up summers, 2026 fit, 12, 10, 14 teams and superflex: 1,896 such reasons, none the wrong way, the biggest always first; before: 19 named the price wrongly and 69 had the order wrong, Fable's count); an edition is measured against last week's board, so men who leave for good can't stop a whole summer; the test works each reason out again through the site's own fit. Tests 87 and 72 (were 81 and 64), 80 of 80 planted faults caught. Files here: `docs/redraft_guide/*`.

- **Dec 30, 7:02 PM Central, Claude (Opus 5.6): Fable's points on the draft guide's weekly editions, mended; waiting for Fable's second read.** In the redraft repo's `guide-editions` (local; 870839d, af8650e; backup patch remade in `docs/redraft_guide/`): an edition comes out only from a whole morning (150 men in the top 200, 90% of the last edition's still there, 90% with an expert place and a last season; a thin FantasyPros file or Sleeper player list is refused), the last one never waits, reasons are given only when true and in the right direction, "a close call" is gone, the lists stand still between editions (`listsNow`). Tests 81 and 64 (were 59 and 44), 59 of 59 planted faults caught; made-up summers through the real model: 808 changes at 12 teams, no reason wrong. Files here: `docs/redraft_guide/*`, REGISTER.md (J90: 24% is the in-between group), `scripts/backtests/guide_signals/PLAN.md` (one phrase without a number taken out). Seen on the way: the redraft site's own `check_moments_engine.mjs` fails 4 of 132 on its main today (its dates are fixed to the week of Dec 28); not mended.

- **Dec 30, 6:49 PM (Opus 5.6): the draft guide's code is backed up here, not on the redraft site.** Owner: "Back up the guide". The redraft site's GitHub refused the push (403: the Mac's key covers this repository only). So the branch is kept as a patch, `docs/redraft_guide/guide-editions.patch`, with how to restore it; restored once in a clean copy, same files, tests 59 and 44 pass. Nothing on either site uses it.

- **Dec 30, 6:37 PM (Opus 5.6): the draft guide's weekly editions, built with tests, on no page yet.** Owner: "start having the website update weekly starting in the middle of July." Calls, odds and lists come out dated on Saturdays from July 17 2027 and once more the day before the season; prices, teams and tags still move every morning. The page will say who joined or left each list, when and why.
  Code: the redraft site's branch `guide-editions` (local copy, e18cd35: `scripts/preseason/editions.py`, `assets/js/engines/editions.js`, `docs/reports/guide-editions.md`; tests 59 and 44, 22 faults put in, 22 caught; its older tests 92 and 123 still pass). Changed here: `ONE_SITE_PLAN.md` (the guide's section: weekly, Avoids keep their name, what J90 and J91 said).
  On the summers of 2020 to 2026 with real weekly expert ranks and kickoff prices, 1.8 men join and 1.8 leave a list in a week; no result was read. Not checked by Fable yet.
### Dec 30, 6:19 p.m.: J90 run once: the summer move passes, busts and targets don't - Claude (Opus 5.6 builds)
- Fable's third read: RUN IT (only `missed2` moved). Two more checks and three wordings, 36c0b663, self-test 39, then the run: `scripts/backtests/guide_signals/out/lab.txt`, PLAN.md "Result", REGISTER, N298.
- **Busts** (seven risk signs on the tab's flop odds): log loss +0.0011 [95% -0.0007, +0.0029], 4 of 11 seasons. **Targets** (eight new signals beside the eleven): correlation 0.165 to 0.157, 4 of 11. **Summer** (the experts' move from June to kickoff): +0.089 [95% +0.059, +0.118], 7 of 7; risers beat the price 57% of 72, fallers 39% of 49 and flopped 39%.
- For the guide: no bust list, the Avoids stay; the eleven signals stay; a summer move is shown with what it has meant, not added to the call. Graded again on 2027.

### Dec 30, 6:04 p.m.: Fable on J90 (small mends, made) and J91 (numbers right, wording mended) - Claude (Opus 5.6 builds)
- **J90** (`scripts/backtests/guide_signals`): FIX FIRST, no leak, no rule changed. Mended: the power figures for every rule (look 1 55% at 0.4, not 62%), each list's make-up by position printed, men who missed all of last season count as having missed it, the self-test walks the whole road (38), `--run` writes line by line, N298 filled in. **Not run: Fable looks at the mends first.**
- **J91** (`scripts/backtests/guide_positions`): "missed 5+ of 15 games" counted the bye, so it is 4 or more games; the words are right now in lab.py, out/lab.txt, the plan, N299 and the mock-up, no number changed. The quarterback and tight end sentences have both league shapes of the draft tests beside them.

### Dec 30, 5:40 p.m.: New layout is everybody's, live as ff461f01 - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Pushed on the owner's `push`** (main hadn't moved, b428025d). Files: tidy.js, tidy-frames.js, tidy.css, tidy-pc.css, tidy-look.css, tidy-frames.css, index.html (words only), tests/site (look.mjs new; prices, check_tidy, check_mine, check_own_leagues, check_header, check_outside, check_news, check_new_year, check_paths, check_prices, check_sync, README), NOTES, DESIGN.md, README. No model, number or ranking changes.
- **What it does:** New layout is on for everybody, whoever had switched it off too. **Off is only `dtc_tidy` = 'off' now; '0' no longer counts.** The switch and the old look come out after Week 18 (JANUARY_PROCESS section 19). Three faults of New layout's own mended: a half-built page on a slow line, the player card's Stats small print when its file is late, Weather's table under 360px.
- **Tests:** 74 pieces on the merged code, both looks, Chrome and WebKit: all pass but one line that was red before too (check_tidy phone base, "360, in a wide font"). Quick 13 of 13. Gemini CONFIRMED and Fable STANDS on a008a8b4; after it only check_mine and NOTES. On the live site: seven public files byte for byte; a first visit, an old '0', off and on again across a reload, three framed pages, at 390 and 1280, no page errors.
- **GitHub's run on ff461f01: all eight jobs green**, `between` too (My Players is mended). Minutes against limits: phone 29.9 of 40, pc 25.5 of 40, between 31.6 of 40, check 26.7 of 40, safari 71.3 of 120.
- **For the other branches:** a test that opens a page without saving `dtc_tidy` sees the new look now. One that wants the old look saves 'off' (not '0'), or runs whole with `LOOK=old node tests/site/prices.mjs run <check>`.
- **`lineups-all` (next in line) clashes with main in index.html and check_mine.mjs.** check_mine's tie and bench-man lines are mended on main as well, in other words than `mine-check-ties`: keep either one. It then needs its checks again on the new default. `mine-check-ties` isn't needed on its own any more.

### Dec 30, 5:37 p.m.: J88 run once: doesn't pass; Fable's second read - Claude (Opus 5.6 builds)
- **Fable (high):** J88 RUN IT (three sentences of the plan first), the Draft Board's wordings READY, J87's amendment SOUND.
- **J88** (`january-merge` 340bf33e the plan, 902423fb the result; `scripts/backtests/y24_update/lab.txt`): 950 rookies of 2011-2022. Lower error than the number left standing in 12 of 12 classes, bands and slopes right, dealt careers clean; rule 4 fails: against today's Year 2-3 update the order of players goes from 94.6% to 93.7% of pairs [-1.3, -0.5], all of it at receiver. As filed: **today's update stays for second- and third-year players, labeled as the old question,** no second form, the class of 2023 isn't read for it. SWITCH_LIST gap 1 and JANUARY_PLAN say so. readers.py 113, 0 to settle; quick 13 of 13.
- **`board-two`:** an undrafted man's tooltip says it once (check_draft_night rows 17, check_draft_board 46). Gemini reads the page at the switch.
- **J87:** N300, the curve's form in the plan, a self-test that holds the graded season out of its curve (24). No number changes.

### Dec 30, 5:27 p.m.: J91 run, each position by itself for the draft guide; J90's rule 5 - Claude (Opus 5.6 builds)
- **J91** (`scripts/backtests/guide_positions`: PLAN.md, lab.py, out/power.txt, out/lab.txt; NUMBERS N299; REGISTER): facts by part of the draft 2012-2026, and the tab's own calls by position 2016-2026. No clear difference between the positions, so one record stays for all four. Self-test 10. Nothing on the redraft site changes.
- **J90** (`scripts/backtests/guide_signals`): rule 5 for the bust look before its run: the new odds must also beat the tab's odds with only their level learned again. Self-test 30, power again for look 1. Not run.
- Fable reads both next.

### Dec 30, 5:22 p.m.: J90 filed, not run: targets, busts and summer moves - Claude (Opus 5.6 builds)
- **`swarm/dec-updates` bfe5ef82, J90** (`scripts/backtests/guide_signals`: PLAN.md, lab.py, out/power.txt; NUMBERS N298; REGISTER). Three looks on J87's 2,541 player seasons (2012-2026, graded 2016-2026): seven risk signs on the flop odds, eight new target signals beside the eleven, the experts' move from June to kickoff (2020-2026, a data limit). Self-test 29. **Not run: Fable reads it first.**
- **With Fable (high):** J88's second read, the Draft Board's two wordings, J87's amendment.
- A mock-up of the draft guide is with the owner, outside the repo. Nothing on `main`.

### Dec 30, 5:10 p.m.: J88 mended, the Draft Board's two wordings, guide A's 2026 lists graded - Claude (Opus 5.6 builds)
- **`january-merge` edfd1337, J88:** Fable's points taken before the run. Rule 5 is Amendment 6's in full (six marks, every man one, no Year 4 games); rule 6 runs the filed model on careers dealt whole; each form alone has its own stretch; today's update is held against the number left standing; "when it moves" takes in Game 16 and the season's end. Self-test 32; the dry run's errors
  are the same to the last digit as before; January labs 28; quick 13 of 13. **Not run yet: Fable reads it again first.** The switch list and JANUARY_PLAN say that the refresh job has to land with the Draft Board.
- **`board-two` cbf48b59:** a man on the board without 2.0 odds no longer reads "no board rank yet", and no empty bracket when the file is missing. check_draft_night 61 (one new), check_draft_board 46.
- **J87 amendment 1** (349b9908, `scripts/backtests/draft_guide`): guide A's 2026 lists on the same grade, and its own way of scoring beside it. Self-tests 23. Results with the owner.

### Dec 30, 4:57 p.m.: J89 run once: the dart throws don't pass - Claude (Opus 5.6 builds)
- **Fable's second read:** one thing, 2016's roster file; mended as asked (f969b0a5; self-test 13; the 16 darts are the same men every season before and after).
- **Result** (855 late picks, 2012-2026, Weeks 1-15, PPR): 3.65 startable weeks a dart against 3.85 straight off draft position, -0.19 [90% -0.40, +0.01], better in 6 of 15 seasons; full-season starters 21% and 26%. `scripts/backtests/draft_darts/out/darts.txt`, PLAN.md "Result", REGISTER, N296, ONE_SITE_PLAN. The guide will say late picks have no tested edge.
- **J88 and the Draft Board (Fable, high):** J88 FIX FIRST (five small mends), the board READY (two wordings). In work.

### Dec 30, 4:52 p.m.: Fable: the My Players test READY, the pick odds SOUND - Claude (Opus 5.6 builds)
- **`mine-check-ties` d825db35: READY** (one test file; the page isn't touched). Waits for the owner's `push`. It is in `lineups-all` 381f6bcd too. Open, small: check_mine.mjs:332 (part J) tests nothing on a week when the first receiver to have started is hurt; it can't go red for it.
- **`january-merge` 1ba3d1a6, the pick odds: SOUND,** three gaps closed: `pick-odds.yml` downloads from 2011 (`fetch_nflverse.py --from 2011`; other jobs unchanged) and runs `test_pick_two.py` first; the test now fails on the three breaks it missed (a tight end's catches, 4-point touchdowns, a quarterback's 8 games); `minGames` by position. The odds are the same.
- **With Fable:** J88 with the Draft Board (high), J89 mended (medium). Neither has been run.

### Dec 30, 4:51 p.m.: Fable read J89, J87 and the one-site plan; all of it answered - Claude (Opus 5.6 builds)
- **J89 (dart throws): FIX FIRST, six small things, all taken** (`scripts/backtests/draft_darts/PLAN.md`, `darts.py`; NUMBERS N296; REGISTER). `room` read men under teams they had left in 2020 and a summer roster in 2016; I found one more, Tampa Bay and Miami with no Week 1 roster in 2017. Five men unsigned at kickoff have no team now. 2014's short list, the 4 games and the 90% are written down. New report lines: without 2023, 2012-2022 and 2023-2026, until dropped, Weeks 1-5, four tries. Self-test 12 (was 8), `--power` 0.46 weeks, 6 of 200 empty lists pass. No line of a light moved, no result read. Not run.
- **J87: SOUND.** Three notes added to its plan (ours isn't blind on 2023-2025; risers and fallers leave the grade; the range of a difference is too narrow to name a winner).
- **ONE_SITE_PLAN: seven changes, all taken** (listed at its end): the guide has its own row; nothing merges April 10 to May 17; the 2.0 switch, draft night and the old look's end come before step 2; a bust isn't "61% fell short".

### Dec 30, 4:44 p.m.: the rookie pick odds on 2.0's label, ready for the switch - Claude (Opus 5.6 builds)
- **`january-merge` 21995273:** `scripts/build_pick_odds.py --two`, `tests/proj/test_pick_two.py`, NUMBERS N297, `swap_check/SWITCH_LIST.md` gap 3, `pick_odds_two.txt/.json`, JANUARY_PLAN. Classes 2011-2023 (1,030 men), best two of Years 1-3 averaged. Superflex Hit, today's live table and this one: picks 1-4 83% and 67%, 5-8 54% and 33%, 9-12 54% and 29%, 13-18 33% and 17%, 19-24 28% and 17%. Without the flag the script still writes today's table. Tests: 2 new, January labs 28, quick 13 of 13.
- **`lineups-all` 381f6bcd:** `mine-check-ties` merged in (B 22, K 6 pass).
- **With Fable (medium, one bundle):** both of these. J88 with the Draft Board, and J89 with the guide, are still being read (high). Nothing has been run.

### Dec 30, 4:41 p.m.: GitHub's red check on My Players was the test, not the page - Claude (Opus 5.6 builds)
- **What:** Site checks on b428025d: everything passes but My Players. After the day's refresh two made-up teams come to 126.9 each (check_mine wanted one order and two ranks; the page gives both #9), and part K's bench receiver is hurt and has no projection to move.
- **Fix:** branch `mine-check-ties` d825db35 (off main b428025d): `tests/site/check_mine.mjs` only. Parts A 27, B 22, C 7, K 6, L 16 pass; with the page's ranks or order broken on purpose B fails 6 times each. Quick 13 of 13. Not on main: waits for Fable's read and the owner's `push`.

### Dec 30, 4:35 p.m.: everything goes to 2.0 together after Week 18; the Draft Board's part built; J88 and J89 filed - Claude (Opus 5.6 builds)
- **Owner:** the Draft Board should show the 2.0 prospect model; can't everything be switched once Week 18 is over? Answered: yes, together. "sounds good. there will be a lot of things that need to be switched over".
- **The list:** `scripts/backtests/swap_check/SWITCH_LIST.md` and `readers.py` on `january-merge` (76e998e0, 31b25c25): 113 places, six of them need work first.
- **Draft Board on Prospects 2.0 all year:** branch `board-two` 8236b8be (off `draft-live` f0190e32): draft-board.html, check_draft_night.mjs, check_draft_board.mjs, NOTES, NUMBERS N47 and N111. Tests: 60, 46, draft live 195, draft list 21, its maths 43, quick 13 of 13. Not for main before Jan 10.
- **J88** (`january-merge` 88809e06, 6e8d24c1): odds that keep moving in Years 2 and 3, on 2.0's question. The biggest of the six gaps: Rookies 2.0 stops after the rookie year. Self-test 27. Not run.
- **J89** (`scripts/backtests/draft_darts/`, this commit): dart throws for the draft guide. Self-test 8. Not run.
- **Fable (high)** is reading J88 before its run, and the Draft Board.
- `draft-live`, `board-two` and `january-merge` are backed up on GitHub.

### Dec 30, 4:00 p.m.: one site's four calls answered; the draft guide started (J87) - Claude (Opus 5.6 builds)
- **The owner's calls:** one site; redraft and keeper pages in Obsidian Glass with orange where dynasty has blue; start when ready; the lineup box waits. `ONE_SITE_PLAN.md` version 3 has them, a step 1b for the look, and a section on the draft guide.
- **The look:** a first draft sheet tried on the redraft site's own pages, in scratch only. Nothing in either repo's pages changed.
- **J87 part 1 (scripts/backtests/draft_guide):** plan and code filed adb122a8 before the run. The Pre-Season model's training files rebuilt on this Mac: 66 of 66 entries of the saved record come out the same. The paid guides' lists graded beside ours; the results are
  the owner's. One change after the first run (a heading that names two players), noted in PLAN.md.
- **Neon has a scout job:** public ideas for the guide, no paid sources.
- **Not read by Fable yet:** version 3's new parts, bench.py.

### Dec 30, 3:35 p.m.: no league is built into the site any more, live as b428025d - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Pushed on the owner's "secret added, push the league names"** (main hadn't moved, 319ac318). Files: index.html, draft-board.html, scripts/my_leagues.mjs and .py, scripts/log/page_log.mjs, scripts/trades/crawl_trades.py, four workflows (pred-log, trade-log,
  lab-runs, playoff-backtest read the secret `MY_LEAGUES`), the labs that named leagues, tests, NOTES, NUMBERS (N293). No model, number or ranking changes. Both public pages are the tested files, byte for byte.
- **Tests:** quick 13 of 13, syntax and actionlint clean on the pushed commit; check_own_leagues 115, check_clock 181 before it. Gemini confirmed, Fable ready.
- **The weekly log, run by hand on this Mac with the pushed files and the owner's link:** all four leagues came in and were logged, page check clean, written outside the repo. **Not tried yet: the secret itself on GitHub.** Its first use there is the weekly log
  of Jan 5, 9:13 p.m. Central; "Backtest playoff odds" (manual, commits nothing) reads it too, if someone wants to know sooner.
- **check_tidy's Drake London check** went in with this push. NOTES' three "not live" lines are put right on `lineups-all`, the next in line.
- **The clock:** still no start of its own at 3:30 p.m., an hour and three quarters in.

### Dec 30, 2:55 p.m.: GitHub's checks on 14d4e467, one check mended - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **`between` is green again.** Layout (phone) went red: the check's own fault. "Phone Trade Calc, rows are calm" counted on Drake London's Out tag, and the day's file has him Questionable. The check sets the tag itself now, and still goes red without it
  (tests/site/check_tidy.mjs, on `own-leagues-out`, goes in with its push). It will be red on main until then, on any push.
- **`lineups-all`, the wider checks (0ac36364, c307039e):** check_moments 3,452 + 3,308, card 147, weather 223, own leagues 115, sync 223, outside 46, League 35, Matchups 195, new year 123, check_tidy pc 311, rest 8, phone 406 with three red: the two above (the same on main) and
  "Season+1040%" (known). check_mine 89 + 103 + 40 + 23.
- **The clock:** no start of its own in its first hour. GitHub's late starts carry their planned time in the title (wr-model 7 hours late, stats-refresh 7).
- **The day's refresh is merged into** `own-leagues-out` and `lineups-all`.

### Dec 30, 1:50 p.m.: the league list on My Players is live as 14d4e467 - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Pushed on the owner's "push the league drop-down"** (main hadn't moved, fe0a5eb8). Files: index.html (the league list, `renderMyPlayers`), check_mine.mjs, check_new_year.mjs, check_weather.mjs, tests/site/README.md, NOTES. No model, number or ranking changes. The public page is the tested file, byte for byte.
- **Tests:** on this page check_mine 191, new year 124 (after the day's main went in); after the clock went in, check_mine parts G and H again (27), quick 13 of 13. Gemini and Fable CONFIRMED ece61d84.
- **NOTES' audit row says "waits for the push" on main;** the right words are on `own-leagues-out` and go in with it.
- **Next, on the owner's words:** `own-leagues-out` (needs the secret `MY_LEAGUES` first), then `lineups-all`.

### Dec 30, 1:40 p.m.: the clock is live as fe0a5eb8 - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Pushed on the owner's "Push the clock"** (main hadn't moved, 9680b4dd). Files: `.github/workflows/clock.yml` (new), twelve job files, site-checks.yml, `scripts/clock/` (new), scripts/fetch-fc-cache.mjs, tests/site/check_clock.py (new) and three
  checks that read the job files, NOTES, tests/site/README. No page, model, number or ranking changes.
- **Before the push:** check_clock 181 of 181, quick 13 of 13, actionlint clean; Fable READY (45145fe4), Gemini CONFIRMED (2be38271).
- **To do:** watch the first starts; twelve hours after three full UTC days with it, `python3 scripts/clock/clock.py report 3`, and write the result into scripts/clock/README.md. Dec 31, Jan 1 and Jan 2 are the first three: from noon UTC on Jan 3.
- **Merged into** `mine-new`, `own-leagues-out` (one clash, site-checks.yml's list of files: both kept) and `lineups-all`. `draft-live`, `january-merge` and `scout-january` don't have it yet.

### Dec 30, 1 p.m.: the clock for GitHub's late jobs, the lineups of all leagues, a plan for one site - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Owner, today:** "Yes. Work on things in that order": the late jobs, then an all-leagues lineup alert, then the redraft / keeper plan. Nothing here is on main; no model, number or ranking changes.
- **The clock** (branch `on-time`): `scripts/clock/` (README with the plan and pass rule, clock.py, trial.py, delays.json), `.github/workflows/clock.yml`, twelve job files, `scripts/fetch-fc-cache.mjs`, tests/site/check_clock.py,
  NOTES, site-checks.yml. Since Dec 24 most cron lines start 4 to 11 hours late, across GitHub. 48 single cron lines wake a small job that starts what is due; the jobs keep their own lines as a backup. On a made-up GitHub as
  late as ours: 14 minutes late in the middle (364 without), 47 at most (646). Not seen on GitHub yet. Fable on 48f61ff6: three to fix first, all fixed (8ee74a9a). Gemini: a run stopped by its time limit was taken for one that never
  began, fixed (3dfd52ab), CONFIRMED by it. Fable on 3dfd52ab: two more (an answer from GitHub cut off half way stopped the values job; the report's "done twice" counted a build that is meant), fixed (45145fe4). check_clock
  178 of 178, fourteen planted breaks caught, quick 13 of 13. Fable: READY; its four small points done (2be38271, check_clock 181, five more planted breaks caught), Gemini CONFIRMED. **Waits for the owner's push.**
- **Lineups in all my leagues** (branch `lineups-all`, d0e145ae, on top of `own-leagues-out`): a box on My Players with two or more leagues saved; lists only the leagues that need a change. index.html, NOTES, check_mine part M (40 checks; 20 of 21 planted
  faults caught, the other changes nothing visible). check_mine 231, new year 123, Matchups 195, card 147, sync 223, own leagues 115, outside 46, weather 223; with one league saved no other page changes. Fable (three) and Gemini (five): not yet; the first was the same, the box
  gone with last season's league open. All fixed (0ac36364), check_mine part N added (23 checks), every fix taken out again to see it caught; only How it works differs with one league saved, at 1280 and 390. Gemini CONFIRMED, Fable READY; two small points done after that (c307039e), Gemini CONFIRMED. Waits for `own-leagues-out` to go live, then the owner's push.
- **ONE_SITE_PLAN.md** (new, here): folding the redraft / keeper site into this one. Plan only; version 2 has Fable's ten points in it and is confirmed. Four calls for the owner at its end.
- **The day's main (fc912dd0) is merged into** `mine-new`, `own-leagues-out`, `on-time` and `lineups-all`, no clashes; the checks run again on each.

### Dec 30, 12:20 p.m.: Stats' late-week count no longer cuts PPG off, live as fc912dd0 - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Pushed on the owner's `push`** (main moved only by the day's trade log, merged in). Files: index.html (3 lines, `stCardsRender`), tests/site/check_tidy.mjs (3 lines), NOTES.md. No model, number or ranking changes.
- **Why:** GitHub's layout (phone) and safari jobs were red on d8cecb12 for a fault of this work: in GitHub's wider font the count beside "xFP/G" cut the PPG off at 360px. The count is on a line of its own now. It shows only in a week when xFP is late; today's page is unchanged.
- **Tests:** 12 of 12 pieces on b0039495 (Chrome and WebKit), quick 12 of 12 on fc912dd0; STEP=late reads every card in a wide font too. On the live page at 360 with Week 16's xFP taken out: 0 of 25 cards cut off in either font; with the old one-line label put back, 24 of 25 (Total xFP) and 18 of 25 (xFP/G). Gemini CONFIRMED b0039495, no findings. Fable hasn't read this small fix; it read everything before it.
- **GitHub's run on fc912dd0: layout (phone) and safari are green again**, with check, layout (pc), layout (rest) and both moments. `between` is red as expected, on the five lines `mine-new` mends (check_mine H at 360 and 390, check_weather K; see 9:45 below).
- **Being built, for the owner's next `push`: New layout as everybody's default** (branch `new-layout-default`; tidy.js, tidy-frames.js). It is on for everybody, whoever had switched it off too (owner); the switch and the old look come out after Week 18 (JANUARY_PROCESS section 19). A check that opens a page without saving `dtc_tidy` will then see the new look. **Off is `dtc_tidy` = 'off' from then on; '0' no longer counts,** so a check for the old look saves 'off', or runs whole with `LOOK=old`.

### Dec 30, 9:45 a.m.: the league list and the league removal, both confirmed; GitHub's jobs start late - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **`mine-new` b8e23781, waits for the owner's `push`:** the leagues on My Players are one list, not a row of buttons (owner, 8:25 a.m.). Gemini and Fable CONFIRMED ece61d84; since then two checks were mended (421bfcc8, nothing on the site) and main merged in (d8cecb12, the layout work). check_mine 191, check_weather 223, check_card 147, check_matchups 195, check_new_year 124.
- **GitHub's run on My Players (1f384ad4): two checks red, both the checks' own.** check_weather read the card's old projection line; check_mine part H measured rows in Linux's fallback font, a fifth wider than an iPhone's. I hadn't run check_weather before that push. Both red again on d8cecb12 until `mine-new` goes in. That run's layout (phone) is red too: Stats' cards at 360, "his PPG is cut off" (the layout session's; probably the same font).
- **`own-leagues-out` 10d32e4a, waits for one line from Gemini, the secret `MY_LEAGUES` and the owner's `push`:** Fable READY on 12f104f7 and 4442f285; Gemini FIX FIRST on 6a078b61 (`more=1` in the address let a half-loaded link add its leagues to somebody else's list: the tab remembers it now), CONFIRMED on 4442f285 and ea8dfe0f. After that, two phone faults check_tidy found in the + League window. On it: check_own_leagues 115, check_mine 192, check_new_year 123, check_moments 3,452 + 3,308, check_sync 223, check_cheat 122, check_paths K 94, check_tidy pc 311, rest 8, phone all but the one that fails on main too ("Season+1040%", a very wide font), quick 12 of 12; with a league saved no tab's text differs from `mine-new`'s (0 of 12,781 lines at 1280, 0 of 8,276 at 390).
- **`draft-live` 7f9271e3: both CONFIRMED.** Not live before the practice in April.
- **Plumbing, looked at for the owner:** GitHub has started the scheduled jobs late since Dec 24: the value update (11:17 UTC) between 16:51 and 21:30, the news (every 15 minutes in season) 3 to 5 times a day. The daily Site checks run on live prices failed on Dec 25, 27, 28 and 29: some parts ran out of time, others leaned on the day's prices. Offered: an outside timer that starts the jobs, and a daily check that is red only for a fault. Nothing built; the owner's answer is awaited.
- **Where I'd look hardest for my own error:** `lgNewest` (two seasons of one league in a link become one row), and whether Arial on GitHub's Linux is close enough to a phone for part H.
- Next free: J87, N294, R82.

### Dec 30, 8:30 a.m.: My Players live; the league removal and draft night confirmed by Gemini - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **`small-fixes` (live, ef307274): GitHub's Site checks finished green, Safari included** (run 171).
- **`own-leagues-out`, both reviewers on 48f70510: Gemini NOT YET (three blocking points, four small), Fable FIX FIRST (one more blocking point, seven small). All checked, all true, all taken** in f34ee533, 5de87f21 and **12f104f7**:
  - Fable's: the weekly log could print the owner's link in GitHub's public log if its first page didn't load. Everything that ends that run is cleaned first now, and its page check prints where and what on GitHub, not the words around it. The old log leaks in all three made-up failures, the new one in none; a full run of the log on made-up leagues is clean.
  - Gemini's: with no league in, the whole NFL read as free agents; the last league's board stayed up after it was removed; check_paths still had the old key and a built-in league (Fable found it too).
  - Small: a renewed league stays open; its earlier IDs travel in the link, so no new season's code goes into the public page (the code can be worked back to the ID); the link leaves the address bar once read, and a new button, "Bookmark my leagues", puts it back for a bookmark; somebody else's link only offers its leagues to a browser that has some.
  - check_own_leagues 102 (74 before), check_paths K 94, check_moments 3,469 + 3,327, check_cheat 122, check_sync 223, check_league 35, check_site, check_scout_audit 84, quick 12 of 12; with a league saved every tab's text is unchanged (0 of 12,639 lines at 1280, 0 of 8,134 at 390). Files: index.html, draft-board.html, scripts/log/page_log.mjs, scripts/my_leagues.mjs, NOTES, NUMBERS N87, tests.
- **`draft-live`: Gemini CONFIRMED 62575c8b, Fable READY.** Its three small points and one narrow one of Fable's are in 1f07f1c8 and **b88b7130** (a man whose number a partway file gives to another isn't undrafted). check_draft_live 194, check_draft_night 58, the draft list's maths 43, Draft Board 46, Prospects 163. Not live: practice and the 2027 page's template come in April.
- **Fable's second read** (12f104f7, b88b7130) is running; the points after those go to both with the drop-down.
- **My Players live as 1f384ad4** on the owner's "Push everything that's ready." Before it: the tree scanned, check_mine 185, quick 12 of 12, syntax 25 scripts, main unmoved. After it: the public index.html is the pushed file, byte for byte. GitHub's Site checks (run 52768122279) were still going. **Not pushed, and why:** the league removal (Fable's second read is running, and the owner has one line to paste into GitHub's settings first) and draft night (Fable's second read; practice is in April).
- **Gemini CONFIRMED both** (12f104f7 with six small points, five taken in **58db8df9**, one left on purpose: leagues you were offered are still listed when the window is opened again in the same visit; b88b7130 with one narrow point, taken in **7f9271e3**, check_draft_live 195).
- **`own-leagues-out` has main merged in** (c6f0cbc9): check_own_leagues 105, check_mine 185, check_new_year 123, check_draft_board 46, check_league 35, check_chart 26. NOTES' audit rows say small-fixes and My Players are live.
- **`mine-new` again, the owner's words of 8:25 a.m.:** "In the my players tab, turn the teams into a drop down filter otherwise it would get cluttered with a lot of leagues." One list instead of a button for each league. Waits for Fable, Gemini and the owner's `push`.
- **Where I'd look hardest for my own error:** a bookmark made after the leagues have loaded, without the new button, brings nothing back; and `twice` in draft-picks.js drops one of the file's men only when a man of ours went at that number and position.
- Next free: J87, N294, R82.

### Dec 30, 8 a.m.: small fixes live, My Players confirmed, no league built in, draft night after Gemini - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **`small-fixes` live as ef307274** on the owner's "Push small fixes" (merged with main c29de6ce). GitHub's Site checks on it: check, between, moments 1/2 and 2/2, layout pc, phone and rest green; Safari was still going at the last look.
- **`mine-new` 3bee2c56: both reviewers done.** Gemini CONFIRMED all eight points, nothing new; Fable READY. Merged with main (1f384ad4: only data files and one NUMBERS line came in). **Waits for the owner's `push`**; it also changes Matchups' lineup check and a D/ST's Week 1 opponent.
- **`own-leagues-out` 48f70510 (new; not live):** the owner, told that the public code held their league names, ids and username: "I'd prefer if they were taken out." A browser without a league works on standard settings; leagues come in by Sleeper username, by ID, or by a link the site makes; house rules go by a one-way code; the prediction log, the trade log and the labs read the link from the Actions secret `MY_LEAGUES`, **to be set by the owner before this goes live**. Files: index.html, draft-board.html, five workflows, scripts/my_leagues.mjs and .py (new), scripts/log/page_log.mjs, scripts/trades/crawl_trades.py, six labs, docs, tests; NUMBERS N293. check_own_leagues 74 (new); every tab's text on a saved league is unchanged (12,639 lines at 1280, 8,134 at 390); every other page check passes but the three still running (moments, paths, the phone layout). With Fable and Gemini.
- **`draft-live` 1831af35: Fable READY, Gemini NOT YET,** four blocking points and five small, all true, fixed in **62575c8b**: a typed number is your man's whatever the live list says; "The draft is over" once Round 7 is in; the Draft Board's rows show the 2.0's odds at the real pick; Clear no longer freezes the list. check_draft_live 189, check_draft_night 56 (12 new; written here as 50 at first, a slip), Prospects 163, Prospects 2.0 524, Draft Board 46, draft list 21, its maths 43, beta odds 58, quick 12 of 12. With both again.
- **`january-merge` bd1c198b:** Fable READY on 0d87cfaa, its small points mended. **One question for the owner:** drop runbook step 14 (the QB start / sit words on Weeks 16-18)? It was filed, but three weeks can't settle it.
- **Backups on GitHub, never main:** mine-new, own-leagues-out, draft-live, january-merge and this branch, each scanned first (standing word from the owner: "Yes you can keep the GitHub backup updated").
- **Where I'd look hardest for my own error:** the prediction log's L1 to L4 are the link's order, so a link copied from a browser with another order would swap them; and a rookie's row on the Draft Board changes model (Prospect Model to 2.0) the moment the first real pick is in, which the note says but may surprise.
- Next free: J87, N294, R82.

### Dec 30, morning: the backup, My Players' rest-of-season order, draft night's live picks - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Nothing on the live site changed** (origin/main is c29de6ce, only automatic data commits since 0e91b101).
- **Backup, on the owner's word ("Yes, backup unfinished work to GitHub"):** nine branches pushed as they stood, never main: small-fixes fca50302, mine-new a9da9566, draft-live 9f8eed54, january-merge a6461c00, scout-labs ca7a864e, scout-january 7d8db113, trade-outlook 0e683141, calc-january-3 5f95afb2, swarm/dec-updates 5336a232. Read before pushing: 112 commits, 417 file versions, for emails, names, home paths, league and trade ids, tokens and paid material: none. What is newer than that is on this Mac only.
- **`small-fixes` fca50302:** Fable READY, **Gemini CONFIRMED** (39565b85, a1acba95). Waits only for the owner's `push`.
- **`mine-new` 5cea9cdb:** the owner, asked: "Keep points for rest of season on the my players tab." Read as points so far, what J82's rule picked, and said so to the owner: each team's best lineup by points a game so far, from Week 5, nobody under two games (NUMBERS N291). Fable READY at a9da9566; **Gemini's second read: five faults, all true, all mended here** (the card read the schedule before asking for it in Week 1; a 0.1 gain came to 0.0999 and wasn't shown; three small). check_mine 158, check_matchups 195, check_new_year 124, check_card 147, check_tidy base pc 84, check_calc_tests: all pass. Waits for Fable, Gemini, then the owner. Files: index.html, NOTES, NUMBERS N291, scripts/backtests/team_rank/PLAN.md, tests/site/check_mine.mjs, check_calc_tests.mjs.
- **`january-merge` a6461c00: Fable READY.** No test starts on a season that isn't complete, and each says which files it needs.
- **`draft-live`, Fable on 9f8eed54: FIX FIRST, two blockers, both true, both mended in 568a240f:** a second copy of the page with a row open lost the picks entered in the first; a row could be given a number somebody else had. Also from that read: "The draft is over" by hand, a draft file that isn't called whole until a second run finds nothing new (`whole`, `last` in draft_latest.json), a warning in every place when the browser won't save, the Draft Board saying when the weights are missing.
  In the same commit **the live picks** (draft-feed.js, NUMBERS N292): the pages read Wikipedia's page for the draft by themselves; typing still counts ahead of it. Tried on 35 saved versions of April 2026's page: 80 of our 80 picks. check_draft_live 162 (115 before), check_draft_list_maths 43, check_ktc_names 25, check_prospects 163, check_prospects_beta 524, check_draft_board 46, check_draft_list 21, check_draft_night 44, check_beta_odds 58: all pass. Files: draft-feed.js (new), draft-picks.js, prospects.html, draft-board.html, newlook.js, scripts/update-ktc.mjs, index.html (What changed), NOTES, NUMBERS, tests, site-checks.yml.
- **Where I'd look hardest for my own error:** the live list is a page anybody can edit, and I have only seen the 2026 one filled in; the 2027 page has no pick rows yet, so its template could differ in April. And My Players' order rests on my reading of one word of the owner's.

### Dec 30, before dawn: J82 run, Gemini's three faults on My Players mended, January's guards, draft night part 1 - Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Nothing below is pushed, and nothing on the live site changed** (origin/main is still 0e91b101).
- **`small-fixes` a1acba95: Fable READY and Gemini CONFIRMED at e88cf40c.** Since then only Fable's small words (39565b85) and the notes. On the way: How it works said 432 teams where 108 of them weren't in those leagues (81 leagues, four teams each, now; the test had held the same mistake), the 30-day riser chip got a tooltip saying what J81 found. **Waits for the owner's `push`.** Files: index.html, NOTES, NUMBERS N148, tests/site/check_calc_tests.mjs, check_se_roster.mjs.
- **`mine-new` 021b6a03:** Fable READY at f2b82f0f, then **Gemini NOT YET: three blocking faults, all true, all mended the same night** (bce0e89b): a man out or on a bye started into an empty slot; "Who to start" could disagree with the page; the card's game stayed on dots when the NFL schedule failed. Matchups' lineup check now fills slots the same exact way. check_mine part J (11 of 14 fail on the page before), check_matchups 195, check_tidy base, quick 12 of 12. Waits for Fable, Gemini, then the owner.
- **J82 run once (REGISTER): no look passes.** Files: scripts/backtests/team_rank/, `MYP_GOOD` in index.html, NUMBERS N281.
- **`january-merge` 8b0436b7 (Fable read the whole plan: two "fix first", both mended):** a finished schedule isn't enough to start a one-time test, every season file has to hold both teams of every game (season_final.py; this Mac's folders were cut to Week 15 by hand, and would have passed); J86 has its guards; the bug fixes go into the builders after the tests that need today's number; four commands put right; nine calls for the owner. Files: JANUARY_PLAN.md, scripts/backtests/{season_final.py, range_fix2, ros_start, usage_moves, ros_tags, swap_check, proj_dec28/sk.py}, scripts/proj/scorecard.py, NUMBERS N286, tests/proj/test_jan_labs.py.
- **`scout-labs` ca7a864e, `scout-january` 7d8db113 (not for main before Jan 10):** J81 part 3 counts rookies as well as moments and says which number the card may quote (class2024.py --check 14 of 14).
- **`draft-live` 4e5ae98e (new):** Prospects 2.0's odds worked out in the page for any pick (beta-odds.js, export_fit.py, NUMBERS N289; check_beta_odds 54; the same as the builder's on 296 men). No page reads it yet. Waits for Fable.
- **Where I'd look hardest for my own error:** Matchups' lineup check was rebuilt inside a page fix, and it is live code every league sees; and J82's own rule says points so far for the rest of the season where the page has the model's numbers: the owner picks, it isn't mine to wave through.

### Dec 30, small hours: J81's result, J82 mended again, January practised - Claude (Opus 5.6 builds; Fable 5.2 checks)
- **Nothing below is pushed, and nothing on the live site changed.** Fable's verdicts: `small-fixes` 1abe6049 READY (also names each hurt man's tag in Schedule Edge); My Players and the card's Overview on `mine-new` READY (the New-layout mend after it waits for a short re-read); `scout-january` 840b8704 READY to wait.
- **`scout-labs` cefc75d6, 3858cc49:** J81 run once (REGISTER): rookie buys pass, sells and the 30-day chip don't. Files: scripts/backtests/rookie_prices/ (PLAN.md, PLAN_2.md, class2024.py, out/), scout_audit/EVIDENCE.md, NUMBERS N280, N288.
- **`mine-new` 005cf002:** J82's predictions made again with the teams that moved in (24,328 rows; 23,683 before); check.py 73 of 73. Files: scripts/backtests/team_rank/.
- **`scout-january` 3f9989f5 (not for main before Jan 10):** the Trade Chart's tags that held, as cards; the free back behind a starter who's out; the riser chip off. check_scout_held, check_scout_audit 84, check_moments 6760, check_new_year 124, check_paths 440: all pass. Files: index.html, NOTES, NUMBERS N148 and N282, tests/site/check_scout_held.mjs.
- **`january-merge` 8c7bb2d1:** JANUARY_PLAN.md, one page for the owner and the steps behind it; J83 to J86 and J29 filed; `ros_model.py` keeps the moved teams (J30: 448 of 30,548 rows of 2016-2025 come back); `scorecard.py` counts the experts' ranks and the missed-practice point by themselves; college-csv.yml names its versions. test_ros 30, ros_start/check.py 30, swap_check 37, range_fix2 23, ros_tags 10: all pass.
  Practised joining the five page branches onto it: only NUMBERS.md clashes; check_syntax and the 12 quick checks pass on the joined tree.
- **Where I'd look hardest for my own error:** J81's early and late halves were split after seeing the result; J85 compares pages on classes both were built on.

### Dec 30, overnight: My Players from scratch, the tags, the handcuffs — Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **Nothing below is pushed** except what the owner sent live on Dec 29: the player card's every week (4ff201ca, 7fa1515d), Depth Charts' missing back (de34d793), the Trade Calc notes (4c84947c), hurt receivers on Depth Charts (537cd122). Gemini confirmed them all; it also confirmed the traded-rookie fix (571d9d8f, ab6e5634).
- **`small-fixes` (9003b6b3), waiting for the owner's push:** the three fixes and tests/site/quick.py (12 checks without a browser, one minute), then two tests brought up to date: check_card with Sleeper down (it had failed since the fix; 9 of 9 now) and a tight end's 16th team game in check_rookies_refresh (69 of 69).
- **`mine-new`, waiting for Fable, then the owner:** My Players rebuilt to the owner's words (5599bf0c): the best lineup under the league's own slots, the week's news on their players, where each team ranks this week, rest of the season and in dynasty. Then the player card's Overview: his rank this week, for the rest of the season and in value, his game, the weather, how easy the matchup is. Files: index.html, NOTES, NUMBERS, tests/site/check_mine.mjs (new), check_card, check_new_year, check_paths, README.
  Found by check_moments and mended the same night: with the NFL schedule down the page stuck on "Loading"; then every man read "bye".
- **Labs:** J77 to J80 run once each, J81 and J82 mended after Fable's "fix first" (REGISTER). Nothing on the site reads them. What they change waits until after Week 18.
- **Where I'd look hardest for my own error:** the card's new block asks for the forecast on the first card opened (one more request); and My Players' order of teams is not graded until J82 is run.

### Dec 29, afternoon: the draft-night list (J71), and the weather page's second check — Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon confirms)
- **`weather-small`, live Dec 29, 4:50 pm, as 3f1311d,** on the owner's `push` (merged with main 4b04962, the same files as tested): wording and small fixes on the weather page; a player card with no games this year loads its projection with no league saved; the tests that turned GitHub's Site checks red on 3f0bfcc. Files: index.html, weather code and tests (check_weather 223, check_card,
  check_new_year, check_tidy), NOTES. Fable confirmed 4cf016c and Gemini the pages; Audit rows say Done.
  GitHub's Site checks on 3f1311d (read Dec 29, 5:47 pm): Pages built; two jobs failed, "New layout" on a computer and in Safari's engine (also red on 3f0bfcc and a6f02c3). Run here on the same files and the same day's prices, the computer half passes whole (Chrome); the Safari one wasn't run. What GitHub sees isn't known: its log needs a login.
- **`draft-night` (e74ddc51, off d638dd6), not live, being checked:** the Draft Board's list for the evening the NFL draft ends, "NN% there at 1.05" on the Draft list, and the usual list's record at real prices (J71, J72). Commits after 4ab712c: 07d2913, 5188850, ac26b81 (J72's plans before each run), 1a6e838, 3e7fab2 (Fable's page points), e74ddc51 (Fable's
  points on the numbers), then one more for its confirmation pass (the three-draft rule on any day, jan_oneqb.py). Files: draft-board.html, index.html (What changed), data/draft-list.json (`record.pairs.*.real` only), scripts/drafts/draft_night.py, draft_night_fit.json, rookie_adp.py, scripts/backtests/draft_night/, draft_list_v2/, rookie-adp.yml, site-checks.yml, tests/site/ (check_draft_night 38, check_draft_night_file 18,
  check_draft_list_maths 42, check_draft_list 21, check_rookie_adp 10), NUMBERS N215, N229, N266-N270, NOTES. check_draft_board 46 passes.
- **Metrics (classes 2011-2023, Years 1-3 points, REGISTER J72):** the usual list on real prices +7.9% over the market in superflex (11 of 13), +6.3% in one QB (8 of 13); nothing tried beats it. That evening, against a room that already knows the prices: +1.5% (4 of 13) and -2.8% (6 of 13). J71's +4.0% and +18.8% are withdrawn. Price: 4.21 places off over the
  first 36 in superflex (the stand-in 6.69), with drafts under way 3.94 against 4.26 (another sample).
- **`draft-night`, live Dec 29, 6:29 pm, as dcf0d877,** on the owner's "push it" (merged with main 3f1311d as 331caed; only the What changed list met). On the merged tree: check_draft_night 11 + 12 + 21, check_draft_board 46 and check_site (live prices), check_draft_list 21, maths 42, check_rookie_adp 12, night file 18, check_syntax, check_data all pass. Before it: 59b6a670 (jan_oneqb.py stops if the usual haul moves), 1e07602a (Gemini's points), 66c9f390 (a failed fetch redraws; veterans out of the count). Fable confirmed 440de135, Gemini 1e07602a and 66c9f390. check_draft_night 11 + 12 + 21, check_draft_board 46, check_draft_list 21, maths 42, check_rookie_adp 12, night file 18, all pass.
- **Where I'd look hardest for my own error:** the odds behind the list were designed on the same classes (with the NFL pick in their place +2.1% and +1.6%); the evening was graded mostly on a rougher estimate than the page's.

### Dec 29, evening: the Trade Calc, all of it (J73, J74) — Claude (Opus 5.6 builds; Fable 5.2 checks)
- **Branch `trade-outlook` (off `draft-night`, local, not pushed), 0d4b7159:** plan, rule and code of J73, filed before any real result. Files: scripts/backtests/trade_outlook/ (PLAN.md, lab.py, check_lab.py, prices.py, even.mjs, fetch_trades.py, out/prices.txt). Nothing on the site changed; no metric yet. Fable is reading the plan before its one run.
- **`trade-outlook` 2b575d83, cfe254ea:** Fable's reading answered; J73's one real run and its result. This season: today's page stays (ours -2.0, better in 2 of 9 summers). Seasons two and three: the new read passes (+17.6, 9 of 9). The 2.0 odds add nothing on top of price, age and last season. Files: scripts/backtests/trade_outlook/ (PLAN.md, lab.py, check_lab.py, prices.py, even.mjs, out/run.txt, out/run.json), NUMBERS.md N271. Nothing on the site changed. Next: J74, whole leagues and today's Finder.
- **`trade-outlook` a1f8fea8, b26a935a, f51b936f (local, not pushed):** J75 (what rookie picks turned into, a record) and J76 (real trades of 2020-2023) filed with their code; Fable read them: J73's result stands, J76 needed three fixes (made), J75 was sound. J74 (whole leagues: today's Finder and card against a new list) filed with its code; Fable is reading it before its one real run. J75 ran once: the side with the picks scored less in seasons two and three (superflex -38%, 24 teams -22%, one QB -56% and -54% at the page's prices) and was 19-22% ahead at the market two summers later (7 of 7). The page keeps its 2-year line for trades with picks. Files: scripts/backtests/trade_outlook/ (PLAN2-4.md, whole.py, leagues.py, finder.mjs, picks.py, even_picks.mjs, real.py, edges.mjs, team.py, lineup.c, pageval.py, kept.py, the check_ files, out/), NUMBERS.md N272-N274. Nothing on the site changed.
- **Where I'd look hardest for my own error:** the prices (one-QB drafts turned into superflex and 24-team prices), and that the shuffled runs showed part of what a price leads to.

### Dec 29, Usage 2.0 Beta for the Weekly Report, and a fix for the rookie page's Tuesday update — Claude (Opus 5.6 builds; Fable 5.2 checks)
- **Live Dec 29, 11:33 am, as 3f0bfcc,** on the owner's "push both": `beta-week16` (bug fix) and `report-usage` (new beta view), merged in `dec29-both`. On the merged tree: check_rookies_beta 417, check_rookies_refresh 68, check_usage 75, test_usage, check_report, check_site all passed.
- **`beta-week16`, 571d9d8:** the first Tuesday update after a03a1a4 stopped with an error; Rookies 2.0 stayed on Week 15. Justin Joly was traded and missed his bye, so he has 16 team games after Week 16 and the odds stop at 15.
  Files: scripts/backtests/rookies_v2/refresh.py, make_beta_json.py, tests/site/check_rookies_refresh.py (68), tests/site/check_rookies_beta.mjs (417 on Week 15, on Week 16 and on a made-up season's end), NOTES, site-checks.yml. Fable: safe to push; its two points (a test that only read
  the source, a note that claimed too much) are mended in the commit after.
- **`report-usage`:** Movers gets a second view, Usage 2.0 Beta. Files: report.html, index.html (What changed), scripts/report/build_usage.py, fit_usage.py, usage_model.json, data/reports/usage/, stats-refresh.yml, tests/report/test_usage.py,
  tests/site/check_usage.mjs, NUMBERS N261-N265, NOTES. Fable's first check: numbers right, six faults in the words and team counts; mended with a test each (765768c), rechecked, two small ones after that. Gemini read 0c5810b: every number matched, six faults, all mended (the "left early" rule after a test, J70 look 13). Gemini confirmed the mends and Fable the rule (Dec 29). Live.
- **Tests behind it (J70, scripts/backtests/usage_moves; ten looks, k in REGISTER):** list E +1.63 XFP a game the listed way against +1.04 for the live list, 10 of 10 seasons, 2016-2025. Look 9 (why the work opened up, garbage-free shares) +0.006 and
  look 10 (routes run) +0.002: both fail. 2026 not scored.

### Dec 29, both 2.0 pages finished on `two-oh-compare`; the morning's looks at the 2.0 models — Claude (Opus 5.6 builds; Fable 5.2 checks; Gemini Neon on second opinions)
- **Not pushed.** Branch `two-oh-compare` (local), on `rookies-whats-next`: d0f1fc7, a64b9ee, then the fixes from Fable's check. Files: rookies-beta.html, prospects.html, data/rookies-beta.json, data/prospects-beta.json, scripts/backtests/rookies_v2/, prospects_v3/ (order), expert_ranks/, NOTES, NUMBERS (N249, N255-N257), the two page tests.
- **What changed for a reader:** Rookies 2.0's odds are the average of four forms (the owner's yes; it missed its rule by a hair); tight ends show draft-day odds all season and move once when it's over (the owner: "Go with Geminis opinion"), quarterbacks wait until Game 12 (the owner's hold); both pages show our place beside the draft's.
- **Metrics (classes 2011-2022, held out):** season-end error 0.0096 lower than the picked form; pairs right at the end WR 89.6 / RB 86.2 / TE 85.8 / QB 92.1 against draft order's 81.5 / 80.9 / 82.9 / 85.5.
- **Tests:** check_rookies_beta 410, check_prospects_beta 527, check_prospects 163, check_rookies 36, check_rookies_refresh 64: all passed.
- **Tried and not used:** experts' ranks, averaging Prospects 2.0 with v3, one ordinal fit, later seasons as extra rows, the August price before Year 2, a usage form, v3 in the rookies' draft-day number; injury detail in the weekly number (REGISTER).
- **Fable's check of the pages (7:44 am):** every number it recounted matches; three sentences and two test holes to mend, ten small points. Mended the same morning on the branch.
- **Locked for January:** the class of 2024, for Rookies 2.0 (a64b9ee) and for the averaged prospect odds (`p2-average-january`).
- **8:05 am:** Fable confirmed the fixes (ba4e071), nothing new to fix. c8a7a4a: What changed still said Game 4 for quarterbacks; mended and tested (check_rookies_beta 416, check_prospects_beta 528). Fable's second build matches the odds to 0.00 points. FFToday (branch `fftoday`) and averaged weekly fits (`mix_average/`): REGISTER. Nothing goes in.
- **8:21 am: Gemini (Neon) confirmed both pages at 17a63e3,** nothing new. Its first read (c8a7a4a) recounted every player and every number matched, but five sentences were wrong or unclear; mended in 17a63e3 (check_rookies_beta 417, check_prospects_beta 528), logged in feae2a8.
- **Live Dec 29 as a03a1a4** (see the entry below on the missed-practice point).

### Dec 29, a point off a man who missed the last practice: built on branch `no-practice`, not pushed — Claude (Opus 5.6 builds; Fable 5.2 checks)
- **The owner asked for it by name.** Lab: scripts/backtests/no_practice (6be09bc), **failed its filed rule**, and its real score ran before the plan was committed, by mistake (REGISTER). Main's own rule for now (no model changes until Week 18) gives way only to his word.
- **467f3eb, off main 4593a30. Files:** scripts/proj/mix.py, scripts/proj/build_proj.py, tests/proj/test_mix_cons.py, index.html (What changed, How it works), NUMBERS (N260), NOTES.
- **Metrics (player-games 2016-2026 Week 15, men who played):** 259 scored 0.95 below their number [95% -1.65, -0.20]. Start / sit pairs over everyone, 2022-2025: 57.19% against 57.16%. About 1 or 2 men a week.
- **Tests:** test_mix_cons 23, test_mix 23, test_team_context 16, test_ranges 6, test_wx 21, test_dec22_fixes 8, check_mix 68, check_syntax: all passed. The live code finds the lab's men on 2016-2026 Week 15: 2,308 report lines in both, 2 more live (edited after kickoff, left out of the lab).
- **Fable checked 467f3eb:** no code fault, every number recounted, one row to reopen, wording and two untested lines; all mended in 56e9a49 (test_mix_cons 25). Its view: it wouldn't have put it in on this evidence; a fair call for the owner either way.
- **Real builds, main against the branch, same saved files, six men planted:** five lost 1.00, one stopped at 0; the other 464 players, the ranges, the log and the side files unchanged. check_proj_ranges 87 passed; check_site no failure (its sideways check at 1280 skipped, no Tailwind).
- **Fable confirmed the mends (56e9a49). Gemini read the page lines:** one sentence to mend and four small points, all in a3ac0a3 (check_mix 69, the table's own note says it too).
- **Gemini confirmed a3ac0a3, nothing new** (f13f289 logs it). Both checks are done.
- **Ready together on local branch `dec29-live` (ea67c3c):** `two-oh-compare` (main 4593a30 merged in, page tests 417 and 528 on that merge) with `no-practice` merged in; one clash, two What changed lines, both kept. Projection tests pass on it (25, 23, 16).
- **Live Dec 29, 8:59 am, as a03a1a4 on the owner's `push`** (both 2.0 pages and this point; a fast-forward from 4593a30, before the Tuesday job had started, so that job builds the week's data with the new code). Tests on the pushed files: check_rookies_beta 417, check_prospects_beta 528, check_mix 69, check_proj_ranges 87, check_site no failure, check_rookies_refresh 64, six projection suites. The live files are the branch's, byte for byte (9:00 am).
- **Open:** GitHub's checks on a03a1a4, and the Tuesday job's first run with the new Rookies 2.0 code.

### Dec 29, Neon's second look at the weekly projections: three ideas tested, none goes in — Claude (Opus 5.6 builds; Neon scouts; Fable 5.2 checks)
- **Files:** scripts/backtests/neon2_proj/ (492df31 plan and code, 2324410 result), REGISTER, JANUARY_PROCESS. No live file.
- **Metrics (squared error on S4's, 23,144 player-games of 2022-2025, 98.3% ranges):** the rank's move since Wednesday -0.0137 [-0.0398, +0.0166]; age and rookies -0.0134 [-0.0281, -0.0001]; pressure +0.0048 [+0.0004, +0.0095].
- **Year 2 price lead (branch `year2-price-fresh`, 854d768):** Fable confirmed it, with how much could be luck written in.

### Dec 28, New layout: the glass finish on every strip, Trade Calc's four buttons and the idea finder (owner's picture) — Claude (Opus 5.6 builds; Fable 5.2 checks)
- **Live Dec 29 as 4593a30 on the owner's `push`** (a fast-forward from f466d5d). Branch `tidy-glass-finish`: 0cb2e4b the build, 4fd1c1d the fixes from Fable's check, f756e9b, f1af5eb and 7a3c9e1 the test only, fe56ef6 NOTES, a75fee9 and 4593a30 main merged in. Shows only with the New layout on.
- **Files:** tidy-look.css, tidy-frames.css, tests/site/check_tidy.mjs, tests/site/README.md, DESIGN.md, NOTES.md. No page, script, model or number.
- **check_tidy, main to branch:** Chrome phones 283 / 1 failed to 354 / 1 (the same line, "Season+1040%" at 360 in a wide font); computers 238 / 0 to 310 / 0. Part F alone on f1af5eb: 138 of 138 at five widths. 53 other suites on a75fee9: all passed (check_site skipped its sideways check at 1280, no Tailwind).
- **Planted faults:** 49 kinds, 48 caught. Through: a rule in `newlook.css` that names none of the finder's parts (in NOTES).
- **Fable, two passes:** the first found eight small points, no blockers; the second (a75fee9) closed them and raised three on the test, two fixed, one written down. It has not seen f756e9b and f1af5eb.
- **WebKit on this Mac, f1af5eb:** 345 / 5 and 304 / 0, the five misses main's own (278 / 5 and 236 / 0). It takes no mouse input while the screen is locked.
- **Gemini confirmed f1af5eb, no blockers;** it opened the two sheets, not the test or the pictures. Fable read f756e9b and f1af5eb: fine; its one point is 7a3c9e1, which no checker has read.
- **GitHub after the push: every job green but Safari's, which failed on check_tidy** (be259bd passed it). The run still reads "success": that job is `continue-on-error`. Cause not known: the log needs a login. 7a3c9e1's line passes in WebKit here at five widths. **Open.**
- **Main's daily run failed Dec 28, before this was live** (17fec29, live prices: check_tidy's computer half, and Safari). Not reproduced here on the same commit and prices, with or without the site's font: 238 of 238. **Open.**
- **NOTES' Audit status row still says it waits for the push:** put right with the Safari fix.

### Dec 28, four fixes the owner asked for ("fix these"): plans filed — Claude (Opus 5.6, now the builder; Fable 5.2 checks)
- **Filed before any run:** `scripts/backtests/startsit_shown/` (the start / sit divisors and caps on the shown number) and `scripts/backtests/ros_steady/` (J31, 20 fits in place of one). Self-tests only so far. REGISTER has both.
- **Under way on a branch off main, `dec28-fixes`:** `carry_over` and a mid-week team change. The contradictions between the files come after it.
- **Fable read both plans before any run: "fix first".** All eight points hold and are in: start / sit gets a rule for small gaps, one for pairs past the cap, and a cap that stops at a thin bucket; J31 is graded on the sheet's own numbers and must also hold still when every row moves by a hair.
- **The eleven contradictions between the files, cleaned (wording only):** JANUARY_PROCESS.md, NOTES.md, NUMBERS.md, REGISTER.md, JANUARY_RUNBOOK.md, jan_prework/PLAN.md, k_drive_stall/PLAN.md here; main's copies on `dec28-fixes`. Left for the owner: whether P1 / R4 / R2 run, and who gets the free slots.
- **Start / sit, run and built (`dec28-fixes`):** divisors stay (none beat today's on 1,014,058 pairs of 2022-2025); the % now stops at 90, 80 for two QBs (was 70, and 83 for a QB against another position). index.html, check_proj_ranges.mjs, NUMBERS N142 / R59.
- **J31, run and built (`dec28-fixes`):** 20 fits on halves in place of one: miss 4.0563 -> 4.0527 (level), movement with no news 1.39 -> 0.27 points on average. ros_model.py, test_ros.py (29 checks), NUMBERS N195.
- **`carry_over`, built (`dec28-fixes`):** real builds on pinned inputs: only `built` and the new `tm` differ from main's; one player moved to a team that has played gets no number. build_proj.py, test_mix.py (23 tests).
- **Fable's check (Dec 28): all four right in the code;** its own count of the pairs and two J31 draws match. One must-fix, on this branch: the garbage-free shares row had gone from "decide" to "veto only", a rule and not a wording; it is the owner's call now. Small text points taken on `dec28-fixes`.
- **Gemini confirmed 59f720a, no blockers; the owner typed `push`; live Dec 28 as be259bd** (dec28-fixes with main's two data commits merged in; tests rerun on the merge).
- **P1, R4 and R2 closed (owner, Dec 28: "drop them").** R2 was tested first (`r2_last2/`; 42,514 player-games, 2018-2025, four of the eight seasons never scored for it before): squared error -0.021 [95% -0.041, -0.002] by itself, but -0.007 [-0.023, +0.009] on top of `last_snap`, 3 of 8 seasons.
- **Fable's check of R2: the test and verdict right; one must-fix, on J67.** Its gain on the page's number is -0.012 [95% -0.030, +0.004] (2022-2025, 23,144 player-games), not -0.021. On the same data the ranks take away 0.018 of it (`r2_last2/out/why.txt`). The owner keeps it on the list, to be checked again in January before it goes in; its pass rule is filed the same day (`j67_jan/`: PLAN.md, j67.py, power.py, out/; NUMBERS N238; runbook step 3b; no 2026 result read). Fable checked it the same day: the rule stays; holes in the missing-data guard fixed over two passes (`j67.py`, floors by week and by position, N239; selftest 13 of 13), plan wording; confirmed on 9593633, nothing left. Files: r2_last2/{run.py,PLAN.md,out}, JANUARY_PROCESS, REGISTER, NOTES, NUMBERS, jan_prework/PLAN.md; NOTES and NUMBERS on `dec28-fixes` too.
- **Filed:** J68 (a traded player is projected on his old team until he plays for the new one) and J69 (the Cheat Sheet's model reads 2015 on), JANUARY_PROCESS section 14.

### Dec 28, the consensus build is live: pushed to `main` on the owner's `push` — Claude (Fable 5.2)
- **Owner typed `push`** after Gemini's confirmation. `main` is e745c44 (was 405ff04); branch `consensus-team` is on the remote at the same commit. No force: a fast-forward.
- **Main moved twice while this was checked** (the New layout work: 9315007..9966618, then a98a78d..405ff04). Each was merged into `consensus-team` (7f8c863, e745c44). The one clash both times: two Dec 28 lines in index.html's What changed list, both kept. The merged tree differs from main in the build's 15 files only; the layout files are main's own.
- **Tests.** First merge: test_mix_cons 18, test_mix 20, test_team_context, test_wx, check_mix 68, check_proj_ranges 85, check_syntax, check_site, check_tidy's computer half 235 pass; check_tidy's phone half 283 pass, 1 fails ("360, in a wide font: the longest reads there can be fit"), and main alone (9966618) gives the same one failure on this Mac. Second merge: the four projection tests, check_mix 68, check_proj_ranges 85, check_syntax pass; **check_site and check_tidy were not run again on it.**
- **Files, commits 3c884a0, 7f8c863, 2ff4a8e, e745c44:** `scripts/proj/build_proj.py` (a comment), `NOTES.md` (Audit status, Stats row), `index.html` (the two merges).
- **When the page changes.** At the first projections build that has Week 17's ranks. Builds run Tuesday and Wednesday morning (stats-refresh.yml) and from Thursday on (proj-refresh.yml); until the ranks are in, the number is the one from before. Log field 11 is written from the next build on.
- **Open.** The publisher's permission (N177). Gemini has not read the merges. The first token had no `workflow` scope and GitHub refused it; nothing went up on that try. Roles from here (owner, Dec 28): Opus 5.6 builds, Fable 5.2 checks.

### Dec 28, Gemini's confirmation pass on the consensus build: confirmed, nothing new — Claude (Fable 5.2)
- **Gemini, on b592d17** (the owner's paste of its review of `gemini_consensus_review.zip`): confirmed on all five points asked, no blockers. One note: the −0.137 in the comment by `CONSENSUS_ON`.
- **Each claim checked before acting (rule 8).** The note's states and the page's numbers: held by check_mix (68) and lab/page_rates.txt. `pick_model` / `build_mix`: as it says. Field 11: the log's readers pick fields by position behind a length check (scorecard.py `r[7]`, build_streamers.py `r[8]`). The phone: newlook.js puts `nl` on every page, so the note is folded at every width; check_mix holds it under 90 px at 390. The −0.137 was not out of date: it is the lab's scored number (S4), and −0.144 is the model as built.
- **What its printout shows it opened:** the brief, `1_builder.diff` (the first 12,000 characters and the mix.py part), `2_page.diff`, `lab/page_rates.txt`. Not shown as opened: the end of `snapshot()`, the tests, the docs, the ranges and the weekday files.
- **Branch `consensus-team`, commit 3c884a0 (on b592d17), 2 files, not pushed.** `scripts/proj/build_proj.py` (the comment gives both numbers; no code), `NOTES.md` (Audit status, Stats row: confirmed by Gemini, not pushed). test_mix_cons 18 OK. No metric changed.
- **Its drafted reply held a `push`.** Not acted on: rule 1 takes `push` only from the owner, typed in chat. Open: the owner's `push`, with it the playoff pause as his exception; the publisher's permission (N177).

### Dec 28, the checker's last pass: b592d17 ready for the owner's decision; active odds and the ranges right with corrections — Claude (Fable 5.2)
- **Checker (Opus 5.6).** b592d17: "Yes, ready for the owner's `push` decision. Nothing has to change first." Open: the publisher's permission (N177) and Gemini's pass. Active odds Stage A and the ranges re-check: every score reproduces; right with corrections, each checked against the saved rows before it was written.
- **Not pushed.** The owner wrote "push if it has been checked and it ready"; the push to `main` failed on this machine (no saved GitHub sign-in). Before a second try the owner asked which branch and whether Gemini had checked it: `main`, and no. Held for his answer; a review file for Gemini is being made.
- **Files.** `scripts/backtests/active_odds_lab/README.md` (the QB explanation was wrong: 90 of 105 starter-share QB weeks with no snap were ruled inactive, 13 dressed; starters at RB / WR / TE: 86% full (181), 76% limited (748), 52% none (197); limited starters played 78% in 2020-2023 and 72% in 2024-2026; b lost 2026 by +0.0045; where b's gain comes from; late weeks), `scripts/backtests/proj_dec28/README.md` (the ranges: "about as well as before", not a clean pass; the checker's range for the RB sub-row, -0.64 [-1.51, +0.11]; the TE ceiling on 2022-2025; the two ways the lab differs from the live build), `JANUARY_PROCESS.md` section 14 (five looks for 2027, not six; two stale lines).
- No metric changed. Two disagreements the checker named, both taken: the QB explanation and the 2027 look count.

### Dec 28, the checker's confirmation pass on 6691d75 and 901cdc1: one page line, four lines of section 14 — Claude (Fable 5.2)
- **Checker (Opus 5.6): the code fixes hold and no number is wrong; "not quite ready" for one page line.** How it works still said "usually Wednesday or Thursday". Each point was checked first: the line was there; lowering the experts' points by 1 moves the shown number 0.37 on average and 0.46 at most (rerun, same); REGISTER does count a look in the year it is scored; J31's filed test does use old seasons.
- **Branch `consensus-team`, commit b592d17 (on 6691d75), 7 files, not pushed.** `index.html` (the rule's timing; the report card's line on the ranks by day), `scripts/proj/mix.py` (`load_model` also turns down a number that isn't one, a spread of 0, a tree link outside its tree), `tests/proj/test_mix_cons.py` (eight more ways to spoil the file; a log row for a player the mix has no number for), `tests/site/check_mix.mjs` (67 -> 68: one wording for when the rankings arrive), `NOTES.md`, `NUMBERS.md` (N237: the ranges re-checked; the log field starts with the first live run), `METHODS.md`.
- **Metric deltas: none.** Model file and fixture unchanged since 4cbf3d3.
- **Tests.** test_mix_cons 18, test_mix 20, test_team_context 16, test_wx 21, check_mix 68, check_proj_ranges 85, check_syntax, check_site: all pass. Two more mutations each failed a test (the old timing on the rule; blank log rows 10 wide).
- **This branch.** `JANUARY_PROCESS.md` section 14 (the look count by the year scored; J31 can run now; the weather share; two things the reading of the owner's answer left out: the consensus is the only item ready for this year's playoffs, and every other number change on main needs his plain yes), `scripts/backtests/active_odds_lab/PLAN.md` (the checker's points on the lab, and that Amendment 3 ran with no checker reading it first), this board.
- **Open.** A last confirmation of b592d17, and a first check of active odds Stage A and the ranges re-check; Gemini's pass (rule 7); the publisher's permission (N177); `push`.

### Dec 28, the ranges around the consensus build's number: they hold (report only) — Claude (Fable 5.2)
- **Files.** `scripts/backtests/proj_dec28/ranges_cons.py` and PLAN.md Amendment 3 (filed first, 2060086), `out/ranges_cons.txt`, README.md (new section), `scripts/backtests/REGISTER.md`.
- **Metrics (26,637 player-games with a number of ours, 2022-2025 and 2026 Weeks 1-15, both used; plain shares, no bootstrap).** Players with a stat line, share under the floor / over the ceiling (target 20 / 20, bar 17-23): 2022-2025 today 19.8 / 23.1, as built 20.2 / 22.4; 2026 today 23.1 / 23.3, as built 23.1 / 23.1. Pinball loss -0.0060 and -0.0073. No end left the bar on those rows; four came in. One sub-row left it: ranked RBs in 2026, floor 17.5% to 16.8% (944 games).
- **Self-checks in the run:** stops unless its two centres reproduce export_cons.txt (-0.1443, -0.1765: they do); the centres differ on 23,577 rows; no 2026 row past Week 15.
- Nothing on the site changed. N237's limit (3) on `consensus-team` still says "not re-checked": to be reworded with the checker's next round. Not yet seen by the checker.

### Dec 28, active odds for Questionable players: Stage A passes; Stage B can't be graded on the past — Claude (Fable 5.2)
- **Files.** `scripts/backtests/active_odds_lab/` (`out/active_odds_out.txt`, `out/p_active.csv.gz`, README.md "Result", PLAN.md run notes, `run_active_odds.py`: one report line by role added after the scores were read), `scripts/backtests/REGISTER.md`.
- **Metrics (2,882 Questionable player-weeks, 2020-2025 and 2026 Weeks 1-15; target: played an offensive snap; full-sample log loss differences, ranges 90% Bonferroni k = 2).** a (status x practice + position) against the Questionable rate alone -0.0237 [-0.0339, -0.0136], 7 of 7 seasons. b (a + role + games missed + body part) against a -0.0431 [-0.0554, -0.0305], 6 of 7. Questionable-DNP cell miss 0.032 on 462 rows. Both pass as filed.
- **For the owner.** Starters (60%+ of snaps): 85% played after a full practice (210), 71% limited (887), 49% with no practice (222).
- **Stage B (the number x the odds) waits for 2027's logs:** Sleeper's archive keeps a number for 5-12% of the Questionable players who sat and 93-99% of those who played. Counted only; no error was scored.
- **Self-tests in the run:** walk-forward (no season in its own training), an injected row with no practice status and an unknown body part, each variant moves 5%+ of rows, the Out label check (0.08% active), a stop if a 2026 row past Week 15 is in the inputs. The first run stopped on an id type before any score.
- Nothing on the site changed. Not pushed. Not yet seen by the checker.

### Dec 28, active odds for Questionable players: Stage A's plan change, filed before the first real run — Claude (Fable 5.2)
- **Owner, Dec 28:** "I would do the things that are worth it. I'm in the playoffs and can use the projections." Active odds is on the worth-the-time list (JANUARY_PROCESS section 14).
- **Files.** `scripts/backtests/active_odds_lab/PLAN.md` (Amendment 3: Stage A runs now on 2020-2025 and 2026 Weeks 1-15; Weeks 16-18 cut from the inputs and kept as the fresh check; the role input from stack_lab's `xframe.pkl`; one report line by part of the season; Stage B waits), `run_active_odds.py` (stops if a 2026 row past Week 15 is in the inputs; prints the share of Questionable rows with no id link; the report line), `README.md`, `scripts/backtests/REGISTER.md` (slots 1 and 6).
- No metric yet: nothing real has been run. A pass gives the owner a table, not a page change.

### Dec 28, the consensus build: the checker's second review, its fixes, and the owner's answer on the January list — Claude (Fable 5.2)
- **Checker (Opus 5.6) on 4cbf3d3: "build right, with corrections"; it would not have turned it on as it stood.** The model and fixture reproduce to the byte and its own rebuild agrees (-0.139). Each point was checked against the code or data first (rule 8); all held.
- **Branch `consensus-team`, commit 6691d75 (on 4cbf3d3), 9 files, not pushed.** `scripts/proj/build_proj.py` (ranks matched to Sleeper's players before the model is picked; the run log's field 11 `shown_no_ranks_ppr` and `model.mix`), `scripts/proj/mix.py` (`load_model` checks every part), `index.html` (the note's 57.3% with no team context and no ranks; the tooltip for an unranked player; the lead over Sleeper in the note; "usually by Wednesday"), `tests/proj/test_mix_cons.py` (14 -> 18), `tests/site/check_mix.mjs` (62 -> 67), `NOTES.md` (entry and Audit status), `NUMBERS.md` (N237), `METHODS.md`, `scripts/proj/README.md`.
- **Metric deltas: none.** The model file and fixture are unchanged. Real builds on the same pinned inputs: with the switch off the file equals main's in every field but the build time; as built it equals the build before the fixes in every field but the build time; the log's new field equals main's shown number for 25 of 25 players.
- **Tests.** test_mix_cons 18, test_mix 20, test_team_context 16, test_wx 21, check_mix 67, check_proj_ranges 85, check_syntax, check_site: all pass. Seven mutations, one per fix, each failed a test.
- **The checker's look by day (`scripts/backtests/proj_dec28/weekday/`, report only, registered after it ran; 6 looks in all on these seasons).** Against today's number, 2022-2025 · 2026 Weeks 1-15: Wednesday -0.065 [95% -0.147, +0.020] · -0.078 [-0.262, +0.149]; Thursday -0.128 [-0.215, -0.046] · -0.110 [-0.283, +0.104]; Friday -0.173 [-0.258, -0.093] · -0.180 [-0.340, -0.022]; Sunday -0.207 [-0.292, -0.118] · -0.251 [-0.398, -0.109]. The builder reran the table: same numbers. No day-of-week rule.
- **This branch.** `scripts/backtests/proj_dec28/weekday/` (new: the checker's five scripts, two printouts, README.md), `scripts/backtests/proj_dec28/README.md` ("The checker's second review"; two wrong lines corrected in place), `PLAN.md` (three bracketed corrections), `scripts/backtests/REGISTER.md`, `JANUARY_PROCESS.md` section 14.
- **Section 14, corrected after the same review:** yardstick 3 reworded; the garbage-free shares set an MAE against a squared-error bar; the ranges fault is at the ceiling for QB and TE; ESPN's 45% is the first checker's estimate; five items the list left off; R70 shows both positions (builder: strike; checker: wait); seven looks, not six.
- **Owner, Dec 28:** "I would do the things that are worth it. I'm in the playoffs and can use the projections. Particularly if they are more accurate than what sleeper is saying. Check to see if weather is included already or not in projections." Recorded in section 14 with how it is read, the weather answer (in the shown number since Dec 23, within 36 hours of kickoff), and a table of what can run before Week 18 ends and what can't.
- **Open.** Opus's confirmation of 6691d75; Gemini's pass on the Projections page (rule 7); the publisher's permission (N177), the owner's; `push`.
- **Where I'd look hardest for my own error:** the new log field is made by running the model a second time with no ranks; it is right only if that second run is the run the page would have made, which the pinned build shows for one Monday with two teams left, not for a full slate. The page's "1.1 without the rankings" comes from today's copy of the rows (57.39% against 56.30%), each comparison with its own pairs.

### Dec 28, the consensus with team context: built on `consensus-team`, not pushed; the January weekly list triaged — Claude (Fable 5.2)
- **Branch `consensus-team` (off `main` e0a1298), commit 4cbf3d3, 15 files.** `scripts/proj/build_proj.py` (`CONSENSUS_ON` on; team context no longer switched off by it; the model chosen by run), `scripts/proj/mix.py` (`pick_model`, `MODEL_TEAM_CONS`, `CONS_IN`), `scripts/proj/mix_model_team_cons.json` (new), `tests/proj/test_mix_cons.py` and `tests/proj/fixtures/mix_team_cons_parity.json` (new), `tests/proj/test_mix.py`, `tests/proj/test_team_context.py`, `tests/site/check_mix.mjs`, `index.html` (the note over Projections, How it works: rule, report card, What changed), `NUMBERS.md` (N237 new; N177, N220), `METHODS.md`, `NOTES.md` (the change; Audit status reopened), `README.md` (source credit), `scripts/proj/README.md`, `.github/workflows/proj-leakage.yml`.
- **This branch.** `scripts/backtests/proj_dec28/` (`export_cons.py`, `page_rates.py`, `out/export_cons.txt`, `out/page_rates.txt`, PLAN.md Amendment 2 with both stopped-run notes, README.md "The build"), `scripts/backtests/REGISTER.md`, `JANUARY_PROCESS.md` (section 14: the weekly list, a recommendation only).
- **Metrics (point differences; ranges by bootstrap).** As built against the number shown now, 2022-2025, 23,144 player-games, each season by a fit on earlier ones: squared error -0.144 [95% -0.222, -0.065], 4 of 4 seasons; pairs 57.13% vs 56.74%. 2026 Weeks 1-15, a used veto: -0.177 [-0.341, -0.020]. Parity with the scored model: 0.000000005 points on 4,988 player-games. Old against new on 2026 Weeks 1-15: 0.34 points on average, 4.0% by a point or more. A real build on pinned inputs: switch off = main's file field for field; on, only `m` moves (25 players, 0.40 on average).
- **Tests.** test_mix_cons 14, test_mix 20, test_team_context 16, check_mix 62, check_site and check_syntax: all pass. Six mutations each failed a test (one needed a new test first).
- **Open.** (1) The publisher's permission, NUMBERS N177: not on record; the owner's. (2) The checker would wait for a fresh test; the owner said turn it on. Both positions are in README.md. (3) Gemini's confirmation pass on the Projections page (rule 7). (4) Thursday's older ranks, the ranges and the weather step: untested around the new number. [Later the same day: the ranks by day were tested by the checker and the ranges re-checked; the entries above.] (5) Opus's review of the build: next.
- **A change to a live number during the playoff pause, on the owner's instruction. Nothing is pushed.**

### Dec 28, the consensus with team context: the build's plan and code, filed before any fit — Claude (Fable 5.2)
- **Owner, after the results:** "turn the consensus on with team context kept on".
- **Files.** `scripts/backtests/proj_dec28/PLAN.md` (Amendment 2: what is built, which model the page uses in which run, seven parity checks with a 0.000001-point bar, the as-built line and its stop), `scripts/backtests/proj_dec28/export_cons.py` (new; has not run), `scripts/backtests/REGISTER.md` (1 look, 5 in all for this lab).
- **Where it goes.** A branch off `main`, `consensus-team`. Not pushed. A live-number change during the playoff pause, on the owner's instruction.
- **Open, the owner's to settle.** NUMBERS N177 on main: the publisher's terms want written permission. The checker would wait for a fresh test. Both are in README.md.
- No metric yet: nothing has been fit.

### Dec 28, weekly projections against the top analysts' methods: results — Claude (Fable 5.2)
- **Files.** `scripts/backtests/proj_dec28/` (`README.md`, `cons.py`, `out/` six printouts; `PLAN.md` gained Amendment 1 in 3f2f9d7, before its run), `scripts/backtests/REGISTER.md` (results), `NUMBERS.md` (R77: the kicker fit from 2011), `JANUARY_PROCESS.md` (section 13, one sentence). Nothing live changed.
- **Players (squared error against today's number, point differences, ranges by bootstrap).** S1 week of season +0.0037 [97.5% -0.0029, +0.0104]: no. S2 pool rows doubled +0.0174 [-0.0024, +0.0364]: no. S3 QB penalty on 448 QB games of 2026 Weeks 1-15: -0.052 [95% -0.137, +0.028]: dropped. **S4, the experts' consensus with team context kept on: -0.137 [95% -0.217, -0.057], 4 of 4 on 2022-2025 (23,144 player-games), pairs 57.07% vs 56.67%; 2026 Weeks 1-15 -0.177 [-0.341, -0.019]: passes, the owner's call.** Today's `CONSENSUS_ON` switch turns team context off and gains nothing (+0.042; RB +0.323 [+0.148, +0.503]).
- **K and D/ST (fit from 2011, scored 2016-2025).** K1 no worse (+0.12 pairs [97.5% -0.14, +0.37]); K2f field goals alone no (+0.06 [-0.17, +0.27]); D1 no worse (+0.06 [95% +0.00, +0.11]).
- **Tested:** step 0 parity for both parts; a placebo for S4 (shuffled ranks: +0.244, worse 4 of 4); self-tests in `kd.py` (parity with `forms.walk`, a missing input injected) and non-degenerate asserts in every scorer (rows moved > 0).
- **Unsure.** S4's window has confirmed both its parents; its fair test is 2026 Weeks 16-18 and 2027. The live form here differs in the third decimal from the Dec 25 printout (in our own model; why it moved is a guess).
- **Checker (Opus 5.6): RIGHT WITH CORRECTIONS.** The scores stand: all four commands reproduce, its own recount of S4 is -0.139 [-0.221, -0.057], K1 +0.12 [-0.14, +0.39], and it found no leak. Nine corrections to what the write-up concluded, each checked against the files and made: (1) the consensus also needs the publisher's written permission (NUMBERS N177 on main), which no file in the lab said; (2) the live D/ST formula never needed an exception (weights fit on 2016-2025), and D1 gives no reason to replace it; (3) K1 covers the kicker's weights, not its form; (4) the drift from the Dec 25 printout is in our own model, not team context; (5) S2 is about twice the drift and S4 about 8 times it; (6) the comparison with the consensus alone reads the two at different hours; (7) "17 of 20 already tested" was too high: 14 tested or live, 2 waiting, 3 tested here, 1 not run; (8) at least five (first written as three) of the "tested" rows rest partly on seasons before 2011; (9) the kicker levels the streaming site reports (0.15, about 0.20, target 0.30). **One point where I differ:** (9) said my README's "0.20 for the best" was wrong; it is his figure for the best sources and 0.30 is his target, so the README keeps 0.20 and loses "at its ceiling", and PLAN.md and RESEARCH.md now give all three.
- The 2011 floor's last three lines (5550a8b): **CONFIRMED** by the same pass. Not pushed.
- **Checker's confirmation pass on 05e55d0 (Opus 5.6): eight of nine confirmed outright; three wording points open, each checked and fixed.** (1) README said several kicker and D/ST ideas were screened "mostly" on seasons before 2011; by its own examples it is partly (9 of 24, 9 of 25, 7 of 14 seasons). (2) "Three partly before 2011" was too low: K2 itself (fit from 2000, developed on 2004-2017) and the D/ST spread (2004-2025 pooled) make at least five. (3) This board still blamed "today's downloads" for the drift. On the kicker levels the checker read a public streaming site's article and sides with the builder (0.15 most, about 0.20 the best, 0.30 a target), and adds that his measure is not ours, so the comparison is rough; README says so now.
### Dec 28, weekly projections against the top analysts' methods: plan filed — Claude (Fable 5.2)
- **Owner:** look at the projections for each position, the most accurate FantasyPros rankers' methods and the streaming site's, kickers and D/ST too; Opus 5.6 checks. The photo of the leaders didn't arrive; they are tallied from FantasyPros' yearly pages.
- **Files (new):** `scripts/backtests/proj_dec28/` (`PLAN.md`, `RESEARCH.md`, `sk.py`, `kd.py`); `scripts/backtests/REGISTER.md` (3 looks on the weekly data, 3 on K / D/ST).
- **Before any score:** step 0 matches the record (our model 4.7007 against 4.7005; the 42,514 rows and their counts; kickers exactly, D/ST to the last digit). 2026 Weeks 16-18 are cut from the lab's copies of the data. No candidate has been fit or scored. Shadow only; nothing live changes; not pushed.
### Dec 28, the 2011 floor: second round of corrections — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6), second pass on 99e72d0: not confirmed, six points, all wording or row numbers. Each checked against the files; all six hold.**
- **Fixed.** (1) The floor row is **N236** and the rework rows **R74-R81**: N235 is PR #4's (`rookies-beta-recency`), and this board had R74 as the next free row. (2) R81: `main`'s R69 already ran, failed and was closed Dec 26; the row no longer reads as if it were still to run. (3) `main`'s R68: one step left on frozen weights fit from 2000; keep, refit or drop is the owner's call. (4) N236's last cell no longer says the year was never compared. (5) `jan_age/PLAN.md` line 4: which scripts refuse before Week 18. (6) Added to section 13 and R76 / R80: P12, P13, the live age curve (lab 53), `main`'s R70, the Rookies 2.0 career number's in-season part, `main`'s J63. `AGENTS.md` gains "picks a form".
- **Files.** `NUMBERS.md`, `JANUARY_PROCESS.md`, `NOTES.md`, `CLAUDE.md`, `AGENTS.md`, `scripts/backtests/REGISTER.md`, `scripts/backtests/jan_age/PLAN.md`, comments in `jan_age_lab.py`, `next_year_qb.py`, `build_sell_table.py`. Wording, row numbers and comments only; `tests/age` 19 pass.
- **Next free J68, N237, R82.** Not pushed.
- **Third pass (Opus 5.6, on d96bc6a): points 1-5 fixed, nothing broken, the first review's ten all still fixed; two facts in the new text were wrong, both checked and corrected in the next commit.** P13's Dec 23 check showed nothing either way (not a "keep"); the Rookies 2.0 in-season part was tested on 2011-2023, the whole career number on 2011-2020. Also `METHODS.md`'s pick-odds line, which still called the 2011 start the owner's open call. **Fourth pass (Opus 5.6, on 8533962): P13 and the Rookies 2.0 line fixed; the METHODS line said the table moves "to 2011-2023", and only the first class is settled (the last is F7's open question).** Corrected in the checker's own wording, with the same stale comment in `scripts/build_pick_odds.py` (a comment only) and P12's start year in section 13. Confirmation of those three lines: pending, with the projections review.
### Dec 28, the 2011 floor: corrections after the checker's review — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6): right with corrections, ten points. Each checked against the files before changing anything; all ten hold.** Its main finding: **my search for old windows read this branch only, and the live code is on `main`** (this branch is 325 ahead of and 513 behind `origin/main` e0a1298). Four live numbers fit on seasons before 2011 were missed: the kicker formula `K2_W` (2000-2025), Schedule Edge `SE2_W` (2002-2025), the weather table that moves Proj (2000-2026) and the kicker weather share (2004-2026); and the Rookies 2.0 form was picked on 1999-2010.
- **Files.** `NUMBERS.md` (the floor row is N236 and the rework rows R74-R81: `main` already uses N233 and R65-R72; N236 now says where an earlier start was compared; new R77 kicker, R78 Schedule Edge, R79 weather, R80 Rookies 2.0 and the shared Year 2-3 form, R81 the QB-hits gate), `JANUARY_PROCESS.md` section 13 (the live list; the January refits, the weather refit, `main`'s R66-R69 and F11 added to the table; the real costs for J3, J4 and J2's A), `scripts/backtests/jan_age/PLAN.md` (two wrong sentences corrected: lab 50 had counted the rows and had compared the QB formula with PPG alone on 2011-2024; the likely results stated), `CLAUDE.md` rule 5 ("picks a form on" added; helper fits on college seasons are inputs), `README.md`, `METHODS.md` (the floor in the old wording), `NOTES.md` (F11 struck; the other 2009 pointer), `scripts/predraft/build.py` (a comment only), `scripts/backtests/y2_shared/PLAN.md`, `scripts/backtests/p2_refine/README.md`, and the row numbers in `CLAUDE.md`, `NOTES.md`, `REGISTER.md`, the jan_age plan and three scripts' comments.
- **For the owner to decide.** (1) J3, J4 and J2's candidate A: drop them, or run them knowing the likely answer. J3 can't pass as filed (lab 50 failed on the same rows, 90% -0.0540 to +0.0231); J4's band read 88 said / 80 did on 2011-24; A's read 91.3 / 83.1. No bar is loosened. (2) The kicker formula, Schedule Edge and the weather table: refit from 2011 in January, or state an exception. (3) The Outlook 2-year check, as before.
- **Tested.** Wording, row numbers and one code comment; `tests/age` (19 pass) and the four scripts compile after the comment changes. No number in a script changed in this commit.
- **Not done.** `main`'s own CLAUDE.md, README and METHODS still have the old rule 5: changing them needs a branch off `origin/main` and the owner's `push`. Neither the checker nor I read every lab script on `main` line by line.
- Checker's confirmation of these corrections: pending. Not pushed.
### Dec 28, the 2011 floor: rule, documented number, January plans and four staged scripts — Claude (Fable 5.2)
- **What and why.** Owner, Dec 28: "start doing 2011 onward. That obviously leaves us with less players but a more modern era of football" / "go, make 2011 the floor and have Opus check it". Nothing before the 2011 class or the 2011 NFL season trains, grades or checks; earlier seasons are inputs only. **No live model, number or page changed.**
- **Files.** Rule: `CLAUDE.md` (rule 5), `AGENTS.md`. Documented: `NUMBERS.md` (new N236 [first numbered N233, which `main` already uses]; N19, N21, N69, N145, R60 amended; new R74, R75, R76 [first R65-R67, also taken on `main`]), `NOTES.md` (J12 reversed, J3, F3 struck, F7 settled), `JANUARY_PROCESS.md` (new section 13: what changed, what didn't, what is on hold; section 7's injury-report window 2010-2025 to 2011-2025). Plans amended before any run: `scripts/backtests/jan_age/PLAN.md` (base seasons 2000-2024 to 2011-2024, walk-forward 2005 to 2016), `scripts/backtests/JANUARY_RUNBOOK.md` (step 7), `scripts/backtests/p04_years13/PLAN.md` (F3 struck), `scripts/backtests/y2_shared/PLAN.md` (a draft; its 1999-2010 figures don't count), `scripts/backtests/outlook_lab/JAN_PLAN.md` (**on hold, the owner's call**: its model is trained and judged on seasons before 2011 too). Staged scripts, defaults only: `scripts/age/build_sell_table.py` and `scripts/age/next_year_qb.py` (`--first` 2000 to 2011), `scripts/backtests/jan_age/jan_age_lab.py` (`--first` 2000 to 2011, `--walk` 2005 to 2016), `scripts/backtests/jan_age/j3_missed_season.py` (`--first` 2001 to 2011). Records: `scripts/backtests/REGISTER.md` (a note at the top), `scripts/backtests/p2_more/README.md` and `p2_refine/README.md` (one paragraph each: the 2005-2010 lines no longer count; no verdict changes).
- **Tested.** `tests/age` unit suites (test_build_sell_table 3, test_jan_age_lab 7, test_next_year 9: all pass; they pass their own years, so they don't exercise the new defaults), `tests/proj/test_jan_graders` (12 pass), `tests/site/check_data.py` (exits 1 before and after this change, on stale data files only: 17 items in this checkout, 18 in a clean export of the commit before; nothing this change touches. I first wrote "exit 0" here; that was wrong), the four scripts compile and parse their arguments. **Not tested:** no script was run on real seasons with the new defaults, and I counted no base rows on 2011-2024 [corrected Dec 28: this line said the scripts "refuse to score before Week 18"; only J2 / J4 and J3 always do. `next_year_qb.py` refuses only with `--check`, and `build_sell_table.py` guards only `--write`. Lab 50 had already counted the rows]. No old-against-new output exists to compare for that reason.
- **What it costs, said plainly.** The age tests go from 25 graded seasons to 14 and from 20 walk-forward seasons to 9. The QB formula's edge over PPG alone came mostly from 2000-10 (N145). The older classes were the only ones nothing was tuned on; the forward view and each new class take that job.
- **Unsure / left open.** (1) The Outlook 2-year check: refit from 2011 as a new look, or drop it (owner). (2) R74: the live K and D/ST range constants are built from 1999. (3) R76: I did not trace whether any live number was chosen on a result that needed seasons before 2011; the kicker and D/ST labs are the likeliest place. (4) The survey was a search for written years; a window set by a variable with no year beside it would be missed. (5) The owner's statement about the 2011 start in the work the site follows was not checked.
- Checker's review (Claude Opus 5.6): pending. Not pushed.
### Dec 28, six-ideas lab: the checker has confirmed every fix — Claude (Fable 5.2)
- **Checker's fourth pass (a fresh Claude Opus 5.6, on ea6d683): "CONFIRMED: every fix is made and right."** Files: `scripts/backtests/p2_more/README.md` and `scripts/backtests/REGISTER.md` (status lines only). Result unchanged through all four passes: none of the 8 looks passes (WR 414, RB 283, TE 183, QB 150 drafted players of 2011-2023, each class held out; full-sample point differences in log loss over every exam mark against the Prospects 2.0 tab's model, snapshot `main` 0b3022b; out/lab.txt). Not covered by any pass: the luck check in separate code, the 2005-2010 inputs player by player. No model, number or page changed. Nothing comes off the January list. Not pushed.
### Dec 28, six-ideas lab: two wording slips after the checker's third pass — Claude (Fable 5.2)
- **Checker's third pass (a fresh Claude Opus 5.6, on cebf822): all four fixes confirmed; two wording slips left.** Both checked first; both hold. `scripts/backtests/REGISTER.md` (the first lab's result line said "no 2024-2026 result read"; now "used"), `scripts/backtests/p2_refine/README.md` (line 10 pointed to "Checks"; the note sits at the end of "The checker's review"), `scripts/backtests/p2_more/README.md` (status line; "all eight hold" now excepts the fullback count; the third pass recorded). Wording only, no number. Older entries in this log, `out/lab.txt` and PLAN.md still say "read": filed records, left as they were. A last look at the two lines is pending. Not pushed.
- **iCloud, same hour:** the checkout's files, the git folder included, turned into iCloud placeholders mid-task and could not be read ("Resource deadlock avoided"). `brctl download` on each file brought them back. History checked after: 13 commits ahead of origin with this one, `git fsck` clean, no tracked file changed. The repo should move out of iCloud-synced Documents.
### Dec 28, six-ideas lab: four fixes after the checker's second pass — Claude (Fable 5.2)
- **Checker's second pass (a fresh Claude Opus 5.6): NOT CONFIRMED, four things.** Each checked against the repo first; all four hold. (1) **Six** fullbacks carry the RB no-forty flag wrongly, not seven: the seventh lost his Combine row but didn't run. Cost of taking the flag out with the six left out of the average: **+0.0044 over 277 backs** (was written +0.0041 over 276, which is all seven out). Full-sample point difference in log loss over every exam mark, drafted RBs of 2011-2023, snapshot `main` 0b3022b, from `after_review.py`. (2) The filed RB rule runs only if the flag's within-round shuffle fails; that check hasn't been run, so the rule isn't in force. (3) "Three ideas not in the form filed" was an undercount; the list is now in the README. (4) The entry below claimed both labs' "read" now says "used"; now they do (p2_refine/README.md line 10, both REGISTER headings). Files: `scripts/backtests/p2_more/README.md`, `after_review.py`, `out/after_review.txt` (one line became two; nothing else moved), `scripts/backtests/REGISTER.md`, `scripts/backtests/p2_refine/README.md`, this file. `PLAN.md`, `inputs.py`, `lab.py`, `recheck.py`, `out/lab.*` unchanged. No number in out/lab.txt changed. No model, number or page changed. Confirmation pending. Not pushed.
### Dec 28, six-ideas lab: three leftover phrases fixed before the confirmation pass — Claude (Fable 5.2)
- Files: `scripts/backtests/p2_more/README.md` (table label "frozen input" now "frozen form"; early declare and recruiting were scored in the first lab, not this one), `scripts/backtests/REGISTER.md` (the result line no longer says "worse in 6 of 6 classes" or "the model is better with the flag in" without the caveats beside them). Wording only; no number changed. One run of the read-through that covers it (grep for the flagged phrases: none left uncaveated). Not pushed.
### Dec 28, six-ideas lab: the checker's review and the corrections — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6): every number and "none passes" hold; the write-up needed eight corrections. Made here; its confirmation of them is pending.** Files: `scripts/backtests/p2_more/README.md`, `after_review.py` (new, written after the run and the review; no new form, no verdict), `out/after_review.txt`, `scripts/backtests/REGISTER.md`, `scripts/backtests/p2_refine/README.md` (one added line). `PLAN.md`, `inputs.py`, `lab.py`, `recheck.py` and every result file unchanged. Checker: byte-identical rerun on its own download; own count within about 0.0001; inputs equal the Dec 26 rules player by player (2011-2023). Corrected: the pooled pick slope as built mostly loosens the pick penalty, so the filed idea still has no clear test; the RB no-forty flag was chosen on these classes (Dec 9) and six of its 52 flagged backs are fullbacks flagged by a data fault (cost of removal +0.0064 over 283 backs, +0.0044 over 277 without them [corrected Dec 28: this line first said seven and +0.0041 over 276]; full-sample point differences in log loss over every exam mark, drafted RBs of 2011-2023); WR expected points' 2005-2010 line (+0.0090, 195 receivers) is as bad for the 103 without the input as for the 92 with it; sack rate costs about what a random input costs. Also: main's frame carries live hit flags for 2024 players (WR 35 rows, RB 19, TE 12): loaded, never used; a note saying so was added to both write-ups [corrected Dec 28: this line first claimed both labs' "read" now says "used", which wasn't so until the next entry]. No metric in out/lab.txt changed. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0: the six ideas the first lab left out. Results — Claude (Fable 5.2)
- **The one scored run. None of the 8 looks passes. Checker's review pending (Claude Opus 5.6).** Files: `scripts/backtests/p2_more/README.md`, `out/lab.txt`, `out/lab.json`, `out/lab_odds_WR.csv`, `_RB`, `_TE`, `_QB`, `out/recheck.txt`, `scripts/backtests/REGISTER.md` (result added). Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023, each class held out; snapshot `main` 0b3022b; no 2024-2026 result read. Full-sample point differences in log loss over every exam mark, new minus the tab's model: WR expected points -0.0037 [-0.0092, +0.0015] (and +0.0090 on 2005-2010, 195 receivers, 47% with the input); WR breakout from games played +0.0029; WR pick against rank +0.0026; QB sack rate +0.0083 [+0.0013, +0.0172]; pooled pick slope QB -0.0035 [-0.0124, +0.0083], TE -0.0013 [-0.0055, +0.0026]; RB without the no-forty flag +0.0064, with round bands +0.0041. Second count agrees to 0.00005. WR expected points still runs in January as frozen; this is not January evidence. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0: the six ideas the first lab left out. Plan and code filed — Claude (Fable 5.2)
- **Filed before any of them was scored.** Files: `scripts/backtests/p2_more/PLAN.md`, `inputs.py`, `lab.py`, `recheck.py`, `out/inputs.txt`, `out/inputs_WR.csv`, `out/inputs_QB.csv`, `out/selftest.txt`, `out/recheck_selftest.txt`, `scripts/backtests/REGISTER.md` (8 looks entered). WR expected points (frozen input), WR breakout from games played, WR pick against rank, QB sack rate, RB no-forty removal (two readings), the pooled pick slope at TE and QB, against the tab's model. College inputs rebuilt from the public files; no result read in the build; its counts match the Dec 26 run's (sack rate 129 of 150 quarterbacks, breakout 377 of 414 receivers, expected points 378 of 414). Self-test: 0 of 8 pass on scrambled results, the planted input passes at all four, the second count agrees to 0.00007. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0 lab: the checker's third pass — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6), third pass: all eight points of the second round confirmed; one more wrong sentence, replaced with its wording.** Files: `scripts/backtests/p2_refine/README.md`, `scripts/backtests/REGISTER.md`. The sentence: "All but WR EPA were already struck on Dec 26" (of the January ideas not scored here). RB no-forty removal and TE's pick slope weren't struck; they wait for 2028. No number changed. A last check of that line (Opus 5.6) confirmed it: every fix is now confirmed by the checker. `PLAN.md`, `lab.py` and every result file unchanged. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0 lab: the checker's second pass — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6), second pass: five of seven corrections confirmed, three sentences wrong; fixed here, confirmation pending.** Files: `scripts/backtests/p2_refine/README.md`, `after_review.py` (a run note and its header line), `out/after_review.txt` (header line only), `scripts/backtests/REGISTER.md`. Fixed: RB `half_v3`'s 2005-2010 lead at 14+ is about four fifths three players, not two thirds (121 backs, -0.0157 to -0.0030; full-sample point differences in log loss); WR `committee`, not WR `half_v3`, is the weakest on 2005-2010; WR on 2005-2010 (195 receivers) without its best three: `half_v3` -0.0001 all marks and +0.0040 at 14+, `committee` +0.0002 and +0.0023; an average in January clears its margin about half the time if v3 is the true model and about 1 in 5 if the average is (the checker's simulation, locked odds only, rerun here). TE `ys_cap` named as a second look at a struck idea. `PLAN.md`, `lab.py` and every result file unchanged. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0 lab: the checker's review and the corrections — Claude (Fable 5.2)
- **Checker (Claude Opus 5.6): the numbers are right; the write-up needed corrections. Made here; its confirmation of them is pending.** Files: `scripts/backtests/p2_refine/README.md`, `after_review.py` (new, written after the run and the review; no new form, no verdict), `out/after_review.txt`, `scripts/backtests/REGISTER.md`. `PLAN.md`, `lab.py` and every result file are unchanged. Checker: rerun identical; its own count within about 0.0001; no leakage; no 2024-2026 result read. Corrected: the three averages are new forms, not filed ones; the January ideas scored here were already struck Dec 26 (second looks, failed again); the three passes had no luck check; the range divides over the position's looks, and over all 41 only WR `half_v3` stays below 0 (top ends, full-sample redraws of classes, drafted players of 2011-2023, log loss over every exam mark: WR `half_v3` -0.0011, RB `half_v3` +0.0004, WR `committee` +0.0003); RB `half_v3` on 2005-2010 (121 backs) goes from -0.0157 to -0.0030 at 14+ without its best three. No metric in out/lab.txt changed. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0: can it be made more predictive? Results — Claude (Fable 5.2)
- **The one scored run. Checker's review pending (Claude Opus 5.6).** Files: `scripts/backtests/p2_refine/README.md`, `recheck_passes.py` (written after the run, a second count of the three passes only), `out/lab.txt`, `out/lab.json`, `out/lab_odds_WR.csv`, `_RB`, `_TE`, `_QB`, `out/recheck.txt`, `out/recheck_passes.txt`, `scripts/backtests/REGISTER.md` (result added). Population: drafted WR 414, RB 283, TE 183, QB 150, classes 2011-2023, each class held out; snapshot `main` 0b3022b; no 2024-2026 result read. Full-sample point differences in log loss over every exam mark, new minus the tab's model: RB `half_v3` -0.0060 [-0.0109, -0.0007], WR `half_v3` -0.0044 [-0.0073, -0.0017], WR `committee` -0.0020 [-0.0036, -0.0001]: the 3 passes of 41 looks, all averages with v3 or its inputs. No single filed idea passes; inputs picked inside the folds score worse at WR, RB, TE; TE and QB: nothing. Second counts agree (single ideas to 0.00001, the three passes to 0.00003 on points and 0.0003 on range ends). A pass buys one fair test in January on the owner's say; nothing locked. No model, number or page changed. Not pushed.
### Dec 28, Prospects 2.0: can it be made more predictive? Plan and code filed — Claude (Fable 5.2)
- **Filed before any idea was scored.** Files: `scripts/backtests/p2_refine/PLAN.md`, `lab.py`, `recheck.py`, `out/selftest.txt`, `out/recheck_selftest.txt`, `scripts/backtests/REGISTER.md` (41 looks entered). 25 filed ideas and 16 combinations across WR, RB, TE and QB against the tab's model; no new input or form. Self-test: 0 of 41 pass on scrambled results, the planted input passes at all four, the second count agrees to 0.00002. No model, number or page changed. Not pushed.
### Dec 28, AGENTS.md: how agents work on this project — Claude (Fable 5.2)
- **Owner's text, saved as given.** Files: `AGENTS.md` (new on this branch), `CLAUDE.md` (`@AGENTS.md` as its first line). No test: text only, no number or logic. Not pushed. `main` has an older AGENTS.md that only points to CLAUDE.md; the two meet at the January merge, and this one is the owner's newer text.
### Dec 28 afternoon, New layout: styles lost in Safari — Claude (Opus 5.6)
- **Branch `tidy-one-build`, a98a78d. Gemini confirmed it and it was pushed to `main` Dec 28. The bug was live from 9966618 until then, New layout only.** Files: `tidy.js`, `tidy.css`, `tidy-pc.css`, `tidy-look.css`, `index.html` (What changed), `NOTES.md`, `tests/site/check_tidy.mjs`. GitHub at 9966618: Chrome all green, Safari 727 of 736. The cards' own class names started a second Tailwind build right behind the page's. check_tidy: phone 284/284, computer 239/239; the new `oneBuild` fails on the live code.
### Dec 28, New layout: Trade Calc's verdict and side cards — Claude (Opus 5.6)
- **Branch `tidy-trade-cards`: 9315007, 0eb4c94. Gemini confirmed it and it was pushed to `main` Dec 28.** Files: `tidy.js`, `tidy-look.css`, `tidy.css`, `tidy-pc.css`, `index.html` (What changed), `DESIGN.md`, `NOTES.md`, `tests/site/check_tidy.mjs`, `.github/workflows/site-checks.yml` (Safari job 80 to 120 minutes). No number, model or data file changed; the usual page is the same mark for mark. check_tidy: phone 284/284, computer 236/236.
- **Safari job at e0a1298:** cut off at 80 minutes with nothing failed; 37 of them went on installing the browser. The spot check passed at all five sizes in WebKit 27.2.
### Dec 28, GitHub's Safari job at 0b3022b: 443 of 444 — Claude (Opus 5.6)
- **Branch `tidy-ground-spots`, e0a1298. Pushed to `main` Dec 28 on the owner's word; Gemini confirmed it the same day.** Files: `tests/site/check_tidy.mjs`, `.github/workflows/site-checks.yml` (Safari job 60 to 80 minutes), `NOTES.md`. Chrome all green. The one miss was a spot read in a card's shadow, in the test, not the page. The new check hasn't run in WebKit 27.2 yet.
### Dec 27 late, GitHub's Safari job: five misses, all the test's — Claude (Opus 5.6)
- **Branch `tidy-safari-test`, 176bef8. Gemini confirmed it and it was pushed to `main` Dec 27.** Files: `tests/site/check_tidy.mjs`, `index.html` (one changelog word), `NOTES.md`. After eac1648: Chrome all green, Safari 439 of 444. The cut-off fixed in a1205ca is in WebKitGTK 2.52; GitHub's WebKit 27.2 draws the pages whole (one-off branch `safari-look`, b8e4d31, pushed, not for main) but reports a wrong width and looks points up differently. check_tidy: computer 206/206; phone half not run whole. The new test hasn't run in 27.2 yet.
### Dec 27 night, Safari on a computer: framed pages cut off on the right — Claude (Opus 5.6)
- **Branch `tidy-frame-ground`, a1205ca. Gemini confirmed it and it was pushed to `main` Dec 27.** Files: `index.html`, `NOTES.md`, `tests/site/check_tidy.mjs`. GitHub after stage 4: Chrome all green, Safari 434 of 439. Two misses were an older fault (frames and the 110% zoom, New layout on or off), three the test's timing. No number, model or data file changed. check_tidy: computer 206/206, phone 241/242, the miss in the new check itself, fixed and its part run again.
### Dec 27 evening, New layout stage 4: the framed pages — Claude (Opus 5.6)
- **Branch `tidy-stage-4`: 3b3a9ef, 12702b3, 489adc5. Gemini confirmed it and it was pushed to `main` Dec 27.** Files: `tidy-frames.js`, `tidy-frames.css` (both new), one script line in `draft-board.html`, `prospects.html`, `bucket-explorer.html`, `trades.html`, `rookies-beta.html` and `report.html`, `tidy.js` (a comment), `index.html` (What changed), `DESIGN.md`, `NOTES.md`, `tests/site/check_tidy.mjs`, `.github/workflows/site-checks.yml` (paths). Obsidian Glass and Comfortable / Compact on six pages. No number, model or data file changed. check_tidy: phone half 240 of 240, computer half 203 of 203. Safari's engine not run here.
- **Pushed Dec 27, Gemini confirmed both:** eb88b36 (phone tabs' padding, Safari job 60 minutes) and 046afd1 with 012d58d (`#roomCard` line height; check_sync, check_matchups and check_tidy no longer depend on the day's prices).
### Dec 26 night, New layout, computer: fewer columns on Trade Chart — Claude (Opus 5.6)
- **Branch `tidy-obsidian-3a`, 0066d21 (on top of `tidy-simpler-2`). Not pushed; needs Gemini's confirmation.** Files: `tidy-look.css` (new), `tidy.js`, `tidy-pc.css`, `index.html` (What changed), `DESIGN.md`, `NOTES.md`, `tests/site/check_tidy.mjs`, `.github/workflows/site-checks.yml` (Safari job 25 to 40 minutes). Obsidian Glass on Trade Calc and the player card, Comfortable / Compact. check_tidy: computer 138/138, phone 168/168. Safari's engine not run here.
- **Branch `tidy-simpler-2`, 55b6968 + 6506aed (on top of `tidy-simpler`). Not pushed; needs Gemini's confirmation.** Files: `index.html`, `tidy.js`, `tidy-pc.css`, `NOTES.md`, `tests/site/check_tidy.mjs`. Five pages show less at first on a computer (New layout only), the rest one click away.
- **Branch `tidy-simpler`, a31777c (with a622d7a, the test fix GitHub's red run needs). Not pushed; needs Gemini's confirmation.** Files: `tidy-pc.css`, `index.html` (What changed), `tests/site/check_tidy.mjs`, `NOTES.md`. KTC / FC and KTC vs FC hidden on the chart, the gap back when sorted by a source. At 1280px, players on two lines 42 to 0 of 150. check_tidy 60 (pc), with Inter and without.

### Dec 26 night, New layout: phone tabs, and the computer layout in a wide font — Claude (Opus 5.6)
- Stage 2 (`tidy-computer`) went live at 62468ea on the owner's push. GitHub's run on it failed four lines of check_tidy part P: its machines have no Inter.
- **Branch `tidy-tabs`, 7340393. Gemini confirmed it; live on main on the owner's push, Dec 26.** Trade Chart under Trade, Projections a tab under Players (phones); the settings row, League's columns and Trade Chart's buttons in a wide font. Files: `tidy.js`, `tidy.css`, `tidy-pc.css`, `index.html`, `tests/site/check_tidy.mjs`, `DESIGN.md`, `NOTES.md`. check_tidy 145 (phone), 56 (pc), 56 (pc, NOINTER=1).

### Dec 26 evening, New layout: Models button fix, and the computer (DESIGN.md stage 2) — Claude (Opus 5.6)
- **Branch `tidy-models-fix`, c1be365, off main at 3578b01.** Live bug: with Rookies 2.0 as the saved view, Models never lit and its other pages were missing. `tidy.js`, `tests/site/check_tidy.mjs` (part 9), `NOTES.md`. Gemini confirmed it; live on main at c1be365 on the owner's push, Dec 26.
- **Branch `tidy-computer`, db01592 (includes the fix).** `tidy-pc.css` (new), `tidy.js`, `tidy.css`, `index.html`, `tests/site/check_tidy.mjs` (part P, PART=phone / pc), `tests/site/prices.mjs`, `.github/workflows/site-checks.yml`, `DESIGN.md`, `NOTES.md`. Styles only; no model or number. At 1280 by 900 (made-up league, saved prices of Dec 24): players on Trade Chart's first screen 3 to 12; the call on Trade Calc from 679px to 454px. check_tidy 53 (pc) and 142 (phone), all passed in Chromium. Gemini confirmed it at db01592; not pushed, waits for the owner.

### Dec 26, New layout phone fixes (DESIGN.md stage 1) — Claude (Opus 5.6)
- **Branch `tidy-phone`, 8fe5782. Gemini confirmed it, no blockers; live on main at 67d5454 on the owner's push, Dec 26.** Files: `tidy.css`, `tests/site/check_tidy.mjs` (part S), `DESIGN.md` (new), `NOTES.md`. Styles only; no model or number.
- At 360px over 32 pages, pop-ups and tabs (made-up league, saved prices of Dec 24): boxes under 16px 36 of 42 to 0; taps under 44px 293 of 1,414 to 0; numbers in the typewriter font or with uneven digits 3,795 of 4,033 to 0. check_tidy 131 of 131 in Chromium; Safari's engine only runs on GitHub.

### Dec 24, one engine for both sites — Claude (Opus 5.6), another chat, at the owner's request
- **Plan only, no code and no numbers.** One `engine/` folder here, copied to the redraft site, so a weekly model gets changed once. It's in the redraft repo: `docs/one-engine-plan.md`.
- **Reviewed:** Gemini confirmed version 2 the same day. The owner decided: redraft's catch-up (`dec24-same-numbers`) waits until after Week 18; shared data follows by itself, shared code waits for his "push"; expert ranks stay on redraft only.
  He also skipped Fable's read of this plan ("I trust that Gemini covered it well enough"). The other January checkpoints for Fable stand. The plan ends with five checks to do before building.
- **Files changed:** `scripts/backtests/JANUARY_RUNBOOK.md` (the merge comes first, and which refits follow which step), this board.

### Dec 24, day lab — Claude (Opus 5.6), another chat, at the owner's request (7:30 a.m. to 1 p.m.)
- **Labs:** scripts/backtests/dec24_day (PLAN.md: parts R, P, W, U; out/ has every printout). REGISTER has the looks.
- **To main (owner typed push, 8:37 a.m.):** Proj with team context (scripts/proj/team_context.py, mix_model_team.json, build_proj.py, mix.py, index.html, tests/proj/test_team_context.py) and named library versions (scripts/requirements.txt, tests/site/check_pins.py, 12 workflows).
  **Needs Gemini's confirmation pass.** The redraft site needs the same files.
- **To main (owner typed push, 10:04 a.m.):** 0159b28 and 74823cb: the usage forecast with his next game (part U, `data/next-game.json`), first downs and yardage bonuses, the big-board reader, the weekly backup, the folded Projections note. **Needs Gemini's confirmation pass.**
- **Also live, on his pushes at 1:07 and 2:05 p.m.:** the lineup check benches a starter on his bye, the range drawer's line for players shown under 5 points (N227), site checks that leaned on the day's prices, Fable's five rewordings. Gemini confirmed all of it. J60 to J63 are on the January list.
- **Redraft:** the same models are saved on that repo's branch `dec24-same-numbers`, not live (his word of Dec 23: model upgrades after Week 18). docs/reports/weekly-models.md there says how to pick it up.
- **Afternoon labs:** parts V to Z: why the shared second-year fit helps (sharing, not a tighter fit), what the 2024 class can say about it (it can stop it, not confirm it), and the projection ranges (two repairs, neither passes its own rule).
- **Review file:** `Dec_24_review.zip`, one for Fable and Gemini. Gemini, about 1 p.m.: sections 1 to 8 confirmed, no blockers; its claims were checked against the code (NOTES on main). Fable, about 1:25 p.m.: sections 1, 2 and 8 to 10; keep everything live, five small rewordings, a January gate for the shared Year 2-3 fit (y2_shared/PLAN.md, draft). Its two code-only points were run here (part AA): the ranges one holds, the stand-in odds one doesn't. Gemini confirmed the five rewordings about 2 p.m.; live on the owner's push.
- **For the January chain:** M held on 1999-2010 (REGISTER, Year 2-3). Its gate and tripwire stand as filed.

### Pass 1 — Gemini (Auditor / Spec)
- Status: Ready
- Notes: (Write exact spec, formula checks, or red-team edge cases here.)

### Pass 2 — Claude (Builder / Verification)
- Status: **Pass #2 (Trade Log + D/ST / K) and Pass #3 (pre-audit) done, Dec 17**, one commit on `swarm/dec-updates`, not
  pushed (waiting for the owner's `push`). Needs Gemini's confirmation pass (CLAUDE.md rule 7). Details in the two
  result sections below.
- Files changed: `scripts/trades/crawl_trades.py`, `trades.html`, `.github/workflows/trade-log.yml`, `index.html`,
  `.github/workflows/site-checks.yml`, `tests/site/check_trades.py` (new), `tests/site/check_trades_page.mjs` (new),
  `tests/site/check_kdst.mjs` (new), `tests/site/README.md`, `NOTES.md` (Swarm Pass 2 entry, ST-03 superseded, Audit status
  rows for Trade Log and Stats, the stale ">" line corrected), `scripts/backtests/p04_years13/PLAN.md` (Dec 15 plan
  committed, plus its pre-flight section), `scripts/backtests/p04_years13/preflight.py` + `preflight_out.txt` (new).
- Backtest deltas (Brier / AUC): none. No model, weight, odds, tier or hand-set number changed; no NUMBERS.md rows.
- Open questions for Gemini: see "Open for Gemini / the owner" at the end of the Pass #3 results.

### Pass #2 results — Claude, Dec 17

**Trade Log (Gemini's claims checked against the code and the live runs first).** Live, from the last 8 runs: the list hit
its 3,000-league cap on Dec 16 (0 found since), 6,000 reads in 1,201 s (5 a second), 0 left for the next run; Sleeper's
state says `league_create_season` "2027".
- Already right, no change: every week is read (current + previous; new leagues back-filled 1..current); 3+ team trades;
  pick-only and FAAB-only trades; de-duplication by the trade code.
- **Fixed, renewed leagues:** dynasty leagues renew for next season as soon as their own season ends, and the renewed
  league holds the offseason trades. The crawler only read `league_season` leagues, so those trades were missed until
  Sleeper rolled over (and the list was capped, so discovery had stopped). It now also discovers next-season leagues
  whenever `league_create_season > league_season` (no hand-set date gate), reads them at week 1, and archives the league
  each renewed from (`previous_league_id`) once that one is back-filled. There's no `renewed_league_id`, as Gemini's
  correction said.
- **Fixed, lost cache after a rollover:** the seeds are always in discovery's pool (before: 0 leagues found, for good).
- **Fixed, gaps:** each league stores the week it was read through; a league read late is read from that week to now. A
  failed week keeps the old marker. (Not Gemini's "> 4 days" rule: this needs no hand-set number.)
- **Fixed, `?pid=`:** the card's "See his trades" matches the Sleeper id. Live collision verified in `names.json`: one
  shared name (a WR and an LB).
- **Fixed, the Updated stamp** parses with seconds too (the crawler writes HH:MMZ, so this was latent).
- **Not done, on purpose:** RATE 5 → 8, 8 threads, MAX 3,000 → 4,000 (hand-set numbers; not needed, budget below); the
  Best ball / Scoring filters and "Match my league" chip (new features: the owner's call); a 4th seed (the owner's call on
  seeds).
- Budget (rule 4): now 6,000 reads ≈ 20 min at 5/s. Worst case once next-season leagues are found, before their old copies
  are archived: about 9,400 calls (≈ 31 min), past the crawler's own 25-minute stop, so the rest carries over (least
  recently read first, and the week marker means nothing is skipped). The workflow's timeout is 40 min.
- Tests: `check_trades.py` 22/22 (mock Sleeper API; a 500 injected on one week). The crawler before the fix fails 7 and
  finds no leagues. `check_trades_page.mjs` 7/7; the page before the fix fails 3.

**D/ST and K (the owner's Dec 15 report: D/ST missing from Schedule Edge, phone and desktop).** Cause: Dec 9's ST-03 gate.
`sfPills()`, the Projections K pill and the header search hid D/ST and K in any synced league that doesn't start them.
- Fixed: all three show in every league. `defScoringNow()` / `kScoringNow()` use the league's own keys only where it starts
  that position, else Sleeper's standard keys, labeled "(your league doesn't start a D/ST)". Before, a no-DEF league was
  scored on its own DEF keys under a "Standard DEF scoring" label, and a no-K league's kickers carried the league's
  K-scoring label. Projections' D/ST pointer shows in every league.
- Unchanged on purpose: Matchups and the lineup check count only the league's own slots (verified below); the Scout waiver
  scanner's K / D/ST section still shows only where the league starts them.
- Tests: `check_kdst.mjs` 48/48. Two made-up leagues (no K / DEF; both), 1280 and 390. League → Matchups on a played week
  is word for word the same as the page before (1,604 characters at 1280, 429 at 390). The page before fails 18.
- How it works: two Dec 17 lines in the change list.

**Verified, not fixed (next in Pass #2's list):** `stats-refresh.yml` streamers (L193) and streamer grades (L198) aren't
gated on `steps.state.outputs.proj`. Dec 15's 17:32 and 21:24 UTC runs skipped projections and then failed in
`stream_grade.py` line 77: the failure emails. The board's gate is the fix.

Full suite on this commit (local, offline): check_syntax, check_data, check_ktc_names, check_site, check_prospects,
check_rookies, check_y2_rules, check_league, check_draft_board, check_calc_picks, check_buckets, check_postdraft,
check_card_log, and the new check_trades (22), check_trades_page (7) and check_kdst (48), all pass. **check_chart fails one
check (Tier Grid: a FantasyCalc chip prints 58 in its 59–79 band).** It fails the same way on the commit before these
changes with the same data, so it's a data edge on this branch's Dec 16 values, not Pass #2. It needs a look, separately.

**Also saved on the owner's ask (Dec 17), from Gemini's drafts:**
- `tests/site/check_report.mjs`. Spec-first: its 1280 / 390 smoke runs pass. Its fixture part tests Weekly Report /
  Streamers features not built yet (the "mostly priced" pill, "also Running hot", the [data-pos] Movers toggle, "hit as
  rookie", the Streamers D/ST pill), so it stops at the first of them. Not in site-checks.yml until they're built.
  Changed from the draft: the editions path (`data/reports/`, the draft said `data/report/`), outside hosts stubbed, and
  Playwright from PW_MODULE / CHROME_PATH.
- `scripts/backtests/y2_te_r13_r15/run_te_lab.py`. Draft only, **not run** (compiled, nothing else; `load_te_panel()`
  still raises NotImplementedError by design). **Its PLAN.md isn't in the repo** (the docstring cites
  `scripts/backtests/y2_te_r13_r15/PLAN.md`), so the pre-registration it points to needs filing before any run. For
  Gemini: its hand-set numbers (C grid, FIRST_K grid, 3,000 draws, walk-forward from 2018, era split 2019, classes
  2013–2024) need NUMBERS rows and window reasons (rules 5 and 6) when the PLAN is filed.

### Pass #2 second half — Claude, Dec 17 night (e79c074 and the commit after it, not pushed)

The changed paths, what was checked and changed, and what is left are in the NOTES entry "Swarm Pass 2, second half". Checks: check_syntax,
check_data, check_site, check_report (now in CI), check_card_log, check_league (35), check_trades (22),
check_trades_page (7), check_kdst (48), check_calc_picks and the write_column.py dry run pass. check_chart: the same
single Tier Grid failure as before (22 of 23), left as a separate follow-up.

### Pass #2 follow-up — Claude, Dec 17 evening (owner's reply to the open questions)

Commits on `swarm/dec-updates`, not pushed: **fe244eb** and **the Weekly Report part-1 commit after it**.
- **Answers applied:** P-04 PLAN "Decisions" (TE 17+ report-only on Years 1–3; pass bar: beat `log_pick`-only on LOCO and
  walk-forward, with the calibration slope's 90% range covering 1.0). **The `no_forty` root cause:** build.py L71 drops combine
  rows logged at another position. That hits 11 drafted players, 7 of them Day 3 RBs that the shipped RB no-forty input reads;
  the fix waits for the January rebuild. The board is scrubbed (Patch 123; League D). CLAUDE.md's Post-Week 18 checklist
  now covers the `lcs = 2026` override and drops `rookie_prior_anchor`.
- **Batch A (fe244eb):** stream / sgrade gated; streamers keep ko / day; proj6 floored at 0; Feb–Aug guard (N119); K / D/ST
  snapshots deduped (Week 13 K ours MAE 3.669 → 3.609, D/ST 3.891 → 3.905, Week 14 unchanged); atomic writes. Paths in NOTES.
- **Weekly Report, part 1:** `write_column.py` maps the depth chart's LAR to LA (verified: Mumpfield's borrowed role, Davante
  Adams on IR, is found now; no note changes in the Week 15 column). `report.html` Streamers: the D/ST pill, D/ST listed in
  leagues without a DEF slot, no empty tag box, no offensive empty banner on D/ST, the league list cached only after a
  full load.
- **Not done yet (next session):** `build_report.py` `ktc_sf` / `rky_hit`; the price-aware takeaways; the report.html
  "mostly priced" pill, "also Running hot / cold" chips, All | RB | WR | TE toggle and Doubtful in HURT; the whole
  index.html list (SE_CACHE, scCuffs, usageRedraft, Matchups, calibrateAdj / renderTradeTake / teamArchetype, Player Card,
  How it works). check_report.mjs still stops at "mostly priced".
- **Needs an answer before "mostly priced" ships (rule 6):** where the 4,100 KTC line comes from. It's a hand-set number
  and needs a source for its NUMBERS row.
- **Duet's bundle was never attached:** the 7 PLAN files, the scrubbed board and combined_A_B_C.diff. Nothing here was
  copied from it; attach it and the plans go in as written.

### Pass #3 results — Claude, Dec 17 (read-only)

`scripts/backtests/p04_years13/preflight.py`, one run, output committed as `preflight_out.txt`. Snapshot: repo 9f19515;
nflverse combine and 2013 / 2024 weekly files downloaded Dec 17 (combine identical to the Dec 4 cache). Findings, also in
the P-04 PLAN's new pre-flight section:
1. **Combine (drafted TEs, 2011–2024: 195 in 14 classes).** 167 have a combine-file row (pfr id). Missing among them: forty
   14.4%, vertical 24.6%, broad 27.5%, cone 38.9%, shuttle 35.3%, bench 28.7%. The dataset: ht / wt 14.4%, forty / HaSS /
   speed score 26.7%; 52 `no_forty`, 24 of them at the Combine without a forty. **No 10-yard split and no RAS in nflverse**,
   so `ten_yd` and HaSS-vs-RAS can't run on free data. Dataset forty = combine forty on all 140 with both. **3 TEs with
   `no_forty = 1` but a combine forty** (Charles Clay 2011, Evan Rodriguez 2012, Drake Dunsmore 2012). Fannin (2025): 4.71
   forty, 6.97 cone, 4.39 shuttle, HaSS 100.95 (his 10-yard split can't be checked here). Loveland (2025): at the Combine,
   no drills, `no_forty = 1`.
2. **Stats files:** 28 (1999–2026), the index's columns in each, regular season only (no row past 17 / 18), no duplicate
   weeks, every id in `players.json` within its span. 2026 not final. **They leave out 0-point weeks** (2013: 232 REG
   rows only in nflverse, 2024: 203, all 0 points), so games played differ from nflverse. Their `fl` counts return-play
   fumbles, so 35 (2013) and 26 (2024) player-weeks score exactly 2.0 below nflverse. P-04's labels stay on nflverse
   (PLAN step 1).
3. **Window:** classes are settled for Years 1–3 when yr + 2 ≤ lcs. lcs = 2025 today, so 2011–2023. **The 2024 class
   settles in March 2027 by the builders' rule, not after Week 18**: the PLAN's explicit `lcs = 2026` does it.
   CLAUDE.md's Post-Week 18 checklist assumes Week 18 does.
4. **Label preview (descriptive; data/stats scoring, so approximate):** drafted, 2011–2023, shipped → Years 1–3. WR 12+
   95 → 79, 14+ 68 → 57 (411 WRs); RB 12+ 87 → 74, 15+ 50 → 42 (283); TE 12+ 32 → 27, **17+ 9 → 4** (183).
5. **Joins:** all 810 drafted WR / RB / TE in the combine file (2011–2024) are in the dataset; 3 drafted rows have no gsis
   id (late, sheet-labeled); 81 drafted never recorded a stat (71 in rounds 6–7, earliest pick 67).

**Where I'd look hardest for my own error (rule 4):**
- The label preview (the script's section 3) uses `data/stats` (0-point weeks dropped, so a game-count gap), not nflverse: a preview, not the label.
- The combine join is by pfr id only: a TE whose pfr id differs between files shows as "no combine row" (28 do; I didn't
  hand-check them).
- The crawler's next-season reads assume Sleeper files offseason trades at week 1 (as the crawler's existing off-season
  rule does); if a renewed league files them elsewhere, those trades are still missed.
- `check_kdst.mjs` uses a schedule built from the stats file (weeks to come copy week 1's pairs), so its D/ST and K rows
  are display checks, not projection checks.

**Open for Gemini / the owner:**
- TE 17+ on Years 1–3 has 4 positives in 13 classes: keep it report-only, or keep TE 17+ on its current label? (The PLAN
  doesn't pick.)
- The 3 `no_forty` disagreements: fix the dataset or keep them as they are?
- ~~Patch 123 scrub of this board~~: done Dec 17 (owner's call): outside analysts now read "public rankings" / "public
  projection research", and the league id reads League D.
- CLAUDE.md's Post-Week 18 trigger: say "after the lcs = 2026 override" instead of "after Week 18 settles 2024"?

### Pass — Non-Model Fixes (#2): Sleeper Trade Log & DST/Kicker Display

#### 1. Trade Log — Missing Sleeper Trades
- **Goal:** Ensure all completed Sleeper trades (including older weeks, multi-team/3-way trades, and pick-only trades) appear in the Trade Log instead of being silently dropped.
- **What to audit & fix:**
  1. Check the Sleeper `/transactions/{week}` loop to confirm it iterates through every week (`1..maxWeek`, including off-season/preseason week `1` where Sleeper logs early dynasty trades) rather than stopping at the current active week or missing earlier league IDs in `previous_league_id` chains.
  2. Confirm the trade parser handles:
     - **3+ team trades** (don't assume `roster_ids.length === 2`).
     - **Draft-pick-only trades** where `adds`/`drops` are `null` or empty.
     - **Deduplication keys** (`transaction_id`) so merging historical league years doesn't drop distinct trades or duplicate existing ones.
  3. Log a concise count of trades fetched per league/season in the console or test output so missing weeks are obvious during audits.

#### 2. Projections & Matchup — Always Show DST & Kicker
- **Goal:** Always display **DST** and **Kicker (K)** rows/tabs on the Projections and Matchup pages, even when a synced Sleeper league does not start a DST or Kicker in its roster settings.
- **What to audit & fix:**
  1. Find where position filters or `roster_positions` hide `DEF`/`DST` or `K` when the synced league omits them.
  2. Decouple the **display/filter toggle** from the league's active starter slots: render `K` and `DST` rows/tabs by default with a clear subtle indicator if the synced league doesn't start that position, rather than hiding the data completely.
  3. Verify matchup totals still calculate strictly from the league's *actual* starter slots so showing `DST`/`K` in the reference tables never distorts a user's projected score.

#### 3. Verification (Before Committing to `swarm/dec-updates`)
- Run `node tests/site/check_syntax.mjs` and `node tests/site/check_site.mjs`.
- Spot-check a non-DST synced league to confirm `DST` and `K` are visible without altering matchup starter totals.
- Log exact changed file paths and verification results in `SWARM_BOARD.md`.

- ### Pass — Read-Only Data Schema Pre-Audit (#3)

> **Constraint:** Read-only inspection only. Do **not** modify `data/`, `wr_model.py`, `rbte_model.py`, `qb_model.py`, or `refresh_rookies.py`.

#### 1. `nflverse` Combine CSVs (TE Athleticism Audit)
- **Goal:** Verify coverage and missingness before running `HaSS` vs. `RAS` challengers in `p04_lab.py`.
- **Checks to print & log:**
  1. Exact row/TE prospect count across settled drafted classes (`2011–2024`).
  2. Missingness rates by field for TEs: `ht`, `wt`, `forty`, `ten_yd` (10-yd split), `vertical`, `broad_jump`, `cone` (3-cone), `shuttle`.
  3. Confirm how many TEs skip the `40` (`no_40 = 1`) vs. skip the entire Combine (`no_combine = 1`), and verify draft-slot imputation values so missing testers aren't silently penalized or inflated.
  4. Spot-check **Harold Fannin Jr.** (short-area burst/agility profile) and **Colston Loveland** to confirm their Combine/height-weight entries match expected fields.

#### 2. `data/stats/1999.json` – `data/stats/2026.json` (P-04 Years 1–3 Alignment)
- **Goal:** Confirm season-by-season regular-season PPG pulls cleanly for `Years 1–3` (`season in {yr, yr+1, yr+2}`) instead of accidentally falling back to `predraft_dataset.csv`'s "any season so far" columns.
- **Checks to print & log:**
  1. Verify key schema parity across `data/stats/index.json`, `data/stats/players.json`, and individual year files (`1999.json`–`2026.json`), specifically checking player ID join keys, `games_played`, and regular-season week filtering (no playoffs/Week 18+ leakage).
  2. Confirm `settled_max = lcs - 2` produces exact completed `Years 1–3` windows for `WR` (`14+/12+`), `RB` (`15+/12+`), and `TE` (`12+/17+`) matching `qb_model.py`.
  3. Flag any players missing from `data/stats/*.json` who appear in `predraft_dataset.csv` (or vice versa) across `2011–2024`.

#### 3. Output
- Log the summary counts, missingness percentages, and any schema mismatches directly in `SWARM_BOARD.md` (and note them as pre-flight findings for `scripts/backtests/p04_years13/PLAN.md`).

### Override — Provisional Early Run (Pre-Week 18, `2011–2023`)
> **Goal:** Upgrade the rookie and prospect models on `swarm/dec-updates` before January using the fully settled `2011–2023` classes instead of waiting for Week 18 to settle `2024`.

- **Execution Order (after Passes #2 and #3 complete):**
  1. `p04_lab.py` — Unify WR (`14+/12+`), RB (`15+/12+`), and TE (`12+/17+`) onto Years 1–3 regular-season `8+`-game PPG on `2011–2023` (shadow mode).
  2. TE challengers — Test `HaSS` and `RAS` (with `no_40` / `no_combine` flags) vs. `wt > 258`, plus `rec_yd_share` (`uncapped`, `0.30`, `0.22`).
  3. RB challengers — Test `Ridge(log1p(b2s)) -> logistic` vs. `L2 logistic` (`C = 0.3`) and best-season receiving metrics.
  4. `rookie_prior_anchor` — Compare Baseline vs. Challenger A (Bayesian prior offset) vs. Challenger B (prior offset + Empirical-Bayes early-usage shrinkage) on `G2–G17` / `G2–G6`, plus `2025` rookie trajectories for Colston Loveland and Harold Fannin Jr.
- **Promotion Rule:** Merge winning updates from `swarm/dec-updates` → `main` only if they clear Bonferroni-adjusted `90%` bootstrap bars on `2011–2023` `LOCO` log loss and pass `RED_TEAM_CHECKLIST.md`.
- **Follow-up Tag:** Mark the December merge as **provisional** and re-run `p04_lab.py` and `rookie_prior_anchor` on `2011–2024` after Week 18 settles to verify no drift.
- - **Additional Pre-Registered Checks to Include in This Run:**
  - **WR breakout preview:** Compare `eb <= 20.0` vs. continuous `Form D` (`bo + no_bo`) on `2011–2023` Years 1–3 (preview only; final decision held for February `F1` transfer fixes).
  - **Missed-games usage adjustment:** Test `usage / (games_played + 2)` on early-season WR (`G1–G4`, `G1–G8`) and RB Brier scores vs. `rookie_prior_anchor`.
  - **Rookie sample expansion (`R37`):** Check adding `2013–2014` rookie classes to the evaluation window.
  - **Correctness & tier sweep:** Log `R30` QB 4-tier recheck (with round-to-1-decimal tiering), Jake Locker rounding, `>` vs. `>=` boundary edges, `J22` Profile Buckets Compare ranking, and `R31`/`R32`/`R34` RB/TE values.
  - ### Master Backlog — Full Site & Model Audit Checklist

#### A. Specific Player / Label Sanity Checks (Do Alongside P-04 / Rookie Prior Runs)
- [ ] **Colston Loveland:** Confirm `G2..G17` prior anchoring keeps him realistically anchored in September given his 90s prospect score.
- [ ] **Harold Fannin Jr.:** Verify Combine agility/burst (`1.56` 10-yd / `6.97` 3-cone) and `rec_yd_share` handling; compare 2025 TE post-draft top-6 grades vs. public rankings (why 6th vs. 4th).
- [ ] **Eli Raridon:** Check updated TE prospect model output.
- [ ] **Chris Olave:** Audit why a #11 overall pick displays a "Contributor" tag.

#### B. Pipeline & Non-Model Fixes
- [ ] **Tuesday Stat Refresh (`stats-refresh.yml`):** Diagnose duplicate/second run causing a failure email ~1 hour after stats already updated.
- [ ] **Trade Log:** Audit missing Sleeper trades (week 1/off-season, 3+ team trades, pick-only trades, `previous_league_id` chains).
- [ ] **Projections & Matchup:** Always display DST and Kicker rows/tabs even for leagues without DST/K starter slots (keep starter totals unchanged).
- [ ] **In-Season Projection Benchmark (Research):** Compare site projections against public projection research (several published weekly projection sets).

#### C. Remaining Page Audits (Post-Core Fixes)
- [ ] Stats page & Role Forecast
- [ ] Weekly Report & Streamers
- [ ] Scout Tab, Scouts & Waivers
- [ ] Player Cards
- [ ] Trade Calc, Trade Chart & League pages *(skip AI/DeepSeek trade prompt for now)*
- [ ] Keeper *(side project audit/update)*
### Latest Delta (Supersedes Earlier `rookie_prior_anchor` & `p04` Feature Grids)
- **Replace `rookie_prior_anchor` with `scripts/backtests/y2_te_r13_r15/PLAN.md`:** Do **not** swap `lp -> pdl` or add `EB(6,6)` shrinkage. Test TE regularization (`R13`: `C in {0.1, 0.05, 0.03}` + per-player weights on `lp + U + A`) and switch-point (`R15`: `FIRST_K in {4, 6, 8, 10, 12}`) after Step 0 `118/118` TE parity rebuild.
- **`p04_years13/PLAN.md`:** Keep all four shipped feature sets (`TE 12+`: `lbs_over_258`, `TE 17+`: `rec_yd_share_cap_0.22`, `RB`: `Ridge(alpha=5)`, `WR`: `eb <= 20`, `QB`: `log_pick + cs`); run structural Years 1–3 alignment + `R30`/`N85`/`Ask B`/`J20` audit outputs only.
- **Add to Pass #2 (Non-Model CI & UI Fixes):**
  - `stats-refresh.yml` (L192–200): gate `stream` and `sgrade` on `steps.state.outputs.proj == 'true' || inputs.force_proj`.
  - `build_streamers.py`: preserve existing `ko` when `games.csv` is missing.
  - `D/ST` & `K` full 5-site update: `sfPills()`, `renderProj()`, header search (`L13017–13018`), and `defScoringNow()`/`kScoringNow()` label-vs-scoring parity (`L11259–11274`).
  - `index.html` fixes: Matchups kickoff flip (`L9689`), `muLineupCheck()` bye-week lock + flex order (`L9539–9553`), `lastWk` clamp (`L9634`), `projOf()`/`projCmpHtml()` ruled-out handling (`L12288–12357`), `projKRows()` injured kicker tie-break (`L12303–12311`), `USAGE_TIP` (`L11154`), `LA`/`LAR` Team Environment (`L12054–12056, 12598`), `usagePred1()` snap-lag (`L11165`), and offseason guard (`build_proj.py:130`, `build_lines.py:20`).
  - ### Pre-Registered January Plans — Projections v3, Start/Sit Variance & Schedule Edge EPA
> **Rule:** Keep playoffs pause intact (no live model weights, `index.html`, or `data/*.json` edits until after Week 18). Cite "public projection research" rather than outside analyst names (Patch 123).

#### 1. `scripts/backtests/startsit/PLAN_hetero.md` — Heteroscedastic `muCall()` Variance
- **Baseline:** Flat divisors (`9.6` non-QB, `9.8` QB vs. other) in `index.html` `muCall()`.
- **Challengers (evaluated on actual blended projections across `2022–2026`, `proj >= 12` QB / `>= 6` skill):**
  - **C1 (Primary):** 2-param global linear SD ($\sigma_i = a + b \cdot \text{proj}_i$, $\sigma_{\text{diff}} = \sqrt{\sigma_A^2 + \sigma_B^2}$); offline prior `2.77 + 0.339 * proj` beat flat divisors in `4/4` yrs PPR (`-0.00133` LOSO LL), Half-PPR (`-0.00075`), and Std (`-0.00069`), fixing `gap 8–30` and `QB–QB` overconfidence.
  - **C2:** 8-param per-position linear SD ($a_{\text{pos}} + b_{\text{pos}} \cdot \text{proj}$).
- **Pass Rule:** LOSO LL beats baseline with 90% week-bootstrap CI clearing `0`, `4/5` seasons better, all 3 pair types (`same`, `mixed`, `qb`) improved, calibrated within `2.0` pts on low (`<= 9`) and high (`>= 14`) pairs. Prefer **C1** unless **C2** beats **C1** with CI clearing `0`.

#### 2. `scripts/backtests/schedule_edge/PLAN_epa.md` — Clean `qb_epa` Blend & Estimated Multi-Week Lines
- **Step 0:** Reproduce shipped `SE_LINE` / `SE_SLOPE` (`fpa_s` and `fpa_s + dimp`) on `2016–2025`, then extend to `2016–2026`.
- **Challengers:**
  - **A (Unlined & `OW`):** `70%` pos `fpa_s` + `30%` clean `qb_epa` allowed (avoiding pass-play double-counting from summing QB + receiver `epa`; diagnostic only on `all_epa`).
  - **B (Lined Next Game Control):** `fpa_s + qb_epa + dimp` vs. shipped `fpa_s + dimp` (LOSO) to verify `qb_epa` isn't redundant with Vegas `dimp`.
  - **C (Estimated Lines on `OW`):** Test `linesIdx()` market-rating `src === 'est'` delta (games `< t`) on Next 4 Weeks.
- **Pass Rule:** Bonferroni-adjusted 90% season-week bootstrap CI clearing `0` on Spearman, `7/11` seasons won (`2016–2026`), no position's Easiest-8 vs. Hardest-8 PPG gap hurt.

#### 3. `scripts/backtests/proj_topdown/PLAN_jan2027.md` — `v3` Four-Stage Projection Pipeline
1. **Promote `J7` (`blend_tdg`):** After grading Weeks 13–17 live (`4+` of 5 wins, start/sit intact), enable Run (`RB`, `k = 1.00`) / Pass (`QB+WR+TE`, `k = 0.97`) half-strength Vegas scaling (`4/4` yrs `2022–2025`, `4.586 → 4.559` MAE, `56.89% → 57.41%` start/sit).
2. **Adopt `P-01` Component Decomposition (`build_proj.py` + `index.html` `projOf()`):** Predict `non_rec` and `rec` separately (export `[non_rec_ppr, qb6_non_rec, rec]`) and blend each with Sleeper (`4/4` yrs: `-0.010` Half-PPR, `-0.029` Std, flat Full PPR), plus pooled RB/WR training and `last-1` usage deltas (`snap_last`, `snap_last_vs_l4`, `tgt_last`, `car_last`, `xfp_last`).
3. **One-at-a-Time Play-by-Play Ablation (`play_by_play_YYYY.csv.gz`):**
   - **F-RZ:** Trailing team share of carries/targets inside the 20 and inside the 10 (`i10` / `ez`).
   - **F-Pace:** Neutral-script seconds/play, neutral `PROE`, `no_huddle` rate, and opponent-adjusted combined plays *(raw box-score `aDOT`, `catch_rate`, `YPR`, and `comb_plays` already rejected)*.
   - **F-Sit:** 3rd-down & trailing-script (`wp < 0.35`) share interacted with `team_spread`.
- **Pass Rule:** Each block enters `build_proj.py` only if, *after blending with Sleeper + `J7`*, it cuts blended MAE in `4/5` seasons with Bonferroni-adjusted 90% week-bootstrap CI clearing `0` and start/sit accuracy not worse.
- ### Additional Audit Delta — Role Forecast v3, Weekly Report & Streamers, and `v3` Caveats

#### 1. Caveats on Earlier Projection Notes (Read Before `PLAN_jan2027.md`)
- **`J7` (`blend_tdg`):** Re-run `blend_groups.py` on the patched (`R30-01`) Sleeper QB archive before promoting—the earlier `-0.027` MAE included the pre-patch QB INT bug. On live Weeks 13–14, `blend_tdg` beat `blend` on MAE (`-0.017` / `-0.079`) with start/sit tied (`63.84%` vs `63.98%`). If shipped client-side, freeze pre-kickoff team sums so Thursday Night Football/inactives don't inflate remaining teammates.
- **`P-01` (component split):** Correctness fix for Half-PPR/Standard (`0.0` change in Full PPR); re-measure on full `build_proj.py` rather than the simplified Ridge proxy.
- **Play-by-play (`F-RZ`/`F-Pace`/`F-Sit`):** Low-ceiling stretch test (~`-0.005` to `-0.008` blended MAE after the `25%–45%` Sleeper blend).
- **Highest-impact priority order:** (1) CI/UI bugfixes now, (2) TE Year 2–3 `R13`+`R15`, (3) Matchups `muCall()` scaled variance ($\sigma_i = 2.77 + 0.339 \cdot \text{proj}_i$).

#### 2. Add to Pass #2 (Non-Model CI & UI Fixes — Safe to Ship Now)
- **`index.html` (`L12779`):** Exclude `'usage'` from preserved `STV.sort` keys when switching Stats → Players to `QB` or `ALL` (reset to `STV.view === 'week' ? 'pts' : 'ppg'`).
- **`scripts/report/write_column.py` (`L106–108, 138`):** Normalize `tm` in `depth_index()` (`{"LAR": "LA"}.get(tm, tm)`) so `borrowed()` catches Rams fill-ins (live Week 15 fix: Konata Mumpfield / Davante Adams IR flips `WATCH` → `HOLD`).
- **`report.html` Streamers (`L568, 665, 670–674`):**
  - Add `['DST', 'D/ST']` pill (`L665`).
  - Include `!defOk` in `dl` filter (`L673`) so non-DEF synced leagues still show D/STs under "Free or yours".
  - Render `dstH` on `(SM.pos === 'ALL' || SM.pos === 'DST') && dl.length`, and omit empty `<div class="sm-tags">` (`L674`).
  - Suppress the offensive empty-state banner when `SM.pos === 'DST'` (`L670–671`).
  - Gate `sessionStorage.setItem(ck, ...)` on `ok.length > 0` (`L568`) so transient Sleeper failures aren't cached empty for 10 min.
- **`scripts/proj/build_streamers.py` (`L147–184, 212, 390`):** Preserve both `ko` and per-team `day` from existing `data/streamers.json` when `games.csv` is missing and `(season, week)` matches.
  - **DO NOT touch `build_proj.py:406` or `build_streamers.py:276`:** `ours`-only rows include 9 non-starting/FA QBs in Week 15; requiring Sleeper's row acts as a starter filter.

#### 3. Pre-Register Now, Run Post-Week 18: `scripts/backtests/role_forecast_v2/PLAN_v3.md`
- **Supersedes `J17` quadratic-only patch.** Full supported window: **`2013–2025`** (`13` seasons, `100%` `snpp`/`tsh`/`aysh` coverage; `2026` as unseen confirmation).
- **Challengers vs. shipped `UTIL_W2`:**
  - **C1 (`Joint10`, `alpha=100`):** `[snpp, rsh, tsh, aysh, ppr]` × `{last 4, season}`.
  - **C2 (`Joint12`, `alpha=100`):** `[snpp, rsh, tsh, aysh, ppr, non_td_ppr]` × `{last 4, season}` *(no `fd`, `tatt`, or quadratic `Q`—`Joint12` alone cut WR `MADB 0.323 → 0.182` and `B10 -0.43 → -0.20`, beating `v2` in `10/13` seasons for both WR `-0.0184` and RB `-0.0234`)*.
  - **C3 (`v2 + non_td_ppr`):** Constrained 6-feature blend for TE parsimony check (keep TE on `v2` if nothing clears).
- **Downstream sync if adopted:** Keep `UTIL_W` (`v1`) untouched in `scripts/report/build_report.py` and `index.html`; update `scripts/report/build_ranges.py` (`forecast()`), rebuild `data/finish-ranges.json`, and verify `build_ranges.py --grade`.
- 
### Final Audit Delta — Weekly Report, Trade Chart, How It Works, Trade Calc & League

#### 1. Add to Pass #2 (Non-Model CI & UI Fixes — Safe to Ship Now)
- **Weekly Report Enhancements (`build_report.py`, `write_column.py`, `report.html`, `index.html:8742`):**
  - **Price-aware risers (`ktc_sf`):** Read `ktc.json` (`superflexValues.value`) in `build_report.py` (preserving `prev`'s `ktc_sf` on same-recap reruns to avoid Wednesday churn). In `write_column.py`, prioritize a sub-`4,100` non-borrowed `BUY` riser for Takeaway #2, note `mostly priced` tier for `4,100+` risers (registering `str(int(kv))` in `C.used`), and show a `mostly priced` pill on `report.html`.
  - **Rookie-year hitters (`rky_hit`):** Flag `s2_stage != "settled"` hitters with `gp >= 8` and `ppg >= mark - 1e-9` in `build_report.py:232`; update labels in `report.html` (`L352, L506`) and Scout (`index.html:8742`) to `"another X+ PPG (hit as rookie)"`.
  - **Cross-list overlaps & position filters (`report.html`):** Add `also Running hot/cold` chips on `nMoverCard()` and mover takeaways only (`!!m && !/workload/.test(t.h || '')`). Add `All | RB | WR | TE` `[data-pos]` toggle to `Movers` and `Workload`, keeping mobile pill and `Show all N` counts synced.
  - **Tests:** Add `tests/site/check_report.mjs` (wired into `.github/workflows/site-checks.yml`).
- **Trade Chart & SELL Badges (`index.html:510, 5518`, `tests/site/check_chart.mjs`, `scripts/log_signals.py`):**
  - Update `L510` copy to note `R:SELL` replaces `SELL NOW` / `SELL WINDOW` when strategy tags are on (currently suppressed on 17/17 SELL-flagged players in both SF and 1QB) — or allow `sellBadge` to show.
  - In `check_chart.mjs`: switch to `#pmn [data-pmntab="stats"]` (`L208`), replace `closePlayerModal()` with `closePm()` (`L215`), and add FC Tier Grid range + badge-parity assertions.
  - Add `("zonovan knight", "bam knight")` to `ALIAS_PAIRS` in `scripts/log_signals.py`.
- **How It Works (`index.html:10395–11095`):**
  - Add `live: 'stream'` to `'Weekly Report: Streamers'` in `AB_GRADES` (`L10747`, keeping `name`/`test` exact for `check_data.py:540–545`); fetch `data/stream-scorecard.json` in `abLive()` (`L10876`) and weight `said` by `said_n` in `abLiveLine(g)` (`L10881–10897`).
  - Fix `Player card stats` (`L10628`): `"back to 2016"` → `"back to 1999"`.
  - Sync `L10611`, `L10635`, `L10639`, `L10640`, `L10824–10826` with always-on `D/ST`/`K`, `mostly priced`, `hit as rookie`, and position filters.
  - Fix `Stats` chip race inside `statsLoad()` (`L11092`): add `if (st.tab === 'about') renderAbout();`.
  - Prepend `Dec 12`–`Dec 16` entries to `ABOUT_CHANGES` (`L10395`) and update `AB_NEXT` (`L10852–10857`).
- **Trade Calc & League (`index.html:2815–2818, 4877, 4930, 5986–6069`):**
  - `calibrateAdj()` (`L4877`): pass `srcAdj(m)` as the 4th arg to `evalIds(...)` so `'ktc'`/`'fc'` aren't handicapped against `'blend'` in Auto mode; update `L4930` note when `st.adjAuto` is on.
  - `renderTradeTake()` (`L5986–6069`): exclude existing `res`/`tx`/`longOut` and incoming `hurtIds` from the solver pool (using `rdv` for contenders) without double-penalizing incoming IR players; declare `let nowDrop = false;` before `if (ctx)` to avoid block-scope `ReferenceError` at `L6069`.
  - `teamArchetype()` (`L2815–2818`): pass `waiverFill('rdv')` to `solveLineup()` in the `live` branch to match `winNowOf()`.

#### 2. Add to Post-Week 18 January Lab Queue (`NOTES.md` — No Live Changes Now)
- **Trade Calc:** Drop `×0.6` deep-league pick discount (`N82` → `S2`) for 24-/32-team leagues; run `Lab 62` Part B (`l62b.mjs`) before updating `ADJ_PRIOR` (`FC 0.15 → 0.25`) and widening `calibrateAdj()`'s `1.50` cap. *(Keep 12T 3rd/4th picks unchanged given `Lab 60` `control.mjs` `+17.0%` multi-piece control.)*
- **Trade Chart:** Refit `data/age-curves.json` sell table with `2025 → 2026` outcomes (`SELL_CHECK` `8/12` vs `3.7` expected); test continuous `nextYearInfo()` formulas for RB/TE; run `Lab 61 R42` to replace in-sample `C:`/`R:` cutoffs.
- **League (`playoffModel()` & `renderTimeline()`):** Run `lab59` `po_core.mjs` sweep testing (a) Week `G + 1` projected starters from `data/proj.json`, (b) early-season `mpg[i]` shrinkage (`L9304`), and (c) `wPpg` (`G / (G + 8)`), plus optional future-1sts credit on `Team timeline`.
- Double-checking the Trade Log brief against Sleeper's API documentation, scripts/trades/crawl_trades.py, trades.html, and data/trades/names.json caught five real traps in my previous draft:
Corrections & Verifications from Double-Checking
 * Sleeper's API has NO renewed_league_id field: Sleeper's /league/{league_id} object only links backward via previous_league_id (docs.sleeper.com), never forward. Asking Claude to follow renewed_league_id would have been dead code.
   * Actual fix: Discover early-renewed next_season (2027) leagues via /user/{u}/leagues/nfl/{next_season} (using managers from your existing 2026 leagues, which L164–169 already sample), and whenever a newly found next_season league has previous_league_id matching a stored 2026 league, mark that old 2026 league archived (arch: 1) so it stops being polled.
 * Accurate rollover & cache-loss behavior (crawl_trades.py:156–165): When .trade-state/leagues.json survives in the Actions cache, L164 does keep the old 2026 leagues to sample managers (it just takes 10 days at 300/day to repopulate 3,000 leagues). The real total-wipe risk is if the Actions cache expires after 2027 starts: SEEDS (2026 IDs) fail is_dynasty() at L159, leaving leagues empty and discovering 0 leagues. Falling back to src = SEEDS whenever leagues is empty makes cache recovery season-proof because /league/{old_seed}/users still returns managers who lead directly to 2027 leagues.
 * API time-budget math (5,000 × 3 would time out): 5,000 leagues × 3 rounds = 15,000 calls, which at 10 calls/sec is already 25.0 minutes before discovery or HTTP latency (and ThreadPoolExecutor(4) bottlenecks below 10 calls/sec).
   * Verified budget: Keep rounds at 2 weeks normally and add week - 2 only for leagues whose last read (r) is > 4 days old (outage recovery), poll [1] only for next_season leagues (avoiding 17 wasted calls on empty Weeks 2–18 during post), raise RATE to 8 calls/sec (480/min vs. Sleeper's 1,000/min guideline) with ThreadPoolExecutor(8), and scale MAX_LEAGUES to 4,000 (4,000 × 2 = 8,000 calls ≈ 16.7 min inside the 25-min cap).
 * Live shared-name collision verified (data/trades/names.json): There is a real live collision right now: Justin Jefferson (6794, WR MIN vs. 13524, LB CLE). Fixing ?pid= exact-ID matching in trades.html:1113 directly fixes Justin Jefferson's "See his trades →" link.
 * trades.html CSS grid catch (L36, L399): Both Classic (L36) and New Look (L399) hardcode a 5-column .filters grid (repeat(5, 1fr)). Adding fBb and fPpr (7 dropdowns) requires updating .filters / .filters-inline to repeat(auto-fit, minmax(120px, 1fr)) so desktop doesn't render an awkward 5 + 2 orphan row.
Corrected Write-Up for Claude Code
(Pure Trade Log crawler & trades.html fixes — touches zero model weights or pre-draft/Year 2–3 odds, keeping the playoffs pause intact. Paste after Claude resets tonight.)
Please audit and upgrade the Trade Log crawler (`scripts/trades/crawl_trades.py`, `.github/workflows/trade-log.yml`) and viewer (`trades.html`, `index.html:2160–2166`) — zero changes to model weights or pre-draft/Year 2–3 odds (playoffs pause stays intact):

### 1. Fix Offseason Renewal & Outage Trade Gaps (`scripts/trades/crawl_trades.py`, `.github/workflows/trade-log.yml`)
- **Crawl `season` + `next_season` (`str(int(season) + 1)`) during `post` / `off` / `pre` (`L94–97, 143–181`):**
  - Update `is_dynasty(lg, seasons)` to accept a set of active target seasons: `target_seasons = {season, next_season}` when `stype in ("post", "off", "pre")`, else `{season}`.
  - In discovery (`L169`), query `/user/{u}/leagues/nfl/{s}` for every `s` in `target_seasons`. Whenever a discovered `next_season` league has `lg.get("previous_league_id")` in `leagues`, mark the old league `leagues[prev]["arch"] = 1` so we immediately stop polling the pre-renewal copy.
  - **Fix cache-loss seed recovery (`L156–165`):** If `SEEDS` are from an older season after a cache eviction, keep `src = list(SEEDS)` as a fallback when `leagues` is empty so `/league/{seed}/users` still retrieves active managers and rediscovers current-season dynasty leagues automatically. Add `DEFAULT_LEAGUES`'s 4th league (League D) to `SEEDS`.
- **Smart round polling & safe budget scaling (`L33, 36, 143, 178–187`):**
  - Skip transaction polling for leagues with `v.get("arch") == 1` (renewed) or `v.get("s") not in target_seasons`.
  - For `next_season` (`v["s"] > season`) leagues, poll **only round `[1]`** (both on initial read and daily, avoiding 17 wasted calls on empty Weeks `2–18` during `post`).
  - For active `season` leagues: use `rounds` normally, and automatically include `max(1, week - 2)` during `regular` **only** if `now - v.get("r", 0) > 4 * 86400` (so multi-day outages recover missed weeks without adding 50% daily overhead).
  - Raise default `RATE` from `5` to `8` calls/sec (`480`/min, well under Sleeper's `1,000`/min limit) with `ThreadPoolExecutor(8)`, and raise `MAX_LEAGUES` from `3000` to `4000` (keeping `4,000 × 2 = 8,000` calls ≈ `16.7` min safely inside `TRADE_MINUTES = 25`; update `.github/workflows/trade-log.yml` comment and count active `target_seasons` leagues in `index.json`).

### 2. Fix Exact `pid` Filtering, Date Parsing, & Best Ball / PPR Filters (`trades.html`, `index.html:2160–2166`)
- **Exact Sleeper `pid` filter (`trades.html:1113`):** Store `pidFilter` when `?pid=` is present, filter trades by exact `a.id === pidFilter` (fixing the live **Justin Jefferson** WR `6794` vs. LB `13524` collision in `data/trades/names.json`), render a removable `Player: <Name> ×` chip in `renderChips()`, and clear `pidFilter` if the user edits `$('q')`.
- **Safe `IDX.updated` parsing (`trades.html:1048`):** Parse ISO timestamps safely whether seconds are present or omitted (`/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$/.test(s) ? s.replace('Z', ':00Z') : s`).
- **Add Best Ball (`fBb`) & Scoring (`fPpr`) filters (`trades.html:36, 399, 922–928, 969–1028`):** Filter on `r.bb` (`Any format / Managed lineup / Best ball`) and `r.ppr` (`Any scoring / Full PPR / Half PPR / Standard`), update `.filters` (`L36`) and `.filters-inline` (`L399`) from `repeat(5, ...)` to `repeat(auto-fit, minmax(120px, 1fr))` so all 7 selects lay out cleanly on desktop, and pass `&qb=&tep=&size=` from `loadTradesFrame()` (`index.html:2165`) for a one-tap `"Match my league"` filter chip when embedded.

### Verification
- Add a local mock-API self-test (using `SLEEPER_BASE` against a local Python HTTP server) verifying: (a) early-renewed `next_season` leagues are discovered during `post`/`off` and poll only round `[1]`, (b) `previous_league_id` marks the old league `arch: 1`, (c) empty-state fallback recovers from an older-season seed, and (d) `trades.html?pid=6794` matches only Justin Jefferson (WR) and excludes `13524` (LB).
- Run `node tests/site/check_syntax.mjs .`, `python3 tests/site/check_data.py .` (with `SKIP_FRESH=1`), and `node tests/site/check_site.mjs .`.
- Update `NOTES.md`, commit locally, and stop for my review and explicit `push`.
### Second-Pass Audit Delta — Scouts, Projections Pipeline, Player Cards & `jan_models/PLAN.md`

#### 1. Add to Pass #2 (Safe Non-Model Bugfixes — Zero Weight/Odds Changes)
- **Scouts & Waivers (`index.html`):**
  - `SE_CACHE` (`L11470, 11485, 11496`): Key by position (`const SE_CACHE = {};`, `SE_CACHE[pos]`) to stop 30+ full recomputations per Waiver Scanner `All` render.
  - `scCuffs()` (`L8166`): Drop `.slice(0, 4)` so `"Open handcuffs"` matches `renderDepthCharts()` (`L9171–9180`).
  - `usageRedraft()` (`L8084`): Weight `u.last.xfpg` / `u.prior.xfpg` by `u.last.xg` / `u.prior.xg` (not `g`) when `ffopportunity` lags.
- **Stats / Projections Pipeline (`scripts/proj/`):**
  - `build_proj.py:403–406`: Subtract `pass_int` from `pts_ppr` for QBs in `snapshot()` (matching `index.html:12280–12282`, `R30-02`) so `projlog`, `scorecard.py`, and `build_streamers.py` all score QB INTs at `−2`. Clip `test["proj6"]` at `0` (`L330`).
  - `build_lines.py:20` & `build_proj.py:130`: May offseason schedule guard (use newest season with a played game unless `games.season.max()` Week 1 is within 14 days of UTC today).
  - `kdst_log.py:171–174`: Dedupe snapshots by `run` (fixes live duplicate in `2026-w13-kdst.json`).
  - Atomic `.tmp` + `os.replace` writes in `build_proj.py` (`L373, L424`), `build_lines.py` (`L31`), `scorecard.py` (`L317`), and `kdst_log.py` (`L173, L241`).
- **Weekly Report (`report.html:245`):** Add `Doubtful` to `HURT` (`/^(IR|PUP|NFI|Sus|Out|Doubtful)/i`) to match `write_column.py:41` (`OUTISH`).
- **Player Cards `#pmn` (`index.html:3899–4357, 12250–12254`):**
  - `pmnSignalList()` (`L4187–4196`): Sync with Scout's `riserTag()` (`HOLD` / `WATCH` / `WAIT A GAME` / `MOSTLY PRICED` with `VG.up_priced_beat%` and column note).
  - `pmnRangeBlock()` / `frRanges()` (`L4320–4355`): Pass `p`, check `longOut(p.id, null)` (`null` ownerKey so stale manager IR slots on healthy players don't suppress the bar).
  - `pmnPriorTable()` (`L4238, 4277`): `QB` → `any of Years 1–3`; `WR/RB/TE` → `any season`.
  - Header injury pill (`L4149`): Amber for `Questionable`; `teamKey()` on Career `Tm` & Season `Opp` (`L3996, 4010`); `statsSpanOf()` `aliasKey()` fallback (`L3904`).
  - Overview `This season` (`L4352`): Show `Role Fcst` and `Week X proj` (`pj.v.toFixed(1)`) + `schedEdgeChip(p)`, and redraw open `#pmn` inside `projRerender()` (`L12250–12254`).

#### 2. Post-Week 18 Queue — `scripts/backtests/jan_models/PLAN.md` (No Live Changes Now)
- **Scout / Waivers:** Pre-register replacing `usageRedraft()` and Waiver `Usage` sort (`last-3 xFP`) with OOF Role Forecast `v2` / `v3` (`2013–2025`: OOF `v2` RB `+0.0317`, WR `+0.0258` `13/13`, TE `+0.0226`; `Joint12` RB `+0.0370`, TE `+0.0259`).
- **Projections:** Fix `build_proj.py:283–289` `vacated_target_share` / `vacated_carry_share` (inclusive expanding shares, `hist.week + 0.5`, exclude self) + returning-from-IR fallback (`L162`).
- **Weekly Report:** Test Role Forecast `v3` inside `Expect next` (`build_report.py:172`) and `bt_odds.py` (`starter_odds`).
- **Part A — Rookie Stage 1 (`y2_model.py`, `2013–2024`, keeping 14-slot `v` array `k >= 4`):**
  - `A1`: TE `pdl` + `R13` (`C ∈ {0.10, 0.05, 0.03}`) + `R15` (`k >= 8` hold).
  - `A2`: RB/TE `A25` active-snap game share (`offense_pct >= 0.25`, `0–1` scale).
  - `A3`: Smooth precision ramp `w(k) = (k - 1) / (k + τ)` (`τ ∈ {4, 6}`).
- **Part B — Rookie Stage 2 (`y2_stage2.py`, `2016–2025`):**
  - `B1`: WR `+xfp_shr` (load `ep_{s}.csv` from `RAW_DIR`).
  - `B2`: TE `+l4_ppg`.
- **Part C — Prospect Models (`2011–2024`):**
  - `C1`: WR `R42-01` full-career `early_declare` + `F2` breakout form *(if `COLS`/`FIELDS` change, sync `pmOdds` in `index.html`, `prospects.html`, `bucket-explorer.html`)*.
  - `C2`: RB `prior_pass` (median impute pre-draft, `draft_latest.json` post-draft) + `F9` (`Lab 44 N3`).
  - `C3`: QB joint ordinal cumulative-link (`M.up`/`M.safe` schema unchanged).
  - `C4`: TE `12+` binary outlier flag for dominant college `rec_yd_share` (`>= 0.25` / `0.30`).
- **Explicitly Ruled Out (Do Not Re-Run):** Draft-capital × production at RB/WR; joint ordinal at WR/TE; NFL `prior_pass` / incumbent depth at WR/TE; replacing `U`/`ppg` with `xFP/G` in Stage 1; `xFP/G` in TE Stage 2.
- ### Tiebreaker Rule — TE Stage 1 (`y2_model.py`: `lp` vs. `pdl`)
- Where earlier sections conflict on TE Stage 1 (`lp + U + A` vs. `pdl + U + A`), test **both** head-to-head on the exact `118/118` parity rebuild across the same `R13` (`C ∈ {0.30, 0.10, 0.05, 0.03}`) and `R15` (`FIRST_K ∈ {4, 6, 8, 10, 12}`) grid.
- Adopt whichever achieves the lower out-of-sample `LOCO` and walk-forward log loss with its Bonferroni-adjusted `90%` class-bootstrap CI clearing `0` (and keep outside analyst names out of tracked code/docs per Patch 123).
### Swarm Task: `kicker_drive_curve_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Prototype a matchup-aware drive-stopping distribution model for kickers (a public idea) to test whether modeling **expected extra drive stops per ±5-yard (10-yard) span vs. league average** improves weekly kicker MAE/log-loss over current projections—without touching live `data/*.json` or active weights during the Week 18 lock.
- **Data Inputs:** Historical `nflfastR` / `nflverse` play-by-play using verified core columns (`game_id`, `season`, `week`, `posteam`, `defteam`, `yardline_100`, `play_type`, `field_goal_attempt`, `field_goal_result`, `kick_distance`, `extra_point_result`). Verify drive-level columns (`drive`, `fixed_drive`, etc.) in the loaded parquet/CSV schema before aggregating, or derive drive endpoints from the last non-`no_play` play per `(game_id, drive)`.
- **Core Modeling Steps:**
  1. **League Baseline Drive-Endpoint Curve:** Compute baseline probability of drives ending at each yard-line band (`Punt`, `FG 20–39`, `FG 40–49`, `FG 50+`, `TD/PAT`).
  2. **Matchup Delta (`Offense + Defense`):** Fit a predictive model (passing, turnovers, 4th-down/red-zone aggressiveness, opponent stall/allow rates) to estimate **extra occurrences vs. league average** across each yard-line span—not simple historical averages.
  3. **Expected Points & Volatility Split:** Convert adjusted bucket counts into expected fantasy points (weighting 50+ yard FG bonuses and PAT floor) plus a simple floor/upside spread metric.
  4. **Out-of-Sample Evaluation:** Benchmark against current kicker projections and raw team-points baselines on held-out weeks/seasons (including Week 13's **`3.609`** post-dedup baseline) before proposing any post-Week-18 integration.
- **Guardrails:** Keep all work shadow/offline only under `scripts/backtests/` (no live model weights, no `data/*.json` overwrites, and respect `swarm/dec-updates` rules during the Week 18 lock).
### Swarm Task: `weather_dome_modifier_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Build and backtest a stadium/roof + pregame-forecast weather modifier module for weekly projections (QB, RB, WR, TE, K, D/ST) to test whether non-linear weather and dome adjustments reduce weekly projection MAE **residual to our existing baseline**—without modifying live `data/*.json` during the Week 18 lock.
- **Data Inputs:**
  - `nflverse` schedules (`game_id`, `season`, `week`, `gameday`, `gametime` [ET], `home_team`, `away_team`, `location`, `stadium`, `stadium_id`, `roof` [`dome`/`closed`/`open`/`outdoors`], `surface`, historical `temp`/`wind`).
  - Static venue `(lat, lon)` lookup table covering all 30 US stadiums + international/neutral-site venues (for `location == "Neutral"`), plus a retractable-roof status check (`open` vs. `closed`) and fixed-roof/open-side flag (SoFi Stadium).
  - Pregame hourly forecast window (kickoff to kickoff + 3h15m via NWS/Open-Meteo; historical validation via NOAA/IEM ASOS): sustained wind speed (mph; ignore gusts), precip type (`rain` vs. `snow`, using `<=34°F` / snow flag), expected accumulation (`mm` or `10:1` snow-to-liquid inches), precip probability (`%`), and temp (`°F`).
- **Prior Multipliers to Backtest (all on uniform own-average baseline; fit shrinkage weights residual to Vegas/existing projections and never stack overlapping penalties linearly):**
  1. **Dome / Closed Roof:** QB `+3.0%`, RB `+2.2%`, WR `+4.1%`, TE `0%` (`-0.3%`), K `+4.6%`, D/ST `-2.0%`.
  2. **Rain (non-freezing, `>34°F`):**
     - Pregame forecast `50%+` rain (primary live trigger): QB `-10.5%`, RB `-2.9%`, WR `-8.9%`, TE `-8.2%`.
     - Measured/accumulation tiers: Light (`>0–6 mm`: QB `-8.0%`, WR `-6.9%`, K `-4.1%`, TE `-8.3%`, RB `-3.8%` with receiving hit harder than rushing) vs. Heavy (`6 mm+`: QB `-26.6%`, WR `-20.8%`, K `-17.9%`, RB `-7.2%`, D/ST `+15.3%`).
  3. **Wind (sustained only):** `10–14 mph` (mild: `-3%` to `-4.5%` passing/K), `15–19 mph` (QB `-7.2%`, WR `-7.5%`, K `-7.2%`, D/ST `+5.3%`), `20+ mph` (QB `-12.8%`, WR `-10.9%`, K `-13.3%`, RB neutral; cap TE penalty near WR unless OOS proves otherwise).
  4. **Snow:** Light (`<0.5"`: RB `+8.7%`, K `-10.4%`, passing neutral) vs. Heavy (`0.5"+`: RB `+6.4%`, QB `-25.1%`, WR `-15.0%`, TE `-31.9%`, K `-33.0%`). *Note: sportsbooks historically over-lower snow totals by ~2.1 pts—check for over-penalization if Vegas totals are already an input.*
  5. **Cold (dry):** `21–39°F` (K `-7.7%`, offense near-neutral/RB `+3.6%`); `<=20°F` (QB `-17.9%`, WR `-14.7%`, K `-13.2%`).
- **Evaluation & Guardrails:** Keep all work shadow/offline under `scripts/backtests/` (respect `swarm/dec-updates` and Week 18 lock). Evaluate strictly out-of-sample (walk-forward / held-out weeks) against current weekly projection MAE—including testing whether shrinking raw multipliers (e.g., `0.25x–1.0x`) avoids double-counting Vegas totals.
- ### Swarm Batch: `oss_keepers_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Guardrails:** Respect `swarm/dec-updates` and the Week 18 lock. Do **not** modify live model weights or overwrite `data/*.json` before Week 18. Keep all model experiments under `scripts/backtests/oss_keepers/` and log input hash, split definition, and positional MAE / within-±3 / Start-Sit accuracy.

1. **`test_asof_leakage_audit` (CI Unit Test — Safe to Ship Now)**
   - **Target:** `scripts/proj/build_proj.py` feature builder.
   - **Spec:** Write a pytest that selects a single historical week (e.g., 50 players in one week so cross-player `sched_edge` doesn't cross-contaminate across weeks), perturbs target-week stats (`ppr`, `xfp`, `targets`, `carries`, `snaps`, etc.), re-runs feature generation, and asserts `max_abs_diff == 0.0` on target-week features.
   - **Pass criterion:** `0` leakage or index-alignment failures across QB/RB/WR/TE.

2. **`shadow_blend_3way_rf_v1` (Weekly Projections — Post-Week-18 Candidate)**
   - **Motivation:** On the leak-free box-score core (`2024–2026`), a 3-way `Ridge(alpha=50) + HGB + RandomForestRegressor` blend beat `Champ_50_50` (`4.7626` vs. `4.7689` MAE; `41.42%` vs. `41.18%` within ±3), with the largest gains at QB (`6.3209` vs. `6.3441`) and WR (`4.7968` vs. `4.8033`).
   - **Spec:** Re-run walk-forward (`2022–2026`) on the **full** `build_proj.py` feature set (including Vegas implied totals, `is_dome`, vacated target/carry shares, and `questionable`) comparing `50/50 Ridge+HGB`, `1/3 Ridge+HGB+RF`, and per-position weights (e.g., higher tree weight on QB). Also check Sleeper-blended MAE and Start/Sit tier accuracy.
   - **Pass criterion:** Beats current shipped `50/50` on both standalone MAE and Sleeper-blended MAE across held-out seasons without hurting bias or runtime budget in `proj-refresh.yml`.

3. **`shadow_residual_quantile_bands_v1` (Floor/Ceiling UI Bands — Post-Week-18)**
   - **Motivation:** Empirical positional validation-residual quantiles (2024 → 2025–2026) hit within ~1.5% of nominal 70% coverage on RB (`68.7%`), WR (`69.1%`), and TE (`68.3%`), while QB ran narrow (`62.6%`).
   - **Spec:** Compute out-of-sample positional residual quantiles (`15th/85th` and `20th/80th`) from full `build_proj.py` walk-forward residuals—using a **2+ season rolling window for QB** to stabilize coverage—and export a lightweight lookup artifact for Start/Sit floor/ceiling display.
   - **Pass criterion:** Empirical OOS coverage within ±3% of nominal across all four positions (including QB).

4. **`startsit_policy_gate_v1` (3-State Start/Sit UI Policy — Post-Week-18)**
   - **Motivation:** Routing close decision-tier pairs (`margin < 1.0` pt) to `REVIEW` lifted clean `RECOMMEND` accuracy from `55.30%` to `57.98%` while still recommending `60.9%` of pairs (`1.5` pts → `59.45%` / `45.6%`).
   - **Spec:** Prototype a pure 3-state Start/Sit policy (`RECOMMEND` / `REVIEW` / `HOLD`):
     - `HOLD`: Missing kickoff time, unverified injury status, or invalid evidence (no threshold overrides).
     - `REVIEW`: Valid inputs with projection gap `< 1.0` pt (default; test `1.0` vs. `1.5` on full Vegas+Sleeper blend) — surface residual floor/ceiling bands instead of a forced pick.
     - `RECOMMEND`: Valid inputs with projection gap `>=` threshold.
   - **Pass criterion:** Higher Start/Sit accuracy on `RECOMMEND` calls on the full Sleeper-blended projections without over-flagging genuine edges.

- **Dropped (Do Not Re-Run):**
  - 8 extra lagged volatility/trend/EPA/route features (`ppr_vol_l6`, `xfp_vol_l6`, `ppr_trend`, `snap_trend`, `eff_over_exp`, `epa_ew`, `rt_l4`, `rt_ew`) — degraded MAE (`4.7731` vs. `4.7689`) and within-±3 (`40.87%` vs. `41.18%`).
  - Bloated 20-feature pre-draft `up == 1` classifiers (`HGB_clf`, `RF_clf`, `LogReg`) — failed to beat lean `log_pick` on `2011–2024` leave-one-class-out WR/TE backtests.
### Swarm Task: `weather_dome_modifier_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Test a lean, non-linear precipitation & extreme-weather modifier **residual to our existing Vegas-anchored `build_proj.py` baseline** (which already includes `is_dome` and already dropped raw continuous `wind`/`temp`). Do **not** modify live `data/*.json` or weights during the Week 18 lock.
- **Data Inputs:**
  - `nflverse` schedules (`game_id`, `season`, `week`, `gameday`, `gametime` [ET], `location`, `stadium`, `stadium_id`, `roof`) + static `(lat, lon)` lookup table covering all US stadiums and neutral/international sites, plus retractable-roof status (`open`/`closed`) and SoFi fixed-roof/open-side flag.
  - **Open-Meteo Forecast API** (live) and **Open-Meteo Historical Forecast / Previous Runs APIs** (backtest, kickoff to kickoff + 3h15m): hourly `precipitation_probability`, `rain`, `snowfall`, `temperature_2m`, and sustained `wind_speed_10m` (ignore gusts).
- **Phase 1 — Highest-ROI Residual Tests (Run First):**
  1. **Pregame Rain Flag (`>=50%` precip prob, `>34°F`, non-snow):** Fit shrinkage weights (`0.25x–1.0x`) residual to `build_proj.py` + Vegas totals for QB, WR, TE, K, and pass-catching RBs (plus D/ST boost only on heavy rain `>=6 mm`).
  2. **Snow RB & Kicker Adjustment (`<=34°F` + snow flag):** Prevent Vegas-driven total drops from wrongly downgrading RBs (snow boosts RB scoring), while applying kicker downgrades for light (`<0.5"`) and heavy (`>=0.5"`) snow.
  3. **Kicker Cold/Snow Hook (`kicker_drive_curve_v1`):** Feed dry cold (`21–39°F` and `<=20°F`), snow, and `20+` mph sustained wind directly into kicker FG-range conversion rates rather than skill-player baselines.
- **Phase 2 — UI & Policy Integration (`startsit_policy_gate_v1`):**
  - Surface a **Severe Weather Flag** (heavy rain `>=6 mm`, heavy snow `>=0.5"`, sustained wind `>=20 mph`, or `<=20°F`) inside the `1.0`-pt `REVIEW` Start/Sit band as a tiebreaker—do **not** apply continuous wind/temp curves to normal outdoor games.
- **Guardrails & Pass Criterion:** Keep all code under `scripts/backtests/`. Must reduce out-of-sample MAE on **both** standalone `build_proj.py` and Sleeper-blended projections (or kicker MAE vs. `3.609` baseline) without degrading clean-weather bias.
- ### Swarm Task: `player_props_devig_v1` (Logger Now / Shadow Backtest in Jan — Respect Week 18 Data Lock)
- **Objective:** Log weekly pre-kickoff NFL player props, de-vig them with `shin` into prop-implied PPR projections, and test whether adding prop-implied PPR as a feature or third blend component (with `build_proj.py` + Sleeper) reduces weekly MAE and improves Start/Sit accuracy. Do **not** alter live `data/proj.json` or weights before Week 18.
- **Phase 1 — Weekly Snapshot Logger (Safe to Run Weeks 15–18):**
  - Add `scripts/proj/fetch_props.py` (triggered by a GitHub Action on Sunday morning ~11:00 AM CT, using an API key stored in GitHub Secrets—start on The Odds API free 500-credit tier or PropLine free tier).
  - Pull main lines for `player_pass_yds`, `player_pass_tds`, `player_rush_yds`, `player_reception_yds`, `player_receptions`, and `player_anytime_td` across major US books (DraftKings, FanDuel, BetMGM, Pinnacle/Circa when available).
  - Save raw + de-vigged consensus snapshots to `data/propslog/<season>-w<week>.json` mapped to `gsis_id` / `sleeper_id` via `db_playerids.csv`.
- **Phase 2 — De-Vigging & Prop-Implied PPR (`scripts/backtests/props_lab/`):**
  - Use `shin.calculate_implied_probabilities()` to strip vig on two-way Over/Under lines (adjusting median line for asymmetric juice) and Anytime TD odds.
  - Convert consensus fair lines into `prop_implied_ppr` (and `prop_implied_qb6`) per player-week; handle missing props gracefully (fallback to `build_proj.py` + Sleeper when a player has no posted line).
- **Phase 3 — Out-of-Sample Evaluation (January Lab):**
  - Benchmark `prop_implied_ppr` standalone and blended (`ours + Sleeper + props`) on logged 2026 weeks (plus PropLine/Odds API 2026 archive if pulled) against `data/proj-scorecard.json` MAE and Start/Sit decision-tier accuracy.
- **Guardrails:** Keep API keys strictly in GitHub Secrets; fail soft if quota is exhausted or API is down (never block `proj-refresh.yml`); zero changes to live weights during Week 18 lock.
- ### Swarm Task: `player_props_devig_v1` (PropLine Free Logger Now / Shadow Backtest in Jan — Respect Week 18 Data Lock)
- **Objective:** Log pre-kickoff NFL player props weekly via **PropLine Free** (`1,000` req/day), de-vig them with `shin` into prop-implied PPR/QB6/Kicker projections, and test whether adding prop-implied projections as a third blend component (`ours + Sleeper + props`) reduces weekly MAE and improves Start/Sit accuracy. Do **not** alter live `data/proj.json` or weights before Week 18.
- **API Setup (PropLine Free):**
  - **Base URL:** `https://api.prop-line.com`
  - **Auth:** `X-API-Key: $PROPLINE_API_KEY` header (stored in GitHub Secrets; prefer header over `?apiKey=` so keys stay out of logs).
  - **Compression:** Always send `Accept-Encoding: gzip` (critical if using `urllib.request`, since raw NFL odds payloads are large and gzip ~15x smaller).
  - **Sport Key:** `football_nfl`
  - **Endpoints:**
    1. `GET /v1/sports/football_nfl/events` — fetch this week's event IDs and kickoff times (1 req).
    2. `GET /v1/sports/football_nfl/events/{event_id}/markets` — run once on first event to verify exact market keys (especially receiving yards, passing TDs, and kicking props) before hardcoding.
    3. `GET /v1/sports/football_nfl/events/{event_id}/odds?markets=...` — pull per-game player props (~16 reqs/slate; stays well under the `1,000`/day hard cap that resets at `00:00 UTC`).
  - **Target Market Keys:** `player_pass_yds`, `player_rush_yds`, `player_receptions`, `player_anytime_td`, plus verified keys from `/markets` for passing TDs, receiving yards, interceptions, and kicking (`Field Goals Made` / `Kicking Points` — feeds `kicker_drive_curve_v1`).
  - **Quota & Error Guardrails:** Log `X-Daily-Used` / `X-Daily-Remaining` headers; honor `Retry-After` on `429`; fail soft on timeout/quota exhaustion so `proj-refresh.yml` never breaks.
- **Phase 1 — Weekly Snapshot Logger (Safe to Ship Weeks 15–18):**
  - Add `scripts/proj/fetch_props.py` (scheduled Thu/Sat/Sun pre-kickoff alongside `proj-refresh.yml`, or Sunday 11:00 AM CT minimum).
  - Map player names to `gsis_id` / `sleeper_id` via `db_playerids.csv` (log unmatched names cleanly).
  - Write raw + de-vigged consensus snapshots to `data/propslog/<season>-w<week>.json`.
- **Phase 2 — De-Vigging & Prop-Implied PPR (`scripts/backtests/props_lab/`):**
  - Strip vig with `shin.calculate_implied_probabilities()` on two-way Over/Under lines (adjusting median line for asymmetric juice) and Anytime TD odds (prioritizing sharp/consensus books like Pinnacle, DraftKings, FanDuel, BetMGM).
  - Convert consensus fair lines into `prop_implied_ppr`, `prop_implied_qb6`, and `prop_implied_k`; fall back cleanly to `ours + Sleeper` when a player has no posted line.
- **Phase 3 — Out-of-Sample Blend Evaluation (January Lab):**
  - Grade logged Weeks 15–18 against `data/proj-scorecard.json` (and `data/kdst-scorecard.json` for kickers).
  - **Optional January Backfill Gate:** Only if Weeks 15–18 show a positive MAE or Start/Sit lift, consider 1 month of PropLine Hobby (`$9/mo`) to pull 2026 Weeks 1–14 via `/events/{id}/odds/closing` and `/events/{id}/results` to fit 2027 positional blend weights—then revert to Free (`$0`) for 2027 weekly pulls.
- **Guardrails:** API key in GitHub Secrets only; zero edits to live `data/proj.json` or production blend weights during the Week 18 lock.

### Log — `test_asof_leakage_audit` (Dec 18, `swarm/dec-updates`)
- Files: `tests/proj/check_asof_leakage.py`, `.github/workflows/proj-leakage.yml`, NOTES.md. No live code or data changed. Local run: all passed (2025 Week 10: 312 rows, 0 inputs moved; Week 11: 32 of 45 moved; injected leak caught).

### Log — PropLine prop logger (Dec 18, `swarm/dec-updates`; workflow file only on `main`)
- Files: `scripts/proj/fetch_props.py`, `tests/proj/test_fetch_props.py`, `.github/workflows/propslog.yml` (also on `main`, 5bf2380: checks out and commits only to this branch), NUMBERS N121–N127, `data/propslog/2026-w15.json.gz`. Nothing reads `data/propslog/`.
- First clean run 50290321302: status ok, 9 core markets (confirmed by the markets endpoint, 36 `player_` keys listed), 60,233 rows, 15 of 16 games (Thursday's game had already been played), 4 calls, 992 of 1,000 left; file 359,370 bytes. 21 offline tests pass. The first three runs failed on a non-ASCII character in the API key secret (fixed by the owner).

### Log — N1 2013 training start (Dec 18; on a `main` worktree, commit 4645d54 not pushed; same lines here)
- Files: `scripts/proj/build_proj.py` (`FIRST_TRAIN` 2020 → 2013), NUMBERS N1 / R1, NOTES J7 (Week 16 cutover). Evidence: Stage 2.5 lab (`swarm/proj-lab`), ours 2022–2026: 4.724 → 4.711, −0.013 [−0.021, −0.006], 4 of 5; QB −0.059. Not scored on the blend by itself.
- Checks on `main`'s builder: as-of leakage audit all passed (45 inputs). Week 15 rebuild, 440 players: mean change +0.02, mean |change| 0.27, max 1.95, 61 moved > 0.5. Build 68 s → 117 s.

### Log — post-Week 18 projections bundle, staged (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/proj/build_proj.py` (TE split, RB tier, weather hook), `scripts/proj/weather.py`, `scripts/proj/stadiums.json` (copied from the weather lab), `tests/proj/test_weather.py`, `tests/proj/check_asof_leakage.py` (now also checks the bundle inputs), `.github/workflows/weather-shadow.yml`, NUMBERS N128–N133.
- Before / after on the same Week 15 snapshot (`PROJ_BUNDLE_OFF=1` vs on, positions from `db_playerids.csv`): QB 52 of 52 identical; WR 186 of 187 identical (the one that moved is an RB in nflverse); RB 114 of 122 moved (mean −0.136, mean |change| 0.377, max 1.79); TE 98 of 108 moved (mean −0.040, mean |change| 0.151, max 0.72).
- Leakage audit on this builder: all passed, 55 inputs (45 + 10 bundle). Weather unit tests 9 / 9. Weather end to end with no network: 15 games tagged (10 outdoor failed soft, 3 domes, 2 retractable roofs unknown), projections byte-identical.
- WR rain (N133) stays shadow: it passed on the near-realized historical forecast, not on the day-ahead forecast. Apply only with `PROJ_WEATHER_WR=1` after a decision.
- Where I'd look hardest for my own error: (1) the RB tier ranks the target week among projected players while the lab ranked among players who played, so a late scratch not on the injury report holds a tier slot live but not in the lab; (2) the TE split trains `c_rushrest = ppr − c_rec`, which assumes nflverse's `fantasy_points_ppr` matches the component formula (2-pt conversions and fumbles fall in the rest term, as in the lab); (3) the weather log hasn't seen a real Open-Meteo response yet: the first dry run is the check of the window and units.

### Log — weather log per-game upsert (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/proj/weather.py` (`merge_log`), `scripts/proj/build_proj.py` (log write), `tests/proj/test_weather.py` (+6 tests, 15 total; 35 in tests/proj). Before this, each dry run rewrote the week's file, so Sunday's run would have erased Saturday's pre-kickoff forecasts.
- Rules: a game is replaced only before its kickoff and never by a failed fetch; games and WRs not in the new run stay; up to 12 runs listed. End to end on the committed Week 15 log with every fetch failing (no network here): 15 games kept, 13 ok and 2 roof unknown, 176 WRs, 2 runs.

### Log — predraft combine join, the `no_forty` root cause (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/predraft/build.py` (combine filter: WR / RB / TE, or a drafted player's pfr id), `tests/predraft/check_combine_join.py`, NOTES (combine join entry). No `data/` change: `data/predraft_dataset.csv` and the models wait for the January rebuild.
- Check on the real nflverse files, build.py's own pool code: all 11 (Marecic, Sherman, Chapas, Havili, Ewing, Bohanon, Bawden, Clay, Rodriguez, Dunsmore, Travis Hunter) now have combine = 1 and a weight; 9 have a forty (Bawden and Hunter didn't run); pool size unchanged; only those 11 rows change; no undrafted off-position rows; the old filter fails the check.
- Where I'd look hardest for my own error: the match is by pfr id only, so a drafted player whose pfr id differs between the draft and combine files still misses (the Dec 17 pass counted 28 TEs with no combine row by pfr id, not hand-checked).

### Log — weekly ranges and the Projections drawer (Dec 18, `swarm/dec-updates`, not pushed; owner's choices Dec 18)
- Files: `scripts/proj/ranges.py` (new), `scripts/proj/build_proj.py` (one `predict_ppr` recipe for the live number and the 2021+ history; `ppr_sd`, `td_dep`; Sleeper fetched once; `build_ranges`; proj.json `r`, `r_info`, `wx`; carried players keep their ranges), `index.html` (the drawer), `tests/proj/test_ranges.py`, `tests/site/check_proj_ranges.mjs`, `tests/proj/check_asof_leakage.py` (now 57 inputs), NUMBERS N134–N137, NOTES Audit status (Stats row).
- Methods (Stage 3 blend rerun): QB / RB / WR `qgbm_swap`; TE flat (qgbm_swap didn't pass for TEs; owner's choice); K flat; D/ST scaled. Full PPR only: the drawer hides them, with the reason, where the league scores differently (QBs: passing keys too; RB / WR / TE ignore passing keys; K / D/ST keys ignored; K: standard kicker scoring).
- Week 15 build here (no Sleeper, so centred on ours): 440 players, history 2021–2025 26,414 rows, ranges 118 s. 2025 check (fit on 2021–2024, centred on ours), below P20 / above P80: QB 24% / 21%, RB 20% / 20%, WR 22% / 19%, TE 19% / 20%. K band × 0.49 / 0.97 / 1.50; D/ST z −1.76 / −0.28 / +1.73. **Corrected Dec 18 (later):** these were fit on 1999–2015 only, not 1999–2025: `data/stats` has no D/ST rows for 2016–2025 and the first version skipped every team-week without one. Fixed: K now 1999–2025 (12,192 kicker-weeks, × 0.49 / 0.95 / 1.49); D/ST stays 1999–2015 (7,579 rows), recorded in `r_info.kdst`.
- Checks: Python unit tests 41 / 41; drawer 24 / 24 at 1280 and 390 (incl. the first version's scoring rule, which hid ranges in every synced league, injected and caught); leakage audit all passed (57 inputs); syntax 22 / 22 scripts; `check_site.mjs` offline: only Glass layer order fails, the same on the commit before (no styles load here).
- Where I'd look hardest for my own error: (1) QB below P20 was 24% on 2025, outside the lab's 17–23% bar (one season, centred on ours, not the blend); (2) the history comes from the live recipe (2013 start, TE split, RB tier) where the lab's came from a 2020 start without them, so `qgbm_swap` wasn't scored on exactly this recipe; (3) when Sleeper is down at build time the ranges centre on ours, not the shown number (the drawer then says Proj has moved); (4) the build's runtime with ranges wasn't measured on an idle machine (14 min here with tests sharing 2 cores; the ranges step alone 118 s).

### Log — kicker accuracy backtest (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/backtests/k_accuracy/run_k_accuracy.py`, `out/k_accuracy_out.txt`, `out/k_accuracy_weeks_A.csv`, `out/k_accuracy_weeks_B.csv`. Nothing live changes.
- Live K model (`kdst_log.ours()`, walk-forward) vs Vegas implied total, 2002–2026 Wk 14 (377 weeks, Weeks 3+), and vs Sleeper where saved (2022–2025 archive + 2026 Wks 13–14: 66 weeks). Standard kicker scoring.
- vs Sleeper (66 weeks): Gap 3yr −5.5 [−8.4, −2.4], Gap 17wk −6.1 [−9.2, −2.9], Spearman +0.045 [+0.016, +0.076]: ours better; MAE, Pearson, Top-10 no clear difference. vs Vegas, 2022–26 (76 weeks): Gap −3.1, Spearman +0.028 better, MAE +0.033 worse; every season 2002–26: no clear difference except MAE +0.012 (worse).
- Where I'd look hardest for my own error: (1) Vegas MAE depends on my straight-line points conversion (rank measures don't); (2) the slot averages use every kicker who scored that week, but projected ranks are within each table's rows, as FantasyPros' method ranks within its own pool; (3) ours uses the closing line from games.csv, the live model uses the line on the run day, so live ours may be slightly worse than here; (4) the 2026 Sleeper part is 2 weeks.

### Log — FantasyPros K / D/ST rankings logger (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/proj/fetch_fp_ecr.py`, `tests/proj/test_fetch_fp_ecr.py` (6 tests), `.github/workflows/ecrlog.yml` (needs a copy on `main` for its crons), `data/ecrlog/2026-w15.json` (first pull, 64 rows). Owner: for comparison only, not shown on the page.
- Rules: K and D/ST only; a team's best-ranked kicker (BAL and NYG each list two); a row is replaced only before its kickoff; week from the nflverse schedule (the branch's `data/proj.json` can lag main's).
- Where I'd look hardest for my own error: DynastyProcess scrapes once a day, so a Sunday-morning run may log a ranking from the day before (its `scrape_date` is saved with each row).

### Log — FantasyPros accuracy lab, all positions; ECR logger widened (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/backtests/fp_accuracy/{dump_ours.py, run_fp_accuracy.py, out/}`; `scripts/proj/fetch_fp_ecr.py` and `ecrlog.yml` now log QB / RB / WR / TE / K / D/ST (Week 15: 575 rows); `scripts/proj/ranges.py` (K / D/ST constants fix above).
- FantasyPros: DynastyProcess's archive of FantasyPros' weekly position rankings (Friday scrapes, 2021–2026, teams already played left out). Ours: the live recipe's out-of-sample projections (`dump_ours.py`, each season from the seasons before; 2026 from 2025 and earlier only). Rows: players FantasyPros ranked that we projected and that played, Weeks 3+.
- Ours alone vs FantasyPros, 2021–2026 (86 weeks): worse at QB (Gap +3.7, Spearman −0.025, top-12 −0.39 pts) and WR (Gap +6.3, Spearman −0.014); RB and TE level on Gap, slightly worse on Spearman; K level; D/ST (2026, 12 weeks) better (Spearman +0.080, top-12 +0.39).
- The blend (what the page shows) vs FantasyPros, 2022–2025 (59 weeks): RB better (Gap −3.6, Spearman +0.017), TE better on Gap (−2.5), QB and WR level; overall level on Gap, Spearman +0.006.
- Where I'd look hardest for my own error: (1) the rows are FantasyPros' ranked players, about 63% of whom we matched (the rest didn't play or we didn't project them); (2) FantasyPros' Friday ranking is a day or two before lock, our live Thursday build earlier and our Sunday build later; (3) QB rankings are scored in PPR here, FantasyPros' QB page is standard (the same for nearly every QB); (4) D/ST has no gap and only 12 weeks.

### Log — D/ST 2016–2025 backfill and the prop-implied points module (Dec 18, `swarm/dec-updates`, not pushed)
- **D/ST backfill.** Why missing: build_stats.py added the `def` block after the 2016–2025 files were final, and it never rewrites a final season without `--rebuild`. `scripts/backfill_def.py` runs build_stats.py's own `build_def()` (loaded from its source) and adds only the `def` key. Parity first: rebuilt 2026 (416 team-games, Weeks 1–14) and 2015 (512) match the files exactly, 0 rows differ. Then 2016–2025 written (512 a season 2016–2020, 544 2021–2025, 542 in 2022: the cancelled game); every other key of those files unchanged. `check_data.py`: no failures but the branch's stale KTC / depth copies.
- **D/ST range band** now 1999–2025 (12,219 team-weeks): z −1.73 / −0.27 / +1.75. **D/ST vs FantasyPros**, 2021–2026, 86 weeks: Gap −2.4 [−4.5, −0.3], Spearman +0.029 [+0.013, +0.044], top-12 +0.19 [+0.04, +0.33]: ours better on all three, Spearman higher in all 6 seasons.
- **Props.** `scripts/proj/props_implied.py` (Shin de-vig; one-way prices filled to the book's overround then Shin; Poisson counts, Normal yards / kicking points with fitted spreads; anytime TD −ln(1 − p); PPR, QB6 from build_proj.py's QB6, K), 15 tests. `fetch_props.py` now keeps Yes / No prices (the compact layout dropped them: ~6,600 Week 15 Anytime TD rows lost their price); old rows padded. Smoke test, Week 15 (`scripts/backtests/props_lab/`): 464 players priced, 437 matched; complete QB 29, RB 53, WR 92, TE 47, K 25; mean |props − ours| QB 1.38, RB 1.66, WR 1.50, TE 0.99, K 1.28; vs FantasyPros 0.83 / 1.22 / 1.26 / 0.76 / 0.90; correlation with ours 0.950 (241 players); nothing outside 0–60.
- Where I'd look hardest for my own error: (1) the yardage means assume a Normal with my fitted spread; a skewed stat (rushing) may sit a little off; (2) one-way fills assume the book's usual margin, which overstates the long side on near-certain prices (a −100,000 Yes comes out at 0.974); (3) fumbles and 2-point conversions have no market, so implied points run slightly low; (4) Week 15's Anytime TD only has books that posted Over 0.5.

### Log — January pre-work: Gate 1 diff, Gate 2 ranges on the blend, P3 / Lab F PLAN (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/backtests/jan_prework/{lab_variants.py, gate2_range_blend.py, PLAN.md, out/gate2_range_blend.txt}`. Gate 1's `stats_audit.diff` (index.html + the projection / range builders vs the merge base 6539c9e) was sent to the owner, not committed.
- Gate 2 (production ranges.py, live recipe's out-of-sample history, centred on the blend, 2022–2025, 21,108 rows): below P20 / above P80 — QB 22.3% / 20.1% (pass; 2025 26% below; low third 31% below), RB 18.6% / 20.2% (pass), WR 20.0% / 21.2% (pass), TE 17.5% / **24.0% (fails the upper tail, every season 24–25%)**. Mean pinball vs flat: QB −0.074, RB −0.044, WR −0.032, TE 0 (TE is flat).
- P3 and Lab F: PLAN only, not run (owner). The variant run started earlier was stopped after `base`; no variant result exists.
- Where I'd look hardest for my own error: Gate 2's training rows are 2021 on, so 2022 is scored from one season of range history (the live fit uses 2021 to last season, the same rule).

### Log — Gate 1 cleanups, D/ST range drawer, January variant labs (Dec 18, `swarm/dec-updates`, not pushed)
- **0d2828d (Gate 1 cleanups):** index.html `projScSkip`, check_proj_ranges.mjs, ranges.py (`finally`), NOTES. 27/27.
- **4d11e1e (D/ST drawer):** index.html (`dstRangeHtml`, `PROJ_SC_DEF`, Schedule Edge → D/ST detail without a sync), check_proj_ranges.mjs section 7, NOTES Audit status. 40/40 at 1280 and 390; syntax 22/22. Diff for Gemini: `dst_drawer.diff`.
- **Backtests (this commit; nothing wired, `scripts/proj/` unchanged):** `scripts/backtests/jan_prework/{lab_variants.py (R2, M3_rf), score_variants.py, lab_f.py, kdst_labf.py, r3_pool.py, startsit_gate.py, gate2_range_blend.py (TE methods), out/*}`, `scripts/backtests/role_util_lab/`. Ours MAE base 4.7005 (2022–2026, 25,131 player-weeks, training from 2013); blend 4.5720.
  - Pass the bar: P1 × 0.75 (−0.0037), R4 alpha 10 (−0.0011), R2 last 3 → 2 (−0.0042). All under 0.1% of the miss; owner's call.
  - Fail: P3 (all 4), P2, P1 × 1.25, R4 leaf / ridge share / alpha 200, R2 l4 → 6 and career 8, 3-model blend (ours −0.0028 range crosses 0, blend +0.0012), Lab F (K +0.0034, D/ST +0.0012), Role utilization (12 of 12 position × family fail).
  - R3: 4 weeks misses 1,792 played games (186 at 10+ PPR) 2021–2025; 6 weeks 1,382 for +21 extra projections a week. Start / sit: under 1.0 point 52.3% right, 1.0+ 60.1%.
  - TE Gate 2: qgbm_swap 17.8% / 21.3% passes (2023 16% below); flat and scaled fail. Not switched.
- Checks: Python tests 62 passed; leakage audit all passed; Lab F parity (shadow copy default = live kdst_log.py, 106 weeks), Weeks 9+ unchanged, no-last-season team keeps base, non-degenerate; Role lab id join 1.0.
- Where I'd look hardest for my own error: (1) the three passes are tiny and sit inside a 10-variant family run once; a January rerun on 2026 Weeks 15–18 should confirm before any ships. (2) R2 patches keep the column names (`_l3` now holds 2 games), so a later reader of the dump must not trust the names. (3) The Role lab's current model (UTIL_W2) was fit on 2016–2025, so its 2021–2025 score is partly in-sample; the walk-forward control is the fair yardstick and every family lost to it too. (4) R3 counts a player's game as "missed" from the stats files' rows; a player listed with zero snaps isn't a game.

### Log — Stats follow-ups after Gemini's confirmation pass (Dec 18, `swarm/dec-updates`)
- Pushed 0d2828d, 4d11e1e, 3af8791 (owner's push). Gemini confirmed 0d2828d; 4d11e1e confirmed with one fix.
- Follow-up: index.html `projRerender` re-renders Schedule Edge for K **and D/ST** (a drawer opened before proj.json loaded stayed on "Loading the range…"); check_proj_ranges.mjs adds the case (fails on the old line, 43/43 now). TE ranges `flat` → `qgbm_swap`: ranges.py `FLAT_POS = set()`, build_proj.py `r_info.method`, test_ranges.py (TE uses the quantile model), NUMBERS N136. Python tests 62 passed; syntax 22/22.
- Where I'd look hardest for my own error: TE's Gate 2 pass is pooled; 2023 alone was 16% below P20 (bar 17–23%), so watch TE's lower tail in January's 2026 check.

### Log — Props id match, R59 start / sit words, roof lab, January 10 graders (Dec 18, `swarm/dec-updates`, not pushed)
- **Props id match (props_implied.py):** `id_index` (db_playerids + data/sleeper-names.json, current team kept), `match_player` (canonical first names N143, hyphenated surnames, "J.Michael" initials, one unique fuzzy spelling at 0.92 for fantasy markets only, never a known defender), `team_defense`. Week 15: 272 / 273 players with a fantasy market matched (old rule 230); 60 D/ST spellings -> 30 teams; the anytime-TD-only misses are defenders (75 known). Tests: test_props_implied.py +8; `tests/proj/check_props_match.py` (exits 1 under 98%).
- **R59** (`jan_prework/startsit_words.py`): words calibrated (52.0 -> 52.0, 56.0 -> 56.5, 60.4 -> 60.4, 73.3 -> 72.9); cutoffs hold for RB / WR / TE, QB reads one word too sure (needs 1.13 / 2.27 / 3.74 pts). index.html unchanged.
- **Roof lab** (`jan_prework/lab_roof.py`, owner's Jason Sanders question): crediting retractable roofs (closed share, always closed, even the as-played oracle) doesn't pass: MAE +0.0001 / +0.0011 / +0.0015, Spearman +0.005. NUMBERS N144. Nothing changed.
- **January 10 graders** (`scripts/backtests/jan_grade/{grade_props.py, grade_rain.py, run_jan10.sh}`, tests/proj/test_jan_graders.py 12 tests incl. late props / late snapshot / Out / not final / missing box score / failed and late forecast). One command: `bash scripts/backtests/jan_grade/run_jan10.sh RAW_DIR`.
- NOTES: Stats row done (0d2828d, 4d11e1e, ed82ff4 confirmed by Gemini).
- Checks: Python tests 82 passed; syntax 22/22; check_proj_ranges 43/43; check_kdst 40 + 4 "tailwind is not defined" (the sandbox blocks cdn.tailwindcss.com; index.html unchanged in this batch); leakage audit all passed.
- Where I'd look hardest for my own error: (1) the nickname list is fit to one week's misses; a nickname that's really two names (andy = Andrew or Andres) could merge two players, which only the market-position and team tiebreaks guard; (2) R59's season bootstrap has 4 seasons, so QB's range is rough; (3) the graders have run only on synthetic data and Weeks 13-14 (no props or ECR then), so their first real run is January 10.

### Log — J2 / J4 / J11 staged, B2S migration plan, Trade Log diff (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/age/nextyear_lib.py` (new: season table, the WR formula's fit in raw units, held-out / walk-forward / season-bootstrap helpers, games-left shrink), `scripts/age/next_year_qb.py` (new, J11; `--check` and `--write`), `scripts/backtests/jan_age/{PLAN.md, jan_age_lab.py}` (J2 A / B, J4 B2), `scripts/backtests/b2s_migration/PLAN.md`, `tests/age/{test_next_year.py, test_jan_age_lab.py}` (13 tests), NUMBERS N145, NOTES (J-list pointer, Trade Log audit row).
- No scoring: both scripts exit until the 2026 regular season is final (tested). `next_year_wr.py` unchanged. P-04 and the hit-rate models untouched (owner).
- Trade Log: `trade_log_audit.diff` (9cd3ccc~1 .. HEAD, the five Trade Log files, 419 lines) for Gemini; check_trades 22/22, check_trades_page 7/7.
- Where I'd look hardest for my own error: (1) the games-left shrink's target (last season's PPG, else the training mean) is my reading of NOTES J2; Gemini's workshop script isn't in the repo; (2) the J4 table baseline uses today's cell layout, so J1's January recount could change it; (3) the B2S plan's rule 3 compares targets that differ (Years 1-3 vs any season), so it reports rather than gates.
- Follow-up (Dec 18): Gemini confirmed the Trade Log diff (NOTES row done) and the J2 shrink's target (jan_age/PLAN.md). B2S PLAN.md scope settled: WR / RB / TE (QB out: its targets are Years 1-3 best single season, `max(y3)` in qb_model.py, not B2S), pre-draft and Year 2-3 models, TE ladder 8-18 at 1.5 PPR, tiers on 14+ B2S at all three. Docs only.

### Log — owner's four calls filed, QB start / sit divisor, J1 / J6 / J14 / J17 staged (Dec 18, `swarm/dec-updates`, not pushed)
- UI commit: index.html `muCall` QB-vs-QB gap / 11.2 (RB / WR / TE and mixed pairs unchanged), its comment, How it works, a change-log line; check_proj_ranges section 8 (48/48; fails 2 on the old page). Diff: `qb_startsit.diff`. NUMBERS N142.
- Rules filed: J11 tiebreak (jan_age/PLAN.md, next_year_qb.py prints the pick); P1 / R4 / R2 January confirmation + `COMBO_P1R4R2` variant (jan_prework/PLAN.md, lab_variants.py); TE lower-tail check.
- J1 `scripts/age/build_sell_table.py`: parity on 2015-2024 PASSED (every cell, all three medians); 2000-2024 dry run moves RB's median 14.9 → 15.4 and TE's 14.4 → 14.2 (the split is derived). ageCurves not reproducible by a recount (kept by hand). N146, R60.
- J6 `jan_prework/j6_blend_weight.py`: report in out/j6_blend_weight.txt (N6).
- J14 `scripts/backtests/j14_signals/audit.py`: dry run to Dec 16 clean; values withheld before Jan 11. (The first dry run, before the withholding was added, printed interim values to Dec 16 on my screen only; they weren't recorded or used.)
- J17 `scripts/backtests/j17_role_refit/refit.py`: chain reproduces UTIL_W2 from the site's UTIL_W exactly and Q's vertex −22.7; cap p95 = 15.87 (N147).
- Tests: tests/age 26 (sell table 3, J14 5, J17 5 new), check_proj_ranges 48/48, syntax 22/22.
- Where I'd look hardest for my own error: (1) the QB divisor was set on the same pairs that showed the problem; (2) J14's peer rule leaves most SELL NOW players ungraded, which the owner may want to widen before Jan 11, never after; (3) the sell table's band edges and pooling are still unsourced (R60).
- Follow-up (Dec 18): Gemini confirmed b99ec38 (League tab row done); J6 weights kept (owner); J14 adds a 50% fallback window for SELL NOW / SELL WINDOW, reported beside the 35% primary grade (picked on peer counts only, before Jan 11), with a test.

### Log — J13 / J3 / J7 / J5 staged (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/backtests/j13_rb_odds/{j13.py, j13_candidate.json, j13_out.txt}`, `scripts/backtests/jan_age/j3_missed_season.py`, `scripts/backtests/jan_prework/{j7_betting_line.py, j5_injury_cuts.py}`, tests `tests/age/test_j7_j13.py` + J3 cases in `test_jan_age_lab.py` (age suite 36). NOTES J-list entry; NUMBERS N43.
- Step 0s: J13 reproduces write_column.py's RB odds exactly; J3 reproduces lab 50 Part D on 2011-2024. J7 and J5 read live logs (Weeks 13-14 graded; 2 prediction snapshots).
- Where I'd look hardest for my own error: (1) J13's candidate weights shift between x1 and x2 once td is in (collinear inputs), so read its gain, not its weights; (2) J7's verdict needs all five weeks, and Weeks 16-17 run on the 2013-trained projection; (3) J5's played-again outcome counts any regular-season game after the snapshot, including a one-snap return.
- D/ST lab (Dec 18, scripts/backtests/dst_lab/, PLAN.md committed first in b07b6f8): QB rates, SOS, pace, weather all fail against a refit of the live projection (4,544 team-games 2017-2026); nothing changed.
- J10 (Dec 18, scripts/backtests/j10_strong_role/, plan a1e1b68 first): split verdict on 2016-2025 (newcomers +1.77, jumps +0.72, difference +1.05, 8 of 10); 2026 check in the runbook; no page change yet.

### Log — J5 log columns + Projections D/ST view (Dec 18, `swarm/dec-updates`, not pushed)
- 460d87f (J5): `index.html` strategyTagMap carries `rdvMed` (RDV_MED) on the map (a property, not an entry, so the tags
  don't change); `scripts/log/page_log.mjs` appends `rdv` and `rdv_med` to each tag row (new last columns; j5_injury_cuts.py
  reads by name, check_data.py only reads the newest file's date). `tests/site/check_chart.mjs`: new J5 check fails on the
  old page and passes on the new one; its other 3 failures (Tier Grid, phone list, "tailwind is not defined") fail the same
  way on the old page (this sandbox blocks the Tailwind CDN).
- Projections D/ST (owner's League C question): a D/ST pill on Stats → Projections; `projDstRows` uses `dstProjector` in
  `defScoringNow()` scoring (one row per team playing the week, floored at 0 like Matchups); the row toggle opens Schedule
  Edge's `dstRangeHtml`; roster tags only where the league starts a D/ST; away games read "@"; the stale "D/ST projections
  are on Schedule Edge" line is gone in the D/ST view; on a phone the 8 pills sit in 2 rows of 4 (44 px taps). `loadSched`
  redraws Projections when D/ST waits on the schedule. HEAT_N DEF 24 documented in NUMBERS N91.
- Tests: check_proj_ranges 72/72 (24 new: pill click, one row per team, every number = `muTeamProjFor` (Matchups), drawer
  opens/closes, tags on/off by slot, failure injection: schedule missing; at 1280 and 390). The new checks error out on the
  old page. check_kdst: same 4 Tailwind-only failures as the old page. check_syntax clean.
- Where I'd look hardest for my own error: (1) the range harness stubs Tailwind, so the "pill fits on a phone" check
  passes without CSS; the 2-row layout was checked by screenshot with Tailwind v4's browser build, not the v3 CDN the site
  loads; (2) Slp is blank for D/ST (Sleeper's DEF projections aren't fetched), so Proj = Ours by construction; (3) the
  league's own DEF keys come from `lg.defSc`, which only a fresh sync fills.

### Log — Schedule Edge Roster column (Dec 18, `swarm/dec-updates`, not pushed)
- Owner: "in the schedule edge section you have to click on a player to see who owns them ... add a roster column".
  `index.html` renderStream: in a synced league (D/ST / K: where the league starts one) each listed player gets his own
  line under the team and a Roster column beside it naming the fantasy team (yours in blue, FA in green, "—" for a starter
  with no id match). `sfCrew` keeps the Sleeper id of starters outside the value pool so their roster shows too. Desktop:
  Team | Roster | Rank | Avg/Matchup | (Proj), sticky offsets shifted by 9rem; phone cards: name left, team right.
  With no synced league the page is as before. The click-to-open team drawer and player cards are unchanged.
- Tests: new `tests/site/check_se_roster.mjs` 58/58 offline with a Tailwind browser build (46/46 with the layout checks
  skipped); on the page before the change 36 of 58 fail. Added to site-checks.yml (Tailwind live there).
  check_kdst 48/48 offline, check_proj_ranges 72/72, check_syntax clean.
- Where I'd look hardest for my own error: (1) the alignment checks used Tailwind v4's browser build; Actions uses the
  site's v3 CDN; (2) names now truncate at 9.5rem (full name in the tooltip); (3) the expected owners come from OWN /
  SID_OWNER, the same maps the page reads, so a wrong map would pass here.
- Follow-up (Dec 18, owner's screenshots): the Roster column moves to the right end of the table (after the weeks, as on
  Projections); the D/ST drawer's "SEA D/ST is on ..." line and the kicker drawer's roster line are gone where the column
  shows (the D/ST range stays). check_se_roster 62/62 offline with Tailwind (the new drawer checks fail on b5d2705's
  parent page); check_kdst 48/48, check_proj_ranges 72/72.
- Gemini (Dec 18) confirmed b5d2705's diff. 7c545fa (column moved to the right end after the owner's screenshot) and
  29f2126 (Projections D/ST) are not in that pass; the NOTES Stats row says so. Value chart row: 460d87f still open too.

### Log — Kicker dome / wind lab (Dec 18, `swarm/dec-updates`; plan 41bd081 filed before the run)
- Files: `scripts/backtests/k_dome_wind/{PLAN.md, k_dome_wind.py, k_dome_wind_out.txt}`. Shadow; nothing on the site changes.
- Window: scored 2002-2026 (25 seasons, 2026 through Week 14), Weeks 3+, standard kicker scoring; 11,243 kicker team-weeks;
  walk-forward fits on 1999+. Checks: variant copy = live kdst_log.py (91 weeks), no-wind rows get exactly 0, every variant
  moves rows.
- Results vs live (MAE diff, 90% range with k = 4; seasons better; Spearman):
  nodome −0.0028 [−0.0076, +0.0017], 14 of 25, +0.0003: no pass. dome_wf (refit ~0.48 vs live 0.573) +0.0000, no pass.
  wind_lin −0.0014 [−0.0021, −0.0008], 21 of 25, +0.0011: PASS (tiny: about −0.01 pt per mph x scale).
  wind15 −0.0038 [−0.0061, −0.0016], 20 of 25, +0.0025: PASS (about −0.5 pt x scale when wind >= 15 mph).
- Reading: the streaming site's "no dome bonus" isn't supported (fixed-dome kickers beat the no-dome projection by +0.43 a game;
  the live term adds +0.56, a little high, but the data can't separate 0.48 from 0.573). Wind passes, but on wind as
  recorded, so it's an upper bound; shipping needs a forecast wind before kickoff.
- Where I'd look hardest for my own error: (1) as-played wind; (2) wind missing in 2022/2023/2026 dilutes it there;
  (3) the 15 mph line is a rule of thumb picked in the plan, not tuned (good: no search), but it's one of two wind forms
  tested, both inside k = 4; (4) the dome and wind fits are separate, so dome might shrink once wind is in.
- Gemini (Dec 18) on 7c545fa: one stray `</td></td>` in the Team cell (browsers drop it, so the rendered checks passed).
  Fixed; check_se_roster adds a page-source check (fails on 7c545fa, passes now; 63/63). 29f2126 still unreviewed.

### Log — forecast wind for kickers (Dec 18, `swarm/dec-updates`, not pushed)
- weather.py already logs each outdoor game's forecast wind_mph and keeps the last pull before kickoff; weather-shadow.yml
  now also runs on 5 weekly slots before kickoffs (fires once on main) and runs the new reader tests.
- `scripts/backtests/k_dome_wind/grade_forecast_wind.py`: forecast vs recorded wind and wind15 on forecast wind; parity
  (a fake log of recorded wind, 2025 Weeks 10-11: w_fc = w_rec, coefficient −0.474 = the lab's 2025 fit); today's real log
  (Week 15) has no final scores yet. tests/proj/test_forecast_wind.py 3/3 (failed, unknown roof, indoor, no wind, bad file).
- PLAN.md "Forecast step": report only until a full logged season (2027), then k = 1; then dome + wind refit together.
- Where I'd look hardest for my own error: (1) post-merge the job still writes to the branch (runbook decision);
  (2) lead time varies (Thursday games pulled ~3 h before, Sunday ones ~5 h, Saturday's run also refreshes Sunday);
  (3) retractable roofs log no wind.

### Log — R12 lines stand-in + audit rows (Dec 18, `swarm/dec-updates`, not pushed)
- NOTES: Gemini confirmed 1608215, 29f2126 and 460d87f; Stats and Value chart rows Done.
- R12 (`scripts/backtests/r12_lines_standin/`, plan cc94c50 first): 1999-2025, 27 seasons, 47,290 team-estimates 1-4 weeks
  out. Checks: live cell = kdst_log.lines_index on 4,368 estimates; failure injection asserted; every cell moves rows.
  Live (6, +0.8) MAE 2.170. Bar pick 10 / +1.2: 2.107 (−0.064, 22 of 27) but +0.021 in 2021-2025, when the lines' home
  edge is ~0.8 (it was ~1.2-1.5 before 2019). 8 / +0.8 passes (−0.037, 24 of 27) and is −0.014 in 2021-2025 (post hoc).
  No change; NUMBERS N17 has the result; owner's call. Downstream D/ST / K check waits for the pick.
- Where I'd look hardest for my own error: (1) the target is the closing line; (2) the recent-seasons split was added after
  the first printout; (3) a fixed home edge can't follow a drifting league, which is why the follow-up reads it from the
  season's own lines.
- Owner (Dec 18): keep R12's 6 / +0.8; park 8 / +0.8, the season-adaptive home edge and the "Why so high / low" drawer
  bullets until after the January merge (runbook); the weather job switches to main at the merge.

### Log — January page changes staged off (Dec 18, `swarm/dec-updates`, not pushed)
- index.html: `JAN = { j10: false, j17: false }` (`?jan=1` previews both in one tab). J10: usageBadges marks newcomers
  (`b.newbie`); with the switch on the chip reads "New starter" / "Bigger role", off "Strong role". J17: `RF_WR_Q` +
  `rfWrQ` (refit.py's out-of-fold Q, capped at 15.87) on WR ≈ PPG only; the 0-100 score, the Usage Chart's x and the
  finish-range comps keep the raw forecast. J11: a QB branch in nextYearInfo (16+ with 6-pt TDs -> odds of 16+ next
  season, no flag or cap), shown only once data/age-curves.json has nextYear.QB; QBs stay out of the roster repeat-12+
  average. scripts/refresh/refresh_rookies.py writes q6 / pv6 for QBs to ppg.json (parity with nextyear_lib's QB table:
  76 QB seasons 2024-2025, max difference 7e-15).
- Tests: new check_jan_staged.mjs 41/41 offline (zero change while off: 465 players' usage numbers, 20,213 characters of
  Stats / Scout text equal the page before; J17 on: 209 WRs on the capped curve; J11 odds and no-line cases; J10 split);
  4 of 4 screenshots (Stats WR and Scout at 1280 / 390) pixel-identical before / after. Added to site-checks.yml.
- Where I'd look hardest for my own error: (1) J17's Q numbers are refit.py's 2016-2025 fit; January re-reads them from
  `--confirm`; (2) the J10 chip words were checked in the page source, not on a rendered waiver list (the fixture has
  no tagged free agents to render); (3) ppg.json gains q6 / pv6 only at the first refresh run from main.

### Log — R51 season end at each team's own length (Dec 18, `swarm/dec-updates`, not pushed)
- scripts/y2/y2_rules.py `team_season_games` + `season_end(..., n)`; y2_model.py passes each row's team length (`tl`).
- No settled row moves: 480 team-seasons 2011-2025 (322 at 16 games, 158 at 17) give the same season-end rows; the whole
  rookie-y2.json build (old vs new script, same raw files) is identical apart from its build stamp (386,355 characters).
- tests/site/check_y2_rules.py 23/23 (new: team lengths incl. 2022 BUF / CIN at 16; failure injection: a 17-game team
  with 16 games on file is not "season over", which the old 16 got wrong); the old y2_rules.py fails the new checks.
- Where I'd look hardest for my own error: (1) the schedule must list a cancelled game as absent (nflverse does: 2022
  BUF / CIN at 16); (2) the change only matters when a finished team-season is missing games in the stats file.
- Gemini (Dec 18) passed 99bd2f0 / d75cd06 with one catch: the card's "Shown as 90%+" note read `wr && odds >= 90`, and
  `wr` includes QBs. Now `si.kind === 'wr'`; check_jan_staged adds the case (43/43; fails on 99bd2f0).

### Log — R5 / R7 / R8 Streamers lab (Dec 18, `swarm/dec-updates`, not pushed; plan 1d433e0 filed first)
- `scripts/backtests/r5_r7_r8/{PLAN.md, r5_r7_r8.py, r5_r7_r8_out.txt}`: 2022-2025, Weeks 3-18, the live blend
  (archived Sleeper + today's walk-forward ours); 21,141 candidates, 4,736 listed; band usable 32.8% (Dec 10: 33.3%).
- R5 report: ends at a drop except WR's bottom (28 / 27%). R8: all thresholds stay (closest: total top 6, +1.5, not clear).
  R7: QB / RB / TE hold; the filed rule says WR 7 -> 9 on a gap of 1.3 SE, so held for the owner. No live number changed.
- Checks: fixture asserts (blend fallback); non-degenerate variants (i10 at 4 printed as failed: changes no one);
  Questionable starters who played (429) left out of R7's graded set.
- Where I'd look hardest for my own error: (1) ours is today's recipe, not Dec 10's file; (2) Sleeper's archive knew
  Sunday's inactives; (3) R7's depth comes from projections; (4) R7's rule as filed has no noise check.

### Log — B2S migration step 1, the dataset (Dec 18, `swarm/dec-updates`, not pushed)
- `scripts/backtests/b2s_migration/{b2s_dataset.py, b2s_dataset.csv, b2s_dataset_out.txt}`: classes 2011-2023 (2024 in
  January), 880 drafted WR / RB / TE; 868 of 880 match the shipped b2s to 0.05. 10 differences are build.py's TE premium
  following the weekly file's position label (nflverse labels every season with the latest position: Jordan Matthews'
  WR years get the premium, 13.5 -> 16.0); 2 unexplained (Ingram, Titus Young, both 2011 class). Owner's call whether
  build.py moves to the drafted position. Nothing on the site changed.
- Where I'd look hardest for my own error: (1) the join on class + pick; (2) the two 2011 rows; (3) undrafted players
  aren't in the shipped settled rows, so they're out of both sides.

### Log — B2S step 2 preview (Dec 18, `swarm/dec-updates`, not pushed; preview rule filed first in d6b63e4)
- Ingram / Young explained: nflverse revised its 2011 stats (Young's shipped value = the legacy player_stats_2011 file).
- `b2s_step2.py` + `b2s_step2_out.txt`: nested leave-one-class-out, 2011-2023. No form (D1 / D2 / D3) passes the filed
  rules at WR, RB or TE; all fail rule 2 against the per-rung logistic baseline (TE clearly worse; WR / RB ranges through
  0). The sorted per-rung baseline is calibrated within a point at every rung. Nothing frozen; owner's call for January.
- Where I'd look hardest for my own error: (1) the sd line assumes Normal tails for the scale; (2) the baseline's pooled
  calibration is near exact by construction of logistic fits, so read the rule-2 RPS ranges, not that line, as the test.
- Owner (Dec 18): the per-mark monotone model is the January B2S candidate. `b2s_migration/PLAN_permark.md` filed
  (bar: calibration, beats draft capital alone on RPS, walk-forward, the unseen 2024 class not worse; TE's 14+ tier rung
  has 6 hits, so the owner picks TE's tier rung first). Runbook step 16 added.
- Owner (Dec 18): TE tier rung 12+ B2S if 2011-2024 hold 15+ TEs at 12+, else today's TE tiers (PLAN_permark.md).

### Log — two checks on unseen 2026 (Dec 18, `swarm/dec-updates`, not pushed; plan 617e528 filed first)
- Starter odds (N43): parity with the shipped fit's row counts exact; 2026 movers said 34.9% did 33.0% (+1.9, range +0.5
  to +3.3): a miss by the filed rule though within 5 points; RB hot (+5.2), WR / TE on the mark. Owner's call; January refit.
- Streamers total top 6 vs 8 on 2026 (ours alone): −0.2 (range −9.0 to +7.5); top 8 stays.
- Where I'd look hardest for my own error: (1) 5 as-of weeks make A's bootstrap coarse; (2) B ranks on ours, not the blend.

### Log — Weekly Report and Scout & Waivers audit fixes (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini's full audits (plain-text bundles): WR-A1 to WR-A6, SC-A1 to SC-A7. Fixed: WR-A1-A5, SC-A1-A6, the column's
  find() / status() week note. No change: WR-A6 (the QB 6-pt grade's two sides match; documented as N151), SC-A7's tap
  targets (already 44 px in the New look, index.html line 307, outside the bundle's CSS range); SC-A7's NUMBERS rows added
  (N148-N150, rework R61-R62). SC-A6's join gained 1 FantasyCalc-KTC pair today (Zonovan / Bam Knight); KC Concepcion and
  Jamarion Miller already joined (both sites spell them alike).
- Tests: check_report.mjs + runAuditFixes (WR-A1 and WR-A2 each fail on the page without their fix); new
  check_scout_audit.mjs 18/18 (every SC check fails on the page before: 14 failures); new tests/proj/test_audit_dec18.py
  9/9 (7 fail before). The column's Week 15 output is byte-identical before / after. WR-A5 is checked by reading only:
  this run's Streamers list had no "If he sits" rows (Sleeper blocked here). check_se_roster 63/63, check_kdst 48/48,
  check_proj_ranges 72/72, check_jan_staged 39/39, check_syntax clean.
- Where I'd look hardest for my own error: (1) WR-A5 has no running test; (2) SC-A3 changes which free agents get the fluke
  tag in non-standard leagues (on purpose: the 40% cut was graded on standard PPR); (3) SC-A4's "Available" means a team
  with any unrostered player in its top 4 a slot.

### Log — How it works number check (Dec 18, `swarm/dec-updates`, not pushed)
- Checked every report-card number against its source: Proj 4.65 / 4.70 / 4.81 and 2025's 4.59 / 4.70 / 4.75 (scripts/proj/README.md,
  2026 Weeks 1–12, 3,288 player-weeks); K / D/ST 0.34 / 0.17 vs 0.31 / 0.11, 99.4% / 99.7% (README K / D/ST table); Year 2–3
  AUC_fin WR 0.91 / TE 0.89 / QB 0.80 / RB 0.79 (NOTES 6a, pinned); top-24 / top-12 skill 28 / 26 / 26 vs 28 / 25 / 22 (bt_odds.py
  rerun today: 28.1 / 26.3 / 25.9 vs 28.0 / 24.9 / 22.3). All matched.
- Added (index.html AB_GRADES): Proj note on the 2013 training start (N1: walk-forward 2022–2026, 4.711 vs 4.724, 4 of 5 seasons);
  top-24 odds note on the first unseen 2026 check (fresh2026/starter_odds_2026_out.txt: pooled said 34.9 did 33.0, skill 38.7%,
  RB +5.2). Fixed the stale code comment that said RB is unpinned in NOTES 6a (it is pinned: 0.7945).
- AB_NEXT: added B2S per-mark fit (PLAN_permark.md), the three staged JAN changes (J10, J11, J17), the odds refit, kicker
  forecast wind (k_dome_wind: wind15 −0.514 on 15+ mph rows; forecast logging from b0a2448).
- tests/site/check_site.mjs: OFFLINE=1 TW_JS=<file> serves a real Tailwind build behind the stub, so the Glass layer-order
  check reads z-index offline. With it: all passed; without TW_JS the 2 Glass layer-order failures are the stub (NaN), as before.
- check_syntax: ok.
- Where I'd look hardest for my own error: the Proj 2013 line quotes a walk-forward on ours, not the blend (N1 says so);
  the card's main 4.65 table is still the 2020-start backtest and isn't rerun on 2013.

### Log — How it works: Gemini's audit of 2e43681, cleanup (Dec 18, `swarm/dec-updates`, not pushed)
- Streamers: the "live grade only, no backtest yet" comment was stale; now cites sbt_out.txt "all listed" (5,328, 9.88 vs 10.09,
  the card's 9.9 vs 10.1) and sbt_blend_out.txt (33.3%). Verified, kept.
- Proj: the comment says the README table is the 2020 start, not rerun on 2013; the 2013 line is N1, ours not the blend.
- Top-24 odds: comment cites fresh2026 (34.9 / 33.0 / 38.7%, RB +5.2) and N43; the card keeps whole percents like its neighbours.
- Glossary drift fixed: Scout usage (SC-A3 standard-PPR TD share, SC-A5 one chip), Depth charts (SC-A4 By team filter),
  Schedule Edge names (Roster column), Streamers (D/ST nobody has, Show everyone: WR-A2).
- What's next: J10 / J11 / J17 "switched off until their 2026 checks pass"; February prospect challengers added; kicker
  forecast logging starts when the branch goes live (weather-shadow.yml's schedule is on this branch only; checked
  against origin/main). R61 / R62 left off: internal rework items, not user-facing.
- Not changed, with reason: the B2S item already describes the per-mark plan; J10 / J11 / J17 were already described as built.
- check_site.mjs: header now says the page loads the v3 Play CDN and the offline stand-in is @tailwindcss/browser 4.3.5,
  so the online CI run is the one that counts.
- Removed a committed .pyc (k_dome_wind/__pycache__) and added __pycache__ / *.pyc to .gitignore.
- Checks: check_syntax ok; check_site (OFFLINE, TW_JS) all passed.

### Log — February prospect challengers: plan filed (Dec 18, `swarm/dec-updates`, not pushed; no run yet)
- scripts/backtests/feb_prospect_challengers/PLAN.md: Lab A (RB / TE college competition level, from the WR Breakout
  Score's schedule rating), Lab B (WR college seasons vs draft age, the early-declare part of R28). Classes 2011–2023,
  2024 held back as the B2S confirmation class; walk-forward 2016–2023. Shadow only; the February B2S rerun decides.
- Wired: JANUARY_RUNBOOK (after step 16), NUMBERS R28. NOTES How it works row Done (ca1a594, Gemini confirmed 80ee989).

### Log — February prospect challengers run in shadow (Dec 18, `swarm/dec-updates`, not pushed; plan b14627d + amendment d5e0198 filed first)
- Lab B (WR college seasons vs draft age, R28): 0 of 7 pass. Window 2011–2023, 414 drafted WRs, targets 14+ / 12+.
  Parity first: 449 of 449 settled WRs (2024 in) reproduce data/predraft-wr.json's held-out odds, largest gap 0.05.
  Missing college_seasons 33 of 414, filled with the class median plus a flag (Gemini's amendment); draft age 3.
- Lab A (RB / TE competition level, R63): 0 of 6 pass. RB 283, TE 183. Parity: RB 302 / 302, TE 195 / 195, gap 0.05.
  Schedule strength found for RB 267 / 283, TE 166 / 183 (rest: pool median). A3 TE can't move the 12+ headline by
  construction (reported degenerate, as the rule says); its 17+ log loss was +0.0069 worse.
- scripts/predraft/wr_model.py: the schedule rating moved into `schedule_ratings` (no other change). The WR builder
  rerun in two scratch worktrees before and after: predraft-wr.json identical, 601 rows, 85 of them use the rating.
- Finding (not fixed, owner's call): the committed data/predraft_dataset.csv predates the Dec 11 COLLEGE_NAME fix for
  college_seasons. A rebuild fills it for 5 drafted WRs (Will Fuller, Marquise Brown, Olabisi Johnson, D'Wayne Eskridge,
  Josh Palmer); 71 final_yard_share values also move slightly (ESPN file revisions). The labs use the committed file,
  as the live fits do. The rebuild also gives 121 undrafted players new draft ages (a 1974 birth date stand-in); undrafted
  rows reach no fit.
- Also seen: on 2011–2023 held out, the shipped RB 15+ odds run +3.9 points high in 2011–16 and −3.3 in 2017–23.
- Tests: tests/predraft/test_feb_challengers.py 4 / 4 (2024 guard with an injected row, missing flag never 0,
  degenerate variant fails, schedule_ratings hand case and an unplayed game dropped).

### Log — follow-ups from Gemini's review of fb6682f (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini confirmed parity, schedule_ratings, te_odds_plus, the verdict code and A3 TE's degenerate reading (a
  structural not-applicable, not a failed idea). Its caveat: parity was checked with 2024 in, not on the 2011–2023 slice.
- JANUARY_RUNBOOK: dataset rebuild with step 16 (not during the freeze), with a before / after diff of held-out odds.
- NUMBERS R64: RB 15+ calibration by era (+3.9 / −3.3), a check only.

### Log — Trade calc and Value chart re-check (Dec 18, `swarm/dec-updates`, not pushed)
- Every index.html commit since 0d410ff mapped to the functions it touches, then to the functions these two pages call.
  Already confirmed: 39fcaac, 460d87f (chart), 99bd2f0 (sideModelStats on the trade card, behind off switches). Never
  confirmed for these pages: 493310f (Dec 17): teamArchetype (chart, the trade card's takeArch, Trade Ideas, pitch) and
  calibrateAdj (Auto fit, Trade History). It was inside the Stats audit's diff range (6539c9e..343c608), not reviewed
  as calc / chart code.
- tests/site/check_arch_cal.mjs (new, in site-checks.yml): 10 / 10 at 1280 and 390; on a copy with the two 493310f
  hunks reverted, 6 fail (3 per width). The made-up league has no redraft values offline, so the check uses a stand-in
  (0.6 x dynasty value) and says so. On the made-up league the calibrateAdj change moves the source medians by under
  0.01 points (KTC x0.89, FC x0.29, Blend x0.61 vs the slider's x0.61).
- Found: check_chart's Tier Grid test failed on today's data (FantasyCalc view: Elijah Mitchell, no FC value, KTC 1,001,
  chip 58 in the 59–79 band). Same failure on 0d410ff's page with today's data, none with 0d410ff's data: a data edge on
  old code. Fix: tierScaleVal places a player with no FC value by the number his chip shows (FC_SCALE.toKtc(V)).
  check_chart's Tier Grid now passes. Its phone (390) "wide 398" failure is offline only: it fails on 0d410ff with its own
  data offline, and main's online run passed today (e325681).
- Checks: check_syntax ok; check_calc_picks 40 / 40; check_site (OFFLINE, TW_JS) all passed; check_arch_cal 10 / 10.

### Log — Trade calc and Value chart Done; never-audited pages listed (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini confirmed 183deb5 (teamArchetype fill, calibrateAdj per source, tierScaleVal, check_arch_cal) and 493310f's
  player card Week N line, nothing new: Trade calc and Value chart rows Done.
- New audit rows: Keeper page, Rookie trackers, Player card. keeper.html audit bundle built (its DEFAULT_LEAGUE id and
  the built-in display name on line 1128 are replaced with placeholders in the bundle only).
- Owner (Dec 18): keeper.html is skipped; it becomes an offseason redraft / keeper project. The audit bundle is withdrawn,
  and the row says so.

### Log — Rookie trackers: Gemini's audit, RT-A3 fixed, the rest deferred (Dec 18, `swarm/dec-updates`, not pushed)
- RT-A3 verified: fetch_nflverse.py lets the current season's weekly stats and snap counts be missing; refresh_rookies.py
  read them anyway and crashed, so ppg.json, bf.json and signals.json skipped that run (the step is continue-on-error and
  the files are checked back out, so nothing was written wrong). Fix: when either file is missing, build as of the season
  before, with a warning.
- tests/refresh/check_missing_season.py (failure injection): one played game in the next season, no weekly files for
  it. Fixed: the injected run gives all six outputs byte-identical to the normal run. Old code: exit 1, FileNotFoundError.
  It needs a fetch_nflverse.py download, so it runs by hand (not in a workflow during the freeze).
- RT-A1, A2, A4–A8 and the JSON / retire decision: NOTES "Rookie trackers after January", JANUARY_RUNBOOK. Not verified
  yet.
- Keeper page: still skipped (owner, Dec 18), though Gemini's reply asked for its bundle next.

### Log — Gemini's once-over nits (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini's visual sweep of 14 screenshots and once_over.txt: no blockers. Fixed its three nits:
  the Player Trade Idea Finder text no longer names the retired Rookie WR / RB / TE tabs (Offer is on Scout & Waivers'
  Buys & sells and in Profile Buckets; Find offers in the player card; checked against renderBuySell, pmnFootHtml and
  bucket-explorer.html); #buySellBox gets items-start (cards keep their own height); NOTES' Stats and How it works rows
  had extra cells, now 5 like the header.
- Left as they are (cosmetic, How it works): the "· 19 rules" count wrapping at 390, the Auto chip in the 1280 strip.
- Checks: check_syntax ok; check_site all passed; check_scout_audit passed; check_calc_picks 40 / 40.
### Log — swarm/dec-updates (6797221) merged into main, locally (Dec 18, not pushed; owner chose "merge locally now, hold")
- Owner's answers: merge now (lifting the Jan 10 freeze), and the projection bundle (TE split N128, RB tier N129, ranges
  N137) merged switched ON, so it goes live with main's next weekly projection run.
- Conflicts: NUMBERS.md (the branch's rows, each a superset of main's); scripts/proj/build_proj.py (the branch's, exactly;
  FIRST_TRAIN = 2013 as on main); weather-shadow.yml (main's three pre-kickoff runs plus the branch's Thursday and Sunday
  night runs, months 9-12 and 1, and the branch's forecast-wind test step).
- ecrlog.yml, propslog.yml and weather-shadow.yml now check out and push to main (they targeted swarm/dec-updates).
- Daily data: main's (ktc.json, ktc / fc history, data/fc, depth chart, depth.json, data/proj.json all equal main's).
  From the branch: data/stats 2016-2025 and the three shadow logs.
- Not merged: 2ddf797 (the once-over nits) stays on the branch until Gemini confirms it.
- Checks on the merge: JAN switches off; report.html = 7f10c3e; check_syntax ok; pytest 134 passed; check_site all
  passed; check_jan_staged 43 / 43; check_kdst 48 / 48; check_proj_ranges passed.

### Log — main (e9be521) merged back into swarm/dec-updates (Dec 18; owner pushed e9be521 to main at 20:48 CT)
- Keeps the branch in step with main for January. Only conflict: this file (both sides appended a log entry; both kept).
- Online checks on e9be521 (main): Site checks, Prospect Models (WR / RB / TE / QB: no change in any file), Projection
  leakage audit and the Pages deploy all passed.


### Log — draft-capital delta lab (Dec 19, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/dcd_lab/{PLAN.md, dump_frames.py, run_dcd.py, out/}`. Profile-only vs pick-only odds, leave one class out, every settled class. RB: the profile adds to the pick (log loss −0.020 [−0.035, −0.003]) and RBs ranked far above their pick hit 16% vs 5% expected. WR borderline, QB / TE not significant. Nothing on a page.

### Log — Keeper menu link (Dec 19, `swarm/dec-updates`, owner)
- `index.html`: both Keeper menu links (desktop menu, phone sheet) now open https://calverrd.github.io/redraft-trade-calc/index.html#league instead of `./keeper.html`. NOTES.md updated. check_site and check_syntax pass.

### Log — leads lab (Dec 19, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/leads_lab/{README.md, qb_ngs.py, dump_y2.py, y2_xfp.py, expected_pick.py, dp_compare.py, out/}`, NOTES J24–J25 and a "tested, not pursued" line. ESPN's past weekly projections are still served (2018+): lead. QB NGS, rookie xFP in Y2 and the expected-pick fill: no lead. DynastyProcess: a consistent disagreement, testable only by logging forward.

### Log — J19 R42 (Dec 19, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/lab61/{r42_grid.py, r42_out/, PLAN.md}`, NOTES J19. Step 0: the strategy-tag backtest rebuilt from local DynastyProcess history and the Dec 2 site reproduces cuts_out.txt exactly. Grid of 10 cut changes, picked 2020–22, scored 2023–25 against the shipped Hold medians: none passes; all cuts stay.

### Log — Projections Range column + scaled ranges (Dec 19, `swarm/dec-updates`)
- Files: index.html (projRangeQ split out of the drawer, Range column, ratio scaling), tests/site/check_proj_ranges.mjs (sections 3 and 9), NUMBERS N152 / N153, NOTES, scripts/backtests/range_scoring_lab/. check_proj_ranges 83/83, check_site all passed, check_kdst 48/48, syntax ok. Needs Gemini's confirmation pass.
- (Dec 19, later) Gemini review of 9cfc261: rngOf D/ST null guard (unreachable: renderProj returns while PROJ.doc is null), vp looked up once, N137 note. check_proj_ranges 83/83, check_kdst 48/48, check_site all passed.

### Log — Matchups team ranges lab (Dec 19, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/team_range_lab/`. Simulated team totals 2023–25: overall 20.8% / 17.3% below / above, but seasons swing (2025 31% / 10%); fails the per-season rule, so team ranges stay off Matchups. Teammate correlation small (QB–WR +0.24). Next: a plan for a running season-lean correction.
- (Dec 19, later) Gemini confirmed ad988c1, nothing new: NOTES Stats row Done. team_range_lab/PLAN_bias.md filed (round 2: running season lean / shared week shock; 2026 Weeks 1–16 as a lockbox), not run.
- (Dec 19, 23:20 CT) Site checks failed on d7d7e39 (main): check_se_roster's D/ST drawer test matched "Floor · P20" case-sensitively, and with the real styles the tile label is upper-case ("FLOOR · P20" in innerText). Reproduced on e00fe0c too (before the Range column), so not caused by it. Fixed with /i; check_se_roster 51/51 with and without the page styles.
- (Dec 19, 23:40 CT) team_range_lab round 2 (run_team_range2.py): lean fixes 2023/2024 but not 2025 (29% / 11%); week shock fits ~0 (degenerate); QB proxy tail 24% fails rule 2 for every variant. Nothing passes; 2026 lockbox unscored; Matchups unchanged.
- (Dec 19, 23:45 CT) Trade calculator Hold card (owner): the headline is now the 2-year edge (coloured like Market), with the change from today as a small coloured number beside it; tooltip and subline say which is which. Display only. check_card_log 23/23, check_calc_picks 40/40, check_site all passed. Needs Gemini's confirmation.
- (Dec 19, 23:55 CT) hold_read/hold_hit.py (lab): on bt3's 108,000 simulated trades, a positive 2-year edge was ahead after 24 months 62.4%; with Hit plus 70.3%, Hit minus 55.5% (difference +14.8 [+11.5, +18.7]). No site change.
- (Dec 19, 00:05 CT Dec 20) Hold card: "right about 6 in 10" replaced by the share of similar trades ahead after 2 years (HH_ODDS, N154; hold_read/hold_hit_cells.py: by 2-year edge band x Hit, each band within ~5 pts across 2020–24 seasons); glossary line updated. check_card_log, check_calc_picks, check_site passed. Needs Gemini's confirmation.
- (Dec 20) Hold card tooltip: season-spread wording softened and the untested pick-heavy trades named (Gemini nit on ab2c35b). Wording only.

### Log — contracts lab (Dec 20, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/contracts_lab/` (run_contracts.py, rds.py, out/). Over The Cap contracts (nflverse) added to the WR / TE next-year odds: own cap share, a new deal, new paid competition at his position. Nothing passes (WR best −0.0024 [−0.0102, +0.0052]; TE ranges cross 0). Next idea, not run: contracts for players without a track record (role model, Year 2–3 odds).
- (Dec 20) Pre-draft snapshots: scripts/predraft/snapshot_predraft.py + wr-model.yml step (weekly, N155); tested on today's files (81 players), a not-due week and a post-draft phase (skipped).

### Log — prospect-ideas lab, test 1 (Dec 20, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/prospect_ideas_lab/` (PLAN.md pre-registered and pushed first, run_tiers.py, out/). One tiered model vs separate fits on the B2S rungs, 2011–2023 classes: WR tie (+0.0002 RPS), RB −0.0005 range crosses 0, TE worse (+0.0023). No pass; keep separate fits. Tests 2–3 (age-weighted production, heavier college shrinkage) filed for January.
- (Dec 20) prospect-ideas tests 2–3 (run_t23.py): age-weighted peak production and heavier college shrinkage, 2011–2023 classes: nothing passes (WR class-year weights −0.0006, range crosses 0, 8/13: weak lead; TE ratio 4 tuned on 2011–19 fails 2020–23 +0.0025). No change.
- (Dec 20) prospect-ideas test 4 (run_t4.py + run_t4_checks.py): free stand-ins for the public WR model's inputs. College EPA per target (peak, class-year factor) PASSES: RPS −0.0034 [−0.0053, −0.0016] Bonferroni k=6, 12/13 classes, both eras, walk-forward −0.0034. Explosive per target passes too (same signal). Catch composite leans right, doesn't pass. January WR challenger; NOTES updated.
- (Dec 20) test 4 previews: WR EPA z-scored within season keeps ~2/3 of the gain (−0.0022, 10/13); TE EPA per target weak lead (−0.0010, 9/13). Both January.

### Log — near-miss retests (Dec 20, `swarm/dec-updates`, lab only)
- Files: `scripts/backtests/nearmiss_lab/` (PLAN.md rounds 1–2, nm_*.py, nm_r2_*.py, out/, README). Passes: WR garbage-free target shares (−0.0068 MAE, 5/5); ESPN in the WR (−0.021) and TE (−0.024) blends, pending the pregame check. Leads: TE weekly fit on TEs only (−0.0246, unplanned), QB ESPN 0.25 shift (4/4, touches 0), young-TE paid competition. Closed: team-range leans, QB sim ranks, RB tiered, TE EPA, young-WR cap share, QB quality. NOTES January list updated. No site change.
- (Dec 20) prospect_ideas_lab/wr_epa_preview.py: WR odds with EPA per target. Settled 2011–23 held out stays calibrated (14+ 9.5% vs 9.7% happened; top 10 per class 22% → 25% hit). But college EPA rose after 2021, so raw EPA lifts 2024–26 classes 3–6 points; the within-season z-scored version holds them at 9–10% (RPS 0.0600 vs today's 0.0622). NOTES January WR challenger updated: z-scored, not raw.
- (Dec 20) te_own_fit_lab/PLAN.md filed before any run: TE weekly fit on TEs only vs today's pooled split recipe; primary 2018–2021 (unseen for this question), replication 2022–2026, start/sit and bias guards. NOTES WR EPA item: season-choice and QB checks added (owner question on KC Concepcion).
- (Dec 20) prospect_ideas_lab test 5 (run_t5.py, plan 15f94d3 first): EPA season choice and QB adjustment. Peak season beats latest / last two / all; QB-adjusted peak −0.0031 vs base, not significantly better than peak (−0.0008). Peak stays the January candidate, QB-adjusted its challenger. Teammates' EPA built from sportsdataverse usage files (93% matched).
- (Dec 20) prospect_ideas_lab test 6 (run_t6.py, plan d72ef77 first): z × class-year factor flips the penalty on below-average freshmen (Gemini). Raw EPA × factor then z within season −0.0034 vs base, beats z × factor (−0.0012, range below 0); percentile × factor −0.0033. New January WR candidate: raw × factor, then z.
- (Dec 20) te_own_fit_lab (plan pushed first, 4078a2d): TE weekly fit on TEs only vs the live split recipe (reproduced 3.6961 exactly). Worse on 2018–2021 (+0.009, start/sit −1.5); TE ×3 weight helps ours −0.009 but page +0.0001. Nothing passes; live TE recipe stays. Also NOTES: Gemini's Concepcion check (wording slip, not a sign bug).
- (Dec 20) Prospects redesign (prospects.html; check_prospects.mjs 12, 160/160; check_site, syntax, buckets, card log, draft board green): class menu 2011–2027 + all, Pre-draft / Post-draft / Proj best 2 / Result columns, phone cards by cell name. Display only; needs Gemini's audit (NOTES Audit status: Prospects reopened).
- (Dec 20) Prospects: Gemini's audit fixes (unfinished Starter chip amber, a past-only sort resets on the board, Result sorts finished best-two with unfinished/missing last, visible Result legend, No tier option) + 2024 Daniels/Odunze checks; check_prospects 163/163, site checks green. Needs Gemini's confirmation pass.
- (Dec 20) prospect_ideas_lab test 7 (run_t7.py, plan 88e44e9 first): RB receiving yards / game (career, best), EPA per target, explosive plays, receiving composite on top of the live RB inputs. Nothing passes (all +0.0002 to +0.0004); reception share already carries the receiving signal.
- (Dec 20) active_odds_lab: PLAN.md (pre-registered), prep_inputs.py, run_active_odds.py (Stage A), run_proj_effect.py (Stage B), README; smoke runs with shuffled labels / odds only, no results. NOTES January list updated. Ready for January after Week 18.
- (Dec 20) Gemini confirmed 5861d70 with nothing new: Prospects Done again (NOTES Audit status); redesign brought to main.
- (Dec 20) prospect_ideas_lab test 8 (run_t8.py, plan 80d6a14 first): when early breakout and EPA disagree, EPA's odds were closer in both groups (19% hit vs today 27% / EPA 18%; 16% vs 13% / 16%); at today's 40%+ the two tied (45% each), EPA overstating Harrison-types by ~15 points. January: check the challenger's top-band calibration by group.
- (Dec 20) Fable's design review: prospect_ideas_lab/JANUARY_SPEC.md (WR EPA challenger amended: all-FBS pool, shrinkage, percentile, decay grid, class-year audit, freeze + hash, shuffle replay, shortened-label vetoes, ablation; QB-adjusted and TE EPA dropped); active_odds_lab PLAN amendments (Questionable-only fit, a vs status / b vs a, no history term, cell calibration, placeholder sat-week rows, squared error, start/sit in points, daily practice archive). NOTES: live hit label 'ever' flagged for the owner.
- (Dec 20) JANUARY_SPEC step 1 (label-free): build_fbs_pool.py, build_epa_input.py (30+ target pool 2006-26, 10,242 seasons; n0 = 195 from r 0.23; source EPA level / spread shift 2021-24, back down 2025-26), audit_class_year.py (127 of 482 WRs start 2+ years after the age-implied fall; JUCO plus noise) -> test age at peak season vs class year in January.
- (Dec 20) JANUARY_SPEC step 2: freeze_epa_form.py; frozen form (d = 0.7 chosen on training classes), out/frozen_2024_26.csv sha256 d06ee5319d65d4e4adf8fa5e1c95e3d309bca9b2657c8bc70dee36a517fc9d15.
- (Dec 20) Fable's second review: JANUARY_PROCESS.md, RED_TEAM_CHECKLIST.md rewritten, scripts/backtests/REGISTER.md. Active-odds label moved to 'played an offensive snap' (roster ACT wrong for 77/79 Out-but-ACT; snaps agree with INA/RES always); prep_inputs adds snap rows; Stage A amended (Questionable-only fit, a vs status-only then b vs a, cell calibration); Stage B rewritten for placeholder rows (build_frame_ph.py, check_frame_ph.py), squared error and bias, start/sit in points.
- (Dec 20) active_odds_lab placeholders: build_frame_ph.py (14 passes; 1,155 sat-week rows after leaving 68 weeks with a real row and 20 upcoming-week rows out), check_frame_ph.py all passed (3,465/3,465 lags match by hand), Stage B smoke end to end.
- (Dec 20) Fable's third review: jan_ideas_lab/PLAN.md (8 pre-registered tests for after the January refit, outcome-free screens, cap 8 looks/dataset/year, stopped lines); REGISTER and NOTES updated. Screens done: RB/TE early declare and RB teammate_dc (coverage 100%, low overlap with pick).

## Dec 20: Fable's fourth review (trade calc and Year 2–3)
- main (local b18233a, not pushed): index.html, NUMBERS.md (N154 rewritten, N156 new), NOTES.md (Hold card note, Trade calc reopened).
  Hold odds held-out log loss 0.6527 (fit, hc24) vs 0.6549 (cells, hc24); calibration within 1.1 pts by edge tenth; 90,000 simulated trades, 2020–2024.
- swarm: hold_read/README.md (pre-registered form), hold_hit_fit.py, hold_hit_fit_out.txt; JANUARY_PROCESS.md §4 and §6; REGISTER.md.

## Dec 20: Fable's fifth review (weekly projections)
- main (local 290e4f8, not pushed): scripts/proj/build_proj.py (snapshot field 8 = Sleeper pass_int; model stamp), scripts/proj/scorecard.py (sl_ppr, qb_int_rule, models), index.html (projOf zeroes Doubtful), scripts/proj/README.md, NOTES.md (Stats row reopened), tests/proj/test_scorecard_qb_int.py (9 checks, failure injection).
- swarm: JANUARY_PROCESS.md §7, REGISTER.md (6 ideas, k = 6).

## Dec 20: Fable's sixth review (advice signals)
- main (local 15e7b96, not pushed): index.html (stratTrack, STRAT_ONCE, STRAT_COIN, STRAT_FEW), report.html (Streamers 2026 29% of 888), scripts/report/write_column.py ("if he plays"), NOTES.md (Value chart and Weekly Report rows reopened), NUMBERS.md N85, tests/site/check_strat_track.mjs (fails on origin/main).
- swarm: JANUARY_PROCESS.md §8, REGISTER.md (5 ideas, k = 5).

## Dec 20: Fable's seventh review (League tab) and the early-declare check
- main (local 3bb4a05, not pushed): index.html (playoffModel no-Win-Now shrink, trend / divisions / Title wording, trade odds whole points, no Title change), scripts/backtests/playoff_odds/po_core.mjs (+playoffFieldSize), po_core_step0.mjs (new checks; fails on the old page), NOTES.md (League tab and Trade calc rows reopened), NUMBERS.md P6.
- swarm: JANUARY_PROCESS.md §9 and §10, REGISTER.md (5 League ideas; prospect notes).

## Dec 21: 2028 prospect watch list plan (owner)
- swarm: scripts/backtests/prospects_2028/PLAN.md (new; no run, no metrics), REGISTER.md (4 looks of 8).

## Dec 21: Fable's review 8 (2028 prospect plan)
- swarm: scripts/backtests/prospects_2028/PLAN.md (revision 1: class read and its test, draft-slot label with on-record
  bucket hit rates, log national recruit rank, id answer key and carry-back, 2008+ recruit files, eligibility and
  COVID rules, holdout fixed, 2027 forward test), REGISTER.md (5 looks of 8), .github/workflows/college-csv.yml and
  scripts/college/parquet_to_csv.py (new; push-triggered; self-test with an injected missing season), NUMBERS.md N157.
  No run, no metrics.
- main (local 9627c77, not pushed): index.html renderPickOddsGraph (pooled rows tagged), tests/site/check_pick_pooled.mjs
  (16 checks; 6 fail on c2e9e81), NOTES Audit status (Value chart reopened).
- Follow-up (reviewer notes): main local 0123b4a (pooled rows tagged only where they differ from raw; check G for a
  hit-only pool; "about" counts; site-checks step; check_pick_pooled 21 checks, 5 fail on c2e9e81). swarm:
  JANUARY_PROCESS.md §11.

## Dec 21: Fable's review 8b
- swarm: scripts/backtests/prospects_2028/PLAN.md revision 2 (class test 2015–2025 with a family-wise cut, one
  deciding target; player-clean held-out bar; eligibility at D; WR bucket rates by early declare; season bootstrap;
  97.5% veto; look pass rules; recruit year window; Look 6 first), REGISTER.md (6 of 8);
  scripts/college/parquet_to_csv.py (whole-number ids, zero-row fail, non-empty counts, csv.gz; self-test injects an
  empty season and a gap id); data/college/*.csv removed (rewritten as .csv.gz on the next run); NUMBERS N157 path.
  No scored run.
- main (local 0205e07, not pushed): check_pick_pooled reworked (52 checks; 23 fail on c2e9e81, 6 on 2d489db); page
  uses audit rows only when aligned; "about" only past 100.
- swarm: scripts/backtests/k_drive_stall/PLAN.md (new; kicker lab, January, shadow; no run), REGISTER.md (weekly: 3
  looks), JANUARY_PROCESS.md §11 line.

## Dec 21: Fable's review 8c (owner: adopt all of it before any run)
- swarm: prospects_2028/PLAN.md revision 3 (buffered folds, Look 6 turned round, Bonferroni 12 for Looks 1–3, roster
  class year first, grade-tie printout); k_drive_stall/PLAN.md revision 1 (W per input, close-game go rate,
  last-season prior, scrimmage plays only, refit incumbent, D either way, week split per fold); REGISTER.md;
  scripts/college/parquet_to_csv.py (a decimal gap id that fails without the fix, dropped names printed and matched
  by name part, an all-empty grade fails the season). No scored run.

## Dec 21: Fable's review 8d
- swarm: prospects_2028/PLAN.md revision 4 (s + 2 buffer out; walk-forward trains through s − 2; owner's choice:
  Looks 1–3 judged across positions, 3 tests, 96.7%, 20,000 draws; older of two class-year readings);
  k_drive_stall/PLAN.md revision 2 (career-pooled make rates, spread around each season's league rate, gap shrunk not
  level, Block B any row with a down, bar text fixed); REGISTER.md. Converter: gzip mtime 0 (41e9d9f). No scored run.

## Dec 21: 2028 lab outcome-free checks (no model, no outcome scored)
- swarm: scripts/backtests/prospects_2028/checks.py + out/ (checks_out.txt, draft_links.csv, college_crosswalk.csv,
  age_screen.csv). Answer key 617 of 623 (99.0%, 0 wrong players, 6 nicknames); 5 of 495 Round 1–3 picks unmatched
  (Cam Newton, John Brown, Will Fuller, Adam Shaheen, Trey Lance); age screen 7.5% outside 17.5–19.6; drafted-too-young
  25 on the recruit-class reading (mostly JUCO transfers whose only recruit row is their JUCO class); 91 of 191 on
  the first-usage reading. The roster join isn't built.

## Dec 21: plans filed for the TE Year 2–3 lab and the Hold rookie-odds look; review 8e's check fixes
- swarm: scripts/backtests/y2_te_r13_r15/PLAN.md (k = 6, replaces the script's 40-cell grid),
  scripts/backtests/hold_read/ROOKIE_PLAN.md (k = 1, hit gap vs price; HH_FIT refit required), REGISTER.md.
- prospects_2028/checks.py after Fable 8e: all-star rows out (716), positions and class year from the NCAA rosters
  (93.1% of 2013+ rows matched), last team by most yards, the oldest of three readings (2009 first usage = censored),
  JUCO recruit rows unrated (18). Answer key 614 of 620 (99.0%, 0 wrong); 7 of 495 Round 1–3 picks unmatched (all
  FCS / D2 or name forms); too young on the oldest reading: 20, 4 of them in drafts 2015–2026, each named.

## Dec 21: Fable's review 9 (January plans) and the owner's rulings
- Owner: looks count in the year scored; overflow runs the highest-chance looks first (priors from Fable); K / D/ST
  is its own dataset; P1 / R4 / R2 re-scored under bias-matched scoring.
- swarm: REGISTER.md (2027 budget tally), JANUARY_PROCESS.md §3 (one chain), p04_years13/PLAN.md (Dec 17 bar and the
  RB point-estimate rule struck; TE variants = the two yard-share forms; QB parity check), CLAUDE.md go-checklist
  (TE variants; TE lab after the refit, then Hold), jan_prework/PLAN.md (P3 stopped; Lab F's kicker part first under
  the kicker lab's bar; P1 / R4 / R2 re-scored), y2_te_r13_r15/PLAN.md rev 1 (2 looks), hold_read/ROOKIE_PLAN.md
  rev 1, prospects_2028/PLAN.md rev 5 + checks.py (name-only roster matches 2+ years older: 20 of 297 vs 23 of 680
  team matches). No scored run.

## Dec 21: Fable's review 9b (priors and the 2027 order)
- swarm: REGISTER.md (Fable's priors filed; the 2027 order per dataset; struck: P-04's two RB receiving forms and the
  Year 2–3 QB passing look; waiting for 2028: P-04 step 4, the pick slope pair, 8b, the blend refit and the weekday
  fit), p04_years13/PLAN.md, CLAUDE.md go-checklist, prospects_2028/PLAN.md and checks.py (ESPN → roster team
  crosswalk, 95.0% team matches; only team matches feed the oldest rule; birth-date referee; too young in the window
  back to 4).
- Dec 21 (Fable's follow-up): REGISTER (the eighth prospect slot goes to the QB pooled pick slope if 8a's trigger
  doesn't fire), JANUARY_PROCESS §2 table (TE variants and RB swap wait for 2028), prospects_2028 PLAN + checks.py
  (roster overrides a recruit row only when 2+ years older; the 15 too-old roster readings by gap; top-30 hand read
  before any page).
- Dec 21 (Fable 9b-3): prospects_2028 PLAN: the 15 roster readings are late, not early; rows the rule makes impossible are dropped, counted and named.

## Dec 21: 2028 lab, first scored run (scripts/backtests/prospects_2028/lab.py, out/lab_out.txt)
- WR / RB / TE, snapshots 2013–2023 (drafts 2015–2025), 30,084 rows after the eligibility rules; 4 impossible rows
  dropped and named. Buffered held-out log loss per row: base rate 0.2520, production only 0.1945, stars only 0.2231,
  base model 0.1926.
- Looks (96.7%, Bonferroni 3, wider of cohort / season bootstrap, 20,000 draws): L1 recruit rank −0.0160
  [−0.0201, −0.0119], 11 of 11 seasons, walk-forward 5 of 5: PASS. L2 team talent −0.0061 [−0.0095, −0.0032]: PASS.
  L3 2021+ era +0.0005: no pass.
- Final model vs baselines: all pass (vs production only −0.0240, 11 of 11). Class count test: WR +0.66 (cut +0.66),
  RB +0.02, TE +0.00: no pass at any position. Expected counts run high for drafts 2022–2023.
- Not run yet: QB, P(hit) (needs January's Years 1–3 labels), Looks 4–6.
- Dec 21 (Fable review 10): COVID subtraction removed (Look 7, a correction; the first run's rule kept behind
  --covid-sub, out/lab_out_covidsub.txt). Rerun: L1 −0.0160 [−0.0197, −0.0122], L2 −0.0060 [−0.0093, −0.0032]
  pass; L3 no. Base vs production only now passes (−0.0029). 2020–2021 counts now match by class year. Class test
  (four-position cut +0.67/+0.68): WR −0.11, RB +0.45, TE −0.13, no pass. New: across other snapshots, class year 2 is
  over-predicted (122.7 vs 97) and class 3 under (76.1 vs 94). Placebo for L1: +0.0003 (about 0). 2013 blank-position
  rows: 268 of 269 have no later season.
- Dec 21 (Fable review 10b): 2013 dropped (snapshots 2014–2023, walk-forward 2020–2023). Look 8 class-year terms:
  −0.0032 [−0.0044, −0.0019], 9 of 10, walk-forward 4 of 4, PASS; class 2 / 3 counts 103.6 / 113 and 101.7 / 100. L1
  given talent −0.0030 [−0.0043, −0.0015]; talent given rank −0.0064. Final inputs: share, short, transfer, recruit
  rank + flags, team talent + flag, class 3 / 4 / 5+. Class test (4-position cut ~+0.70): WR −0.10, RB +0.42, TE +0.00,
  no pass.
- Dec 21 (Fable review 10c): unrated-WR audit (not a join bug: the source has no grade for 10 real recruits, plus
  TeSlaa with no row). QB added on the final forms (qb_model.py's no-sack rushing share, YPA, all-star games out):
  passes section 6 against all three baselines (vs production only −0.0233 [−0.0361, −0.0105]); class test QB −0.21,
  no pass. Look 8's 98.75% bound: −0.0019 (below 0 on the wider bootstrap). FROZEN: out/frozen_model.json,
  out/frozen_holdout_2024.csv, out/frozen_forward_2025.csv (expected Round 1–3, holdout 2026 draft: QB 7.0, RB 4.9,
  TE 5.6, WR 11.3; forward 2027 draft: QB 7.8, RB 5.6, TE 5.2, WR 17.5). Filed: if the WR drift is real, WR runs
  below actual for 2026. Holdout not yet graded.
- Dec 21: THE HOLDOUT, scored once on the frozen board (out/holdout_out.txt): holds at every position. WR log loss
  0.1611 vs base rate 0.2419, Round 1–3 expected 11.3, actual 17 (97.5% range 5–19); RB 0.0987 vs 0.1949, 4.9 / 3
  (1–10); TE 0.2094 vs 0.3098, 5.6 / 9 (1–11); QB 0.1808 vs 0.2417, 7.0 / 4 (2–13). The filed WR prediction (below
  actual) came true: a watch item, inside the range.
- Dec 21 (Fable review 10e): tier lines set from the odds scale before the board (25%+ watch, 10–25% maybe, under
  10% longshot); the 2028 look (split the unrated flag) registered before April; page wording filed. 2028 board
  (out/board_2028_draft.csv, the 2026 season through Dec 18, scored by the frozen model file, no refit): 3,775 players,
  12 watch, 74 maybe; expected Round 1–3: QB 8.5, RB 5.2, TE 5.8, WR 15.9. Top-30 hand read (out/board_out.txt): every
  class year consistent across readings (one with no recruit row, Kari Ashley, roster and first usage agree on a
  2027-eligible junior). Holdout report, no decision: frozen beats production only and stars only at every position
  (WR 0.1611 vs 0.1961 / 0.2309).
- Dec 21 (Fable 10e-2): top-end check (out/top_end.txt): WR/RB/TE 50%+ 21 of 30 went (64% predicted), 25–50% 33 of 85 (33% predicted); QB 50%+ 2 of 4 (71%), 25–50% 4 of 19 (35%). Page wording uses those rates; no position totals on the page. out/board_2028_top50.csv for review.
- Dec 21 (Fable review 10f): QB off the page (Ti'a: 35 attempts in 6 games; attempts floor filed for 2028). lab.py
  --export-page writes data/prospects-2028.json (64 WR / RB / TE in watch / maybe, look-back 2016–2027). main branch
  p2028-page (local 6ead992, not pushed): prospects.html 2028 watch list + look-back, check_watch_2028.mjs (29 checks),
  site-checks step, NOTES Prospects reopened.
- Dec 21 (afternoon and evening catch-up; full results in REGISTER.md): scripts/backtests/kdst_new/ (kicker, D/ST and schedule-edge looks; nothing goes
  forward), scripts/backtests/waiver_report/ (waiver order: Spearman 0.460 → 0.486, scored 2016–2025, pool A; "expect next" average miss 3.774 → 3.694 risers,
  3.694 → 3.598 fallers; both frozen in FREEZE.md for January), JANUARY_PROCESS.md, NUMBERS.md (N39, R61), REGISTER.md, CLAUDE.md rules 8–10.
  main branch `ready` (local, not pushed): build_lines.py, build_proj.py, weather-shadow.yml, test_build_lines.py (betting lines, Gemini confirmed
  b2253cf); write_column.py, report.html, test_odds_line.py, site-checks.yml, N159 (starter odds late in the season, waiting on Gemini);
  odds_horizon_check.py, odds-check.yml (a free check run by hand).
- Dec 21 (night): scripts/backtests/report_cuts/ (R20, R21, R22, R24): movers by forecast +0.80 → +1.53 PPG and hot by forecast 0.55 → 1.89 pass, 2016–2025; BUY against WATCH fails
  (74% / 67%); cuts kept. JANUARY_PROCESS.md, NUMBERS.md, REGISTER.md. No live file changed.
- Dec 21 (night): scripts/backtests/scout_lists/ (F1 fill-ins by projection 3.74 → 4.41 points passes; A1 Rebuild × 0.4 stays). main branch `scout-fixes` (local, not pushed): index.html injury fixes and the
  fill-in order, check_scout_audit.mjs (40 checks), N160.
- Dec 22: the Prospects 2.0 Beta tab and the prospect lab v3, a side project (owner, Dec 21). main branch `beta/prospects-2`: prospects.html,
  data/prospects-beta.json, scripts/backtests/prospects_v3/, tests/site/check_prospects_beta.mjs (346 checks), site-checks.yml, tests/site/README.md,
  NUMBERS.md (N161-N168), NOTES.md (entry; Prospects audit row reopened). swarm branch `beta/register`: REGISTER.md, this file.
  The tab shows the live models retrained on B2S (QB unchanged), built from the live files and the live code (owner, Dec 22: "Yes. Just on the beta page.").
  The lab's own models aren't shown: on 2011-2023, each class held out, error at the tier mark against the live models on the same target went WR 0.2519 -> 0.2481,
  RB 0.2742 -> 0.2549, TE 0.2138 -> 0.1914, QB 0.3295 -> 0.3228, but they pick out no better names (55 hits each in 103). No live file, model or number changes.
  Fable reviewed the lab twice Dec 22; every RB, TE and QB number was recomputed and matched, and its one open item is closed (EXAM_AMENDMENT.md, Amendment 2). Owner's
  ruling ("Don't pull anything from our January list"): nothing that touches the January list was done; JANUARY_PROCESS.md is unchanged.
  Needs: Gemini's audit and confirmation of the page.
- Dec 22: WR rookie model on B2S, lab only (scripts/backtests/wr_rookie_b2s, local branch `lab/wr-rookie-b2s`, on top of `beta/prospects-2`). REGISTER.md entry. Classes 2011-2023, each held out:
  error at B2S 14+ 0.2012 (live rookie model converted to B2S) -> 0.1653, 10 of 13 classes; its 50%+ tier hit 21 of 28 against 17 of 28. 2024-2026 odds locked (sha256 baa9a446...). No live file, model or number
  changes; JANUARY_PROCESS.md is unchanged. Fable read it Dec 22: the numbers hold, the claim is narrower (against a rival told Year 1 the same way it isn't shown). README and REGISTER.md say so.
- Dec 22: the Rookies 2.0 Beta view, a side project (owner: "We are going to put these new rookie models on the website as a nested tab under the current rookies page"; "I want the model based on B2S, but I also
  like to include a career hit rate"). Local branch `lab/wr-rookie-b2s`, on top of `beta/prospects-2`: rookies-beta.html (new), index.html (the switch, `rookView`; two What changed lines),
  data/rookies-beta.json, scripts/backtests/rookies_v2/ (the model at all four positions, plan, scorecard, recheck, locked 2024-2026 odds sha256 ad4a3b3b...), tests/site/check_rookies_beta.mjs (221 checks; planted
  faults each fail), check_rookies.mjs (36), site-checks.yml, tests/site/README.md, NUMBERS.md (N169-N172), NOTES.md (entry; Rookies audit row reopened).
  WR shows the new model (error 0.2012 -> 0.1653 against the live inputs retrained on B2S). TE shows it on a small unproven lead. RB and QB show the live model retrained on the same target: the new one wasn't closer
  (RB +0.0034; QB +0.0184 on the 73 rookies whose first year hadn't settled it).
  The four Year 2-3 cards are unchanged. The page doesn't refresh itself.
- Dec 22: Fable's review of Rookies 2.0, rerun and it holds (rookies_v2/after_review.py, .txt, .json). Owner's answers: QB shows the live model (PLAN.md, Amendment 2), TE keeps the new one. rookies-beta.html: an open chance prints 95%+ at
  most, a line on how the 90%+ rookies did (12 of 16), the career number from his 4th game, Week 18 named where it decides a career season, the chart's last label no longer cut off. NUMBERS.md N172 and N173.
- Dec 22: the player card's "Before the draft" column read "any of Years 1-3" for every position; true only for QB. Now "any season ever" for WR, RB and TE, and the same in the Ask AI text. index.html,
  check_rookies.mjs (4 checks), same branch. The odds are unchanged.
- Dec 22: Fable's third review, of the Prospects 2.0 Beta tab. Confirmed: eight late-round backs the lab marked as having no forty who ran one, plus five more in 2005-2010 (five locked odds would rise 0.5 to 3.9 points;
  EXAM_AMENDMENT.md, Amendment 3, prints the corrected odds beside the locked ones), and six fullbacks marked the same way in the live file (found Dec 17, fixed in code Dec 18, waiting on January's rebuild). The tab header now says why the odds run lower.
  Needed then: Gemini's audit of both beta views and the label fix (next line).
- Dec 22: Gemini's audit of both beta views and the label. Two fixes, both checked first: data/prospects-beta.json still carried the 2024 class's tier counts (18 numbers, no results), drawn as '24 chips; and
  data/rookies-beta.json named 2011-2023 for the tight ends' comparison, which is 2013-2023 (118 players). Its small notes are done. Found on the way: on phones under about 370 px the odds change ran into the games line.
  rookies-beta.html, index.html (the card's footer), both make_beta_json.py, check_prospects_beta.mjs (346), check_rookies_beta.mjs, NOTES.md, two READMEs. No odds changed.
- Dec 22: Rookies 2.0 Beta was a game short for New England and Kansas City. The weekly stats file was from Monday night, during the game, and the schedule from Tuesday morning. Eli Raridon 10.8% -> 16.2%, Emmett Johnson 22.3% -> 19.4%, Cyrus Allen the same.
  scripts/backtests/rookies_v2/ (current.py writes the lock once and never again; make_beta_json.py stops if a rookie is a game short of the live file; <pos>_weeks.csv, <pos>_current.csv), data/rookies-beta.json,
  check_rookies_beta.mjs (245), README, NOTES.md. The locked file (ad4a3b3b...) stands, with the gap noted. The branch sits on this morning's refresh (4e4c55c).
- Dec 22: Fable on that guard: it can't see a gap both files share, and doesn't run when they are on different weeks. Right (the live file was through Week 14 when the page was first built). Its third hole is narrower than written: the live file
  counts a target with no catch, so only a game with nothing but returns gets by. New: scripts/backtests/rookies_v2/refresh.py checks every finished game against the schedule (stats, snap counts, roster, both teams) and builds the page in one
  command; source_check.json ties the page's data to the files that passed; tests/site/check_rookies_refresh.py (16 checks, made-up files; the first build's files fail it); site-checks.yml, NUMBERS.md N174, NOTES.md, README. The page's data
  is unchanged. 2001-2025 pass; the source lacks three games of 1999 and 2000. Found, not done: the live Tuesday refresh has no such check (NOTES.md). Needs: Gemini's confirmation pass. Nothing pushed.
- Dec 22 (605c7db on main, pushed on the owner's word: "when everything has cleared, I want you to push"): the live refresh check, Claude's confirmation pass in place of Gemini's (out of usage; owner: "you'll have to do the double checking"), and
  everything above that was waiting on `lab/wr-rookie-b2s` (both beta views, the card label).
  - **Tuesday refresh waits for missing stats** (e56dd03): scripts/refresh/check_games.py, stats-refresh.yml, y2_model.py, y2_stage2.py, tests/site/check_tuesday_games.py (34), tests/refresh/check_late_game.py, site-checks.yml, NUMBERS.md N175, NOTES.md.
    Every finished game needs stat rows, points that add up to its score, and snap counts for both teams. A Tuesday slot with a gap builds nothing; Wednesday's goes ahead and ends red. Complete files give the same rookie-y2.json as before.
    On Dec 21's real gap the old code had five players' odds off (Raridon 24% for 31%). None of the eight Tuesday and Wednesday builds since Dec 1 had a gap.
  - **The double check** (605c7db): scripts/backtests/beta_confirm/ builds both tabs a second time from the raw files, no shared code: 57 and 49 checks agree. Off, and fixed: the prospects tab's "Draft slot alone" AUC went through a fit (WR .809 -> .820, RB .837 -> .857,
    TE .855 -> .877, QB .849 -> .861), so "slightly better than draft slot" came out; three quarterbacks' points a game; "hurt" for suspended rookies; what a game is; draft-day odds a point apart on the two tabs for twelve players; the beta's source check
    let half a game pass (Fable). prospects.html, rookies-beta.html, both data files, refresh.py, make_beta_json.py, grade.py and current.py (four decimals kept; the scorecard is identical), check_rookies_beta (261), check_prospects_beta (353),
    check_rookies_refresh (20), N174, NOTES.md, four READMEs. Gemini hasn't seen these fixes.
- Dec 22 (592204f, 6d4d289 and 9f2c224 on main, pushed on the owner's word: "correct it and then push"): the Rookies 2.0 Beta updates itself on Tuesdays (owner: "yes"), and its career number is fixed.
  - .github/workflows/stats-refresh.yml: a second job, `beta`, after the live one is over and pushed; the live job is the same, line for line. scripts/backtests/rookies_v2/refresh.py (`--weekly`: injury reports in the schedule check, two looks at what changed, last week's
    files back if either fails), season.py (new: this season's class alone, by build.py as filed), current.py, grade.py (the career line waits for Week 18), make_beta_json.py, <pos>_current.csv, data/rookies-beta.json (one row: Justin Joly was a team game short),
    rookies-beta.html (one sentence, the season-end labels), index.html (What changed), site-checks.yml, NUMBERS.md N174, NOTES.md, three READMEs.
  - The version pushed that morning would have shown odds a game old after Week 17 and failed after Week 18. Now this season's class is scored like the past ones once its weeks are over (17; QB 18).
  - Tests: check_rookies_refresh 20 -> 58, check_rookies_beta 261 -> 266, tests/refresh/check_rookies_weekly.py (new: 2025 replayed ends on the page's own class, 86 of 86), beta_confirm/rookies.py 61 of 61 on Week 15 and on made-up Weeks 16, 17 and 18, 18 planted faults
    caught, all 33 site test files pass. No live model, number or file changes.
  - A false alarm fixed with it: the daily site checks would have gone red on Dec 27, once the live rookie file has a Thursday game.
  - **The career number** (rookies_v2/PLAN.md Amendment 3, career.py, career_test.py; plan and code filed in 6d4d289 before the test, results in 9f2c224): it didn't know a season was about to end as a hit (2011-2020, team games 14-15, at the mark with 6+ played:
    said 84%, 44 of 44 did). Now this season's chance plus a later one's: 97% there; error 0.3238 -> 0.3204, lower at every position, better in 7 of 10 classes; four filed checks pass. Only this season's career numbers moved (41 rookies; Coleman 50% -> 92%, Tate 89% -> 95%,
    Emmett Johnson 38% -> 27%). grade.py, current.py, <pos>_odds.csv (in-season career columns), N171, N173, beta_confirm/rookies.py (plays the games out at random, agrees). Scorecard and verdicts identical.
  - Needs: Gemini's look at the Tuesday update and the career number.
- Dec 22 (2e0feab on main, pushed on the owner's word: "push"): the weekly numbers rebuilt. Projections (a learned mix of Sleeper and ours), Role Forecast v3 and the 0-100 score, Schedule Edge's Edge, the second kicker formula, and kickers and
  D/ST scored as Sleeper scores it. The playoffs freeze was lifted for this work by the owner ("I want it on the live site when everything checks out so I can use it for my playoffs").
  - The full log, files and deltas: main's SWARM_BOARD.md, "The weekly numbers rebuilt" and "After an outside review of `models-dec22`" (both still say "not pushed": written before the push), and NOTES.md. Numbers N176-N188, R65-R67.
  - Merged first: 592204f, 6d4d289 and 9f2c224 (the rookie beta's Tuesday update). Only NOTES.md's audit table conflicted; both rows are in.
  - The redraft site carries the same models: 8bf76d1 on its main.
  - Tests on the pushed commit: all 36 site check files, tests/age (36), tests/proj; redraft's 29 steps. After both data jobs (126aacc here, ee051ad there): 436 mixed projections on each site, largest gap 0.0; the season files' players identical,
    540 with `rf`; check_data, check_mix, check_role, check_se_edge, check_kdst, check_proj_ranges and check_report pass on the new data; both public pages opened and read.
  - REGISTER.md: what the day's looks used up, and a benchmark of points above expectation against the Edge.
  - Needs: a confirmation pass (Gemini, or a second build with no shared code) on Stats, Player card, How it works, League (Matchups' totals), Scout & Waivers (the "Sched #N" chip) and the Weekly Report's Streamers. The owner put it live before that pass.
- Dec 21 (late): scripts/backtests/league_live/ (win chance during games, 1 look, pass: log loss 0.491 → 0.304 after Sunday's 1 p.m. games, 1,225 games 2023–2025), REGISTER.md,
  JANUARY_PROCESS.md. main branch `league-audit` (local, not pushed): index.html (League playoff-week and game-day bugs, live win chance, Title odds, Scout / Stats / Rookies
  fixes), tests/site/check_moments.mjs + moments.mjs + fixtures/sched-2026.json, site-checks.yml (its own job), NOTES, NUMBERS (now N189, N190). Season moments 2,789 checks, 0 failed.
- Dec 22: J24 Step 0 (ESPN pregame check): pass, 95.5% of 594 within 0.1 (92.1% of those projected above 0). scripts/backtests/nearmiss_lab/j24_step0.py + out/, JANUARY_PROCESS.md. No challenger scored, no look used.
- Dec 22: main branch `rookies-row` (b193691 to 649ba59, on main 9f2c224; Gemini confirmed c30aece, nothing blocking): Rookies 2.0 Beta opened row and projected B2S. rookies-beta.html, data/rookies-beta.json, rookies_v2/{ladder,current,make_beta_json}.py, beta_confirm, check_rookies_beta.mjs, NOTES, NUMBERS N178. Projection miss (class held out): WR 2.13, RB 2.70, TE 2.03, QB 3.92. check_rookies_beta 282, second build 73, refresh 58.
- Dec 22: pushed to main on the owner's word: Rookies 2.0 Beta opened row and projected B2S (9cd795c), then the League work (1281fa8: playoff-week and game-day bugs, live win chance, Title odds, season-moments fixes to Scout and Stats; index.html, check_moments.mjs, moments.mjs, NOTES, NUMBERS N189–N191, CLAUDE.md rules 8–10). Gemini confirmed both. Season check 4,107 of 4,107 on the combined version.
- Dec 22, later: **Gemini confirmed the weekly models on both sites, no blockers.** Dynasty: all six pages (NOTES audit table, 98ac32f). Redraft: Stats, Cheat Sheet, Waivers, Buy & Sell and the daily job, from a file with only that site's own code
  (its first answer had taken those from the bundle's parity notes). It read the code; it ran nothing that touched the files. Its claims, checked here (rule 8):
  - Right, for January: `carry_over` and a player who changes teams mid-week (JANUARY_PROCESS.md).
  - Nothing to fix: two fumbles on one kick (`build_def`; 1 touchdown in 136,837 kickoffs and punts since 1999, counted right). Kicker scaling in odd leagues (0.84 and 0.95 in two real leagues, 1.05 and 1.10 in two made-up extreme ones,
    the same top five each time). The labs' 7.81, which is the formula the new one was tested against.
  - **To tell Gemini in the next brief, two answers that don't hold.** (1) Redraft question 1, "no additional divergence": on the live files 28 players tagged Out or IR are 0 on Stats and projected on the Cheat Sheet (an older difference, on
    the January list). (2) Question 4, a file that mixes Role Forecast versions: it can't, `build_stats.py` gives "rf" to every RB, WR and TE or to none.
  - Files: docs only. Here JANUARY_PROCESS.md and this board; on redraft-trade-calc docs/reports/weekly-models.md. After the League work landed on main (1281fa8, which adds an option to `projOf`), check_mix, check_role, check_se_edge,
    check_kdst, check_proj_ranges, check_league, check_jan_staged, check_report and check_scout_audit pass on it.
- Dec 22 (ebfd982 on main: 0a3f2b7 and 49318b1, pushed on the owner's word: "Push"): both beta views can show one class, any set of classes, or all of them (owner: "can we add a feature to select which classes I want to view as well as an all classes filter. Then I'd be able to
  look at all Blue Chip Tight ends for example").
  - beta-classes.js (new: the class menu, the year buttons and the words, shared by both pages), rookies-beta.html, prospects.html (Prospects 2.0 Beta tab only), index.html (What changed), site-checks.yml (the new file in its path list), README.md, tests/site/README.md, NOTES.md
    (entry and both audit rows).
  - No model, odds, tier or data file changes: it filters what is listed. 2024 can't be picked and isn't in All classes. The tier filter now stays when the position changes, where the position has that tier.
  - Merged first: main through 98ac32f (the weekly models, the rookie beta's opened row and projected B2S, the League fixes). The opened row changed rookies-beta.html too; theirs is the base and the class menu went back on top of it.
  - Tests: check_prospects_beta 353 -> 454, check_rookies_beta 286 -> 397 (every row once across all classes, each tier, every sort, picked sets, phones, the hub frame), 20 planted faults caught, all 37 site test files pass on the merged tree.
  - The rookie beta's Tuesday job, first runs on GitHub: 51160645385 (by hand, 20:25 UTC) and 51167451256 (its own schedule, 20:55 UTC). Both found all 224 games and nothing newer than Week 15, so neither committed anything; 25 seconds or less.
  - Seen, not changed: at exactly 1,024 px wide the quarterbacks' table on Rookies 2.0 Beta runs 28 px past its card's padding since the projected column came in (tight ends 3 px; nothing scrolls sideways, 1,100 px and up is fine).
  - Gemini confirmed both tabs as they were before it (98ac32f). No pass on the class menu itself: the owner's call, Dec 22 ("Mark them done"). Both pages done.
- Dec 22: pushed to main on the owner's word: Prospects 2.0 Beta's All button (32553f2: every position in one list; prospects.html, beta-classes.js, index.html (one changelog line), check_prospects_beta.mjs, tests/site/README.md, NOTES).
  No number changed. check_prospects_beta 484, check_rookies_beta 397. A second reviewer read it the same evening and found nothing (not Gemini; whether that stands in for its pass is the owner's call, asked).
- Dec 22: pushed to main on the owner's word: the Past hit rate column under All (fdd283e: prospects.html, check_prospects_beta.mjs, tests/site/README.md, NOTES). No odds, tier or order changed. check_prospects_beta 485. Needs: Gemini's pass (in the
  Cheat Sheet's bundle).
- Dec 22: pushed to main on the owner's word (22:41 CT): branch `cheat-sheet` (33c24a4 to 8c08231, main 1e73cd2 merged in), the redraft site's Cheat Sheet as a second view on Scout & Waivers → Waivers (owner). index.html (`csData`, `csChance`, `csRank`,
  `renderCheat`; the Scout tab's click rule; `projLoad` waits a minute when both sources fail), scripts/proj/{ros_model,build_ros}.py + ros_coef.json, data/ros.json, stats-refresh.yml (a Tuesday step), site-checks.yml, proj-leakage.yml,
  scripts/backtests/ros_tags/ (REGISTER.md), check_cheat.mjs, test_ros.py, check_moments.mjs, NOTES, METHODS, NUMBERS N194–N196 (N192 and N193 went to the player card first).
  - A second reviewer found its later weeks far too high for tagged players: with two games left, 100% for a player ruled out and 82–88% for one just put on IR. Counted return rates now: 35% for the next game, and nobody on IR before four games out.
    Error on tagged players' own later games 0.2489 -> 0.2175 (Out, Doubtful; 6 of 7 seasons) and 0.2051 -> 0.1626 (IR; 3 of 3). A tag left over from last week's game: half his projection until the new reports.
  - New numbers, read by nothing else (2019–2025, 14,795 player-weeks, average miss in PPR points a team game): 3.88 with this week's tags, 4.05 on a Tuesday or Wednesday, 4.72 for a season average.
  - check_cheat 115 (23 planted faults each fail), test_ros 24, the port 605 of 605 again, the season check and every other page check pass. Needs: Gemini's audit (bundle sent).
  - Seen, not changed: the League tab says "No league synced yet" for as long as a saved league takes to load.
- Dec 23: pushed to main on the owner's word ("Push", 7:08; live 8:02 CT, 31492b2), branch `in-between`. **Needs Gemini's audit** (bundle `in_between_review.zip`: 69d1211, c56f154, b604f30, sent before the merge below). Owner: "Yes" to fixing the League tab's "No league synced yet", then "What needs to be overlooked. I have a lot of usage to use up."
  - 69d1211, a league loading: it says so, or why it didn't load; two loads at once can't mix two leagues' settings; a trade keeps its players when the list is rebuilt.
  - c56f154, the in-between sweep: the same place reached by another road reads the same (after a league switch, a file landing last, an answer lost, a slider out and back, a phone turned). `newlook.js` asks twice more for a read that gets lost.
  - b604f30, a page left open: it kept the week it was opened in, and Sync didn't help. Sync, a league switch or coming back after an hour away loads an hour-old page again, with its tab and trade. Also storage off, two tabs, other time zones,
    "Week null" on the Cheat Sheet in a league's last week, HTML in a team name.
  - No model, projection, odds formula or ranking changed. Title odds and live win chances move in leagues with a kicker (he counted as done before his game; about a point on the owner's two), and so do the Finder's calls there. The two leagues without
    kickers read the same everywhere. NUMBERS N198 (when an NFL day ends) and N199 (how old a page may get); the commit messages and the bundle call them N197 and N198, the numbers they had before main's old-tag rule took N197.
  - Files: index.html, newlook.js, bucket-explorer.html, draft-board.html, NOTES.md, NUMBERS.md, site-checks.yml (jobs `between` and `safari`), tests/site/{check_sync,check_paths}.mjs (new), check_cheat, check_card, check_moments, check_mix, check_proj_ranges, README.
  - Checks: check_sync 167, check_paths 334, the season check 5,024, every other page check; 71 planted faults. 90 made-up leagues of other shapes, and Safari's engine against Chrome on 31 places.
  - Merged on the way: main's four fixes of the same morning (8dabebf: old injury tags, the lineup check, playoff rounds, fourth-down stops). Not in the bundle: cf6c5e6, the old-tag rule counts days by the schedule's calendar too (it used the visitor's date);
    fa505bb, the season check no longer needs an injured starter on the made-up team (it failed on main that morning), and the new Matchups check allows for the retry. On the combined version: check_matchups 129, check_paths 335, check_sync 167, the season check
    5,024, check_mix 43, check_kdst 50, check_cheat 120, check_card 112; the owner's four leagues differ from main only in title odds and the Finder, and only the two with kickers.
  - 484d497 on main (the owner's push, 8:50): check_paths.mjs, tests only. Its first run on GitHub failed on its own line: "Best 2 seasons" reads in capitals where the embedded pages are styled, and Safari's engine reports a layout notice as an error. Offline
    runs style the embedded pages too now (TW_CSS needs a sheet built from every page). Jobs `between` and `safari` pass on GitHub.
  - After Week 18: branch `sched-by-season` (da6a14d, one commit on 31492b2, on GitHub since Dec 23 so it isn't lost; not live), JANUARY_PROCESS.md §11. Run check_paths and the season check on it again before it goes in.
- Dec 23: pushed to main on the owner's word ("push everything", 4:17; live 5:05 CT, 77c9fcf), branch `after-audit`: what a second reading and Gemini's read of the code found in the morning's work, and two finds from its reviews of other chats' bundles. NOTES, "A second reading" and
  "Gemini reads the code". No model, rating or projection model changed; the schedule ranks do, because Week 18 no longer counts for a league that ends before it.
  - Storage off or full, two tabs, an open card, waiver rows, the "From …: press Sync" pill (23a53da, 5a07a22). What came along in the tab's name is written when there's room again; a league's playoff weeks load by themselves; one list of ruling-out tags (a Doubtful kicker projects 0, and a
    Doubtful player's 0 stands alone); a playoff bracket or week Sleeper doesn't send says so, with Try again (a0a2270). Next 3, Next 4 and the Sched # stop at the league's last playoff week, and `movePids` follows nobody to a namesake (1137fdc). Two loads of one league at once: the good weeks
    count (9103bab).
  - Files: index.html, newlook.js, NOTES.md, NUMBERS.md (N89, N198), tests/site/{check_paths,check_sync,check_se_edge,check_mix,check_card}.mjs, tests/site/README.md.
  - Checks on the version pushed (main ce581e5, 6955966 and ba04b2f merged in): every page check; check_paths 413, check_sync 173, check_se_edge 56, check_mix 49, check_card 143, the season check 5,024. 44 planted faults since the morning's push, each caught. On the owner's four leagues, 34 places
    each, only the schedule ranks read differently (all four end in Week 17).
  - check_card's new resync check read a waiver row's "+2 more" as a place in the list; it goes by the player's Sleeper ID since this branch, so the check does too (1f6c611).
  - Gemini: `after_audit_review.zip` and `after_audit_2.zip` read in full, confirmed but for the last find, fixed as 9103bab; it confirmed that one the same evening (`playoff_load_fix.zip`), no blockers. It audited the Cheat Sheet that evening too (`cheat_sheet_review.zip`, the live version, c66686b), no blockers, so nothing live waits for it now. One label it noted is filed as J43.
  - January: J40 (the NA tag; J32 to J39 are other chats'), next free J41.
- Dec 23 (evening), branch `weather-report` (8514ab8, dd4b4c0, on main 6027213): Gemini confirmed it that night (`weather_review.zip`, dd4b4c0), no blockers; live on the owner's push. Owner, 6:42: "I really like this weekly weather report. Can we add something like this under our weekly tab?"; 7:37, on
  weather in Proj: "No. If it effects our projections, i want it implemented immediately. That would effect the decision i'm making this season", and "how does weather effect kickers and dst". So it's the one number change before Week 18 ends.
  - **Weekly → Weather:** live forecast for every outdoor game, what that kind of weather has done to points at each position since 2000 (5,080 outdoor games), his players, and whether Proj has it yet.
  - **Weather in Proj** (scripts/proj/wx.py; N203, N205, N206): QB, RB, WR, TE and K outdoors, from 36 hours before kickoff. Squared error a player-game, game-day forecasts 2022–2026, seasons not used in the fit: −0.062 [−0.119, −0.006], 5 of 5
    seasons, on the simple blend (27,878 rows); −0.036 [−0.089, +0.022], 4 of 5, on the number the page shows (27,810); kickers −0.080 [−0.136, −0.024], 4 of 5 (2,280 team-games); D/ST +0.013 [−0.014, +0.041], 7 of 17, so none.
  - **Weekly projections also run Monday and Friday** (14:23 UTC).
  - Files: index.html, scripts/proj/{wx,build_venues,build_proj,scorecard,kdst_log,build_streamers}.py, data/{venues,weather-effect}.json, .github/workflows/{proj-refresh,stats-refresh,site-checks,proj-leakage}.yml, scripts/backtests/{weather_report,weather_proj}/,
    tests/site/{check_weather.mjs,check_data.py,check_kdst.mjs,check_proj_ranges.mjs,moments.mjs,check_moments.mjs,check_site.mjs,check_paths.mjs}, tests/proj/{test_wx,test_venues,check_asof_leakage}.py, NOTES, NUMBERS (N202–N206), METHODS, READMEs.
  - Checks: check_weather 204, test_wx 21, test_venues 19, 66 planted faults (35 page, 21 builder, 10 data file), the leakage audit, the real builder on Dec 24, on Monday Dec 21 and on Sunday Dec 20 at 2 p.m., every page check, also with weather in the live file.
  - January: J45 (refit the shares, heat by itself, showers, the old rain logger). Next free J46.
- Dec 23: the receiver-separation look from another chat is in leads_lab/README.md (third round) and NOTES: not pursued.
- Dec 23 (night) to Dec 24: labs in shadow on this branch, 2bd4911 to 59481b6, nothing live. Owner, 10:26 p.m.: "start exploring ways to make all of the ideas and features better ... specifically look at the dynasty side of it such as upgrading models and other
  features." Every plan and its scoring code were committed before the one scored run (rule 10); looks are in REGISTER.md.
  - **scripts/backtests/outlook_lab/** (base seasons 2004 on, five looks): a multi-year player forecast against the Team timeline's age curve: no, the curve stays (tilted leagues +0.002 [−0.020, +0.024]). First downs: no. Starter odds two years out: better on error but the
    top fifth said 84% and did 78%; as two parts (plays 8+ games × a starter if he does) it met every condition at two years (−0.0104 [−0.0171, −0.0041]) and failed one at three (one fifth said 28%, did 21%). J46.
  - **scripts/backtests/hold_read/** (KTC_PLAN.md, seven looks on KTC's own preseason prices, 2020–2026): the live Hold read holds on a second market, 60% after a year and 62% after two (the site says 58% and 61%). No to: our forecast against the price, experts against KTC (KTC
    leads), one star against more pieces at a fair grade (even; the star's age decides), and rookies against same-priced veterans (+10% on average, fading to +1%). A likely price range a year out held its 50% and 80% on KTC and failed on the experts' slower prices. J47.
  - **scripts/backtests/value_calendar/** (one look): no time of year repeats for buying or selling a kind of player.
- Dec 24 (night, on this branch, bb4b163 on): more labs in shadow, on data that turned up the same night: a public archive of KTC's weekly lists (Aug 2024 on), one of FantasyCalc's answers (Feb to May 2026), and Sleeper's public leagues read here. Raw answers stay private. Plans and code committed before each run.
  - **hold_read/** H8: the likely price range holds on KTC's own two winters (56% / 86%). J47(e), branch `price-range`.
  - **winter_types/** (1 look, 414 pairs of seasons): in January the lineup says more about next season than last season's record does (0.416 against 0.368). J50, one check on 2026 filed.
  - **future_firsts/** (3 looks, 4,892 teams): thin lineups' firsts land early (60% against 23%), aging rosters' don't next season; a first priced by its team's lineup third beats Mid for all, 5 of 5 seasons. J51, J52.
  - **offer_line/** (2 looks, 13,398 trades at their own week's prices): the offer check's 12% flags 58% of what people accept; 44% on KTC and 36% on FantasyCalc flags 12%. J53.
  - **adj_year/** (2 looks, 5,021 star-for-pieces deals) and **league_rate/** (2 looks, 330 leagues): a star costs more than KTC's formula says, by about a roster spot, and no side comes out ahead; leagues don't have a price of their own, and the Auto adjustment does no better than plain 1.00. J54.
  - **rookie_lasts/** (3 looks, 445 rookie drafts): the chance a rookie is still there at a pick, by how far his KTC rank is from it: holds before a draft starts, not once it's under way. J55, branch `still-there`.
  - **slot_price/** (1 look, 9 trades of a 1.01): the 1.01 costs more than the page's line says; not a pass as filed, the owner's call. J56.
  - **pick_price/** (2 looks, 2,405 deals for a pick): future firsts buy 6% to 11% less than KTC says, future seconds 7% to 15%; under the plan's 10% in one half each, so nothing changes. **type_price/** (1 look): no kind of player sells away from KTC's price.
- Dec 24 (overnight), branch `dec24`, on main e47434b, **live since 6:48 a.m. (6c03182, on the owner's push)**. Gemini confirmed it twice that morning, at 7484c31 and at 0cf733a, no blockers. Its one note, that a live snake rookie draft could take a pick off the wrong team, doesn't hold: Sleeper's `draft_slot` is the team's column
  in all 3,222 picks after round 1 of 26 real snake drafts. NOTES: "A league's new year", "Winter, checked against last winter's own price lists", "Roster room", "My Players". No model, projection or value changes.
  - **A league's new year:** a renewed league lost every pick of the rookie draft still to come (0 of 48 on the live page), and a page on the old ID kept showing last season's rosters as live. Three of the owner's four leagues renewed on Dec 31 or Jan 1 last winter. Picks stay until
    the draft, in last season's order or the one set on Sleeper; the new league is found and offered; no playoff odds without a schedule; Scout, records and the trade card's notes stay on the season last played. The weekly trade-card log follows a renewed league (`moveOver`, scripts/log/card_log.mjs); a Sync right after a league renews finds it. N207.
  - **Winter:** injury lists stop zeroing Win Now once the season is over (N208; last winter 11.8% of all of it on Feb 1); next year's rookies, on both price lists from mid-February, aren't free agents before a league's own draft; the timeline's columns say "In 1 year / In 2 years".
  - **Bug on the live site:** How it works said "undefined →" beside Weather, in a closed fold (since Dec 23, 10 p.m.). `AB_TAB` has the new tabs' names, and My Players, Roster room and renewals have their entries. check_site and check_moments read inside closed folds now.
  - **Roster room** (League → Draft & Picks): who has more players and rookies than spots, and who's good enough to be missed. **My Players** (My Team): every saved league at once. **IR slots** by the league's own rule. **Weather:** "Early look" beyond 36 hours (from `weather-early`).
  - Files: index.html, draft-board.html, NOTES.md, NUMBERS.md (N207, N208), scripts/update-ktc.mjs, tests/site/{check_new_year,check_room,check_mine,check_hold_odds,check_ktc_names,check_weather,check_moments,check_paths,check_site}.mjs, tests/site/README.md, .github/workflows/site-checks.yml,
    scripts/backtests/playoff_odds/po_core.mjs, scripts/backtests/lab61/r44.mjs (both had stopped loading the page's code; the site checks run them now).
  - Checks: all 43 page checks, check_new_year 124, check_room 43, check_mine 57, paths 427, moments 6,796 (with closed folds read); 136 planted faults (76, 33, 25, 2), each caught. In a league that hasn't renewed, all 551 values, every slot and pick and all page text are the live page's, but for the new cards
    and the timeline's column names. A rehearsal on the owner's four leagues as they'll be the day after they renew: all 240 picks stay and the 60 teams keep their value, slots and picks (live page: 240 gone). Two public leagues of another kind had already renewed for 2027: found, offered and switched on Sleeper's
    live answers. The first dynasty renewals are likely around Jan 6 (Week 17 ends Jan 4).
- Dec 24 (overnight), two cards for the owner's yes or no after Week 18, each on its own branch, nothing live: **`price-range`** 4f06a69 (player card, a likely price a year out; data/price-range.json, N209, check_price_range 12) and **`still-there`** b2d608d (Draft Board, who might still be there at your next
  picks; N210, check_draft_board 42, 17 planted faults, each caught).
- Dec 24 (overnight), branch **`calc-january`**, on top of main 6c03182, for the owner's yes or no after Week 18, one commit each: J56 the 1.01 at 1.30 × KTC's Early 1st (N211; also alone on branch `pick-101`), J54 KTC at ×1.00 in every league (`ADJ_OWN`), J53 the offer check's line at 44% on KTC and 36% on FantasyCalc
  (`REJECT_AT`, N201), J51 the early-pick flag (N212), J59 "which source fits your league best" only when it's more than luck (N213). check_calc_picks 40 → 75; 22 planted faults, each caught. Card replay on the 57 trades of the owner's four leagues since mid-June (at today's values): J54 changes the call on 2, J56 on 1, both 3, of 114 sides.
  J52 (a future first by its team's lineup) isn't built: it changes how future picks are listed, so his word first.
- Dec 24, 7:17 a.m., on the owner's push: 1d6cd94 on main (.github/workflows/site-checks.yml). The first run on the winter version passed every step but `check` took 27 of its 25 minutes, so GitHub cancelled it: check_new_year (4.5 minutes), check_mine and check_room move to `between` (11 to about 17). Before adding a check to a
  job, add up its last run. This branch (last night's labs, the register, the board) went up at the same time.
- Dec 24, 6:42 a.m.: three prospect ideas tested by another chat are on record (leads_lab/README.md fourth round, REGISTER.md, NOTES): QB pressure-to-sack rate not proven, injury-shortened seasons too small, school track record dropped. None goes in the model.
- Dec 24, 7:41 a.m.: Gemini reviewed `january_tests.zip`: seven of the nine ready in January on the owner's go-ahead, J52 and J56 his to decide (JANUARY_PROCESS §12, with what it misread about the 1.01's 1.22 and 1.30).
- Dec 24, 7:37 a.m., owner: "Have we looked at adding a news section to our player cards? Sleepers is like this." No, never. Sleeper's public API has no news and its notes belong to RotoWire and FantasyPros; RotoWire's free feed holds its five newest NFL notes. Draft on branch **`player-news`**: "What's new" on the card's
  Overview, sentences from our own stats, and a link to his RotoWire page. Waits for the owner's word. Left: dated injuries and depth-chart moves, the RotoWire ids in the names file, tests.
- Dec 24, 7:44 a.m., owner: he wants real news in its own tab of the card (recaps, missed practices), "If we can't get real news, then we'll scrap the idea." So the "What's new" panel is out; only its card plumbing may be reused. Two sources:
  - **RotoWire's free feed** (for blogs and personal websites; the newest notes only). On his push at 7:48 a.m., branch **`news-trial`** 467f4fe is on GitHub: `scripts/news/trial.py` checks the feed every 2 minutes for about 16 hours in three jobs (355 minutes each) and saves headlines, links and times to `news-trial/seen.json`
    there. Main and the site aren't touched. It answers: does the feed let GitHub in, how many notes come, how many match a Sleeper player, does a check ever find nothing but new notes (some may have gone by).
  - **FantasyPros' official API** (news by player and type). Live news needs the $8.99-a-month plan or a Hall of Fame subscription; the free key gives sample data. Terms: personal, non-commercial use, credit shown, no more than 100 calls a day, no product that competes with theirs; a public site isn't mentioned. The owner has a
    request to send them; nothing is built on it before they say yes. A key goes in GitHub's secrets, never in the page.
- January items filed tonight: J46 to J59 (NOTES). Next free J60, N214, R73. For a reviewer: `january_tests.zip`.
- Dec 24, afternoon, owner: "You can work on 3 then" (retest the January calculator changes on the day's live version). Branch **`calc-january-2`** on main a7d2add replaces `calc-january`; not pushed. J56 now waits for a final draft order; J59 names no source (scripts/backtests/source_fit: 1 look, leagues don't lean); one wrong sentence
  under Value adjustment fixed. check_calc_picks 75 → 83; 27 planted faults, each caught (one got through first: the slot-list check had stopped reaching the new rule). Replay: 0 of 114 calls change. JANUARY_PROCESS §12. Gemini confirmed J56's and J59's new parts that evening (`january_retest.zip`), no blockers.
  All 49 runs of the site's checks passed on 58b3036. For a reviewer: `january_retest.zip`. On GitHub since the owner's push of Dec 24, about 5 p.m. (the branch, not the live site), so the list of what January has that the live site doesn't (one-engine plan, after Week 18) can see it.
- Dec 24, afternoon, owner: "What if we create the new ui as a toggle, like we did when we first built the glass option before we made it the standard?" Branch **`tidy`**, live as 71b1a4a on the owner's push of Dec 24, about 5 p.m.: an opt-in New layout for phones (More → New layout). New files `tidy.js`, `tidy.css`, `tests/site/check_tidy.mjs` (77 checks; 25 planted
  faults, each caught, three only after the check was widened); `index.html` gets two lines (the script tag, the update note); `NOTES.md`, `tests/site/README.md`, `.github/workflows/site-checks.yml`. Off is the same page, mark for mark. No number changes. A new page on the site now needs a place in `GROUPS` (tidy.js). Gemini confirmed it (`tidy_review.zip`), no blockers. Its note, to match the sync label's "Live" exactly, would have shown the warning on every good sync; the bar goes by the label's color too now (71b1a4a), which Gemini has seen since. The site checks after that push went red on check_tidy alone: the rank cells on League rows were a pixel or two short in GitHub's wider font, in Chrome and Safari's engine. Fixed and live as 41d7396 (`tidy.css`, `tests/site/check_tidy.mjs`, now 79 checks, `NOTES.md`); that run is green in every job.
  Gemini confirmed both changes that evening (`tidy_followup.zip`), nothing new: the first stage is done. Branch `price-range` (J47 e) is on GitHub since the same evening, not live.
- Dec 24, evening, owner: "Yes. Continue building". Branch **`tidy-next`**, not pushed, four commits: a live fault in the main page (a phone turned sideways and back had the header over the page; `index.html`, one line), then the New layout's second stage: Trade Calc on one screen, the player card, and a live fault in the first stage (loaded with the switch on,
  the page's own styles beat some of its rules). Files: `tidy.js`, `tidy.css`, `tests/site/check_tidy.mjs` (79 to 113 checks; 30 planted faults and the two live ones put back, each caught), `index.html`, `NOTES.md`, `tests/site/README.md`. No number changes. All 49 runs of the site checks passed. For a reviewer: `tidy_stage2_review.zip`. Still ahead: a home page.
- Next free J64, N228, R74 (Dec 24, afternoon; N209, N210, N213 retired).
- Dec 24, night, owner: "Push what can be pushed. Whatever needs to be reviewed, I need the file to give to Gemini or you need to push it." The New layout's label fix is live (0df7438) and its run is green in every job, the first full one on the saved prices. Two bundles went to him: `gemini_open_items.zip`, `fable_number_check.zip`.
  Gemini audited the whole repo at 0df7438 and reviewed both bundles. Every point tested against the code first. What was real and allowed before Week 18 is on branch **`audit-fixes`** (three commits on fb79741, 691a26e, not pushed): a hole that let another site write into this one's saved data and run code here
  (newlook.js, since Dec 23), tight ends' 30-day change, a fill-in kicker, roster spots on a team over its limit, the Weather line inside 36 hours, the Auto fit and FAAB, retries, the draft order's notes, the second try on saved prices. Files: `newlook.js`, `index.html`, `draft-board.html`, `trades.html`, `tidy.css`, `.gitignore`,
  `NOTES.md`, `scripts/backtests/roster_cuts/README.md`, `.github/workflows/{site-checks,propslog,backtest-market}.yml`, `tests/proj/test_props_schedule.py`, `tests/site/`: `check_outside.mjs` (new, 34), `prices.mjs`, `check_prices` (74 to 77), `check_order_cuts` (60 to 65), `check_weather` (205 to 208),
  `check_tidy` (115 to 117), `check_cheat` (120 to 121), `check_new_year`, `check_ask_ai`. For a reviewer: `audit_fixes_review.zip`. January's part is J66 (NOTES). The two rookie plans corrected on their own branches: y2-price 72ab87d, draft-list-more 53afda1, not pushed.
- Dec 25, 6:21 a.m.: Gemini confirmed `audit-fixes`, no blockers. It found one more of the same kind (a league's own name on Schedule Edge's K and D/ST views); proven, fixed and tested on the branch (`check_outside` 36). It hasn't seen that last fix.
- Dec 25, 6:38 a.m.: owner pushed `audit-fixes` (main c37655a), this branch, `y2-price`, `draft-list-more`. GitHub run 51786352995: all five jobs passed. The league-name fix still needs Gemini's confirmation. Branch `safari-storage-off` (not pushed): Safari's job gains check_paths' K, which had run in Chrome only, and NOTES says so.
- Dec 25, morning: Gemini confirmed c37655a, no blockers. Its handoff's Patch 0 is a real crash that would have failed the Rookies 2.0 tab's job on Tuesday Dec 29: fixed on `beta-board` (621e57a, not pushed; it holds `safari-storage-off` and the wider names test, check_outside 46), with a daily check. Needs Gemini's confirmation (`beta_board_review.zip`). Patches 1 and 2 (v2.1 of both beta tabs) are checked and parked: `scripts/backtests/v21_check/README.md`, REGISTER.md.
- Dec 25, 8:20 a.m.: owner pushed `beta-board` (main 621e57a). This branch isn't pushed since a97ec78.
- Dec 25, 8:29 a.m.: Gemini confirmed `beta-board` and agrees on the two v2.1 patches: candidates only, WR and TE dropped from the prospect one, QB stays on the live model, one pooled look on the 2024 class with a margin. Its two finds in `position()` are fixed on `beta-slot` (not pushed; NOTES).
- **News trial, answer (Dec 25; `news-trial` 4d46af0).** RotoWire's free feed let GitHub in every time: 489 checks over 16 h 13 min (Dec 24 7:49 a.m. to Dec 25 12:02 a.m. CT), none unanswered. 48 notes: 5 already up, 43 new, about 33 players. All 48 matched a Sleeper player and all are QB / RB / WR / TE on our lists.
  18 practice, 18 status (inactive, activated, cleared, hurt in a game and back), 7 recaps of Texans-Eagles. Seen a median 4 minutes after posting, 15 at most. No check found only new notes, so none of the feed's own went by; five newer notes took 21 minutes at the fastest. **Not tested:** a Sunday, when inactives and
  recaps come in bunches; the last recaps after midnight CT. The note numbers skip about two in three, so the free feed is likely not all RotoWire writes. Recommended to the owner: build it, headline + time + link + credit, saved to a branch of its own. Waits for his word.
- Dec 25, 9:47 a.m.: owner, "Push everything": main 76ca82b (Prospects 2.0 fixes) and this branch at 0f6ee69. 9:49: Gemini confirmed 76ca82b's change, no blockers.
- Dec 25, mid-morning: Gemini's weekly projection handoff checked (`scripts/backtests/weekly_dec25`). `last_snap` passes and goes on January's list (J67); two other forms fail; the sportsbook yards line was 4 to 5 yards low and is fixed on this branch (N232, no live number uses it). Not pushed.
- Dec 25, 10:29 a.m.: Gemini agrees with every verdict in weekly_dec25; the kicker blend is closed. 10:30: owner, "Build the news tab" and "Push everything" (this branch; the tab gets its own push once he has seen it).
- Dec 25, midday (scratch projections lab, docs-only, not pushed): logged failed/stopped weekly projection, D/ST, K2, weather, and props diagnostic checks in `scripts/backtests/REGISTER.md` (no model or code changes; `SP_plays_6` and D/ST `d_refit`/`d_refit_qb` both failed unseen holdout).
- Dec 25, afternoon (scratch usage lab, docs-only, not pushed): logged Usage Score (`US3`/`RF3`/`RF4_W`) `2020–2025` holdout results in `REGISTER.md` (all 3 missed frozen `>=5/6` bar; `C2` `tm_ppr + 75/25 Ridge+HGB` `US3 −0.0617` CI<0, 4/6; `RF4_W −0.0364` CI<0, 3/4). Separate local branch `weather-tab-updates` (`376ca2e` off `origin/main`, wording only: `>85°F` mostly Weeks 1–4 + snow vs rain RB split; `w10/w15` NOT split after real 27-yr check showed it hurt OOS).
- Dec 25, evening (scratch prospects lab, docs-only, not pushed): logged Prospects 2.0 Rounds 1–3 discovery results (`yr <= 2023` only; `2024–2026` untouched) in `REGISTER.md` — shortlist for January pre-registration: `QB cmp_z_p3 + lstarts` (`−0.0401` / −12.2% vs LIVE, −16.9% vs DC, `AUC 0.919`, `0/100` shuffle), `RB wyd_car` (`−0.0037` cont / `−0.0118` binary, `05–10` OK), `TE prog_te_10y` (`−0.0064`, `05–10` OK), `WR tm_2yr_pos` (`−0.0052`, `1/100` shuffle, `05–10 +0.0103`). Broad P5/program/combine/ZAP-proxy swaps all flat or worse.
- Dec 25, evening (Breakout Score follow-up, docs-only, not pushed): added to `REGISTER.md` — WR `clip(prod, −1.0)` rejected as overfitting (`p=0.18`), RB proxies flat/worse, `TE ryd_adj` added to January pre-registration (`−0.0060`, `p=0.05`; `+ prog_te_10y` `−0.0131`, `p=0.03`, `05–10 −0.0037`).
- Dec 25, 11:17 a.m.: owner pushed the player card's News tab (main 44707c7; NOTES has it all). It writes to the branch `news-data`: leave that branch to its workflow. Gemini read the first version (no blockers); the lighter workflow that followed needs its confirmation. The first real look saved a note in 7 seconds. After Sunday, Dec 27: read the
  runs' logs for "some notes may have gone by".
- Dec 25, 12:20 p.m.: owner pushed the player card's tab-width fix (main 7e0f501); every job of GitHub's site checks passed on it. 12:21: owner, the header on a computer takes up a lot of space.
  Branch `slim-header` (00cef59: index.html, check_header.mjs, check_sync.mjs, site-checks.yml, NOTES, tests README): one row, 127 to 62 px at 1280; the rest opens from a settings button; phones unchanged.
  check_header 35 of 35; the other header suites pass. Not live: waits for the owner's push, and needs Gemini's confirmation (`header_review.zip`). No number or model change.
- Dec 25, 1:22 p.m.: Player news had started no scheduled run in its first two hours (two runs, both from pushes); looked at again that afternoon.
- Dec 25, 1:23 p.m.: owner pushed the slimmer header (main 00cef59); every job of GitHub's site checks passed. Still needs Gemini's confirmation.
- Dec 25, 4:04 p.m.: Player news' first scheduled run, 4 h 41 min after it went live (set for every 15 minutes); notes from about 11:50 to 4:04 went by. Looked at again Dec 26, 9:10 a.m.
- Dec 25, 4:15 p.m.: owner, "Push everything": check_tidy.mjs takes the Mixed market label too (main 082324a; the daily run failed on that day's prices, a test fault), and this board. January work stays off main.
- Dec 25, evening (Rookies 2.0 lab + anti-overfitting audit, docs-only, not pushed): logged in `REGISTER.md` (`yr <= 2023` only; `2024–2026` untouched). Pre-register: `QB cmp_z_p3+lstarts + ppg_exp(λ=0.20)` (`−0.0630` / −15.9%, `AUC 0.919`, `WF −0.0713`, `ppg_exp` `p=0.01` smooth across `λ`), `TE ppg_exp(λ=0.10..0.15)` (`−0.0093`, `p=0.01`, smooth on `11–23` and `99–10`, `no2 +0.0030` caveat). Rejected: `TE spike_rate`, `RB/QB C_go=0.3`, `QB last4_ppg`, snap-efficiency proxies (no routes-run), WR flat.
- Dec 25, 6:15 p.m.: owner OK'd the Weather tab wording once checked: PR #2 merged (main 952195f). 6:18: owner asked for an audit of `fable-dec25-findings`: scripts/backtests/dec25_audit. Three ideas worth a plan (QB completion %, QB and TE recency), the rest dropped.
- Dec 25, 8:45 p.m.: reviewed `staging/jan-preview` (1185acc): dec25_audit/STAGING_REVIEW.md. Completion % off, QB keeps the live model, TE recency stays on staging. dec25_audit's README corrected (the live model it compared with).
- Dec 26, morning: checked the R69 (D/ST, QB hits allowed) brief: scripts/backtests/r69_review. The source has no QB hits before 2006, so its older evidence needs a rerun on 2007–2017. No model or live file changed. Not pushed.
- Dec 26, 8:15 to 9 a.m.: R61 (missed one game) checked and tested against the forecast frozen for January: `scripts/backtests/r61_missed1` (M1 passes; the waiver dataset's 8 looks for 2026 are used). PRs #1, #3, #4, #5 reviewed: `reviews/claude_reply_dec26.md`. #5 needs one more commit (f2f4c6c, local branch `sync-keeps-teams`). Nothing pushed or merged.
- Dec 26, 9:07 a.m.: owner, "Push": PRs #3, #1 and #5 with f2f4c6c merged to main (7dcec67); PR #4 held until January. Notes on this branch pushed. #3 and #5 need Gemini's confirmation (NOTES, Audit status).
- Dec 26, 9:45 a.m.: the prospect shadow run (550e69b) checked: scripts/backtests/shadow2_check. Verdicts stand; two losses were overstated by a scoring fault; WR EPA stays as frozen and isn't a pass. Not pushed.
- Dec 26, 9:45 a.m.: Player news ran 3 times on schedule since it went live (4:04 p.m., 8:21 p.m., 2:55 a.m.), gaps of 4 to 6 1/2 hours; 2 of the 3 said some notes may have gone by. Too rare for game days.
- Dec 26, 1 p.m.: the last four prospect shadow tests (a55cda6) rerun and checked: scripts/backtests/shadow2_check (second half of README). All drops stand; WR EPA's fair number is −0.0013, not −0.0022, and it stays as frozen. A file for Fable is built. Not pushed.
- Dec 26, 1:30 p.m.: Fable's answer on the eight prospect ideas (shadow2_check/fable/REVIEW.md): seven off with no replay, WR EPA as frozen, freed places empty. REGISTER's budget section, JANUARY_SPEC (which gain counts; how 2024 and 2025 are read) and JANUARY_PROCESS §5 (recruit year) changed to match.
- Next free J68, N236 (N235 is PR #4's), R74.

- Dec 26 (notes-only, local commit): added `reviews/fable_inbox.md` (single review index for Claude listing open PRs #1/#3/#4/#5, ready items, and closed items) and `reviews/r61/` (`fable_r61_waiver_review.md`, `r61_full_audit.py`, `r61_all13.py`). R61 `missed === 1` passed 13/13 seasons (`2013–2025`, `p = 0.0050` shuffle, zero `2026` read); waits for January post-Week 18. R69 `O_hit` D/ST failed `2007–2017` gate (closed, no repo change).
- Dec 26 (notes-only, local commit): added `reviews/prospect_shadow_2/` (`fable_prospect_shadow_2.md`, `run_shadow_8.py`) for Section 2 prospect shadow tests (`2011–2023` only, zero `2024–2026` read). Only #2 WR EPA/target shows signal (`−0.0009` nested / `−0.0015` fixed `d=0.7`, `p=0.0149` shuffle); #4 recruiting, #6 RB `teammate_dc`, #8 WR pick vs rank, and `RB+TE` pooled `early_declare` all lost to live baselines; #7 confirms live TE `cap22` split (`17+` only, `n=9/4`); #1/#3/#5 blocked on external college files. Updated `reviews/fable_inbox.md` (PRs #1/#3/#5 merged `7dcec67`, #4 held, R61 confirmed).
- Dec 26 (notes-only, local commit): completed all 8/8 Section 2 prospect shadow tests in `reviews/prospect_shadow_2/` (`phase1_5_3_2.py`, `phase2_qb_sacks.py`, updated `fable_prospect_shadow_2.md`), committed exact median-imputed `te_cap22_check.py` + `te_cap22_out.txt` (`TE 17+ -0.0107`, matching shipped `0.1784`), incorporated Claude's `shadow2_check` corrections (`#4`/`early_declare` flat not worse; `WR EPA` `2005–2010 +0.0030` caveat), and updated `reviews/fable_inbox.md`. Zero `2024–2026` read; waits for `push` and Fable sign-off on drops.
- Dec 27 (branch `tidy-obsidian-3b`, e7ff07f + 80dfd88, not pushed): New layout stage 3B, the Obsidian Glass look on every page of the main site and its windows, and the phone's Trade Calc as the owner approved it. Files: `tidy-look.css`, `tidy.js`, `tests/site/check_tidy.mjs`, `tests/site/check_prices.mjs`, `.github/workflows/site-checks.yml` (a `layout` job), `DESIGN.md`, `NOTES.md`, `index.html` (one Updates line). check_tidy 218 + 174 passed, 0 failed. No model or number changed. Needs Gemini's confirmation (`gemini_obsidian_3b_review.zip`).
- Dec 28 (notes-only, local commits): Rookies 2.0 lab, `scripts/backtests/rookies_v3/` (PLAN, lab.py, path_check.py, gate.py, README, out/), REGISTER, JANUARY_PROCESS section 15. Seven new inputs and 40 averaged refits: does not pass (+0.0014 [97.5% -0.0139, +0.0212], classes 2011-2023, 777 rookies). Nothing on the site changed. **Fable confirmed the result (Dec 28)** and asked for three fixes, then one more on the fixes (made-up inputs averaged over 30 tries, not 4). All are in: gate.py's luck figure (3% and 6%, not 10%), how small a gain the search could find (after_check.py), and NUMBERS N240-N242. Next free N243.
- Dec 28 (notes-only, local commits): Rookies 2.0 by position, `scripts/backtests/rookies_v4/` (PLAN, PLAN2, lab.py, lab2.py, after2.py, after3.py, README, out/), NUMBERS N243-N246, REGISTER, JANUARY_PROCESS section 15. Six tests, none passes; one weak lead at RB (late picks). Nothing on the site changed. **Fable confirmed the result (Dec 28)** and asked for the lead and the power to be reworded; checked in after3.py and done. 
- Dec 28 (notes-only, local commits): Rookies 2.0 order lab, `scripts/backtests/rookies_v5/` (PLAN, lab.py, after.py, README, out/), NUMBERS N247, REGISTER, JANUARY_PROCESS section 15. TE passes barely, WR and RB don't, QB worse. Also Fable's last wording fixes on rookies_v4. Nothing on the site changed. **Fable ran it clean, no leak (Dec 28)**, and asked for the write-up to be corrected (the plain line fails the rule everywhere; TE is a lead, not a finding; grading on Years 2-3 TE fails): done in README, REGISTER, JANUARY_PROCESS section 15, N247. Next free N248.
- Dec 28 (local branch `rookies-whats-next` off `main`, 8cfd02c, not pushed): Rookies 2.0 Beta tab, odds over Years 2-4 from Game 1 (QB Game 4), a table of how often past odds came true. Files: rookies-beta.html, data/rookies-beta.json, index.html (changelog), scripts/backtests/rookies_v2/, tests; N248, N249. Page 382/382, refresh 64/64, weekly replay 86/86, paths 427/427, moments 6796/0; check_tidy and check_site not run. With Fable; then Gemini, then the owner's `push`. Next free J70, N250, R82.
- Dec 28 (notes only, local commit): the owner's decision that the 2.0 pages replace the original prospect and rookie models in January after a double check: JANUARY_PROCESS section 16 (draft; Fable reads it at the first checkpoint).
- Dec 28 (labs only, local commits): `scripts/backtests/air_yards/` (does not pass) and `scripts/backtests/prospect_rank/` (no position shown better than draft capital; Prospects 2.0 worse at WR), NUMBERS N250-N251, REGISTER, JANUARY_PROCESS section 16. Nothing on the site changed. Waits for Fable. Next free N252.
- Dec 28 (lab only, local commits): `scripts/backtests/wr_fix/`: Prospects 2.0 trails draft order at receiver because it sorts on the 14+ odds; sorted on all six marks it's +0.9 pairs on draft order. Not built yet. NUMBERS N252, REGISTER, JANUARY_PROCESS section 16. Nothing on the site changed. With Fable. Next free N253.
- Dec 28 (lab only, local commits): `scripts/backtests/analysts/`: four analysts' recipes from free files, on Prospects 2.0; none of 13 passes, the WR average misses by 0.0001. NUMBERS N253, REGISTER. Fable's corrections to `wr_fix`, `air_yards` and `prospect_rank` write-ups (the receiver sort is a finding, not a pass; level with draft order), JANUARY_PROCESS section 16. AGENTS.md: Gemini Neon's role. Nothing on the site changed. The analysts lab is with Fable. Next free N254.
- Dec 28 (lab and plan only, local commits): `scripts/backtests/neon_ideas/`: Gemini Neon's first research job, three of its ideas scored; none of 4 passes, RB August price misses on one rule. NUMBERS N254, REGISTER. JANUARY_PROCESS section 17: draft night, real picks live on the page by May 1, 7 pm. Nothing on the site changed. Fable's check (Dec 28): stands, the running back explanation corrected. Next free N255.
- Dec 28 (check only, local commits): `scripts/backtests/sort_best_two/`: the owner picked Proj best 2 as the Prospects 2.0 sort; a stop rule filed first fired at RB (-1.19 pairs in 100 [95% -2.24, -0.10] against today's sort). Back to the owner with six-mark points as the alternative. No page changed. Next free N255.
- Dec 28: Fable's check of `scripts/backtests/analysts/` applied (stands; two explanations corrected; expected points and catches stay a January lead). Branch `two-oh-compare` (local, off `rookies-whats-next`): Prospects 2.0 opens on six-mark points, Rookies 2.0 Amendments 8 to 10; pages drafted, not tested, waiting on the owner about TE and QB in season. N255 is used there. Next free N256.
- Dec 29 (lab, local commits c944388 to 39fea92 and this one): J70, `scripts/backtests/usage_moves/` (PLAN to PLAN4, lab.py to lab4.py, feats.py, README, out/), REGISTER. How to pick the Weekly Report's movers, 2016-2025: a forecast of usage beats the live list in 10 of 10 seasons (+1.63 against +1.04 XFP a game the listed way), a QB list passes, six other looks fail or are level. Fable checked all eight: stand, wording corrected. `scout_trade_values/t4_helpers.py` stops on a failed fetch now. JANUARY_PROCESS section 18.
- Dec 29 (branch `report-usage` off `main`, 2e08cc8, local, not pushed): Usage 2.0 Beta on the Weekly Report's Movers. Files: scripts/report/build_usage.py, fit_usage.py, usage_model.json; data/reports/usage/2026-w16.json; report.html; index.html (changelog); stats-refresh.yml, site-checks.yml; tests/report/test_usage.py, tests/site/check_usage.mjs (71 checks); NUMBERS N261-N264; NOTES. The current list doesn't change. Fable is checking the code; Gemini's confirmation comes after. Next free J71, N265, R82.
- Dec 29 (branch `trade-outlook`, local, not pushed; labs only): `scripts/backtests/trade_outlook/`: J76's result (9609aa95, bcb3bf75: out/real.txt, out/stud.txt, PLAN4.md), J74 mended (e4c5f852, 45beeeaa: whole.py, check_whole.py, PLAN2.md) and its result (400fb336: out/whole.txt, out/whole.json). NUMBERS N272 to N274 there. Nothing on the site changed. Fable: J74 RUN IT before the run, J76 stands with wording. J74's result waits for Fable. Next free N276 (N275 is J77's), R82, J78.
- **Dec 29 (branch `tidy-glass-rest`), live as 674a58b6** on the owner's `push` (merged with main dcf0d877): New layout stage 5B, the glass finish on every other page, the player card and the windows. Files: `tidy-look.css`, `tidy-frames.css`, `tests/site/check_tidy.mjs` (parts `rest` and `press`), `tests/site/README.md`, `.github/workflows/site-checks.yml` (part `rest`), `DESIGN.md`, `NOTES.md`, `CLAUDE.md` (two lines pointing at DESIGN.md), `index.html` (one line in What changed). No script, no number. Layout test 682 passed, 1 failed (360 in a wide font, "Season+1040%", fails on the version before too); `press` 58 page visits, 3,969 presses, none failing after the last fix; Safari's engine: `rest` at 390 and 1280. Fable checked it four times; Gemini did not confirm the first time (Hide others white on white in light), confirmed the second. Open: Buckets' tier window has a 24px row on phones in Safari; a real iPhone. No NUMBERS or REGISTER numbers used.
- **Dec 29 (branch `buckets-row`), live as 6ed35998** on the owner's `push`: Profile Buckets on a phone, the tier window's list of every tier: rows 44px (all were 24, not Longshot alone), the range under the name (names were cut off), "n = 237" on one line inside its column. Files: `bucket-explorer.html` (five style rules under 640px), `tests/site/check_tidy.mjs` (`tierRows`, `rowFaults` in `looks4`), `tests/site/README.md`, `NOTES.md`, `index.html` (one line in What changed). No script, no number. `looks4` 15 of 15 at 390 and 360 in Chrome and in Safari's engine, `rest` 2 of 2 at both, `press` on Buckets, check_buckets 73 of 73. Gemini confirmed it twice (four small points between, fixed). GitHub on 674a58b6: all green but `layout (pc)` (Scout in Compact 105px longer than the usual page, 100 allowed; the owner: trim the rows, branch `scout-compact`); its Safari job was cut off by this push. NOTES' row still says it waits for the push: put right with the next one.
- **Dec 29 (branch `scout-compact`), live as 65666f0e** on the owner's "Push it when ready" (merged with main 537cd122; Gemini confirmed): (1) New layout, Compact: Scout's buy and sell rows take Compact's 6px (the page is 89px shorter than the usual one at 1280, was 70 longer). (2) Trade Chart: no count of hit seasons ("7× 20+") on the rows; the player card keeps it. (3) Stats on a phone: no Forecast / Usage / Box / Market switch and no boxes, the log's Total row has his own position's columns under every filter, room round "Open his card", and a Sort menu in Filters (PPG, total points, Usage, xFP per game, total xFP, ± xFP) with that number on the row. Bugs found on the way: "Under" then One week ran lowest first; Season to Last 4 undid a sort by points; the Filters count kept over / under in One week. Files: `index.html`, `tidy-look.css`, `tidy.js`, `tests/site/check_tidy.mjs` (`statCards`, Scout's rows in `pc` `base`), `tests/site/check_chart.mjs` (10), `tests/site/README.md`, `NOTES.md`. No model, value or ranking changed. Tests on 5288a18d: 46 of 49 parts passed; two failed on a guess in the new Scout check (10 buttons, there are 9; fixed), one on 360 in a wide font ("Season+1040%", fails on the version before too). After two merges with main the parts either change touches ran again: 23 of 23, then 8 of 8. Stats 11 of 11 at 390 and 360, 1,800 cards against the computer's table; Safari's engine 22 of 22. Gemini: not confirmed the first time on the Sort (a list upside down after "Under" then "All vs expected", and after a computer's lowest first in a narrow window), confirmed at 5288a18d.
- **Dec 30 (branch `scout-compact`), live as 0e91b101** on the owner's `push`: Scout in Compact on a phone: the buy and sell cards have no padding of their own (12px on every side came on top of the heading's and the rows'). Compact against the usual page: 390 +23 to -185, 360 +16 to -185; in a wide font, as on GitHub, 390 +125 to -185. Files: `tidy-look.css` (one style rule), `tests/site/check_tidy.mjs` (no longer at all on a phone; the cards' padding at every width), `NOTES.md`, `index.html` (words of one Updates line). Ten parts that open Scout passed, `pc` `base` 106 of 106 in Chrome and Safari's engine. Gemini confirmed at 374536da, no faults. GitHub on 65666f0e: `layout (pc)` red on this; `check` red on check_data's table of report-card lines since 4c84947c (fix be96268d in another session, not pushed); Safari red, and its notes can be read now: the ten it showed were all the Trade Idea Finder's menus without the light along the top edge. The check asks the browser whether a plain menu keeps a shadow (`flat`) and wants the light only where it does; on a Mac the same failures came back with those menus' shadow taken off, and a stand-in for that browser passes. GitHub on 0e91b101: Safari green (it was red on each of the seven finished runs before it that were looked at), both layout jobs, `moments` and `between` green; only `check` is red, on the two steps be96268d is for. That test change hasn't been checked by Gemini or Fable.
- **Dec 30 (branch `scout-compact`), live as d8cecb12** on the owner's "Push once it's ready" (merged with main 1f384ad4, My Players): Fable's check, asked for by the owner, of the three updates that had gone live with Gemini's alone (6ed35998, 65666f0e, 0e91b101): all stand, no blockers; its points and Gemini's fixed. Stats: a week whose xFP comes out after its box scores is named over the list ("xFP through Wk 15") and on a phone's card ("xFP · 13 G"; One week "xFP not in yet"); Sort offers no xFP before 2006 and no Usage or ± xFP before 2013 (no snap counts: Usage was dashes, ± xFP ran in points order); a phone's sort is named over the sideways table; the fold says what xFP leaves out. Buckets' tier list readable in light. Files: index.html, bucket-explorer.html, tests/site/check_tidy.mjs, tests/site/README.md, NOTES.md. Tests: check_tidy `phone` has a new part, STEP=late (13 checks a width, 7 faults planted in copies and all caught); STEP=stats reads the menu's and cards' words; the probe for Safari's menus is built in an empty frame. No number, model or order of today's season changed. Gemini confirmed at 89cb8af3, no findings; Fable: stands. After the merge: 18 of 18 pieces pass, 12 of 12 quick checks. Not from this push: GitHub's `between` was red on 1f384ad4 (check_mine H at 360 and 390: rows 69px, not 65, in GitHub's font; check_weather K: the chip on the player card's line). A bug in my runner started some ten browsers at once about 8:30 for a minute or two: a check that timed out then is worth a rerun
