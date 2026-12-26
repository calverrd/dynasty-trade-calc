# R61: free agents who missed exactly their team's last game (run Dec 26 2026; rules in PLAN.md, filed first at 2a9ac90)

2013–2025, Weeks 4–13, 2026 not read. Points = PPR points a team game over the next 4 weeks, a missed game counts 0. Ranges are 90%, seasons resampled. Printout: `out/lab.txt`.

## The brief's finding holds
Rebuilt from waiver_report's own row builder, not the brief's scripts.
- A player who missed one game scores **0.57** of what active players with the same usage value do (5,522 player-weeks, 0.44 to 0.64 by season). In the deep pool 0.63. The brief has 0.49 to 0.57.
- The page's value × 0.5 for them, pool A, within position: rank match 0.466 → 0.504 (+0.038 [+0.034, +0.043], 13 of 13 seasons); top 3 7.12 → 7.60 points (12 of 13).
- It isn't stars with a price (outside the line by points a game too: +0.036, 13 of 13), nor only IR, cut and Out (without them +0.027, 13 of 13), and it holds in the deep pool (+0.034, 13 of 13).
- A shuffled flag loses in 13 of 13 seasons, so it's this group and not cutting some players in general.
- Why he missed matters little among men still on the team: special teams only 0.68, Doubtful or Questionable 0.74, ruled Out 0.59, no snap of any kind 0.53. IR, cut or practice squad: 0.21 to 0.26.

## What the brief didn't test: January's own replacement
The forecast frozen for January (W2, waiver_report/FREEZE.md) replaces the formula the brief changes, and it has no input for a missed game.

| 2016–2025, pool A, 21,086 player-weeks | Rank match | Top 3's points |
|---|---|---|
| Page today | 0.460 | 7.15 |
| W2 as frozen | 0.486 | 7.51 |
| Page × 0.5 (the brief) | 0.499 | 7.52 |
| **W2 + a missed-game input (M1, the filed look)** | **0.506** | **7.74** |
| W2 × 0.5 (report only) | 0.518 | 7.85 |

- **M1 passes:** +0.0202 [+0.0143, +0.0253] over W2, 9 of 10 seasons, top 3 +0.23 (10 of 10). It holds in the deep pool: 0.333 → 0.355, 9 of 10; top 3 +0.13.
- So a one-line cut to today's formula orders free agents at least as well as W2 does. W2 as frozen shouldn't ship without this.
- W2 × 0.5 scored higher than M1, but it was filed as a report, so it can't be picked on this run.

## Answers to the inbox's four questions
1. **Usage-valued players only?** Yes. No past redraft prices exist, so nothing says what a missed game means for a priced player.
2. **× 0.5 or × 0.3?** 0.5. It's near the measured 0.57, and the two tie on the top 3 (7.60 and 7.61). Reusing 0.3 because it's already on file would give one number two meanings.
3. **Safe on Tuesday's build?** Yes on Tuesday: `check_games.py` stops the build until each team has 25 snap rows. **Not on Wednesday's last run,** which goes ahead with what's there (`--stale-ok`). Without snap counts, a man who played but had no
   touch, target or pass (8.3% of 2025's QB / RB / WR / TE games) reads as having missed. Count a team's week as played only if that team has snap counts in it.
4. **2026 as one veto?** Yes, opened once for everything together: the page, page × 0.5, W2 and M1, on W2's filed window (Weeks 4–13), not a second window of 4–14.

## Two changes to the proposed line
- It halves `est`, which is also the number printed under his name ("Est. ~N"), and nothing says why. Cut the sort score instead, as the page does for 2+ games, and add a chip ("Missed last game").
- "Starts for you" reads the same usage value and wouldn't get the cut. Decide both together, or the list and the tag will disagree.

## For Fable
Ship order I'd file: M1 if 2026 doesn't veto it; page × 0.5 if M1 is vetoed; never both. This dataset has now used its 8 looks for 2026.

## Where I'd look hardest for my own error
- M1 was tested on seasons the brief had already shown the effect on. The pass is real for "does W2 lack this"; it isn't a fresh confirmation.
- The brief calls 2022–2025 an unseen holdout. For this dataset it wasn't: W1 to W4 were scored on it Dec 21.
- Pool A and the deep pool stand in for real free agents. The prediction log has real ones only since Dec 16 2026.
- Roster status by week can be dated a day or two after the page would have built.
