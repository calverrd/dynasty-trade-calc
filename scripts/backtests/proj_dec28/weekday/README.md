# The consensus build by the day of the week (the checker's test, Dec 28 2026)

**Whose it is.** Opus 5.6 wrote and ran this while checking the build on `consensus-team`. It is report only: nothing was chosen from it and no rule was built. It
was run before it was registered (REGISTER.md has it now, as the sixth look on these seasons). The builder read the scripts, reran `ev.py` and `tue.py` on the checker's
saved files, and got the same numbers (out/ev.txt, out/tue.txt).

**The question.** The lab scored the consensus build on Friday's ranks. The site also builds on Tuesday (three times), Wednesday, Thursday, Saturday, Sunday and Monday.
Does the gain hold with the ranks as they stood on other mornings?

**How.** DynastyProcess's public file `fp_latest_weekly.csv` has a commit history back to August 2021. For each week of 2022-2025 and 2026 Weeks 1-15, the copy that
was up at the build's hour (14:23 UTC) on each morning was read with the site's own reader (`fetch_fp_ecr.parse`). The builder's fits were kept (`cons.py`, each season
by a fit on earlier ones); only the test season's ranks changed. A rank counts only for a game that kicks off after the build's hour. A week whose list was not that
week's yet falls back to the number shown before, as the build does.

**Window.** 2022-2025 (23,144 player-games) and 2026 Weeks 1-15 (4,988). Both had been used: 2022-2025 picked both parts of the build and 2026 Weeks 1-15 vetoed each.
2026 Weeks 16-18 were not read.

**Result: squared error against the number shown before (full-sample differences; 95% ranges by bootstrap).**

| Ranks as of | 2022-2025 | 2026 Weeks 1-15 |
|---|---|---|
| Wednesday | -0.065 [-0.147, +0.020] | -0.078 [-0.262, +0.149] |
| Thursday | -0.128 [-0.215, -0.046] | -0.110 [-0.283, +0.104] |
| Friday | -0.173 [-0.258, -0.093] | -0.180 [-0.340, -0.022] |
| Sunday | -0.207 [-0.292, -0.118] | -0.251 [-0.398, -0.109] |

- The gain grows as the ranks get newer. Wednesday's is not clear of zero.
- RB on Wednesday leans worse: +0.118 on 2022-2025, 5,750 games (the checker's range [-0.032, +0.273]; the builder's recount from the saved rows [-0.038, +0.273]; out/ev.txt prints the point only).
- The same players on Thursday's ranks against Friday's: worse by 0.040 [0.019, 0.061] on 2022-2025.
- Players in Thursday games, on Thursday morning's ranks, 2022-2026: -0.05 [-0.42, +0.33], 1,867 games. Too few to say.
- Weeks 1 and 18 of 2022-2025, which the ranks archive never had: -0.174 [-0.508, +0.176], 1,259 games.
- By the site's own test for "this week's list" (`week_from_games`), 2026: up by Tuesday morning in 4 of 15 weeks, Wednesday 13, Thursday 14. Week 1's file carried
  no kickoff times, so the build would have used no ranks that week; Week 2's was read as that week's from Thursday.

**Limits.** Sleeper's numbers are the kickoff ones on every row, so this moves the ranks back in time and nothing else: a real Wednesday page also has older Sleeper
numbers and no injury report. The Wednesday row counts ranks in 2026 Weeks 1-2 that the site's own test would have turned down, so it flatters Wednesday a little.
The seasons were used. No start-day rule is supported by it, and none was built.

**Files.** `plan.py` (which commit was up on each morning), `thu.py` (one season: the builder's fits with each morning's ranks), `ev.py` (the table), `tue.py` (the
days the list was up), `edge.py` (the four edge cases the checker tried on the build's code). They are the checker's scratch scripts as run, with one home path in
`ev.py` made relative. They read a scratch folder (the commit list and the file copies, an export of both branches, and the checker's own rebuild of the model), so they do not run from the repo
alone.
