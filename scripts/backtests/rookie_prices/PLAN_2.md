# J81, part 3: the rookie buys on the class of 2024, and what the card may show (filed Dec 30 2026 with its code; runs once, in January, after Week 18)

**Where it stands.** On the classes of 2019-2023 the BUY passed: 72% of 128 beat similar men a year on (PLAN.md, Result). The sells and the 30-day chip didn't. Before a card tells anyone to buy, a class none of this has seen has to agree.

**Something seen after the fact, so it is a guess until tested.** The buys came early in the season:

| Flagged after | Beat similar men over 12 months | Bought six weeks later |
|---|---|---|
| Games 4, 6, 8, 10 | 83% of 81 (42 rookies), 70% to 94% | 69% |
| Games 12, 14 and the season's end | 53% of 47 (21 rookies), 31% to 75% | 50% |

It isn't only the years: in 2021 it was 74% early and 48% late, in 2023 79% and 56%. A likely reason: by December everyone has seen what the odds have seen. So the card is planned for Games 4 to 10. **That also means it has nothing to say this winter:** by our own count a rookie flagged at the season's end was a coin flip.

**The run** (`class2024.py REPO PRICES RAW --real`): the class of 2024 at the same moments, on the odds locked in December (`rookies_v2/locked24.csv`, the averaged forms the tab shows), his price read by a line from the classes of 2019-2023, a gap of 10 points, the change over 12 months against the middle one of the eight men most like him. Men drafted in 2024 may stand beside him; nobody later. Backs and receivers only, since quarterbacks and tight ends were too few. Bring the saved price files up to date first (they have to reach a year past the class's last moment).

**The rule:**
1. **The card is shown in Games 4 to 10** if the 2024 class's early buys beat similar men at least half of the time, counted by moments and again with every rookie counted once, and the six classes together keep a low end above half (the one-sided bar of look 1). With fewer than 4 rookies the class can't say no; the card then rests on 2019-2023 alone and says so.
2. **After Game 10 too** only if point 1 holds and the six classes' late buys have a low end above half. Otherwise the card stops there and says why.
3. **Sells:** printed. No card whatever it says; one more class doesn't mend a failed look. Asked again with the class of 2025, in January 2028.

**What it can't do.** It is a stop, not a proof. A coin flip gets through point 1 half of the time, and with 42 rookies already in, point 1's second half can hardly fail. A real edge like the five classes' is stopped by luck in 11% of tries with 4 rookies, 5% with 8, 3% with 10 (rookies drawn again from the graded ones).

**If it is shown.** A card in Scout's Buys and sells, "Buy · Rookies 2.0", for the season of 2027 from Game 4 on. The price has to be the tested one: DynastyProcess's expert ranks, read once a week by a job, not KeepTradeCut's, which runs higher on rookies. The card says "expert ranks, not trades", names the classes, and quotes the number that was tested: 72% of 128 over the whole season, or the unseen class's own. The 83% of 81 was picked by looking, so the card doesn't print it. Until then Scout keeps today's "information, not a call" and links to the tab.

**Seen before filing.** The split above, on classes already read. Nothing of 2024: the lock wasn't opened past its heading, and no count of its flags was made. `class2024.py --check` walks the same road with the class of 2023: lab.py's own 245 moments, flags and grades; 14 checks in all.

**Changed on Dec 30 after Fable's read, before the run and with nothing of 2024 read:** (a) rookies are counted as well as moments, because one man flagged at all four moments would have outweighed three flagged once: 4 of 7 moments pass with 1 rookie in 4 right; (b) which number the card may quote; (c) what it says when the class can't say no.
Fable also says plainly that this run stops the card or lets it through; it doesn't test the split at Game 10, and a pass is what starts the card.

**Not taken, the owner's say:** the class of 2025's early flags have had their 12 months of prices since December 2026. As a second unseen class it would let a coin flip through about 1 time in 4, not 1 in 2. It would also spend a class that January keeps shut for next year's tests, and nobody has checked that its odds are locked in the form this needs.

## Where I'd look hardest for my own error
1. The split was found by looking, so 83% is flattered. 2019 and 2020 had no late moments at all, and both were 100%.
2. One class, perhaps ten flagged rookies. The class of 2024 answers a dozen other questions in January (JANUARY_PLAN).
3. The lock holds odds by fits on 2011-2023, the lab's odds for 2019-2023 come from fits that left out only the class itself. Close, not the same.
