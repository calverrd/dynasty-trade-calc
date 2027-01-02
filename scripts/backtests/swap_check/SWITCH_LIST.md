# The switch to 2.0: every place that reads the old models

Owner, Dec 30 2026: "Since the 2.0 prospect models and 2.0 rookie models are basically done, can't everything be switched over and updated once week 18 is over?" and "there will be a lot of things that need to be switched over from the new models (player cards, draft board, etc)".

It goes with JANUARY_PLAN step 5. `readers.py` finds every reader in the code and fails if one isn't in the tables below, or if a row's reader is gone. Run it again the day of the switch: pages change until then. 116 readers on Dec 30, with `one-place` in. 118 on Dec 31 on `cuts-january`: two rows went with the "PPG ahead of odds" mark, which came off the pages (N105, R52). 120 with the two closed lines on the player card (`shorter-pages`). 124 on `board-job` (four tests).

## The marks, tier lines, years and words: one line (Dec 30, branch `one-place`)
They are set once, in `model-facts.js`, for the original models and for 2.0. On the day: put `"two"` for `prospect`, `rookie`, `pick` and `season` in its `use` line, in the same commit as the files behind them. `young` stays `"one"` (gap 1).
`check_facts_pages.mjs` tries that on every run: no page error and no old mark, line or year left (it turns `young` too), and what a page shows when the file is blocked or yesterday's copy is still on the phone. `check_facts.py` reads the files the pages load against the set `use` names, so turning the line without the files fails, and so does the other way round, or a page that types in a copy.
What it does **not** do: sentences that say "any season so far" where 2.0 means the average of his best two (`best`, `years` are in the file; the sentences aren't written yet), the six gaps below, and the lines in `KEEP`, which stay as they are for the reason given there. Two sentences are known to need a new wording that day: the card's "Best season in 2027 or 2028: 15.1 PPG" (`y2ResTxt` in index.html), and Profile Buckets' tight ends, whose "Elite" column reads the odds of the second mark (17 today, 10 in 2.0's file) and has to read the top mark's (14) there.

## Built ahead on `switch-two` (Dec 31): what the line in model-facts.js now turns
With `use` still on "one" the pages read as they did. With `prospect`, `rookie`, `pick` and `season` on "two" every page below reads 2.0. Nothing here is live. Fable read it on Jan 1 2027 (check 28): safe as it sits with the line on "one", not ready to be turned, with a list of places where old numbers stood under new words. They're mended (below); the mends wait for Fable's second read.
| Gap | What was done | What is left |
|---|---|---|
| 1 | Second- and third-year men keep the old update, and the words say it answers the old question | Nothing |
| 2 | A big rookie season is no longer "100%, already hit". A rookie, and a second- or third-year man, shows his odds. 100% is left for one case: a man whose third season is over and who had a season at the mark in Year 2 or 3, which is what his own odds asked (backs 15+) | The owner's word (three young men drop a lot on Dec 31's files) |
| 3 | `data/two/pick-odds.json` from `build_pick_odds.py --two`, with its words | Made again with the class of 2024 in |
| 4 | No bar was moved. On Dec 31's files the young BUYs go from 8 to 7 (`movers.mjs`) | N85 graded again on held-out 2.0 odds (JANUARY_PLAN step 5) |
| 5 | `scripts/predraft/site_two.py` joins 2.0's odds to the old files' facts and counts seasons at each mark | Run after each rebuild, before the line is turned |
| 6 | The prospects on no board stay listed as Pending | Nothing |
- **The Hold card (N154) keeps its numbers.** It adds up expected hits. On 2.0 a rookie's odds move by 2.3 points (the middle man) and by 28 at most, and the card's own chance by 4.0 points at most, under the nearest 5 it is rounded to. So nothing is fitted again on the day; the card hasn't been tested on 2.0's odds, and N154 says so.
- **Sentences that describe an input.** "Early declare" follows the line (`prospect.early` in model-facts.js: "short college career" on 2.0, J107): index.html (How it works, the card's comps), prospects.html, bucket-explorer.html. The two history lines of Dec 3 stay as they were. "Every WR, RB, TE and QB drafted since 2011" stays true: the 11 fullbacks are listed, without odds (J109), and the backs' line says so.
- **What the sums add up (Jan 1).** A trade card's expected hits, the Finder and League's Young Core add rookies and picks (best two seasons averaged) to second- and third-year men (one season in Year 2 or 3: lab J88). The marks differ for backs, 14 and 15. The words beside each sum say so (`rookie.core` in model-facts.js). Putting everybody on one question needs 2.0 odds that move in Years 2 and 3, which J88 tried and which ordered receivers worse.
- **Mended on Jan 1 after Fable's check 28:** the "already hit" label at his own mark (it said 14+ for a back held to 15); a man with no row of odds keeps his draft-day odds; Scout's line says each rookie's years by what the edition holds (Week 17's was made on the old odds); a second-year man's table has both columns on the original models, without 2.0's tier; "(7+ games)" for a rookie, 8 for a quarterback; pick-odds, Rookies and late-back sentences take their classes from the files; `site_two.py` stops when a man with odds in the old file has none in 2.0's (only the 11 fullbacks and a held class may) and when the boards' places differ; `check_facts.py` fails when the line is turned with a class still held back; the slack in `check_tidy.mjs` is there only with the line on "two". Tests: `check_card.mjs` part `twosets` (6 of its 8 lines fail on the page before this), part `settled`, `test_site_two.py`.
- **The steps in order** are JANUARY_PLAN step 5: open the class in `seasons.py`, the model builders, `refit.py`, the pick odds, `prices.mjs board`, `site_two.py`, the line itself, `movers.mjs`, the checks.

