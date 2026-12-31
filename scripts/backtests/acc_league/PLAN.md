# J98. The League tab's untested numbers: do they come true? (filed Dec 30 2026 with its code, before any real run)

Owner, Dec 30: "Those are the kinds of things we need to be catching. There are a lot of things that I don't know of they are actually accurate." and "Add 'is it needed' to your list."
For each number: does it come true, does it beat what the person already has on the page, and keep, tuck away or cut. Nothing here changes the site. No cut-off is searched.

**The code tested is the live page's:** `index.html`, `po_core.mjs`, `build_pick_odds.py` and the odds files at main 304e74c7. The page's functions are run as they are, not copied.

## What isn't on this Mac
- **No real league's weekly results.** The two earlier playoff backtests read them from Sleeper and kept nothing. The one file of real leagues here (J73's trades) has each team's final wins and points only.
- So the chances (test 1) can't be graded on real leagues tonight. They are graded on **made-up leagues with real players' real weekly points**. What that can't show: how managers really set lineups, trade, pick up players or give up.
- No rosters either, so "Unlucky" and "Buyers: Team A, Team B" can't be worked out as the page does on a given day.

## Test 1. The chances in Playoff odds nobody graded
**Leagues** (`leagues.py`): 270 leagues of 12 teams, three line-up types (J74's A, C, D), summers 2015-2023, 10 each a type and summer. Nine seasons: J74's startup prices begin in 2015, and its last summer is 2023. Teams are drafted by J82's `uneven`.
- **How unequal:** head start 0.9. Fixed by one rule: of six settings, the one whose spread of season points is nearest real leagues' (0.136 against 0.131, 482 real 12-team league-seasons; wins 3.11 against 2.94).
- **Weekly score:** the best men by what was known before that week (his preseason rank counting as 4 games, then his points so far). Open spots score at replacement level. Max PF is the best line-up in hindsight. No trades or pickups.
- 13 regular-season weeks to 2020, 14 from 2021; six playoff teams; random schedule.

**The page's odds** (`sim.mjs`): `playoffModel` after Weeks 4, 6, 8, 10 and 12, given what the live card has that day, 2,000 simulated seasons each. Past Win Now prices were never saved, so it runs twice:
- **with a stand-in** (J82's rest-of-season numbers above last season's replacement level). This one decides, because the page has a Win Now;
- **without**, as the two earlier backtests ran. It only has to keep its bands.

**Simple reads:** (a) the same simulated seasons with every team equal from here on (the standings and points so far, nothing else); (b) his place today and how often that place ended there in the other eight seasons. For Max PF the place is by Max PF so far.

| Look | Comes true if | Needed if |
|---|---|---|
| 1 Worst record % (and Last place %, the same sum) | every band with 100+ rows is within 6 points (league_live's line) | lower squared error than (a) and (b), strict low end above 0, 7 of 9 seasons |
| 2 Lowest Max PF % | same | same |
| 3 Win Wk / loss (the one that happened) | same | same, and better than his playoff % as it stood |
| 4 Win out | bands, and on average, within 6 points | no range: few teams really win out |
| 5 Playoff swing, by size (under 10, 10-25, over 25) | winners less losers, said against got, within 6 points | no range |

Looks 3 to 5 use the rows the page shows: playoff odds from 5% to 95%, and 20 or more simulated seasons in the branch.

## Test 2. "Bubble: may pay for vets" and "Unlucky: may sell vets"
**Can't be tested as worded.** Only a weaker question can be asked, in hindsight: did teams that **finished** in the middle buy older men more than the others? It uses the end of the season, so it can count against a flag or lean its way. **It can't pass one.** Buying older men can also move a team up the table, which favours the top third as buyers.
- 837 league-seasons of 395 real dynasty leagues, 2020-2023 (all the file has), Weeks 4 to 13.
- A deal counts when one side gets more men of 27 or older than it gives, and gives more men under 25 and picks than it gets: that side bought. 2,373 of 6,079 trades.
- **Look 6, Bubble:** the middle third's buying less the top third's, and less the bottom third's. **Look 7, Unlucky:** top five in points but out of the top half, their selling less that of the rest out of the top half.
- Ranges resample whole leagues. "Holds in hindsight" or "counted against" needs the strict range clear of 0 and the same sign in all four seasons.
- **It finds only big effects.** In the made-up leagues the flag sat on 34% of the middle finishers' team-weeks and 7% of the others'. A flag that made teams buy half as often again would show here as about 0.13 of a deal, and the strict range is about 0.13 wide each way.
- **"Buyers"** needs rosters: not tested. The nearest thing on file is J78: the Fit score wasn't shown to pick the best partner. The top third's buying says whether strong teams buy at all.

## Test 3. "Win Now" and its rank
J82 (team_rank, run Dec 30) already asked it of 810 made-up leagues: best line-up by our rest-of-season numbers 0.483 against 0.485 for the best line-up by points a game so far. That stands and isn't run again. It didn't compare with the page's plain **points for**, so one look here, on test 1's leagues.
- **Look 8:** the stand-in's rank match with points scored from next week through Week 17, less points-for so far's. Strict low end above 0 and 7 of 9 seasons.
- This grades our numbers, not FantasyCalc's prices. It says whether the idea works, not whether that price does.

## Test 4. "Young Core" and "expected hits"
Classes 2011-2022; every man's odds come from fits that never saw his class. Summers 2012-2022: rookies with their pre-draft odds, second-year men with their Year 2-3 odds (100 if the rookie season was already a hit, as the page does). Only men on that summer's startup list. Third-year men are left out: their held-out odds aren't on file.
- 200 deals a summer of twelve groups of 3 to 8 men.
- **Look 9, the sum comes true:** hits per hit promised within 15% of 1, with a 90% range over summers that includes 1, for all groups **and** for the two highest sums of each twelve.
- **Look 10, over price:** rank match with real hits inside a dozen, the sum of odds less the sum of superflex prices, summers 2015-2022 (real prices). Strict low end above 0 and 6 of 8 summers.
- **Clocks (a count, no look):** in made-up trades of picks, rookies and second-year men, how often the leader changes when every hit has to come by the end of Year 3. "Matters" if it changes in over 5% of the trades where the page names an edge (0.3 hits). Picks use the page's own table, whose classes (2015-2023) include the ones graded.

## Ranges
Eight comparisons with a range share the 5%, one-sided: 0.625% each ("strict"). Seasons or summers are the unit in tests 1, 3 and 4 (t range), whole leagues in test 2. The plain 90% range is printed beside it.

## Hand-set numbers (all judgement unless said; none is on the site)
Head start 0.9 (matched to real leagues); 4 games for the preseason rank; 6 points a band and 15% for the sums; three quarters of the seasons; older = 27+, younger = under 25; Weeks 4-13; 0.3 hits (the page's own tag); 5% for the clocks; 40% of the pieces in a made-up trade are picks.

## Seen before filing
- `check.py`: 11 of 11. Later weeks scrambled: the page's odds come out the same to the byte.
- **Planted** (results drawn from the page's own chances): everything passes. **Dealt or luck only:** nothing passes; test 2 in 1 of 40 looks over 20 deals.
- The first draft asked looks 1 to 5 to pass with and without the stand-in. On planted results that failed though the page was exactly right, so the version without it now only has to keep its bands. Changed on planted results alone.
- **Slip 1:** the first planted run printed how often the Bubble flag sat on teams by their real final third (34% middle, 7% top, 7% bottom). It is no look's result; it is used above.
- **Slip 2:** the first shuffle of test 4 dealt real results inside each summer, which keeps the real totals. I saw 148 hits against 133.5 promised (rookies) and 75 against 84.7 (second-year men), and each summer's ratio, on code that missed every season before 2015. So **the "all groups" half of look 9 isn't a fresh look.** Its rule was already in the code and didn't move. The top-two half, the price look and the clocks weren't seen. The trial now makes its results up.

## Where I'd look hardest for my own error
1. **Made-up leagues.** Nobody quits, trades or picks anyone up. Real last-place teams often sell out or stop setting line-ups, so real bad teams may be easier to spot, or fall further, than these.
2. **The stand-in isn't the page's Win Now.** The page's comes from prices; mine from our own model, which may order teams better or worse.
3. **Nine seasons share their players:** 30 leagues of one season are not 30 seasons. Ranges go by season for that reason.
4. **The head start was matched on one line-up type (A)** and on points, not on how strength lasts through a season.
5. **Test 2 is hindsight.** See above.
6. **Test 4's men repeat:** a man is in one summer as a rookie and the next as a second-year man, so neighbouring summers aren't independent, and the range is a little too narrow.
7. **2012-2014 startup lists are estimates** (J74); they decide only who is in the pool.

## To run (once, from this commit)
`git archive 43db5ab4` (scripts/backtests/team_rank, trade_outlook, draft_list/lab.py, stamp.py, scripts/proj, data) into JAN and `git archive 304e74c7` into MAIN, then `leagues.py`, `sim.mjs` (both made before filing: no result in them; sha256 d98115c17c0a9ec0 and c96ee1b99cba227b), `score.py --real`, `trades.py --real`, `core.py --real`.
