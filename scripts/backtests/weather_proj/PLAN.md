# Weather in the shown projection (filed Dec 23 2026 with its code, before any of it was scored)

Owner, Dec 23: "If it effects our projections, i want it implemented immediately. That would effect the decision i'm making this season." He set the freeze on number changes before Week 18 aside for this one,
and asked for kickers and D/ST too.

## Question
Proj knows the betting line and Sleeper's line. In games with weather, does it still miss? And does moving it by a share of the Weather tab's change (`../weather_report`, 2000-2026) make it better, with the
forecast the site would have had?

## Seen before this was written
- Dec 18, the weather lab on our own number alone (Sleeper not mixed in), 2022-2026: measured rain helped QB, WR and TE; the forecast from the hours before kickoff helped WR and RB; the one from a day ahead
  helped nobody; wind, cold, snow and domes nothing. Each term was fit by itself on 2021-2025.
- Tonight's count: against players' own averages the changes hold on seasons they never saw; players in games with rain in the game-day forecast (89, 2022-2026) came in 12.8% under their averages.
- Dec 18, kickers: recorded wind of 15+ mph takes about half a point off beyond the projection (20 of 25 seasons). D/ST: weather as played added nothing to a refit of the projection.
- Nothing has been scored on the shown number.

## The form
shown x (1 + the sum over three families of [share x change])

- **change** (by position): the count's own parts, fit on the seasons before the one scored. Families: *what falls* (a little rain, rain, heavy rain, snow, heavy snow), *wind* (10-19, 20+ mph), *temperature* (21-32 °F, 20 °F or colder,
  above 85 °F). Which parts a forecast has = the Weather tab's rule (NUMBERS N203).
- **share** = left x held, each one number a family, both kept between 0 and 1.
  - *left*, what the shown number still misses: least squares over the earlier seasons' player-games, actual minus shown on shown (one level a position) and shown x change, with the weather that was measured.
  - *held*, how much of a forecast's change comes true: the slope through 0 of the measured change on the forecast's, game by game, over the other forecast seasons. No fantasy points in it. One for the game-day
    forecast, one for a day ahead.
- The relative sizes come from 27 seasons, and only three shares are learned from the projection's misses: heavy rain alone is 28 games since 2021, too few to fit position by position (the Dec 18 lab's trouble).

**Two candidates (k = 2, ranges at 95%):** A, all three families. R, what falls only.

