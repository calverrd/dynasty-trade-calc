# Gemini's weekly projection handoff, checked (Dec 25 2026)

PLAN.md and lab.py were filed first (3c8c89c); out.txt is the only run. 42,514 player-games, 2018-2025, on the live form's own inputs. No 2026 result was read.

**One of its finds is real: `last_snap`,** a player's snap share in his last game with a stat line. The builder has his last game's points but only 3- and 4-game averages of his snaps.

| Squared error against the live form | All eight seasons [98.75%] | 2018-2021, new to Gemini | 2022-2025 | Conditions |
|---|---|---|---|---|
| **D. last_snap in our model and the correction** | **-0.036 [-0.058, -0.015], 8 of 8** | -0.031 [-0.057, -0.005], 4 of 4 | -0.041 [-0.064, -0.019], 4 of 4 | **PASS** |
| C. last_snap in the correction only | -0.015 [-0.024, -0.006], 8 of 8 | -0.010, 4 of 4 | -0.019, 4 of 4 | PASS |
| A. penalty by rows | -0.014 [-0.027, -0.002], 7 of 8 | -0.022, 4 of 4 | -0.007, 3 of 4 | fails 4: start / sit pairs 56.93% against 56.94% |
| B. A plus six curved inputs | -0.021 [-0.042, +0.001], 6 of 8 | -0.016, **2 of 4** | -0.024, 4 of 4 | fails 1 and 2 |

- **How big:** D is about a fifth of what team context added on Dec 24 (-0.166), and start / sit pairs go 56.97% to 57.01%. Real, small. By position: WR -0.041 and TE -0.051 are clear of 0; QB -0.059 [-0.123, +0.007]; RB -0.006, nothing.
- `last_snap` handed to other players: +0.002. It doesn't help, as it shouldn't.
- **B is what Gemini called the winner.** On its seasons it wins 4 of 4 here too; on the four it hadn't seen, 2 of 4.
- **A's gain is all QB** (-0.145 [-0.245, -0.046]) and it misses by a hair on a rule filed before the run. Dropped, as the plan says. If QB strength is ever looked at again, this is why.

## The sportsbook yards (props_implied.py): right, and fixed
- A line sits at a player's middle game; his mean is 4 to 5 yards higher, because yards lean right. The code put the two in one place. props_shape.txt, scale fit on 2021-2024: RB rushing 5.1 yards low becomes 1.0 on 2013-2020, seasons Gemini didn't use, and 5.6 becomes 1.5 on 2025; WR receiving 5.3 becomes 0.5, 5.1 becomes 0.4.
- Now `root_mean` with a spread fit on 2013-2025 (N232). Two new tests, one against a simulation.
- **Corrected the same morning, 2.22 and 2.32 to 2.37 and 2.53.** Mine counted only games with a touch (props_shape.py still does); Gemini counted every game on the field, which is right: a bet on a game without a touch settles as an under. Counted that way the spread is flat with usage (0.01 and 0.02), as it said; my 0.12 was
  the missing games, not the 5-yard floor it named. Gemini thought 2.22 and 2.32 were fine as they were; the difference is under a yard.
- **No live number uses this,** and there was no hurry: the raw prices are saved, so every logged week can be worked out again.
- **Its Week 15 score isn't evidence yet.** One week, and that week's file was saved before the Yes / No fix, so touchdown prices are missing for many players. Those results have now been looked at once.

## The rest
- **D/ST spread and heat** are already on the January list (R70, J45). Gemini's numbers agree with them.
- **A 50 / 50 kicker blend with Sleeper** (-0.074, 4 of 4 on 2022-2025): on 2018-2021 every weight on Sleeper put kickers in a worse order (kdst_v2/PLAN.md). **Closed (Gemini's reply, Dec 25):** its gain was squared error only, and pairs got worse, 55.46% to 55.07%. Kickers stay unblended.
- About 25 forms of its own, none of which passed by its own account, are in REGISTER.md so nobody runs them again.

**Where I'd look hardest for my own error:** (1) 2018-2021 is new to Gemini, not to the live form, whose inputs were picked there. That should make it harder to beat, not easier. (2) Two versions of `last_snap` pass; D is the one to build, and it changes two things at once. C says the correction alone gets 40% of it.
(3) `last_snap` counts his last game with a stat line, so a game he was on the field for without a touch doesn't show.
