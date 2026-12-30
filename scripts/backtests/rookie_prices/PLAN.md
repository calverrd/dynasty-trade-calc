# J81. Buying and selling rookies off the Rookies 2.0 odds, and the 30-day riser chip (filed Dec 29 2026 with its code, before any real later price was read)

Owner, Dec 29, on Scout & Waivers: "Check the buy and sell and that they are actually good recommendations ... You could pull upgrades and downgrades from the weekly report, players from the rookie 2.0 page that we should be buying and selling, and anywhere else in the website that gives actionable advice like that."

**What is known.** Scout shows the live odds as "information, not a call": the market prices them about right (2020-25). The same December checks lean the other way for one group: rookies in their first season whose odds beat their price gained (rank match +0.225, 21 of 28 snapshots), where second-year men didn't. All of it was the old model. Nobody has asked it of the 2.0 odds. J73 asked the summer version, for points in seasons two and three: the 2.0 odds add nothing to a price once age and last season are read. So I expect little at the season's end and am least sure in the middle of a season.

The 30-day riser chip (Rebuild's waiver list, NUMBERS N148) has no source. The Dec 10 lab saw men worth 1,000 or more keep rising (+4% over six weeks, 271 cases, strong in 2020-23, flat since). Free men in deep leagues were never looked at.

## Part 1. Rookies
- **Who:** drafted rookies of classes 2019-2023 (dynasty prices start in 2019; the classes of 2024 on are shut until January), priced among the first 250 that day. After his team's 4th, 6th, 8th, 10th, 12th and 14th game and at the season's end. Tight ends only at the end and quarterbacks from their 12th game: before that the tab stands at draft-day odds, and his price has moved on.
- **His odds:** the tab's, at its main mark (14; tight ends 12, quarterbacks 20), each class by fits that never saw it (`rookies_v2/<pos>_ahead.csv`).
- **His price:** DynastyProcess's 2QB value (from expert ranks) in the first file saved from the Tuesday after that game, up to 13 days on.
- **What his price says:** the odds that went with a price like his in the other four classes, at that position and that point of the season.
- **BUY:** odds 10 points or more above what his price says. **SELL:** 10 or more below. 10 is picked from the counts alone (N280): 149 moments of 55 rookies and 107 of 40. 5, 15 and 20 are printed, no verdict.
- **Right or wrong:** the change in his price over 12 months, against the middle one of the eight men most like him that day (position, within 30 places and 3 years, not flagged). Off the list counts as lost, off it together with half of them as level. Six weeks and six months are printed, and six months may not disagree.

**Look 1, BUY, passes if all five hold:** (1) the share that beat similar men has a low end above 50% (one-sided, 5% shared by three looks; whole players drawn again, 10,000 times); (2) above half in 4 of 5 classes; (3) above the share for rookies who weren't flagged; (4) six months not under half; (5) backs and receivers each not under half. **Look 2, SELL:** the same, turned round.

## Part 2. The chip (look 3)
Free men (past the deep leagues' QB 53, RB 92, WR 118, TE 50) after Weeks 4, 8, 12 and 16 of 2019-2024 who are up 15% or more on KeepTradeCut's scale in 30 days and at 300 or more there, against similar men who aren't, 12 months on. Nobody drafted in 2024 or later is read on either side. **Passes if:** low end above half (the same bar); above half in three quarters of the seasons; six months not under half. 376 moments, 247 players; 2020 gives none, because its saved lists were short (274 names in October).

**What it can and can't find.** From the 40 shuffled runs, the low end sits about 9 points of % under the BUY share, 11 off the SELL share and 6 under the chip's. So a BUY has to be right about 60% of the time, a SELL wrong for the buyer about 62%, a riser 56%, before a pass is possible; a real edge smaller than that will read "fail", which then means "too few to tell".

## What follows (nothing on the live site changes before Week 18; a buy or sell tag is a recommendation)
- **BUY or SELL passes:** a Rookies 2.0 card on Scout with that side goes on the January list, with its record. It is graded first on the class of 2024, once January opens it, and shown as "tested on five classes" until then.
- **Fails:** no card. Scout links to the tab, and the odds stay information.
- **The chip passes:** it stays, with its record in the tooltip. **Fails:** it goes on the January list to come off, and until then the tooltip says it was tested and what came out (a wording fix).

## Where I'd look hardest for my own error
1. **Five classes.** 55 rookies are 55 rookies, however many moments. Most sells are the class of 2022 (71 of 107) and most buys are 2023 and 2021. One strange class can decide a side; point 2 is there for that.
2. **The 2.0 models were chosen on classes 2011-2022**, four of these five. A hit is not a price, but hits move prices. So a pass is flattered and a fail is safe. The class of 2024 is the clean test.
3. **An earlier class's odds come from fits that learned on later ones.**
4. **The price is expert ranks turned into values**, not trades. An expert who reads the same games late makes a BUY look like foresight. Six weeks is where that would show most.
5. **Prices of similar men are few** at the top: 21 buys and 11 sells have fewer than four and aren't graded.
6. **2019 was saved without values**; they are rebuilt from the ranks by the line the later files follow to within rounding.

## Seen before filing
Counts, and 40 runs with the later prices dealt among the 12 men around each at his position: BUY 51%, SELL 48%, RISER 50% on average, one pass in 120 looks. `check.py`: 28 of 28 (a planted edge is found both ways round, renamed men are one man, an empty file stops the run). An early version took minutes and gave the same numbers. No real later price was read or printed.

## To run it
`git clone --filter=blob:none --no-checkout https://github.com/dynastyprocess/data`, save every version of `files/values-players.csv` as `<commit date>_<first 8 of the commit>.csv` in one folder, then `python3 -W ignore lab.py REPO FOLDER --real` (once; it won't run again over its own answer).
