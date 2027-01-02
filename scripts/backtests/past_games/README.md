# Every game he played, in the finished seasons too (Dec 31 2026)

The owner asked for a check of whether the site's plain facts are right. This was the largest fault it found.

**What was wrong.** `data/stats/2016.json` to `2025.json`, built Nov 29, listed a man only in games he had a stat in. Games on the field without a touch, target or throw were missing, so his games were too few and his points per game and
shares too high. This season's file and 2013-2015 already counted them. The rebuild was on the January list, because it also changes kickers, team defense and the Role Forecast's inputs for past seasons.

**What this does.** `rebuild.py` runs today's `build_stats.py` over 1999-2025 and takes only the players' games from it. The kicker and defense blocks stay as they were, and the Role Forecast's inputs aren't added: those still wait for January.

| | 2016-2025 |
|---|---|
| Player-seasons with games added | 2,333 of 5,777 |
| Games added (men already listed) | 7,051 |
| Men listed for the first time in a season | 311 (mostly blockers with no stat all year; Travis Hunter 2025) |
| Player-seasons whose points per game were 0.5+ off, full PPR | 1,335 |
| ... among the 1,442 shown at 10+ points a game | 80 |
| Games or players lost | 0 |

On games both versions have, these changed too (an early read found the last three; this page had said nothing else did):

- the lost fumbles below, and expected points in about 20 rows a season from 2006 (0.1 of a point, the source's own later corrections);
- **2013 and 2015: five men's zeros are real numbers now.** The source gave them no position before, so their carries and catches were dropped: Jason Snelling (13 games of 2013: 44 carries, 29 catches and 4 touchdowns that had read 0),
  James Develin (6 games) and Teddy Williams (1) in 2013, Tyler Varga and Joey Iosefa (2 each) in 2015;
- 14 games' snap counts that had read 0 (Cody White, Nate Carter, Je'Ron Hamm, Tony Washington, Darius Jackson, John Shenker);
- Justin Shorter is a receiver in 2024 and 2025, where he had been a tight end.

**Until January some pages will disagree more than they do today.** Two files still count games the old way, because they feed odds: `data/rookie-y2.json` (the Rookies page and the Year 2-3 odds) and `ppg.json` (last season's points a game
in the next-year odds). With this branch the Stats tab and the card's season table are right and those two aren't yet: CeeDee Lamb's 2025 reads 15.5 in his next-year line and 14.3 in his season table. Of the receivers drafted
2011-2023, the rookie points a game on the Rookies page differ from the stats files for 156 of 315 (68 before), of the backs for 59 of 220 (27 before), by 0.15 or more, full PPR. January's rebuild (`inputs-mended`) counts all of them the new way. So this branch
is right now or together with January; going live alone, it trades one wrong number for two that differ.

**Two counting faults mended in the builder** (they apply to this season from its next run):

1. *Lost fumbles.* When two men fumble on one play, the first was always blamed. Now each by who recovered his (`lost_by`). It changes 36 player-games in 1999-2025 and four in 2026 (Mayfield and Irving Week 8, Okonkwo and White Week 9).
   Against Sleeper's own weekly `fum_lost`, on every 2011-2026 player-game where the two ways differ and Sleeper has a number: the new way agrees in 27 of 29, the old in 2.
2. *Touchdowns on his own team's fumble* (Sleeper's `fum_rec_td`), a new last column, `frtd`: 43 in 1999-2025. The page counts it for a league that scores it. Before, neither the total nor the note about what can't be counted said so.
   Sleeper's data has the key from 2020 on and agrees on all 12 since then. One it also counts isn't here: Tyler Lockett, 2025 Week 5, who fell on a fumble by the defender who had just intercepted the pass.
3. *Fullbacks* the snap counts call a back or a tight end in some weeks and a fullback in others (15, 2019-2021) now have all their games, not some.

**An outside check.** Sleeper's own weekly box scores for 35 weeks of 2016-2025 (its public stats, kept off the repo). Of the 7,394 games in which it has a man of ours on the field on offense, our files now have 7,389; the old ones had 6,405 of 7,283.
Yards, catches, touchdowns and interceptions were already right: 5 player-games off by a yard or a catch, of 12,511.

**What it moves on this season's pages.** Nothing on the Trade Chart, Trade Calc, League, My Players, Scout, Projections or usage pages (their text is the same, word for word). Schedule Edge rates a defense partly by last season, so its receiver
numbers move by up to 0.09 of a point and tight ends by up to 0.04 (Travis Hunter's and Connor Heyward's 2025 games came back); quarterbacks 0.01, running backs not at all.

**Where I'd look hardest for my own error.** (a) "On the field" rests on nflverse's snap counts joined by player ID: a man without a match keeps only his games with a stat. (b) 2012 and earlier have no snap counts, so those seasons still list some
games with nothing on offense and miss others. (c) RB Rush% is his share of the carries of the players in the file, so fullbacks' carries aren't in it: 289 of 1,770 back-seasons print a percent too high, 26 of them by 3 points or more, nearly all
before 2020. The usage score reads the same number and was fitted on it, so that one waits for January. (d) The rookies' and prospects' files don't read these files; the January rebuild (`--rebuild`) will redo them all with the rest.

    python3 rebuild.py RAW REPO [--write]        # RAW: build_stats.py's download folder, filled
    python3 scripts/refresh/build_missed.py RAW2 data/stats --seasons=2016,...,2025

## A second source agrees (Dec 31 2026)
Sleeper's own weekly stats, another company's count (`tests/site/check_second_source.py`, all of 2018-2026). A game is missing when Sleeper has him on the field on offence and we have no line. Its 2018 and 2019 lists have no snaps, so missing games can't be counted there.

| Season | Missing before | Missing after |
|---|---|---|
| 2020 | 707 (13.2%) | 25 (0.4%) |
| 2021 | 741 (13.1%) | 0 |
| 2022 | 762 (13.6%) | 0 |
| 2023 | 785 (13.9%) | 0 |
| 2024 | 768 (13.6%) | 1 |
| 2025 | 659 (11.4%) | 2 |

Teams and opponents match in every game. Of eleven counts none differs in more than 0.26% of games (targets, 2026). Lost fumbles that differ in 2018-2025: 18 before, 5 after. The check now runs with the daily site checks.
Left as it is: eight men of 2026 have no Sleeper id in the public id table yet (one tight end with 14 games among them), so their lines are found by name and position.
Two more things that are as they are (Fable, Dec 31 2026). A return man who wasn't on the field for the offense has a game here only when he scored on a return or lost a fumble: 60 lines in 2016-2025, such as Andre Roberts in Week 14 of 2018. It is the builder's written rule, not a hole. And `epa` changed in two lines of 2002, which the lists above don't name.
Travis Hunter's seven games of 2025 are in this branch's file (Sleeper and the weekly stats list him as a cornerback, his snaps are a receiver's). The live site's 2025 file was made before that rule and a finished season isn't made again by itself, so he and 36 other player-seasons of 2016-2025, mostly fullbacks the snap counts call backs or tight ends, come back with this branch.

**Jan 2 2027, Gemini's read:** confirmed, eight seasons looked up from memory all right. Until January's rebuild three more files count the old way: `data/predraft-*.json` (the card's Outlook, Profile Buckets), `data/prospects-beta.json` and `data/rookies-beta.json`. Worth one line on Stats and the card when this goes live: games count any week with an offensive snap, 2013 on.
