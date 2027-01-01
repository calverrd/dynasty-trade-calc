# Moving the redraft and keeper pages in (ONE_SITE_PLAN.md, step 1)

A rehearsal, Dec 31 2026, on the branch `one-site`. Nothing of it is on the site, and nothing goes there before Week 18 ends. The day it is done for real, `move_in.py` is run again on that day's version of
the redraft site. A changed line it has to edit, a new or changed job, a file that is gone, and any new mention of a shared file, a finished season or a script that stayed behind stop it (`LEFT` holds the mentions that were
looked at). What it can't see: a new file that reaches a shared one by an address put together some other way. `check_redraft.mjs` opens every tab for that, and the first real run of each job is the proof for the scripts.

| File | What it does |
| --- | --- |
| `move_in.py REPO REF` | makes `redraft/` new from the version named, with every edit that needs, and its five workflow files. `--selftest`: 44 checks on it |
| `add/where.mjs` | goes along as `redraft/where.mjs`: where a file lies, for everything outside a browser |
| `add/workflows/` | the folder's jobs, written for this repo's clock |
| `numbers.py` | the folder's hand-set numbers with the words beside them, for their rows in NUMBERS.md |
| `../../tests/site/check_shared.mjs` | the 24 fields the folder reads from the six shared files, and every column of a finished season: still there, by name. In the daily redraft job, the daily site checks and on a push |
| `../../tests/site/test_redraft_build.py` | the folder's daily build asks FantasyCalc at most every three hours, whatever starts it |
| `../../tests/site/check_redraft.mjs` | serves the whole repo and opens every tab: each file asked for is there, in its place, and exists once |

## What is shared

Read from this repo's `data/`: the weekly projections, betting lines, stadiums, weather effects, names, depth charts and finished seasons. Ours hold everything the redraft site's own copies do.

**Two of the plan's nine files stay the folder's own:** the season being played and the list of seasons. Ours are made on Tuesdays and Wednesdays, its own every morning, and Buy & Sell, the Waiver Wire and its
Stats page live on them. `depth.json` stays too (ours lies in the root and has another shape).

**Not asked for twice any more:** FantasyCalc's six dynasty lists (the Keepers tab's next-year values) come from `data/fc`. Its redraft lists are still asked for here: they carry the draft prices, which ours don't
have. Sleeper's player list is downloaded once in the redraft job, not twice. Over the whole repo several jobs still download it on the same day (values, projections, news, this one); one download shared by all
of them is a job for later.

**Step 0 (the redraft site catches up with our models) mostly falls away:** its pages read our projections from the first day. On Dec 31, 2026 its own copy was an older build of the same numbers: for players at
5 points or more, 0.11 points apart on average, 0.96 at most.

## What was checked

