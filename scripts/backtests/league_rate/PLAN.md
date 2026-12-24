# Does a league have its own price for a star, and does Auto find it? (filed Dec 24 2026 with league_rate.mjs, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better, "such as upgrading models and other features". The Auto adjustment's settings are his (P15, N100): this recommends, he decides. Nothing ships before Week 18 ends.

## Why
On Auto, the calculator moves KTC's star premium from 1.00 toward what a league's own trades of the last 120 days fit best, uneven / (uneven + 25) of the way. NUMBERS R47 and R48 ask whether that fit and that pull are right. Lab 62 couldn't test it: too few trades a league. And tonight's
adj_year self-test showed the fit's measure (the smallest median gap) reads low (NOTES J54). Sleeper's public leagues can be read with the league known, and KTC's weekly archive prices two seasons of trades at their own day's values.

## Already seen
adj_year's two looks: over 2026's trade log the going rate is 2.00, and it moved from 1.60 to 2.20 during the year. No trade has been grouped by league.

## Data
Public 12-team superflex dynasty leagues with a 2025 season behind their 2026 one: those behind winter_types and more found through a sample of their managers, 330 at most, picked by a fixed seed. Every accepted two-team trade of both seasons (Jan 2025 to Dec 23 2026). Kept private: no
league, team or manager leaves the lab. A league-season with a week that didn't load is left out and counted. Priced as in offer_line (`grade`: KTC's list of that week, picks at Mid, no FAAB, no tight ends in premium leagues).

**A trade's break-even strength** = for a star-for-pieces deal (fewer pieces and the best asset on one side), the strength of KTC's premium, 0 to 3.00, at which the two sides are even. The going rate is the middle one. So the right way to score a strength is how far it lands from the break-even
strengths of trades it hasn't seen: the mean miss. Unlike the page's gap, that doesn't shrink just because the strength is low.

## Look 1: do leagues differ?
Each star-for-pieces deal of 2026 is predicted two ways from what came before it:
- **The market's rate:** the middle break-even strength of every league's deals in the 365 days before that month.
- **The league's own rate:** the market's, moved toward the middle of that league's earlier deals (from Jan 2025) by n / (n + P). P is picked from 3, 5, 10, 25, 50, 100 and 200 on the deals of July to December 2025, then frozen.
- **Passes** = the league's own rate has a smaller mean miss on 2026 with the whole 90% range of the difference below 0 (2,000 draws of leagues), and by at least 2%. Then a league's own price is real and Auto has something to find; P replaces the 25 as January's candidate.
- **Anything else:** leagues' trades don't show a price of their own. January's candidate is then to stop moving the grade by them.

## Look 2: does Auto, as it ships, help?
For the same deals: Auto as the page would have set it that day (the league's two-team trades of the 120 days before, at that day's list; 4 or more, 1 or more uneven; 0 to 1.50; the smallest median gap; 1.00 when there aren't enough) against plain 1.00.
- **Passes** = Auto's mean miss is smaller with the whole 90% range below 0. Then it does its job, and only the measure is up for January.
- **Fails the other way** = larger, with the whole range above 0: it moves leagues away from what they pay.
- **Anything else:** no difference either way.

**Reported, no rule:** the mean miss of all four (1.00, Auto, the market, the league); how much of the spread between deals is between leagues; the going rate by year and by how deep the rosters are (if a star's extra price is the price of a roster spot, short benches should pay more).

## Where I'd look hardest for my own error
- **The leagues aren't a random sample.** They come from the managers of leagues already known, so they're livelier than most.
- **KTC only.** FantasyCalc's values of the day aren't on file for most of the window.
- **Few trades a league,** so a real but small difference between leagues could be missed. The spread estimate shows how small.
- **The going rate isn't who wins** (adj_year's look 4). This asks only whether Auto does what it says: follow how a league trades.
