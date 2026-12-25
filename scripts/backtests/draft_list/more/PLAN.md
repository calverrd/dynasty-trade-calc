# J65, three more ideas for the draft board

Owner, Dec 24 2026: "I think you need to keep looking at the optimized draft board too. There is more to it that we should be able to unpack."
Filed with its code before the first run (rule 10). **J65's list, its 0.75 and its locked 2024 lists don't change, whatever this says.** Anything that passes is a challenger: its 2024 lists get locked too and are reported beside J65's in January, not in their place.

**Seen before this was written:** everything in ../PLAN.md. That includes hints for idea 1: at 0.5 the superflex gain was running backs, with one position's odds at a time RB +10.6, QB +9.6, TE +6.3, WR +4.7 (Fable's first read), and within a position our receivers did worse than the price. For ideas 2 and 3 only counts and file dates.

## 1. Our odds only where they help: a weight for each position
- **What.** The same value, with the market's weight (1, .75, .5, .25) set for QB, RB, WR and TE apart: 256 lists. Superflex (Leagues A, B) and one QB (C, D) apart.
- **Honest score.** For each class, the best of the 256 on the other 12 classes, scored on the class left out. Years 1-3, % over the market's haul, as J65.
- **Then once on 2005-2010** (`../older.py`): the best of the 256 on all 13 classes, against 0.75 everywhere.
- **Bar, each kind of league:** left-out score minus 0.75-everywhere's, 90% range (13 classes, resampled) above 0, **and** ahead of 0.75-everywhere on 2005-2010.

## 2. Which pick slots are worth more than they cost
- **What.** Classes 2019-2023, superflex. Cost = DynastyProcess's price of the pick itself, last list before that NFL draft (for 2020, February). Return = the trade value, one and two years later (February 15), of the man the market took at that slot (`../market_orders.csv`), and his points over a replacement in Years 1-3 (League A).
- **Slots together:** 1.01-1.02, 1.03-1.06, 1.07-1.12, 2.01-2.06, 2.07-2.12, round 3.
- **Score.** Each class: the slots' share of the whole return over their share of the whole cost. 1 = priced right; above 1 = cheap.
- **Bar:** a group is cheap (dear) if its 90% t range over the five classes is above (below) 1 on value at one year **and** on points. Six groups looked at, so one passing alone by luck isn't rare: about 1 in 40 each for value, fewer for both.

