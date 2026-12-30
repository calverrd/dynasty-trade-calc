# J74. Do the trades the Finder shows really help the team? (filed Dec 29 2026 with its code, before any real result was scored)

Owner, Dec 29: "I want to make sure that the trade that they are recommending are good trade and that if you're a rebuilder, it truly helps your team in the long run." "You'll likely need some kind of stud player bonus so that several low level guys don't equal a stud. And you'll need some kind of points adjustment when giving or receiving more players." "My 24 team league the picks and stud players are very different than a 12 team league."

**Why.** J73 graded single trades by adding up men. A team isn't a sum of men: only its lineup scores. The Finder's points (N96) and the card's weights (N86) are judgment, and no list the page has ever shown was graded on what the team then scored.

## The question
1. **The Finder.** In whole leagues of past summers, does a new list of trades, chosen by what the lineup is expected to gain, really lift the team by more than today's list does: this season for a contender, seasons two and three for a rebuilder? And does a rebuilder still own something afterwards?
2. **The card.** Does "Would you take it?" order a team's trades by what they really did? Does each of its parts?

## The leagues (`leagues.py`, no result read)
108 made-up leagues: J73's four types (A 12 teams superflex, B 24 teams, C and D 12 teams one QB) x the summers 2015-2023 x 3 drafts. Each is drafted at that summer's real dynasty prices with some noise and with teams that like youth or age, so some come out young and weak now and others old and strong. 24 men a team (13 with 24 teams, where the price list ends; one or two fewer in 2020-2023, whose lists are shorter). KeepTradeCut's and FantasyCalc's values each fall off along their own curve, because the page grades a trade on both and mixes them. Names and ids are made up, so nothing the site knows today can reach a trade of 2015. No draft class after 2023 is in them.
**Today's Finder** (`finder.mjs`): the page itself, opened on each league. "All my players, every team" for two teams the page calls Rebuild (goal Rebuild) and two it calls Contender (goal Win now): 432 teams. Kept: the list it shows (12 trades), every trade inside its value window (thousands a team, also those its need gate drops), and what the card says of 200 of them, part by part. Rookie picks are left out: what they turn into is J75's.

## What a trade did (`team.py`, `lineup.c`)
The team's points in weekly lineups with the league's own spots and scoring, its best man on form in every spot, an empty spot filled at replacement level; with the trade and without it. The roster goes back to its size: one man too many, the cheapest is cut; one too few, the dearest free man comes in (the owner's "points adjustment when giving or receiving more players"). In % of what the team scored without the trade. This season, and seasons two and three together (the owner's 2-3 years). The partner is graded the same way, in his own horizon.

