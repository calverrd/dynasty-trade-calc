# What the most accurate weekly rankers and one streaming site say about their methods (web research, Dec 28 2026)

Gathered by a research agent from public pages. Treat it as leads: nothing here was checked against data until a test in PLAN.md says so.
[Shortened Dec 30 2026 on the owner's word: outside analysts, their sites and paid services aren't named in this repo. What was learned stays, in our own words.]
The owner's photo of the leaders did not reach the session, so the list was a tally of FantasyPros' yearly pages.

## Who leads (FantasyPros in-season accuracy, 2021-2025)

FantasyPros prints each season's top 10 (https://www.fantasypros.com/nfl/accuracy/?year=2025, change the year) and no multi-year in-season table. Tally: 11 minus rank for each
top-10 finish, so anyone 11th or lower in a year scores 0 for it. The top five had 33, 28, 24, 17 and 15 points, with two to four top-10 finishes each. Five different men won the five years.
Nobody repeated as the top D/ST ranker in five seasons and only one repeated at kicker.

## How FantasyPros scores it (https://www.fantasypros.com/about/faq/football-inseason-accuracy-methodology/)

- Half PPR. Rankings are captured at Thursday's kickoff and at 1 p.m. Eastern on Sunday.
- The pool: anyone in the consensus top N or the actual top N. QB 20, RB 40, WR 50, TE 15, K 15, D/ST 15.
- Each rank is turned into the points that rank slot usually scores; the error is the absolute gap to what the player scored. Summed by position, lower is better.
- A stale rank on a player who doesn't play costs a penalty. Weekly scores become z-scores; QB, RB, WR and TE count equally in the overall; K and D/ST are left out of it.
- So it rewards order inside the startable pool, a Sunday-morning update, and pulling players who won't play.

## What the leaders have said

- **Top down:** pace and play volume first; the league, then the team, then the player, with team totals as an outside input. Lines matter mostly at the extremes.
- **Simulation:** one plays each game out thousands of times and keeps changing his numbers until Sunday morning; opponent, weather and injury all move a quarterback's.
- **Volume:** another starts from volume, with team scores projected first and game script after.
- **Late and pulled in:** several update late in the week, rank to the expected outcome, and pull efficiency toward the league.
- **Nothing sourced** for the rest, or for any D/ST leader, or on how anyone weighs the market.

## One streaming site (kickers, D/ST, quarterbacks)

- **Form:** plain linear models, sometimes with inputs multiplied together; 10 to 15 inputs are left, kept only if they help with a season held out; pulling the weights in gained nothing.
- **Kickers:** field goals made say the most about later weeks, misses almost nothing; a dome is weak or false; the team's own implied points beat the game total; a very high team total often means
  extra points, not field goals. An idea the site hadn't tested: a separate model for kickers whose team is expected to lose.
- **D/ST:** about a third is the defense and two thirds the offense it faces; opponent implied points weigh strongly and the spread adds nothing after them; past sacks predict little; yards allowed
  count more than fumbles.
- **QB:** the offense overall, his rushing, the defense and the quarterback he faces. Points allowed to quarterbacks predict almost nothing (0.03).
- **Time of season:** a different model by time of season; last season's data early is where most of the gain seems to come from.
- **Levels reported:** kickers 0.15 for most sources, about 0.20 for the best, its own target 0.30; D/ST 0.35 to 0.40; QB about 0.35. Little beats the betting lines. More seasons did not always help:
  some inputs got slightly worse going from 5 seasons to 12.
- The accuracy claims are its own, against sources it doesn't name.

## Other public evidence

- **Averages beat single sources:** in one public study the average beat a single source in 63% of head-to-head comparisons, weekly, 2015-2025; weighting sources by past accuracy
  did not help. Weekly projections explain 3% to 23% of results by position. Projections overstate the gap between players (slope 0.91 at RB, 0.75 WR, 0.72 TE).
- FantasyPros' consensus ranked second of all its experts in 2010.
- **Another method on record:** play counts weighted 5 / 3 / 1 by season; expected touchdowns in place of rushing touchdowns; RB work split into early-down, goal-line and third-down roles.
- **Props against projections:** no public study with error numbers was found.

## Not found

A multi-year in-season table; any leader's rule for Questionable players, committees or backup QBs; how any leader weighs lines, props or the consensus; the streaming site's ranked
list of inputs. Some pages were blocked or paid.
