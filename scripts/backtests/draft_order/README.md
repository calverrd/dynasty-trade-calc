# The playoff teams' picks in the projected draft order

Dec 24 2026 (Claude Opus 5.6), from the owner's ask to check every number on League, Trade Calc and Trade Chart against
Sleeper. `backtest.mjs` runs the page's own `playoffRun` (lifted from index.html) on last season's bracket and compares
the order with the one each league really drafted in. It prints pooled numbers and League A–D only.

    node scripts/backtests/draft_order/backtest.mjs

**What was wrong.** With the playoffs on, the page still put the whole playoff field in worst-record order in Leagues A,
B and D, so a team already knocked out could sit at 1.12 and one still playing at 1.07. In League C it showed 1.01 on a
team that had lost its Toilet Bowl game and can pick 1.03 at best.

**Population.** Every rookie draft Leagues A, B and D have held after a season with a finished bracket on Sleeper (the
drafts of 2024, 2025 and 2026: 9 drafts, 60 playoff-team picks), and League C's one (2026). Target: the slot the team
drafted from. Run Dec 24 2026.

| Rule for the playoff teams | Picks | Exact | Average miss | Worst |
|---|---|---|---|---|
| Worst record first (the page before) | 60 | 9 | 1.93 | 7 |
| In the order they go out, before any game | 60 | 9 | 2.00 | 7 |
| … with round 1 in | 60 | 26 | 0.83 | 3 |
| … with round 2 in | 60 | 34 | 0.53 | 3 |
| … with every result in | 60 | 42 | 0.40 | 3 |

- In all 9 drafts the playoff teams picked in the order they went out: round 1's losers, then round 2's, the runner-up,
  the champion last. (This was seen first, by eye; the script repeats it on the page's code. It is what the leagues did,
  not a fit, so there was nothing to hold out.)
- Before the first result, guessing every game does no better than worst record first, so the page changes nothing until
  one is in.
- Inside a round the leagues don't agree on an order (worst record first, or the loser of the placement game first).
  Worst record first stays, as it was: the misses left are there.
- The teams outside the playoffs were already right: 36 of 36 picks exact in Leagues A and D (League B draws its first ten).
- League C, by its own rule (`DIV_BRACKET_RULES`): 12 of 12 with every result in.

## Other leagues

The rule was read off the same 9 drafts it's graded on above, so `other_leagues.mjs` asks the question of leagues it
never saw: every public dynasty league of the four leagues' 55 managers, seasons 2024 and 2025, the four left out. The
script, its population and both rules were written before the first run.

    node scripts/backtests/draft_order/other_leagues.mjs

344 league-seasons have a finished bracket. `playoffRun` reads all 344, and has Sleeper's own champion and runner-up in
all 344. Cut off after each round, it reads all 1,028, with everyone already out where he went out. 273 of the leagues
held a rookie draft the next year:

| Rule for the playoff teams (1,654 picks) | Exact | Average miss | Closer in |
|---|---|---|---|
| Worst record first | 478 | 1.30 | 6 leagues |
| In the order they go out | 1,232 | 0.32 | 249 leagues |

18 leagues come out the same. In 255 of 273 the playoff teams picked round by round exactly.

**Second look** (added after seeing the first): teams out in the same round, by their placement game against worst record
first. Where the two differ, worst record picked first in 133 of 272 pairs, a coin flip. Worst record stays.

**What it can't say.** Leagues of the same managers aren't a random draw of all leagues. A league that does it another
way can set its order on Sleeper, which the page uses as soon as it's there.
