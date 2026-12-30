# How much weather has moved fantasy points (for the Weather tab)

Filed Dec 23 2026 with its code, before any fantasy result was read. Owner, Dec 23: "I really like this weekly weather report. Can we add something like this under our weekly tab?" He shared an outside
weather study for ideas. Its numbers aren't used here: every number on the tab comes from this count.

**What it is.** A count for display. No projection, value, rank or odds reads it, so there is no model to pass or fail. (Later the same day the owner asked for the weather in Proj: `../weather_proj` tests a share of
these numbers against the shown projection, with its own plan and pass rule.) It answers one question: in games with this weather, how did players do against
their own other games that season?

## Window
- 2000–2026, regular season, 2026 through Week 15: 27 seasons. Weather measured during the game starts in 2000.
- Rain, wind and temperature are what was measured between kickoff and 3 hours 15 minutes later: hourly station readings for 2000–2020 (`fetch.py` names the file), the Projections lab's reanalysis file for
  2021–2026 (release `proj-lab-weather`). The schedule file's `roof` says who played indoors.
- Seen before filing, inputs only: how often each source is wet, how well they agree with the stadium's own note, and how good past forecasts were (`inputs.py`, `out/inputs.txt`).

## Classes (cut points from the outside study, the same ones as NUMBERS N132 and the Projections lab)
| Class | Rule |
|---|---|
| Heavy rain | 6 mm or more during the game, no snow |
| Rain | 1 to under 6 mm, no snow |
| A little rain | over 0 and under 1 mm, no snow |
| Heavy snow / snow | snow, half an inch or more / less. Snow = a snow reading, a snow note, or anything falling at 34 °F or colder; 10 inches of snow to 1 of water where only the water was measured |
| Wind 20+ / 15–19 / 10–14 | average sustained mph over the game, any other weather |
| 20 °F or colder / 21–32 °F / above 85 °F | average over the game, nothing falling |
| Fair | outdoors, nothing falling, wind under 10, 40–85 °F |
| Indoors | a dome or a closed roof |

A game can sit in more than one class, as real games do.

## Points
- QB, RB, WR, TE: full PPR. K: 3 / 4 / 5 by distance, 1 a PAT, minus 1 a miss (the site's standard). D/ST: standard, points allowed included.
- Compared with the same player's average in his other games that season: at least 4 others, averaging 8+ (QB), 5+ (RB, WR, TE, K) or 3+ (D/ST).
- The number shown: points in the class ÷ those averages − 1, summed over every player-game.
- Range: 3,000 draws of whole games (everybody in a game had the same weather), 90%.

## What the tab shows
- Every cell, whichever way it falls. One whose range includes 0 is marked as not clear.
- **A game's level comes from the passing game** (QB, WR and TE pooled) in its class: Big at −10% or worse, Some at −5%, Slight at −2%, None above that. The three lines are hand-set labels (NUMBERS).
- If a heavier class isn't at least as bad as the lighter one of its kind, both use the two pooled. No other change after seeing results.

## Also printed, not used for a level
- Rain (1+ mm) by era, 2000–2017 and 2018–2026. Rain with wind of 15+. Fair weather in Weeks 14–18, so cold isn't read as "late season".
- What happened when the game-day forecast called for rain (chance 50%+ or 1+ mm), 2022–2026, whether or not it came.

## Where I'd look hardest for my own error
- Two sources joined at 2021. A difference between them would look like an era effect, so each class is also printed by source.
- The reanalysis is an average over a grid cell of several miles: it finds small rain in more games than a gauge does. The 1 mm line is there for that.
- A player who leaves hurt early counts as a bad game. That is the same in every class.
- The schedule's kickoff is Eastern; the station file's is local. Each is used only with its own hours.

## After the first run (out/results.txt)
- Pooled by the rule above: wind 10–14 and 15–19 (-5.7% and -5.3%), now one class, 10–19.
- Looked at after it: wind in dry games above 32 °F. 10–19 mph is -4.2% there against -5.6% in any weather, and 20+ is -9.7% against -15.7% (70 games). Part of "windy" was rain and cold.
  The tab names every kind of weather a game has, so each needs its own part, or a wet and windy game counts the rain twice.

## Second step: the parts, fit together (filed Dec 23 before it was run; the first run had been read)
- One line a game and position: points ÷ the players' averages − 1, weighted by those averages. Least squares on yes / no terms: a little rain, rain, heavy rain, snow, heavy snow, wind 10–19, wind 20+,
  21–32 °F, 20 °F or colder, above 85 °F, indoors. Temperature counts in wet games too. The reference is an ordinary day outdoors: nothing falling, wind under 10, 33–85 °F.
- 90% ranges from 3,000 draws of whole games, as before. The same classes and cut points; nothing is dropped or added after seeing it.
- **The tab uses these parts, whichever way they fall.** A game's change for a position is the sum of its parts. Its level is the passing game's sum on the lines above (-10%, -5%, -2%).
  A change is shown as not clear when none of its parts is clear by itself.
- Check, printed: the sum of the parts against what happened in games with rain and wind of 15+, with rain and any wind of 10+, and in every game at each level.
- The heavier-is-worse rule holds here too: within a kind, a heavier part that isn't at least as bad (passing game) takes the lighter one's number for that kind, both fit as one term.

## Third step: the same sums on seasons they never saw (filed Dec 23, after the second step's results, before its run)
- For each season 2010–2026, the parts are fit on the seasons before it and added up for its games (same classes, same pooling as the final fit). Printed: what happened at each level, and the correlation of the
  sums with what happened, game by game. A check only. If the "Big" games don't come in at least 5% under, the tab says the numbers are what has happened and gives no level.
