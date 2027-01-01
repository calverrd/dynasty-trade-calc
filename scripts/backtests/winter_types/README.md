# Team types in winter (Dec 24 2026; PLAN.md, winter_types.py, winter_types_out.txt)
One look on real leagues. Plan and code were committed before the one run (bb4b163).

**Result: pass. In January the lineup is a better guide to next season than last season's record.** 414 pairs of seasons (base 2020–2024) from 152 public dynasty league chains, 4,892 teams.

| Guide in January | next season's share of wins | next season's Max PF |
|---|---|---|
| last season's record (what team types go by now) | 0.368 | 0.376 |
| best lineup by last season's points a game | 0.416 | 0.431 |
| **best lineup by dynasty value** | **0.485** | **0.503** |
| whole roster by dynasty value | 0.446 | 0.511 |
| last season's Max PF | 0.397 | 0.444 |

Average rank correlation inside each league.
- **The look:** lineup minus record, +0.048 [+0.033, +0.063] for wins and +0.055 [+0.040, +0.070] for Max PF, above 0 in 5 of 5 base seasons for both.
- **As types** (reported): teams the record rule calls contenders won 59.7% of next season's games and its rebuilders 39.4%. The lineup rule by points: 60.9% and 38.8%; by dynasty value: 62.6% and 36.5%, and 55%
  of its contenders were in the top third by Max PF next season, against 49%.
- It's a loose guide either way: about half of January's contenders, by any of the three rules, finished outside the top third by Max PF (45 to 51%).
- Dynasty value wasn't the look, only reported beside it. It holds in every base season, and by more than the lineup by points.

**What it means for the page.** Between seasons `teamArchetype` should go by where the best lineup ranks (the rule it already uses in a season's first weeks), from the day the season is over. A renewed league does that already: its new season
has no games. So the new-year fix (branch `dec24`) leaves team types alone there and only shows last season's records.
**January's check** (PLAN.md, revision 1; NOTES J50): base 2025 against 2026, with the page's own Win Now values. The owner sees it after that.

**Where I'd look hardest for my own error:** the leagues were reached through a few dozen managers, so they're livelier than most; team types steer advice, and nobody has tested whether better types make better advice; and "dynasty value" here is
the experts' list, not KTC's.
