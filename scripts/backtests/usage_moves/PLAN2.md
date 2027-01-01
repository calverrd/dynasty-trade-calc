# J70, second set: the usage forecast with two guards (filed Dec 29 2026 with its code, before scoring)

Why: list C passed (PLAN.md), but on this season's Week 15 edition (who was listed, not what happened after) its fallers held two kinds of player who aren't losing a job: stars whose usage had barely moved,
picked because the forecast pulls high numbers toward average; and players who left their newest game early.

## One look (four in all, so its range is Bonferroni k = 4)
- **E. C with guards.** A riser's usage-only score must be up 8+ and a faller's down 8+ (the report's own cut, NUMBERS N36), in his last 3 games or in his newest game, and the forecast must agree on the direction.
  A faller whose newest game was under half his usual snaps (the report's own "limited" flag, N41) is left off: the page would show him apart, as hurt or left early. Same number of players as A each week, fewer if fewer qualify.
  Prior 85%.
**Pass:** as PLAN.md (better than A, range above 0, 75%+ of seasons, real points not lower), and at least 80% of A's places filled.
**Reports:** E without the limited rule; E's risers' trade values; E by position; how many places E shares with C; what the left-off "limited" fallers did next.

## Where I'd look hardest for my own error
- E was shaped after C's result and after seeing one 2026 list, so it isn't a fresh idea; its seasons are the same ones C passed on.
- Leaving limited fallers off removes players who mostly bounce back, which helps E's faller side by itself. The report without that rule shows how much.

## Trial runs before filing
One shuffled run (out/dry2.txt): E doesn't beat A, as it should. It printed one real number, the share of limited fallers who missed the next game (42%), which has no pass or fail.

## Rerun
`python3 -W ignore lab2.py REPO <clone>` (`--dry` shuffles the outcomes). It runs lab.py's own row-building and forecast code, unchanged, then adds E.
