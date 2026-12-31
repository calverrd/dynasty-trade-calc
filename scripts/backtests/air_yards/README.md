# Air yards at receiver (run once, Dec 28 2026)

**Answer: no.** Once points a game and draft-day odds are known, air yards add nothing to the order of receivers for Years 2-4. Closed for receivers. Plan, rule and code were filed before the run (PLAN.md). Fable's check (Dec 28): stands.
Classes 2011-2023, 399 receivers with 2+ games available, each class held out, on top of the new Years 2-4 odds (branch `rookies-whats-next`, 8cfd02c). 2026 not read.

| | Pairs right | Error over six marks |
|---|---|---|
| Today | 90.0% | |
| With air-yard share and air yards a game | 90.0%, +0.00 | 0.0000 |

Rules 1, 2, 3 and 5 fail.

**Why exactly zero.** An input was only allowed to push up. Beyond points a game, more air yards pointed *down* in 13 of 13 fits (out/after.txt): of two receivers with the same points, the one who needed more air yards for them did slightly worse. (The 13 fits share most of their players; class by class the error is lower in 8 of 12.) So this tested "more is better". With both inputs free to push either way (Fable's look): +0.23 pairs [95% -0.02, +0.48], error -0.0010 [90% -0.0029, +0.0010]. It still fails. The search would have found an input worth about 1.4 more pairs in 100 most of the time, and one worth 0.5 never, so a small effect could be missed.

**One weak lead, not a finding: yards per air yard** (how much of the downfield work he turned into yards). Printed with no verdict, one of six side readings: error -0.0029 [90% -0.0050, -0.0009], up in 13 of 13 fits, but the order hardly moves (+0.14 pairs, range through 0). Over all eleven things printed its range crosses 0, and 148 of the 319 receivers with a value have so few air yards (under 300) that more than half their number is the league average. Its kin, yards a route, failed here before. If looked at again, on classes not used here, with its own plan.

Beside the Late-Round Year 2 Model on the 33 receivers of 2022-23 he scored, graded on Years 2-4: his 84.7% of pairs, the new tab 83.3%, points a game alone 77.9%. Inside luck.

## Where I'd look hardest for my own error
1. The one-way rule was set from what I expected. It hid the direction until after.py.
2. 14% have no receiving line, so nothing is learned about them.
3. These classes have been used for 30-odd forms; yards per air yard is the best of six side readings.
