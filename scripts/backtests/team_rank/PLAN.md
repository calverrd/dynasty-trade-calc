# J82. Ranking a league's teams for My Players (filed Dec 29 2026 with its code, before any real result was read)

Owner, Dec 29, on a new My Players page: "A section that shows my starter rankings amongst my league mates for the week as well as a filter to adjust for rest of season and dynasty ... That might mean you have to do some backtesting on how to rank teams based on rest of season and dynasty ranking." And, for this work: the long run is two to three years.

**What is known.** Player by player, this week's projections and the rest-of-season model are tested (NOTES; N195). As a team, one thing: in 152 chains of real dynasty leagues (414 pairs of seasons, base 2020-2024; winter_types), January's dynasty value ranked next season's teams about as well by best lineup (rank match 0.485 with wins, 0.503 with Max PF) as by whole roster (0.446, 0.511). Nobody has asked it of three seasons, or of the rest-of-season model.

**This week isn't tested here.** The page adds up the best lineup of our own projections, which are graded every week.

## The leagues
- J74's prices and page values: summers 2015-2023 (nine; startup drafts start in 2015, 2023 is the last class whose third season is over). Four league types: three of 12 teams, which decide (A, C, D), one of 24 (B), printed.
- **Teams of unequal strength.** J74's leagues are snake drafts, so every team is worth nearly the same (totals spread by 3%). After a few years real leagues aren't like that. Here a team with a head start picks faster (`uneven`), and the totals spread by 13%. Ten leagues a type and summer. J74's three even leagues are printed beside them and decide nothing.
- **What each team did:** its real points as it stood, week by week, an empty spot at replacement level (J74's scorer). No trades, no pickups.

## Rest of the season
After Weeks 4, 6, 8, 10, 12 and 14 of 2019-2023, through Week 17. Five seasons: the model needs 2016-2018 to learn from, and the rosters can't hold a rookie of 2024 or later (shut until January). Each season's predictions come from earlier seasons only (pred.py), without the injury tags the page adds, so this can only understate the model.
- **sofar** (what anyone can do by hand): the best lineup by points a game so far.
- **model** (the page's Cheat Sheet numbers): each week's best lineup, points a game times the chance to play, byes out.
- **bench**: the same and a quarter of the bench.
- Real points: each week the men who played, set by the average of the two ratings, so neither gets its own lineups. In hindsight's best lineups: printed.
- **Looks (2):** model over sofar; bench over model.

## Dynasty
In September, for that season and the next two together.
- **total**: every player's value added up. It is what League's Value rank does (with picks), so it is the one to beat.
- **start**: the best lineup at dynasty value. **half**: the same and half the bench. **years**: League's Team timeline (this season's values, aged by the page's curves), its three years averaged. **mix**: start and years, half each.
- **Looks (4):** each over total.

## The rule (N281)
The figure is the rank match (Spearman) between a form's order of the teams and the order of their real points, a league at a time, averaged over a summer's leagues and the three 12-team types. A form **passes** over the one it has to beat with: (1) a low end above 0, one-sided, 5% shared by the looks of its half (98.75% over nine summers, 97.5% over five seasons); (2) better in 7 of 9 summers, 4 of 5 seasons; (3) better in each 12-team type; (4) dynasty only, better over 2015, 2018 and 2021, the summers whose three seasons don't overlap.

**What the page ranks by** (it is a new page, so this decides what it is built on, not a change to a live number):
- Rest of the season: the model if it passes; with the bench if that passes over it too; points a game so far if the model fails.
- Dynasty: of the forms that pass, the one with the biggest lead; if none does, total, the same as League's Value rank.
- Either way the page says how good the order was: how often its first team ended in the top 3 of 12, against 25% by chance.
- The page's score out of 100 is a team's figure over the best team's. For `mix`, which has no unit, 100 for the best and the others by their distance; not used unless it passes.

## Where I'd look hardest for my own error
1. **The leagues are made up.** Men go by price with some noise; real teams are built by trades and pickups, and change over three years. The real-league result above is the check on that, for one season.
2. **How unequal the teams are is my judgement** (N281). The more unequal, the better `total` looks. If the even leagues say the opposite, that is said.
3. **Three seasons of points favour the men who play now.** A roster of prospects can be worth more in a trade than it will ever score. That is what "dynasty" means here: points over three seasons, not price.
4. The page's age curves were read off 2015-2024, seasons in this window; so `years` and `mix` are a little flattered.
5. Nine summers with overlapping seasons; five seasons for the other half. A miss may mean too few to tell.
6. Values are startup drafts' places turned into the page's scale, not KeepTradeCut's own.

## Seen before filing
- 100 trials with each league's results dealt among its teams: average leads within 0.002 of 0, passes 11 of 600. An earlier version on J74's even leagues alone: 16 of 1,200. No real rank match was read.
- How alike the forms are, from the values alone: total and half 0.98, total and start 0.89, total and years 0.80, model and sofar 0.80. So the most any look can gain is small.
- `check.py`: 35 of 35.
