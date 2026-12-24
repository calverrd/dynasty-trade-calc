# Whose future first? (filed Dec 24 2026 with future_firsts.py, before any scored run; shadow)

**Owner (Dec 23):** look for ways to make the dynasty side better, "such as upgrading models and other features". Nothing here ships before Week 18 ends, and nothing ships without his say.

## Why
League → Draft & Picks puts a ⚑ "could land early" on a team's first-round picks two and three drafts away when its roster is aging (value-weighted age in the league's oldest quarter) or its lineup is thin (best lineup by dynasty value in
the bottom quarter). Nobody has checked either rule. And the calculator prices every such first the same, at KTC's Mid, whoever it comes from. In January 2027 the 2028 first is settled by the 2027 season: the next one.

## Already seen, before this plan
winter_types (same leagues, the same night): January's lineup by dynasty value goes with next season's wins at a rank correlation of 0.485. So the thin-lineup rule is expected to hold; aging isn't known, and how much either is worth isn't either.

## Data
winter_types' league pairs, filters, January values and lineups, run from its own file: 414 pairs, base seasons 2020–2024, 152 chains. Age: birth dates from the same id file, on Jan 10.
- **Where the pick lands:** next season's teams in draft order, worst share of wins first, fewer points first on a tie (the page's default order). Early = the first third of the slots, as the page's Early tier; then Mid and Late.
- **Aging** and **thin** as the page has them: the oldest quarter by value-weighted age, the bottom quarter by best lineup at dynasty value (quarter = teams / 4, rounded).

## Three looks (this dataset: 1 used by winter_types, so 4 of 8 for 2026)
Ranges: whole chains drawn again, 5,000 times, two-sided 90%.
1. **Thin lineup:** share of picks landing early, flagged minus not flagged. **Holds** = above 0 with the whole range above 0, and above 0 in at least 4 of 5 base seasons.
2. **Aging roster:** the same.
3. **A price by the team it comes from.** Expected price = the shares of Early, Mid and Late picks among teams in the same third by lineup (dynasty value) in the other base seasons, times KTC's prices for a 2028 first on Dec 23 2026 (superflex
   5,685 / 4,860 / 4,593). Against it: Mid for everyone (the page), and one average price for everyone. Score: squared error against the price of the tier it landed in. **Passes** = lower than both, with both whole ranges below 0, and lower than
   each in at least 4 of 5 base seasons.

**What follows.** A rule that holds keeps its flag and gets its number in the tooltip; one that doesn't loses it. A pass for the third is January's candidate for the calculator (future firsts by whose they are), shown to the owner with its size. All of it after
Week 18.

**Reported, no rule:** the shares for both flags at once and for neither; the third-by-third table; the same two seasons on (the 2029 first), on the chains that reach it; what the price would say for the best and the worst third.

## Where I'd look hardest for my own error
- The leagues' real draft orders aren't used (Max PF orders, toilet bowls and lotteries differ); this is the page's own default order.
- A team that sees it's weak can trade for help, and one that sells its first may be all in. A traded first comes from a different kind of team than a kept one; this counts every team's.
- KTC's gap between Early, Mid and Late moves through the year. It's one day's prices here.

| Number | Value | Source on record |
|---|---|---|
| Quarter, third | the page's own | index.html (renderPickGrid, pick tiers) |
| 90%, 4 of 5 seasons | winter_types' | this repo's labs |
