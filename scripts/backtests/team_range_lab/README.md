# Team weekly ranges for Matchups (Dec 19 2026, lab only)

Plan and pass rule are pre-registered in `run_team_range.py`'s docstring. Run:
`python3 run_team_range.py <repo> <f2013 frame> <db_playerids.csv> out` (about 3 minutes).

**Result: no method passes, so team ranges stay off Matchups for now.**
- Made-up 12-team drafts, 2023–2025, 648 team-weeks per set. Starters: QB, 2 RB, 3 WR, TE, FLEX. A second set stacks each team's QB with its best WR.
- **Overall, the shape is about right:** with each player's spread drawn from past weeks, 20.8% of team weeks landed below the
  team floor and 17.3% above the ceiling (stacked lineups: 20.2% / 20.4%).
- **By season it isn't:**
  - 2025: 31% of team weeks fell below the floor and 10% above the ceiling;
  - 2023: 14% / 21%.
  - Across a whole lineup, a season-wide lean in the projections adds up. In 2025, starters as a group scored below their projections.
  - The per-season rule (within 5 points) fails, and so does the three-number shape the page could build from P20/P50/P80
    (22.5% above the ceiling, 34% in 2023's stacked set).
- **Teammate correlation barely matters here.** Correlations between teammates in the same game are small: QB–WR +0.24,
  QB–TE +0.18, opposing QBs +0.14, everything else near 0. Correlated and independent draws give nearly the same
  ranges (median width 36 points either way).
- **What would fix it:** the miss is the projections' season-level lean, not the range shape. Two things to test:
  - a running correction for this season's lean, from the weeks already played;
  - a wider team band that covers it.

  Either needs its own plan before another run.

Where I'd look hardest: made-up drafts aren't real rosters; real teams start fewer backups, which narrows the spread.

## Round 2 (Dec 19, PLAN_bias.md; `run_team_range2.py`, out/team_range2_out.txt): nothing passes either

- Self-tests passed before scoring:
  - a missing earlier week zeroes the lean;
  - a week's own results don't move its lean;
  - the next week's lean does move.
- **lean** (running correction from earlier weeks of the season): 2023 and 2024 move to about 19% / 18–19%, but 2025 is
  still 29% / 11% (random lineups) and 25% / 13% (stacked). The 2025 miss wasn't a lean that showed up early: it came
  week by week, so a correction built from earlier weeks trails it.
- **shock** (shared week effect): the fitted week-to-week correlation is 0.000–0.004, so it changes nothing
  (non-degenerate rule fails). Weeks don't move together across games; the 2025 problem is a season, not single weeks.
- **Players** (rule 2): QB's upper tail is 24% in this proxy band for every variant, including base, so rule 2 fails
  everywhere. The page's own QB ranges (qgbm_swap) sit at 21.3%. A round 3 should use the page's ranges, not this
  proxy, if one is run.
- No variant chosen, so the 2026 lockbox stays unscored. Team ranges stay off Matchups.
- Deviation, flagged in the script: `shock` was built as a shared-week correlation in the copula (keeps each player's
  range exact) instead of a draw added to z. With a fitted correlation of 0.004, either form changes nothing.
