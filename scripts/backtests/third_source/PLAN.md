# J24, first half: ESPN's weekly projection as a third source

Filed Dec 31 2026 with its code, before any ESPN number is set against a result here. One look, one form, scored on 2022-2025. It is the ESPN slot of 2027's weekly budget, used early (REGISTER, "What this list leaves out").

**Where it comes from.** The owner, tonight: "They don't all have to be my ideas. You can try other things." and "Push harder." The live weekly number (S4) is our model, Sleeper's projection, the experts' consensus and team context. ESPN's has been on the list since December (J24): on the blend before the consensus it took 0.021 off the miss at receiver and 0.024 at tight end, and quarterbacks gained nothing. That was seen before this was written, on these same seasons; so was every other number S4 is made of. Since then the consensus went in, which gained at the same two positions, so less is expected.

**The data.** ESPN's projections for 2018-2025 from this repo's own public release `proj-lab-espn`, standard fields, points per reception scoring like Sleeper's. The number on file is the last one before kickoff. One week of 2026 was checked on Dec 22 (J24's note in JANUARY_PROCESS section 3): a Saturday snapshot and a fetch after Monday's game agree within 0.1 for 95.5% of players. Coverage of the games we score is 98.8 to 100% at every position and season (`--check`, no result read). ESPN and Sleeper go together at 0.954 and are 1.26 points apart.

