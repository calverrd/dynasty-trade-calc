# J75. What rookie picks turned into, for a rebuilder (filed Dec 29 2026 with its code; a record, not a test: see "What was seen before filing")

Owner, Dec 29: "if you're a rebuilder, it truly helps your team in the long run", "Let's treat the long run as 2-3 years", "my 24 team league the picks and stud players are very different than a 12 team league."

**Why.** Five of six real dynasty trades have a pick in them (20,738 of 24,824 collected). J73 and J74 leave picks out. The page prices a pick by the market and its 2-year read takes that price as it is (a pick two drafts out grows into the next draft's). Nobody has checked what picks went on to score, or what they were worth later.

## The question
At the market's price, what does a rebuilder get from picks and what from players: points in seasons two and three, and what the pieces are worth after two years? And may J73's points read speak for picks?

## The rows
- **What a pick turned into.** Real rookie drafts of the classes 2011-2023 (where men really went, one QB and superflex, the first 72 places: `../draft_list_v2/orders.csv` for 2011-2018, `../draft_list/market_orders.csv` for 2019-2023, of which 2019 and 2020 are lists of market values and not drafts). A place's worth is the league points over a replacement (J73's, in each league's own scoring and size) of the man taken there. A pick one draft out gives a trade its man's first two seasons; one two drafts out only his first. That is all a 2-3 year window can hold.
- **Overall place, not round:** with 24 teams the 1.24 is the 24th man. Early, Mid and Late are the thirds of a round, each worth the average of its places.
- **Trades** (`even_picks.mjs`): summers 2015-2022 (8), 6,000 a summer, six shapes with one or two picks on one side, even within 5% by the page's own formula. Prices of men as in J73. Prices of picks two ways: **the page's** (today's KeepTradeCut picks, mapped to the league's size as the page does it) and **real ones** (what one man was traded straight for one pick in mid-June to mid-October 2020-2023, medians; N273), 12 teams only. The page's next first (5,506 in superflex) is dearer than the real one was (4,532).
- **Two summers later** (trades of 2015-2021): both sides graded again by the page's own formula (`pageval.py`, held to the page by `check_pageval.py`) at that day's dynasty prices, the man taken with the pick in the pick's place.
- **No class after 2023** is in the rows. 2024-2026 stay out.

## What was seen before filing
This was planned as a test like J73, and two things in its trial runs were real, not shuffled:
1. **The level of points by place** survives the shuffle on purpose (results are dealt among eight rookies of nearly one place). So it was plain that inside the window players outscore picks at the page's prices (the side with the picks 24% to 53% behind, 0 or 1 summers of 8 ahead). At the lower prices real trades paid it was 24% behind in superflex, and in one-QB leagues it can't be told: -8 [-30, +13] and -5 [-25, +16].
2. **The market two summers later** wasn't shuffled, because prices aren't dealt: the side with the picks was ahead by about 20% (up in 7 of 7 summers in every league type), by 27% to 32% at real pick prices. A first count left out the bonus for the best man and read +35%; that was wrong and is mended.
So no pass or fail can be claimed here, and none is.

## What it decides
**J73's points read does not get to speak for picks.** At the page's prices it mostly takes the side without them, and the side with them was about 20% ahead at the market two years on (7 of 7 summers, real prices); the page's Hold line, which leans to picks, was 21% ahead (7 of 7, real). How far behind the points read itself is there comes out of the real run: the trial's 18% rests on shuffled points. The window is also tilted against picks by construction: one two drafts out gets one season in it. For trades with picks the page keeps its 2-year read and, if J74 passes, shows both lines: what men and places like these have scored in seasons two and three, labelled as history and not as a tested read, and what the pieces should be worth after. The Finder's order for rebuilders uses points only among players.
**The real run** (once) prints the levels without the shuffle: the two sides by league, round and price, and what each place has turned into, by league size, for the page's notes.

## Where I'd look hardest for my own error
1. **The third of the round is known here.** In real life next year's Early first may turn out Late.
2. **A pick's man is held for both seasons,** and counts as a piece from the day of the trade.
3. **Eight summers over ten classes,** and seven for the market: they overlap.
4. **Today's pick prices on old summers.** KeepTradeCut's picks of 2015-2022 aren't on file. The real trades are the check, one-for-one trades only.
5. **"Ahead at the market" isn't points.** It is what people would pay, and a rookie's price holds hope as well as play.

## Result (Dec 29 2026, run once on commit b26a935a; `out/picks.txt`)
Summers 2015-2022 (8), classes 2011-2023 (13), results through 2025. A record, not a pass or a fail.
1. **Points.** In even trades at the page's prices the side with the picks scored less in seasons two and three: superflex -38% [-48, -28], 24 teams -22% [-31, -13], one QB -56% and -54%. Above 0 in 0, 1, 0 and 0 of 8 summers.
2. **At what real trades paid** (12 teams) the gap is smaller: superflex -23% [-35, -11], 2 of 8 summers; one QB -7% [-26, +12] and -3% [-22, +15], 3 of 8: too close to call. One man straight for next year's first even came out ahead for the pick (+54 to +61 points); for a first two drafts out it didn't in superflex (-38).
3. **The market two summers later** says the opposite: the side with the picks was 19% to 22% ahead at the page's prices, 27% to 32% ahead at real ones, 7 of 7 summers in every league type.
4. **J73's points read on these trades:** the side it picked scored 50% more, the one today's Hold line picked 22% less. But two summers later its side was 10% behind at the market (0 of 7) and the Hold line's 21% ahead (7 of 7). (The trial's 18% behind was the shuffled figure.)

**So the two lines answer different questions, and with picks they disagree.** Picks bought a rebuilder value, not points, inside a 2-3 year window. The decision above stands: for trades with picks the page keeps its 2-year line, and the points line stands beside it as history.
**24 teams.** A place is worth more there: the 1.24 has turned into 38 points over a replacement in two seasons, against 22 for the 24th man in a 12-team league (B and A in out/picks.txt: B starts one QB in a 24-team league and is priced like superflex, A is superflex; places by overall order); the first three places 183 against 140. In superflex with 12 teams the 1.12 has turned into 50, in one QB 23 to 25.
