# Who a trade makes you cut

Dec 24 2026 (Claude Opus 5.6), from the owner's ask to check every number on League, Trade Calc and Trade Chart against
Sleeper.

**What was wrong.** The trade card's roster line had two faults.

1. A player sent from an IR or taxi slot counted as opening an active spot, so the cuts came out one short, or a roster
   spot "opened" that didn't.
2. Players on neither KeepTradeCut's nor FantasyCalc's list, and kickers and defenses past the starting slots, were never
   offered as the cut: a team with three spare quarterbacks nobody values "had to cut" someone with value, and lost
   points for it.

**Right or wrong, counted.** 1,500 random near-even trades a league (gap under 25%), both sides, each cut and each opened
spot worked out again from Sleeper's rosters and slots (12,000 sides, 24,000 checks): 2,633 wrong before, 0 after. The
card's points moved on 1,900 sides, at most 6; its call changed on 541 (4.5%): 148, 82, 51 and 260 of 3,000 in Leagues A
to D. (That harness reads the owner's leagues and stays outside the repo; `tests/site/check_order_cuts.mjs` part B is the
same check on a made-up league.)

**Is the no-value man really the one to go?** `backtest.py`: every waiver or free-agent move in the four leagues since
Week 8 that dropped someone, by a team with a no-value player on its roster at the time.

| | Of 121 drops |
|---|---|
| Dropped the no-value man | 43 (36%) |
| … if it were anyone on the roster | 10% |
| Dropped the lowest-valued man, the page's pick before | 24 (20%) |

    python3 scripts/backtests/roster_cuts/backtest.py

**Read 36% against 20% with care (Gemini, Dec 24).** The first line counts a hit when the man dropped is any of a team's no-value players, two or three of them as a rule; the last line gives the old pick
one try. 36% against 10% is the fair pair, since the 10% is counted the same way. Players only FantasyCalc has were left out of the old pick's list, and the rosters include IR and taxi. The direction holds;
the size of the gap over the old pick doesn't. The card says "likely" for that reason.

**What it can't say.** Value lists are today's, not the week's. A team that swaps kickers or defenses every week counts as
dropping a spare one. No weight changed: a cut still costs 0.6 points per 1% of the bigger side, at most 6.
