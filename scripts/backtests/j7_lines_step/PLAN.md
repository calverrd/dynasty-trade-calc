# J7. The betting-line step, on closing lines and on Tuesday's

Filed Dec 23 2026 with its code, in one commit, before any run on real results (rule 10). Owner: "yes" to writing it. Nothing is scored before the 2026 regular season is final (season_final.py stops the script). It replaces the "4 of 5
weeks" rule in NOTES J7, stopped Dec 20 (JANUARY_PROCESS §7), and jan_prework/j7_betting_line.py, which still prints a verdict by it.

**Question.** Does scaling each team's projected players toward the points its betting line implies make the shown projection better? And does it still, with the lines a Tuesday page has?

**The form: `tdgm`, as scorecard.py has graded it since Week 13. Nothing is refit or chosen here.** For each team and group (run = RB; pass = QB, WR, TE): target = a + b × implied total + c × spread, fit on 2020 to the season before;
new = shown × (target / (group sum × k))^0.5, k = 0.971 run, 0.957 pass. The script takes the coefficients, k and the snapshot rules from scorecard.py itself. `tdg` isn't scored: it fails the bias gate, and matching by position would hide why.

**What it's judged against: the number the page shows now.** Since Dec 22 that is the learned mix (scripts/proj/mix.py), not the fixed-weight blend the step was found on. The mix already has the lines among its inputs, so there may be less
left to win. The step on the old blend is printed too, report only: it's the form with a live record, and it can't pass J7.

**Rows.** 2022–2025, each season's shown number fit on earlier seasons only (stack_lab, `nocons.py`: the mix with the expert ranks off). Players on the field whom Sleeper projected. The step's targets are fit from 2020 on, so 2022 is the first season
with two behind it, and the mix was developed on 2018–2021: earlier seasons aren't used (rule 5). A game without a line on Tuesday (0.4% in 2023, 0.7% in 2024) is left out of both readings.

**Two readings, both must pass.**
1. Closing lines: the schedule file's.
2. Tuesday's lines: the last ones posted by Tuesday's build (j34_line_days/lines_asof.py). Only the step's lines change. The number being scaled keeps Sleeper's final projection and our closing-line inputs, because Sleeper's Tuesday numbers for past
   seasons can't be had. So this reading is harder than a real Tuesday: the step has to help a number that already knows more than it does. A pass is safe; a miss could be a little unfair, and that's the side to err on.

**Pass (each reading, all five).** Every version is first shifted to the shown number's average by position.
1. Squared error: 90% range below 0 (3,000 draws of whole players or whole season-weeks, whichever range is wider).
2. Better in at least 3 of 4 seasons.
3. No position worse with its range wholly above 0.
4. Average miss not worse.
5. Start / sit pairs inside the weekly tiers ordered right at least as often.

These are the Dec 22 mix's own conditions. There's no correction for two readings: needing both makes a false pass less likely, not more.

**Then the vetoes.** Any one stops it if squared error is worse with its 90% range wholly above 0:
- 2026, closing lines; 2026, Tuesday's lines (Weeks 1–18, the shown number);
- the live record: the scorecard's graded weeks, `blend_tdgm` against `blend`.

A veto can only stop it. 2026's Weeks 1–15 have already vetoed a projection form once (REGISTER), so they aren't fresh; Weeks 16–18 are printed alone.

**One look.** One form, one base, k = 1, on the weekly projections' 2027 budget. A miss closes J7: the step stays a scorecard line at most, and no second power, k or grouping is tried on these seasons.

**If it passes,** nothing ships by itself. The step goes into the builder after the mix, with the same lines the build has, as its own change with its own tests, 6-point QBs and ranges included, Gemini's pass and the owner's word.

**Seen.** A lot, so this is a confirmation with a harder yardstick, not a fresh test. On the old blend and closing lines, 2022–2025: average miss 4.586 → 4.569, better in 4 of 4 seasons, start / sit 56.89% → 57.41% (Dec 11). Live, Weeks 13–15.
**Not seen:** the step on the learned mix, any squared error, any bias-matched number, anything on Tuesday's lines.

**My odds, before any run:** about 30% to pass both. The mix probably took part of the gain already, and a Tuesday line is 0.6 to 0.8 points a team off the closing one.

**Order.** After J39 and J30 (they change our half) and J34 part A, with the stack_lab files built again from the builder as it then stands.

**Hand-set.** 3 of 4 seasons, 90%, the start / sit tiers: the Dec 22 lab's. The 0.5 power, k and 2020 as the first season: scorecard.py's (Dec 11).

**Where I'd look hardest for my own error**
- The team sums. The page sums everybody it projects who isn't ruled out. The past seasons' statuses aren't stored, so the lab sums everybody Sleeper gave points to, plus players only we project. If many who sat still had points, the sum is too high in every
  season alike; k was set on the same kind of sum.
- A player only Sleeper projects and who sat counts at Sleeper's number, not the mix's.
- "Shown" follows mix.py: the correction only where we have a number of our own, never below 0.

## The code
- `lab.py --step0`: (1) the step here against scorecard.py's on every saved snapshot; (2) the shown number rebuilt, against Dec 22's printout. **Run Dec 23:** 1,624 teams and groups, largest gap
  2e-16; 23,144 player-games in 2022–2025, old blend 5.8603 and mix 5.8487, both equal to Dec 22's (5.8489 with mix.py's two rules on top).
- Sums only, no scores (Dec 23): players on the field hold 95.5–96.8% of the pass groups' sum on average in 2022–2025 and 95.6–97.1% of the run groups', beside k = 0.957 and 0.971. The others add about 1.3 players and 3 to 4 points a team-week. No duplicates;
  every team-week of 2022–2026 has a closing line, and 6 of 2,622 have none on Tuesday.
- `lab.py --score`: step 0, then the two readings, the old blend, the vetoes and one verdict line.
- tests/proj/test_j7_lab.py: made-up seasons where the lines tell the truth (it must pass) and where Tuesday's are noise (it must not), each condition alone, the team sums, the live record's arithmetic, the guard.
