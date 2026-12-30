# One site: folding the redraft / keeper site into this one

**Status:** plan only, version 2, Dec 30 2026, with Fable's ten points on version 1 worked in (last section). No code is built. Needs the owner's four calls (at the end). Nothing starts before Week 18 ends
(Jan 10 2027), on either site.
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
| Trade Calc with picks and keepers | Redraft: players only. Keeper: next year's picks or auction dollars, and what keeping a player saves | Trading this year's picks before a redraft league's draft; the weeks between a keeper league's renewal and its draft (January list, item 1) |
| My Team | League tab: standings, playoff odds, best lineup, power ranking | My Players, and the box over all your leagues, for these leagues too |
| Scout and waivers | Waiver Wire with bids; Buy & Sell | Nothing until tested |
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
| 2 | **One menu and one league list.** + League takes every kind of league, and Sleeper's type picks the tabs. ESPN leagues stay possible on the redraft side. Both sites live at the same web address, so they share the browser's storage, but each saves its leagues under names of its own (`rtc_`, `dtc_`, `dtv_`): the first visit reads both lists and makes one | Add, open, renew and remove one league of each kind, at 1280, 390 and 360 wide, with storage on and off; a browser with leagues saved on both old sites keeps all of them, once each | Medium |
| 3 | **The old address sends people on**, to the same tab. The old repo's pages become one that sends you on, and its three timed jobs are switched off, once the copies they keep (below) have been made here for two weeks. The rest of it stays as the archive | Every old link lands on its new page; no job runs there; no week is missing from the copies | Small |
| 4 | **One copy of the page formulas** (the Dec 24 plan's step 3), in files that both sets of pages load. This is the "same engine" the owner asked for: the copies have drifted already (6 of 22 files), so it isn't optional | 0 differences, counted as that plan says | Large |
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

**When.** After the January model work here (the 2.0 pages, the refits, the Trade Calc) and once no other branch is open on `index.html`. Two dates matter: May 1 2027, the owner's rookie draft night, which
nothing here may touch (no merge of steps 1 to 3 from April 10 until May 3); and July, when the pre-season and draft tabs start to be used. So steps 0 to 3 in February and
March, 4 in May, 5 and the first of 6 by July 1. Starting from May 3 instead puts 0 to 5 into eight weeks: then step 4, and 5 with it, would slip past July, and the pre-season tab would be used at its place in
the moved-in pages, as it is today.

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

## The owner's calls

1. **One site as above, or two sites with a switch** (the Dec 24 plan)? Recommended: one site. It is what you asked for on Dec 29, and one repo removes the hardest step.
2. **Orange stays for redraft and keeper leagues?** Recommended: yes, with the word in the menu.
3. **February and March, or after your rookie draft?** Recommended: February and March, if the January work is done by then; otherwise from May 3.
4. **Until then,** should the new all-leagues lineup box take your redraft leagues too? Recommended: not before step 2. The box itself could (it reads only slots and scoring), but a redraft league in the dynasty
   site's list would open every tab at dynasty prices. It would need a guard that sends it to the redraft site instead: a small job, if you want it for the last week or two of this season.

## Fable's read of version 1 (Dec 30)

Ten points, each checked against both repos, all taken, and confirmed in version 2 (its three loose ends, the floor's wording, a date for step 4 and the two saved lists, are in too): where My Players lives (step 5); a redraft league opening at dynasty prices (call 4, and the recommendation turned round); step 4 isn't optional and comes before
5; the 2011 floor; hand-set numbers; step 3 contradicted itself; audit status; the jobs and a scan of what comes in; step 0 waits for Week 18 and needs more than one set of files; the ESPN go-between.
