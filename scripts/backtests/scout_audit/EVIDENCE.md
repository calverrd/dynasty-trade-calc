# Scout & Waivers, feature by feature: what is tested, and what the tests say (Dec 30 2026)

Owner, Dec 29: "Go through each feature of it and make sure it's accurate and backtested. Check the buy and sell and that they are actually good recommendations. I'm not sure what all you think should be included there. You could pull upgrades and downgrades from the weekly report, players from the rookie 2.0 page that we should be buying and selling, and anywhere else in the website that gives actionable advice like that."

Nothing here changes the live site. A change to a recommendation waits until after Week 18 (Jan 10 2027). "Similar men" are players of the same position, age and price. Each figure is copied from the lab or note named beside it.

## Buy and sell

| Card | What was tested | Result | Verdict |
|---|---|---|---|
| **Buy: role risers** (Weekly Report) | Trade value against similar men, six weeks on (scout_trade_values; the report's own record) | 69% of them gained more. 75% of the cheap ones, 57% of those worth 4,100+ (marked "mostly priced") | **Good call.** Keep |
| ... WATCH and WAIT A GAME on the same card | Trade value again (report_cuts, and the report's record) | "His newest game fell off" works as a warning: 56% gained on similar men against 73%. "Expected under 8 points" doesn't: those small roles gained as often (77%) | Keep WAIT. WATCH for a small role isn't backed by its test |
| **Sell-lean: running cold** | Trade value, six weeks on | 39% kept up with similar men; the points barely bounce | **Good call.** Keep |
| **Hold: running hot** | The same | Points dip, but 70% gained on similar men | **Good call.** Keep as a hold, not a sell |
| **Sell: age** | Share who score 12+ again (2015-2024); J79 for rebuilders | Rebuilders: 48% fewer points than their price usually brings in seasons two and three, 8 of 9 summers. The table's own odds have run too low in 2026 | **Good call for a rebuilder.** Odds refit after Week 18 |
| ... WR and TE of 28 or older (Trade Chart) | J79 | No difference shown (0%, range too wide to tell) | Not shown. Owner's decision in January |
| **Young players: live odds** | Old model: the market prices them about right. J81 asked again with the Rookies 2.0 odds (classes 2019-2023) | **Buys work:** 72% of 128 beat similar men a year on, 5 of 5 classes, still 62% when bought six weeks later. **Early buys did it:** 83% of 81 after Games 4 to 10, 53% of 47 later on (a split seen afterwards). Sells don't clear the bar (39% of 96 kept up, 3 of 5 classes) | Today's card is right as worded. **A Rookies 2.0 buy card for backs and receivers, Games 4 to 10, from the season of 2027** if the class of 2024 doesn't say no in January (PLAN_2.md). Nothing to show this winter; sells get a link and no call |
| Trade Chart's contender BUY and SELL | J79 | +53% and -33% points against price, 9 of 9 summers | **Good calls** this season. The BUYs cost value later |
| Trade Chart's rebuilder BUY (young) | J79 | Points not shown; the men gained 21% in price | A bet on price. Its tooltip should say so |
| Trade Chart's "price ahead of production" SELL | J79 | -38%, 7 of 9 | **Good call** |

## Waivers

| Feature | What was tested | Result | Verdict |
|---|---|---|---|
| Order of the list | scout_lists; three orders kept for January | Rank match with the next weeks' points: today's 0.460, the two frozen forms 0.486 and 0.506; the top three's points a game 7.15, 7.51 and 7.74 | **A better order is ready.** One unseen look at 2026 in January, then a decision |
| Strong role chip | J10, 2016-2025 | +1.1 points a game over the next four weeks | Keep. Its cut points were never compared with their neighbours (R62; Fable has said to stop searching for cuts) |
| Box-score fluke chip | The same | They kept 40% of their points; others 76% | Keep. The same about its cuts |
| x1.15 for your lead back's backup | J80, 2016-2025 | The order gets better, barely (8 of 10 seasons) | Keep until the new order |
| Handcuff behind a starter who is **out** | J80 | +2.2 points a game over his usage, 7 of 7 seasons, 51 cases | **The best find on the page.** Say so in January |
| Handcuff because the starter is 26.5 or older | J80 | Not shown | Say "tested, not shown", or drop it. Owner's decision |
| x0.4 for older players in Rebuild | scout_lists | Without it the list was worth less two years later (596 against 626 on KTC's scale) | Keep |
| 30-day riser chip | J81, 2019-2025 | 44% of 286 beat similar men a year on, 37% after six weeks, 1 of 6 seasons above half (2020 gives none) | **Not a reason to add him.** Off in January; until then the chip needs a tooltip that says so (it has none; the wording fix is on `small-fixes`, not live) |
| x1.25 for a position you're weak at | Never | It is about need, not about who scores | Untested. A test needs whole leagues. Low priority |
| "Spot start" note | Its floors come from the Streamers tab | Wide receivers' floor tested there, the rest not | Words only, no order |

## The rest of the page

| Feature | What was tested | Result | Verdict |
|---|---|---|---|
| Injury fill-ins | scout_lists | Ranked by projection the three listed scored 4.41 points against 3.74, 4 of 4 seasons; less sure in deep leagues | Better order built, held for one look at 2026 |
| Usage movers | J70, ten seasons | The new list +1.63 expected points a game the listed way against +1.04, 10 of 10 | Live as the Beta view on the Weekly Report |
| ... a faller whose points have already dropped | J70, look 12 | 37% of 167 kept up with similar men, against 49% of 106 who were still scoring | A lean, not a finding: don't buy that dip |
| Schedule Edge | sched_edge_v2 | Its own record on the page | Keep. A back who is Out is named with his tag beside him; a receiver or tight end who is Out is named without one: a small fix |
| Depth Charts | A fact, not a forecast | Checked against Sleeper's list Dec 29; hurt men are back on it | Accurate. A team keeps five backs, so a sixth never shows |

## What I'd put on the page after Week 18
Everything below is one list per question, each line with its record beside it, and the same player never told two things without saying why.

1. **Buy now:** role risers (cheap first), and the back whose starter is out.
2. **Sell now:** running cold; for rebuilders the age and price-ahead sells.
3. **Rookies to buy:** backs and receivers whose Rookies 2.0 odds run 10+ points ahead of their price (J81), in Games 4 to 10, from the season of 2027, once the class of 2024 has graded it. Sells: a link to Rookies 2.0 and no call.
4. **Up and down this week:** the Weekly Report's Usage 2.0 list, once January has graded it on 2026.
5. **Waivers:** the better order, if it wins its one unseen look.
6. **Taken off or reworded:** the starter's age as a reason for a handcuff; the riser chip (J81 failed it).

**Left out on purpose:** touchdown luck by itself (already inside running hot and cold); efficiency like yards a target (every source found, and our own fits, say it doesn't carry over); vacated targets without a role change behind them.

## Where I'd look hardest for my own error
- "Similar men" in the trade-value tests are matched on experts' ranks, not on trades.
- Most of these records were made on seasons the rules were also written on. January's grading of 2026 is the first clean look at most of them.
- 51 cases is few for the handcuff line, however good it looks.
