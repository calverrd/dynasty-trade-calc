# Matchups: a win chance that counts the score (filed Dec 21 2026 with its code, before any real score)

Owner (Dec 21): "Audit everything for bugs and ways to make it better" on the League page. During games the card keeps showing the pre-game chance (67% for a team that is behind with one game left).
The League tab's dataset has used 0 of its 8 looks for 2026. Lab only; 2026 isn't touched. `--dry` picks winners at random.

## One look (k = 1)
**Live chance** = normal CDF of (lead now + projected points still to come for A − the same for B) ÷ spread. "Still to come" = projections of starters whose NFL game hasn't kicked off. Spread² = the league's weekly spread² ×
(share of A's projection still to come + the same for B). The weekly spread is the playoff model's own (each team's scores around its own mean, one season at a time; the page uses the current season's the same way). Nothing is fitted.
**Rows:** the owner's four leagues' finished seasons that Sleeper's projection archive covers (2023–2025), every regular-season and playoff week with two set lineups. League and team names stay out of the repo.
**Read at four moments (Eastern):** after Saturday (Thursday, Friday and Saturday games in), after Sunday's 1 p.m. games, after Sunday's 4 p.m. games, and before Monday night. Games in progress aren't tested. Only games with points still to come are scored at each moment.
**Compared with:** the pre-game chance from the same projections and spread, which doesn't move.
**Window:** 2023–2025, the seasons these leagues have finished and the projection archive covers (10 league-seasons, 1,225 games). 2022 has an archive but no finished season of these leagues.
**Pass:** at each moment, lower log loss than the pre-game chance (90% range above 0, weeks resampled within league-seasons); and well calibrated over all moments: every 20-point band with 100+ rows within 6 points of what happened. Prior 80%.

## What it would change
The card's % during games, and title odds during the playoffs (the same formula for this week's games, then the playoff model's own team means for later rounds). Title odds themselves can't be tested on 10 champions; the page will say so.

## Where I'd look hardest for my own error
- The archive's projections already know Sunday's inactives, which the page's midweek number doesn't.
- Bench swaps made after a first kickoff show up as the final lineup here.
- A real card also shows games in progress, where I use the projection × the share of 3 hours 10 minutes left: not tested.
- The spread uses the whole season's scores, so an early week's chance knows a little about later weeks. Both chances share it.
- A starter with no archive row projects 0 until his game is played (the archive covers QB, RB, WR, TE, K and DEF).
- Weeks are resampled, but the four moments of one game aren't independent, so the calibration bands are less certain than their counts look.

## Partial runs
Dec 21: `--dry` once (random winners, `out/dry.txt`): fails as it should, every band near 50%. No real result was seen before filing.

## Result (Dec 21, run 1, `out/run1.txt`)
Pass: lower log loss at all four moments (smallest gain +0.029, 90% +0.018 to +0.041, after Saturday) and every band within 2 points.
