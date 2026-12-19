# Two checks on unseen 2026 data — plan filed Dec 18 2026, before either runs

Owner (Dec 18): start the two ideas from the Weekly Report audit brief that use only 2026, a season none of these
rules was fit or chosen on. Both are confirmations of shipped or candidate rules, not new fits.

## A. Starter odds, said vs did (N43; write_column.py `ODDS`, fit on 2016-2025 movers by bt_odds.py)
- Rows: exactly bt_odds.py's recipe on season 2026 (build_report.movers, |change| 8+, one candidate per name), as-of
  Weeks 5-9: the 5-week horizon has to be complete, and data/stats/2026.json runs through Week 14. As-of Weeks 10-13
  (a short horizon) are left out, not scored.
- Odds: the live `ODDS` constants applied to each row (the column's own formula); outcome as bt_odds.py (his PPG over the
  next 5 weeks, 2+ games, at or above that window's top-24 / top-12 cut).
- Report: said vs did per position and pooled, Brier against the 2026 base rate and against bt_odds.py's 2022-2025
  test Brier (printed beside it), calibration in bins with 15+ rows.
- Rule: the odds hold if pooled said vs did is within 5 points and the 90% bootstrap range (resampling as-of weeks) of
  that gap contains 0. If not, the miss goes to the owner (a refit with 2026 in January is the fix, not a change now).

## B. Streamers reason "total": top 6 vs top 8 (R8's closest challenger, not clear on 2022-2025)
- 2026 Weeks 3-14 (the stats file's last week). Ranking: ours alone (the walk-forward projection, /tmp/jan/base.pkl),
  because Sleeper's 2026 weekly projections aren't archived here (the projlog holds Weeks 13-15 only). So this is the
  live band on ours, not the live blend: said plainly in the output.
- Same machinery as r5_r7_r8.py: the live band on that ranking, QB / WR / TE listed, gain = usable rate with the reason
  minus without, beyond a per-position logistic on the projection.
- One pre-registered comparison (k = 1): top 6's gain minus top 8's, 90% week-bootstrap range. "Supports top 6" only if
  the range is above 0; otherwise top 8 stays (and R8's 2022-2025 result already kept it).

## Checks
- A: the recipe reproduces bt_odds.py's 2025 row count for as-of Weeks 5-9 when run on 2025 (parity before 2026).
- B: r5_r7_r8.py's band on 2025 with ours alone reproduces as a sanity print; top 6 and top 8 tag different players.
- Window and counts in every printout.

## Results (Dec 18; *_out.txt)
- A, starter odds: parity exact (2016-2025 rows RB 2178 / WR 3920 / TE 1670 = the shipped fit's n). 2026, as-of Weeks
  5-9, 348 movers: pooled said 34.9% did 33.0% (+1.9; 90% range +0.5 to +3.3), skill 38.7% over the base rate (Brier).
  By the filed rule that is a miss (the range leaves out 0), though it is within 5 points: RB runs hot (said 52, did 47),
  WR and TE are on the mark (+1.0, −0.3). To the owner: the planned fix is the January refit with 2026 in the rows; RB's
  25-50% band (said 36, did 24, n 29) is the place to look.
- B, total top 6 vs 8: 636 listed QB / WR / TE on ours, Weeks 3-14. Top 6 −0.2 points vs top 8 (range −9.0 to +7.5):
  top 8 stays, matching R8 on 2022-2025.
