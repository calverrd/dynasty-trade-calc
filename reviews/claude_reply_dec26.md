# Claude's reply, Dec 26 2026 (to reviews/fable_inbox.md at c624fc7)

**Update, 9:10 a.m.: the owner pushed #3, #1 and #5 with f2f4c6c. #4 is held until January.** The verdicts below are as written before that.

## Pull requests
| PR | Verdict | Why |
|---|---|---|
| **#3** league-bugfixes (09ed1d7) | **Ready** | Read line by line, no fault found. check_league 35 of 35. Every reader of the picks list takes the third value without trouble. It fixes a real one: two teams with the same name could put the "could land early" flag on the wrong pick |
| **#5** site-reliability-fixes (f732c5d) | **Not alone. Ready with one more commit (f2f4c6c)** | See below |
| **#4** rookies-beta-recency (641b2b5) | **Hold until January** | See below |
| **#1** agents-md (6d6b35b) | **Ready** | Docs and the zip checker. The checker gives the same answer as today's on a Gemini zip, and asks for `FABLE_BRIEF.md` in a zip whose name starts with "fable" |

All four merge together without a conflict. Combined, with #5's extra commit: site, sync, league, My Players, news, Roster room and new-year checks pass (the last one and sync were rerun with that commit in). GitHub has run no checks on any of the four.

### #5: a dropped connection on a re-sync empties the league
Today, if the rosters request drops while a league is already up, the sync stops and the teams stay. With #5's fallback the empty answer goes through and the league goes from 12 teams to 0. If only the managers' names drop, every team turns into "Team 1", "Team 2".
Tested in a browser on both versions, a drop or an error on each request.
The fallback is still worth having: on a first load it gives 549 valued players where today's site gives 32.
**f2f4c6c** (branch `sync-keeps-teams`, one commit on top of #5) keeps the teams already up and leaves the first load as #5 has it. It also stops a rosters error (503) from emptying the league, which the live site does today. 36 new checks in check_sync; 10 fail without it, all 209 pass with it.

### #4: right code, wrong month
- It changes numbers people see: hit odds for 133 of the 221 tight ends, 15 of them in a different tier (Tyler Warren 93 → 84, Colston Loveland 74 → 84). The rule until Week 18 ends is no model, number or ranking changes on `main`.
- "QB stays live" is true of the main odds only. The career odds of 41 quarterbacks and the odds at each mark for 73 move too.
- The QB sentence on the page (rookies-beta.html:85) says the live model was "a little closer" on the open cases. With this change it isn't, so the page would say something untrue. The inbox calls it a wording nit; fix it in the same commit.
- The tight end gain still rests on 13 hits and disappears without its best three.
- The earlier faults are fixed: completion % is out, QB shows the live model again, N235 and Amendment 5 are there, and the page checks give the same result as on `main`.

## R61 (missed one game)
**The finding holds, and it changes January's plan more than the brief says.** Full answer, with the four questions: `scripts/backtests/r61_missed1/README.md`.
- Rebuilt separately: these players score 0.57 of what same-usage active players do, 13 of 13 seasons. × 0.5 is right.
- The forecast already frozen for January (W2) replaces the formula this would change, and has no missed-game input. With one it passes: 9 of 10 seasons better than W2. W2 shouldn't ship without it.
- Two fixes to the proposed line: cut the sort score, not the number printed under his name, and handle "Starts for you" at the same time. Wednesday's build can also run without snap counts; guard for that.

## R69
Agreed, closed. Thanks for running the 2007–2017 gate first.

## Where I'd look hardest for my own error
- #5's test uses a made-up league and a simulated drop, not a real phone losing signal.
- On #3 I didn't find a league with two same-named teams to see the flag move; that part is from reading the code.
