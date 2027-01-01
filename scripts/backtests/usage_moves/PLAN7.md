# J70, sixth set: do points that haven't caught up change what a listed player's trade value does? (looks 11 and 12, filed Dec 29 2026 with its code, before scoring)

The question a trader would ask of the list: is a riser whose points still trail his work the one to buy, and a faller whose points still beat his work the one to sell? The site's own record leans the other way for the season-long
"running hot" and "cold" lists (hot players gained on similar players 70% of the time, cold ones 39%, NOTES), so this is two-sided.

- **Who:** list E (NUMBERS N261), RB, WR, TE, recap Weeks 5-13 as in the lists, 2021-2025: the seasons with trade values on file (five). No 2026.
- **The split:** his last 3 games (the list's own window): real points a game at or above expected points ("points there") against below ("points behind"). One cut, zero. No other window or cut is tried.
- **Outcome:** the same as before: did his DynastyProcess value beat the median of similar players (same position, within 2 years of age and 25% of value, not on the list) over the next 6 weeks.
- **Look 11, risers; look 12, fallers:** the share that beat similar players, points there less points behind. **Pass:** the range leaves out 0 (players resampled, k = 12). Then the card can say so. **A lean:** the plain 90% range leaves out 0 and 4 of 5 seasons
  agree: written down, not put on the page without the owner. Anything else: nothing here. My guess before scoring: 10% pass, 25% lean, and if there is something, points there does better.
- Also printed, no pass or fail: the median change of each group, the split under and over 4,100 on KTC's scale (1,500 in this file's units), how many are left out because no value or under 3 similar players.

Where I'd look hardest for my own error: five seasons and about 260 risers can only show a gap of 15 points or so; the same player can be listed several weeks running (so players are resampled, not rows); values are public ranks, not trades; a value at the
list's date may already hold part of the jump; names are matched by name and position.

Trial runs before filing: one with trade values shuffled (out/dry7.txt): both fail, as they should. In it the lists themselves are also built on shuffled results, so its counts (218 risers) aren't the real ones. About half of the listed players can't be compared
(under 3 similar players of the same price and age), as in look 4's trade count: 264 of the risers could.
