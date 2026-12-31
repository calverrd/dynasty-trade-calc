# Three ideas from Gemini Neon's second look at the weekly projections: plan (Dec 29 2026)

Written with its code before any real score of the three. Scout: Gemini Neon. Builder: Opus 5.6. The number to beat is S4, today's form (Sleeper, ours, 35% toward the consensus points, the correction with team context), before weather.

**Window.** Player-games of 2022-2025 (23,144), the same rows and folds as `proj_dec28` and `mix_average`. S4 needs the consensus archive (from 2020) and Sleeper's numbers (from 2018), so nothing earlier can judge it. These seasons
have been used many times. 2026 Weeks 1-15 are read only if a look passes, as a veto. Weeks 16-18 are not read.

**What was already seen.** The consensus gets better as the week goes on (Wednesday -0.065, Friday -0.173, Sunday -0.207 against the number before it; `proj_dec28/weekday`). Whether the *move* itself carries on has not been looked at. No error
of any of the three forms has been read.

**Three looks.**
- **D, the rank's move since Wednesday.** Some experts are slow, so a rank that has moved may have further to go. D = S4 + b x (the points his Friday rank is worth - the points his Wednesday rank was worth). One slope b for everyone, by least squares on
  what S4 missed in the *other* three seasons of 2022-2025. The move is 0 for games before Saturday and where either rank is missing. Wednesday's ranks: DynastyProcess's file as it stood that morning (the checker's rows from `proj_dec28/weekday`).
- **A, age and rookies.** Four inputs more in S4's correction: his age that week, rookie or not, rookie x week, and for a rookie how early he was drafted (log 263 - log pick, 0 if undrafted). From nflverse's weekly rosters.
- **P, pressure and blocking.** Three inputs more: for a quarterback, how often the opponent's defense has got pressure this season and how often he has been under it; for a back, his yards before contact a carry. All to the week before, pulled to the
  2018-2021 average with 140 dropbacks (about four games) or 40 carries (about three), hand-set. From nflverse's copy of PFR's advanced stats, 2018 on.

**The rule, each look by itself, against S4 on 2022-2025 (the house rule, `mix_average/PLAN.md`):**
1. Squared error lower, and its 98.3% range (three looks) all below 0. 2. Lower by at least 0.02. 3. Lower in at least 3 of 4 seasons. 4. No position clearly worse. 5. Bias-matched miss and close start / sit pairs not worse.
D has one more: with b learned only from *earlier* seasons, 2023-2025 together must be lower too.
A look that passes then meets 2026 Weeks 1-15: out if its squared error is higher and its pairs lower. What passes goes to Fable, then waits for the owner.

**My guesses before the run:** D 25%, A 10%, P 7%. Neon's: 35-45%, 20-25%, 15-20%.

**Trial runs, on made-up results only (`out/trial.txt`).** Nothing passes on noise. With half of every move planted as really carrying on, D passes, but barely (-0.045 [-0.094, -0.000]): a Wednesday-to-Friday move is worth 0.34 points on
average, so D could never win much, and a carry-on much smaller than half would be missed. The first try stopped on a name that `import *` had put over mine; every name of mine now starts with N2 and the script refuses a clash.

## Where I'd look hardest for my own error
- D's Wednesday and Friday copies come from two readings of the same source; a player matched in one and not in the other gets a move of 0.
- The curve that turns a rank into points is learned on earlier seasons only, as in S4.
- PFR's numbers may be corrected after the week; the file is today's copy, so P could know a little more than it would have live. That can only flatter P.
