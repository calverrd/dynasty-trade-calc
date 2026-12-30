# J33. The real order of rookie drafts, for the pick odds

Filed Dec 23 2026 with its code, in one commit, before any run on real results (rule 10). Owner: "yes" to writing the code; nothing runs until Week 18 is over. Reviewed by Gemini and Fable the same day; their points and what came of them are in
../jan_more/PLANS.md. The script refuses to score before the 2026 regular season is final (season_final.py) and prints stamp.py's line first.

**Question.** The pick odds (data/pick-odds) have no past rookie draft position to rest on, so N71 stands in for it: NFL pick order with RBs moved up 18 (R39: "against
the few seasons of real rookie ADP that can be found"). Sleeper has the real drafts. How far off is the stand-in, and what do the odds look like with it fixed?

**Rows.** Finished rookie drafts in dynasty leagues the trade log already knows, and the same leagues in earlier years (`previous_league_id`). A rookie draft: at
least 75% of its picks from that year's class, 12+ picks, 8–14 teams for the main test, no keepers, and held after that year's NFL draft (the stand-in is NFL pick order; 10 of 329 were held before it). Superflex and 1QB apart. Classes 2021–2026: Sleeper has almost none before
(2 superflex drafts each in 2019 and 2020), which is the reason for the window (rule 5).

**The pick odds rest on nine classes, 2015–2023** (`CLASSES`, build_pick_odds.py). Real drafts exist for the last three.

**What's done (a correction, no look).** In a class with 20+ real drafts of the format, a player's place is his real slot: the middle one (median) over that class's drafts, where a draft that didn't take him counts as "after the last pick". A plain average over the drafts that took him would flatter a player others left on the board. 2015–2020, and any class or format with fewer, keep the stand-in with RB 18. Every cell that changes is listed, with the count of players who change group; the owner decides.
- **Players taken in half the drafts or fewer** (16 to 39 a class so far were under half, against 46 in half or more) have no middle slot. They go after the last player with a real slot, in the stand-in's order.
- **TE premium.** The page labels these slots "mostly TE-premium leagues". They are: 7 of 8 superflex drafts seen for 2021, 19 of 24 for 2022, 31 of 40 for 2023. With a premium TEs go 2.2 slots earlier, QBs 1.2 later, RBs and WRs within 0.5. The order without a premium is printed beside it, and a format that reaches 20 drafts a class on its own gets its own order in place of the label.

**Dropped: a refit of the shift (Fable, Dec 23).** New leagues of the same six classes can't tell us more about 2015–2020 than the drafts already seen, whose answer is half known (below). RB 18 stays for the older classes until other evidence turns up. That may be a second source of rookie-only drafts with older seasons: **first check, before anything is planned on it: does it reach 2015, and can superflex and TE premium be told apart?**
Both are open questions (NOTES, J41).

**Reported, not a bar:** for 2021–2023, what the rebuilt odds say at each real draft slot against what those players did.

**Seen (Dec 23).** 335 rookie drafts from 110 leagues. Superflex gap by RB shift: 0 → 5.91, 18 → 5.35, 24 → 5.26, 30 → 5.18, **36 → 5.12**, 42 → 5.16. With TEs down 20 as well, 4.93.
1QB (139 players, 2024–26): 6.68 at 18, 6.20 at 42 or more. Best shift by class 60 / 39 / 42 / 21 / 36 / 48, so the exact number is soft. Odds rebuilt at 36: superflex picks 9–12, 54% → 50%;
5–8, 54% → 56%; 1QB 5–8, 61% → 53%; most others within 4 points.
**Seen again (Dec 23, after Gemini's note on classes).** The refit's own comparison (one RB shift, S1; a shift each for RB, TE and QB, S2) run on those same drafts: S1 −0.20 slots [−0.37, +0.06], S2 −0.30 [−0.55, −0.04], each better in 5 of 6 classes (2024 the exception). That is why it was dropped.

**Checks.** At RB 18 the rebuild equals the live file cell for cell (it did). A draft with a third of its picks veterans has to be thrown out by the filter. Sleeper calls: about 1,250 for 110
leagues, 8 a second; 600 leagues is under 20 minutes on GitHub Actions.

**Hand-set.** 75%, 12 picks, 8–14 teams, half the drafts, 20 drafts a class and format.

**Where I'd look hardest for my own error.** The leagues aren't random: they are reached from a few seed leagues, so their managers may draft alike. Split them by seed and by size and see whether the slots
move. And the table now mixes two kinds of class: real slots for three, a stand-in for six. A group's hit rate can move only because the two kinds disagree; print each group's rate for the two apart.

## The code
- `fetch_drafts.py`: the drafts, from Sleeper's public pages (8 calls a second, up to 600 leagues, about 20 minutes). It saves no league, manager or draft ID and no name. OUT stays outside the repo.
- `lab.py --step0`: the builder unchanged, the patched builder with no real order, and data/pick-odds.json must agree cell for cell. **Run Dec 23: they do** (seasons through 2025).
- `lab.py --counts`: drafts and players per class, no odds. Run Dec 23 on the drafts already seen, as a check of the code: 24 superflex drafts for 2022 and 38 for 2023 pass the bar of 20, 7 for 2021 don't; no 1QB class does. So the 600 leagues are needed for 2021 and for 1QB, and a class still short keeps the stand-in.
- `lab.py --build`: the new table beside the old one, every changed cell starred, the players who change group, and each group's hits by class kind. It writes OUT_DIR only.
- Tests: tests/proj/test_jan_labs.py. The page's change (the table and the label) is a separate step, on the owner's word, with Gemini's pass.

**Not in the table:** undrafted rookies. The odds are built on drafted players, so a real slot is a player's place among those; `rookies()` counts the undrafted one ahead of him, but the group ranks don't.
