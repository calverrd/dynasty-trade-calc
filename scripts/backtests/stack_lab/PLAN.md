# Weekly projections: learn from Sleeper's whole line, on seasons nobody has scored (filed Dec 22 2026, before any score)

Owner (Dec 22): "Now that we have a stronger model ... take a look at the usage score ... our role forecaster, our
schedule edge, our projections. Make sure they are accurate if you can find ways to make them better then do it."
Lab only. Nothing live changes without the owner's `push`.

## What's new
1. **Sleeper's archive goes back to 2018, not 2022.** Every earlier lab calls 2022 "a data limit" (snap_rows, team_range,
   scout_lists, the blend weights). The API serves 2018-2021 with full stat lines; `scripts/backtests/sleeper_archive.py`
   was only ever run for 2022-2025. Checked before this plan: 217 players a week in 2018, about 300-340 from 2019; the stored
   points equal the stat line; and Sleeper is about as much better than our half in 2018-2021 as in 2022-2026
   (0.05-0.15 MAE), so they read like pregame numbers, not rewrites.
2. **Nobody has trained on Sleeper's number.** The page mixes ours and Sleeper with one fixed weight per position. A
   second-stage model can learn when each is right: small projections, new roles, QBs who run, returns from injury.

## Peek on record
Before this plan I printed MAE / RMSE / bias of ours, Sleeper and today's blend for each season 2018-2026, and the best
fixed weight per season and position, on stat-line rows. So the "refit weights" control is not blind. No second-stage model
has been scored on any season.

## Rows (the January step-0 grading set, snap_rows/PLAN.md)
- QB / RB / WR / TE with a Sleeper projection above 0 and 1+ offensive snap (or a touch / points). No stat line = 0 points.
- Inputs: the live builder's own 45 + 10 inputs, rebuilt as-of for every such game (`xframe.py`; equal to the builder on
  all 72,443 stat rows since 2014, every input).
- **Incumbent = what the page shows:** Sleeper + BLEND x (ours - Sleeper) where ours exists (a stat row in the last 4
  weeks; Weeks 1-2: any row last season), Sleeper alone where it doesn't. Ours = the live recipe, each season fit on the
  seasons before it, from 2013. QBs at -2 an interception on both sides (R30-02).

## Seasons
- **Develop on 2018-2021 only** (each held out from the other three; ours stays walk-forward). Any number of forms here.
- **Confirm once on 2022-2025,** walk-forward (trained on 2018 to S - 1). One frozen form. k = 1.
- **2026 Weeks 1-15 once, last,** as a veto. Weeks 16-18 stay unseen for January.

## Forms to develop (2018-2021)
- W: today's form, weights refit by squared error. The control: it says how much is just better weights.
- L: per position, a straight-line fit on Sleeper and ours.
- S: ridge and / or boosting on Sleeper's number, ours, Sleeper's line (targets, catches, carries, yards, TDs, attempts)
  and our inputs, fit to the points left over after a base, or to the points directly.
- Pick by squared error pooled over positions; ties go to the simpler form.

## Pass (confirmation, 2022-2025; against the incumbent)
1. Squared error, all four positions pooled: 90% range below 0 (3,000 draws; clustered by player and by season-week,
   whichever range is wider).
2. Better in at least 3 of 4 seasons, and no position worse with its range wholly above 0.
3. Average miss after both sides are shifted to the actual average by position: not worse.
4. Start/sit: pairs inside the weekly tiers (QB 8-16, RB 15-36, WR 20-48, TE 6-16; tiers by the average of the two
   numbers compared) ordered right at least as often.
5. Against Sleeper alone too: squared error range below 0.
6. 2026 Weeks 1-15: squared error doesn't go the other way with its range clear of 0.
Printed beside it: raw MAE, bias, by position, by projection band, by week slice, W alone, and what moves most.

## Where I'd look hardest for my own error
- Sleeper's stored number is probably its last before kickoff, with inactives known. Midweek runs see an earlier one.
  Today's blend has the same head start, so the comparison is fair, but both read better here than on a Tuesday.
- The second stage trains on seasons whose projections come from one vendor. If the vendor changes its method (its average
  bias moved from +0.3 in 2021 to -0.7 in 2023-24), a learned correction can go stale. The by-season table is the check.
- A snap is known only after the game: every number means "if he gets on the field".

## Amendment 1 (Dec 22, after development on 2018-2021, before any 2022+ score)
- **Development result so far (2018-2021, each season held out, 19,370 rows; change in squared error against today's blend):** refit
  weights -0.03, straight-line fit -0.02, heavy ridge on every input -0.08, boosting +0.00, ridge + boosting averaged -0.08.
  Today's blend already beats Sleeper alone by 0.53, so a second stage adds little: these inputs are nearly used up.
- **So a second look, on new information: expert consensus ranks (k = 2 now).** The repo already logs them (fetch_fp_ecr.py) and compared the page
  with them (fp_accuracy: about level), but never added them. The archive (`db_fpecr.parquet`, weekly position pages, Friday
  scrapes) runs from 2020.
- **Form:** consensus position rank -> points by a curve per position fit on earlier seasons only (points on log rank and rank);
  then points = a mix of Sleeper, ours and the consensus points, weights per position fit by squared error on earlier seasons.
  A player with no consensus rank, or whose team had played before the scrape, keeps the two-source number.
- **Develop on 2020-2021, confirm on 2022-2025** (each season fit on 2020 to S - 1), same six conditions, ranges at 95%
  (Bonferroni 2). 2026 Weeks 1-15 once, last.
- **A Friday rank against Sleeper's last pre-kickoff number:** the backtest understates the consensus a little on Sundays and
  is about right on Fridays. On Tuesday runs the consensus is thinner; the live log's scrape dates will show it.
- **Owner's call before anything uses it:** on Dec 18 he said this feed was "for comparison only, not shown on the page".

## Freeze (Dec 22, before any 2022+ score of these forms; k = 2, ranges at 95%)
Development, 2020-2021, 11,042 rows, change in squared error against today's blend: consensus alone is worse than the blend (+0.88 on
ranked rows), but mixed in at 0.3-0.4 it takes off 0.33 on ranked rows and 0.28 over all rows. The optimum is flat (0.2 to 0.5 all
help), and it helps every position at 0.3-0.4.
- **E (primary): shown = 0.65 x today's blend + 0.35 x consensus points.** One weight for every position (0.35: the middle of the flat
  0.3-0.4 stretch, not a per-position pick). Consensus points = a curve per position on log rank, rank and square root of rank,
  least squares, fit on 2020 to S - 1. No rank, or his team already played: today's blend.
- **E+ (second look): E plus a learned correction** = the average of a heavy ridge (alpha 3000, per position) and boosting (depth 3, 150
  rounds, rate 0.03, leaf 200, L2 50, all positions) fit to what E misses, on Sleeper's line, ours, the consensus and our inputs,
  2018 to S - 1. It has to beat **E**, not only today's blend, to be worth its complexity.
- Everything else as filed. Code: `confirm.py`, committed with this freeze.

## Result, 2022-2025 (scored once, Dec 22; out/confirm_2022_2025.txt)
Both forms pass conditions 1-5, better in 4 of 4 seasons. E -0.118 [-0.191, -0.040]; **E+ -0.276 [-0.382, -0.174]**, and E+ beats E by
-0.158 [-0.216, -0.100], so it earns its complexity. Written down before 2026 is looked at.
Development after this result, on 2018-2021 only (dev5.py): our half trained on zero-stat games -0.013, his record against Sleeper +0.016,
the position's running miss -0.031, all three -0.034. Too small to spend another look on; E+ stays as frozen.
