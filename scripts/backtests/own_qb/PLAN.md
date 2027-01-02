# J167: a weekly number for quarterbacks built on their own, in the place of our old model (filed Jan 1 2027, before its one run)

**The owner:** "Each position might need its own projections model" and "If there are other things you can think, try them out."

**Why now.** J166's lead: a build per position helped the live mix at quarterback and nowhere else, read on the seasons it was found on. This is the quarterback build done properly, and the one look on seasons no step-by-step number has been scored on.

**The build (`qb.py`, `qb_pbp.py`).** From the public play-by-play, one row a quarterback a game. Then, step by step: how often his team drops back; his share of it; how many of those end in a sack or a scramble, so how many throws are left; the runs called for him; yards, touchdowns and interceptions a throw, from his own record (what a dropback is worth, accuracy over
expected, depth, deep throws) and what this defense gives up; rushing yards and touchdowns. Beside it a fit straight on the points from the same inputs. **The number is the average of the two.** Each season is learned on the seasons before it, from 2013. 2026 is never read.

**What was tried, all on 2016-2021 by itself (3,720 games a quarterback played; squared error):** J165's build for everybody 50.99; J166's for quarterbacks 50.34; this one 49.95. How fast the past fades, ten settings (half in 6, 10, 16 or 30 games; a season gone by counts 1, a half or a quarter): 49.95 to 50.29, the longest memory best; taken: half in 30 games, no
extra fade by season. A defense's memory, two others: 49.95 and 50.02 (left at 8 games and a half). Recent form as inputs of its own 50.23; his past read against the defenses he met 49.98; draft spot and years in the league 49.96: none taken. His receivers' projected yards as an input couldn't be built before 2016 and wasn't tried. Averaged with J166's number: 49.80, not taken (two builds to keep for 0.15).

**Seen in the live mix on 2018-2021 before filing (1,894 quarterback games, fitted on 2022-2025):** this build -1.68 [-2.41, -0.99] on 60.4, 4 of 4 seasons (-3.10, -2.11, -0.97, -0.85), with ESPN in -1.61; averaged with J166's -1.60; J166's -1.39; half this and half our old model -0.99. By itself on 1,829 of those games: 59.50, our old model 64.71, Sleeper 62.30.
Those are the seasons it was made on, and our old model had few seasons behind it in 2018: expect less.

**The one look (`lab.py --run`).** The live mix on 2022-2025, each season fitted on the seasons before it as the live form is, with this number in the place of our old model's **at quarterback only**: in the blend (our share there is 60%) and in the inputs. Everybody else keeps what they have.

**The rule.** On the quarterbacks' games: at least 0.3 off the squared error, its 95% range below 0, lower in 3 of 4 seasons, lower with ESPN's number in, no fewer close calls right; and everybody else's squared error not up by more than 0.03 (the mix is one fit, so theirs moves a little).

**If it goes the right way but its range crosses 0,** 2026 is added in January, once Week 18 is final and after J24's exam is saved: the same form, the five seasons 2022-2026 together, the same rule with 4 of 5 seasons. Nothing else is asked of 2026 by this lab. Two chances at a one-sided 2.5% each: a build that adds nothing passes at most one time in twenty. If it goes the wrong way, it stops.

**If it passes** it is built for the morning job in January, held until after Week 18 like every number, and checked by Fable first: the play-by-play of this season has to be read every Tuesday (one public file), and the live model refitted with it. It doesn't go live on this page's word alone: the refit with 2026 in is scored beside today's model first.

**Looks.** One of 2027's eight on the weekly projections' 2022-2025 data; J24, J137, J139 and J153's two come off the same count, so this is the sixth.

**Checked before filing.** `qb.py --leak`: every quarterback's 2019 Week 10 changed; of 38 inputs none moves in the 3,982 rows up to that week, 32 of Week 11's 34 rows do. `lab.py --selftest`: a number that knows part of the result passes, Sleeper's plus noise fails, our old model in its own place changes nothing at all (0.000 everywhere).

