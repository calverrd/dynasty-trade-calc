# Results: will he still be there? (Dec 24 2026)

Population: completed rookie drafts of public Sleeper leagues, 8+ teams, 3-6 rounds, started after that year's NFL draft; 6,106 drafts of all kinds frozen at 8:35 a.m.
(sha256 7dcb47caf280503e…), of them rookie drafts used: 2021 159, 2022 267, 2023 638, 2024 746, 2025 836, 2026 910 (at most 700 a class scored). Target: still
undrafted after m more picks. Score: log loss, lower is better, rows averaged in a class, classes alike. [Brackets]: 90% range from resampling drafts within the class. Printouts: `out/`.

| Test | Result | Verdict |
|---|---|---|
| 1. List only, 2021-2024 held out in turn | race 0.360 / 0.408 / 0.360 / 0.358, ghosts 0.429 / 0.458 / 0.428 / 0.420, plain spread 0.414 / 0.429 / 0.393 / 0.392 | beats both in 4 of 4; bins within 3 points |
| 1. The same numbers, once on 2025 | race 0.3597, ghosts 0.4267 (gap -0.0670 [-0.0694, -0.0644]), plain 0.3977 (gap -0.0380 [-0.0416, -0.0349]); bins within 3.3 points | **pass** |
| 1b. Shape M, for the top of the list | lower loss in 4 of 4 (by 0.001 to 0.005), first three places off by 4.5 points against L's 4.2 | **fail** (its own rule), not opened on 2025 |
| 2. A list from before the NFL draft | mid-February 0.481 (s 0.309), mid-March 0.482 (0.223), mid-April 0.449 (0.223); with the draft-day spread 0.557, 0.535, 0.475 | reported: much wider |
| 3. Real drafts mixed in, 2021-2024 held out | 0.308 / 0.319 / 0.285 / 0.292 against the list's 0.360 / 0.404 / 0.359 / 0.358; one to five drafts in hand already help in every class | 4 of 4 |
| 3. The same numbers, once on 2025 | 0.2839 against 0.3593, gap -0.0754 [-0.0804, -0.0706]; bins within 1.5 points | **pass** |
| 3. 2026, real drafts only (680 drafts) | race 0.3133, plain lookup of past drafts 0.3122, gap +0.0012 [-0.0016, +0.0041]; bins within 6 points | **pass** (no worse) |
| 4. Finished by noon that Sunday | 0, 0, 0, 0, 0 and 1 of 159 to 910; started by midnight 32 of 159, 45 of 267, 73 of 638, 91 of 746, 81 of 836, 99 of 910 | next to none finished, 10 to 20% under way |
| 5. Drafts still under way, for those starting that weekend | list 0.430 / 0.550 / 0.439 / 0.453 / 0.453; + finished 0.415 / 0.460 / 0.367 / 0.384 / 0.385; + under way 0.364 / 0.379 / 0.341 / 0.344 / 0.340 | **pass** (5 of 5; all five -0.112 [-0.119, -0.104]) |

**A bug on the page, found after the first review (`lab_gap.py`, `out/gap.txt`).** The averages file leaves out a player almost nobody takes. Test 3 counts him as passed over by every draft; the page read it as
"the drafts say nothing" and left him at his market spot. On the five classes: worse in all five, by 0.0053 to 0.0080 (mean 0.0068), and by 0.011 to 0.033 with 3 to 20 drafts in hand. Fixed: it's back within 0.0006 of test 3.

**Waiting cost.** It treats players' odds as independent; in the race they're a little linked. Against 60,000 runs of the race itself on two real boards: within 2% (QB 2,231 against 2,206 was the furthest off), same order of positions.

**What ships.** Shape L; draft day (a 5.63, s 0.141) and pre-draft numbers fitted on all five classes with a list; real drafts a 9.01, s 0.077, k 1.08, also on five.

**In plain words.** A ranked list is enough for honest odds: when they said 65%, it happened 66 to 68% of the time. They don't pick a different player than "best left goes next" does (the
right side of 50% 84.6% of the time against 84.1%); what they add is how sure to be. Real drafts are much better than any list, and one or two are already worth as much as it.

**Test 5's assumption, checked after the result (`out/live_checks.txt`).** Sleeper doesn't say when a pick was made; the test spreads them evenly. The way the site reads them (a player's usual place
taken from the drafts themselves) gives -0.105. With half as many picks in: -0.075, and better than finished drafts alone in 4 of 5 classes. With a quarter: -0.064, no better than finished drafts alone.

**Limits, and where I'd look hardest for my own error**
1. **The very top from a list alone.** From pick 1, the list's first player lasted past pick 1 35 to 36% of the time in 2021-2024 and the odds said 49 to 53%. A list can't tell a runaway first pick from a toss-up; four classes can't
   teach it. Real drafts fix it. The page says to trust his odds least until there are some, and "early read" until the NFL draft.
2. **The site's list isn't the tested one.** It ranks by market value (before that, by an estimate from the big board). An archive of past weekly market prices exists (NOTES, "Winter"); the check is: rank each class by it on draft day, same numbers, same rows.
3. **Five classes, not thousands of drafts.** Every draft in a class sees the same surprises. The brackets are about drafts and are too narrow for a new class.
4. **2026's real-draft bins** ran up to 6 points low between 10% and 40%: players lasted a little longer than said.
5. **2025 was used** by tests 1, 3 and 5. The first two were opened once each with numbers frozen on 2021-2024.
6. Leagues that draft veterans too, and startups, weren't tested.
