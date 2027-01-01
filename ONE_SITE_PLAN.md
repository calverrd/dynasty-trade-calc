# One site: folding the redraft / keeper site into this one

**Status:** version 3, Dec 30 2026: the owner has answered all four calls (at the end), and two things are new, the look and the draft guide. Version 2 had Fable's ten points in and was confirmed; version
3's new parts were read by Fable the same day, seven points, all in (listed at the end). Nothing goes live on either site before Week 18 ends (Jan 10 2027); work that changes nothing live may start now ("start whenever we are ready").
**The move has been rehearsed (Dec 31, branch `one-site`):** see "The rehearsal" below. Nothing of it is on either site.
**Read from:** this repo's `lineups-all` branch (off main d8cecb12) and `redraft-trade-calc` main of Dec 30 2026. It builds on that repo's `docs/one-engine-plan.md` (Dec 24, confirmed by Gemini, three calls
made by the owner), called "the Dec 24 plan" here.

## What the owner asked for (Dec 29 2026)

"There is a separate redraft/keeper website. I'd like that to get folded into the website somehow … Ideally, they'd both get run off of the same engine just optimized for league settings (projections, waivers,
scout, stats, my team, league, etc)." A Trade Calc that can trade draft picks and keep players; no Models tab but a Draft tab, "an updated redraft/keeper board that would sync keepers and show optimized redraft
strategy"; a pre-season tab with "targets, avoids, and dart throws".

The Dec 24 plan kept two sites with one engine and a Dynasty | Redraft switch. This is a step further: one site.

## The idea in short

1. **The redraft site's pages move into this repo as they are**, in a folder of their own (`redraft/`), and read the same data files as the dynasty pages.
2. **You see one site:** one address, one menu, one list of leagues. The league you open decides the tabs: a dynasty league gets today's, a redraft or keeper league gets the redraft ones. Sleeper says which kind a
   league is (`settings.type`: 0 redraft, 1 keeper, 2 dynasty).
3. **Not a rewrite.** The dynasty page is one file of 16,360 lines; the redraft site is about 40 small files with its own tests. Pouring one into the other would risk both for nothing a visitor can see.

**Why one repo is easier than the Dec 24 plan's two:** its biggest step was a way to copy data from one repo to the other safely (time checks, retries, hashes, a last good copy). In one repo there is nothing to copy.
The projections, box scores, lines, stadiums, names and injuries are built once and both sets of pages read them.

## What is there already

| The owner wants | On the redraft site today | Missing |
| --- | --- | --- |
| The same engine | Copies of our projections, kicker and D/ST numbers, Schedule Edge and usage score. They drift: of the 22 files in its `scripts/proj`, 12 are the same as ours, 6 differ and 4 exist only there | One copy (steps 1 and 4) |
| Trade Calc with picks and keepers | Redraft: players only. Keeper: next year's picks or auction dollars, and what keeping a player saves | Trading this year's picks before a redraft league's draft. Built Dec 31, held on `one-site`: the weeks between a keeper league's renewal and its draft, picks priced at their own spot, auction prices, next season's order, a player's season counted by the weeks left (J123), Find a trade with next season's picks or dollars in it, the playoff odds before and after a trade |
| My Team | League tab: standings, playoff odds, best lineup, power ranking | My Players, and the box over all your leagues, for these leagues too. (The owner, Dec 31, an idea for later: a trophy case, every league through the years and whether they finished in the top 3) |
| Scout and waivers | Waiver Wire; Buy & Sell | Nothing until tested. Held on `one-site` since Dec 31: no bid beside a player any more (J126 failed it), a table of what other leagues paid in its place |
| A Draft tab that syncs keepers | A live board for snake and auction drafts, with the Keepers tab's keepers placed at their cost, and the odds a player is still there at your pick | Strategy for your next pick, on the board itself; auction prices for superflex and keeper leagues (tested Dec 24, passed, not built) |
| A pre-season tab: targets, avoids, dart throws | All three, with an 11-season record on the page | See "One thing to fix" |

**One thing to fix there.** By that page's own record (2016-2026, each season called from earlier ones): Targets beat their price 58% of the time and Avoids fell short of theirs 61%. Dart throws gave a weekly
starter's points 24% of the time; the next players by draft position did so 25% of the time. So the dart throws have shown nothing yet. They need a better idea with a filed test, or a plain sentence saying so.

## Steps

