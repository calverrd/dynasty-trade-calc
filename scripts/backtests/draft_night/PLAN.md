# J71. The draft list on the night itself: a price before there is one, and the league's settings in the whole list

Filed Dec 29 2026 with its code (lab.py), in one commit, before the first run. Owner, that day: "when I'm in a rookie draft, I want a filter that shows the optimized order that players should be drafted in, taking into account league settings such as tight end premium and superflex, as well as future hit rate … When the draft ends on Saturday, my rookie draft follows immediately after. Oftentimes before people have put out rankings or adp has settled."

**What exists.** The Draft Board's "Draft list" sort (J65, ../draft_list/PLAN.md; live, "In testing"): value = (what his market place returns)^0.75 x (what our odds say he's worth)^0.25, for the league's own lineup and scoring.
**Its two gaps on the night.** (1) Three quarters of it is the market's place, and that Saturday there is no market: the board falls back on an estimate from what LAST year's rookies are worth now, or on prices from before the NFL draft. The lab used the settled price.
(2) The market's three quarters is one curve for all positions, so tight end premium and superflex reach the list only through our quarter (and through which market order, superflex or one QB, is read).

Nothing here changes the live list. The 2024 test of J65 (January) is untouched: its lists are locked and no 2024-2026 RESULT is read by this lab. Where people were TAKEN in 2024-2026 rookie drafts is not a result and is used in part 1.

## Part 1. The price that night (classes 2021-2026, six)
- **Truth.** Real rookie drafts from Sleeper (../j33_rookie_order/fetch_drafts.py; 600 leagues, 1,894 short drafts, fetched Dec 29, kept outside the repo; no league, manager or draft is named), begun from the NFL draft's end to 3 days after, 8-14 teams, 12+ picks, no keepers, 75%+ of the picks from the class. A man's slot in a draft is his place among the class's drafted QB / RB / WR / TE; not taken = one after the last. His real place: the class in order of the median slot, then the mean; only men taken in more than half of the drafts have one.
  Superflex is the main test. One QB has 2 to 6 such drafts a class, so it uses the whole summer's (12 to 35) and is reported, not a bar. Superflex drafts begun within 1 day are printed beside the 3-day ones.
- **Known by 7 p.m. that Saturday:** his NFL pick, his position, and the experts' rookie order in the last weekly file from on or before the draft's last day (FantasyPros through DynastyProcess: a Friday file every year, so after Round 1 and before Rounds 4-7). Superflex reads the superflex dynasty list, rookies only; one QB the rookie list. A man missing from it stands one after its last.
- **Forms.** P0: the site's stand-in (N71: NFL pick, RBs up 18; one QB: QBs down 40). P1: log(slot) on log(NFL pick) and position. P2: the experts' order as it is. P3: P1 and log(experts' place). P1 and P3 are least squares fit on the other five classes.
- **Score.** Mean miss, in places, over the men whose real place is 1-36.
- **Rule.** P3 is the night's price if, in superflex, it misses by less than P0 in 5 of 6 classes or more and the 90% t range of the gain is above 0, AND it beats P1 on average and in 4 of 6 or more. If only P1 clears the first half, P1. If neither, P0 stays.
- **Tight end premium.** Same drafts split none (0) / half (0.5-0.75) / full (1+). P3t: P3 with a TE shift for each band, fit on the other classes. Used if, scored on each band's own order (bands with 5+ drafts), its miss is below P3's on average and in 4 of 6 classes. The size of the shift is printed either way.

## Part 2. The list on that price (classes 2021-2023, three; reported, not a bar)
Real superflex drafts of 2021-2023 begun within 3 days, replayed (../draft_list/lab.py replay()): each seat drafts off the list, everyone else makes the picks they made; Years 1-3 worth. The list built on (a) the settled price, as J65 did, (b) the night's price, (c) P0. Against the managers' own picks, and against the same seats drafting by that price alone. By class.
Three classes can't pass or fail anything. What it would take to stop: (b) more than 5 points under (a) means the night's price costs too much of the list's gain, and the page says so.

## Part 3. The settings in the whole list (classes 2011-2023, thirteen)
Against today's list, on J65's own simulator and four leagues (superflex = A and B, one QB = C and D), Years 1-3, the worths and curves from the other classes:
- **V1:** the market's curve times what each position has returned against that curve in THIS league (a TE in a +1 league returns more than the curve says, a QB in one QB less).
- **V1h:** half of that (its square root).
- **V2:** our quarter reads his six-mark points (`points`, the Prospects 2.0 order) instead of the star / hit / starter / bust buckets: worth on log(points) by position, a Poisson fit on the other classes.
- **V3:** our quarter shared with his NFL slot: an eighth each. On the six classes the odds never saw, slot did as well as the odds (J65, "The older classes").
- **Rule,** each kind of league apart: the gain over today's list is above 0 in 9 of 13 classes or more, the low end of its one-sided bootstrap range at 1.25% (four looks) is above 0, and its 2021-2023 average isn't below today's list. More than one passes: the best average. None passes: today's list stays, and the page says that a premium counts through our quarter only.
- Reported: League A with the premium at 0, 0.5 and 1; the share of TEs in the first 24 of each list.
- **Seen before:** these 13 classes, by J65's looks (weights, waiting, a fixed nudge by position, which failed). A pass here is one more look at the same classes and waits for 2024 like the rest.

## Checks built in
The J65 record rebuilt first (A +8.2, B +8.3, C +11.1, D +16.3) or the run stops. Every form and every V must move at least one man in the top 36 of at least one class, or the run stops. A draft with keepers, no start time, too few picks or a day before the NFL draft ended is fed in and must be thrown out.

## Hand-set
3 days, 8-14 teams, 12 picks, 75%, places 1-36, bands 0 / 0.5-0.75 / 1+, 5 drafts a band, V3's eighth each. None is tuned; the first four are J33's and J65's.

## Where I'd look hardest for my own error
1. **Leagues aren't a random sample:** they come from a few seed leagues outward. The miss is about how THOSE managers draft.
2. **The experts' file is from Friday,** after Round 1 and before Rounds 4-7. If the 2027 file is late, P1 is what's left; it is scored too.
3. **The odds were designed on 2011-2023** (J65's own first caution). Parts 2 and 3 inherit that.
4. **Name joins:** experts to players by FantasyPros id, then by name and position. The run prints how many of each class's real top 36 have no expert place.

## Runs
- Dec 29, 3:24 pm: stopped on a column name (`f.le` is pandas' own "less or equal") before any number was printed. Fixed; nothing else changed.
