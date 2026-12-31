# J81. Buying and selling rookies off the Rookies 2.0 odds, and the 30-day riser chip (filed Dec 29 2026 with its code, mended Dec 30 after each of Fable's two checks, before any real later price was read)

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

**Look 1, BUY, passes if all six hold:** (1) the share that beat similar men has a low end above 50% (one-sided, 5% shared by three looks; whole players drawn again, 10,000 times); (2) above half in 4 of 5 classes; (3) above the share for rookies who weren't flagged; (4) six months not under half; (5) backs and receivers each not under half; (6) **bought six weeks later**, at that day's price and against the men like him then, to the same day a year after the flag: it keeps at least half of its lead over an even split. (Right 64% of the time at the flag, it has to be right 57% then.) **Look 2, SELL:** the same, turned round.

Point 6 is Fable's. The price is experts' ranks, and an expert who reads the same games a few weeks late would make a BUY look like foresight when nobody in the owner's leagues could still buy at that price. Six weeks on, a slow price has caught up. If nothing is left after that, the odds only saw the news first, and the page can't promise more. **"Keeps half its lead", not "not under half"** (Fable, Dec 30): a price that has caught up comes out level, so a bar at level is a coin flip. In Fable's planted runs the first bar let 42 of 59 slow experts through, this one 2 of 59, and it kept 58 of 59 real edges that arrive evenly over the year. The price: a real edge that arrives half inside six weeks is kept 39 times in 59.

## Part 2. The chip (look 3)
Free men (past the deep leagues' QB 53, RB 92, WR 118, TE 50) after Weeks 4, 8, 12 and 16 of 2019-2025 (the last season with prices a year on) who are up 15% or more on KeepTradeCut's scale in 30 days and at 300 or more there, against similar men who aren't, 12 months on. Nobody drafted in 2024 or later is read on either side. **Passes if:** low end above half (the same bar); above half in three quarters of the seasons; six months not under half. 423 moments, 271 players, six seasons, so five of six have to be above half; 2020 gives none, because its saved lists were short (274 names in October). About seven in ten can be graded: the rest have fewer than four similar men.

**What it can and can't find** (`trial.py`, Dec 30, after Fable's trials: 40 deals of the later prices for each line, a lead of known size planted on them; all of a look's points count). The low end sits about 9 points of % under the BUY share, 11 off the SELL share and 6 under the chip's.

| Planted lead over a year | BUY: really right, passes when it arrives evenly / half in six weeks / all in six weeks | SELL: the same | Chip: really right, passes |
|---|---|---|---|
| none (40 deals) | 51%: 0 | 50%: 0 | 51%: 3 |
| 10% | 58%: 10 / 6 / **1** | 60%: 5 / 3 / **0** | 53%: 5 |
| 15% | 61%: 21 / 14 / **1** | 64%: 14 / 7 / **1** | 54%: 10 |
| 25% | 67%: 33 / 22 / **1** | 72%: 31 / 22 / **1** | 55%: 17 |

Three of 40 for a chip that knows nothing looked too many, so 240 more empty deals were run (`trial.py REPO PRICES 240 empty`): BUY passed 0, SELL 1, the chip 6 (2.5%, where its share of the 5% is 1.7%). Any of the three passes by luck in 3 deals of 100, under the 5 the plan allows. The chip's is the least strict of the three: it has three points to pass where the others have six.

The bold ones are the slow expert, who has to fail: 5 of 240 got through. So only a big edge is found for sure, and one that arrives fast is found less often. A fail beside a share of 55 to 62% means "too few to tell", not "wrong", and will be written that way.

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

## Known before the run, from Fable's third read (Dec 30: run). Wording only; no code moved
- **The chip's 2019 season is nearly all ties.** The file a year later (Oct 2, 2020) has 289 names, none past place 238, so on dealt prices 37 to 40 of its 41 graded risers come out level. "Five of six seasons" really asks for all of 2021 to 2025, or four of them and a coin flip on one to four men. The luck counts in this plan already have that in them.
- **39 of the 423 risers (9%) rise only because the list changed** (15 of 54 in 2019, 15 of 47 in 2025, 0 to 4 otherwise): a place is counted among everyone in its own file. They water the chip's result down.
- **21 of the 286 graded risers (7%) start under 0 on the log scale,** and the later price is floored at 0 while the first isn't. For them dropping off the list reads as a gain. That flatters the chip.
- **The newest price file read is Dec 25, 2026.** It grades 12 risers of Week 16 of 2025, a year on. It holds prices, not results, but it was saved during Week 16 of 2026.
- **A season's-end price may be up to 35 days late** (N280 has it; this plan didn't).

