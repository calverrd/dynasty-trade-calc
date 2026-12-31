# His Year 2 draft price beside our Rookies 2.0 odds (one run, Dec 29 2026)
**Answer: it does not pass. The error is lower, but its range takes in zero (rule 1). The other three rules hold.** Plan, rule and code were filed first (cc083d1); numbers from run.txt. **Not yet checked by Fable.**
Population: drafted QB, RB, WR, TE of classes 2011-2022, 950 men, 12 classes, ours held out by class. Target: best two of Years 2-4 averaged (QB the best one). Full-sample differences; ranges are 95%. Price: average pick in PPR redraft leagues before Year 2's kickoff. Ours is Amendment 11's averaged form, not what the page shows today.

| Rule | Result | |
|---|---|---|
| 1. Error lower, range wholly below 0 | 0.2184 -> 0.2118, -0.0066 [-0.0150, **+0.0012**] | fails |
| 2. Lower in 8 of 12 classes | 8 | holds, just |
| 3. The two orders averaged beat ours and the price alone | 89.8% against 88.8% and 87.3% | holds |
| 4. Dealt-out prices do as well under 5% of the time | 0 of 200 | holds |

| | Men | Error with the price | Pairs right: ours | Price alone | Averaged | Price on ours | Averaged on ours |
|---|---|---|---|---|---|---|---|
| WR | 381 | -0.0028 [-0.0076, +0.0027] | 89.8% | 87.5% | 90.5% | -2.32 [-4.35, -0.51] | +0.64 [+0.02, +1.35] |
| RB | 265 | -0.0100 [-0.0338, +0.0129] | 86.4% | 87.0% | 87.9% | +0.58 [-2.28, +2.89] | +1.56 [+0.24, +2.80] |
| TE | 168 | -0.0038 [-0.0169, +0.0118] | 86.2% | 80.4% | 86.8% | -5.75 [-10.34, -1.70] | +0.65 [-0.92, +1.95] |
| QB | 136 | -0.0144 [-0.0355, +0.0046] | 91.8% | 92.6% | 94.4% | +0.81 [-3.35, +6.05] | +2.54 [+0.44, +6.08] |
| All | 950 | -0.0066 [-0.0150, +0.0012] | 88.8% | 87.3% | 89.8% | -1.46 [-3.14, +0.10] | +1.10 [+0.42, +1.88] |

- **The market or the page in August?** At receiver and tight end, the page: its January order beats the August price. At back and quarterback they are level. With the four together ours leads, but not shown.
- **The nearest thing to a find is the order.** Averaging the two beats ours in 10 of 12 classes. That was one part of a four-part rule, so it is a lead.
- **It is weaker lately.** Classes 2017-2021: error -0.0003 [-0.0079, +0.0079], averaged order +0.41 [-0.32, +0.98]. Noticed after the result.
- Drafts begun before Aug 15 do no better there (+0.0008 [-0.0054, +0.0078]).
- Keeper leagues (no rule): -0.0044 [-0.0090, -0.0001], lower in 10 of 12; the price alone orders worse than ours (-3.15 [-4.66, -1.81]). It was filed as reported only, so it isn't a pass.

## The lead on a class it never saw (`fresh23.txt`, filed first, read once)
| The class of 2023, Years 2 and 3 | Rookies | Ours | Price alone | Averaged |
|---|---|---|---|---|
| WR | 33 | 87.3% | 86.0% | 88.2% |
| RB | 18 | 93.2% | 97.4% | 95.7% |
| TE | 15 | 85.9% | 80.4% | 86.6% |
| QB | 14 | 96.9% | 98.3% | 98.3% |
| **All** | **80** | **89.6%** | **89.4%** | **91.0%** |

Averaged on ours +1.34 pairs in 100, better at all four positions. **The lead lives; it isn't proof.** With nothing in it the gap would still be above 0 about half the time, and swing by 1.6 either way. The class of 2024 is locked (`order24.csv`) and is read once in January (`fresh.py --grade24`). If that holds too it goes to the owner as an order for August of Year 2, never as odds.

**Fable's check of this lead (Dec 29): confirmed, no leak found; "a lead that held on one new class, to be settled in January" is the fair wording.** Its four points, from its own code:
- **Luck.** The test above is the kinder one. If results follow neither order, luck reaches +1.34 in 19% of deals; if they follow our odds and the price adds nothing, in about 4% (its own rough model). So somewhere between 1 in 5 and 1 in 25.
- **More than half of it is only whether he's drafted at all in August.** Listed or not, in place of the price: +0.76 of the +1.34, and +0.71 [+0.01, +1.54] on 2011-2022. What the price adds to that is +0.39 [-0.02, +0.77] on 2011-2022: not shown apart from zero.
- **Two rookies carry most of it.** Without Andrei Iosivas and Chase Brown it is +0.17. Leaving out any one leaves +0.76 to +1.73. Tight ends and quarterbacks have 5 listed each.
- **The date check stopped a year short.** It now takes in the 2024 season's list (this class's price) and the 2025 season's (the next one's): clean.txt.

## Clean of hindsight?
**The site's list isn't; the price used here is.** The list takes in midseason and playoff drafts (2017: Case Keenum at pick 45). The site also gives drafts begun after the season's start, and those were subtracted. Men hurt in Week 1 are at full price before that cut and marked down after it (clean.txt). The scout's link, used as it stands, leaks in 2017 and 2023.

## Where I'd look hardest for my own error
1. The start-of-season cut is the site's, and its exact hour isn't given. The evidence is known injuries, not a printed date.
2. Not on the list (51%) mixes the hurt, the buried and holes. Kerryon Johnson (2018) is a hole and counts against the price.
3. Counting a draft that left him out as the deepest price is my choice, made before any score. Other fillings weren't tried.
4. Rule 1's range redraws 48 class-and-position groups of 7 to 35 men. Two classes (2015, 2017) add up to about 70% of the net gain.
5. Our odds for a class learned from later classes too; the August drafters had only the past. That favours us.
6. `ours again` is a little worse than our odds as they stand (0.2184 against 0.2152). Against those the price gains 0.0034, about half.
