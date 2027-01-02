# J165: the step-by-step projection again, with pace, injuries and weather in it

The owner, Jan 1 2027, after J164's answer: "Do your new projections include pace of play, player injuries that reduce usage, weather?", "Did you use some of [a public ranker] ideas for creating projections?", and then: "So try building a ground up model using
those things I mentioned." A new form, filed on its own; J164's stays as it was read.

**What is new against J164 (`steps2.py`; `teams_pbp.py` makes its team table from the play-by-play).**
- **Pace:** for both teams, plays a game, and while the game is close (win chance 20 to 80%, more than two minutes left in the half) seconds between plays and the share of throws; no-huddle, throws over what was expected, sacks, scrambles. First the plays his team will run, then how many are throws, then the rest as before.
- **Injuries that cut a man's snaps:** his share of the snaps is now a step of its own, from his past share and from what was known before the game: the last practice, whether he was listed as questionable, games just missed, games since he came back, his last game's snaps against his usual, and what kind of injury. His
  targets, carries and throws then read those snaps.
- **Weather:** rain, snow, wind and temperature for games outdoors (the Weather tab's own lines, N203), in his team's throws and in what a throw is worth.
- **The starting quarterback,** which J164 named as not tried: his own yards a throw, interceptions and runs before this game, and whether he's new.
- Everything else, and every other hand-set number, is J164's (N352); the few new ones are N353. Each season from the seasons before it, from 2013.

**The seasons.** 2018-2021 for development (J153's rows: 19,370 games, men who played and have a Sleeper number). 2022-2025 would be the one real test. 2026 is never read.

**What was seen before this page was filed.** The steps on 2016 and 2017 only, 12,102 games: squared error on the points 34.39 with J164's build and 33.43 with this one (quarterbacks 51.59 and 46.50, backs 38.60 and 37.79, receivers 35.77 and 35.35, tight ends 20.85 and 20.52); its snaps against the real ones correlate 0.857, and 0.844 with the
injuries left out. The build's settings were fixed then. Nothing of it was scored on 2018 or later. The scorer was tried on made-up numbers only (`--selftest`). `check_leak.py` scrambles everything that happened in 2019 Week 10: no input for that week or before moves (57 inputs, 3,880 team-games and 39,518 rows).

**The rule (`read2.py` prints it).** J153's and J164's line: in the live mix, fitted on 2022-2025 and read on 2018-2021, its number and the gap to Sleeper's as two more inputs have to take **at least 0.03 off the squared error, with the 95% range below 0**, and still help (any amount) with ESPN's number in, since that may be on from September.
If so it earns one look on 2022-2025, under a new plan, with the forecasts that stood before those games in place of the weather that fell. If not, it stops here and 2022-2025 stay unread.

**Read beside it, no rule hangs on any of it:** the number by itself against J164's, our own model's and Sleeper's, by position; and the same build with each of pace, injury, weather and the starter left out, so the owner can see what each idea is worth.

**Two things lean its way, so a miss is a real miss.** (a) The weather is what fell, not what was forecast. (b) The starting quarterback is the man who started, known in most weeks by Friday but not in all.

**Where I'd look hardest for my own error.** (a) A feature that knows the game itself: a man's snaps, practice and games missed must all stand before kickoff; `snap_last`, `listed_last`, `missed` and `since` are shifted by a game within a season, and the last practice is the injury report's own. (b) Rows are men who played, so "he played" is known to every
number here, Sleeper's too. (c) Team names that moved (OAK, SD, STL). (d) 2018-2021 is scored by a mix fitted on 2022-2025, whose steps were learned partly on 2018-2021: that could only flatter it.

## Result: a better projection by itself, and it still stops here. 2022-2025 weren't read
`out/read2.txt`, one run, Jan 1 2027, 6:26 pm; the plan and code were committed just before (12ccbf99).

- **By itself it is the best number of our own so far.** 2018-2021, 18,381 games: it misses by 4.79 points a game, J164's build by 4.83, our own model by 5.02, Sleeper by 4.75. Closer than our own model at all four positions, and than Sleeper at quarterback (6.21 to 6.30) and tight end (3.56 to 3.58); squared error 0.426 under J164's [95% -0.667, -0.195], lower in all
  four seasons, and still 0.844 over Sleeper's [+0.339, +1.377]. In ordering two startable men it is level with our model: 62.8 and 63.0 in 100 (Sleeper 64.0), behind it at tight end and receiver, ahead at quarterback.
- **What each idea is worth** (squared error the build gains by having it). **Injuries +0.251** [+0.131, +0.375], all four seasons, all four positions; on the 3,234 games with a real injury question +0.529, and there it misses by as little as Sleeper (4.21 and 4.21, our model 4.71). **The starting quarterback +0.205** [+0.028, +0.402], nearly all of it at
  quarterback. **Weather +0.016** [-0.042, +0.077]: nothing to measure, also not in the 5,247 games with any. **Pace -0.087** [-0.193, +0.012]: no help, most likely a little worse.
- **In the live mix: -0.036, over the 0.03, but the range reaches past 0** [-0.071, +0.004], and with ESPN in -0.003 [-0.032, +0.031]. Startable pairs don't move (62.7 and 62.7). Both halves of the rule were needed, so it stops.
- **Why, most likely:** the mix has Sleeper's stat line, the experts' ranks and our own model in it, and all three already lean on who is hurt and who starts. The live number also has the questionable tag, the missed practice, the snaps lately and, close to kickoff, the weather as inputs of its own.

**Not tried:** a build of its own for each position (everything here is learned on all four together, the position being one input); leaving pace out for good.