## Result (run once, Dec 30, on 4f2de3a1; `out/lab.txt` is the printout)
**Who:** drafted rookies of the classes of 2019-2023 priced in the first 250: 878 moments of 221 rookies. Free men: 2,128 moments, seasons 2019-2025. "Beat similar men" is the change in price over 12 months against the middle one of the eight men most like him that day.

| Look | Beat similar men | Range (one-sided low end is the bar) | Seasons or classes the right way | Bought six weeks later | Verdict |
|---|---|---|---|---|---|
| **BUY:** the 2.0 odds 10+ points above what his price says | **72% of 128** (50 rookies); rookies not flagged 57% of 564 | 58% to 85% | 5 of 5 (100, 100, 60, 67, 68%) | 62% of 114 | **PASS**, all six points |
| **SELL:** 10+ points below | 39% of 96 (30 rookies) | 23% to 56% | 3 of 5 | 43% of 91 | **Fail:** the range reaches past half, 3 classes, six months level (51%), backs 55% |
| **The 30-day riser chip** | 44% of 286 (203 players) | 38% to 50% | 1 of 6 | not asked | **Fail** on all three points |

- **BUY.** The middle one gained 54% on similar men over the year; 74% of 120 were ahead after six weeks and 82% after six months. Whole classes drawn again instead of players: 63% to 95%. Without 2023, its biggest class: 75%. Receivers 78% of 92, backs 65% of 26. Quarterbacks (38% of 8) and tight ends (0% of 2) are too few to say anything, so **the card is for backs and receivers**, and a quarterback or tight end gets the link and no call. That narrowing was made after seeing the result; it takes men off and adds none.
- **It fades through the season:** flagged after Game 4, 92% of 24; at the season's end, 53% of 19. Not a look, and few men each. Games 4 to 10 together: 83% of 81; later: 53% of 47. PLAN_2.md says what follows from it.
- **With his draft-day odds in place of the 2.0 ones** the same test gives BUY 60% of 121 and SELL 72% of 79, the wrong way. Rookies nobody flagged are at 57%. So it looks like the updated odds do the work, but the gap between the two wasn't tested, and no range was printed for it.
- **SELL leans the right way** and is stronger where the gap is wider (15+: 24% of 58; 20+: 19% of 36), but those are 19 and 9 rookies, two of every three graded sells are the class of 2022 (64 of 96), and the plan's gap was 10. In the trials above, a real edge of about this size (60 to 64% right) passed in only 5 to 14 deals of 40 if it arrives evenly over the year, and in 3 to 7 if half of it comes in the first six weeks. So "too few to tell", not "wrong". Asked again with the class of 2024.
- **The chip** marks men whose price then falls behind: 37% after six weeks. It reads as a reason to add a man and isn't one. It isn't shown to be a reason to avoid him either (the top of the range is 50%).
- **What it can't say:** these are experts' prices, not trades; the 2.0 models were chosen on four of these five classes. The class of 2024 is the clean test and comes first in January.

## Seen before filing
Counts, and runs with the later prices dealt among the 12 men around each at his position (one deal a file for every horizon), with and without a planted lead. The deals lean a little (a man keeps his own later price 1 time in 12, and flagged men aren't in the middle of their twelve), by about a point. `check.py`: 74 of 74: each of the pass points failed by itself; any word but the three (`--counts`, `--dry`, `--real`) stops the run; the real run waits for the commit of the lab, of the 2.0 odds and of `ktc.json`, and refuses another repository's folder; the price files' hash is in the stamp. No real later price was read or printed.

**Fable's check of the first version (Dec 29): fix first.** A mistyped word would have made the real run without a stamp; a slow expert would have looked like an edge (point 6); 22 of 42 planted faults got past the self-test. Mended above.

**Fable's second check (Dec 30): fix first, three things.** (1) Point 6 as first mended let most slow experts through, because a price that has caught up comes out level: now "keeps half its lead". (2) The chip's seasons stopped at 2024 though 2025's prices a year on are saved: now through 2025. (3) The commit check left out the odds and `ktc.json`, which the run reads. 37 planted faults since, Fable's and mine: 36 caught, and the last (similar men picked by place alone) has a check of its own now.

## To run it
`git clone --filter=blob:none --no-checkout https://github.com/dynastyprocess/data`, save every version of `files/values-players.csv` as `<commit date>_<first 8 of the commit>.csv` in one folder, then `python3 -W ignore lab.py REPO FOLDER --real` (once, from committed code; it won't run again over its own answer).