## What the list showed: six things that aren't a swap of files
"One season at the mark" becomes "the best two seasons, averaged", and Years 2-3 become Years 2-4. Where the site only shows a number, it follows. Where it has a rule built on the number, it doesn't.

1. **Second- and third-year players have no 2.0 odds that move.** The old model keeps updating a man through his second and third seasons (`y2_stage2.py`: 73 in Year 2 and 63 in Year 3 today). Rookies 2.0 stops after his rookie year. JANUARY_PLAN had the old update on its "take off" list as replaced by 2.0. It isn't.
   **Settled Dec 30: the old update stays for those men,** and the page has to say that it answers the old question (one season at the mark in Years 2-3, backs 15+). Lab J88 (`scripts/backtests/y24_update/PLAN.md`) built the same thing for Years 2-4 and didn't pass: better odds, but it put receivers in a worse order than the old update does. So `y2_model.py`, `y2_stage2.py` and `rookie-y2.json` go on running after the switch.
2. **"Already hit" counts as 100%.** That was one season at the mark in Years 1-3. Under 2.0 a rookie season doesn't count (Years 2-4), and one season isn't enough. Proposed: no 100% for one season; his odds stay odds until two seasons average the mark. Trade cards, the Finder, League's young core and the BUY gate all read it. Owner's call, after Fable.
3. **The pick-odds table still counts "best season so far", backs at 15+.** Trade cards add picks and young players together. With 2.0 odds for the players and the old table for the picks, picks would look too good (one season at the mark is easier than two averaged). Rebuild `build_pick_odds.py` on the best two of Years 1-3 with 2.0's marks, in the same commit.
   R75 (classes from 2011) is due on it anyway.
   **Built Dec 30:** `build_pick_odds.py --two` (N297; test `tests/proj/test_pick_two.py`; the table is `pick_odds_two.txt`/`.json` here). Without `--two` it still writes today's live table to the digit. How much the old one flattered picks, superflex Hit: picks 1-4 83% and 67%, 5-8 54% and 33%, 9-12 54% and 29%, 13-18 33% and 17%, 19-24 28% and 17%, 3rd round 16% and 8%.
   Years 1-3 is what a prospect's number means; a rookie's means Years 2-4. The same picks counted on Years 2-4 (classes 2011-2022, before pooling): 62, 35, 33, 28, 18, 11 against 67, 33, 29, 18, 17, 8 on Years 1-3. Close, but for the early 2nd (72 men).
   Fable, Dec 30: sound. Years 1-3 is the right meaning for a pick (he isn't drafted yet); on a trade card an early-2nd pick will read about ten points under a rookie taken there (13 hits against 20 of 72 men): a small sample, the owner's call.
   `pick-odds.yml` on this branch already downloads from 2011 (`fetch_nflverse.py --from 2011`; the other two jobs that use it still start in 2015) and runs the test first.
   On the day: add `--two` (and `--last-class 2024` once the exam has been opened) to `pick-odds.yml`, press it, and change the words on the Trade Chart, the Draft Board and How it works ("2015-2023", "best completed season", backs 15+).
4. **Bars set on the old odds:** the young BUY (50%+, or Blue Chip / Cornerstone; N85), "PPG ahead of odds" (N105), the Finder's 50 and 30 steps, the Weekly Report's 10, 25 and 40 points. The two sets of odds aren't on one scale: before the draft 2.0 runs lower for backs, receivers and tight ends (its tier cuts are lower too), and for rookies it is about level.
   Counted on Dec 30's files: rookies of 2026 at 50%+, four on the old odds and five on 2.0 (Fernando Mendoza is the fifth); 2027 prospects in the tiers the young BUY takes, eight and ten. So little moves today, but N85 gets graded again on held-out 2.0 odds before any tag does. The rest: test or drop.
5. **2.0's prospect file lacks some facts:** seasons at each mark, board rank, height and weight, the forty flag, the comps' inputs. Keep the old files for facts and join 2.0's odds on by class, position and name (checked Dec 30: every man of 2011-2023, 2025 and 2026 in the old files is in 2.0's; since the mended inputs all but the 11 fullbacks, whom `live_on_b2s.py` leaves out). Backs need season counts at 14+.
6. **171 prospects of 2027 on no mock board** are listed as Pending today and aren't on 2.0. With the facts file kept, they can stay as Pending at no cost.