## 3. Who gets dearer between draft weekend and August
- **What.** Prices only, so every class with drafts counts, 2021-2026 (a 2024-2026 class's drafts are open; its results aren't, and none is read). Superflex, 8-14 teams. Early = median pick in drafts begun within 3 days of the NFL draft; late = in drafts begun 45 or more days after (through August). Men in the first 48 early, taken in at least half the drafts of each time.
- **Score.** Rise = log(early pick / late pick): + means he got dearer.
- **Main.** Our list (J65's value, worths and curve from 2011-2023 without his class) read at his early price. Men it has 2+ places higher than the early price, minus men 2+ lower: mean rise, by class; 90% t range over six classes.
- **Bar:** above 0: on draft weekend the list also buys what the room will want by August.
- **Reported:** by position; men the NFL took well ahead of their early price (his place among the class's QB / RB / WR / TE by NFL pick, 6+ places better) against the reverse.

## Results (each run once, Dec 24; out/1.txt, 2.txt, 3.txt). J65's list doesn't change
1. **A weight for each position: DOES NOT PASS, either kind of league.** Chosen on the other classes, superflex +3.9% against 0.75 everywhere's +8.0% (-4.0 [-6.6, -1.6]); one QB +17.5% against +13.6% (+4.0 [-6.0, +14.9]). On 2005-2010 the best of the 256 was no better in either. One weight for everybody stays.
2. **Pick slots, on DynastyProcess's prices:** 1.01-1.02 DEAR (their share of the points 0.50 of their share of the price), 2.07-2.12 and round 3 CHEAP, by the filed rule. **It doesn't carry to KTC, so don't act on it:** DynastyProcess's scale puts a late 2nd at 210 against 6,636 for a top-two pick; KTC's puts it at 3,179 against 6,500 or so.
3. **Dearer by August: DOES NOT PASS.** List higher minus list lower +1.4 [-4.8, +7.5], 3 of 6 classes. Reported: running backs got dearer in 6 of 6 classes (+5.6% of the pick number [+4.3, +6.9], under a place in round 1, about one in round 2), quarterbacks cheaper in 5 of 6 (-10.1 [-19.5, -0.6]).

**After run 2, with its result known (picks_ktc.py, out/picks_ktc.txt; no rule was filed for it).** Idea 2 on the scale the owner trades on: one pick for two, even by KTC's calculator. Points of the two over points of the one (below 1 = keep the one pick, or be the side trading up):

| Giving | Superflex, KTC's Early / Mid / Late | Superflex, slot by slot | One QB, KTC's Early / Mid / Late | One QB, slot by slot |
|---|---|---|---|---|
| 1.01-1.02 | 0.76 [0.63, 0.93] | 1.06 [0.97, 1.16] | 0.59 [0.48, 0.72] | **0.68 [0.57, 0.81]** |
| 1.03-1.06 | 0.95 | 1.08 | 0.80 | 0.89 [0.81, 0.96] |
| 1.07-1.12 | 1.07 | 1.10 | 0.94 | 0.92 |
| 2.01-2.06 | 1.02 | 0.88 [0.76, 0.99] | 0.94 | 0.93 |

- **One QB: the top pick, and probably the second, returned more points in Years 1-3 than the packages KTC calls even for them,** on both readings; it is not shown on trade value. (Reworded after Fable's read, below. It said "the top two picks are worth paying up for".) KTC-even packages return the 1.01's points when it is priced about 8,150, between today's #4 and #5 player in one QB (the table has 6,638, #17), and the 1.02's at about 7,100, between #12 and #13 (the table has 6,175). Points as they fell, not smoothed: 1.01 gave 209, 1.02 179, then 63 for 1.03-1.06 (2019-2023: 202, 199, 73).
- **Superflex:** a real difference, made by the draft order (Fable's read, below): quarterbacks take 11 of the 26 top-two slots and push the best backs and receivers to 1.03-1.06. Nothing holds across the readings, except that splitting an early 2nd into later picks never gained (1.02, 0.88, and 0.75 on June prices).
- **Weak spots.** Today's KTC curve against classes of 2011-2023; the eight classes before 2019 have no real one-QB prices (stand-in order); the slot prices are expert ranks from before the NFL draft read at KTC's values, not KTC's own; real managers pay more to consolidate than KTC's formula credits (NOTES, Lab 60: about 17%), so trading up costs more than "even": at 17% over, x0.76 [0.64, 0.89]. (Dropped after Fable's read: "a roster spot is free". Charging the two-pick side for the spot moves x0.68 to x0.63, the finding's way.) One read of many here.

## Gemini's read (Dec 24): code matches the plan, no overclaims
Checked here before it was written down.
- Runs 1 to 3 follow this plan, and picks_ktc.py says plainly it came after run 2's result.
- The slot-by-slot prices are fair to one QB (one-QB ranks on one-QB values). **Its caveat:** they're from before the NFL draft. Once 1.01 is a named man he can cost more.
- **One correction to its reply:** it says the 2% test for an even trade is the calculator's own, word for word. It isn't quite: picks_ktc.py divides the gap by one side's total, the calculator by the bigger side's. Run the calculator's way, one or two more trades come in to some groups, one figure moves by .01 (one QB, 1.03-1.06: 0.80 to 0.79), and 1.01-1.02 doesn't move. Left as it was sent to Fable.
- Not read by it: all of run.py's body, the full outputs. **Fable's read is still to come,** and nothing here is advice to act on before it.

## Fable's read (Dec 24): real on points and sturdier for the 1.01; not shown on trade value
Run in Fable's own code from nflverse (`fable/`, each figure printed in `fable/out/`), not rerun in this lab's code. Gemini read it that night; what it changed is at the end of this file. It is still a look taken after run 2 with no filed rule.
- **Every number rebuilds** in separate code: the 26 men and their points, 209 / 179 / 63, the slot prices, the smooth curve, and x0.68 [0.57, 0.82] with 14 trades to this lab's 15 (t2a, t2b).
- **The cliff is not a few backs.** Without the best four men the top two average 148 against 63; medians 185 against 31; ahead of the next four in 11 of 13 classes. Years 1-5 (classes 2011-2021): 2.2 times the next four, x0.75. 14 teams and three receivers x0.74; with two FLEX x0.76; 10 teams x0.64. 18 of the 26 are running backs (t2b).
- **The 1.02 rests on less than the 1.01.** Classes 2005-2010 in the stand-in order: 1.01 163, 1.02 44, 1.03-1.06 86; all 19 classes 194 / 136 / 70. The 1.02 beat its own class's 1.03-1.06 average in 8 of 13 classes, the 1.01 in 10 (t2b, t2e).
- **Shown on points; on trade value it leans the same way and isn't shown.** (It said "Points, not trade value". Reworded after Gemini's read.) Classes 2019-2023, expert ranks read at today's KTC values: the two picks' raw value was 1.32 times the one's at the trade, 1.25 a year on and 1.23 two years on. By the calculator the one pick was the better side of the same trade in 59% of cases a year on and 53% two years on (t2d). Five classes: 59% [37, 80] and 53% [35, 71], the two over the one x1.25 [1.17, 1.34] and x1.23 [1.09, 1.37] (`after_review.py`).
- **The price.** Once named, the men at 1.01 ranked #52, #20, #32, #14, #3 and #7 among all players in June (2019-2024), median #17, so on the median the slot price is fair to the man. In 2023 he cost #3, about 9,100, over the 8,150 break-even; in 2024 #7, about 7,650. It can be bought at the table's price while it is still a pick with no agreed name on it (t2c, t2e).
- **Two for one.** The roster spot charged at a 4th-round pick's return: x0.63. The side trading up paying 25% over even: x0.80; 50%: x0.93 [0.78, 1.10]; 17% and the spot together: x0.70. One pick for three, KTC-even: x0.61 (t2b).
- **Superflex.** League C's lineup in one-QB order x0.68; the same lineup and seasons in superflex order x0.99 [0.88, 1.13]; League A's lineup made one QB x0.75 [0.65, 0.85]. The draft order and the slot prices that go with it do it, not the lineup (t2c). The two were swapped together, so which of them does more isn't known (Gemini).
- **One trade, as the men fell:** the one pick out-scored the two in 66% of cases and in 9 of 13 classes on average, returned under half the package in 22%, and gained about 85 points over three seasons. One top-two pick in five returned almost nothing (t2b).
- **Not checked:** KTC's own price history; real one-QB orders before 2019; run.py's ideas 1 and 3 (read, not rebuilt); Lab 60's 17%.
- **Where Fable would look hardest for its own error:** the trade values in t2d (expert ranks at today's KTC values, a man off a list counts 0, and Kenneth Walker isn't matched on the June 2022 list), and the break-even price (one slot's price moved and the even trades solved again).

## Hand-set, chosen before the run, no source
The four weights; the slot groups; 45 days; the first 48; 2 places; 6 places.

## Where I'd look hardest for my own error
1. **Idea 1 is a fifth try at the same 13 classes.** The left-out score is honest about the pick of 256, not about why I'm trying it: the hints above came from those classes.
2. **Idea 2 has five classes** and expert prices. 2020's pick price is from February.
3. **Idea 3's late drafts** are other rooms, and a man hurt in July falls for a reason no list knows.

## Gemini's read of Fable's read (Dec 24, night), checked before it changed anything
- **Taken:** the three rewordings marked above. The 1.02's break-even is 7,095, over #13's 6,944. Kenneth Walker's missing June price is left out of the 1.02's average and isn't in the ratios or the percentages, which read February's lists (the brief to Gemini had said it counts as 0).
- **Not taken: "the late 2nds' values are held up by a price floor".** The curve isn't flat there: an expert rank of 182 reads 3,053, 250 reads 2,298, 350 reads 1,449. All 30 men at 2.07-2.12 are on both lists, and those men gained 18% (`out/after_review.txt`). It is still today's curve on older ranks, a weak spot already named.
- **Where I'd look hardest for my own error:** `after_review.py` runs `t2d.py` as it is and only splits its numbers by class, so a fault in `t2d.py` is in both.
