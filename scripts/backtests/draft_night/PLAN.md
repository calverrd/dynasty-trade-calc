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
- Dec 29, 3:26 pm: the run (out/run.txt). **Part 1: P3 passes** (4.34 places against the stand-in's 6.69, closer in 6 of 6; one QB 4.73 against 7.26, 6 of 6). The premium shift passes, small (4.34 to 4.30). **Part 3: nothing passes**, both kinds of league: today's list stays. **Part 2 trips its own wire:** on the night's price the list is 25 points under the settled price's (−5.5% against the managers' own picks; +55% in 2021, −25% in 2022, −12% in 2023), while on the stand-in it is 18 points over (+38%, nearly all of it 2023). Three classes that swing by 40 points each can't rank the prices, but the page may not call the night's list as good as the settled one on this.

# Look 2 (filed Dec 29 2026 with look2.py, before its run)
**What was seen first.** The names behind part 2 (classes 2021-2023, whose results are open). One cause is plain football: the last experts' file is from Friday, before Rounds 4-7 and often before a QB's fall. In 2022 it still had Malik Willis, Matt Corral, Desmond Ridder and Sam Howell as early picks; they went 86, 94, 74 and 144, real drafts took them 15th to 30th, and P3 put Willis 2nd. The rest is a few men (Amon-Ra St. Brown, Achane, Rice, James Cook) falling a few places either way.

**A. P4:** P3 and a QB's own slope on his NFL pick (one more number). Scored as part 1. It replaces P3 if it misses by less on average and in 4 of 6 classes or more, and clears P3's own bar against P0. Superflex and one QB each by its own drafts. Part 2 is printed again with it, reported only: its three classes suggested the form.
**C. What a wrong price costs.** The honest size of part 2's worry needs more than three classes. On J65's thirteen classes and four leagues the room drafts by the real order (as in the record) and our seat reads a wrong one: each place times a random error, sized so the first 36 are off by as many places as the night's price is in part A (and as the stand-in is). 20 draws a class. Rules, by kind of league: the list is offered on the night if it still beats the room on average and in 8 of 13 classes; the weight goes from 3/4 market to 1/2 for that night only if that is better in 9 of 13 with the low end (1.25%) above 0.
**D. Still there at your next pick.** The board's odds (N214) on draft day use a 5.63, s 0.141, fitted on lists whose drafts were mostly weeks after the NFL draft. On superflex drafts begun within 3 days, with the night's order (each class's from the other five): those numbers against a refit on the other classes. The refit is used if its log loss is lower in 5 of 6.
**Where I'd look hardest here:** in C the error is random. A real miss can point the wrong way (Willis) or the right way (the stand-in in 2023), and C can't see that. In A the form was suggested by one class's names; five of the six classes are the check on it. In D the odds and the order come from the same league network.

**Look 2's result (Dec 29, 3:29 pm, out/look2.txt).** A: **P4 is the night's price** in both formats: superflex 4.21 places (P3 4.34, stand-in 6.69), QBs 5.19 against 6.10; one QB 4.17 (4.73, 7.26), QBs 5.46 against 9.10, closer in 6 of 6. Part 2 with it: −7.5% against the managers' own picks (2021 +43%, 2022 −28%, 2023 −11%). C: **today's list doesn't survive a price that is only an estimate.** In superflex it falls from +8.2% over the room to −2.6% (4 of 13), and drafting by the estimated price alone loses 11.3%; by its rule the three-quarters list waits for real prices. In one QB it stays ahead, +4.0% (11 of 13). At half and half: superflex +3.3% (+5.9 on the list, low end +1.1, 10 of 13), one QB +15.9% (+11.9, low end +3.7, 9 of 13): by its rule the weight goes to one half that night, both kinds. D: the board's odds of lasting stay as they are (a refit was worse in 5 of 6 classes) and they hold up on the night's order: said 25% / happened 24%, 45 / 45, 65 / 65, 86 / 86.

# Look 3 (filed Dec 29 2026 with look3.py and sim3.c, before its run)
**Why.** Look 2 left superflex without an answer: the list waits, but half and half is better. And our seat threw away what the night shows: a man we have 5th who is still there after 14 picks isn't the 5th man, fourteen picks have said so.
**Forms** (all on the night's price, P4's size of error): "3/4" today's list; "1/2" half and half; "3/4+room" and "1/2+room", where the price of a man still there after c picks becomes the mean of a normal around our log price, cut off below log(c + 1). Its spread is the price's error and the room's own (N214's s 0.077) together; nothing is tuned.
**Rule,** each kind of league apart: a form passes if on the thirteen classes it beats "3/4" on average, in 9 of 13 or more and with the low end of its one-sided range at 1.67% (three looks) above 0; AND it beats the room on average and in 8 of 13; AND it still beats "3/4" on average when our odds are swapped for what the NFL pick alone says (J65's F1: our odds were designed on these classes, so a heavier weight on them flatters itself). The best average wins, but plain "1/2" stands if nothing beats it by a full point. If none passes, the list waits for real prices.
**Reported:** the same forms on the real price (a gain there is for January, with J65's 2024 test, not now: the weight is closed); the real drafts of 2021-2023 on the night's price.
**Where I'd look hardest here:** "half and half" was seen passing in look 2 before this rule was written, so its pass here is not news; the new parts are the room forms, the bar against the room, and the check with the NFL pick. The room in the simulator drafts by the real order with N214's spread, so what it says about a man falling is cleaner than in a real room of twelve.

**Look 3's result (Dec 29, 3:34 pm, out/look3.txt).** On an estimated price, % over the room, thirteen classes: superflex 3/4 −1.6 (4 of 13), **1/2 +4.0 (8 of 13)**, 3/4+room +4.3 (8), 1/2+room +5.0 but its low end is under 0; by the rule **superflex: 1/2**. One QB 3/4 +4.5, 1/2 +16.5, 3/4+room +14.2, 1/2+room +18.8 (9 of 13 each); **one QB: 1/2+room**. With his NFL pick in place of our odds: superflex −4.3, one QB +4.8 to +5.9. **So in superflex the night's whole edge is our odds being better than the NFL pick,** as J65 found for the list itself. Real superflex drafts of 2021-2023 on the night's price: 1/2 +6.3% (2021 +46%, 2022 −1%, 2023 0%), 3/4 −8.0%.

# Look 4 (filed Dec 29 2026 with look4.py, before its run)
**Why.** The night's form is for an estimated price. Real drafts start the same evening and the board reads them every two hours (N215); at some count their average is a real price and J65's tested list should take over again.
**How.** Superflex drafts of 2021-2026 begun within 3 days: the average of k of them, drawn at random 60 times a class, against the order of the ones left out; its miss over the first 36, turned into a spread as in look 2; then J65's list (3/4) and the night's form on a price that wrong, thirteen classes.
**Rule.** The tested list takes over at the smallest k of 3, 5, 8, 12 at which it keeps at least half of its real-price gain over the room in both kinds of league. (The board never uses fewer than 3 drafts of a format, N215.)
**Where I'd look hardest here:** drafts of one league network agree with each other more than strangers' drafts would, so k may be a little small. The half is a judgement.

**Look 4's result (Dec 29, 3:46 pm, out/look4.txt).** An average of 3 real drafts misses by 1.9 places (the night's price 4.2), of 5 by 1.5, of 8 by 1.2. At 3 drafts the tested list keeps +4.4% of +8.1% in superflex and +12.1% of +13.5% in one QB: **the tested list takes over at 3 real drafts of the format**, the count the board already waits for (N215).

# What the four looks say, for the page (nothing here is live)
**Corrected Dec 29, after Fable's check ("numbers reproduce, the reading is too strong") and J72 (../draft_list_v2/PLAN.md).** Where a line below differs from J72, J72 stands:
- **Item 6 is withdrawn.** The wrong prices here were random; the real estimate's error goes with our odds (correlation −0.36, Fable), and superflex's +4% moved with the random seed. With the estimate's own errors: superflex +1.5% (ahead in 4 of 13), one QB −2.8% (6 of 13), and over 2021–2023, the classes with this estimate, −4.5% and −23.0%: behind a room that already knows the real prices more often than ahead, and too wide to call.
- **Item 2** stands on J72's test (superflex half and half; one QB half and half with the slide), not on this one.
- **Items 1 and 3:** three FINISHED drafts, and drafts under way are mixed into the estimate before that (J72 step 4).
- **Item 4:** what was tried is one flat number for each position by league, not every way the settings could go through the market's half.
- **Part 1's window** starts at 7 am Central on the draft's last day (day −0.5), not at its end as the plan says.

1. **Before 3 real drafts of the format are in:** the price is P4 (his NFL pick, the experts' last order from before the draft's end, his position; a QB's own slope), not the stand-in and not last year's values. **No TE premium shift:** it passed on P3 by 0.04 of a place, but on top of P4 it adds nothing (−0.001 of a place, closer in 2 of 6 classes; build.py prints it), so it's left out. Real leagues with a full premium take TEs about 8% earlier than half-premium ones (12th instead of 13th).
2. **The list that evening** is half that price and half our value; in one-QB leagues it also moves a man down as the room passes him.
3. **From 3 real drafts on:** J65's list as it is, three quarters and a quarter.
4. **League settings stay where they are,** in our half. Pushing the premium or superflex through the market's half as well lost ground in superflex and didn't pass in one QB (thirteen classes).
5. **"Will he last to my next pick?"** The board's odds hold up on the night's order as they are.
6. **What to expect:** superflex about +4% over a room that knows the real order, 8 classes of 13, all of it from our odds; one QB about +19%, 9 of 13. Neither was seen on a class our odds hadn't been designed on.
