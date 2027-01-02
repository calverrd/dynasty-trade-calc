# J166: a step-by-step projection with a build of its own for each position

The owner, Jan 1 2027, while J165 ran: "[The streaming site] might have ideas for things to try as well. Each position might need its own projections model", after "If there are other things you can think, try them out." J164 and J165 learned every step on all four positions together, with the position as
one input. J165's own page names a build for each position as not tried.

**What is built (`position.py`).** J165's chain, learned on one position's games alone, with smaller trees (a position has a fifth to a third of the games). Pace and weather are left out: J165 found they help nowhere. Injuries and the starting quarterback stay. A receiver's or tight end's few runs are his own past, not a model. Four forms:
- **own:** that, and nothing more.
- **own, defenses:** his past targets, carries, yards and points, each game divided by how much that defense had given up to his position before that game, and the same ratio for today's defense. From the streaming site's public article on how its models are made: a man's past has to be read against whom it came. (As a number for the matchup alone this has failed before, `proj_dec28`'s aFPA; here it
  mends his own record.)
- **own, line:** each share is the average of the trees and a straight-line fit. The same article's models are plain straight lines of ten to fifteen inputs.
- **own, both.**

And a fifth choice, **half**: the average of J165's build for everybody and "own, line". One learns from more games, the other from the right ones.

**Which form a position takes** is read on 2016-2019 by itself (squared error, every man who played), J165's build for everybody among the choices. Nothing else is picked.

**The seasons.** 2018-2021 for the reading, J153's rows (19,370 games); the live mix is fitted on 2022-2025. 2018 and 2019 stand in both, so the picks lean a little on two of the four seasons they are read on: by-itself error over thousands of games picks among six numbers a position, the mix is another question. 2022-2025 would be the one real test. 2026 is never read.

**The rule (`read3.py` prints it).** Two forms in the live mix, 97.5% ranges: **swap**, the new number in the place of our own model, in the blend and in the inputs (the owner: "So our new ground up model is better than our own model currently?"); and **add**, beside it, as in J164 and J165. Either one has to take **at least 0.03 off the squared error with its range below 0**, and help by any
amount with ESPN's number in. A form that does earns one look on 2022-2025, filed by itself. If neither does, 2022-2025 stay unread.

**Read beside it, no rule hangs on it:** the number by itself against J165's, our own model's and Sleeper's, by position and season; J165's number swapped in; and our own model taken out with nothing in its place.

**What was seen before this page was filed.** On 2016 and 2017 only, as each build finished: see "Seen first" below. Nothing of it was scored on 2018 or later. J165's numbers on 2018-2021 were known, its swap wasn't. `position.py --leak`: everything of 2019 Week 10 scrambled, no defense's ratio and no man's mended past moves up to that week at any position, Week 11's do. `read3.py --selftest`: a number that knows part of the
result clears the line in both forms, Sleeper's plus noise in neither.

**Where I'd look hardest for my own error.** (a) 2018 and 2019 in both halves, above. (b) "Our own model" is the live model's walk-forward number; the men it has none for keep Sleeper's in every form. (c) The swap is scored with the live blend's shares (quarterbacks 60%, backs 25, receivers 30, tight ends 45), set for our old model; a better number might earn more. (d) Rows are men who played.

## Seen first: 2016 and 2017 only, squared error by itself
| | J165, all together | own | own, defenses | own, line | own, both |
|---|---|---|---|---|---|
| QB (1,208) | 46.50 | 45.12 | 45.30 | 45.43 | 45.55 |
| RB (3,013) | 37.79 | 38.29 | 38.27 | 37.92 | 37.93 |
| WR (4,913) | 35.35 | 35.46 | 35.44 | 35.41 | 35.33 |
| TE (2,968) | 20.52 | 20.62 | 20.51 | 20.56 | 20.36 |

## Result (run once, Jan 1 2027, 6:32 pm Chicago; `out/read3.txt`): neither form clears the line, 2022-2025 stay unread
**Forms taken on 2016-2019:** quarterbacks their own build with the past read against the defenses; backs, receivers and tight ends "half".

**By itself, 2018-2021, 18,381 games (average miss: our own model, J165's, by position, Sleeper):** QB 6.40, 6.21, **6.14**, 6.30; RB 5.23, 5.09, 5.08, **4.89**; WR 5.17, 4.95, **4.94**, **4.94**; TE 3.92, 3.56, **3.55**, 3.58; all 5.02, 4.79, 4.77, **4.75**. Squared error against J165's build -0.143 [95% -0.300, +0.001], lower in 4 of 4 seasons; against our own model -0.872 [-1.217, -0.528], 4 of 4; against Sleeper +0.702 [+0.185, +1.240], 1 of 4.

**In the live mix (19,370 games, 39.82 now):** swap -0.093 [97.5% -0.266, +0.127], lower in 3 of 4, with ESPN in -0.064 [-0.219, +0.140]; by position QB -1.366, RB +0.038, WR -0.078, TE +0.275. Add -0.039 [-0.082, +0.015], with ESPN in -0.000. Our own model taken out with nothing in its place: +0.271.

**What it says.** A build of its own is worth it at quarterback and next to nothing elsewhere. In the mix the swap's whole gain is the quarterbacks'; at tight end it costs. Looked at after the run (`read3.py`'s parts, quarterbacks only, 1,894 games): every form of the swap helps them, -1.16 to -1.37 on 60.38 with each range below 0 and 4 of 4 seasons, but less every
year (-3.05, -1.28, -0.83, -0.63 for the form taken): our old model had few seasons to learn from in 2018. That is a lead read on the seasons it was found on, not a result; it gets a plan of its own.
