# Do leagues lean toward KTC or FantasyCalc? No (Dec 24 2026; PLAN.md, source_fit.mjs, source_fit_out.txt)
300 public 12-team superflex dynasty leagues, their two-team trades of Aug 26 to Dec 23 2026 at Dec 24's prices on both sources, as League → Trade History grades them: 2,411 trades, 2,181 graded. Plan and code were committed before the one run (3b04b85).

**The question:** the box "Which source fits your league best" can only say something true if a league's trades go one way more than anyone's.

| How much alike two trades of one league are in which source has them closer to even | |
|---|---|
| found, on 9,950 pairs | −0.018 |
| 95% of shuffles are under | 0.015 |
| asked for | above the shuffles and at least 0.05 |

**The rule: they don't lean.** So January's version names no source. It keeps the numbers and says not to choose by them (NOTES J59).

**The yardstick was wrong too.** J59's first version compared the count with a coin flip. KTC is the closer one in 40.6% of these real trades, not half: 47.3% of one-for-ones and 32.9% of one-for-twos in tight-end-premium leagues. Of 205 leagues with 4 or more trades, the coin flip named a source for 4, where chance alone
gives 8.5; against the average it's 6, and chance gives 5.9. In made-up leagues of random swaps on the page's own code the coin flip named one for 10.9% at 12 trades, 17.5% at 20 and 26.7% at 40 (superflex), where the page would have said fewer than 5%.

**Where I'd look hardest for my own error**
- **Today's prices on trades up to four months old,** as the box has it. A lean at the day's own prices could be hidden, but the box couldn't show it either.
- **About 7 trades a league.** The self-test finds leagues that differ by 16 points nearly always and by 11 about half the time (that's the filed line). A smaller lean could be there, and a name for it would be wrong too often to print.
- **12-team superflex only.** 1QB and 24-team leagues weren't tested, and the box is there too.
- 219 trades had something one source doesn't price, and 2,568 pairs share a player or pick: both left out, as filed.
