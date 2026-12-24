# Hold on KTC's own prices, and does a player forecast add to it? (filed Dec 23 2026 with ktc_check.py, before any run; shadow)

**Why now.** The live Hold read (the trade card's 2-year edge, "Est. in 2 yrs", the Finder's rebuild sort) uses AGE_2Y, a curve
of how much trade value a position keeps at each age. It was fit and tested on expert values (DynastyProcess, 2020–2024
starts) put on KTC's scale by rank. The site shows KTC, which is crowd values. REGISTER.md lists "a replication on a second
market's history" for 2027, because no such history was on hand. A public archive of KTC's preseason superflex values for
2020–2026 now is (one value per player a year, marked "actual"; its 2014–2019 values are estimates and aren't used). This
brings that look forward. The archive isn't committed: it shows no license.

**Seen before this plan:** coverage only (315–536 players a year with a value; ids and ages nearly complete; 242–358 of a year's
players still listed two years on). No change in value has been read. The scale drifts: the 200th player was worth 995 in 2020
and 2,395 in 2026, so raw changes would mostly measure the drift.

## Panel
- **Start years 2020–2025** for one year on (6), **2020–2024** for two (5). One market, five or six overlapping starts: enough to
  say no, not enough to say yes for good.
- **Value = the 2026 list's value at the player's overall rank that year.** Every year is on one scale, as fit2b.py and dp_hist.py
  do. A player no longer listed is worth the 400th player's value (fit2b.py's floor).
- QB / RB / WR / TE in the top 200 at the start (what a 12-team league trades), age known.

## Look H1: the live curve on KTC's prices
bt3c.py's own trade simulation, run from its file: 3,000 random 1–3 for 1–3 trades per start year, sides within 15%. Statistic:
in near-even trades (Market within 5 points) where Hold favors a side by more than 5, how often that side is ahead. The curve is
read from index.html, unchanged.
- **It holds if:** Hold's side is ahead in at least 55% of near-even trades after one year and after two, above 50% in at least 5 of 6 and
  4 of 5 start years, and the Hold weight is above 0 in every start year. (The page says 58% and 61%.)
- **If it doesn't,** the page's Hold record needs a line saying so, and the 2-year edge's place in the verdict goes to the
  owner.
- Printed beside it: the same with the ages shuffled (should be 50%); the top 139 (worth 3,000+ in 2026); the curve against
  KTC's median kept share by position and age band.

## Look H2: the forecast gap
Does a player whose expected points are worth more than his price gain on players like him?
- **Forecast:** outlook_lab's walk-forward PPG 1, 2 and 3 seasons out (its code, fits only on seasons finished before the start
  year), added up. Players with 8+ games the season before.
- **Gap `g`** = the price his forecast, position and age usually fetch that year (log price on the forecast sum and age, one line per
  position with a level per start year) minus his price, in logs, clipped to ±1. Above 0 = cheap for what he's expected to do.
- **Baseline:** log change in value on the curve (log), the price today (log) and position. The price has to be in it: a cheap
  player tends to rise for no other reason than being cheap, and the gap is partly price.
- **Test:** the baseline plus `γ × g` against the baseline, fit leaving one start year out, on changes measured from that year's
  average. **Pass** = squared error lower at 24 months with the whole player-cluster range (3,000 draws, two-sided 90% / 2 looks) below
  0; better in 5 of 5 start years at 24 months; better at 12; γ above 0 in every fit; and the same direction with half the floor
  value and on absolute error.
