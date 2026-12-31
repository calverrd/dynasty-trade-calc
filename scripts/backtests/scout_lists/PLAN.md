# Scout: fill-in free agents and the Rebuild list's age penalty (filed Dec 21 2026 with its code, before any real score)

Owner (Dec 21): "Start with bugs and then anyway to make them better." Lab only; 2026 isn't touched. The waiver dataset has used 4 of its 8 looks for 2026; this uses 2 more.
Trial runs: `--dry` shuffles every outcome.

## Two looks (k = 2)
- **F1. This week's fill-ins by projection.** When a starter is out, the page lists the 3 best free agents at his position by last-4-week usage (WR / TE: WOPR; QB / RB: expected points a game; 2+ of the last
  4 weeks). Challenger: the same players ordered by that week's projection. Sleeper's archived projection stands in for the page's blend, which contains it (blend weight on ours: QB .6, RB .25, WR .3, TE .45).
  Pool: past the owner's leagues' rostered counts (53 QB / 92 RB / 118 WR / 50 TE by points to date), 2022–2025 (where the archive starts), Weeks 4–17. Both orders see only players Sleeper projected above 0
  that week, because the archive knows Sunday's inactives; that keeps the test on the order, not on who was healthy. Outcome: points that week. Score: mean points of the top 3. Prior 80%.
- **A1. The Rebuild list without the extra age penalty** (R61). The list ranks by value in 2 years (value × the age curve), then cuts players at or past RB 26, WR 28, TE 29, QB 31 to × 0.4. The curve already
  prices age, so the cut may count it twice. Challenger: no × 0.4. DynastyProcess values, the first snapshot of October, November and December of 2020–2024, players past the same rostered counts by value
  at their position, value above 0. Outcome: value two years later (0 if he left the list), on KTC's scale by rank. Score: mean of the top 10. Prior 50%.
**Pass:** Bonferroni (k = 2) 90% range above 0, and better in 75%+ of seasons. F1 resamples weeks (56), A1 resamples seasons (5: weak, said so).

## Where I'd look hardest for my own error
- F1's projection is Sleeper's last one before kickoff; the page's list is read midweek. A best case.
- A1's five seasons overlap in their two-year outcomes. Deep players' values are small and noisy.
- A1 says nothing about the 0.4 for a player you'd flip next month instead of holding two years.

## Follow-up on F1 (Fable, Dec 21; rule committed with blend.py before it was run; a check on F1, not a new look)
Fable: F1 used Sleeper alone, and our half runs high on low-usage players, which is who fill-ins are. blend.py repeats F1 with the page's real mix (ours × QB .6 / RB .25 / WR .3 / TE .45, the rest Sleeper), ours from the live
builder walk-forward (fp_accuracy/dump_ours.py), on the rows both sides have. **F1 holds** if the blend's top 3 beat last-4 usage with a 90% range above 0 and in at least 3 of 4 seasons. If not, the ranking change is dropped.
Also printed: the blend against Sleeper alone, how far each runs high or low on this pool, and pool A (past 30 QB / 60 RB / 72 WR / 24 TE), which fits shallower leagues.
Limit seen in the dry run: our walk-forward file only has players who recorded a stat that week (61% of the deep pool's rows, 75% of pool A's), so both lists here choose among players who turned out to play. That lifts both
averages and tests the order only. The first F1 didn't have this limit.