Also: Prospects 2.0 had no refresh job until Dec 31 (`prospects_v3/refresh_board.py`, a step in `wr-model.yml` on `board-job`: built, held with the rest). Prospects works the odds out itself at any pick (`beta-odds.js` on `draft-live`). **The Draft Board does so only for typed and real picks:** when the big board moves before the draft, its odds stay at the file's pick while the row's own "BB #N" moves (corrected Dec 30, Fable). So the refresh job
(JANUARY_PLAN step 5, item 7) has to land together with the Draft Board (item 5), and every other reader needs it anyway.

## What can stop it, and what the line alone doesn't do (added Jan 1, from Fable's check 28)
1. **The side-by-side (J85) comes first and can stop it:** `swap_check/lab.py --run january.txt`, once, after the refit. Its PLAN.md names five stops (2.0 in a worse order at a position, bands that miss, a man missing, and so on). If one fires the line isn't turned, and the owner decides with the stop in front of them.
2. **Two builds, not one.** The model files are built with the class of 2024 in (`seasons.py`, the builders, `refit.py`), then the pick odds (`--two --last-class 2024`), then `site_two.py`, then the line. A second `site_two.py` run after the line is turned has to write nothing new (`--check`).
3. **Run after the line is turned, before `push`:** `tests/predraft/test_site_two.py`, `check_facts.py`, `quick.py`, `check_card.mjs`, `check_prospects_beta.mjs`, `check_tidy.mjs`. The first of them also runs in `site-checks.yml` on `main`.
4. **Typed years that are still typed:** Profile Buckets' comps ("2011–2024", for which season counts run), the tight ends' elite line (2011–24), and the pick labs' printouts (`pick_odds_two.txt`, a copy of the Dec 30 run: the data file goes its own way after the first rebuild). Read them on the day.
5. **The Weekly Report.** The newest edition on file was made on the old odds. Scout says its years right; the page of that edition keeps its own words. The next edition (Week 1 of 2027) is made on 2.0.
6. **Paper:** NUMBERS rows N85, N154, N191, N297 and NOTES "Audit status" in the same commit as the line. Every page the line touches then waits for Gemini's confirmation (rule 7), and nothing goes to `main` until the owner types `push`.
- **A version on the file's tag (Jan 1, Fable's check 8).** `model-facts.js` loads without one, and GitHub Pages lets a browser keep a file for ten minutes: for that long a phone could read the new pages with the old `use` line. In the switch commit, put the day on the tag of all six pages, `<script src="./model-facts.js?v=20270115"></script>`: `check_facts.py` takes it, and fails when the pages don't all carry the same one.

## How to check it on the day
- `readers.py`: nothing unlisted. `readers.py words`: every line read, none left that says Year 2-3 or 15+ about a 2.0 number.
- One man of each kind on every page that shows him, against 2.0's file: a 2027 prospect, a 2026 rookie, a second-year man, a third-year man, a man who has already hit, a man with no model row. The same number everywhere, rounded the same way.
- The old and new page side by side, every changed number explained by one of the rows below.