- **A pass is provisional** (REGISTER's rule for five start years). It would be a candidate for a "cheap / pricey for his forecast"
  line, checked on the forward log of the card's own values before it could show.

## Where I'd look hardest for my own error
- **Overlap.** Two-year windows from five consecutive starts share seasons, so "5 of 5" is closer to two or three independent
  tries.
- **Ranks, not values.** Putting every year on the 2026 scale fixes the drift but assumes a rank is worth the same in every year.
- **The archive.** Someone else collected it. Checked against what's public: the top six each year are the names you'd expect, and
  the 2026 list matches this site's own KTC file in order (printed as step 0).
- **What the forecast can't see.** By September the market knows the trades, injuries and depth charts of the summer. The forecast
  only knows last season. That works against H2, not for it.

## Hand-set numbers
| Number | Value | Source on record |
|---|---|---|
| Pool | top 200 | no source: about what a 12-team league trades |
| Floor | the 400th player's value | fit2b.py |
| H1's bar | 55%, 5 of 6 and 4 of 5 | no source: halfway from a coin flip to the page's 61% |
| Forecast sum | years 1 + 2 + 3, no discount | no source; the plainest version |
| Clip | ±1 (log) | no source |

# Revision 1 (filed Dec 23 2026, after H1 and H2, before H3 runs)

## Look H3: when the experts and KTC disagree, who's right a year later?
The leads lab (Dec 19, lead 5) found the two disagree in a steady way: experts rank older receivers higher and the youngest players
lower than KTC. It couldn't say who was right, because no past KTC values were on file, and set up a year of logging instead.
The archive answers it now.
- **Experts:** DynastyProcess superflex consensus ranks (public, weekly, by git history), the last file on or before Sept 1 of each start
  year: about the archive's date. Ranked among QB / RB / WR / TE and read off the same 2026 KTC scale.
- **Gap `g`** = log of the experts' value minus log of KTC's, clipped to ±1. Above 0 = the experts have him higher.
- **Rows:** the same top 200 at the start by KTC, rookies included, that the experts also list.
- **Baseline and test:** H2's, unchanged: position, the age curve and today's KTC price, plus `γ × g`, one start year left out.
- **Pass:** H2's rule, unchanged, with the range at two-sided 90% / 3 looks. A pass is provisional: a candidate for showing the experts'
  view beside KTC's with this record, graded again on the forward log.
- **Reported:** the same for receivers 28 and over and for players 23 and under, where they disagree most; and the other direction (does the
  experts' price move toward KTC's?), which says who leads.
- **Where I'd look hardest:** both lists are noisy measures of one thing, so some pull toward each other is certain. The question is size,
  and whether the price already in the baseline explains it. A stale expert file would look like the experts being wrong, not
  right.

# Revision 2 (filed Dec 23 2026, after H1–H3, before H4 runs)

## Look H4: at a fair price, is it better to end up with the best player or with more pieces?
Dynasty's most repeated rule is "get the best player in the deal". The calculator already charges for it: KTC's value adjustment
makes the side taking one star pay extra. Nobody here has checked whether that price turns out fair a year or two later.
- **Trades:** one player for two, and one for three, drawn at random from a start year's top 200 (KTC scale, as H1), 3,000 of each per start
  year. The one is worth more than any piece. Kept only if the page's own KTC grade (evalValues at strength 1.00, read from
  index.html) calls it even within 5%.
- **Later:** the same packages graded the same way on KTC's values 1 and 2 years on. **Statistic:** how often the side that got the one
  player is ahead.
- **A finding** needs the same side ahead in at least 55% of trades at both distances, in at least 5 of 6 and 5 of 5 start years, for one-for-two and
  one-for-three alike, and still so when a player who fell off KTC's list counts as 0 instead of the 400th player's value (a
  dropped player is worth nothing to a real roster, and pieces fall off more).
- **Anything else reads "no lean":** the adjustment is a fair price, and the rule of thumb is already in it. That's a useful answer too.
- **Reported:** by how good the one is (top 12, 13–36, 37 and later), his age (24 and under, 25–27, 28 and over) and position; and only the trades
  where the age curve sees no edge (Hold within 5 points), so this isn't H1 again.
- **Where I'd look hardest:** packages at random aren't the ones managers offer, and pieces cost roster spots that no value counts. The
  grade is KTC's formula at both ends, so if the formula is off, it's off twice in the same direction.

# Revision 3 (filed Dec 23 2026, after H1–H4 and the value calendar, before H5 runs)

## Look H5: do rookies gain on players of the same price?
**Where it comes from:** the value calendar's table. On expert ranks, that year's rookies gained on the market in 6 of 6 seasons and 5 of 5
winters. It was noticed, not predicted, on the same years this panel covers, so H5 checks it on a second market but not on new
seasons. The common advice is the opposite: sell rookies before they play.
- **Rookie** = first NFL season is the start year (nflverse players file). Value on Sept 1 of that year, before he has played.
- **Test:** H2's, unchanged: position, the age curve and today's KTC price, plus a rookie flag, one start year left out.
- **Pass:** H2's rule, unchanged, with the range at two-sided 90% / 5 looks. A pass is provisional, and it would be a candidate for the Hold
  read's January refit (the curve knows age, not that a player is a rookie), not a change now.
- **Reported:** by position; by price (top 50, 51–100, 101–200); second-year players the same way.
- **Where I'd look hardest:** rookies who bust stay on KTC's list for years, and a player off the list is worth the floor, so neither
  should flatter them. Rookies swing more than veterans: a few stars can carry an average, so the share that beat like players is
  printed beside it.

# Revision 4 (filed Dec 24 2026, after H1–H5, before H6 runs)

## Look H6: a likely range for a player's price a year from now
The site says what a player is worth today and one number for two years out. Neither says how sure to be. A 23-year-old receiver and a
28-year-old back at the same price are very different risks.
- **Range:** the 10th, 25th, 50th, 75th and 90th percentile of his value 12 months on, from five quantile regressions of the log change on
  position, the age curve (log) and today's price (log). Each percentile has its own slopes, so the range can widen or narrow
  with price and age. Percentiles are put in order where they cross. The likely range is the 25th to the 75th: half of players like him.
