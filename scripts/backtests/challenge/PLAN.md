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

**Hand-set numbers.** The three counts and "three classes" are choices, made before any result.

**Where I'd look hardest for my own error.** The odds are the ones on the page that day, from a file with more in it (a man's real points so far, a class's results): `lock.py` copies the name, class, pick, odds and projected points only. Rookies 2.0 for the class of 2026 is two weeks short of the season's end. Names join the ADP, so a man spelled two ways has a blank there.
