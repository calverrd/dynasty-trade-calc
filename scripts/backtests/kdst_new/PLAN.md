# Kickers and defenses: two approaches not tried before (filed Dec 21 2026, before any score)

Owner (Dec 21): "Have we looked in new ways to make kicker and defense projections more accurate?" The labs on record each added inputs to the same formula: dome / wind, spread, total, pace,
opposing QB, opponent-adjusted offense, weather. Lab only; nothing live changes.

## Looks (k = 3, the K / D/ST dataset, scored in 2026)
- **BK, BD: average with Sleeper,** kicker and D/ST: a plain 50 / 50 of the live number and Sleeper's, no fitted weight. The page blends every other position and never these. Sleeper's archive (`pts_std`)
  covers 2022-2025: a data limit. Priors: BK 40%, BD 45%.
- **PD: D/ST built from parts,** then added up in standard scoring. Prior 25%.
  - Sacks, interceptions, fumbles (recovered and forced) and touchdowns: a Poisson fit each, on the defense's rate and the opponent's allowed rate so far this season (pulled to the league with 16 and 8 games, the
    live formula's own weights), the opponent's implied total and the spread.
  - Points allowed: its scoring steps (10 / 7 / 4 / 1 / 0 / -1 / -4) averaged over the past spread of real scores around the projected score, instead of a straight line.
  - The rest (safeties, blocks, two-point returns) at the league average.
  - Walk-forward, every season from 1999 up to the one scored; scored 2002-2025. **To beat:** the live formula's inputs refit the same way.

## Rows and rule
- Team-weeks, Weeks 3-18, regular season, a line and an actual score. **2026 isn't touched:** it is the January kicker lab's holdout.
- The live number comes from `kdst_log.ours()` itself, walked over past weeks.
- **Decides:** the share of team pairs put in the right order inside a week, as in the kicker lab. The 96.7% range (week clusters, 3,000 draws, 90% / 3) above 0, and better in 3 of 4 seasons (blends) or two-thirds (PD).
- **Guard:** average miss, both sides shifted to the actual mean, not worse.
- Also printed: the average points of the top 5 and top 12, which is what a streamer gets.
- A pass goes on the January list, with 2026 as the check. The kicker blend would become the incumbent the kicker lab has to beat.

## Where I'd look hardest for my own error
- The live weights were fit on seasons scored here, which favors the live number against BK and BD. The safe direction.
- Sleeper's archive probably holds its last pre-kickoff number; our lines here are closing lines. Both late.
- Sleeper's kicker is the team's top projected one, which can be the wrong man after a change. That is also what the page would see.
