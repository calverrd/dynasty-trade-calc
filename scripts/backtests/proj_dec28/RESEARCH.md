# What the most accurate weekly rankers and Subvertadown say about their methods (web research, Dec 28 2026)

Gathered by a research agent from public pages; quotes are from the pages named. Treat it as leads: nothing here was checked against data until a test in PLAN.md says so.
The owner's photo of the leaders did not reach the session, so the list is a tally of FantasyPros' yearly pages.

## Who leads (FantasyPros in-season accuracy, 2021-2025)

FantasyPros prints each season's top 10 (https://www.fantasypros.com/nfl/accuracy/?year=2025, change the year) and no multi-year in-season table. Tally: 11 minus rank for each
top-10 finish, so anyone 11th or lower in a year scores 0 for it.

| # | Expert | Top-10 finishes 2021-2025 | Points |
|---|---|---|---|
| 1 | Patrick Thorman (Establish the Run) | 1st, 4th, 4th, 2nd | 33 |
| 2 | Sean Koerner (Action Network) | 7th, 5th, 1st, 3rd | 28 |
| 3 | Jeff Ratcliffe (FTN) | 1st, 9th, 5th, 5th | 24 |
| 4 | Joe Bond (Fantasy Six Pack) | 3rd, 2nd | 17 |
| 5 | Tyler Orginski (FTN) | 8th, 1st, 9th | 15 |
| 6= | Elisha Twerski, Kevin Hanson, Chris Raybon | | 12 each |
| 9= | Justin Boone, Nathan Jahnke | | 10 each |

Winners by year: Ratcliffe (2021), Thorman (2022), Koerner (2023), Orginski (2024), Boone (2025). 2026 through Week 15: Koerner leads. Nobody repeated as the top D/ST ranker
in five seasons and only Koerner repeated at kicker.

## How FantasyPros scores it (https://www.fantasypros.com/about/faq/football-inseason-accuracy-methodology/)

- Half PPR. Rankings are captured at Thursday's kickoff and at 1 p.m. Eastern on Sunday.
- The pool: anyone in the consensus top N or the actual top N. QB 20, RB 40, WR 50, TE 15, K 15, D/ST 15.
- Each rank is turned into the points that rank slot usually scores; the error is the absolute gap to what the player scored. Summed by position, lower is better.
- A stale rank on a player who doesn't play costs a penalty. Weekly scores become z-scores; QB, RB, WR and TE count equally in the overall; K and D/ST are left out of it.
- So it rewards order inside the startable pool, a Sunday-morning update, and pulling players who won't play.

## What the leaders have said

- **Thorman:** "I mainly focus on offensive pace and play volume"; projections "start from the top-down (league trends -> team tends -> player tends)" with "team totals" as an
  outside input; on lines, "focus on the extremes". (2023 Reddit AMA, archived.)
- **Koerner:** "I simulated every Week 3 game 10,000 times"; projections "change a bit between now and Sunday ... so they're the most accurate they can be come Sunday morning";
  opponent, weather and injury all move a QB's number. (Action Network, 2019.) Nothing found on how he weighs the market.
- **Ratcliffe (his PFF years):** "The models and algorithms behind PFF's player projections start with volume"; team scores are projected first, then game script. (PFF.)
- **Boone, Ciely, Paulsen, Smola:** late-week updating; "I rank to expected outcomes"; team plays, then pass rate, shares, and efficiency pulled toward the league.
- **Nothing sourced** for Bond, Orginski, Twerski, Hanson, Jahnke, Raybon or any D/ST leader.

## Subvertadown (subvertadown.com; his own words)

- **Form:** "multiple linear regression, sometimes including interaction terms"; "usually only 10-15 variables survive"; kept only if they help with a season held out; Lasso's
  best penalty was 0.
- **Kickers:** "'sum of all FGs' is the component with the highest predictive value"; "Missed kicks ... have very little forward-predictive value"; dome "Weak or almost
  false"; "the implied own-team score is a decent guideline (better than game total)"; a team total of 30 often means extra points, not field goals. His own untested idea:
  "distinct models for kickers whose team is expected to lose".
- **D/ST:** "D/STs depend only 1/3 on own defensive capability; the remaining 2/3 is on the opposing offense"; opponent implied points weigh strongly; "Spread adds no
  significance, after implied score is taken into account"; "past defensive sacks are not strongly predictive"; yards allowed count more than fumbles.
- **QB:** overall offense, QB rushing, the opposing defense, the opposing quarterback. "QB points allowed" predicts at 0.03.
- **Time of season:** "different models tuned to the time of season"; last season's data early "seems to be the biggest cause of the improved correlation".
- **Levels he reports:** kickers "Most sources yield a projection accuracy of 0.15, and the best ones reach 0.20-ish", his own target 0.30; D/ST 0.35 to 0.40; QB about 0.35. "There are not many ways to beat betting line consensus." More seasons did
  not always help: some inputs "got slightly worse" going from 5 seasons to 12.
- His accuracy claims are self-reported against unnamed sources.

## Other public evidence

- **Averages beat single sources:** "FFA Average outperformed individual sources in 63% of head-to-head comparisons", weekly, 2015-2025; weighting sources by past accuracy
  did not help. Weekly projections explain 3% to 23% of results by position. Projections overstate the gap between players (slope 0.91 at RB, 0.75 WR, 0.72 TE).
  (fantasyfootballanalytics.net)
- FantasyPros' consensus ranked second of all its experts in 2010.
- **Spratt (PFF):** play counts weighted 5 / 3 / 1 by season; expected touchdowns in place of rushing touchdowns; RB work split into early-down, goal-line and third-down roles.
- **Props against projections:** no public study with error numbers was found.

## Not found

A multi-year in-season table; any leader's rule for Questionable players, committees or backup QBs; how any leader weighs lines, props or the consensus; Subvertadown's ranked
list of inputs. Blocked pages: Establish the Run, Reddit (archive used), parts of FantasyPros' support site.
