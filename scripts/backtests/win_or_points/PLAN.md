# Should a team that's behind start the boom-or-bust man? (a reading, Jan 1 2027)

Nobody has looked at this here: every test of ours asks who scores more, and a fantasy week is won by beating one opponent. The owner, Dec 31 2026: "there a lot of different angles to evaluate". It changes nothing on the site by itself, picks no form, and has no pass mark: it measures sizes and does the sum.

**The sum.** With a gap between two lineups of d points and a spread of the whole game of s, a team wins with chance Phi(d / s). Swapping a man for one with the same projection and a variance larger by v moves the spread by about v / 2s. So for a team that is behind by b points, extra variance v is worth b / s x v / 2s points of projection (and costs a favorite the same). That is the number printed: how many projected points a team that is behind may give up for the wilder man.

**What is measured, 2022-2025, the live number's held-out errors (`~/proj_lab/where/R.pkl`, men with 5 points or more projected):**
1. the spread of the errors by position and by size of projection;
2. how far a man's own spread can be told beforehand: men with the same position and projection, split by how wild his last games were (spread of his points over this season's games so far, 4 or more), a third at each end; the spread each third then had;
3. how a quarterback's error goes with that of his own first receiver, tight end and back (projected first on his team), and with the other team's;
4. the spread of a whole game: nine starters a side (QB, 2 RB, 3 WR, TE, kicker, defense; kicker and defense 4.7 and 6.5 points of spread from the K/DST labs' errors, an assumption).

**Where I'd look hardest for my own error.** Scores aren't bell-shaped (a long tail upward), which makes the sum a little small for a team far behind. A full-point league. A team's own last games before the week only.

**What it showed (read.txt; a reading, run once before this file was committed).** 13,873 player-games, 2022-2025.
- **Boom or bust isn't something his game log tells you.** Men with the same projection, split by how wild their season had been: the calmest third's next game had a spread of 7.4 points for quarterbacks, 6.9 backs, 6.8 receivers, 6.6 tight ends; the wildest third's 7.5, 6.9, 7.1, 6.3. Picking by it is worth under a tenth of a projected point even 30 behind; the top of its range is 0.19 (Fable, Jan 1). This was tested game to game inside a season, after 4 games or more, not from one season to the next.
- **What does go together is a quarterback and his own first receiver** (errors correlated 0.36; his tight end 0.29, his first back 0.08). For a team 20 behind, his receiver is worth about half a projected point more than another receiver with the same number; for a team 20 ahead, half a point less.
- Fable's ranges for what goes together, and what it is worth to a team 20 behind that starts the quarterback: his first receiver 0.47 of a point, his first tight end 0.30, the other team's quarterback 0.23.
- So: start the highest projection. The score of the game is a tie-break and no more: inside half a point, a team behind leans to its own quarterback's receiver or tight end, a team ahead away from them.
- For the site (January wording, nothing now): the Stats chart "Floor vs ceiling" calls a man steady or boom / bust. True of his past; it should say that it doesn't carry over.
