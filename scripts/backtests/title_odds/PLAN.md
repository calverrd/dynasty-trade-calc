# J159: are the title and bye chances on the League tab true, and better than the records alone?

Filed Jan 1 2027, with the code, before any league of it was collected.

**Why.** The card and every trade show three chances: the playoffs, a bye, the title. J149 tested the first with the lineups in (`league-odds`, N345). The other two weren't: the page says "not graded with the lineups in". The older formula's titles were "no better than records alone" on 10 finished seasons, too few to say.

**Leagues.** `one_odds`' own kind: finished seasons 2021-2025 (the rest-of-season points start in 2021) of public Sleeper dynasty leagues with 10 to 14 teams, no divisions, 4 to 8 playoff teams, played right through. Up to 160 a season, found anew (seed 159). Some may be leagues of J143 to J152: their titles weren't read then, and no id was kept to leave them out.
New here: how the playoffs are played (one or two weeks a round, seeds dealt again or not) and the winners' bracket, from which the champion is read. A league without one champion there is left out. 2026 isn't read.

**Scored.** After Weeks 4, 6, 8, 10 and 12, each team's title chance and bye chance from the code the page runs (`run.mjs`):
N the lineups (what `league-odds` shows), D the older weights fed the same lineups, R the records alone (every team as good as the next from here on; its seeding and the schedule still count).
A title is the champion of the bracket. A bye is a place at the top of the table when the regular season ends (the first `byes` places); how often the real bracket differs is printed.

**Rules, set now.** For the title and the bye apart:
- (a) the 95% range of N less R in the Brier score, redrawing leagues, is under 0;
- (b) N is better in 4 of 5 seasons;
- (c) no band of N's chances with 300 or more team-weeks is surely wrong: 4 points off or more, and the 99% range of the gap, redrawing leagues, leaves 0 out.

*Worse than before*: the range of N less D is above 0.

**What follows.** Passes: the tests table and How it works say by how much it beats the records alone, and the "not graded" note goes. No pass: the page says so in those words and the owner decides if the title chance stays on the card and the trade strip (ACCURACY.md already asks that).
Worse than before, for the title or the bye: nothing is picked from this run; the older weights for that one number would need leagues of their own.

**Hand-set (N347).** 500 leagues at least; 4 of 5 seasons; 300 team-weeks a band; 4 points; 99%: judgement. First written as "no band more than 5 points off": on made-up champions drawn from N's own chances that failed a third of the sets by luck alone, so it was changed before this was filed.

**Chance of a pass**, by made-up champions on J149's leagues, whose titles were never collected (`out/power.txt`, 30 sets each): drawn from N's chances the title passes 27, 28 and 26 of 30 with 500, 800 and 1,100 leagues and the bye every time; drawn from the records' own chances neither ever passes.

**Looks.** Two. `lab.py --trial` first, on the set itself with made-up champions and byes: N's own chances should pass nearly always and the records' never. If not, the real run waits.

**Where I'd look hardest for my own error.**
1. In the playoffs the page gives a team the strength of its lineup over the regular-season weeks left. A star due back in Week 15 isn't in it.
2. Managers add players before the playoffs; the squads here are those of the week the chance was given, as on the page.
3. Brackets changed by hand, two-week finals: the page assumes what Sleeper's two settings mean (index.html says "assumed"). Their counts are printed.
4. The same player-weeks sit in many leagues, so the range by league is a little narrow.
5. Five cuts of one league share one champion; redrawing leagues keeps them together.

**Before the run (Jan 1 2027, `out/trial.txt`).** 981 league seasons were found and played out. With made-up champions on them, the lineups' own chances pass 33 of 40 for the title and 40 of 40 for the bye; the records' own never pass. The seven that failed
did so on rule (c) alone: true title chances break a band by luck in about one set of six. So if the real run fails on (c) alone it's a "no pass" as filed, and the page says which band and by how much.

## Result (Jan 1 2027, once, commit ab37a70c; `out/run.txt`)
981 finished league seasons of 2021-2025, 57,790 team-weeks after Weeks 4 to 12.
- **The bye passes.** Brier score 0.0687 against 0.0733 for the records alone: 6.2% better, 5 of 5 seasons, and 0.0010 better than the older weights. No band is off: said 35% and 35% came, 82% and 81%.
- **The title doesn't pass.** 0.0688 against 0.0706: 2.6% better than the records alone [95% of the difference -0.0026, -0.0010], 5 of 5 seasons, and better than the older weights (-0.0006 [-0.0010, -0.0003]). But of the 2,186 chances around 34%, 29% won: surely 4 points off or more, so (c) fails. Above that too: said 46%, 42% (898 team-weeks). The older weights are further off (47 and 36).
- The real bracket had other teams than the top of the table in 25 league seasons of 981, other byes in 1 of 940.

The page says so: byes hold up; titles beat the records alone, but a chance over about 30% has run about 5 points high. Whether the title chance stays is the owner's call, as filed.

**Put right (Jan 1 2027, later).** The first lines of this plan say the card and every trade show a title chance. They don't: the League card's title column went with the cuts of Dec 31, because ten champions hadn't shown it to beat the records, and the trade strip shows the playoffs and the bye. So the question for the owner isn't whether it stays but whether it may come back.
By season the chances over 30% (3,117 team-weeks) ran 8.7, 9.2 and 6.7 points high in 2021 to 2023, 7.4 low in 2024 and 4.8 high in 2025 (Fable's check 42, counted again here).
