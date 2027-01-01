# "To flip it to Take it, ask for about +N more value" (Dec 31 2026)

The trade card's own advice when a trade is a no for you. No outcome is read here: the question is whether the pick it names does what the line says, by the card's own reading. Mended on `take-it`, held for
January (it changes what the page tells you to ask for).

**What was wrong.** N was a sum: how far the score is from +5, at 1 point for 1% of value. The card doesn't add up that way. A gap inside your Fair range counts 0.3 points for 1%, a small piece added to a
side counts for less than its price once the value adjustment is in, and the added pick moves the 2-year read, the picks' timing and the source votes. When both value sources had you losing, a second line
offered the cheapest pick that stopped that, and said nothing about what the card would read then.

**The count, before** (`BASE=1 node tests/site/check_flip_ask.mjs REPO` on the tree before the change): 720 made-up trades within 30% of even, 40 of the 335 or so that are a no for you got the first line and 254 trades the
second (made-up leagues of 12 teams superflex, 12 teams one QB, 24 teams superflex; one or two players a side; prices of Dec 30).

| After a click on the offered pick, the card said | "To flip it to Take it" (40) | "Sources have you losing" (254) |
|---|---|---|
| Take it | 11 | 41 |
| Lean yes | 10 | 46 |
| Coin flip | 8 | 24 |
| Lean no | 9 | 34 |
| Pass | 2 | 109 |

**Now.** Each pick the other team owns is put into the trade and read by the card itself, cheapest first (about 4 thousandths of a second for a dozen picks). The line names the first that makes it a Take it or a Lean yes for
you without making it a Pass for them, and says so; if there is none, the first that is a yes for you at all, and it says their side then reads as a Pass; if none does it, it says so. The new layout's row reads "Lean yes with
+ Ask for 2029 1st" where it read "Closest fix".

**The same trades after it:** 280 offers, all 280 read what the line promised after the click (144 Take it, 136 Lean yes); 151 of them say that their side then passes; 47 trades where no single pick does it, and none does.

**Not claimed.** That the other team says yes, or that the trade works out better for you: the card's own record is what it was (TRADE CALC records, J102, J103). Only picks are tried, not players.

**After an early read** (another model, 690 made-up trades of its own; all 216 offers read as promised). It found two faults, both mended. A pick already in the deal and set to Early or Late there was offered a second time,
because its number differs from the pick on the team's list; the page's own `dropPicks` now decides what is left to give. And "the cheapest pick they own" was untrue in 2 of its 216: a cheaper one did it for you but made
them pass, and was skipped without a word; the line now reads "the cheapest pick they own that makes it a Lean yes for you and not a Pass for them". The check's trades now have one of their picks in the deal one time in
three, on each tier: 334 offers, all as promised, none offered twice (on the page before the mend the new check fails).

## "Balance by adding to Side X" (the same day)
The other place the trade card names a piece. On the same made-up trades (720, half as far apart again: 691 uneven, chips on 612) it offered 1,691 picks:

| | Before | Now |
|---|---|---|
| The trade reads Fair with it | 1,252 of 1,691 | all 1,255 |
| That team has it to give | 936 of 1,691 | all |
| Uneven trades where every piece offered was one the team doesn't have | 162 of 612 | none |

It took any pick that left up to 1.5 times the Fair range, and filled up with picks of other teams. Now, with a team on the short side, it offers only what that team owns: picks first, then men who don't start for it, each
tried in the trade. When nothing it owns gets the deal inside the range it says "Closest", with the gap that piece leaves (60 of 666), or nothing (129, all too far apart for one pick). Without teams it offers picks, as before,
but only ones that make it fair. The rows of the two columns aren't the same trades to the last one: the second count has one of their picks in the deal one time in three.

## "Copy trade note" (the same day)
The note you paste for the other manager says what the trade does for his team. On 1,080 made-up trades, a pick on either side 6 times in 10:

- "adds future draft capital" stood in 625, and in 238 of them he was sending as much in picks or more. It looked only at whether he got one. Now he has to come out ahead in picks.
- "gives you an immediate weekly lineup upgrade" (or the same for the stretch run or next season) stood in 344, 43 of them with a lineup less than 1% better. "Filling a spot I need right now": 58 of 398 the same way. Now 1% is the least (N317).

`tests/site/check_flip_ask.mjs` holds all three (20 checks; in site-checks.yml).
