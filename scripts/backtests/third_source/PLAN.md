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
- In proportion: our number is 0.80 closer than Sleeper's on squared error (34.74 to 33.94); this adds 0.17 to that. Points off move by 0.005 to 0.017.
- Running back is the soft spot: error lower, but close calls 59.41 to 59.10 and the range takes in 0.
- ESPN by itself is worse than either (35.68). It helps because it is wrong in other places.
- Held. Its exam is 2026 in January. Nothing on the page reads ESPN.
