# Review of `staging/jan-preview` (1185acc)

Claude, Dec 25 2026. Classes through 2023 only; no 2024-2026 result was read. Log loss, lower is better. Brackets are 90% ranges from redrawing whole classes.

## Verdict
| Piece | Verdict |
|---|---|
| QB completion % + starts | **Take it off both Beta tabs** |
| QB recency (0.15) | **Keep the code, but keep showing the live model.** It improves the new model; it doesn't clearly beat the one on the page |
| TE recency (0.15) | **Keep on staging, with the caveat** |
| League fixes (PR #3) | Separate question, not a model change. I read the changes and found no fault; the League page check passes (35 of 35). GitHub has run no checks on it |
| Anything else to `main` | **Not before Week 18 ends (Jan 10)** |

## Your five questions
**1. Nested odds and the pull: yes to both.** `nested_prior` leaves out the held-out class and each row's own class, and walk-forward uses earlier classes only. `pts_rec` is the same number as my `rk.py`: the recency average times games, through the same `shown()`. It gives the same -0.0256 and -0.0187.

**2. The shuffle is fair.** Games, boxes and season totals stay put and only the order moves. Two notes:
- Count the real run too: 3 of 201 (p = .015) for QB, 5 of 201 (p = .025) for TE.
- It shows order matters. It doesn't cover having picked 0.15 on these same classes.

**3. Completion %: I agree, take it off.** The strongest reason isn't in your list: **all 11 quarterbacks on the 2027 board have no completion % and no starts in the inputs.** The fit fills both with the middle value, so each one is treated as average and nothing says so.
Their odds still move (Drew Mestemaker 39.6 to 41.6 with his pick also moving, CJ Carr 24.0 to 20.6), with no completion data behind it. Add the six-mark average (-0.0098 [-0.0356, +0.0179], +0.0006 without its best three) and 2005-2010, and it isn't ready to show.

**4. Yes, use grade.py's R, and on QB count only rookies whose answer is still open.** That is Amendment 2's rule. I ran the branch's own `grade.py` parts with each change on its own:

| QB 20+, season end | All 84 | Open answers, 73 |
|---|---|---|
| Live page's model (R), live odds | 0.3970 | **0.4240** |
| New model, no recency | 0.3846 | 0.4424 |
| New model + recency | 0.3590 | **0.4129** |
| New model + recency + completion | 0.3295 | 0.3790 |
| R on completion odds | 0.3658 | 0.3939 |

- **Recency against R, open answers: -0.0110 [-0.0799, +0.0510], 7 of 13 classes, +0.0255 without its best three.** Games 4-15: -0.0086 [-0.0519, +0.0310]. Across all marks it does lead.
- It passes the filed rule by the letter (less error at both points), but any lead passes a no-better model about 4 times in 10. That is too thin to undo the owner's Dec 22 call.
- 0.3658 is R with completion % in its odds. With completion % off, the number to beat is 0.3970, or 0.4240 on open answers.
- TE against R: -0.0439 [-0.0897, +0.0003], 8 of 11. Recency's own part is -0.0226 [-0.0544, +0.0065], 5 of 11, and only -0.0027 during the season.

**5. Yes, leave projected points on pick and rushing share.** With completion % and starts added, the average miss goes from 5.08 to 4.97 points, -0.11 [-0.29, +0.06]: not clear. It also keeps the 2027 board off missing data. If completion % ever comes back, odds and projection should use the same inputs.

## Faults to fix
1. **The "vs live R" lines print the wrong walk-forward.** `report(..., ref=P_R, ref_wf=P_base_wf)` compares with the lab's base, so -0.0445, -0.0283 and -0.0900 there aren't against the live model. Grade R walk-forward too, or drop the column.
2. **`AMENDED = {}` undoes an owner decision.** Put `{"QB": "live"}` back, and `SHOWS["QB"] = "live"`.
3. **Three page checks fail because of this branch:** "QB: all rows carry the live file's odds" (Prospects 2.0), and "all 174 rows carry the lab's own numbers" and the draft-day AUC (Rookies 2.0). Taking completion % off and QB back to live should clear them; run them again.
4. **0.15 has no row in NUMBERS.md and no comment where it is set,** and PLAN.md has no amendment for it (CLAUDE.md rules 6 and 10).
5. **Missing inputs should stop the build or be marked,** not be filled in silently.

## For January
File QB recency and TE recency with a margin set first, against R, on open answers. File completion % only once the board has the data for it, graded on every mark.

## Where I'd look hardest for my own error
- **A correction to my audit (`dec25_audit`).** I rebuilt the live model with simple odds and season-end rows only: 0.4385 against 0.4033, which made recency look .035 better than the live model. With the real R the lead is .011. Fault 4 in your list applied to me as well.
- 73 open quarterbacks with 18 hits is small. The ranges are wide enough to hide a real gain or a real loss.
- I didn't re-run `current.py` or rebuild the JSON files, and I didn't test this season's rows.
