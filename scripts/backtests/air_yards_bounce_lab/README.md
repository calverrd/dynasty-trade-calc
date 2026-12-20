# WR air-yards bounce (Dec 19 2026, lab only)

Idea (owner, Dec 19, for props someday): WRs with lots of air yards but few points last week, or the reverse, may be
mispriced the next week. No prop lines are archived, so Sleeper's projection stands in for the market.
Run: `python3 run_air_bounce.py <repo> <f2013 frame> <db_playerids.csv> out`.

**Result, 2022–2025, 5,235 WR-weeks (Sleeper 5+): no lead against Sleeper, our number, or the page blend.**
- High air yards, low points: −0.11 vs other WRs [−1.25, +1.11]; the seasons split.
- Low air yards, high points: +0.77 [−0.59, +2.23]; 3 of 4 seasons positive. If anything the hot week carries over,
  the opposite of an overreaction, but the range includes 0.
- Where I'd look hardest: groups are small (about 200 a group), and Sleeper isn't the prop market; real lines may move
  differently. Worth rerunning once the prop log has a season of lines.
