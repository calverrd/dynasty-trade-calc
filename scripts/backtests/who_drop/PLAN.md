# J105. "Likely drop": is the man the page names the cheapest one to lose? (filed Dec 31 2026 with its code, before any real result)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate" and "Add 'is it needed' to your list." Scout's **Likely drop** line and the trade card's **"you'd have to cut"** use one rule (`benchCutOrder`)
and it was never tested. It has names on it, and a wrong one costs a player.

**The rule on the page.** Among a team's bench men: a contender drops the man with the lowest of "this season's value or dynasty value, whichever is higher"; a rebuilder the lowest dynasty value after the page's 2-year age table. (In between: the lowest dynasty value.)

## What is asked
**Missed** = you wish you'd kept him. For a contender: he scored enough to start over the rest of this season (points a team game: 10 for a back or receiver, 8 for a tight end, 18 for a quarterback, 15 in superflex), or he was among the first 150 of the
dynasty list a year on. For a rebuilder: among the first 150 two years on. The page's man should be missed less often than anyone you'd pick more simply.

1. **Contender, the page against the man with the fewest points a game** over his team's last four (what people do by hand).
2. **Contender, a learned order against the page:** the chance of being missed from both prices, age, position, draft place, his points and touches of the last four games (`INPUTS`), a ridge logistic fit on the other seasons.
3. **Rebuilder, as 1.** 4. **Rebuilder, as 2.**

Printed, no rule: the lowest dynasty value alone and the lowest season value alone (does the page's formula need its extra step?), the average bench man, by format and by roster size.

## The rows
Expert lists saved by DynastyProcess: dynasty and season, the first after Weeks 4, 8 and 12 of 2020-2025 (saved from October 2020 on: 34 lists, 16 of them superflex). A place becomes a value by the slope of DynastyProcess's own values. 12 teams of 21 and of 26 skill
players, 20 deals of each a list, dealt down the list with every place moved by about a quarter. Lineup: QB, 2 RB, 3 WR, TE, a flex, and a superflex. The order is checked against the page's own `benchCutOrder`, run from index.html (check.py).
A year on: contenders 2020-2025 (six seasons), rebuilders 2020-2024 (five). Nobody drafted in 2024 or later is named or scored; he only sits on rosters. No game of 2026 is read; the lists of Oct to Dec 2026 are, as prices.

## The rule
Whole men are drawn again 4,000 times; four looks share the 5%, so 98.75% each, one-sided. Every list counts the same.
- **Looks 1 and 3 pass:** the low end above 0 and better in all seasons but one. The line is then "tested".
- **Looks 2 and 4 pass:** the same, and missed at least 2 times in 100 less often. Then the learned order is a January candidate for the line and the card, after Fable's read and a run on the class of 2024 and the season of 2026.
- **1 or 3 fails:** the line for that kind of team goes on the owner's cut list.

## The first run is void (Dec 31, 6cfbbc47; kept as out/void_lab.txt)
The lists spell seven teams another way (KCC, NEP, TBB, SFO, NOS, GBP, LVR). The code didn't know them and read "no games": 3,083 of 13,648 rows had no recent points, and their whole rest of the season counted as one game. 354 men without a team had the same second fault. The self-test
looked at made-up lists only, so it missed it. Now an unknown team stops the script, a man without a team is counted by weeks, and the self-test reads every real list. **I have seen the void run's results** (looks 1 and 3 passed, 2 and 4 failed). No rule, line, input or list was changed after it; only the team codes.

## What the trials showed (nothing real was scored; repeated on the mended code)
- Results dealt to any bench man (50 trials, before anything real): the four looks passed 3, 0, 1 and 0 times.
- Results dealt among twelve men of one position and nearly one price (100): that keeps what price and position say. The page beat the fewest points every time (about +6.4 and +3.1 of 100): **so I know looks 1 and 3 lean to a pass**; what the real run adds is whether recent points know
  something a price doesn't. The learned order led by about +0.8 and +0.2 there and never passed. (On the first code it led by +1.1 and passed 31 of 100, which is why the bar of 2 was added before the first run: under it a new model isn't worth its upkeep.)

## Where I'd look hardest for my own error
1. **The men named are the last ones on a roster** (middle place about 300 of the list). If few are ever missed, every way looks alike.
2. **Prices are experts' lists, not KeepTradeCut and FantasyCalc,** and the season list is the one-QB list in both formats.
3. **Made-up rosters.** Real ones hold hurt men in IR slots, who are never named; here a hurt man can be.
4. **150 places and the points lines are judgement** (N308).
5. The same man a month apart, in both formats: that's why men are drawn again and not rosters. A year on from 2021 overlaps 2022's lists, so a learned fit has seen some of the same later lists.
6. A man on neither list (the page names him first) isn't tested here; `roster_cuts/` has what there is.

## Result (Dec 31 2026, on 3a08d08e; out/lab.txt; the second run, the first was void)
34 lists of 2020-2025, 16,226 contender rosters and 13,440 rebuilder rosters; full-sample averages, every list counting once; brackets are the one-sided 98.75% ends, whole men drawn again.

| You'd wish you'd kept him, of 100 | Contender | Rebuilder |
|---|---|---|
| An average bench man | 30.2 | 16.1 |
| The man with the fewest recent points | 6.1 | 3.2 |
| **The page's man** | **2.4** | **1.3** |
| The learned order's man | 2.0 | 0.7 |

- **Looks 1 and 3 pass.** Contender: +3.7 [+1.8, +6.1], 6 of 6 seasons. Rebuilder: +2.0 [+0.2, +4.4], 5 of 5.
- **Looks 2 and 4 fail.** +0.4 [-0.3, +1.1], 4 of 6, and +0.6 [0.0, +1.2], 4 of 5: both under the 2 in 100 asked. The page's rule stays as it is.
- **The contender's extra step is needed:** dynasty value alone 3.5, this season's value alone 6.9, the higher of the two 2.4. **The rebuilder's age table hardly matters here:** 1.3 against 1.4 without it, the same man on 90% of rosters.
- On shorter rosters (21 a team) a contender's drop is missed 3.7 of 100, on 26 it's 1.1.
- The void run said the same four verdicts with wrong sizes (10.6 and 28.5 for a contender).

**What follows:** nothing changes on the page. The line may say it was tested: "about 2 in 100 of these turn out to be a man you'd wish you'd kept". Not read by the checker yet.

**Fable, Dec 31: the result stands, the rate doesn't carry over.** The leagues were made up from expert lists. In a real one the free men are those twelve people passed on, so 2 in 100 is too kind. The page may say the rule was tested and beat "fewest recent points", without the rate. And looks 1 and 3 lean towards passing by how they are built: today's price is set against a price a year on.
