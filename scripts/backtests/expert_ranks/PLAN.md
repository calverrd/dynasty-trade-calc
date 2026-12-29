# Do the experts' dynasty ranks know something our 2.0 models don't? (filed Dec 29 2026, morning, before any score)
The owner, Dec 29: "find ways to make our rookie 2.0 and prospect 2.0 models better ... I want things that actually make our model better."
**Why this one.** Everything tried so far re-counts his stat line or his college line (REGISTER.md). FantasyPros' weekly dynasty ranks by position are about 10 to 60 people's view of him, and carry film, role, health and team. The file (DynastyProcess, public, updated weekly) is on disk from Dec 27 2019 and has never been scored on rookies here. Neon's August price (`neon_ideas`) was a one-season price, known only before Week 1.
**Who:** every drafted QB, RB, WR and TE of the classes below. Matched by FantasyPros id to draft year and pick. Not on the list = one place under the last man listed.
**A data limit:** the file starts in Dec 2019. So five classes, not thirteen. Said now: that is thin, and no pass here is more than a strong lead.
- **Rookies 2.0 (look 1):** classes 2019-2023, at the end of the rookie year: the last list on or before Jan 31 (2019's is of Jan 7 2020: the file skips to Feb 17). Against best two of Years 2-4 (2023: Years 2 and 3). Ours: `rookies_v2/mean_run` at the season's end, held out by class.
- **Prospects 2.0 (look 2):** classes 2020-2023, the last list on or before May 31, about a month after the draft. Against best two of Years 1-3. Ours: `live_on_b2s.csv`'s six marks, held out by class. Reported beside it, no rule: the first list from the Saturday the draft ends to six days later (what a rookie draft that week could use), and the last list before draft day.
- Reported, no rule: Rookies 2.0 after games 4, 8 and 12 (classes 2020-2023; the last list on or before Oct 9, Nov 6, Dec 4).
**Three orders:** ours (six-mark points); the experts' alone; and `half`: his place among his class and position by each, averaged. Nothing is fitted.
**The odds:** `ours again` is one level, one slope on our log-odds at the six marks and the log of his place in his class and position by us, learned on the other classes, four positions together, every rookie counting once. `with experts` adds one number: the log of his rank, measured from the average at his position. Same rows. (Our own place is in there because a trial on made-up outcomes that depend on our odds alone still gained from the experts' rank: it was only bending our odds.) So the difference is the experts' alone.
**The rule, for each look:**
1. Error over the six marks, `with experts` against `ours again`: lower, 97.5% range wholly below 0 (two looks), redrawing class-and-position groups (20, 16).
2. Lower in at least 4 of 5 classes (look 2: 3 of 4).
3. `half` puts more pairs in the right order than ours, and than the experts alone, four positions together. (What we'd ship has to beat its source.)
4. Dealt-out ranks (each man given the rank of another in his class and position, 200 times) do as well in 1 on fewer than 5 in 100.
**If it passes** it goes to the owner as a choice, not a swap: the page is used to find players the market has wrong, and a number with the market inside it will find fewer. A second number beside ours would be the likely form.
**Read before filing:** the file's dates and how many rookies have an id. No outcome beside a rank.
No result of the 2024, 2025 or 2026 class is read: the code drops them before anything is joined.
