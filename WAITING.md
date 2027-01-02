# Built, not live yet

One list of everything that is finished (or nearly) and not on the live site, so nothing built gets forgotten. Started Jan 1 2027, after the owner asked:
"I just don't want to forget that we built it and then never release it".

**How to use it**
- Something built and held gets a row here the same day, with its branch and its date. A row leaves only when it's live (move it to "Done", with the commit) or the owner says drop it.
- Read it before January is called finished, before the two sites are merged, and on the dates below. `git log BRANCH --not origin/main` shows what a branch still holds.
- Nothing here goes live without the owner's `push`.

## 1. January, after Week 18 (from Jan 14, all before March 1)

| What | Where | Waits for |
|---|---|---|
| The 2.0 models everywhere: player cards, Draft Board, tags, pick odds, the new Prospects cards | `switch-two` | January's one-time tests, the 2026 refit, the owner |
| The daily job that keeps Prospects 2.0 and its real picks fresh | `switch-two` (`board-job`) | goes in with the switch |
| Trade Calc: 2.0 odds, "Ask for this", "Balance by adding", the 1.01 at 1.30 times the Early 1st once the order is final | `switch-two` | the switch |
| Nine more cuts that make the pages simpler, and trade ideas without the Fit score | `switch-two` (`cuts-january`) | the switch |
| ESPN as a third source for the weekly projections | `switch-two`, switched off | its exam on 2026, then the owner |
| The middle number ("as likely over as under") for weekly projections (J134) | `switch-two`, lab only | its exam on Weeks 16 to 18 |
| Past seasons' stats put right (missing players and games) | `past-seasons`, not in `switch-two` yet | the switch; merge it in with the next row |
| The daily check of our stats against a second source | `second-source`, not in `switch-two` yet | with or after the row above, never before |
| Injury fill-ins ranked by this week's projection (4.41 points a game against 3.74 by usage) | `scout-rank`, **not in `switch-two` yet** | one check on 2026's logged free agents (JANUARY_PROCESS section 8): then it ships or it's dropped |
| One NFL schedule per season, the last of it. The part that mattered (the page asking Sleeper for two schedules in turn, without end, in Week 1) has been live since Dec 30 (a9da9566): this list had it wrong on Jan 1. Left: seven readers that took whichever schedule came last now name their season | `switch-two` | the switch |

## 2. February and March, when the two sites become one

In this order: `one-site`, `one-engine`, `first-by-chance`, `league-odds`. The last one holds them all, so merging it releases every row here.

| What | Starts showing |
|---|---|
| The redraft and keeper pages inside this site, in orange | on the day |
| Keeper tools: next summer's prices, which players to keep, trades with picks | on the day; the owner is asked first about the keeper pages' order |
| The rest-of-season number with the experts' ranks heard (4% closer on a Tuesday, 6% at the weekend) | after Week 1 of 2027 |
| **This year's firsts priced by their chances**: leagues of 10 to 32 teams, with divisions, and by lowest Max PF (J152, J158, J162) | **after Week 1 of 2027, by itself** |
| **The League tab's playoff odds on projected lineups**, a trade counted in full (J149), and a true "Lowest Max PF" chance | **after Week 4 of 2027, by itself** |
| Redraft power rankings with points so far (J150) | after Week 4 of 2027 |
| Title chances in the playoffs that can be believed: the page said 56% and 47% won, the new ones say 44% and 43% won (J163) | **December 2027, by itself, when the playoffs start** |

## 3. Spring and summer 2027

| What | By |
|---|---|
| The Draft Board's list as cards or rows, with the career and B2S odds, opening on the draft list (`board-look`, in `switch-two`; Fable: ready twice) | with the switch to 2.0 after Week 18, at the latest April 10 |
| Profile Buckets as cards, one for each tier, the owner's choice of Jan 1 (`bucket-cards`, in `switch-two`; Fable's two fixes are in and get a short second look) | with the switch to 2.0 after Week 18 |
| Draft night: real picks live, odds within the hour | live by April 10, practice by April 17, the draft is May 1 |
| The pre-season guide, shorter version, updated every Saturday (since Jan 1 with the stricter test's shares for Targets and Avoids, and without the late dart throws) | on the site by July 1, weekly from July 17 |
| **The live draft helper**: as you draft, the best pick at each position for your team, read from Sleeper and ESPN by itself (the owner's ask, Jan 1). Plan: `docs/draft-helper-plan.md` in the redraft repo. **Built for snake drafts and auctions Jan 1:** it starts from ADP and our Targets and Avoids are only tags, since our own order only tied ADP (J176, J177). Still to do: kickers and defenses, a practice draft on each site (nobody knows yet if ESPN gives out picks during a draft), Fable's and Neon's reads | the rest by May, practice drafts from July, used in August |
| A rookie quarterback's two numbers, chance to play and points if he does (J132) | September 2027 |

**Look on the live site:** after Week 1 of 2027 (about Sept 15) that a first says "priced by its chances", also in the league that drafts by Max PF, and after Week 4 (about Oct 6) that the playoff odds use the lineups. Two reminders are set in T3 Code on the owner's Mac: Feb 1 (the merge) and Sept 15 (this look).

**On a Sunday in September 2027, during the games:** save a Max PF league's rosters from Sleeper at noon, at night and on Wednesday. Do a team's points and its Max PF move at the same moment? If not, the Max PF firsts are a little off from Thursday to Tuesday (Fable's check 43).

## 4. The owner's yes or no

| What | Where |
|---|---|
| The player card: where his KeepTradeCut price is likely to be a year from now, a range for half of players like him and one for 8 in 10. On the last two winters it held 56% and 86% of 400 players | `price-range` (N209) |
| The projections (inactives, teammates, weather) built again about an hour before every kickoff, started by the clock. Built Jan 2 at the owner's word; Neon read it, two rare faults mended | `before-kickoff`, waits for `push` |

## 5. Old branches to read through in January

`sched-by-season`: done with. Its fix is live by another build, and its test is in `switch-two` (check_paths, part N). `draft-list-more`, `y2-price`: lab reads from Dec 24, their notes are in JANUARY_PROCESS. `still-there` is done with (live since Dec 24 by another build). `orange-look`, `january-merge`, `safari-look`, `news-trial`, `staging/jan-preview`: nothing in them waits to go live, as far as their last commits say; look once more before deleting any.

## Tested and dropped

- **A title chance before the playoffs** (J161, Jan 1 2027): the mend for the too-high favorites worked, but beat the records alone in only 3 of 5 seasons. It stays hidden. 2026's finished leagues are the next look, in January.

## Done

- Jan 2 2027, redraft 63a7223: two checks that failed on good code put right (tests only, nothing on the page changed).
- Jan 2 2027, 4737a4ce: Schedule Edge with two weeks left says Rest of season, not Next 3; My Players says Rest of season goes by points a game so far; the kicker and defense numbers in the right words (`close-calls`).
- Jan 2 2027, 5a905ab7: Schedule Edge shows only the week buttons that still differ in the last weeks, with the two site tests put right (`close-calls`).

What went live before Jan 1 2027 is in SWARM_BOARD.md.
