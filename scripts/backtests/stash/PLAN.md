# J106. Scout's Rebuild list: do the free men it puts first become worth keeping? (filed Dec 31 2026 with its code, before any real result)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate"; Dec 31: "Continue to look for edges". The Rebuild list orders free men by value in two years (dynasty value x the 2-year age table, x 0.4 for aging men).
Only the x 0.4 was ever tested (A1, scout_lists: it does no harm). Nobody asked whether the men on top turn into anything, or whether something finds more of them.

## What is asked
**Worth keeping** = among the first 150 of the dynasty list a year on. Of the first five free men named:
1. **The page's order against the free men with the most points a game** over their team's last four (what people add by hand).
2. **A learned order against the page's:** the chance of becoming worth keeping from both prices, age, position, years in the league, draft place, points and touches of the last four games: J105's inputs and ridge logistic fit (who_drop/lab.py), learned on the other seasons.

Printed, no rule: dynasty value alone, the youngest, any free man; at any list between six weeks and a year on; the first 100; by format, roster size, in season and between seasons; the learned order from earlier seasons only.

## The rows
J105's expert lists after Weeks 4, 8 and 12 of 2020-2025, and the first after Feb 1, May 15 and Aug 10: every one with a list a year on (64). 12 teams of 21 and of 26 skill players, 10 deals of each a list; free = on nobody's roster. Nobody drafted in 2024 or later is named or scored.
No game of 2026 is read; the lists of Oct to Dec 2026 are, as prices.

## The rule
Whole men drawn again 4,000 times, two looks share the 5% (97.5% each, one-sided), every list counts the same.
- **Look 1 passes:** low end above 0, better in all seasons but one. The order is then "tested".
- **Look 2 passes:** the same, and at least 2 more of 100 named become worth keeping (J105's bar). Then it's a January candidate for the Rebuild list, after Fable's read, and it is read once on 2026 a year from now or on the class of 2024.
- **Look 1 fails:** the order goes on the owner's list, "no better than recent points".

## Trial runs (nothing real was scored)
- Answers dealt to any free man (50): the page over points passed 2, the learned order 0 of 50.
- Dealt among twelve of one position and nearly one price (100), which keeps what price says: the page beat points in all 100 (about +5.7), so **look 1 leans to a pass and I know it**; the learned order led by about +0.8 and never passed. For look 2 to pass, age, draft place or usage must say something a price doesn't.

## Where I'd look hardest for my own error
1. **Made-up leagues:** a real league's free men are the ones twelve people passed on, so they're worse than these.
2. **Experts' lists stand in for KeepTradeCut and FantasyCalc.** A man can move on them because the experts are slow; and the lists differ in length, so a man near place 350 can drop off for no reason. Nobody near 150 is touched by that.
3. The same men a few weeks apart: men are drawn again, not leagues. 2024 and 2025 have fewer men, since the newest classes are shut, and only the in-season lists of 2025 have a year behind them.
4. The page also lifts men at a position of need (x 1.25, J101) and leaves hurt men in; neither is here.

## Result (Dec 31 2026, once, commit d980b13c; out/lab.txt)
64 lists of 2020-2025, 1,260 made-up leagues, five men named in each; full-sample averages, every list counting once; brackets are the one-sided 97.5% ends, whole men drawn again.

| Of 100 men named | Worth keeping a year on | At any time in the year (from six weeks on) | Among the first 100 a year on |
|---|---|---|---|
| Any free man on the list | 1.7 | | |
| Youngest | 4.2 | 9.3 | 2.0 |
| Most recent points | 5.9 | 14.6 | 1.2 |
| Dynasty value alone | 12.3 | 25.4 | 3.5 |
| **The page's order** | **13.5** | **26.0** | **4.1** |
| The learned order | 13.7 | 27.9 | 3.6 |

- **Look 1 passes:** +7.6 [+5.0, +10.3] over recent points, 6 of 6 seasons.
- **Look 2 fails:** +0.2 [-0.8, +1.2], 3 of 6. Age, draft place, touches and points say nothing here that the price and the page's age table don't. No second learned order on these seasons.
- The age table and the x 0.4 help a little: +1.2 [0.0, +2.5] over dynasty value alone (no rule).
- It holds in both formats, both roster sizes, in season (13.0 against 7.7) and between seasons (14.0 against 3.9).

**What follows:** nothing changes on the page. The list may say what it's worth: "about 1 in 4 of the first five are worth keeping at some time in the next year; 1 in 7 when you go by recent points". Not read by the checker yet.

**Fable, Dec 31: the result stands, the rate doesn't carry over.** As with J105, the leagues were made up; in a real one twelve people have passed on the free men, so 1 in 4 is too kind. The page may say the list did about twice as well as recent points, without the rate.
