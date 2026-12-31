# D/ST lab: four inputs from a public streaming site's method (plan filed Dec 18 2026, before any run)

Owner, Dec 18: test the ideas Gemini drew from a public streaming site's write-ups against our D/ST projection. Shadow only:
nothing changes `kdst_log.py` or the page unless a family passes and the owner says so (then both, with parity tests,
as Lab F's plan required).

## Rows and window (rule 5)

Every D/ST team-game in data/stats with a box score, regular season, Weeks 3+, seasons **2016-2026** (2026 through
the last final week). Play-by-play (nflverse, 2015 on) is needed for the inputs, and 2015 only seeds 2016's
last-season rates, so 2016 is the first season. Walk-forward: each season scored by fits on the seasons before it,
from 2017 (2016 only trains).

## Base and control

- **Base:** the live D/ST projection, `kdst_log.ours()` (lines from games.csv as in the K accuracy lab), standard
  scoring.
- **Control:** a straight-line refit of actual D/ST points on the base alone, on the same training seasons. Every
  family is judged against the control, so a refit alone can't pass.

## Families (each adds its inputs to the control's line)

1. **QB:** the opposing team's starting QB in that game (most dropbacks), his sack rate and interception rate per
   dropback from all his earlier regular-season dropbacks (any team, 2015 on), each pulled toward the league rate
   with 200 dropbacks of weight. (The game's actual starter: known before kickoff in nearly every game.)
2. **SOS:** an opponent-adjusted offense rating: a ridge (alpha 5) on that season's earlier games, D/ST points
   ~ defense effect + offense effect; the opposing offense's effect is the input (0 before Week 3's data exists).
3. **Pace:** the opposing offense's plays per game (dropbacks + runs) over its earlier games this season, pulled
   toward the league with 4 games of weight.
4. **Weather:** the game's wind (mph, 0 under a roof) and a rain / snow flag from play-by-play. These are the
   conditions as played, not a forecast, so a pass here is an upper bound and would still need the forecast logs.

## Measures and bar (Lab F's, Bonferroni k = 4)

MAE (primary), Spearman within week, the FantasyPros-style gap (top 12, 3-season slots) reported. A family passes
if the week-cluster bootstrap (3,000, 90%, k = 4) range of its MAE difference against the control is below 0, it is
better in at least two-thirds of the scored seasons, and its Spearman isn't worse. The base's own MAE is printed
beside both.

## Hand-set numbers (lab only; NUMBERS rows only with a promotion)

200 dropbacks (QB shrink), alpha 5 (SOS ridge), 4 games (pace shrink), Weeks 3+ (Lab F's window), k = 4.
No source beyond this plan.

## Where I'd look hardest for my own error

- Weather is as played, so it can only be an optimistic read.
- Team names differ between data/stats and play-by-play (LA / LAR, JAX / JAC); the join is checked and printed.
- Every input uses only plays before the scored game (checked by a test on a shifted copy).