## The new list (`whole.py`)
From the same trades in the same value window, so the price is the page's own idea of fair:
- **What a man is worth.** This season: the page's own market value for the season (J73: ours doesn't beat it). Seasons two and three: J73's form (price by position, age, last season, this season's price; the league's own scoring), fitted without any summer within two years of the one being scored, because those share a season with it (Fable's point on J76; J73 fitted on every summer but one, and its lead fell from +17.6 to +9.9 this way). Beside it, a list by **the price at his position alone** (J73's F1, same fits, same knobs), scored in the same run. J73's walks chose exactly this form in seven of nine summers and near it in the other two.
- **The trade's worth to me:** what my best lineup gains by it, bench men at a share (`BENCH` 0, .1, .2, .3). **The bonus for stars** (`STAR` 1, 1.15, 1.3): each man's worth to that power. 1 is no bonus: a lineup already favours stars, because the men behind them don't start.
- **The partner** must gain at least `LEAVE` (0, 1, 2 or 3% of his lineup) by the same reading in his own horizon (a contender this season, a rebuilder later, a team in between half and half). Why more than 0: the trade that looks best for me is often one we misread for him, so 0 on paper can be a loss.
- **The list:** best first, with the page's own limits (two trades a partner, a man at most twice with one partner, twelve in all).
- **The three knobs** are chosen for each summer on the summers that share no season with it (four to six of them), with fits that also leave out the summer the knobs are for: the best for me among those that left the partner no worse off than point 6 asks; if none did, the kindest to him. No summer scores a knob it helped to choose.

## The rule for the lists (rebuilders and contenders, each on its own)
The measure is my team's real gain in its own horizon, averaged over a list, over the teams and drafts of a league type and over **the three 12-team types** (A, C, D). The unit is the summer (9). **Against as many trades from the top of today's list as the new one holds,** so a short list can't win by being picky. The new list replaces today's if:
1. the one-sided 95% low end of the difference is above 0; 2. better in 7 of 9 summers; 3. 2021-2023 not under 0; 4. **not under 0 in any of the four league types,** the 24-team one too;
5. the new list's own gain is above 0 at the low end: **better than not trading**; 6. the partner's real gain isn't under 0, or not under what today's list does to him;
7. with only trades where the market does NOT have me ahead, still better on average and in 6 of 9, so that winning on price can't pass; 8. rebuilders also: the low end above 0 on 2015, 2017, 2019, 2021 and 2023, which share no season; 9. rebuilders also: **still worth it.** Two summers later (trades of 2015-2021), graded again by the page's own formula at that day's prices, what I got isn't behind what I sent, on average; 10. rebuilders also: not under the list by price alone, on average, or age, last season and this season's price have no place in it.
**24 teams** get their own line and no pass of their own: 13 men a team, most of them priced by estimate, is not a league like the owner's. In every shuffled run they carried most of the lead, so they may stop a pass and can't make one. The partner (point 6) is read on the 12-team types too: a pass speaks for 12-team leagues, and what a new list does in a 24-team one needs the owner's own say.
Two looks, no correction. A pass also lifts J73's limit: its long-run read may then speak for trades of unequal numbers.

## The rule for the card (each horizon on its own)
Over the 200 trades of a team, the rank correlation between what the card's total says and the real gain in the side's own horizon, both sides of each trade (a partner in between is left out). The lineup reading above (no bench, no bonus for stars) takes the total's place for that horizon if its correlation is higher: on the 12-team types the low end above 0, 7 of 9 summers and 2021-2023 not under 0; not under 0 in any of the four types; and for rebuilders not under the reading by price alone. My side of the cards is ordered against my other cards, the partners' sides against each other (they are different teams). Two looks.
**Its parts** (value, this season, the 2-year read, fit, roster, depth, age, whichever a league type scores): all at once in one straight-line fit a summer and league type, each about its own average. A part goes the right way if its 98% range is above 0 and 8 of 9 summers are; the wrong way if the range is below 0 and at most 1 of 9 is above. About 14 looks, hence the wider range. This changes no weight: it says which parts have a test behind them, and what January should reweigh under its own plan.

**Reported, no rule:** any trades from the window (the floor: what a list picked blind does); each league type; every pair of knobs on all nine; the other horizon; trades by men got less men sent, expected against real (does the reading overrate the side with more men, or the star?).

## What follows
- **A list passes:** the Finder ranks by it for that goal, with the owner's say and `push`, not before January 10. **It fails:** today's list stays, and the page says how it did.
- **The picks** (J75) and **the real trades of 2020-2023** (J76) have their own plans.

## Trial runs before filing
Only with shuffled results (`--shuffle`: what men scored is dealt again among men of one position and nearly one price). Four whole runs and one that stopped, no real one:
1. It stopped on a team that held one man twice. `leagues.py` was mended (21 leagues drawn again) and now checks for it.
2. Whole, but FantasyCalc's made-up values sat on KeepTradeCut's curve and the long-run fit used the neighbouring summers. Contenders failed; rebuilders +1.36, failing only on the partner. Both were mended, all 108 leagues were drawn and put through the page again, and `LEAVE` was added.
3. Whole (b26a935a). Contenders -0.49, fails. Rebuilders +1.08 [+0.63, +1.53], 8 of 9, failing only on point 6 (the partner -0.49). **Fable read it: FIX FIRST.** Its points and what was done:
   - *The partner's reading has the wrong sign, so point 6 can't pass.* The cause was the shuffle, not the reading: it dealt this season's results by the dynasty price, which wipes out what this season's price says, and a contending partner is read on just that. Results are now dealt twice, this season's by this season's price and later ones by the dynasty price (`dealt`). The partner then comes out at +0.22 for rebuilders' lists and -0.02 for contenders', near what the reading asks, so the reading and the grid of `LEAVE` stay as they were.
   - *"Only what's above the shuffled figure belongs to age and the rest" is wrong,* because the shuffle also wipes out the age read today's list ranks on. True, and taken out. In its place: the list by price alone, scored in the same real run, and point 10 (for the card too).
   - *The 24-team type carried two thirds of the lead.* It can now stop a pass and not make one, and every type has to hold (point 4).
   - *A summer's knobs were chosen on neighbours that share seasons with it.* Now on the others only.
   - *Nothing checked the grading itself.* `grade` is apart from the loading now, with a made-up league worked out by hand, and every rule point has a check that it fails alone. Fable then read the mends (RUN IT), agreed on the partner's sign, and put in 17 faults of its own: 11 were caught, and the six that weren't have checks now.
4. Whole, on the code as filed now. **Contenders:** +0.17 [-0.10, +0.43], 7 of 9 summers; fails on 1 and 4 (24 teams -0.50, league C -0.16). **Rebuilders:** +0.55 [+0.29, +0.80], 7 of 9; fails on point 10 alone (0.19 under the list by price alone, as it must when age and the rest are noise). The knobs add nothing over none (+0.06, +0.01). **The card:** contenders, our reading orders +0.07 better [+0.04, +0.10], passes; rebuilders +0.09 better than the total and 0.01 worse than price alone, fails.

**What a shuffled run leaves in** is what a price at a position led to, and read through a lineup that already beats today's list for a rebuilder. So a real pass has to come with point 10 to mean more than "price by position". For this season the shuffle leaves in most of what the page's own market value says, so the contenders' figures above are close to a real answer already, and their real run is no surprise test.
Seen in the same runs, no rule: trades that send two men more than they bring in did best for a rebuilder (+36.5 league points over seasons two and three), trades that bring in two more did worst (-22.2), after the page's own bonus for the best man.

## Where I'd look hardest for my own error
1. **Made-up leagues.** Real teams are built by people, not by a noisy draft. The spread of young and old teams comes from a number I chose (`TASTE`). Real trades are J76.
2. **The roster stands still.** After the trade both rosters are kept as they are for three seasons, spots filled at replacement level. Real owners draft, claim and trade again, so a rebuilder's real gain is smaller and noisier than this one.
3. **Selling a team's own men high.** The new list reads the same prices the leagues were drafted at. If a price of 2015-2023 is off by our own making (a man past the first 136-190 is priced by estimate), the lineup reading can profit from our mistake. J73's rule 6 looked at that for single trades and it held; here only the league types differ.
4. **The best man on form in every spot** is a little kinder than real life: nobody sits the wrong man. It is the same with and without the trade.
5. **Nobody has to say yes.** The partner "doesn't lose" by our reading, not by his. What people accept is in J76.
6. **Overlap.** Seasons two and three overlap from one summer to the next; point 8 is the check.
7. **The form was chosen on the same nine summers** in J73 (each man's number comes from fits without the summer and its neighbours). Seven of nine walks chose it unseen; two would have used a near one.

## Result (Dec 29 2026, run once on commit 45beeeaa after Fable's RUN IT; `out/whole.txt`)
Summers 2015-2023 (9), results through 2025, 108 made-up leagues, players only. Average gain of a trade in % of what the team scored without it, 90% ranges over summers, the three 12-team types.

| | My team | Summers up | Partner | At the market two summers later |
| --- | --- | --- | --- | --- |
| **Rebuilders, seasons two and three:** any trade in the value window | +0.13 [-0.03, +0.30] | 7 of 9 | -0.07 | -4.5% |
| today's Finder | **+0.54 [+0.39, +0.69]** | 9 of 9 | +0.25 | **+18.0%, 7 of 7** |
| the new list | +0.57 [+0.24, +0.90] | 8 of 9 | +0.35 | +6.5%, 5 of 7 |
| a list by price alone | +0.48 [-0.04, +1.00] | 7 of 9 | +0.33 | -5.5% |
| **Contenders, this season:** any trade in the value window | -0.33 [-0.47, -0.18] | 1 of 9 | +0.12 | +3.6% |
| today's Finder | **+0.84 [+0.58, +1.11]** | 8 of 9 | -0.20 | -1.4% |
| the new list | +1.09 [+0.67, +1.51] | 9 of 9 | -0.23 | -3.1% |

1. **The lists: both FAIL, so today's Finder stays.** New over as many from the top of today's: rebuilders +0.04 [-0.32, +0.40], 3 of 9; contenders +0.24 [-0.21, +0.69], 5 of 9. In the shuffled run the new list led by +0.55 for rebuilders because today's age read had been wiped out; with real results that read earns its place.
2. **So today's Finder now has a test behind it.** For a rebuilder its trades lifted the team in seasons two and three in every summer, and two summers on the average trade stood 18% his way at the market (% of the bigger side; +14% on 2015-2017, the summers outside the age curves' years). For a contender they lifted this season in 8 of 9. The size is small: about half a per cent to one per cent of a team's points a trade. What it doesn't show (checker): it is level with a list by price alone (+0.48) and with the new list (+0.04 apart, 3 of 9), so it isn't shown to be the best list; the partner is taken to say yes, and rosters stand still for three seasons; and the floor of any trade isn't neutral (-0.33 for contenders, +0.13 for rebuilders), because the page picks those teams by how their men score now.
3. **The bonus for stars and the bench share add nothing** (the three knobs together: +0.07 for rebuilders, -0.13 for contenders): once trades are read through a lineup, a star is already worth more than several lesser men.
4. **Several lesser men for a star:** after the page's own bonus, trades that sent two men more than they brought in gave +39.9 league points over seasons two and three (+7.7 this season); trades that brought in two more cost 13.4 (18.9 this season). No rule; it says the page's bonus at 1.0 is, if anything, too small. Checker: about two thirds of the gain is the made-up leagues' free agents (one side of the cards, 12 teams: sent two more, +42.4 as run and +11.9 with no free men for rebuilders, +17.3 and +5.5 for contenders). The sign holds, the size doesn't. Real owners pay at least that much too (J76, adj_year).
5. **The card, contenders: PASSES.** Our reading of the lineup orders a team's trades better than the card's total: 0.29 against 0.24, +0.05 [+0.03, +0.07], 7 of 9, every league type. That reading is the page's own "This season" number (the lineup in this season's market values). It speaks for this season's points only, not for what the team is worth after. **Rebuilders: FAILS** by a hair on point 1 (0.18 against 0.13, +0.05 [-0.00, +0.09]); price alone 0.15.
6. **Parts of the card with a test behind them:** this season's lineup and fit for contenders; this season's lineup, the 2-year line and age for rebuilders. No sign either way: value (all these trades are near even by design), roster, depth; the 2-year line and age for contenders; fit for rebuilders (+0.002, 4 of 9). Never scored here: source agreement, pick timing.
7. **24 teams** (made-up teams of 13): today's Finder +2.29 for contenders and +0.87 for rebuilders, new +1.66 and +2.07 (7 of 9 summers better [-0.28, +2.67], the partner worse off). No pass by rule.

