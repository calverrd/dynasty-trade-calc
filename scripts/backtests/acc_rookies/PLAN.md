# J99. Rookie, draft-board and player-card numbers nobody has tested (filed Dec 30 2026 with its code, before any real result was scored)

The owner, that night: "Those are the kinds of things we need to be catching. There are a lot of things that I don't know of they are actually accurate." and "Add 'is it needed' to your list."

For each number: does it come true, does it beat the simple thing already on the page, and keep, tuck away or cut. No new version is tuned and no cut-off is searched.
Every number is made by the live pages' own functions, cut out of the page files at 304e74c7 (`origin/main`, Dec 30) and run as they are (`pages.mjs`), or by the site's own builder (`frame.py`, whose 8,487 weekly odds match the site's file to its rounding). The 2.0 odds are the ones at 43db5ab4 (`origin/january-merge`).

## The tests (13 verdicts)
The one-sided 5% is shared by the verdicts under one number. Ranges come from leaving out each class in turn (a t with classes less one). "(printed)" lines decide nothing.

**1. Statistical comps (2 verdicts).** Drafted men of classes 2014-2023, each with his three comps from classes before his only (three classes behind him at least, so 2011-2013 are nobody's test). A hit is a season at his position's mark. Do the three men's best two seasons say anything his odds (verdict 1) or his NFL draft slot (verdict 2) don't? **ADDS:** the comps' weight is clear of 0, the held-out error is lower with them, and lower in at least half of the classes. Only verdict 1 can make them needed: comps are picked on the model's own inputs, so they can beat the slot just by carrying part of the odds.
Printed: comps from classes three seasons done by his draft; from every other class, as a card has them today; on top of the 2.0 draft-day odds. **The "ten closest" claim** (the page: "as a ranking of past rookies it does no better than the odds themselves"): the builder's own count, his class left out, against the odds; the claim is wrong only if the ten closest rank better, clear of 0.

**2. Tier runout and "If you wait" (3 verdicts).** Real rookie drafts on file (1,894; used: 8+ teams, 24+ picks, nine in ten picks rookies, and a list saved after that NFL draft and at most 21 days before the draft: 880). The list is the free archive of expert dynasty ranks on KeepTradeCut's scale, by place, as the site does with other sources; the page's odds, its mix with real drafts (those started 7 to 28 days earlier, three at least) and its waiting sum are its own. At picks 0, 3, 6, 9, 12, 18 and 24, with 4, 8 and a full round of picks in between. The simple thing: cross off the next names on the board.
- **Runout**, when the chip shows (2.5 or fewer expected): men really left. Tiers are the model's, so classes 2021-2023 only. **CLOSER:** a lower squared miss in all 3 classes. Three classes are few: all three go right by luck one time in eight. Printed: the board's first 24 names in place of the tiers, no model, classes 2021-2026.
- **The value lost by waiting a round**, classes 2021-2026: a smaller average miss than crossing off, in 5 of 6 classes. **"Costs most":** names the dearest position more often than crossing off does, in 5 of 6.

**3. "~ value" (2 verdicts).** `fitEst` fitted on last class at its prices just before the next NFL draft (as the page does), and on every other class at its own first price; asked for the first price after the NFL draft of classes 2020-2026 at the man's real pick. The archive starts in 2019. Against the price of that draft slot: one line on the pick for every position, from the same men. Also against last class's Nth dearest rookie for the Nth taken. A man not listed counts at the floor, as on the page. **CLOSER:** a smaller miss on the log scale, clear of 0, in two thirds of the classes, and closer than the Nth rookie on average. Printed: pairs in the right order. No model and no result is read, only picks and prices, so classes through 2026 count.

**4. "Cheap for his odds" / "priced above his odds" (1 verdict).** Classes 2020-2023. Two rookies of one class and position within 30 places of each other, just after the NFL draft (starter odds of the draft-day model) and after the season (starter odds of the Year 2-3 model), as Compare ranks them. With two men the page flags any disagreement. A year later, is the cheaper man worth more oftener when he is the tagged one, at the same gap in price? **HOLDS:** clear of 0 (whole men drawn again, 1,000 times) and ahead in 3 of 4 classes. The 2.0 odds with a gap of 10+ points passed as a BUY already (J81) and aren't run again.
**"PPG ahead of odds":** the count comes first. Twelve men in thirteen classes were ever flagged, under the 20 this plan asks for, so it stops there.

**5. "± / Biggest rise / Biggest drop" (2 verdicts).** Today's odds (classes 2011-2023, 6+ games) and the 2.0 odds (WR and RB, 2011-2022; the other two stand still). If the odds are honest the last move says nothing about the next one. **KEEPS GOING / COMES BACK:** the next move's slope on the last is clear of 0. Printed: whether he hits, given his odds now; the biggest mover of each week.

**6. The QB label and "Best 2 yrs avg" (3 verdicts).** 142 drafted QBs of 2011-2023 with a label. The label against the odds was run in R50 (it adds nothing) and isn't run again. (a) Pocket, Scramble, Konami as 0, 1, 2 on top of the NFL draft slot; (b) "Konami QBs in Blue Chip: x of y" read as his chance, against his tier's own rate; (c) the tier's "best 2 yrs avg" read as his own best two seasons, all four positions, against a line on the draft slot. Other classes only.

## What the tests can and can't find (`check.py`, made-up results)
| Test | Nothing there: passes | A real effect it finds |
|---|---|---|
| 1 | 2% of 150 | one step of comps doubles his chance: 93%; times 1.5: 50% |
| 2 | rooms drafting straight down the list: not closer | rooms drafting as the odds say: closer |
| 3 | prices following the slot: not closer | prices following the estimate: closer |
| 4 | 0% of 60 | an 18-point lead: 87%; 13 points: 53%; 7 points: 10% |
| 5 | 4% and 1% of 150 | a move of 10 followed by 0.5 more: 89% and 98% |
| 6a | 2% of 150 | Konami at 10 times Pocket's chance: 87%; 4 times: 35% |

So a "no" on 4 or 6a beside a middling lead means "too few men to tell", and will be written that way.

**Changed before filing, on made-up results only:** the first yardstick (held-out error by itself, classes drawn again) missed effects that doubled his chance in 70 deals of 100. The weight with a left-out-class range replaced it. Drawing 12 classes again passed 13% of 30 empty deals in part 5, so every range is a jackknife. The two moments of part 4 became one verdict.

## Seen before filing
- Counts, and runs on made-up results. No real outcome was scored or pooled.
- While reading file layouts: single settled rows (about a dozen well-known men). **A slip:** the first two rows of `rookies_v2/wr_current.csv`, two receivers of the class of 2025 with their odds and rookie points. Nothing here reads that file or that class's results.
- The audit list (Dec 30) had already counted the season's-end "PPG ahead" men with their results: 8 men, 3 hits.
- Known from earlier labs: the race beats ghost picks (draft_avail), R50, J81.

## Hand-set numbers of this lab (all mine, none tuned): 21 and 7-28 days, 24 picks, the picks and waits looked at, the first 24 names, 30 places (J81's), 45 days to a first price, 20 men to go on. The rest are the pages'.

## Where I'd look hardest for my own error
1. **The odds given to comps are themselves held out by class but learned on later classes; the comps weren't.** Printed line "every other class" puts them level.
2. **Prices are expert ranks on KeepTradeCut's scale**, not its own past values; none are saved before November 2026. Parts 2, 3 and 4 rest on it.
3. **Part 2 loses the first weeks:** no list was saved right after some NFL drafts (2021 and 2023 start in mid and late May), so 556 drafts are out, and the room and the list may read the same news.
4. **Part 3 uses his real pick.** The page guesses with a big-board place before the draft, so its real miss is larger.
5. **Few classes:** 3 in the runout, 4 in part 4, 6 and 7 elsewhere.

## To run it
`git archive 304e74c7 index.html draft-board.html bucket-explorer.html ktc.json scripts/y2 scripts/refresh data/predraft-{wr,rb,te,qb}.json data/rookie-y2.json | tar -x -C WORK/site`; `frame.py WORK/site RAW PICKS WORK/frame.pkl`; the four 2.0 files into `WORK/oh`; `check.py WORK 60`; `lab.py WORK --real` (once a part, from committed code).
