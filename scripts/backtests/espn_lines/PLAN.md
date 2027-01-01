# J153: ESPN again on four older seasons, and its stat lines

Filed Jan 1 2027 with its code, before any of it is scored. Two looks, 97.5% ranges. Builder: Opus 5.6.

**Where it comes from.** The owner, this morning: "sounds like nothing was found to make our projections, prospects, and rookies better?" ESPN's weekly projection is the one thing that made the weekly number closer (J24, `third_source/`), and two things about it were left:
1. Every season it was graded on (2022-2025) had been looked at many times. ESPN's file goes back to 2018, and **no score with ESPN in has ever read 2018-2021.** (Those seasons were only trained on. They have been scored for other ideas: J67, R2.)
2. J24 used ESPN's total and nothing else. The same file holds its **stat lines**: targets, catches, carries, yards, touchdowns, attempts, interceptions. Sleeper's stat lines have been in our number all along. Nobody has used ESPN's. Two forecasters a point apart because of carries are not the same as a point apart because of touchdowns.

**The rows.** Games a man played with a Sleeper number, QB to TE, 2018-2025: 42,514. J24's own rows, its hole (Week 1 of 2023, no ESPN numbers) read as no number, as its control and its January exam have it. ESPN's stats add up to its own points (0.03 off in the middle). Sleeper's file has no targets in 2018, so that one gap is 0 there.

**The forms.**
- *now:* the live weekly number. *new:* J24's, ESPN's points, its gap to Sleeper's and whether it has one. *lines:* new plus eleven gaps, ESPN's stat less Sleeper's, stat by stat. Same fit, same base, same strengths as the live form; nothing is tuned. A gap is held to what 99 of 100 men at the position show in the training seasons (`HOLD`): in the first trial one receiver who was thrown in at quarterback in 2020 moved that whole season on made-up gaps (+0.15 and +0.32).
- **2018-2021 are scored by fits on 2022-2025 alone,** so none of the four old seasons helps another. 2022-2025 are scored by fits on the seasons before, as the page's number is made.

**Look 1, ESPN's points on 2018-2021: `new` against `now`.** It holds if all five are so: the 97.5% range (player and week clusters, the wider) is under 0; lower in 3 of the 4 seasons; no position shown worse; close calls not shown worse; still lower without the late scratches (ESPN at 1 or under, Sleeper at 4 or more).
**Look 2, the stat lines on all eight seasons: `lines` against `new`.** It passes if all six are so: range under 0; at least 0.03 off the squared error (`LEAST`, a sixth of what ESPN's points took; less isn't worth eleven more numbers every morning); lower in 6 of 8 seasons; lower in both halves; no position shown worse; close calls not shown worse.

**What they mean.** Look 1 held: J24's gain isn't a lucky run of four seasons; its January exam on 2026 stays as filed, and so does the page until the owner says yes. Look 1 failed: the owner is told that it may not last, and the exam decides. Look 2 passed: held, with its own exam on 2026 beside J24's, filed before 2026 is read. Failed: ESPN goes in as points alone, and no other form of its stat lines is tried on these seasons.

**The trial** (`--trial`, `out/trial.txt`; made-up gaps, each man's taken from another man's; ESPN's own points aren't printed). No news in them: no pass, +0.006. A little news in the targets and carries: passes, -0.438 of the 0.552 that is there. A fifth as much: passes too, -0.074 of 0.114.

**Where I'd look hardest for my own error.** (a) 2018 and most of 2019 have no experts' ranks, so ESPN may have more room there than it has today: the seasons are printed one by one, and 2020 and 2021 are the like-for-like ones. (b) Both files are the last number before kickoff; a morning build sees an earlier one (J24's own open question, not answered here). (c) Our own model's numbers for 2018-2021 come from fits on the seasons before, but the correction is fitted on later ones; nothing of 2018-2021 is in it. (d) Ideas that are in the live number were picked partly on 2018-2021, which makes `now` a little too good there: that works against ESPN. (e) Third and fourth time in two days that the weekly number is asked something: both come off 2027's count.

## Result (Jan 1 2027, one run; `out/run.txt`)

**Look 1, ESPN's points on 2018-2021: holds, all five.** 19,370 games: squared error 39.82 to 39.42, **-0.397 [97.5% -0.492, -0.303], lower in 4 of 4 seasons** (-0.53, -0.51, -0.21, -0.40). QB -0.212 [-0.452, +0.019], RB -0.493, WR -0.466, TE -0.248, those three with their ranges under 0. **Close calls 56.84 to 57.41 in 100, +0.57 [+0.15, +0.94]:** the first time the gain in close calls stands by itself. Without the late scratches -0.388.
- All eight seasons: lower in 8 of 8; by seasons alone -0.299 [95% -0.446, -0.152]. That was J24's weak spot (four seasons, spread more than their weeks explain).
- **Expect less than that now.** In 2018-2021 ESPN by itself was closer than Sleeper (39.76 against 40.56) and than our number without it (39.88); in 2022-2025 it is level with Sleeper (34.74, 34.75) and the gain is -0.06, -0.23, -0.34, -0.12. Part of 2018 and 2019 is the missing experts' ranks: the two seasons with them gave -0.21 and -0.40.

**Look 2, the stat lines: no pass.** +0.033 [-0.015, +0.125], lower in 3 of 8 seasons, close calls -0.02. What ESPN knows is in its points. No other form of its stat lines on these seasons.

J24's January exam stays as filed. Nothing on the page reads ESPN.

**Beside it, a reading and no look (`against.py`, `out/against.txt`):** the number with ESPN's points in it against each source by itself, close calls right in 100, 2022-2025: 57.6 to Sleeper's 55.8, 57.7 to ESPN's 56.6, 59.4 to the experts' 57.3 (ranked games only), 57.3 to our live number's 56.8; ahead in 4 of 4 seasons against each, every range above 0. 2018-2021 the same but for one season against ESPN.
