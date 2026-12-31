# J111: does the Stats tab's xFP/G say more about the weeks ahead than points a game?

Filed Dec 31 2026 with its code, before its run. The accuracy list (ACCURACY.md) had no test for the column itself. It feeds nothing
new: whatever comes out, only the words beside the column and the list's row change, and those wait for the owner.

**What a reader takes from the column.** "Points his chances were worth." If that is so, a man's xFP/G so far should tell more about his
points in the weeks ahead than his points a game so far. The simple version it has to beat is points a game.

**Rows.** QB, RB, WR, TE, regular season Weeks 1 to 17, seasons 2011 to 2025 (15). After Weeks 4, 8 and 12: men with 3+ games so far and
3+ games after, at 5+ points or 5+ xFP a game so far. A game is a week with a stat line (the stats file's rule). Full PPR for all, the
tight end's extra half point left out because xFP doesn't have it. Target: his points a game after the cutoff.

**Two looks, all positions together, each position printed.**
1. xFP/G alone against points a game alone.
2. The two together against points a game alone.

Each is a straight line fitted per position on earlier seasons only, so a stat that runs high or low isn't punished for it. Graded
2014 to 2025 (12 seasons; three to learn from first). Score: average miss in points a game.

**Rule.** A look passes when the miss is smaller, the 97.5% range (two looks; players drawn 2,000 times, all of a man's rows together)
stays below zero, and it is better in 8 of 12 seasons.

**Said before the run.** Look 2 probably passes and look 1 may go either way: points a game holds touchdowns a man may not repeat,
but also what he does with his chances, which xFP leaves out.

## Result (Dec 31, one run; out/run.txt)

7,819 graded rows, 992 players, 2014 to 2025, full PPR. Average miss on points a game for the weeks ahead.

| | Miss | Better in | |
|---|---|---|---|
| Points a game alone | 3.168 | | |
| 1. xFP/G alone | 3.169 (+0.001, 97.5% range -0.048 to +0.048) | 5 of 12 | no: a tie |
| 2. Both together | 3.103 (-0.065, range -0.089 to -0.042) | 11 of 12 | passes |

- xFP/G by itself is as good a guide as points a game, not a better one. It is the better one after Week 4 (3.01 against 3.10, 10 of 12
  seasons) and for tight ends (2.59 against 2.70, 10 of 12), the worse one after Week 12 and for quarterbacks and backs.
- Read together they beat points a game alone at receiver, tight end and back, and xFP/G alone at receiver and back (at tight end the two together are only 0.014 better than xFP/G by itself, which is luck's size). At quarterback it adds next to nothing.
- So the column stays, and the page's own use of it is right: beside points a game, not in its place.
- **Where I'd look hardest for my own error:** games with a snap and no stat aren't in these files, so a low man's points a game run a
  bit high in both columns; J112 repeats look 2 on the site's own files, where they are: there it clears the bar at receiver and comes close at back and tight end.
- **"The weeks ahead" means if he keeps playing.** A man who plays fewer than three more games isn't graded: 13% of the rows, 22% after Week 12 (an early reader's count).
