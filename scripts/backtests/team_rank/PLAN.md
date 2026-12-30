# J82. Ranking a league's teams for My Players (filed Dec 29 2026 with its code, mended Dec 30 after each of Fable's first three checks, before any real result was read)

Owner, Dec 29, on a new My Players page: "A section that shows my starter rankings amongst my league mates for the week as well as a filter to adjust for rest of season and dynasty ... That might mean you have to do some backtesting on how to rank teams based on rest of season and dynasty ranking." And, for this work: the long run is two to three years.

**What is known.** Player by player, this week's projections and the rest-of-season model are tested (NOTES; N195). As a team, one thing: in 152 chains of real dynasty leagues (414 pairs of seasons, base 2020-2024; winter_types), January's dynasty value ranked next season's teams about as well by best lineup (rank match 0.485 with wins, 0.503 with Max PF) as by whole roster (0.446, 0.511). Nobody has asked it of three seasons, or of the rest-of-season model.

**This week isn't tested here.** The page adds up the best lineup of our own projections, which are graded every week.

## The leagues
- J74's prices and page values: summers 2015-2023 (nine; startup drafts start in 2015, 2023 is the last class whose third season is over). Four league types: three of 12 teams, which decide (A, C, D), one of 24 (B), printed.
- **Teams of unequal strength.** J74's leagues are snake drafts, so every team is worth nearly the same (totals spread by 3%). After a few years real leagues aren't like that. Here a team with a head start picks faster (`uneven`). Four kinds, 30 leagues each a type and summer: head starts of 0.35 (`uneven`, totals spread by 13%; the kind that **decides**), 0 (`level`, 3%; a form that passes may not be worse there), 0.2 and 0.5 (8% and 17%, printed). No real league's spread is at hand: the rosters read for winter_types weren't kept.
- **What each team did:** its real points as it stood, week by week, an empty spot at replacement level (J74's scorer). No trades, no pickups.

## Rest of the season
After Weeks 4, 6, 8, 10, 12 and 14 of 2015-2023, through Week 17: nine seasons, the same nine as the dynasty half. The rosters can't hold a rookie of 2024 or later (shut until January). Each season's predictions come from earlier seasons only, from 2011 on (pred.py; 2010 is read only as 2011's last season), without the injury tags the page adds, so this can only understate the model. 2013 and 2014 are predicted only so that 2015's two parts can be weighed on seasons they never saw. (The first version learned from 2016, as the live model does, and so had five seasons. No reason for 2016 is on file, the files go back to 2011, and the owner's rule is every season from there.)
- **sofar** (what anyone can do by hand): the best lineup by points a game so far.
- **model** (the page's Cheat Sheet numbers): each week's best lineup, points a game times the chance to play, byes out.
- **bench**: the same and a quarter of the bench.
- Real points: each week the best men who played, by their two places in the two ratings averaged. (The average of the ratings themselves would lean to points so far, which spreads more.) In hindsight's best lineups: printed.
- **Looks (2):** model over sofar; bench over model.
- A man with fewer than two games by the cutoff has no numbers in any form. After Week 4 that is 47 to 80 of a league type's 282 to 320 men (14 to 26 of them with one game, the rest with none), and in type A 30 to 47 of them play later that season; after Week 8 it is 25 to 59 in type A, after Week 14 16 to 49. So a man who has been out until then counts for nothing in the forms and never starts in the real lineups either, even if he comes back: all three forms miss him alike.

## Dynasty
In September, for that season and the next two together.
- **total**: every player's value added up. It is what League's Value rank does (with picks), so it is the one to beat.
- **start**: the best lineup at dynasty value. **half**: the same and half the bench. **years**: League's Team timeline (this season's values, aged by the page's curves), its three years averaged. **mix**: start and years, half each.
- **Looks (4):** each over total.

## The rule (N281)
The figure is the rank match (Spearman) between a form's order of the teams and the order of their real points, a league at a time, averaged over a summer's leagues and the three 12-team types. A form **passes** over the one it has to beat with: (1) a low end above 0, one-sided, 5% shared by the looks of its half (98.75% for dynasty's four, 97.5% for the rest of the season's two, both over nine), **and dynasty's range made twice as wide**; (2) better in 7 of the 9 (three quarters, rounded up); (3) better in each 12-team type; (4) not worse where teams are even.

**Why twice as wide.** Neighbouring summers share two of their three seasons, so nine summers aren't nine. Where all of a summer's luck is its seasons', the plain range would let luck through 10% of the time a look, not 1.25%. Twice as wide: 1.6% at worst, 0.3% when half is shared (check.py deals such summers). The three summers that share no season (2015, 2018, 2021) are printed; as a rule they changed nothing.

**What it can and can't find.** How big a lead has to be to pass, in points of rank match, is worked out Fable's way (`trial.py`): who is who is shuffled among the men, so no form knows anything, but a man's own seasons still sit in every league of a summer and in the summers beside it. (The first version dealt results inside each league, which treats 90 leagues of one summer as 90 draws, and made the bar look 1.5 to 3 times too low.)

| Form | Over | Has to lead by (middle deal) | 10% to 90% of deals |
|---|---|---|---|
| best lineup | total | 0.038 | 0.027 to 0.053 |
| ... with half the bench | total | 0.012 | 0.008 to 0.016 |
| timeline | total | 0.089 | 0.061 to 0.123 |
| lineup and timeline, half each | total | 0.055 | 0.038 to 0.076 |
| the rest-of-season model | points a game so far | 0.021 | 0.016 to 0.031 |
| the model with the bench | the model | 0.012 | 0.008 to 0.015 |

Luck passes points 1 to 3 in 0 of 100 deals for each dynasty look, 0 of 200 when one shuffle holds for every summer (which lets a lucky one last from summer to summer), and 1 of 60 for each rest-of-season look (2.5% a look is what the rule allows them). The real-league check above had best lineup over whole roster at +0.039 with wins and -0.008 with Max PF, so a lead of that size is about the smallest this test can find. **The timeline's bar is almost out of reach:** its order is the least like total's, so luck moves it most. A fail beside a lead above 0 means "too few to tell", and will be written that way. The page then stays with the plain form, which is the safe way to be wrong.

**What the page ranks by** (it is a new page, so this decides what it is built on, not a change to a live number):
- Rest of the season: the model if it passes; with the bench if that passes over it too; points a game so far if the model fails.
- Dynasty: of the forms that pass, the one with the biggest lead; if none does, total, the same as League's Value rank.
- Either way the page says how good the order was: how often its first team ended in the top 3 of 12, against 25% by chance. That share grows with how uneven the teams are, so the page gives it as a range over the four kinds.
- The page's score out of 100 is a team's figure over the best team's. For `mix`, which has no unit, 100 for the best and the others by their distance; not used unless it passes.

## Where I'd look hardest for my own error
1. **The leagues are made up.** Men go by price with some noise; real teams are built by trades and pickups, and change over three years. The real-league result above is the check on that, for one season.
2. **How unequal the teams are is my judgement** (N281). The more unequal, the better `total` looks. Point (4) and the four kinds are there for that.
3. **Three seasons of points favour the men who play now.** A roster of prospects can be worth more in a trade than it will ever score. That is what "dynasty" means here: points over three seasons, not price.
4. The page's age curves were read off 2015-2024, seasons in this window; so `years` and `mix` are a little flattered.
5. Nine summers with overlapping seasons. A miss may mean too few to tell.
6. **The rest-of-season model's own form and settings were chosen with 2018-2025 in view** (N195), so the model look is a little flattered from 2018 on; 2015-2017 aren't touched by that and are printed season by season. Its weights for 2015 rest on two earlier seasons. **What is tested learns from 2011, what is live learns from 2016:** close, but not the same numbers. Moving the live one is January's (J83).
7. Values are startup drafts' places turned into the page's scale, not KeepTradeCut's own.

## Seen before filing
- 200 trials with each league's results dealt among its teams (every lead within 0.0003 of 0 on average; passes: 0 of 200 for each dynasty look, 2 and 3 of 200 for the rest of the season's two; made again on the mended predictions, 005cf002), and the deals by man in the table. No real rank match was read.
- How alike the forms are, from the values alone: total and half 0.98, total and start 0.90, total and mix 0.87, total and years 0.79; model and sofar 0.81, bench and model 0.93. So the most any look can gain is small.
- `check.py`: 73 of 73 with the predictions and the raw folder given.
- To run it: `python3 -W ignore rank.py TRADE_LAB RAW PRED --real`, once, from committed code. No other word, and no word at all, makes the real run.

**Fable's check of the first version (Dec 29): fix first.** The dynasty range ignored that summers share seasons; the plan didn't say how big a lead it could find; the real lineups leaned to points so far; uneven leagues favour `total`; nothing tied the predictions to the code that made them (now `ros.json`, checked by `made_by`); seven planted faults got past the self-test. Mended above, and 30 leagues a type and summer instead of 10.

**Fable's second check (Dec 30): fix first, four things.** (1) The table of leads was too kind (above). (2) The rest-of-season half learned from 2016 and had five seasons, with no reason written down: now 2011 and nine. (3) The commit check left out files the run reads (now on the list: the predictions' code, the model's, J72's lab and the stamp), and a slip of the hand could have made the real run. (4) 16 of 54 planted faults got past the self-test; all 54 are caught now, and 15 of my own.

**Fable's third check (Dec 30): fix first, the rest-of-season half only; the dynasty half stands.** The stats files call the Rams, Chargers and Raiders by today's names in every season, the schedule file by that year's. So in 2015 (all three), 2016 (two) and 2017-2019 (the Raiders) their players had no games left, fell out of the predictions, and counted for nothing on a roster; 2011-2014 lost three teams from training as well. The predictions go from 23,683 rows to 24,328. `pred.py` and `rank.games()` now put the schedule in today's names, `pred.py` stops if a team with stat lines has no games, and `check.py` asks for 32 teams after every cutoff, 15 or 16 games for each, and has a team that moved in its made-up league. (On the site's own model this was J30, on January's list since Dec 23.)

**Fable's fourth check (Dec 30): run.** The team names are whole, only the lost men came back, `check.py` bites. Four lines of this plan put right with the new trials' figures (the men without numbers were understated: only the one-game men had been counted). No code changed.

## Result (run once, Dec 30, on fe10defc; `out/rank.txt` is the printout)
810 leagues of 12 teams a half (types A, C, D; 30 a type and summer), summers and seasons 2015-2023. The figure is the rank match between a form's order and the order of real points. **No look passes.**

| Look | Lead [low end] | Better in | Where teams are even | Verdict |
|---|---|---|---|---|
| the rest-of-season model over points a game so far | -0.001 [-0.038] (0.483 against 0.485) | 3 of 9 | -0.008 | fails: level |
| the model with a quarter of the bench over the model | -0.025 [-0.039] | 0 of 9 | -0.046 | fails: worse |
| best lineup at dynasty value over every player added up | -0.025 [-0.049] (0.598 against 0.623) | 0 of 9 | +0.020 | fails |
| ... with half the bench | +0.002 [-0.007] | 6 of 9 | +0.024 | fails: too few to tell |
| timeline | -0.010 [-0.120] | 5 of 9 | +0.066 | fails: too few to tell |
| lineup and timeline, half each | +0.005 [-0.061] | 6 of 9 | +0.074 | fails: too few to tell |

- **Dynasty: every player's value added up,** as the page and League's Value rank do it. Its first team was in the top 3 of 12 over the next three seasons 74% of the time (25% is luck); 33% where teams are about even, 57%, 74% and 82% as they get further apart.
- **Rest of the season: the rule says points a game so far.** The page on this branch has the model's numbers, and the two are level: first team in the top 3 of 12 63% of the time for the model (50, 56, 63, 71% from even teams to very uneven ones), 62% for points so far (54, 56, 62, 69%). The rule leaves the test no choice, and the builder can't set it aside: **the owner decides which one the page shows.** For points so far: it is what was filed, it led in six of the nine seasons, and anyone can check it by hand. For the model: it knows who is hurt, how likely he is to be back, and who has a bye, which the test left out of both (the plan said beforehand that this can only understate it; that is a view, not something tested); it is the same number as the Cheat Sheet's and the player card's; and points so far would count a man on injured reserve in full. My advice, and Fable's (Dec 30), is the model: recorded as the owner's decision against the rule, for a reason the test didn't measure, with the page saying plainly that it did no better, and with January testing the model with its injury tags against points so far.
- **The owner's decision (Dec 30, morning): points a game so far,** as the rule says ("Keep points for rest of season on the my players tab"). The page ranks by it from that day (`mypSoFar`, `mypTeams`); it starts in Week 5 and leaves out anyone with fewer than two games, as here. Kickers and D/ST, which this lab had none of, count by their team's points a game: untested.
- **Where teams are even** the timeline and the mix order them better than the plain total (0.245 and 0.253 against 0.179). That is the one place the timeline does; the mix is a little ahead at 0.35 and 0.5 too (0.628 against 0.623, 0.719 against 0.713). It was never a look on its own; not acted on.
- **What it can't say:** the leagues are made up, rosters stay as they were, and no pick is counted.
