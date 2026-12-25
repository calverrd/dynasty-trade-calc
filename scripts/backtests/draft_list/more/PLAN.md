# J65, three more ideas for the draft board

Owner, Dec 24 2026: "I think you need to keep looking at the optimized draft board too. There is more to it that we should be able to unpack."
Filed with its code before the first run (rule 10). **J65's list, its 0.75 and its locked 2024 lists don't change, whatever this says.** Anything that passes is a challenger: its 2024 lists get locked too and are reported beside J65's in January, not in their place.

**Seen before this was written:** everything in ../PLAN.md. That includes hints for idea 1: at 0.5 the superflex gain was running backs, with one position's odds at a time RB +10.6, QB +9.6, TE +6.3, WR +4.7 (Fable's first read), and within a position our receivers did worse than the price. For ideas 2 and 3 only counts and file dates.

## 1. Our odds only where they help: a weight for each position
- **What.** The same value, with the market's weight (1, .75, .5, .25) set for QB, RB, WR and TE apart: 256 lists. Superflex (Leagues A, B) and one QB (C, D) apart.
- **Honest score.** For each class, the best of the 256 on the other 12 classes, scored on the class left out. Years 1-3, % over the market's haul, as J65.
- **Then once on 2005-2010** (`../older.py`): the best of the 256 on all 13 classes, against 0.75 everywhere.
- **Bar, each kind of league:** left-out score minus 0.75-everywhere's, 90% range (13 classes, resampled) above 0, **and** ahead of 0.75-everywhere on 2005-2010.

## 2. Which pick slots are worth more than they cost
- **What.** Classes 2019-2023, superflex. Cost = DynastyProcess's price of the pick itself, last list before that NFL draft (for 2020, February). Return = the trade value, one and two years later (February 15), of the man the market took at that slot (`../market_orders.csv`), and his points over a replacement in Years 1-3 (League A).
- **Slots together:** 1.01-1.02, 1.03-1.06, 1.07-1.12, 2.01-2.06, 2.07-2.12, round 3.
- **Score.** Each class: the slots' share of the whole return over their share of the whole cost. 1 = priced right; above 1 = cheap.
- **Bar:** a group is cheap (dear) if its 90% t range over the five classes is above (below) 1 on value at one year **and** on points. Six groups looked at, so one passing alone by luck isn't rare: about 1 in 40 each for value, fewer for both.

## 3. Who gets dearer between draft weekend and August
- **What.** Prices only, so every class with drafts counts, 2021-2026 (a 2024-2026 class's drafts are open; its results aren't, and none is read). Superflex, 8-14 teams. Early = median pick in drafts begun within 3 days of the NFL draft; late = in drafts begun 45 or more days after (through August). Men in the first 48 early, taken in at least half the drafts of each time.
- **Score.** Rise = log(early pick / late pick): + means he got dearer.
- **Main.** Our list (J65's value, worths and curve from 2011-2023 without his class) read at his early price. Men it has 2+ places higher than the early price, minus men 2+ lower: mean rise, by class; 90% t range over six classes.
- **Bar:** above 0: on draft weekend the list also buys what the room will want by August.
- **Reported:** by position; men the NFL took well ahead of their early price (his place among the class's QB / RB / WR / TE by NFL pick, 6+ places better) against the reverse.

## Hand-set, chosen before the run, no source
The four weights; the slot groups; 45 days; the first 48; 2 places; 6 places.

## Where I'd look hardest for my own error
1. **Idea 1 is a fifth try at the same 13 classes.** The left-out score is honest about the pick of 256, not about why I'm trying it: the hints above came from those classes.
2. **Idea 2 has five classes** and expert prices. 2020's pick price is from February.
3. **Idea 3's late drafts** are other rooms, and a man hurt in July falls for a reason no list knows.
