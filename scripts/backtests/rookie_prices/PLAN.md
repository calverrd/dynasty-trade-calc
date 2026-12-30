# J81. Buying and selling rookies off the Rookies 2.0 odds, and the 30-day riser chip (filed Dec 29 2026 with its code, mended Dec 30 after Fable's check, before any real later price was read)

Owner, Dec 29, on Scout & Waivers: "Check the buy and sell and that they are actually good recommendations ... You could pull upgrades and downgrades from the weekly report, players from the rookie 2.0 page that we should be buying and selling, and anywhere else in the website that gives actionable advice like that."

**What is known.** Scout shows the live odds as "information, not a call": the market prices them about right (2020-25). The same December checks lean the other way for one group: rookies in their first season whose odds beat their price gained (rank match +0.225, 21 of 28 snapshots), where second-year men didn't. All of it was the old model. Nobody has asked it of the 2.0 odds. J73 asked the summer version, for points in seasons two and three: the 2.0 odds add nothing to a price once age and last season are read. So I expect little at the season's end and am least sure in the middle of a season.

The 30-day riser chip (Rebuild's waiver list, NUMBERS N148) has no source. The Dec 10 lab saw men worth 1,000 or more keep rising (+4% over six weeks, 271 cases, strong in 2020-23, flat since). Free men in deep leagues were never looked at.

## Part 1. Rookies
- **Who:** drafted rookies of classes 2019-2023 (dynasty prices start in 2019; the classes of 2024 on are shut until January), priced among the first 250 that day. After his team's 4th, 6th, 8th, 10th, 12th and 14th game and at the season's end. Tight ends only at the end and quarterbacks from their 12th game: before that the tab stands at draft-day odds, and his price has moved on.
- **His odds:** the tab's, at its main mark (14; tight ends 12, quarterbacks 20), each class by fits that never saw it (`rookies_v2/<pos>_ahead.csv`).
- **His price:** DynastyProcess's 2QB value: every year's value is one line of its expert ranks. From the first file saved from the Tuesday after that game, up to 13 days on.
- **What his price says:** the odds that went with a price like his in the other four classes, at that position and that point of the season.
- **BUY:** odds 10 points or more above what his price says. **SELL:** 10 or more below. 10 is picked from the counts alone (N280): 149 moments of 55 rookies and 107 of 40. 5, 15 and 20 are printed, no verdict.
- **Right or wrong:** the change in his price over 12 months, against the middle one of the eight men most like him that day (position, within 30 places and 3 years, not flagged). Off the list counts as lost, off it together with half of them as level. Six weeks and six months are printed, and six months may not disagree.

**Look 1, BUY, passes if all six hold:** (1) the share that beat similar men has a low end above 50% (one-sided, 5% shared by three looks; whole players drawn again, 10,000 times); (2) above half in 4 of 5 classes; (3) above the share for rookies who weren't flagged; (4) six months not under half; (5) backs and receivers each not under half; (6) **bought six weeks later**, at that day's price and against the men like him then, to the same day a year after the flag: not under half. **Look 2, SELL:** the same, turned round.

Point 6 is Fable's. The price is experts' ranks, and an expert who reads the same games a few weeks late would make a BUY look like foresight when nobody in the owner's leagues could still buy at that price. Six weeks on, a slow price has caught up. If nothing is left after that, the odds only saw the news first, and the page can't promise more.

## Part 2. The chip (look 3)
Free men (past the deep leagues' QB 53, RB 92, WR 118, TE 50) after Weeks 4, 8, 12 and 16 of 2019-2024 who are up 15% or more on KeepTradeCut's scale in 30 days and at 300 or more there, against similar men who aren't, 12 months on. Nobody drafted in 2024 or later is read on either side. **Passes if:** low end above half (the same bar); above half in three quarters of the seasons; six months not under half. 376 moments, 247 players; 2020 gives none, because its saved lists were short (274 names in October).

**What it can and can't find.** In the trial the low end sits about 9 points of % under the BUY share, 11 off the SELL share and 6 under the chip's. Fable planted edges of known size, 20 runs each, before point 6 was added (so these are a little kind):

| How often they are really right | BUY passes | SELL passes | Chip passes |
|---|---|---|---|
| no edge | 0 of 20 | 0 of 20 | 0 of 20 |
| BUY 58%, SELL 57%, riser 52% | 6 | 2 | 1 |
| BUY 61%, SELL 65%, riser 55% | 11 | 10 | 5 |
| BUY 68%, SELL 72%, riser 57% | 19 | 16 | 13 |

So only a big edge is found for sure. A fail beside a share of 55 to 62% means "too few to tell", not "wrong", and will be written that way.

## What follows (nothing on the live site changes before Week 18; a buy or sell tag is a recommendation)
- **BUY or SELL passes:** a Rookies 2.0 card on Scout with that side goes on the January list, with its record. It is graded first on the class of 2024, once January opens it, and shown as "tested on five classes" until then.
- **Fails:** no card. Scout links to the tab, and the odds stay information.
- **The chip passes:** it stays, with its record in the tooltip. **Fails:** it goes on the January list to come off, and until then the tooltip says it was tested, on expert ranks put on KeepTradeCut's scale and not on its own past prices, and what came out (a wording fix).

## Where I'd look hardest for my own error
1. **Five classes are really three.** 2019 has no season's-end moment, and 49 of its 81 moments are priced 12 or 13 days late; 2020 has only games 4, 6 and 8. 55 rookies are 55 rookies, however many moments. Most sells are the class of 2022 (71 of 107) and most buys are 2023 and 2021. One strange class can decide a side, and drawing players again doesn't see that; point 2 is there for it, and the printout gives the range with whole classes drawn again and the share without the biggest class.
2. **The 2.0 models were chosen on classes 2011-2022**, four of these five. A hit is not a price, but hits move prices. So a pass is flattered and a fail is safe. The class of 2024 is the clean test.
3. **An earlier class's odds come from fits that learned on later ones.**
4. **The price is expert ranks turned into values**, not trades. Point 6 is the guard.
5. **Prices of similar men are few** at the top: 21 buys and 11 sells have fewer than four and aren't graded.
6. **2019 was saved without values**; every year's are read off the ranks by the one line the later files follow to within rounding.
7. **Two files on one day** (14 of 352 days): the one whose commit id sorts last counts, which needn't be the later one.
8. **Nobody drafted in 2024 or later** is read, as a rookie or beside one, in any look.

## Seen before filing
Counts, and 60 runs with the later prices dealt among the 12 men around each at his position (one deal a file for every horizon): BUY 51%, SELL 49%, RISER 51% on average, 1 pass in 180 looks. The deals lean a little (a man keeps his own later price 1 time in 12, and flagged men aren't in the middle of their twelve), by about a point, both ways round. `check.py`: 54 of 54: each of the pass points failed by itself, any word but the four stops the run, the real run waits for the commit. An early version took minutes and gave the same numbers. No real later price was read or printed.

**Fable's check of the first version (Dec 29): fix first.** A mistyped word would have made the real run without a stamp; a slow expert would have looked like an edge (point 6); 22 of 42 planted faults got past the self-test. Mended above.

## To run it
`git clone --filter=blob:none --no-checkout https://github.com/dynastyprocess/data`, save every version of `files/values-players.csv` as `<commit date>_<first 8 of the commit>.csv` in one folder, then `python3 -W ignore lab.py REPO FOLDER --real` (once, from committed code; it won't run again over its own answer).
