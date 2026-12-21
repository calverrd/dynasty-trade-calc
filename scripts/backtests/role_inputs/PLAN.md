# Role Forecast: the inputs we don't have (filed Dec 21 2026, before any score)

Owner (Dec 21): "also, take a look at our role forcaster", with a public description of the outside score ours is
modeled on. Its listed inputs: snaps, rush share, route participation, target share, catchable targets, catchable air
yards, PPG. We have snaps, rush share, target share, air-yard share and PPG. Lab only; the freeze holds.
Already failed and not repeated (role_util_lab, Dec 18): red-zone / goal-line / short-yardage / two-minute shares, first
downs, WOPR, share stability, vacated usage; xFP as an input (Lab 55).

## Rows, target, control
role_util_lab's own windows: RB / WR / TE seasons with 8+ games, a forecast after each game from his 4th, target = PPR PPG over his
next 4 games. 2016-2025 (rule 5: snap and air-yard shares need 2016+). **Control:** the page's two reads (v1 on the last 4,
v1 on the season) refit walk-forward by ridge (alpha 10). Every challenger = control + its inputs, same fit. Scored
2018-2025 (two seasons to train on first), except C. **2026 isn't touched:** it is reserved for the January confirmation (R33 / J17).

## Looks (k = 5, Bonferroni 5)
- **A. Routes:** routes / the most routes by a teammate that game (a route-share stand-in), last 4 and season. The data is
  published only after a season, so a pass can't ship; it says whether a paid or in-season source is worth finding. Prior 35%.
- **C. Catchable:** share of the team's catchable targets and of its catchable air yards, last 4 and season (nflverse FTN
  charting, in season, 2022 on). Scored 2023-2025 only, three seasons, control refit on the same rows. Prior 25%.
- **T. Track record:** last season's PPG (8+ games) and a flag for none. Seen to help Dec 9-10 (WR -0.09, TE -0.05, RB -0.02,
  Fable's script); re-run here on our windows with a stated spec. Prior 80%.
- **D. Draft capital:** log pick for players in Years 1-3 (0 after, with a flag), on top of T. Prior 45%.
- **S. Silent games:** games with a snap and no stat line counted as zero-share, zero-point games in the inputs. Target for this look
  only = PPG over his next 4 games with a snap, for both sides. Prior 55%.

## Pass
MAE down against control, 90% range (player-season clusters, 3,000 draws, Bonferroni 5) below 0, better in 6 of 8 seasons (C: 3 of 3), Spearman not
lower, and bias not moved away from 0 by more than 0.05. A pass goes on the January list and is confirmed on 2026 there.

## Where I'd look hardest for my own error
- C has three scored seasons and a one-season first training set.
- T turns a role score into part role, part track record: the owner's call even if it passes.
- Windows need 8+ games and 4 future games, so nobody hurt mid-window is graded.