## Rows
QB, RB, WR, TE with a Sleeper projection above 0 who were on the field (the live mix's own rows, `../stack_lab`), 2018 to 2026 Week 15; full PPR, QBs at -2 an interception. Shown = Sleeper + our share x (ours - Sleeper), ours fit on
the seasons before each one. Repeated on the exact shipped form (with the learned correction) for 2022-2026. Forecasts exist from 2022 (game day) and 2024 (a day ahead); measured weather for all of it. 2026 stops at Week 15.

## Tests
1. **Measured weather, 2020-2026** (left from 2018 to S - 1): does Proj miss it?
2. **Game-day forecasts, 2022-2026** (held from the other forecast seasons): would it have helped?
3. **Forecasts a day ahead, 2024-2026**: the same.

Squared error against the shown number; ranges from 3,000 draws, whole games or whole season-weeks, whichever is wider. Printed beside it: absolute error, by season, by position, the average miss on the games it moves, start/sit pairs.
- **Levelled:** both sides are also scaled, season by position, so the shown number is right on average in the games it doesn't move. A number that runs high everywhere would gain from any cut; that isn't weather.
- **Shuffled:** the same forms with each outdoor game given another game's weather that season (its forecast goes with it), 200 times: how often chance does as well.

## Decision, fixed now
- **A ships if** on test 2 its range is below 0, it's better in at least 4 of 5 seasons and no position is worse with its range above 0. *Proven on forecasts.*
- **Or if** test 1 passes (range below 0, better in at least 5 of 7 seasons, no position worse with its range above 0) and test 2 points the same way (lower squared error, at least 3 of 5 seasons, no position worse with its range above 0). *Proven on the
  weather that fell; the forecasts agree but are too few to prove it alone.* It's said that way to the owner and to Gemini.
- Both ways, every test it leans on has to show lower squared error levelled too.
- R by the same two rules. If both qualify, A only if it has the lower squared error on test 2.
- If neither does, nothing ships and the tab says what Proj leaves out.
- On the shipped form the winner must lower squared error too (2022-2026, test 2).
- **How far ahead:** a build within 12 hours of kickoff uses the game-day *held*; up to 36 hours the day-ahead one, only if test 3 isn't worse than no change; farther out, no weather.
- The live numbers are then fit once on every season: *left* on 2018-2026, *held* on every forecast season, the parts as in data/weather-effect.json. January refits them with the rest.

## Kickers and D/ST (their own two tests, k = 2, ranges at 95%)
The same form, all three families, on their own projections (`../kdst_v2`: K2 for kickers, the live formula for D/ST, Weeks 3+), one row a team-game. *left* from 2004 to S - 1.
- Test 1: measured weather, 2010-2026. Test 2: game-day forecasts, 2022-2026.
- Ships by the same rule as A, with "at least 11 of 17 seasons" for test 1. K2 already has a late-season outdoor term and a dome term; what's left is over and above both.

## Tried before filing
The code was run on shuffled weather only (`--shuffle`), to see that it works: kickers, D/ST and both candidates all came out "does not qualify", as they should.

## Where I'd look hardest for my own error
- Sleeper's stored number is its last before kickoff. If its maker already cuts for rain late, *left* is small here and right for a Sunday-noon build, and too small for a Thursday one. That errs toward moving too little.
- The lines are closing lines, so they know the late forecast. The same direction.
- The forecast file has large-scale rain without showers and a chance of rain for only 504 of 882 games. The live service gives all rain and a chance every time, so live games will be classed as wet a little more often than here.
- Two sources of measured weather meet at 2021 (stations before, a weather model after).
- *held* uses the other seasons' forecasts, later ones included. It's weather against weather, no points, so nothing about results leaks.
- 2026 Weeks 1-15 have been looked at for other changes to this number (stack_lab's veto). For this question they're new.

## Results (first and only run, Dec 23; out/skill.txt, out/kdst.txt)
| | Test 1, weather that fell | Test 2, game-day forecasts | Test 3, a day ahead | Shuffled, of 200 | By the rule |
|---|---|---|---|---|---|
| QB, RB, WR, TE: A, all three families | -0.118 [-0.186, -0.050], 6 of 7 | **-0.062 [-0.119, -0.006], 5 of 5** | -0.061 [-0.130, +0.008], 2 of 3 | 0 as good on either | **Proven on forecasts** |
| R, what falls only | -0.077 [-0.132, -0.023], 6 of 7 | -0.039 [-0.085, +0.003], 4 of 5 | 0.000 [-0.046, +0.046] | 0 | Proven on the weather that fell |
| Kickers | -0.056 [-0.102, -0.006], 11 of 17 | **-0.080 [-0.136, -0.024], 4 of 5** | -0.029 [-0.112, +0.063], 2 of 3 | 0 | **Proven on forecasts** |
| D/ST | +0.013 [-0.014, +0.041], 7 of 17 | -0.009 [-0.030, +0.011], 4 of 5 | -0.025 [-0.050, -0.002] | | Does not qualify |

Squared error a player-game (a team-game for K and D/ST) against the shown number, full-sample differences; 95% ranges.

- **Chosen: A for QB, RB, WR and TE, and the kickers' form. D/ST stays as it is:** its projection reads the opponent's implied total, and the weather is in there.
- **On the exact shipped form** (with the learned correction) A lowers squared error by 0.036, which is what the rule asks, but its range crosses 0 [-0.089, +0.022]; 4 of 5 seasons. The correction already trims some of it: that number ran 0.24
  too high on the games A moves, against 0.41 for the fixed blend, and 0.05 too low after. Levelled -0.055 [-0.115, +0.002]. That number runs 0.07 low on every other game too, so after the change weather games miss by what the rest do.
  **The site quotes this one** (4 of 5 seasons), not the fixed blend's 5 of 5: it's the number people see.
- **What it does on the games it moves** (6,157 player-games in 342 games, 2022-2026): shown minus actual +0.41 before, +0.11 after; moved by -4.0% on average. Kickers +0.57 before, +0.30 after.
- **It decides few lineups:** start/sit pairs 66.92% to 66.96%.
- Better positions first: WR -0.072 [-0.138, -0.003]; QB -0.241 [-0.544, +0.069]; TE -0.025 [-0.067, +0.016]; RB -0.013 [-0.054, +0.034]. No position is worse.
- Proj misses nearly all of the change from rain (left 0.84) and wind (1.00) and about half of the cold's (0.56). For kickers 0.38, 1.00 and 0.62.

**Live shares** (left x held, fit once on every season; NUMBERS N205):

| | what falls | wind | temperature |
|---|---|---|---|
| QB, RB, WR, TE, within 12 hours of kickoff | 0.839 x 0.807 | 1.000 x 0.927 | 0.555 x 0.967 |
| the same, 12 to 36 hours | 0.839 x 0.678 | 1.000 x 0.728 | 0.555 x 0.958 |
| Kickers, within 12 hours | 0.381 x 0.918 | 1.000 x 0.903 | 0.624 x 0.918 |
| the same, 12 to 36 hours | 0.381 x 0.797 | 1.000 x 0.720 | 0.624 x 0.851 |

## After the verdict (looked at Dec 23, nothing changed for it)
- **A second calculation with separate code** (`second.py`: its own joins and fits, the live builder's own rule for a forecast's kinds) gives test 2 as -0.061 on the same 27,878 rows. It fits *left* with parts that saw the training
  seasons, so its shares are higher (rain 0.97-1.00, temperature 0.54-0.82) and the answer is the same.
- **By kind of forecast, 2022-2026** (a game can be in several): how far Proj was above what happened, for players projected at 8+ points, before and after.

| Forecast | Games | Before | After | Squared error, all rows |
|---|---|---|---|---|
| Heavy rain | 17 | +1.38 | -0.06 | -1.18 |
| Rain | 74 | +0.86 | +0.05 | -0.28 |
| A little rain | 33 | +0.22 | -0.09 | -0.19 |
| Wind 20+ | 3 | +1.96 | +0.77 | -3.34 |
| Wind 10-19 | 166 | +0.66 | +0.25 | -0.41 |
| 20 °F or colder | 14 | +1.70 | +0.77 | -1.47 |
| 21-32 °F | 40 | -0.43 | -0.68 | -0.02 |
| Above 85 °F | 49 | -0.39 | -0.83 | **+0.42** |
| Snow / heavy snow | 5 / 2 | | | too few to read |

- **Heat went the wrong way in these seasons.** It's one part of the family that passed, and it can't matter before September. Taking it out now would be picking after looking: it goes to January's refit as its own question (NOTES J45).

