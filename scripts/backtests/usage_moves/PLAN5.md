# J70, fourth set: does it matter why the work opened up? (look 9, filed Dec 29 2026 with its code, before scoring)

A back whose teammate went on injured reserve keeps the job longer than one filling in for a week. The forecast (list E) can't tell them apart: set three's "mates" inputs counted the missing work, not how long it stays missing.
McFarland and Heath both read it this way in their free pieces (who is out and for how long; usage "since" an event instead of over the last three games).

## Data
nflverse weekly rosters, 2013–2025 (roster_weekly_YYYY.csv): each player's team and status in the week of the newest game. That is known before the report's Tuesday, so a teammate put on injured reserve after that game still counts as short-term here.
The live site would know more (Sleeper's list on the day). Window as before: trained from 2013, recap Weeks 5–13 (lists from Week 6), RB, WR, TE. No 2026.

## Input groups on top of E's fifteen
1. **mates2**: expected points a game usually taken by teammates (RB: backs; WR / TE: both) who played in 2+ of his earlier games but not his newest one, in two sums: **long** (injured reserve, PUP, suspended, exempt, or no longer on the team)
   and **short** (still on the team's active roster); and a teammate who came back in it (set three's).
2. **since**: his five usage measures over every game this season in which the same teammates with a role (5+ expected points a game, 2+ games) were missing as in the newest one, and how many such games (up to 6).
3. **clean** alone (qualified in set three, never tested by itself), and **halves** alone (missed by one season there).
4. Together: mates2 + since; mates2 + clean; mates2 + clean + halves; all four.
Eight variants. Model form unchanged (ridge, 10).

## Rule
Explore on 2016–2021, walk-forward. A variant qualifies if it lowers the squared miss, raises the list's gain, wins 4 of 6 seasons on it, **and** doesn't lower real points (added after look 5 failed on that). The qualifier with the biggest list gain
is tested once on 2022–2025 against E. If none qualifies there is no test, and E stays.
**Pass (look 9):** list gain higher with its range above 0 (blocks of 4 list-weeks, k = 9: every look in J70), better in 3 of 4 seasons, real points not lower. Prior 25%.
2022–2025 has been scored for C, E and look 5's challenger, so it is not a fresh window; a pass would still need 2026.

## Where I'd look hardest for my own error
- Status codes changed over the years (2013–2018 have no "inactive" code; 2013–2015 spell five teams differently and mark 7–11% of men who played as "reserve"). Only on the active roster or not is used. Those three seasons only train.
- Checked before filing, inputs only: of players who sat a game after 2+ for the team, those on the active roster played 45–55% of the team's next three games, the others 5–21%.
- "No longer on the team" includes players cut or traded; that is long by any reading.
- A player listed on two teams in a week (2013–2015): the team of his newest game decides.
- The since window can be one game (the newest) for a new absence, which repeats an input the forecast has.

## Trial runs before filing
A shuffled run only (out/dry5_dev.txt): nothing qualifies, as it should. The first shuffled run had the five team codes wrong; the code now stops if under 98% of the men who played are found on their team's roster.
