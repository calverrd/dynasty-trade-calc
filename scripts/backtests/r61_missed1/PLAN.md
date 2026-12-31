# R61: a free agent who missed exactly his team's last game (filed Dec 26 2026 with its code, before any run)

A review brief (Dec 26) proposes × 0.5 on the page's usage value for these players. It reports 13 of 13 seasons better on 2013–2025. **Its numbers were read before this was written,** and it uses the
same seasons as W1–W4, so nothing here is blind. 2026 isn't read.

## Part A: does the brief hold up? (checks on its result, no new form)
Rows: waiver_report/lab.py's own `waiver_rows()` (pool A, Weeks 4–13), 2013–2025, missed 0 or 1. Outcome: PPR points over the next 4 weeks ÷ his team's games in them, a missed game counts 0. Within position,
so the page's per-position rate can't matter.
1. Points of missed-1 players against active ones with the same usage value (lab.py's report for 2+), by season and by reason (roster status and injury report that week).
2. Page's value against the page's value × 0.5 when missed 1: mean Spearman, top 3, top 5. Also × 0.3 and × 0.7.
3. The same in three narrower pools: the deep pool (53 / 92 / 118 / 50, FREEZE.md); outside the pool A line by points a game as well as by total (a star hurt early has a low total but has a price, so the page never
   gives him a usage value); and with anyone on IR / PUP / suspended, cut, or ruled Out left out.

## Part B: one look (k = 1, dataset "Waiver order"): does the forecast frozen for January (W2) need it?
W2's inputs don't include the missed game. **M1:** W2 plus one input, 1 if he missed exactly his team's last game, else 0. Same ridge, same walk-forward, scored 2016–2025, pool A. Control: W2.
**Pass:** Spearman up with its 90% range above 0 (seasons resampled, 5,000 draws), better in at least 8 of 10 seasons, top 3's points not lower. Then a check, not a look: not worse in the deep pool on both measures.
Prior 75%: W2 already has last-game snaps and games, but both are from the last game he *played*.
Report only: W2 × 0.5 when missed 1 (no fit).

This and the brief's own × 0.5 are this dataset's looks 7 and 8 of 8 for 2026.

## Self-tests
The page's value rebuilt here gives lab.txt's 0.4602 on 2016–2025; W2 gives 0.4862. Every variant must move rows. A shuffled missed flag (within season, week, position) must gain nothing.

## Where I'd look hardest for my own error
- Pool A and the deep pool are stand-ins. No past list of real free agents or redraft prices exists before Dec 2026.
- Status by week comes from nflverse weekly rosters, which can be a day or two later than the page.
