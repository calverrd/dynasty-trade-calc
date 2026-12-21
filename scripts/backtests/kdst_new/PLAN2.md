# The January kicker lab run early, and three schedule-edge looks (filed Dec 21 2026, before any score)

Owner (Dec 21): "There were some things on our January list that you might start with looking at for kickers in defense" and "is our schedule edge as sharp as it can get".

## Kicker lab (k_drive_stall/PLAN.md, revision 2; k = 3, already registered)
- Blocks A, B and D as filed, scored 2002-2025, that plan's bar (pair order, 96.7% range above 0, 16 of 24 seasons, half the seasons in each era, the two guards). **2026 stays shut.** Looks count in 2026.
- **Lab F doesn't come first:** it was run Dec 18 and failed for both kickers and D/ST (jan_prework/out/lab_f.txt); the plan's "never run" was out of date. The incumbent is the live form, refit walk-forward.
- Where the plan leaves room: a season's league rate before Week 3 isn't needed (Weeks 3+). The kicker for a team-week is the one with the most tries for that team in its earlier games this season, not who kicked that day.
  Block D's attempts use the refit incumbent's inputs. The week split isn't built: D is scored pooled, and that is said in the output.

## Schedule edge, offense (its own dataset; k = 3)
The Dec 9-10 lab compared 17 ratings; only the betting line helped. Not tried:
- **E1, an estimated line for weeks with none posted.** The page falls back to points allowed alone there. The estimate is the K / D/ST pages' own (each team's last 6 posted lines, +0.8 at home, N17), entered as implied minus own
  average, with today's `SE_LINE` weights. Scored on games 1-3 weeks ahead (Weeks 5-17), pretending no line is posted. To beat: the no-line rating. Prior 60%.
- **E2, game script:** the spread added beside the implied total, per position. Next game. Prior 25%.
- **E3, more seasons:** `SE_LINE`'s two weights fit on every earlier season from 1999, not 2016 on. Next game. Prior 15%.
- Seasons 1999-2025 (box scores and lines both cover them); 2002-2025 scored, walk-forward. E2 and E3 against the two-input form refit walk-forward on 2016+ (E3) or the same seasons (E2), so E3 is scored 2019-2025.
- **Decides:** rank correlation, within a week and position, with the position group's points above its own average. 96.7% range (week clusters, 3,000) above 0 and better in two-thirds of seasons.

## Where I'd look hardest for my own error
- Closing lines stand in for the lines a page would have had 1-3 weeks earlier; E1 uses only lines from games already played, so it doesn't lean on that.
- Kicker play-by-play before 2006 has thinner field goal detail; the count of rows with no play-by-play is printed.
