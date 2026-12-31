# J97. The Stats tab's untested numbers: do they come true? (filed Dec 30 2026 with its code, before the real run)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate." and "Add 'is it needed' to your list."

For each number: does it come true, does it beat what a person already has on the page, and keep, tuck away or cut. No cut-off is searched for: each number is graded as the page shows it.

## What is known
- **± xFP's tooltip** quotes a count (2016-2025, players with the same points a game) whose script isn't in the repo. Looks 5 and 6 are that count done again, filed.
- **Near the momentum view:** the Weekly Report's movers (J70) and "Strong role" on the waiver list (brief 41, +1.12 points a game). Neither is this view or this list. They aren't run again.
- **The ≈ PPG** has only been compared with its own older versions (role_v3, dec24_day). It has never been set beside plain points a game.
- **WOPR and target share:** the page says "best predictor" and no script or figure backs it.
- **The two price lists' gap can't be tested.** FantasyCalc's saved history starts Nov 25 2026, under four weeks. KeepTradeCut against the experts' prices was tested (hold_read, H3: no), but that is another pair.

## Data
- **The page's own code**, `index.html` at origin/main 304e74c7: `statsLoad`, `usageData`, `uvAgg`, the lists, the Waiver Breakouts block, the ▲ / ▼ line, `rfInputs`. `page.mjs` cuts them out of the file and runs them on each season as it stood after a week.
- **Seasons 2011-2025.** ▲ / ▼ start in 2013 (they need snap counts). Prices are 2020-2025. 2026 isn't read at all.
- **After Weeks 4, 6, 8, 10 and 12.** Season window, standard PPR, the page's defaults. The momentum view starts at Week 6 (after Week 4 the season and the last four are the same games).
- **Games without a touch** were left out of the 2016-2025 season files and are in every file built since. `prep.py` puts them back from the snap counts, by the builder's rule.
- **Prices** are DynastyProcess's 2QB values, which are expert ranks, from the first file saved from the Tuesday after the week. On the chart they stand on KeepTradeCut's scale, by place. 2020 has files for Weeks 4 and 8 only.
- **No history of who was rostered.** A free man is one outside the top 30 QB / 60 RB / 72 WR / 24 TE by points to date (the house labs' stand-in).
- **The ≈ PPG is a model that reads draft picks,** so nobody drafted in 2024 or later is learned from or graded in part 5. The other parts use no model of ours, and count everybody.

## Similar men
- **Points:** same week, position and chart, nobody flagged either way, the 8 nearest within 1.5 points a game (3 at least). What gap is left is taken out by a line per position.
- **Prices:** same week, position and chart, nobody flagged, the 8 nearest within 30 places and 3 years of age (4 at least; J81's rule). For "cheap / pricey" age is left out, as the page doesn't mention it; a report puts it back.
- **Right or wrong on price:** did his price do better than the middle one of those men. Off the list counts as lost.

## Nineteen looks, sharing a one-sided 5% (0.26% each)
| Looks | Claim | Main | Second |
|---|---|---|---|
| 1, 2 | TD-lucky scores less, due for TDs scores more | next 6 games he plays | rest of the season |
| 3, 4 | TD-lucky's price falls behind, due's gets ahead | 6 weeks | 6 months |
| 5, 6 | ▲ Over scores less, ▼ Under more | next 6 games | rest of the season |
| 7, 8 | ▲ Over's price falls behind, ▼ Under's gets ahead | 6 weeks | 6 months |
| 9, 10 | "Cheap for the opportunity" gains on men at his price, "Pricey" loses | 6 weeks | 6 months |
| 11, 12 | Cheap scores more than men at his price, pricey less | next 6 games | rest of the season |
| 13, 14 | Rising roles score more, fading less | next 4 games | next 6 games |
| 15 | Waiver Breakouts score more than other free men | next 4 games | next 6 games |
| 16 | WOPR beats points, xFP and targets a game | next 4 weeks and rest of season, all | |
| 17 | Target share beats those three and WOPR | the same | |
| 18 | The ≈ PPG is closer than his season points a game | RB, WR and TE, all | |
| 19 | The ≈ PPG is closer than a line on his season points a game that knows how many games he's played | RB, WR and TE, all | |

- **HOLDS (1-15):** the main range clears zero on the claimed side at 0.26%, the second leans the same way, and three quarters of the seasons do. **RUNS AGAINST:** the range is wholly on the other side and the second agrees. Anything else is **can't tell**, with its lean.
- **HOLDS (16, 17):** closer than every rival on both outcomes, at 0.26%. Each measure gets its own line, learned on earlier seasons only, graded 2014-2025.
- **HOLDS (18, 19):** closer at all three positions at 0.26%, in three quarters of the seasons. Same form and inputs as the page's, each season 2016-2025 by a fit on 2013 to the season before.
- **Ranges:** seasons drawn again, then the men inside each, 10,000 times.

## What follows from each result
- **"Sell" and "buy"** stay only if looks 3 and 4 hold. If only 1 and 2 hold, the words become "should score less / more". If none, the view goes. If the TD lists add nothing against men with the same points **and** the same xFP a game (report), the ± xFP column already says it and the view isn't needed.
- **"Cheap" and "Priced above"** stay only if 9 and 10 hold. Looks 11 and 12 can't save the chart by themselves: points a game do the same (below). For that the report against men with the same price and points has to clear zero.
- **Momentum** stays if 13 and 14 hold, and needs the report against men with the same last-4 points to be worth its place. **Waiver Breakouts** stay if 15 holds.
- **"Best predictor"** goes from any view whose look fails. **The ≈ PPG** stays if 18 or 19 holds; "closer than his average" may be said only where 18 does.
- These are recommendations. Nothing on the page changes here.

## Seen before filing
- Counts of who is flagged, and runs with later games and prices dealt to other men (seeds 1 to 5, 100 to 111, 200 to 203). No real result was printed.
- **The deal keeps points a game meaning what they mean** (it deals among the 12 men nearest in points). So it showed one real thing: looks 11 and 12 "hold" in every deal, about +3.7 and -1.6 points a game. Cheap men have more points a game than others at their price, and that alone does it.
- The first deal gave the ≈ PPG a head start of 0.024 in look 19, by blurring points a game. The deal for part 5 was changed; it now comes out level. The scoring didn't change.
- **Empty deals:** 0 of 156 looks held. **Planted effects, 4 deals each:** 1 point a game and 22% of price were found 58 times of 60; half a point and 11% of price about half the time (35 of 60, looks 11 and 12 among them; filed as 32, an adding mistake put right after the run). So "can't tell" means an effect under about 1 point a game or 20% of price, not none.

## Where I'd look hardest for my own error
1. **Prices are expert ranks,** not trades. If experts read the same box scores late, a price move is their catching up.
2. **Four in ten flagged men have too few similar men** to grade on price (the dearest, and most tight ends).
3. **The expected points** come from a public model fit on many seasons, some later than the ones graded here. That flatters looks 1, 2, 5 and 6 a little.
4. **A man who plays fewer than 3 more games isn't graded** on points. The share is printed for both sides.
5. **The free-agent stand-in** is points to date, so an injured star can count as free. Only about half the listed men find 3 similar ones.
6. **The same men stay on a list for weeks.** The ranges draw whole men and seasons; the count of places looks bigger than it is.
7. **Six price seasons, and 2020 is thin.** Nineteen looks make the bar high.
8. **The ≈ PPG's form was picked on 2013-2019,** so 2016-2019 flatter it; 2020-2025 is printed apart. Its last step (Sleeper's number for his next game) isn't in here: dec24_day found it takes off another 0.04 to 0.07.

## To run it
`python prep.py REPO RAW PRICES WORK`, `node page.mjs INDEX_HTML WORK`, `python lab.py WORK PRICES --real` (once, from committed code). `check.py` is the self-test.