**The form.** Three more columns in S4's own correction fit: ESPN's number (Sleeper's where it has none), ESPN less Sleeper, and whether it has one. Same fit, same folds (each season by the ones before it, from 2018), same base, nothing else changed. `--selftest` shows the copy without ESPN equals the live form to the digit.

**The rule.** All five:
1. squared error over the four positions lower, the whole 95% range (player and week clusters, the wider) under 0;
2. lower in at least 3 of the 4 seasons;
3. close calls (two at a position in a week within reach of each other, `cons.py`'s `ss`) right at least as often;
4. no position worse with its whole range above 0;
5. still lower once the late scratches are left out: ESPN at 1 or under where Sleeper still has 4 or more. Those are news that came in late, not a better forecast.

**The trial.** A made-up third number with no news in it fails (+0.002); one that goes 4% of the way from Sleeper's number to what happened passes every line (-0.472, 4 of 4 seasons). So the test can see a small gain.

**What a pass means.** Held. The seasons are long used, so the real exam is 2026, which has never been scored with ESPN in: Weeks 1-18, once, in January, with the same five lines except the seasons one. Then the daily build needs ESPN's number each morning, and the owner decides. A no means ESPN isn't tried again in this form on these seasons.

**Hand-set numbers.** The late-scratch line (1 and 4) is a guess made before the run, used only in the check.

**Where I'd look hardest for my own error.** (a) ESPN's filed number is the last before kickoff; a page built that morning sees an earlier one. Sleeper's file has the same fault, so the two are level, but the gain on the page may be smaller. Line 5 is there for it. (b) Players joined by ESPN id; a wrong id would only add noise. (c) The games are ones a man played; ESPN marking a man out early helps nobody here.

## Result (Dec 31 2026, one run; `out/run.txt`): passes

2022-2025, 23,144 games. Squared error 33.91 to 33.74, -0.168 [95% -0.240, -0.094], lower in 4 of 4 seasons. Close calls 56.94 to 57.25 in 100. By position: QB -0.203 [-0.408, -0.004], RB -0.155 [-0.334, +0.014], WR -0.204 [-0.335, -0.080], TE -0.104 [-0.184, -0.029]. Without 238 late scratches -0.182, 4 of 4. Against the experts on ranked games: 58.91 to 59.47 in 100, theirs 57.2 to 57.5 (the pairs counted shift a little with the number).
- In proportion: on the games with an ESPN number ours is 0.80 closer than Sleeper's on squared error (34.74 to 33.94) and with ESPN in 0.96 (33.78). Points off move by 0.005 to 0.017 a game. These seasons have been looked at many times, and both numbers are the last before kickoff.
- Held. Its exam is 2026 in January. Nothing on the page reads ESPN.

## After the checker's read (Fable 5.2, Dec 31 2026): the pass stands, three statements above don't
**ESPN's file has no numbers for Week 1 of 2023:** 0 for 86% of that week's scored men; no other week of 2022-2025 is over 7.8% (of the men Sleeper has at 4 or more, 86% there and 1.7% at most in any other week of 2018-2025). The lab read those zeros as forecasts.
- "238 late scratches" is 33: the other 205 are that week. Line 5 holds with 33 as well.
- "ESPN by itself is worse than either (35.68)" is wrong: without that week it is 34.74 to Sleeper's 34.75, level.
- The hole worked against ESPN: +0.831 in that week, -0.182 in the other 71.
**A control, not a new form** (`--hole`, `out/hole.txt`): that week read as "no number", the form's own rule for a man without one. All five lines again: -0.185 [-0.256, -0.114], 4 of 4; QB -0.133 [-0.311, +0.044], RB -0.215 [-0.388, -0.051], WR -0.237 [-0.368, -0.118], TE -0.084 [-0.160, -0.016]; close calls 56.82 to 57.28. Fable's own run of it agrees. The filed result stays the one above.
**What isn't solid:** the gain in close calls (+0.31 in 100 [-0.10, +0.72] by weeks; +0.46 [+0.08, +0.84] with the hole mended) and the lead over the experts' order. They are about the size of the noise and aren't quoted as a finding. Running backs' dip in close calls is inside luck (-0.31 [-0.93, +0.28]; -0.05 [-0.59, +0.48] mended); backs stay in, since leaving them out would be a second form picked after the result.
**Where the gain is:** in the 16% of games where ESPN and Sleeper are 2 to 5 points apart (79% of it); within half a point there is none. It isn't the injury list: -0.165 among men with no tag at all. No sign that ESPN's file knows the result or the inactives better than Sleeper's.
**Still unknown, and the biggest thing:** both are last numbers before kickoff. What a morning build would gain can't be tested on these files.

**January's exam (fixed now, before any 2026 number with ESPN is scored):** first `--check` on the 2026 file, which reads no result: a week where more than 20% of the men Sleeper has at 4 or more stand at 0 (`HOLE`) is read as "no number" (`mended`), as in the control. Then the five lines once on 2026, Weeks 1-18 (the line on seasons falls away), with running backs' close calls printed on a line of their own.

**Amendment 1 to January's exam (Jan 1 2027, 2:00 am Chicago; ESPN's 2026 file hasn't been fetched and no 2026 number with ESPN has been scored).** The five lines were written for four seasons. On one season they would turn a real gain away: in 600 made-up seasons of 18 weeks drawn from 2022-2025, a gain as big as the one seen passes as filed 72 times in 100 (its own 95% range clears 0 in 82, close calls come out even or better in 84), and 2022 and 2025 by themselves don't clear 0 either (`power.py`, `out/power.txt`). So, before any of it is read:
1. 2026's own gain is **0.09 or more** in squared error, half of what 2022-2025 showed (`HALF`), in place of "its range is under 0". The range is printed beside it.
2. Close calls aren't shown worse (the 95% range by weeks isn't wholly under 0), in place of "no worse".
3. No position is shown worse, and the gain is there without the late scratches, as filed.
A gain as big as seen passes these 91 times in 100, half of it 55, none of it 10, and as much harm as it seemed to help 0 (as filed: 72, 26, 4, 0). So this is easier to pass by luck than what was filed (10 in 100 against 4), on top of four seasons that already stood at 95%: the exam is there to catch a surprise. **Those rates are too sure (Fable, check 27):** they deal weeks from four seasons as if seasons were alike, and the four differ more than their weeks explain (-0.06, -0.28, -0.30, -0.11; a spread that wide comes up in 2 of 100 deals). With seasons that differ that much on their own (`power.py`, the second block), a gain as big as seen passes 78 times in 100, half of it 51, **none of it 22**, harm 1. So a pass in January is a second good sign, not proof: nobody is to be told it has a 1-in-10 chance of being luck. It also says how sure the first half is: by seasons there are four, all lower, -0.185 on average, and a range drawn from those four alone, -0.38 to +0.01, just reaches 0. The lines stay as they are. **What a no means:** ESPN stays out, and 2027 is the next look.
`lab.py --jan` is the exam: it stops unless 2026 is final and whole in every file it reads and every week has the experts' ranks, the team context and ESPN's number, files its answer before it shows it, and runs once. `--practice` runs the same steps on 2025, seen before: 0.12, four yeses, and five broken files stop it.

## The build, written ahead and off (Jan 1 2027)
The owner's standing word: "Write it hold it but if you think you can test it ahead of time do it". `scripts/proj/espn_week.py` reads ESPN's page for the week (one request a build), `mix.py` takes its three inputs through a model file of its own, and `build_proj.ESPN_ON` is off: nothing is asked of ESPN and no number moves. `export_espn.py` writes that file from this lab's own fit; a rehearsal on 2018-2025 gives the page's code and the fit the same number on 42,514 rows (largest gap 7e-09), and fed a week at a time as the build does, on 2025, 4e-09. The file isn't in the repo. `tests/proj/test_mix_espn.py`: off is off, a bad or empty page gives the number from before exactly, and the log keeps ESPN's number and ours without it, so the mornings can be graded from the first week. That answers "what a morning build would gain", which these files can't.
