# J114: which list should Waiver Breakouts open on once the WOPR chart is gone?

Filed Dec 31 2026 with its code, before its run. The owner said yes to the 54 cuts of the accuracy list ("Yes. You can make the cuts").
One of them is the Usage Chart's "WOPR vs PPG" view: a harder name for the xFP chart, and J112 found target share says the same. But the
chart's Waiver Breakouts button opens on that view for receivers and tight ends, so taking it off changes which free agents are listed.
A list that tells someone whom to add shouldn't change without a test, so this change waits for after Week 18 and is graded first.

**The list today (index.html, `UV.wb`).** Last 4 weeks, men with 2+ games in them and enough usage (15 passes a game, 4 xFP a game for a
back, 6% of the targets for a receiver or tight end). Free agents at or above the middle man's usage whose points trail the line, furthest
below first; if nobody is, from the 25th percentile; if still nobody, the 5 with the most usage. Receivers and tight ends: usage is WOPR and the line is the trend.
Quarterbacks and backs: usage is expected points (xFP) a game and the line is "points equal xFP".

**Lists compared (the first 5 of each, the same number of men on both sides):**
- **A** today's (WOPR for receivers and tight ends);
- **B** the same rule on xFP a game at every position (what is left when the WOPR view goes);
- **C** no line at all: the free agents with the most xFP a game;
- **D**, printed only: the free agents with the most points a game.

**Rows.** The site's own season files, 2011 to 2025, 15 seasons (the mended ones of `past-seasons`). After each of Weeks 4 to 13. Free
agents: men past the 30 QB, 60 RB, 72 WR and 24 TE with the most points so far (12 teams); the deeper pool of the owner's leagues (53, 92,
118, 50) is printed beside it. Full PPR. **Score:** points a game over his team's next four weeks, a missed game counting 0, averaged
over the list. 2026 isn't read (the waiver lists have used their looks at it).

**Two looks (k = 2), 97.5% ranges, seasons drawn 4,000 times.**
1. B against A, receivers and tight ends, each position the same weight. **B takes A's place unless its range lies wholly below 0.** If it
   does, the button goes for those two positions and no list replaces it.
2. C against B, all four positions, each the same weight. **C takes B's place if its range lies wholly above 0 and it is better in at least 12 of 15 seasons.** Otherwise the line stays.

**Said before the run.** I expect B and A to be level. I expect C to beat B: sorting by how far a man trails the line puts low scorers
first, and points say something about next month too. 60%.

**Not shown by this:** whether anyone could still add these men that week (no old rosters), nor trade value.
**Where I'd look hardest for my own error:** the free-agent pool is a stand-in; back-to-back weeks list the same men, so weeks aren't
independent (that is why seasons are drawn, and 15 is few); xFP reaches the page a week late and here it doesn't.

## Result (one run, Dec 31 2026; out/run.txt)
15 seasons, 2011-2025, 600 position-weeks, the first 5 of each list, points a team game over the next four weeks (a missed game counts 0), full PPR.

| Look | Difference | 97.5% range | Better in | Rule |
|---|---|---|---|---|
| 1. xFP list (B) against today's WOPR list (A), receivers and tight ends | +0.06 a game | -0.39 to +0.51 | 9 of 15 | **B takes A's place** |
| 2. Most xFP, no line (C) against B, all four positions | +0.28 | -0.11 to +0.69 | 9 of 15 | **Doesn't pass: the line stays** |

So the button opens on xFP a game at every position, and nothing about the list gets worse. It gets no better either: the men differ (four or
five in ten are the same) and score alike. My guess on look 1 was right and on look 2 it wasn't: the lean is the way I said, but the range holds 0. Most points (D)
is no better than B (-0.20 [-0.77, +0.38]). In the deep pool all of it is within 0.05 a game.

What the list is worth, for scale: its first 5 score 6.1 (backs) to 8.6 (quarterbacks) a game, against 5.03 for every free agent with enough usage. That is a
picked five against everybody, not a test that was filed.

**Where I'd look hardest for my own error:** the ranges draw 15 seasons; 9 of 15 is what a coin gives. "Level" here means "not shown to be worse",
by up to 0.39 a game. The free agents are a rule of thumb (points so far), not old rosters. No other form is to be tried on these seasons.
