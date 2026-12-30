# J84: Usage 2.0's lists on 2026 (filed Dec 30 2026 with its code; runs once, after Week 18)

**The question.** Usage 2.0 Beta sits beside the Weekly Report's Movers list. Its two lists won on ten past seasons (README, looks 13 and 7), but the guards were shaped on those seasons and after seeing one 2026 list. 2026 is the first season nobody has
graded. Does the lead hold up there? The owner decides after it whether Usage 2.0 replaces Movers.

**What runs.** The labs' own code, with the last season moved from 2025 to 2026 and nothing else (`jan2026.py`): the same rows, forecasts fit on earlier seasons only (2026's on 2013-2025), the same guards with look 13's mend, 15 risers and 15 fallers a week, five
quarterbacks a side. Recap Weeks 6-13, eight weeks; each man's next three games run to Week 17 at the latest. The measure is the labs' own: expected points a game over his next three games beyond what his season average alone predicts, counted in the direction the list says.
- **Look 1:** backs, receivers and tight ends, Usage 2.0's list less the Movers list. On file: +0.68, better in 10 of 10 seasons (+0.30 to +1.52).
- **Look 2:** quarterbacks, the forecast list less the biggest changes over the last three games. On file: +0.76, 9 of 10 (-0.13 to +1.65). The Movers list has no quarterbacks.

**The words, fixed now** (`verdict`, NUMBERS N283):
- **Holds up:** 2026's lead is at least half the ten seasons' average (+0.34; quarterbacks +0.38), and the lead in points scored isn't below 0.
- **Not clear:** above 0, but less than that, or points scored lower.
- **Doesn't hold up:** 0 or below.

One season can say no more surely than yes. From the ten seasons on file (`--power`; how often each word would come up):
| If the list is really | Holds up | Not clear | Doesn't |
|---|---|---|---|
| as good as before | 78% (QB 77%) | 22% (13%) | 0% (10%) |
| half as good | 45% (56%) | 35% (23%) | 20% (20%) |
| no better than what it would replace | 12% (11%) | 38% (48%) | 50% (40%) |

**What follows.**
- Look 1 holds up: I'd tell the owner to let Usage 2.0 replace Movers. Not clear: it stays a second view through 2027. Doesn't hold up: it stays a second view, its page says 2026 went against it, and it's graded again after 2027.
- Look 2 the same way for the quarterback list alone. It can fail while look 1 holds.
- Replacing Movers moves what reads it (the written column, Scout's risers and fallers, the player card's calls, the N44 tags). Their trade-value records were counted on the old list, so they're counted again on the new one before the swap, not after.

**Looks:** two. Scored in January 2027, so they come out of 2027's eight (REGISTER: a look counts in the year it's scored).

**Seen before filing.** No 2026 row by this file. The practice run on 2025 (a season already graded) gives both lists' 2025 lead (+0.78 and +1.05) and "holds up" for both. One 2026 edition's names were seen in December, without what happened next.

**Seasons:** forecasts learn from 2013 (snap counts start there), lists are scored from 2016 (three seasons to learn from first). Both are J70's own windows; nothing before 2011 is used.

## Where I'd look hardest for my own error
1. **Half the average is my judgement** (N283). A list that's half as good as before still gets "holds up" 45% of the time.
2. If the stats files of 2016-2025 are rebuilt first (JANUARY_PLAN step 4.5), the ten seasons on file move a little. The printout shows what they said and what they say now. Run this before the rebuild.
3. The page's list is made by `scripts/report/build_usage.py` from `usage_model.json`; this grades the lab's list. Fable found them the same with the live candidates on past seasons. On 2026 the page's lists exist only from recap Week 16 on, outside the weeks graded.
4. The next three games of recap Week 13 end in Weeks 16-17, when some teams rest men. The past seasons have the same.

## To run
`cd scripts/backtests/usage_moves; python3 -W ignore check_jan2026.py` (29 checks), then once: `python3 -W ignore jan2026.py REPO --real GAMES.csv`. REPO needs the finished `data/stats/2026.json`. It stops if a 2026 game has no score, if the plan or a lab file isn't committed as it is, or if `out/jan2026.txt` exists.