- **The same numbers on every tab.** The folder's own season check writes down every tab's words at 69 moments of a season, with 54 kinds of missing or old data and 14 of them at phone width. The old address
  with this repo's shared files, and the folder in its new place: 2,641 views in 139 cases, 2.7 million words, none different (Dec 31). The one line of the check's 17,300 that failed at both addresses was the check's own fault, mended Jan 1
  (`espn-no-bye-rows`, the Trade Calc's lineup total; an old one).
- Its offline checks (24 files) pass here as at the old address. (`check_moments_engine.mjs` failed 4 of 132 at both until Jan 1: it stood on today's file's week.)
- Its page checks pass here: shell 254, Pre-Season 212, Weather 113, keeper and value audit 95, draft 94, the guide 201 in four parts, Stats 30.
- `check_redraft.mjs`, and five breaks on purpose, each caught.
- `check_clock.py` with 15 jobs instead of 12. At worst a tick makes 35 calls of 10 seconds, so the clock's own limit went from 5 to 6 minutes. A small fault in its report turned up and is mended: a line that
  rests on some weekdays had its next run, days later, counted as the same work done twice.

## The look (step 1b, drawn ahead of time Dec 31)

The owner, Dec 30: "the ui will need to be update to obsidian glass, just replace the blue from the dynasty ui with orange" and "only orange obsidian for the redraft/keeper. keep blue for dynasty."

- `add/obsidian.css` is one more sheet after that site's `glass.css`. Colours, corners and room only: no order, word or number changes. `?glass=0` in an address takes it off for that visit, as before.
- It follows DESIGN.md section 3 with orange where the dynasty pages have blue. One of several to pick from is a strip with a lit block, never orange. The button that does the main thing is orange. **Yours**
  is orange words or an orange tint, on every tab (it was sky blue on five of them).
- Two marks that were blue on the dynasty page and had become orange are violet: ages 25 to 27 and the second tier line on the Usage Chart. A receiver's mark in the Weekly Report is sky again, as everywhere else.
- **Light or dark** follows the dynasty pages' own switch, or the device when that says "system". Until now these pages were always light. That is my recommendation; the redraft site's January list calls dark mode the owner's pick.
- `add/check_look.mjs` (its own job in `redraft-checks.yml`): 17 views, light and dark, 390 and 1280, and dark at 360. Every word at 4.5 to 1 (3 to 1 if it's big), nothing wider than the screen, orange only on a button that
  does something, the picked one lit, the switch heard by an open page and the page in its frame. Since Jan 1 also: with the look on, the same words are there as without it, in the same green, red, amber or violet, and what is
  yours has its orange ring or row (your own card on the Keepers tab and your match on This week had lost theirs; mended). 22 breaks on purpose, each caught.
- **No word moved:** 2,505 views in 139 cases have the same words before and after the look, and the Pre-Season tab's 136 differ only by the guide's shorter page (4 of them read on the same version: the same).
- Mended on the way: with "Last 4 games" open the Weekly Report was 16 pixels wider than a 360 pixel phone, before the look too.
- **Safari's engine has drawn it (Dec 31, WebKit 27.2 on a Mac):** `check_look.mjs` with `ENGINE=webkit` passes at 390 dark and light and at 1280 light. It found one thing: a plain drop-down menu there is 22 pixels high whatever height it is
  given, so every menu now draws its own arrow, and the check asks for it. A real iPhone hasn't been tried.
- **The owner, Dec 31: "I like the new redraft glass".** It stays, and is part of `one-site` from here on.
- **New since then (Dec 31):** the Keepers tab and the Trade Calc's Keeper side (`redraft/docs/reports/keeper-calc.md`), so those two do have new words. The check found the kicker's and the defense's marks drawn as tall ovals on the Keepers tab; mended.
- **Read by Fable on Jan 1 2027** (check 32): two faults its check missed are caught now. Not read by Fable: `check_moments`, Safari's engine and the frames' colours.

## One rest-of-season number (branch `one-engine`, Jan 1 2027)

The owner, Jan 1, on the experts' rest-of-season ranks: "Use the experts rest of season ranks but keep them private in the repo."

- Both sites read `redraft/data/projections_ros.json`, made every morning by `redraft/scripts/proj/build_ros.py`. The dynasty page's own Tuesday build and `data/ros.json` are gone. `scripts/proj/ros_model.py` and `ros_coef.json`
  stay: the labs run on them.
- **The ranks are never saved.** They are downloaded into a temporary folder and go with it. `redraft/tests/proj/check_ros_output.py` runs before the daily commit and refuses the file if it holds any field that isn't on its list.
- New in the file, for the dynasty page: `well` (his chance with no tag), `miss` (games in a row missed), `tag` and `old` (the tag the number was made with, and whether it is about a game already played), and `returns` (how often
  ruled-out and IR players were back, by game).
- Two mends the dynasty build had and this one didn't came over with it: a man who changed teams (J30), and the steadier chance to play (J31). Against the morning's own file they move the chance to play by 1.5 points on average, 12.2 at most.
- **Order on the day:** the 2.0 switch, the move-in, then `one-engine`, then the daily redraft job **right away**: the page needs the new fields, and the move-in puts the old address's file in. Without them the Cheat Sheet says the
  rest-of-season numbers aren't available.

## Still to do on the day

- **The forecast before kickoffs (the owner's call, not made):** a refresh an hour before each group of games would also freshen the weather in `data/proj.json`, which the dynasty Proj reads. Recommended: yes, both get it.
  Until then it is off: `FORECAST: "no"` in `redraft-refresh.yml` (and in `add/workflows/`); Sleeper's numbers are refreshed either way. **A yes takes one more thing:** the dynasty scorecard grades the weather of the last projection run
  before kickoff (`scripts/proj/scorecard.py`, the snapshots' `wx`), not the one this refresh put on the page, so the refresh has to write a snapshot of its own, or the scorecard has to say so. The refresh's first run in a season comes
  months after the move: watch it in Week 1.
- **Names:** the private names and privacy scans are run over everything that comes in, before the first push (the move takes one typed-in name out of `legacy/keeper.html` by itself, and stops on a name typed in one of the plain ways: compared, in a list, as a pattern, in a constant, a switch, or as a Sleeper number of 17 to 19 digits. That is a net with holes, as is its list of files: an address built letter by letter, or a folder read whole, goes through. The private scan, which looks for names and for such numbers in every commit, is the real guard).
- **One new commit:** the folder goes to `main` as one fresh commit (`git merge --squash`), not as this branch's history: two early commits of the rehearsal still hold that name. The old address shows it too, until it sends people on.
- **A list to read:** `move_in.py` stops when a line that names a shared file, a season's file or a left-behind script is new or reads otherwise (`LEFT`). `--left` prints every such line: read the new ones, then put the list in.
- **Two small things kept as the old address has them:** of the waiting data runs only the newest is kept, and a second run within three hours of one that partly failed asks the markets nothing and is green.
- **Two weeks of two sets of jobs:** until the old address sends people on, its jobs and ours both ask Sleeper for the player list and FantasyCalc for its redraft lists once a day. Switch the old ones off on the day ours have run once.
- **A red daily run is tried a second time** by GitHub's own late start, hours later (at the old address it waited for the next morning). That heals a download that failed; it asks Sleeper for the player list again, and FantasyCalc only when
  three hours have gone by. The three jobs that write in the folder wait for each other, as they did at the old address.
- Its hand-set numbers get rows in NUMBERS.md (`numbers.py`; 45 of 207 have no word beside them, about half of those are scoring tables and labels). Numbers typed straight into a formula have to be read for.
- The windows that start before 2011 (the plan names three) are run again from 2011.
- Its pages get rows in NOTES "Audit status", then Fable, then Gemini, page by page.
- One ESPN league opened after the move: the go-between answers only to the site's address, which stays the same.
- The old address sends people on (step 3), after two weeks of the weekly copies being made here.

## Where I'd look hardest for my own error

- **A script that reads a shared file by a path I didn't find.** The jobs' scripts were run on made-up data by their own tests, not once with the network. The first real run of each job is the proof.
- **Timing.** The redraft job runs at 09:17 UTC, before the values update at 11:17, so the Keepers tab's dynasty values are a day old where they were fresh. Depth charts and names are made fresh for the job's own steps
  and thrown away after, so the pages show ours, made later that morning.
- **At a season's turn** the job takes the folder's own copy of the season just finished away, once ours is there, and the pages read ours from then on (tried by hand on a made-up 2027, not by a real run).
