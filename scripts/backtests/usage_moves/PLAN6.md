# J70, fifth set: would routes run make the lists better? (look 10, filed Dec 29 2026 with its code, before scoring)

The owner (Dec 29): "Are there any free version that do have routes run during the season?" Before chasing a source, this asks whether routes would help. The site has them for finished seasons (data/stats, `rt`, from nflverse's participation files).

- **Window:** 2016–2025, the only seasons with routes. Trained from 2016, scored 2019–2025 (7 seasons, walk-forward, recap Weeks 6–13): list E refit on the same seasons against list E with routes. No 2026.
- **Added inputs, one version only:** his routes as a share of the team's dropbacks, and his targets per route, each in the three windows (earlier games, last 3, newest). RB, WR, TE. Ridge, 10, as before.
- **Pass (look 10):** list gain higher with its range above 0 (blocks of 4 list-weeks, k = 10), better in 5 of 7 seasons, real points not lower. Prior 25%: snaps and target share already carry most of it.
- Also printed, no pass or fail: the same for receivers and tight ends alone, and how much of a one-game jump in route share (15+ points) is still there over the next 3 games, beside snaps on the same players.

Where I'd look hardest for my own error: `rt` counts a man on the field for a dropback, so a back or tight end who stayed in to block counts as running a route; a paid source would not count him. Games without routes on file (2–3%) read as 0 there
and are left out of his windows here.

Trial runs before filing: one shuffled run (out/dry6.txt): fails, as it should. Later routes weren't shuffled in it, so it printed two real numbers that have no pass or fail: 55% of a one-game route-share jump up, and 39% of a drop,
were still there over the next 3 games (its snap figures beside them were shuffled).