## 1. The four doors in index.html (change these and the rest of the page follows)
| Reader | What it shows | After the switch |
|---|---|---|
| `index.html · MODEL_P` | Loads the four `predraft-*.json` files into `MODEL`: tier, odds, marks, seasons at each mark, board rank, comps' inputs | Odds, tiers, second-mark odds and marks from Prospects 2.0; the facts (board rank, size, season counts, comps' inputs) stay with the old files, because 2.0's file doesn't have them. Backs' mark 15 -> 14: `sc6` has no 14 for backs, so the counts are rebuilt (gap 5) |
| `index.html · (top) fetch(MF.file('rookie'), { cache: 'no-cache'` | Loads the Year 2-3 odds into `Y2IDX`, their track record by band, and each man's live Year 2 / Year 3 number | Rookies from Rookies 2.0 (Years 2-4, bands of its own). Men in Year 2 and 3: gap 1 |
| `index.html · pickHitOdds` | A rookie pick's Hit share at its slot | The pick-odds table on the same meaning of a hit: gap 3 |
| `index.html · sendDraftCtx` | Sends the Draft Board each man's value, odds, label and the pick-odds table | Label words; the board shows Prospects 2.0 for the class whatever this sends (branch `board-two`) |

## 2. In index.html: the numbers follow the doors, the rule or the words need work
| Reader | What it shows | After the switch |
|---|---|---|
| `index.html · lifeStage` | Which odds a man gets: before the NFL, Years 1-3, veteran, 'already hit' | Years 2-4 end a year later, and one season at the mark is no longer a hit: gap 2 |
| `index.html · youngOdds` | The one number everything below asks for | 'Already hit = 100%': gap 2. Labels |
| `index.html · y2By` | Finds his Year 2-3 row by name | Follows |
| `index.html · yk` | Which set a man's odds go by, for the words beside them: a rookie's, or a second- or third-year man's | Follows: both sets of words are in `model-facts.js` |
| `index.html · ySeasons` | The calendar years those odds are about: "2027 or 2028" | Follows: Years 2-4 give three years, from `model-facts.js` |
| `index.html · modelRow` | Finds his prospect row by name | Follows |
| `index.html · y2Live` | Tooltip: this season's points a game behind the live odds | Gap 1; words |
| `index.html · y2HitTxt` | Card: 'Had a 14+ season in Year 2' | Gap 2; words |
| `index.html · careerBadge` | '7x 14+' and the pre-draft tier in its tooltip | Backs 15 -> 14 (gap 5) |
| `index.html · modelBar` | Card: his tier's past hits, starters, busts | Track record from 2.0's own matrix, best two of Years 1-3 |
| `index.html · modelBadge` | 'Pre-draft: Cornerstone, 64%' | Words |
| `index.html · bucketBar` | Card: tier bar, live odds, comps link | Words |
| `index.html · bucketBadge` | The badge on the Trade Chart, League, Scout and trade cards | Words |
| `index.html · pmnPriorTable` | Card, Outlook: odds before the draft beside now | Both columns then mean different years (Years 1-3, Years 2-4): show 2.0's own draft-day Years 2-4 number (`dd`) as 'before' |
| `index.html · pmnTrackLine` | Card: how past rookies at his odds did | From Rookies 2.0's bands |
| `index.html · pmnCurvePanel` | Card: his weekly odds curve | 2.0's weekly odds start at Game 1, the old ones at Game 4. The forty note: rebuild after the forty flags are mended |
| `index.html · pmnLivePanel` | Card: a second- or third-year man's live odds | Gap 1 |
| `index.html · pmnLadderPanel` | Card: seasons at each PPG level | Marks and counts for backs (gap 5) |
| `index.html · pmnRecLine` | Card, Outlook: the closed line over that panel ("2× 14+ in 2023–2025") | The same counts, so with it: marks and counts for backs (gap 5). A rookie's "counts from March" line reads the file's own year |
| `index.html · modelTierStats` | Card: his tier's row from Profile Buckets | From 2.0's matrix |
| `index.html · pmnTierPanel` | Card: tier table | 2.0's cuts (receivers 35 / 20 / 10 / 5, tight ends 25 / 12.5 / 5) |
| `index.html · pmnTierLine` | Card, Outlook: the closed line over it, his draft-day tier and odds | Follows. Words: "to hit 14+" becomes "to average 14+ in his best two", as in the panel |
| `index.html · pmnCompsPanel` | Card: three closest past prospects | Stays on the facts; already shows best two of Years 1-3. Mark for backs |
| `index.html · pmnPickOdds` | A pick's card: Hit / Starter / Bust | Gap 3 |
| `index.html · renderPickOddsGraph` | Pick odds chart | Gap 3 |
| `index.html · pickOddsRow` | A pick's row in that table | Gap 3 |
| `index.html · strategyTagMap` | Contender / Rebuilder tags: a young BUY needs 50%+ odds, or Blue Chip / Cornerstone before 2 games (N85) | Gap 4: the bar was graded on the old odds. No tag moves until it is graded again |
| `index.html · sideModelStats` | Trade card: young core, expected hits | Picks and players have to mean the same thing by a hit: gaps 2, 3 |
| `index.html · getLeaguePartnerProfiles` | League: young core by team | The same |
| `index.html · ideaHit` | Trade Finder: expected hits, and the '50% / 30%' steps under Chance at a Hit | The same; the two steps were set on the old odds |
| `index.html · renderTradeTake` | 'Would you take it?': odds bits, his price against his odds, the Hold card's similar trades | The Hold card adds up Year 2-3 odds: refit in the same commit (JANUARY_PLAN step 5.6) |
| `index.html · priceTag` | 'Priced high / low' among this season's rookies | Percentiles, so it follows. Its cuts are untested either way |
| `index.html · buildAiPrompt` | The text to paste into an AI | Words |
| `index.html · abGradeHtml` | How it works, Report card: how the odds did on past classes | Follows: the grade is worked out from the file the page loads |
| `index.html · abProsGrade` | How it works, Report card: the prospect models against draft order | Graded on 2.0's label, or it would grade the new odds on the old question |
| `index.html · renderScout` | Scout: the young players' odds moves, badges | Words; the list comes from the Weekly Report |
| `index.html · renderY2` | The Rookies tab's original view | Goes. Rookies 2.0 is the tab; the switch between the two views goes with it |
| `index.html · openModelCard` | Opens a card for a man without a value | Words; the 171 prospects on no mock board: gap 6 |
| `index.html · pmnHeaderHtml` | Card header: his tier | Words |

