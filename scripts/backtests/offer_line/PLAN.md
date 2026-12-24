# How lopsided is too lopsided? The offer check's 12% line (filed Dec 24 2026 with offer_line.mjs, before any scored run; shadow)

**Owner (Dec 23):** look for ways to make the dynasty side better, "such as upgrading models and other features". Nothing here ships before Week 18 ends, and nothing ships without his say.

## Why
The calculator warns that an offer "may be rejected", and the Trade Finder pushes ideas down, when you'd win by more than 12% on both sources (`rejectAt`, NUMBERS N201; no source on record, rework list R72). On Dec 23, 57% of a month's accepted trades were
past that line at that day's values. R72 asked for the same count at the values of the day each trade was made. A weekly public archive of KeepTradeCut's own list, found tonight, makes that possible for all of 2026.

## Already seen, before this plan
N201's two counts above (389 player-for-player trades and 1,250 with picks, Nov 23 to Dec 23, at Dec 23 values; random swaps of the same shapes: 340 of 389 past the line). No trade has been graded at its own day's values.

## Data
- **Trades:** the trade log (data/trades), Dec 31 2025 to Dec 23 2026: two sides, 12 teams, superflex, no FAAB, every asset priced by KTC that week. With a tight end premium of half a point or more, only trades without a tight end (the archive has KTC's plain
  superflex prices).
- **Prices:** the last list on or before the trade's day, at most 8 days old. Picks at the page's own table for that list (Mid, since the log doesn't say whose they are).
- **Grade:** the page's own KTC grade at strength 1.00 (`evalValues`, lifted from index.html as Lab 62 does). A trade's gap is how much its losing side gave up, in percent.
- **Random swaps:** five for each trade, the same number of players and picks on each side, drawn from what was traded that month, so popular assets are drawn as often as they're traded.

## The one look (its own dataset; 1 of 8 for 2026)
For a line x: the share of real trades with a gap of x or less, minus the share of random swaps with one. The best line is where that's largest: past it, a trade looks more like chance than like something people agree to.
- **Learned on** trades before July 1 2026 (whole percents, 1 to 60). **Checked on** July 1 to Dec 23.
- **Passes** = on the second half the new line tells real from random better than 12% does, with the whole 90% range of the difference above 0 (2,000 draws of trades with their random swaps), and the second half's own best line is within 5 points of it.
- **A pass** makes it January's candidate for N201, on the owner's say. **Anything else:** 12% stays, with this on its record.

**Reported, no rule:** how many accepted trades are past 12, 20, 30, 40 and 50%; by shape (one for one, uneven, with picks); by month.

## Where I'd look hardest for my own error
- **Nobody records refused offers.** This says what accepted trades look like, not how often an offer at 20% is turned down.
- The page asks for both sources to agree; this has KTC's daily prices only.
- Some logged trades are dumps between friends or teams that quit. They're in here, and they make the line wider.
- Picks are priced at Mid. A real late first looks like an overpay here.

# Revision 1 (filed Dec 24 2026, after the look above, before the second one runs)

**The first look passed:** on KTC's grade the best line is 44% (40% on the second half by itself), and 86% of accepted trades are past 12%. That's because KTC's grade charges for the best player even one for one: 5,000 for 4,800 reads as 19%. So on the page the
12% line is really decided by FantasyCalc's grade, which charges a seventh as much, and one line can't serve both.

## Look 2: a line for each source, and the page's rule with both
- **FantasyCalc's line:** learned the same way (whole percents, five random swaps each) on player-for-player trades of Feb 1 to May 4 2026, at FantasyCalc's own superflex values of that day (a public archive of its answers; it has no picks), at the page's
  strength for FantasyCalc (0.15). The list on or before the trade's day, at most 4 days old.
- **The rule as the page uses it:** an offer is "too lopsided" when it's past the line on both sources. Checked on player-for-player trades of Nov 25 to Dec 23 2026, both sources at that day's values from this repo's own history files: the new pair (44% on KTC, the learned
  line on FantasyCalc) against 12% and 12%.
- **Passes** = the new pair flags random swaps more often than accepted trades by a wider margin than 12 / 12 does, with the whole 90% range of the difference above 0 (2,000 draws). Then the pair is January's candidate for N201. **Anything else:** N201 stays at 12% with
  this on its record.
- **Reported:** how many accepted trades each rule flags, and how many random swaps.
- **Where I'd look hardest:** a spring line checked in winter, and only without picks, which most trades have. The Fair setting's "2 × Fair" part of the rule isn't touched.
