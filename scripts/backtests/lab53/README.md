# Lab 53: J10 team timeline, team-level check of the age curve (Dec 12 2026)

Plan filed first: `lab53_plan_team_timeline.txt` (12:05pm Central, sha256 94389e97e0c25bdd). Spec from Gemini's Track 3
workshop. One change from that spec: the window is base seasons 1999-2024 (every season in the nflverse cache), not
brief 41's 2010-2024, which was set by the raw folder Fable had. Run: `python3 l53.py <repo> <raw dir with stats_1999..2025.csv,
players.csv>`, printout `l53_out.txt` (about 75 seconds). Rows as brief41/tl41.py, leagues as brief41/tl41_teams.py.

**Step 0:** exact. tl41.py and tl41_teams.py, unchanged, reproduce tl41_out.txt and tl41_teams_out.txt byte for byte.

The shipped curve (S, built on 2015-2024) is compared on the 16 base seasons it never saw: 1999-2013 and 2024. The
challengers are scored out of fold: F, one flat ratio per position, and R, tl41's recipe on 10+ PPG rows. P is plain PPG.

## Results (tilted leagues: teams differ in age, like real dynasty leagues; S's 16 held-out seasons)

| Team order, rank correlation with truth | 1 year | 2 years |
|---|---|---|
| S minus plain PPG | +0.155 (2.5th +0.053; 12 of 16) | +0.306 (13 of 15) |
| F minus S | -0.166 | -0.317 |
| R minus S | -0.001 (walk-forward -0.023) | +0.008 |

- **Verdict: neither challenger passes, so the shipped curve stays.** January re-grades it with base season 2025.
- **The wider window changes brief 41's picture.** On its 5 held-out seasons, the curve's edge over plain PPG had a
  range through zero (+0.091). On 16 seasons it clears zero, and its badges hold up: teams labelled "Window closing"
  fell 83% of the time, against 51% for unlabelled teams at the same rank today; "Rising" teams rose 81% of the time,
  against 54%.
- **The flat ratio is a dead end for the page.** It has the lowest single-player error (4.29 vs 4.47 next-season PPG),
  but it can't tell old teams from young ones, and that is the timeline's whole job.
- **For single players, the curve still doesn't beat plain PPG on order** (-0.007 on 16 seasons; brief 41 had -0.034
  on 5). The card wording from patch 124 (good at team level, not a single-player forecast) still fits.
- In random leagues the 1-year edge is small (+0.014, range through zero), but the 2-year edge is +0.072.