- **Learned on** this panel (top 200, starts 2020–2025), scored one start year left out.
- **Baseline:** each position's plain percentiles, no age or price.
- **Pass = all four:**
  1. average pinball loss over the five percentiles below the baseline's, with the whole player-cluster range (3,000 draws, two-sided
     90% / 6 looks) below 0, and better in at least 5 of 6 start years;
  2. the likely range holds 44–56% of players and the 10th–90th holds 74–86%, all together;
  3. the likely range holds 40–60% in every position, in every price group (top 50, 51–100, 101–200) and every age group (24 and under, 25–27, 28 and over);
  4. **from today's time of year:** learned on KTC's Septembers and read off for the experts' prices on Dec 20 (2021–2025 starts, 12 months on, same scale),
     the likely range holds 40–60% and the wide one 70–90%. The card is read all year, not only on Sept 1.
- **If it passes,** it's a January candidate for the player card's Value tab ("in a year, half of players like him are worth X to Y"), and the owner sees
  it first. The page would hold the fitted numbers, not the archive.
- **Reported:** 24 months the same way; five known players' ranges as examples.
- **Where I'd look hardest:** six starts share players and years, so "half of players like him" rests on fewer independent years than it sounds.
  The floor (the 400th player's value) stops the low end from falling further, which flatters the ranges of cheap players.
  Test 4 swaps two things at once, the source and the date.

| Number | Value | Source on record |
|---|---|---|
| Percentiles | 10 / 25 / 50 / 75 / 90 | the site's other ranges use the middle half and 80% |
| Coverage bands | ±6 all together, ±10 by group, ±10 in December | no source: about two standard errors at these counts |

# Revision 5 (filed Dec 24 2026, after H6, before H7 runs)

**H6's result is a no and stays one:** three of its four checks passed, and the fourth (from December, on the experts' prices) held 62% where 60% was the most
allowed. The range is too wide there. That check changed the source and the date together, so it can't say which one did it.

## Look H7, a diagnostic: the same ranges on FantasyCalc's own prices, Jan 1 to Dec 23 2026
FantasyCalc's values come from real trades and move daily, as KTC's do; its public history covers 2026. The ranges are H6's, learned on KTC's
Septembers, unchanged. Players: its top 200 on Jan 1 2026, on the same scale by rank.
- **It decides what January files, not whether anything ships.** If the likely range holds 40–60% and the wide one 70–90%, the experts' slow prices were the
  problem, and January re-files H6 with a crowd or trade market as the out-of-season check. If the likely range holds more than 60%, prices really
  do move less from a winter start, and January's version has to learn its width by time of year.
- **Limits:** one year, and only players still on FantasyCalc's list in December 2026 (anyone who fell off is missing, which can only make
  the ranges look better at the low end). The value calendar read group averages of these prices from Feb 15 on; no player's range has been.

# Revision 6 (filed Dec 24 2026, after H1–H7, before H8 runs)

A weekly public archive of KTC's own list turned up tonight (August 2024 to now; not committed). January's plan for H6 was to run its fourth check again on a market that moves. KTC's own winters are the closest thing to it: the source the ranges were learned
on, from the time of year they'd be read. This is the last of KTC's eight looks for 2026.

## Look H8: H6's ranges on KTC's own prices, from one December to the next
- **Two winters:** Dec 19 2024 to Dec 16 2025, and Dec 23 2025 to Dec 22 2026: the lists nearest Dec 21, a year apart. Top 200 at the start among QB / RB / WR / TE, read off the same 2026 scale by rank; a player off the list a year later is worth the
  400th player's value, as in H6.
- **Learned only on what was known by then:** the 2024 winter reads ranges learned on the September starts 2020–2023, the 2025 winter on 2020–2024. Nothing else about them changes.
- **Pass = H6's fourth check, unchanged:** over both winters the likely range (25th–75th) holds 40–60% and the wide one (10th–90th) 70–90%. And no winter by itself outside 35–65% and 65–95%, since a year's prices move together.
- **What a pass means:** all four of H6's checks have then been met, the fourth on KTC itself. It becomes a card line for the owner to say yes or no to after Week 18 ("in a year, half of players like him are worth X to Y"), and J47's re-run in
  January is done. **Anything else:** no line, and the ranges wait for more years.
- **Reported:** by position, price and age; how many ended under the likely range and over it.
- **Where I'd look hardest:** the second winter is the same year H7 looked at on another market, so it isn't fresh in spirit; the first is. Two winters are two draws of what the whole market did.

| Number | Value | Source on record |
|---|---|---|
| Each winter by itself | 35–65%, 65–95% | no source: the pooled limits, five points wider for half the players |
