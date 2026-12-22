# The start/sit and trade numbers, worked out a second time from the raw data (filed Dec 22 2026 with its code, before the first comparison)

Owner, Dec 22: "Double-check the numbers behind the start/sit and trade advice ... Work them out a second time from the raw data, with your own code, and compare."
Same idea as `beta_confirm/`: reading the code again tends to miss what the last reader missed. This is the one exception to CLAUDE.md rule 3: nothing here imports or copies the site's code.
**It checks numbers that already exist.** No new idea is scored against results, so it uses none of 2026's looks. No live number changes.

## Where each side comes from
- **The site's answer** is what the real page prints: `index.html` as `main` serves it (0886f55, then 32553f2: the only line of index.html that differs is one What-changed entry), opened in Chrome, text and tooltips only (`read_page.py`).
  The same page on the live address was opened beside it once: non-passers the same to the digit (see "Seen before filing").
- **Mine** comes from nflverse (weekly stats, snap counts, injuries, schedules and lines), ffopportunity expected points, DynastyProcess ids, and Sleeper (weekly projections 2018-2026, this season's kicker and D/ST box scores, the leagues' own rosters, scoring and scores).
  From the repo I take data files only: `data/proj.json`, `ktc.json`, `data/fc/`, and the files named in an item.
- **One set of inputs.** Every Sleeper answer the page got is frozen the first time and handed to both sides, so a feed that moves during the evening can't make a gap.
- **Two things are changed on the way into the page, never in it:** the league's scoring (to see one week in full PPR, half PPR, TE +0.5 and 6-point passing TDs) and this week's opponents. Sleeper hadn't posted
  Week 16's pairs on Tuesday; without them the page shows no lineup check and no win chance. Pairs come from the brackets where they can be worked out.
- The rules come from METHODS.md, NUMBERS.md, the labs' plans and the page's own "How it works". Where the words leave a choice open, the choice is mine and marked `(mine)` in the code.

## Items, in this order, and their pass lines (the owner's)
| | What | How it's judged |
|---|---|---|
| 1 | This week's projection, every player the page lists, in full PPR, half PPR, TE premium, 6-point passing TDs and the six real leagues | A: the written rule (Sleeper's line in the scoring + the file's mix points): **the same to the last digit shown**. B: my own model and correction in place of the file's: typical gap **under 0.3 PPG**; anyone over 1.5 explained |
| 2 | Our own number underneath, for 40 starters chosen by Sleeper's number before the run (8 QB, 12 RB, 14 WR, 6 TE), then everyone | typical gap under 0.3 PPG; over 1.5 explained |
| 3 | Lineup check for every team in the six leagues: set and best totals, who goes in, each call's gap, percent and word, the close calls | the same to the last digit |
| 4 | Kickers and D/ST, all 32 teams, Week 16 and the weeks left | the same to the last digit |
| 5 | Schedule Edge, next 4 weeks (Weeks 16-18), all teams, QB / RB / WR / TE; points allowed, points over expectation and the one-week view beside it | counts and the one-week formula: the same to the last digit. The Edge, with my own fit: typical gap under 0.3 |
| 6 | Floors, medians, ceilings | the scaling to other scorings, kickers and D/ST: the same to the last digit. My own range models: typical gap under 0.3 PPG; over 1.5 explained |
| 7 | Win chances, played out at random 400,000 times a game | within **2 points**, every game; the projected totals to the last digit |
| 8 | KTC and FantasyCalc blend, every player | the same to the last digit |
| 9 | BUY / HOLD / SELL for contenders and rebuilders, every player | the same tag |
| 10 | SELL NOW / SELL WINDOW percentages and their counts | the same |
| 11 | Year 2-3 hit odds and projected best season, 2025 and 2026 rookies | typical gap under 1 point of odds and 0.3 PPG; over 5 points or 1.5 PPG explained |
| 12 | Hit / starter / bust odds by rookie pick | the same |

**Typical gap = the average of the absolute gaps** (the median is printed beside it; the average is the stricter one). "The same" compares both sides rounded the way the page rounds. A miss is reported as a miss whatever the reason turns out to be.
**When something doesn't match,** the first job is to find out which side is wrong. Every change to my own code after the first comparison is listed in the README with what it moved, so a reader can see what was fixed after looking.
The code for items 8-12 is filed in its own commit before its first comparison.

## Windows (rule 5)
- Our own number: 2013 on, as N1. The correction: 2018-2025 (Sleeper's archive). Ranges: 2021-2025 (N135). Schedule Edge: 2002-2025 (N184). All are the live models' own windows, since the point is to rebuild them.

## Skipped, on the owner's word
The package adjustment in trades, how kicker and D/ST games are scored, both 2.0 Beta tabs. Items 4 and 9 read their output, so a mistake there would show here as a gap.

## Known before the start (owner)
- Out tags left over from last week turn a projection into 0. The rebuild follows the page's rule (0), so they don't show up as gaps; they are counted apart.
- A 2026 back shows 61% for a 15+ PPG season with a projected best of 12.6. Item 11 counts how many players have a mismatch like that.

## Seen before filing (rule 10)
- To learn the page's layout I opened it and saw Week 16's top projections, all 32 kickers and D/STs, a few Schedule Edge rows, two teams' lineup checks and one league's win chances.
- My own code was run without any page number in it: `weekly.py` (average miss 4.3-4.7 PPG a season on 2018-2025, every game with a stat line), the Schedule Edge fit, the kicker and D/ST formulas. From the numbers I had already seen, my D/STs
  looked about 0.1-0.2 high across the board and kickers the same. I left that alone for the first comparison.
- The live address, once: eleven rows of the full-PPR table. Eight non-passers equal; passers differ because the site's own no-league scoring pays -2 an interception and my "full PPR" variant pays Sleeper's default -1.

## Where I'd look hardest for my own error
- **Same words, same mistake.** Both sides follow the same definitions. A wrong idea passes.
- **Part A of item 1 trusts `data/proj.json`.** It proves the page adds up, not that the file is right; part B is the check on the file, and it is only as good as my model.
- **My range models and my correction are cousins of the live ones** (same library, same settings from NUMBERS). They'd share a flaw in the method.
- **The lineup check needed made-up pairings** for the leagues whose brackets I can't work out.
- **Position labels.** nflverse and Sleeper disagree on a few players; points allowed by position moves with that.