## 3. In index.html: nothing to do beyond the doors
| Reader | What it shows | After the switch |
|---|---|---|
| `index.html · renderAbout` | How it works: which draft classes the Rookies 2.0 odds were fit on, read from the file | Follows |
| `index.html · youngCond` | Another name for youngScore | Follows |
| `index.html · youngScore` | His place among young men at his position (0-100) | Follows: places, not odds |
| `index.html · ensureYoungCache` | The pool behind it | Follows |
| `index.html · pickYoungScore` | A pick's place on that scale | Follows gap 3 |
| `index.html · posValuePct` | His value's place among them | Follows |
| `index.html · ageTableOff` | Hides the age table beside live odds | Follows; ends a year later with gap 2 |
| `index.html · priceChip` | The chip for priceTag | Follows |
| `index.html · rookieYrOf` | His draft year | Stays: a fact |
| `index.html · playerByRef` | Finds a man by name and class | Stays: a fact |
| `index.html · pmOwnCard` | A retired man's own card | Stays: a fact |
| `index.html · statsGidOf` | His stats ID | Stays: a fact, but it is read from `rookie-y2.json`: carry `gid` over or keep the file |
| `index.html · pmnModel` | Row for the card | Follows |
| `index.html · valuedElsewhere` | The same man under another value | Stays: a fact |
| `index.html · renderPmStats` | Card, Stats | Follows |
| `index.html · renderPlayerModal` | The card's frame | Follows |
| `index.html · renderPmNl` | The card's frame, new layout | Follows |
| `index.html · rosterRoom` | Who counts as a rookie for roster room | Stays: a fact |
| `index.html · renderChart` | Trade Chart's odds column | Follows; header tooltip words |
| `index.html · renderSideAssets` | Trade Calc's players | Follows |
| `index.html · renderTradeAnalysis` | Trade Calc's model read | Follows; tooltip words |
| `index.html · ideaRev` | When a kept verdict is worked out again | Follows |
| `index.html · renderTradeIdeas` | Trade Finder | Follows |
| `index.html · renderLeague` | League | Follows; header tooltip words |

