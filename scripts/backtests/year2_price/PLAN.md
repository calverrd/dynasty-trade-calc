# Does his Year 2 draft price make his Years 2-4 odds better? (filed Dec 29 2026, morning, before any score)
**Why.** Rookies 2.0's odds stop at the end of the rookie year. By August there is a new coach, a new quarterback, a signing, an injury, and thousands of real drafts have priced it. The scout's idea. This morning the experts' January ranks added nothing (`../expert_ranks`); the difference here is the seven months of news.
**Who:** every drafted QB, RB, WR and TE of classes 2011-2022, 950 men, 12 classes. Those are all the classes from 2011 with a finished Year 4. No result of the 2024, 2025 or 2026 class is read; 2023 isn't scored.
**These classes have been used many times** (`../rookies_v2/PLAN.md`), so a pass is a strong lead, not a confirmation. **It would be a new August number. Nothing the page shows today would change.**

## The price, and is it from before Week 1?
MyFantasyLeague's average draft position, PPR redraft leagues, seasons 2012-2023 (`fetch.sh`; raw files stay out of the repo). `clean.py` -> `clean.txt`, read before filing:
- **The list as the site gives it is not clean.** It takes in every draft of the season. In 2017 and 2023 about 900 and 1,400 are from midseason on: Case Keenum at pick 45 in 2017.
- **The site also gives the drafts begun after the season's start, so they are taken out,** player by player (counts and averages subtract exactly). 4,524 to 11,433 drafts a season are left.
- **Its dates hold up against the news.** Gus Edwards, hurt on kickoff day 2021: in 93%+ of drafts before the cut, 23% after. Dobbins, hurt Aug 28 2021: 97% before Aug 15, 34% between then and the start. Men hurt in Week 1 (David Johnson, Allen Robinson, Woodhead, Rodgers) are priced as healthy before the cut and marked down after it.
- What can't be ruled out: a few drafts begun before kickoff and finished after it. In the ten ordinary seasons, leaving in all 60 to 341 late drafts moves nobody in the first 150 by more than 6 places, so a handful can't matter.
**His price:** his average pick, with a draft that left him out counted as the deepest price on the list (else a man hurt in late August keeps his July price). "Every draft" is the share of the 10th most-drafted man: rookie-only drafts have no veterans in them, and the site counts one man twice in 2018. Under 5% of drafts: not on the list, the site's own cutoff applied again after the subtraction, so nobody is listed only because of late drafts. The season's rookies are taken out: rookie-only drafts are mixed in and lift them. Then his place among the players of his position; not on the list = one place under the last man.
**Known holes:** Kerryon Johnson (2018) is missing from the 2019 list and was surely being drafted. He stays "not listed". Position of the men around him is today's, not that season's.

## Three orders, and the odds: as `../expert_ranks`, whose code this is
Ours = `rookies_v2/mean_run` at the end of the rookie year, held out by class (Amendment 11's averaged form, not what the page shows today). Target: best two of Years 2-4 averaged, QB the best one (`nextup.future`). `half` = his place in his class and position by each, averaged. `ours again` = one level and one slope on our log-odds at the six marks plus the log of his own place by us, learned on the other classes. `with price` adds the log of his price place, from the average at his position.
**One look:** redraft price. **The rule, all four:**
1. Error over the six marks, `with price` against `ours again`: lower, its 95% range wholly below 0, redrawing class-and-position groups (48).
2. Lower in 8 or more of 12 classes.
3. `half` puts more pairs in the right order than ours, and than the price alone, four positions together.
4. Dealt-out prices (each man given the price of another in his class and position, 200 times) do as well less than 5% of the time.
**Said now:** rule 3 fails if the price is so good that mixing us in makes it worse. If that is the only miss it is still a miss, and the report says which way it missed.
**Reported, no rule:** by position; the price alone against ours; keeper-league price; price from drafts begun before Aug 15 (seasons 2018-2022, where that cut's counts add up) beside the look's on the same classes.

## The trial, on made-up outcomes only (`lab.py check`)
Forty sets of outcomes dealt from our own odds, with the real prices: the price gained nothing (+0.0002 and +0.0004), and rule 1 was never met. A price that knows something is found. A first version of the made-up outcomes didn't follow our odds, and there a worthless price did meet rule 1 (-0.005), though not the whole rule: if our odds are badly off in level, rule 1 can be fooled. No real outcome has been put beside a price.

## Two fresh classes for the one lead (Dec 29 2026, filed with fresh.py before the class of 2023 is read)
The run failed its rule. One part looked good: his place by our season-end odds averaged with his place by his Year 2 August price put more pairs in the right order than ours alone (+1.10 in 100 [95% +0.42, +1.88], 10 of 12 classes of 2011-2022). It was seen after the result, so it needs classes it never saw.
- **The class of 2023, now, once:** 80 rookies, the averaged odds of the committed run (`rookies_v2/mean_run/`, fits without the class), the price of August 2024, graded on Years 2 and 3 (no Year 4 yet). Its Years 2-3 have been read before for the averaged forms and the experts' ranks, never beside a price.
- **The class of 2024, in January, once:** 77 rookies, our odds as locked in `rookies_v2/locked24.csv` (branch `two-oh-compare`), the price of August 2025 (fetched today, 1,903 drafts). The three orders are locked now (`order24.csv`, `order24.sha256`).
- **The same recipe as lab.py's `half`,** no new number: each man's place within his class and position by each order, the two averaged.
- **The rule:** more pairs right than ours alone, the four positions together, or the lead is closed. 2023 decides whether 2024 is worth reading for it. If both hold it goes to the owner as an order for August, never as odds.
- **How weak this is:** on made-up results that follow neither, the gap swings by 1.6 pairs either way (one standard deviation) and is above 0 about half the time. A true gain of 1.1 would come out above 0 about three times in four. One class can close a lead; it can't prove one.
