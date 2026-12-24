# Whose future first? (Dec 24 2026; PLAN.md, future_firsts.py, future_firsts_out.txt)
Three looks on 4,892 teams of 152 real dynasty league chains, base seasons 2020–2024. Plan and code were committed before the one run (2576175). Early = the first third of the draft, by the page's default order.

- **The thin-lineup flag holds.** 60% of flagged teams' firsts landed early after the next season, 23% of the others' (+37 points [+34, +40], 5 of 5 seasons). Two seasons on: 51% against 27%.
- **The aging-roster flag doesn't, for the next season.** 31% against 33% (−2 [−5, −0]). A team that's old but not thin landed early only 22% of the time, probably because old rosters are built to win now. Two seasons on it does say something: 41% against 30%, and old
  but not thin 34% against 24% for teams with neither flag (reported, not one of the looks).
- **A future first priced by the team it comes from beats one price for all.** Against KTC's Mid for everyone (the page) the error falls from 497 points to 422, against one average price from 464; better in 5 of 5 seasons both ways.

| The first comes from a team whose lineup is in the | lands early / mid / late next season | worth (2028 first, Mid = 4,860) | two seasons on |
|---|---|---|---|
| weakest third | 55% / 33% / 12% | 5,282 (+9%) | 48% / 32% / 20% |
| middle third | 29% / 38% / 33% | 5,010 (+3%) | 31% / 38% / 31% |
| best third | 13% / 29% / 58% | 4,815 (−1%) | 18% / 30% / 52% |

Lineup = the best starting lineup by dynasty value, in January.

**For January, on the owner's say (NOTES J51, J52):**
1. The ⚑ on the pick grid: thin lineups for the first two drafts away, thin or aging for the one after, with these numbers in its tooltip.
2. The calculator prices a future first by its team's lineup third instead of Mid. It moves trades by up to about 9% of a first, so it goes through the card replay before anything ships.

**Where I'd look hardest for my own error:** real draft orders differ (Max PF, toilet bowls, lotteries); the leagues are livelier than most; the prices are one day's KTC, where Mid sits close to Late, so part of the gain on Mid is that an
average first is worth more than a Mid one (the second comparison leaves that out, and the team still helps).