**Where I'd look hardest for my own error.** (a) Rows are men who played, so a quarterback ruled out an hour before kickoff isn't in it, for any of the numbers compared. (b) Who starts is read from the schedule file's starter, known before kickoff but not always on a Tuesday; our old model reads snaps and the depth chart instead. Part of the gain may be that: on a Tuesday after an injury the live job
would have to take the starter from the depth chart. (c) The play-by-play is the finished, corrected file; on a Tuesday a few plays still change. (d) The live mix is fitted once for all four positions: the others' small move is part of the price.

## Result (run once, Jan 1 2027, 6:49 pm Chicago; `out/run.txt`): no pass, the right way
**In the live mix, 2,196 quarterback games of 2022-2025:** squared error 54.41 to 54.19, **-0.218 [95% -0.835, +0.420]**, lower in 3 of 4 seasons (2022 -0.46, 2023 -0.83, 2024 +0.94, 2025 -0.54); average miss 5.869 to 5.849; close calls right 51.70 to 52.36 in 100 (2,590). With ESPN's number in -0.158 [-0.739, +0.447], 3 of 4. Everybody else +0.003 [-0.006, +0.013]. Short of the 0.3, and its range crosses 0.

**By itself, 2,119 games our old model has a number for (average miss, squared error):** our old model 5.990, 56.93; the new build **5.938, 55.91**; Sleeper 5.957, 56.18. It was the closest of the three in 2022, 2023 and 2025 and clearly the worst in 2024 (63.76, 59.50 for our old model, 57.98 for Sleeper).

**What it says.** About an eighth of what it took off on the seasons it was made on (-1.68). Most of that gain was our old model being short of seasons in 2018 and 2019, as the plan warned. What is left is small. By the plan 2026 is added once in January (the five seasons together, 4 of 5); nothing else about this build is tried on 2022-2025, and what went wrong in 2024 isn't used to mend it.

## January's second look: how to run it (written and practised Jan 1 2027, after the first look; the rule above is unchanged)
With 2026 final, the lab files rebuilt (JANUARY_PLAN step 1a), ESPN's 2026 file in and **J24's answer on file** (`third_source/out/jan.txt`; without it `--jan` stops):
1. `step_by_step_two/teams_pbp.py 2012` to `2026` (its tables go to TMPDIR, which is then PBP_DIR); `own_qb/qb_pbp.py FOLDER 2012 ... 2026 --jan` (FOLDER is QBG_DIR).
2. `own_qb/qb.py NUMBER.pkl --jan`. It stops when either table misses a game that was played.
3. `own_qb/lab.py NUMBER.pkl --jan`, once. Its printout is filed as `out/jan.txt` before it is shown.

**Practised.** `lab.py --practice` walks the second look's steps with 2025 in 2026's place and gives the first look's numbers back to the digit. `--jan` stops today (the season isn't final), `--run` stops (spent). Steps 1 and 2 were walked once on 2026's Weeks 1-15 to see that they run: 540 rows, none without a number, the 6,403 older rows the same as before; a table without Week 9 stops it. Nothing of 2026 was scored
or printed but the count, and what it made is deleted.

## After the check (Jan 2 2027, check 49; written before 2026 is read, nothing in the rule changes)
- **January's look will almost surely say "no pass", whatever the build is worth.** For the five seasons' range to clear 0 the gain over all of them has to be about -0.57, so 2026 alone about -1.9; the best season so far is -0.83. From the first look's range: under 1 chance in 100 if the build is worth what the first look says, about 6 in 100 if it's worth a whole point.
  So a "no pass" in January means "too small to see on five seasons", not "a build for quarterbacks adds nothing". It doesn't go live either way, and a near miss gets no third look.
- **Three inputs are game day's, not Tuesday's:** the schedule file's starter (`qb_start`, `q_new`), its spread and total, and the week's last injury report. None holds the game's result. `qb.py --leak` scrambles results only, so it can't see them. If it ever passes, it's scored again with the depth chart's starter before the morning job takes it.
