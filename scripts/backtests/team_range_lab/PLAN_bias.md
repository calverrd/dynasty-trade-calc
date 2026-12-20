# Team ranges, round 2: the season's lean (pre-registered Dec 19 2026, before any run)

Round 1 (README.md) failed on season swings: 2025 had 31% of team weeks under the floor because starters as a group
scored under their projections all year. The range shape was about right overall. This round tests whether accounting
for a shared lean fixes the seasons, without breaking the player ranges that already pass.

## Variants (same data, lineups, sims and copula as round 1; `emp` marginal; correlated)
- `base`: round 1 as is (the bar).
- `lean`: a running correction to every starter's centre in week w of season S: the mean of (actual − proj) at his
  position over weeks 1..w−1 of S, among players projected 5+, shrunk toward 0 as n / (n + N0). Week 1 gets none.
- `shock`: no centre change; each simulated week adds one shared draw to every starter's z, sd fit on the training
  seasons' week-level mean z (the league-wide week effect), so the team band widens by what weeks share.
- `both`: `lean` + `shock` (the shock sd refit on lean-corrected training z).

## Window
2023–2025 walk-forward as in round 1 (Sleeper's archive starts 2022, so 2022 only trains). **2026 Weeks 1–16 is a
lockbox**: scored once, after a variant is chosen on 2023–2025, from the projlog's Sleeper numbers. It isn't used to
choose.

## Pass (all must hold)
1. Team weeks: below P20 and above P80 each within 3 points of 20% overall, and within 5 points in every season, on both
   lineup sets (random and stacked), on 2023–2025.
2. Players: the same variant's player-level coverage stays within 3 points of 20% / 20% at every position (a centre
   correction must not break the player ranges that pass today).
3. Non-degenerate: `lean` moves at least one centre by 0.1+ points in Week 4+ of every season; `shock`'s fitted sd is
   above 0. A variant that changes nothing fails.
4. Lockbox: the chosen variant on 2026 is within 5 points on both tails. If it misses, nothing ships, and the result is
   written up.
5. If more than one passes, the simplest wins (`shock`, then `lean`, then `both`).

## Failure injection (rule 4)
A week whose earlier weeks are missing from the file (a failed fetch) must give `lean` = 0 for that week, not a lean
computed from the weeks that loaded. The self-test drops one week and checks this.

## Hand-set numbers (NUMBERS rows go in with any promotion)
| Number | Value | From |
|---|---|---|
| N0 shrink | 200 player-weeks | this plan (no source; about two weeks of one position's starters) |
| Lean floor | projected 5+ | this plan (no source; starter-level players, as the prop and bounce labs) |
| Tolerances | 3 points overall, 5 per season | round 1 / Stage 3 |
| Lockbox | 2026 Weeks 1–16 | owner rule 5: a holdout kept back on purpose |

## Where I'd look hardest
- `lean` uses only earlier weeks of the same season. Any use of week w's own results is leakage, and the self-test
  checks week w's lean doesn't move when week w's actuals are changed.
- Made-up drafts still aren't real rosters.
- 2026's projections come from the projlog snapshots, whose timing differs from the archive's, so a lockbox miss
  could be timing rather than the method.