## 4. The other pages
| Reader | What it shows | After the switch |
|---|---|---|
| `index.html` | The page as a file | All of the above, plus the words: `readers.py words` lists the lines |
| `prospects.html` | The Prospects page: the original list, and the 2.0 view beside it | 2.0 becomes the page, as cards (`prospect-cards`, Dec 31, the owner's choice); the switch between the two goes. The 2028 watch list stays (it is about being drafted, not hitting) |
| `bucket-explorer.html` | Profile Buckets: tiers (as cards on `bucket-cards`, Jan 1 2027, the owner's choice: merge it into the switch once Fable has read it), players, Compare, closest profiles, live odds | Its own loader: the same join as door one; tiers and records from 2.0; `renderY2`'s odds in Compare and the player window |
| `model-facts.js` | Names the files behind each set | The `use` line: the switch itself |
| `rookies-beta.html` | Rookies 2.0 | Becomes the Rookies tab; names the old files only in its words on the other odds |
| `report.html` | The Weekly Report's page | Follows: loads the set in use |
| `draft-board.html` | Draft Board: tier, hit %, two sorts, tier runout; the board rank everyone shares | Built on `board-two`: 2.0 for the class (see there). The list as cards or rows with both odds is on `board-look` (Jan 1 2027): merge it into the switch once Fable has read it. The board rank stays. **When `board-two` merges, `readers.py` fails on this file: its `predraft-b2s.json` reader is gone. Edit the row then** |
| `draft-board.html` · men who have played | Hit % of a man with 2+ NFL games (the hub's Year 2-3 odds), printed beside one fixed mark (`HIT_MARK`, backs 15+) | The hub sends 2.0 odds then, so the mark has to come with each number (backs 14+), and the note under the list ("Year 2-3 odds ... one season at the mark (RB 15+)") changes with it |
| `draft-board.html` · the pick bars' key | "RB 15+", "one season being enough", "2015-23 classes" beside the bars from the pick-odds table | The words of the `--two` table, in the same commit: gap 3 |

## 5. Jobs and scripts
| Reader | What it shows | After the switch |
|---|---|---|
| `.github/workflows/wr-model.yml` | Daily: boards, the four old models, best-two projection, Year 2-3 odds | Keeps the boards and the facts; adds Prospects 2.0's rebuild (it has no job); **from March 1 it refits the old models with the class of 2024 by itself** |
| `.github/workflows/stats-refresh.yml` | Tuesday: stats, Year 2-3 odds, log, report, Rookies 2.0 (a separate job) | Rookies 2.0 has to run before the report and the page checks, not after |
| `.github/workflows/proj-refresh.yml` | Game days: projections and the Year 2-3 odds | Drop or keep with gap 1 |
| `.github/workflows/build-predraft-data.yml` | February and May: the college data | Stays |
| `.github/workflows/pick-odds.yml` | The pick-odds table | Gap 3 |
| `.github/workflows/site-checks.yml` | The checks | Paths and steps |
| `scripts/predraft/build.py` | College data set | Stays |
| `scripts/predraft/wr_model.py` | Old receiver model and its facts | Facts stay; odds kept one offseason so the switch can be undone |
| `scripts/predraft/rbte_model.py` | Old back and tight end models | The same |
| `scripts/predraft/qb_model.py` | Old quarterback model | The same model on both pages |
| `scripts/predraft/site_two.py` | Joins 2.0's odds to the old files' facts: `data/two/` | Runs after every rebuild |
| `scripts/model_facts.py` | Reads model-facts.js for the Python builders | Follows |
| `scripts/predraft/b2s_proj.py` | Projected best two | 2.0's own replaces it: `pb`, and for quarterbacks `pl` and `pi` (J130, N321). How it works says so once the switch is on |
| `scripts/predraft/fetch_board.py` | The consensus board | Stays |
| `scripts/predraft/sync_boards.py` | One board rank for every page | Stays |
| `scripts/predraft/seasons.py` | The dates both 2.0 builds and the draft list go by (N318) | The one file to edit in January (JANUARY_PLAN step 5) |
| `scripts/predraft/refit.py` | Builds both 2.0 models and the draft list again | Run in January; reads the old rookie file only to compare games |
| `scripts/predraft/snapshot_predraft.py` | Saves the class as it stood before the draft | Saves 2.0's odds too since Dec 31 (`two`; `board-job`) |
| `scripts/snapshot_class.py` | The class's snapshot at the draft | The same |
| `scripts/y2/y2_model.py` | The old Year 2-3 odds | Gap 1; kept one offseason |
| `scripts/y2/y2_stage2.py` | Second- and third-year men, week by week | Gap 1 |
| `scripts/y2/log_y2.py` | Weekly log of every young man's odds and price | Log 2.0's, with the version beside each row |
| `scripts/refresh/weekly_state.py` | Decides whether Tuesday's job still has work, from the Year 2-3 file's week | Read Rookies 2.0's `through`, or the job stops or never stops |
| `scripts/log/card_log.mjs` | Logs trade cards; waits for these files to load | File names |
| `scripts/report/build_report.py` | Weekly Report: rookies up or down 10+ points, second- and third-year men 25+ | The cuts were set on the old odds; second- and third-year men: gap 1 |

## 6. Tests that name the old files
| Reader | What it shows | After the switch |
|---|---|---|
| `tests/predraft/check_combine_join.py` |  | Follow their page |
| `tests/predraft/test_fetch_board.py` |  | Follow their page |
| `tests/predraft/test_refresh_board.py` |  | Follow their page |
| `tests/predraft/test_site_two.py` |  | Holds `data/two/` to the files it is made from |
| `tests/site/facts.mjs` |  | Gives the checks the set in use |
| `tests/predraft/test_snapshot.py` |  | Follow their page |
| `tests/site/prices.mjs` | The board the four draft checks run on after the draft | `prices.mjs board` once the files are rebuilt |
| `tests/site/check_prices.mjs` |  | Follow their page |
| `tests/proj/test_j7_lab.py` |  | Follow their page |
| `tests/proj/test_jan_labs.py` |  | Follow their page |
| `tests/proj/test_refit.py` |  | Follow their page |
| `tests/refresh/check_late_game.py` |  | Follow their page |
| `tests/site/check_buckets.mjs` |  | Follow their page |
| `tests/site/check_card.mjs` |  | Follow their page |
| `tests/site/check_data.py` |  | Follow their page |
| `tests/site/check_draft_board.mjs` |  | Follow their page |
| `tests/site/check_draft_night.mjs` |  | Follow their page |
| `tests/site/check_facts.py` |  | `data()` compares the files the pages load with the set `use` names, and 2.0's own with set "two". On the day its paths change with the pages' |
| `tests/site/check_ktc_names.mjs` |  | Follow their page |
| `tests/site/check_moments.mjs` |  | Follow their page |
| `tests/site/check_new_year.mjs` |  | Follow their page |
| `tests/site/dates.mjs` |  | Reads `seasons.py` for the two 2.0 checks |
| `tests/site/check_pick_pooled.mjs` |  | Follow their page |
| `tests/site/check_postdraft.py` |  | Follow their page |
| `tests/site/check_prospects.mjs` |  | Follow their page |
| `tests/site/check_prospects_beta.mjs` |  | Follow their page |
| `tests/site/check_rookies.mjs` |  | Follow their page |
| `tests/site/check_rookies_beta.mjs` |  | Follow their page |
| `tests/site/check_rookies_refresh.py` |  | Follow their page |
| `tests/site/check_site.mjs` |  | Follow their page |
| `tests/site/check_watch_2028.mjs` |  | Follow their page |
| `tests/site/check_y2_rules.py` |  | Follow their page |
| `tests/site/fixtures/make_postdraft.py` |  | Follow their page |
| `tests/site/moments.mjs` |  | Follow their page |

## Where I'd look hardest for my own error
1. **A number typed into words** isn't a reader. `words` finds the names of the old models, not a bare "15+" in every sentence.
2. **A page that reads through another page** (the Draft Board takes values from the hub) shows up once, at the sender.
3. **The list says what each place does from reading its code, not from running it.** Fable reads it with the plan.
4. **Other branches** (`calc-january-3`, `scout-january`, `lineups-all`) may add readers: run it after each merge.
