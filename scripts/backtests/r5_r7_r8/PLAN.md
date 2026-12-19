# R5 / R7 / R8: Streamers band, backup floors and reason thresholds (shadow) — plan filed before any run, Dec 18 2026

Rework items from NUMBERS.md: R5 (N8, the band), R7 (N10, the "If he sits" floors), R8 (N12, the reason thresholds).
All three are the Weekly Report → Streamers rules in scripts/proj/build_streamers.py, replayed as the Dec 10 lab did
(scripts/backtests/streamers/sbt_blend.py), on the live blend.

## Data and window (rule 5)
- Seasons 2022-2025, Weeks 3-18 (4 seasons). The limit is Sleeper's archived weekly projections (data/archive/
  sleeper-proj-<season>.csv.gz, 2022-2025): the live list ranks on the blend, Sleeper + w (ours − Sleeper), w = QB 0.6,
  RB 0.25, WR 0.3, TE 0.45. 2026 is unfinished.
- Ours: the walk-forward projection the projection labs use now (the live recipe, trained from 2013, each season from
  a fit on earlier seasons: /tmp/jan/base.pkl from lab_variants.py). Not the Dec 10 lab's own file (that lab's inputs
  live outside the repo), so the first check is how close the live band's usable rate comes to Dec 10's 33.3%.
- Usable = a top-12 QB, top-24 RB, top-36 WR, top-12 TE PPR finish that week (the lab's LINE). A player Sleeper
  projected who had no stat line counts as 0 and a miss. Final injury report from nflverse; Out / Doubtful players
  aren't candidates.

## R5: the band (N8: QB 13-28, RB 25-45, WR 30-55, TE 10-20) — report only, no pass bar
The top of the band stands for "probably still on waivers", which can't be tested (no history of rostered %, N9 / R6),
so only depth is a usable-rate question. Printed per position: usable rate in 5-rank slices from 10 ranks above the
band to 10 ranks below it, and the list size and usable rate for the band with each end moved by −25%, 0 and +25% of
its width (9 cells). A note is printed where the 5 ranks just outside an end are as usable as the 5 just inside (the
end isn't at a drop). The owner decides; nothing changes on its own.

## R7: backup floors (N10: projected QB 10, RB 6, WR 7, TE 5; or xFP without the starter ≥ 1.5 × floor in 2+ games)
- Pairs as the Dec 10 lab: each team's starters (WR top 3, else top 1) by their latest blend projection in the last 4
  weeks; a starter Questionable / Doubtful / Out on the final report; his next man up who isn't Out / Doubtful.
- Graded on pairs where the starter sat (what the card is for): usable rate of the backups each rule lists.
- Grid: floor in steps around the live one (QB 6-14 by 2, RB 4-10, WR 5-9, TE 3-7, by 1), the multiplier 1.25 / 1.5 /
  2.0 and the games 1 / 2 / 3 (the history clause).
- Rule (the one WR's 5 -> 7 change used, written down now): a slice of backups between two floor steps stays listed if
  its usable rate when the starter sat is at least the Streamers list's own bottom-third rate at that position (the
  weakest card the list already shows), with 30+ cases; a slice below that rate on 30+ cases moves the floor above it.
  The history clause's multiplier and games: reported (usable rate and count of the extra backups each adds), no rule.

## R8: reason thresholds (N12)
- Reasons (kept positions as live): usage up (last-3 xFP ≥ season + 3, 5+ games; QB / WR), matchup (opponent top 8 in
  points allowed to the position; QB / WR), total (team implied total top 8; QB / WR / TE), legs (QB rushing points
  4+ a game), i10 (RB, 3+ carries inside the 10 over 3 weeks, top 15).
- Neighbours: usage up 2 / 3 / 4 / 5; matchup and total 6 / 8 / 10 / 12; legs 3 / 4 / 5 / 6; i10 2 / 3 / 4 carries.
- Gain: usable rate with the reason minus without, on residuals from the blend projection (a logistic of usable on the
  blend, per position), as the Dec 10 lab; 90% week-bootstrap range.
- Rule: a neighbour replaces the live threshold only if its gain beats the live one's by a range clear of 0
  (Bonferroni k = 13, the neighbours in all), in 3 of 4 seasons, on 100+ tagged players. Otherwise the live threshold
  stays; the printout shows each curve.

## Checks (CLAUDE.md rule 4)
- Replication: the live band's usable rate on this data next to Dec 10's 33.3% (difference printed and explained).
- Non-degenerate: every R5 cell and every R8 neighbour changes the tagged / listed set; every R7 slice is counted.
- Failure injection: a Questionable starter who played isn't in R7's graded set; a player with no Sleeper number falls
  back to ours, and one with neither isn't ranked (asserted on fixtures).
- Every printout states the window and counts.

## If anything changes
The number, its comment in build_streamers.py and its NUMBERS row change in one commit, with this lab as the source.

## After the run (Dec 18; r5_r7_r8_out.txt)
- Replication: the live band's usable rate is 32.8% here vs Dec 10's 33.3%.
- R5 (report): the bottom end of each band sits at a drop except WR (28% inside, 27% just below). No change.
- R8: every live threshold stays. i10's 4-carry neighbour changes no listed RB (the top-15 cut binds), printed as a
  failed variant rather than a pass.
- R7: QB / RB / TE hold. The filed rule moves WR's floor 7 -> 9 (23.1% on 91 vs a 28.9% bar), but the rule as written
  has no noise check and that gap is 1.3 standard errors. Not changed: the owner decides, and a rerun of this rule should
  add a range (a slice moves only if its usable rate is below the bar by a range clear of it).
