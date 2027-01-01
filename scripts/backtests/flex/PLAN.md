# J145: is our weekly number as good on a flex spot as inside one position?

Filed Jan 1 2027 with its code, before its first run on real points. Builder: Opus 5.6. The owner, Dec 31: "If we left other things around it untested, test those things. I assume you would've tested all facets of things related to it."

**The gap.** Every test of the weekly number so far puts two men of the same position side by side. A flex spot asks another question: this back or that receiver. A number that is right on average inside each position can still lean one way between them, and nothing on file says whether ours does.

**Rows.** The live form's out-of-fold numbers (ESPN not in), 2022-2025, Weeks 1-18 (`~/proj_lab/crowd/R.pkl`, `now`; Sleeper's `sl` beside it; PPR points). Backs, receivers and tight ends with 6 points or more on both numbers. A pair: two men of different positions in the same week, within 3 points of each other on either number. 2022-2025 because that is where the out-of-fold rows are (Sleeper's projections start in 2018 and the first seasons train the fit).

**What is read (a reading: nothing is picked from it).** (1) Pairs in the right order, across positions and inside them, ours and Sleeper's on the same pairs. (2) At the same number, what each position really scored: 6-9, 9-12, 12-16. (3) The same with quarterbacks in, for a superflex spot, points as the file has them.

**Why there is no look at a fix.** The first draft had one: an offset for each position, learned on the seasons before, to pass if more pairs were right in all three seasons with the range over 0. Its trial on dealt points (run twice before this was filed; no real result was printed) found a planted lean of a whole point 9 times in 20, and learning it was worth 0.44 pairs in 100. So three seasons can't show such a fix, and even a lean that size would matter little. `--trial` still does it.

**What would count as a lean worth more work:** a position off by 0.5 or more in two of the three bands, the same way in all four seasons. It would go to January's exam on 2026, filed first.

**Hand-set numbers (N333).** 6 points, 3 points, the bands, 6 to 16, a lean of 1.0 in the trial, 2,000 draws, 0.5.

**Where I'd look hardest for my own error.** (1) Men picked by what our number says: one that runs high for us is in the list more often. Both numbers have to say 6. (2) Men who didn't play count as the file counts them (0 points when they were projected). (3) PPR only: in half PPR or with a tight-end premium the three positions move apart by design, and the page works that out from the parts. (4) These seasons have been looked at many times for the weekly number; this is one more.

**Result (one run, Jan 1 2027, 3:39 am; out/run.txt).** No lean worth more work. Across positions ours is right 57.3 times in 100, Sleeper's 56.5 on the same 204,592 pairs (+0.84 [+0.50, +1.17]; 2022-2025 +0.76, +1.23, +1.07, +0.30). Inside a position 57.2 and 56.2. So a flex spot is decided as well as any other. At the same number the three positions scored within 0.35 points of it in every band, and no position leans one way in all four seasons (backs -0.24, +0.36, +0.43, -0.12). A quarterback against one of the three, for a superflex spot: 57.4 and 56.6. Our lead over Sleeper in 2025 was the smallest of the four seasons, across positions and inside them. (Fable, check 31: true of each position against its own number. Between positions, receivers came in under backs in all four seasons, by 0.19, 0.19, 0.12 and 0.44 points, and under tight ends too, 0.03, 0.39, 0.17 and 1.00: under the 0.5 the plan asked for, and it costs next to nothing.)
