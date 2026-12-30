# J82. Ranking a league's teams for My Players (filed Dec 29 2026 with its code, mended Dec 30 after Fable's check, before any real result was read)

Owner, Dec 29, on a new My Players page: "A section that shows my starter rankings amongst my league mates for the week as well as a filter to adjust for rest of season and dynasty ... That might mean you have to do some backtesting on how to rank teams based on rest of season and dynasty ranking." And, for this work: the long run is two to three years.

**What is known.** Player by player, this week's projections and the rest-of-season model are tested (NOTES; N195). As a team, one thing: in 152 chains of real dynasty leagues (414 pairs of seasons, base 2020-2024; winter_types), January's dynasty value ranked next season's teams about as well by best lineup (rank match 0.485 with wins, 0.503 with Max PF) as by whole roster (0.446, 0.511). Nobody has asked it of three seasons, or of the rest-of-season model.

**This week isn't tested here.** The page adds up the best lineup of our own projections, which are graded every week.

## The leagues
- J74's prices and page values: summers 2015-2023 (nine; startup drafts start in 2015, 2023 is the last class whose third season is over). Four league types: three of 12 teams, which decide (A, C, D), one of 24 (B), printed.
- **Teams of unequal strength.** J74's leagues are snake drafts, so every team is worth nearly the same (totals spread by 3%). After a few years real leagues aren't like that. Here a team with a head start picks faster (`uneven`). Four kinds, 30 leagues each a type and summer: head starts of 0.35 (`uneven`, totals spread by 13%; the kind that **decides**), 0 (`level`, 3%; a form that passes may not be worse there), 0.2 and 0.5 (8% and 17%, printed). No real league's spread is at hand: the rosters read for winter_types weren't kept.
- **What each team did:** its real points as it stood, week by week, an empty spot at replacement level (J74's scorer). No trades, no pickups.

## Rest of the season
After Weeks 4, 6, 8, 10, 12 and 14 of 2019-2023, through Week 17. Five seasons: the model needs 2016-2018 to learn from, and the rosters can't hold a rookie of 2024 or later (shut until January). Each season's predictions come from earlier seasons only (pred.py), without the injury tags the page adds, so this can only understate the model.
- **sofar** (what anyone can do by hand): the best lineup by points a game so far.
- **model** (the page's Cheat Sheet numbers): each week's best lineup, points a game times the chance to play, byes out.
- **bench**: the same and a quarter of the bench.
- Real points: each week the best men who played, by their two places in the two ratings averaged. (The average of the ratings themselves would lean to points so far, which spreads more.) In hindsight's best lineups: printed.
- **Looks (2):** model over sofar; bench over model.

## Dynasty
In September, for that season and the next two together.
- **total**: every player's value added up. It is what League's Value rank does (with picks), so it is the one to beat.
- **start**: the best lineup at dynasty value. **half**: the same and half the bench. **years**: League's Team timeline (this season's values, aged by the page's curves), its three years averaged. **mix**: start and years, half each.
- **Looks (4):** each over total.

## The rule (N281)
The figure is the rank match (Spearman) between a form's order of the teams and the order of their real points, a league at a time, averaged over a summer's leagues and the three 12-team types. A form **passes** over the one it has to beat with: (1) a low end above 0, one-sided, 5% shared by the looks of its half (98.75% over nine summers, 97.5% over five seasons), **and dynasty's range made twice as wide**; (2) better in 7 of 9 summers, 4 of 5 seasons; (3) better in each 12-team type; (4) not worse where teams are even.

**Why twice as wide.** Neighbouring summers share two of their three seasons, so nine summers aren't nine. Where all of a summer's luck is its seasons', the plain range would let luck through 10% of the time a look, not 1.25%. Twice as wide: 1.6% at worst, 0.3% when half is shared (check.py deals such summers). The three summers that share no season (2015, 2018, 2021) are printed; as a rule they changed nothing.

**What it can and can't find.** A lead has to be this big to pass, in points of rank match, going by the trial: 0.026 for the best lineup, 0.010 with half the bench, 0.037 for the timeline, 0.028 for the mix; 0.010 for the rest-of-season model, 0.006 for its bench. (On dealt results; real ones may swing more from summer to summer, and then the bar is higher.) The real-league check above had best lineup over whole roster at +0.039 with wins and −0.008 with Max PF: a lead of that size is about the smallest this test can find. A fail beside a lead above 0 means "too few to tell", and will be written that way. The page then stays with the plain form, which is the safe way to be wrong.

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
5. Nine summers with overlapping seasons; five seasons for the other half. A miss may mean too few to tell.
6. **The rest-of-season model's own form and settings were chosen with 2018-2025 in view** (N195), so the model look is a little flattered; and 2019's weights rest on one earlier season.
7. Values are startup drafts' places turned into the page's scale, not KeepTradeCut's own.

## Seen before filing
- 200 trials with each league's results dealt among its teams: average leads within 0.0005 of 0, passes 4 of 1,200. No real rank match was read.
- How alike the forms are, from the values alone: total and half 0.98, total and start 0.90, total and mix 0.87, total and years 0.79; model and sofar 0.80, bench and model 0.93. So the most any look can gain is small.
- `check.py`: 50 of 50 with the predictions folder given.

**Fable's check of the first version (Dec 29): fix first.** The dynasty range ignored that summers share seasons; the plan didn't say how big a lead it could find; the real lineups leaned to points so far; uneven leagues favour `total`; nothing tied the predictions to the code that made them (now `ros.json`, checked by `made_by`); seven planted faults got past the self-test. Mended above, and 30 leagues a type and summer instead of 10.
