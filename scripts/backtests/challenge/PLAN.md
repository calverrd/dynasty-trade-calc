# The challenge: our picks, locked with a date

The owner, Dec 31 2026: "Your goal would be to beat adp, [guide A]'s model, and our 2.0 model. No overfitting." and "No make up numbers. I expect what you do to be accurate." Every past class has been used to choose how our models work, so a lead there is a little flattered. Only classes nobody has graded yet settle it. This folder says what we said, when, and how it will be scored, before any of it is known.

**What is locked** (`lock.py`; the hashes are in `locked.sha256`; `lock.py --check` says whether a file has been touched). No result is read or written.
- `locked_2026-12-31.csv`: Prospects 2.0 for the classes of 2025, 2026 (real picks) and 2027 (expected picks of Dec 28), and Rookies 2.0 for 2025 and 2026 (through Week 16): each man's chance at each of the six marks (QB 16 to 26 points a game, backs and receivers 10 to 20, tight ends 8 to 18) and his projected points (Prospects also his chance to have a season at all and his points if he does), with the rookie-draft ADP beside the class of 2026.
- The class of 2024 has its own locked files and one exam in January (JANUARY_PLAN step 3); it isn't here.
- The weekly number needs no file here: `data/projlog`, `data/streamlog` and `data/ecrlog` save ours and the experts' each week before the games.

**When it is scored, and what counts.** Prospects: the best two seasons of Years 1 to 3 averaged (a quarterback's best one): the class of 2025 after the 2027 season, 2026 after 2028, 2027 after 2029. Rookies: Years 2 to 4, one season later each. Each class once.
1. *Order* (the headline): pairs of men at one position put in the right order, `scoreboard/board.py`'s count, ours against NFL draft order, against rookie-draft ADP where a class has one, and against guide A's scores on the men both rate (its list stays on the owner's computer).
2. *Odds*: log loss over the six marks against what the draft slot alone says, fit on the classes ours was fit on.
3. *Points*: the average miss on everybody (no season is 0), and for men who had one, Prospects' "if he plays" number.

**The rules.**
- The class of 2027 is locked again on its real picks on draft night; both locks are scored, and the real-pick one is the headline.
- A later version of ours is scored beside the locked one, never in its place. "Our 2.0" to beat is this file.
- One class is about 90 men. It can embarrass a model; it can't prove a small lead. Three classes are read together before anybody says "better", with the range beside the number.
- Nothing is refit, picked or tuned from a class before all three counts are written down.

**The counts, whole (Jan 1 2027, before any is made).** Fable's check of this folder found eight choices left open; whoever scored it in 2028 could have picked the kindest. `score.py` makes them all, and its self-test deals made-up results through it:
- *Our order* is the page's: projected points, then the odds at the third, second and first mark, then the pick.
- *His rivals, always all printed.* **NFL draft order is the headline.** Beside it the rookie-draft ADP of one-quarterback drafts (a man without one stands behind everybody who has one; superflex is printed without a verdict); for Rookies also his points a game when the file was locked; guide A's scores on the men both rate (its file for the classes of 2025 and 2026: sha256 c77241d0b18cd692...; a later list counts only if its hash is added here before that class has played a game).
- *A pair* counts by the points between the two men, and a tie is half right (`rookies_v2/nextup.py`). The range redraws men inside each class and position, 4,000 times: with three classes, redrawing classes says nothing.
- *The words.* "Ahead, shown" when the whole 95% range is above 0 with every class over (three for Prospects, two for Rookies); "behind, shown" the other way; "level: could be luck" between. Before that: no verdict.
- *Odds.* Read between 0.5% and 99.5% (the pages round down, so a printed 0 means under 1%). The draft slot alone: one logistic fit a position and mark on the log of the pick, on the men ours was fit on (Prospects 2011-2023, Rookies 2011-2022), locked in `rivals_2027-01-01.csv`.
- *Results.* `best_two` in `prospects_v3/<pos>_inputs.csv` and the best two of Years 2 to 4 in the rookie files, by the rule for a game and a season that the 2.0 builders use on the day of the January 2027 refit (a game counts when he took a snap). A drafted man who never played has 0. A man of 2027 in the December file whom nobody drafts is left out and counted.

**What was already known on the day it was locked** (Fable, the same check). No result is in the file, but seasons had been played: of Prospects' class of 2025 its first year and 16 weeks of its second; of its class of 2026 16 weeks of the first. Rookies' class of 2025 is scored on a span whose first 16 weeks were over, and its odds are those of the end of his rookie year. Neither model had been fit on any of it, and the forms were fixed before; still, **the class of 2027 is the only clean one**, and it is the one to quote.
**The date** is the day this folder first stood on GitHub, not the day it was written here.

**Hand-set numbers.** The three counts, "three classes", the 0.5% floor and the 4,000 draws are choices, made before any result.

**Where I'd look hardest for my own error.** The odds are the ones on the page that day, from a file with more in it (a man's real points so far, a class's results): `lock.py` copies the name, class, pick, odds and projected points only. Rookies 2.0 for the class of 2026 is two weeks short of the season's end. Names join the ADP, so a man spelled two ways has a blank there.