Each step: a change report, Fable, Gemini, the owner's `push`. Steps 1 to 4 move code and change no number. Step 0 does change the redraft site's numbers, to ours. New numbers come one at a time, each with its own
filed test.

| # | What | Done when | Size |
| --- | --- | --- | --- |
| 0 | **The redraft site catches up** with our models (its branch `dec24-same-numbers`, or our files fresh), after Week 18. Its January list first: what is dropped, what waits | 0 differences in projections, role forecast and score on one frozen set of files, and on a second set from another week | Medium |
| 1 | **It moves in.** Its pages, code, tests and jobs come here. The nine data files both have (projections, lines, stadiums, weather effects, names, depth chart, two seasons of box scores and their list) are read from ours; its own stay beside its pages. Its three timed jobs join the clock. See "What step 1 has to bring along" | Every number on every tab is the same as at the old address, on one frozen set of files; its own 24 check steps, season moments included, pass here; the list below is done; Gemini has confirmed the pages here | Large |
| 1b | **The look: Obsidian Glass in orange** on every redraft and keeper page, dynasty untouched. See "The look" | The dynasty pages are the same, mark for mark; every word reads at 4.5 to 1, light and dark; no number, order or row moves; the redraft site's own 24 check steps still pass; Gemini has confirmed it | Medium |
| G | **The draft guide** (see its section). Its tests run beside the steps from Dec 30 on; what a visitor sees goes in after step 1, in the moved-in Pre-Season tab | Every list, tier line, round plan and "what would change the call" has a filed test and a NUMBERS row, or is shown as plain facts; every list is dated and saved from the first day of June; the page says which record belongs to which list; Fable, Gemini | Large, ready by July 1 |
| 2 | **One menu and one league list.** + League takes every kind of league, and Sleeper's type picks the tabs. ESPN leagues stay possible on the redraft side. Both sites live at the same web address, so they share the browser's storage, but each saves its leagues under names of its own (`rtc_`, `dtc_`, `dtv_`): the first visit reads both lists and makes one | Add, open, renew and remove one league of each kind, at 1280, 390 and 360 wide, with storage on and off; a browser with leagues saved on both old sites keeps all of them, once each | Medium |
| 3 | **The old address sends people on**, to the same tab. The old repo's pages become one that sends you on, and its three timed jobs are switched off, once the copies they keep (below) have been made here for two weeks. The rest of it stays as the archive | Every old link lands on its new page; no job runs there; no week is missing from the copies | Small |
| 4 | **One copy of the page formulas** (the Dec 24 plan's step 3), in files that both sets of pages load. This is the "same engine" the owner asked for: the copies have drifted already (6 of 22 files), so it isn't optional. **Two places where one copy is better than the other (Jan 1 2027, branch `switch-two`):** playoff odds take the redraft formula, and with it this year's firsts are priced by a team's chance at every spot, a 1.01 at its real price, not at today's place (J152: 20% closer after Weeks 4 to 12, 7% after Weeks 1 to 3, 1,127 finished league seasons not read before; it takes the place of J146), and a trade counts in full, not at 0.57 (J148; done on the redraft branch). The odds and the trade held when asked again on 1,179 finished league seasons not read before (J149: the odds 1.2% better, 5 of 5 seasons; a projected point gained by trade brought about a point, 1.10. The League tab was fed points there; live it is fed market prices, not tested); the rest-of-season number would take the redraft site's morning file, which hears the experts' season-long ranks (J142: 3 to 4% closer on a Tuesday, 4 to 5% by the weekend, over 2021-2025; 2% and 3% in 2025). **Owner, Jan 1 2027: yes to both**, the ranks "but keep them private in the repo" (on Dec 18 they had set that feed as comparison only on the dynasty pages). **The rest-of-season half is built (branch `one-engine`, off `one-site` with the January switch in it):** the dynasty Cheat Sheet, My Players and player card read the folder's morning file, the old Tuesday build and data/ros.json are gone, and the daily job refuses a file with a field it doesn't know, so no rank can be saved. **The picks (branch `first-by-chance`) and the League tab's odds (`league-odds`) are built too**, for September 2027. J158 let the picks into leagues of 15 to 32 teams and leagues with divisions, and showed that a division league's bracket goes to the division winners first (right in 92% of 955 league seasons, the overall table in 80%); the redraft engine still goes by the overall table and gets the same rule on its own branch | 0 differences, counted as that plan says, but for those two | Large |
| 5 | **My Players and the all-leagues box for every kind of league**, with redraft values in place of dynasty ones. Written once, in a file of its own that both sets of pages load, so it comes after step 4 | Each number worked out a second way, as `check_mine.mjs` does now | Medium |
| 6 | **The new things**, one at a time with a filed test: strategy on the draft board, this year's picks in the Trade Calc, dart throws | Its own pass rule | Each on its own |

**What step 1 has to bring along**

- **Hand-set numbers.** The redraft repo has no NUMBERS.md. Every number someone chose there gets its comment and a row in ours, or a place on the rework list.
- **The 2011 floor.** Its tests name windows that start before it: the pre-season page's 2009-2025 seasons, the kicker fit on 2000-2025 (graded on 2004-2025), the late-news line for kickers from 2004. Each is run again
  from 2011. An earlier season may only feed a 2011-or-later row or be shown as history, as our own rule 5 says.
- **What its jobs keep.** Once a week they save Sleeper's projections for the weeks ahead and FantasyCalc's redraft values, which its tests are graded on. The old copies come along and the jobs here go on with them.
- **The jobs.** Each needs what every job here needs for the clock (`check_clock.py` fails without it), its calls counted against its time limit, and the same three tries at saving when two jobs finish at once.
  Its in-season refresh has eleven cron lines, on top of our own.
- **What comes in** is scanned for league IDs, trade IDs, names and e-mail addresses first, history included if the history comes along.
- **Audit status.** Its pages get rows in ours. Moved isn't confirmed: Gemini reads each here once, as for any other page.
- **ESPN leagues** come through a small go-between of ours that answers only to the site's address. The address stays the same, so it should go on working; one league opened after the move shows it.

## The rehearsal (Dec 31 2026, branch `one-site`; not read by the checker yet)

`scripts/onesite/move_in.py` makes the folder from any version of the redraft site, so step 1 can be done again on the day in a minute, from that day's version; `scripts/onesite/README.md` there has the details. What it
changes in this plan:

- **Seven shared files, not nine.** The season being played and the list of seasons stay the folder's own: ours are made on Tuesdays and Wednesdays, its own every morning, and Buy & Sell, the Waiver Wire and its Stats
  page live on them.
- **Step 0 mostly falls away.** From the first day its pages read our projections, lines and weather. What is left of it: its January list, and the rest-of-season model. (Dec 31) That model now has numbers from the morning
  after Week 1 (J124) and marks down men without a team (J125); the dynasty site's own copy starts after Week 4, so its Cheat Sheet is blank in Weeks 2 to 4 until there is one copy (built Jan 1, `one-engine`).
- **Same numbers:** every tab's words at 69 moments of a season, the old address (with our shared files) against the folder: 2,641 views, 2.7 million words, none different.
- **The three timed jobs** are on the clock (15 jobs, its limit 6 minutes instead of 5) and pass `check_clock.py`. FantasyCalc's dynasty lists are no longer asked for twice.
- **A fifth call for the owner, after Week 18:** the folder's refresh an hour before each group of kickoffs also freshens the forecast in `data/proj.json`, which the dynasty Proj reads. Recommended: yes, both get it.

## The look (owner, Dec 30)

"yes. the ui will need to be update to obsidian glass, just replace the blue from the dynasty ui with orange." and "only orange obsidian for the redraft/keeper. keep blue for dynasty."

- **The orange is the redraft site's own** (Dec 19): `#B85636` for a filled button (white on it reads 4.75 to 1), `#E08A6A` for words on dark, `#A04628` for words on light, `#D97757` for rings and the wash.
- **Orange goes where DESIGN.md section 3 has blue as "do this" or "switched on":** the main button, switched-on buttons, focus rings, the open section in the bottom bar, the wash at the top of the page.
  A lit tab stays glass, as there. Colours that mean something stay: green and red, the position marks, the amber warnings. Tight ends' amber and a warning's amber sit near orange, so a warning always
  has words. On the redraft Stats page orange also marks "yours", an age band and a tier today: step 1b gives those three another mark, and from then on an orange thing is something to press or something switched on.
- **One sheet of its own,** loaded only by the redraft and keeper pages. The dynasty sheets aren't edited. A first draft (scratch, Dec 30) was tried on the site's Trade Calc, Trade Chart and Pre-Season tab:
  the pages are plain enough that one sheet does most of it. Position marks and the player rows need small markup changes.
- **Drawn Dec 31 (branch `one-site`, held).** Two things are not as written above. "Yours" stays orange, as words or a tint, because the dynasty pages mark it in their own blue; the age band
  and the tier line are violet. And the open section in the bottom bar is a lit block, as on the dynasty phone bar, not orange words. No markup had to change. These pages were always light; they now follow the
  dynasty pages' light or dark switch (my recommendation, shown to the owner). The owner (Dec 31): "I like the new redraft glass", so it stays; `one-site` holds it. Safari's engine has drawn it (menus mended there); a real iPhone hasn't.
- **Always on there,** as Glass is on that site today. The dynasty pages' New layout switch comes out after Week 18; their Glass switch (off unless pressed) is still an open question
  (JANUARY_PROCESS section 19, points 1 and 5). Until it is answered, a redraft league opens in glass and a dynasty one in whatever that switch says, in the same site.

## The draft guide (owner, Dec 29 and 30)

"i want targets, busts, and late round dart throws. [guide A] is a good example of it" and "the goal is an evolving draft guide over the summer as adp and things change with players."

- **What it is:** the Pre-Season tab grown into a guide: targets, avoids and dart throws (the word stays Avoid: they fell short of their price 61% of the time, and a bust list of its own did no better, J90), each player with his price, our odds, the reasons in plain words, what would change the call, and
  dated notes; tiers and a one-page sheet for draft day; a plan by round; and one page that says what changed since you last looked.
- **How it moves over the summer (owner, Dec 30: "start having the website update weekly starting in the middle of July"):** prices, teams and injury tags every morning, as now. Calls, odds and lists once a week, dated, every Saturday from July 17 2027 and one last time the day before the season.
  An edition is kept as it came out. The page says who joined or left each list, when and why, who is close to a line, and what has happened since the last one. A player is never dropped without a line that says why.
  Built Dec 30 with its tests, not on a page yet: branch `guide-editions` of the redraft site (on the Mac; backed up in `docs/redraft_guide`), `docs/reports/guide-editions.md` there has the dates and every hand-set number. The numbers get their rows in NUMBERS.md when the pages move in.
- **What its record is a record of:** the list at kickoff. June's and July's lists are untested, and the guide says so until one summer's dated lists have been saved and graded.
- **What it must beat:** draft position first, and the guides the owner has used. Their grade on the same results: `scripts/backtests/draft_guide` (J87; the results stay with the owner, the guides are paid).
- **Dart throws (J89, Dec 30): no edge.** Green lights chosen before the draft gave no more weeks as a starter than the next men by draft position (3.65 against 3.85 a dart, 2012-2026); that is the fourth way tried. So the guide's late rounds go by draft position, with each man's facts beside him and a plain
  sentence that nobody's late list has shown an edge here.
- **What the labs said (J90, J91, Dec 30):** eight new signals for targets and a bust list of its own did no better than what is there. A whole summer's move by the experts does say something (all seven summers), so it shows beside a player as a fact and stays out of the calls until it is checked on 2027.
  Calls did about as well at each position. The guide has a page a position.
- **My picks and the print sheet (engine and tests on `guide-editions`, `docs/reports/guide-my-picks.md` there; drawn, not on a page; Fable's check stopped on its limit, its notes mended, verdict still to come, Dec 30):** pick your spot and each round shows who should be there, with the chance he lasts to that pick (`race`, tested in `draft_avail`) and to the next one, targets who can wait, targets to take if they slip, who to leave, and what waiting costs at each
  position (`waitCost`). It says it isn't a script: of the eleven set plans the redraft site has played out over 15 seasons (`data/preseason_model.json`, `plans`), none was clearly better than taking the best man left (12-team PPR: the best, one back in round 1 and no more until round 6, +0.68 points a week, standard error 0.70; two backs first -1.44, 0.66). Its hand-set numbers are in that report and get their NUMBERS rows when the pages move in. From round 11 it goes by draft position (J89). The sheet is one letter page, 150 names, tier lines, marks that don't lean on colour, and a box for each of your picks.
- **What gets worked on next:** Fable's read of those two; then the pages themselves, once the move allows. A new call has its own filed plan, read by Fable
  before it runs. Work from our own data; the guides give ideas, never text, names or numbers.

- **When the guide is done:** the owner wants to go back to the dynasty Draft Board page and update it (Dec 30: "remind me"). Its look then: the graphic the owner sent on Dec 30 (JANUARY_PLAN step 5, "The look of the new Prospects page"). Say so in the message that says the guide is finished.

**When.** After the January model work here (the 2.0 pages, the refits, the Trade Calc) and once no other branch is open on `index.html`. Two dates matter: May 1 2027, the owner's rookie draft night, which
nothing here may touch, and the owner's other rookie drafts in the two weeks after it (so **nothing from this plan is merged from April 10 until May 17**); and July, when the guide and the draft tab start to be used.
**"No other branch open" can't hold all through February and March:** the 2.0 switch and draft night are to be live by April 10, taking the old look out touches every dynasty page, and step 2 edits the dynasty menu. Those three come first. Steps 0, 1 and 1b don't touch
`index.html`, so they can go on beside them; step 2 waits until all three are merged, and if that is after April 10, until May 17, and 3 with it. So 0, 1 and 1b in February and March, 2 and 3 in March or from May 17, 4 from May 17, the guide by July 1, then 5 and the first of 6. If time runs
short, 4 and 5 slip past July before the guide does.
**Neon's usage:** Gemini reads every redraft page after step 1 and again after 1b, on top of a pass over every dynasty page when the old look comes out. Bundle them: 1 and 1b in one pass if they are less than a week apart.

## Checked for this plan, Dec 30

- Six of the nine shared data files were compared by their fields (`proj`, `lines`, `venues`, `weather-effect`, `sleeper-names`, `depth-chart`): ours have everything the redraft site's have, and two have more. Their
  contents weren't compared.
- `data/reports/` clashes: both sites write a weekly report under the same names, and the redraft one leaves the dynasty wording out. It needs its own folder. `depth.json` lies in different places.
- FantasyCalc is asked by both sites' jobs today. Our files already hold its redraft value for the same six formats; the draft prices (`includeAdp`) are what ours lack. One job would ask for all of it once a day.
- Browser storage: the redraft site's names start with `rtc_`, ours with `dtc_` and `dtv_`. Three of ours are also used by its copied Stats and report pages; they mean the same there.
- Both sites ask search engines to stay away.
- Its rule "the old repo is read-only" and its own instructions file have to be merged into ours, with the owner's OK.

## Where I'd look hardest for my own error

- **Step 1's "nothing changed" is only as good as the frozen files.** The redraft site builds its rest-of-season numbers from files the two sites build hours apart today.
- **One build is one point of failure.** Today a bad build hits one site. The checks before a file is saved have to be the stricter of the two sites'.
- **Its tests were counted from its workflow file, not run.**
- **The orange look** was chosen so the two sites can't be mixed up. In one site, colour is the only thing left that says which kind of league you're in, so the menu has to say it in words too.

## The owner's calls (answered Dec 30: 1 one site; 2 yes, in Obsidian Glass; 3 "start whenever we are ready"; 4 wait)

1. **One site as above, or two sites with a switch** (the Dec 24 plan)? Recommended: one site. It is what you asked for on Dec 29, and one repo removes the hardest step.
2. **Orange stays for redraft and keeper leagues?** Recommended: yes, with the word in the menu.
3. **February and March, or after your rookie draft?** Recommended: February and March, if the January work is done by then; otherwise from May 3.
4. **Until then,** should the new all-leagues lineup box take your redraft leagues too? Recommended: not before step 2. The box itself could (it reads only slots and scoring), but a redraft league in the dynasty
   site's list would open every tab at dynasty prices. It would need a guard that sends it to the redraft site instead: a small job, if you want it for the last week or two of this season.

## Fable's read of version 1 (Dec 30)

Ten points, each checked against both repos, all taken, and confirmed in version 2 (its three loose ends, the floor's wording, a date for step 4 and the two saved lists, are in too): where My Players lives (step 5); a redraft league opening at dynasty prices (call 4, and the recommendation turned round); step 4 isn't optional and comes before
5; the 2011 floor; hand-set numbers; step 3 contradicted itself; audit status; the jobs and a scan of what comes in; step 0 waits for Week 18 and needs more than one set of files; the ESPN go-between.

## Fable's read of version 3's new parts (Dec 30)

Seven points, each checked against the files, all taken: which switch stays on the dynasty pages; where orange means something else today; the guide's own row, its untested parts and whose record it is; the freeze until May 17 and for every step; February and March
against the work already planned there; the 24 check steps after the new look, and Neon's usage; what "bust" means.
