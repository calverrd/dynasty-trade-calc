# Audit of the Dec 25 findings (branch `fable-dec25-findings`, 4ea01bf)

Claude, Dec 25 2026, at the owner's request. Classes through 2023 only; no 2024-2026 result was read. Every number is a full-sample point difference in log loss (lower is better), each draft class held out, unless it says otherwise.
Brackets are 90% ranges from redrawing whole classes. Nothing here changes a model or the site.

## Verdicts
| Idea | Verdict | Why |
|---|---|---|
| QB: completion % (3-year z) + starts, draft day | **File it, with the marks changed** | Reproduces (-0.0401) and beats luck even counting the search: 2 of 200 shuffled searches did as well. But it lives at 17 to 21 points only: 14+ +0.0022, 16+ -0.0006, 22+ -0.0008, 24+ +0.0092 |
| QB: recent games count more (Rookies 2.0) | **File it, pulled toward the odds** | -0.0272 pulled (lam 0.2), walk-forward -0.0514. The quarterback's own games in random order did as well 1 time in 100 |
| TE: recent games count more (Rookies 2.0) | **File it, pulled; weak** | -0.0187 pulled (lam 0.15) [-0.0441, +0.0045]. Random order: 3 of 100. Without its best three players +0.0016; 13 hits |
| QB: the two stacked | **Don't file as one** | -0.0604, but its own printout has it +0.0302 on 2005-2010, which the brief leaves out. File the parts |
| QB: starts alone | **Drop** | 112 of 200 shuffled searches found something as good |
| TE: `ryd_adj` / `prog_te_10y` / both | **Drop** | 113, 105 and 42 of 200 shuffled searches did as well. 14 hits |
| RB: `wyd_car` | **Drop** | 114 of 200. Of the "-0.0118" binary version, -0.0077 is the change of form, which lost on 2005-2010 (+0.0129) |
| WR: `tm_2yr_pos` | **Drop** | 22 of 200 against only 9 forms (the real search was several times larger), and it reversed on 2005-2010 (+0.0103) |
| Usage Score C0, C1, C2 | **Agree: closed** | The bar was frozen and missed. Not re-tried |
| Weather wording (PR #2) | **Merged** | All three claims checked on the tab's own data (NOTES) |

## Faults found
1. **The rookies lab's walk-forward isn't one.** `draft_day_simple()` gives each class odds fit on every other class, later ones and the class being tested included, and `eval_fn` uses those odds for its walk-forward too. Refit the right way
   (odds only from the training classes; `rk.py`), the results hold: QB recency -0.0342 -> -0.0340, walk-forward -0.0366 -> -0.0304. A real fault that didn't decide anything. Use `forms.held()`, which was built for this.
2. **The rookies shuffle test asks the wrong question.** It hands one player another player's scoring, so beating it shows that scoring matters, not that recent scoring matters more. The fair one shuffles the order of a player's own games
   (`order.py`). Both recency ideas pass it.
3. **`cmp_z_p3` mixes two scales.** With under 15 earlier QBs it falls back to the raw percentage, which sits beside z-scores. It touches 2005 and 2006 only, so only the older-classes check. On the classes with a real z it is worse than reported:
   16+ +0.0110 (not +0.0068), 20+ +0.0299 (not +0.0173). No future data gets into it.
4. **The completion % form failed the lab's own filter** (older classes) in rounds 1 and 2 and was carried forward. That may be right, 2005-2010 has 2 hits at 20+, but the brief should say so.
5. **A shuffle test for one form doesn't cover a search of 60.** "0 of 100" is under 1 in 100, not p = 0.00.
6. **The QB comparison is against a model the tab doesn't show.** Where the answer is open (73 of 84 quarterbacks) the Rookies 2.0 tab shows the live page's model. There: lab base 0.4424, live model 0.4385 (rebuilt here with the lab's simple odds, so not the page's exact number),
   recency 0.4033. The lead over the live model is the one that counts.
7. **Recency hurts running backs** (+0.0067 to +0.0144 in the lab's own table) and does nothing for receivers. A real effect at two positions and a loss at a third is a reason for care.

**Correction, Dec 25, 8:40 p.m.:** the live model in fault 6 was rebuilt too simply (season-end rows only, simple odds), so 0.4385 against 0.4033 is wrong. With `grade.py`'s own live model and the site's odds (`open_answers.py`), on the 73 quarterbacks
whose answer is open: live 0.4240, new model 0.4424, new model with recency (0.15) 0.4129. The lead is -0.0110 [-0.0799, +0.0510], 7 of 13, and +0.0255 without its best three. Recency improves the new model; it doesn't clearly beat the live one.

## The brief's four questions
1. **Shrinking the recency average:** it keeps the gain and makes it sturdier. QB lam 0.2: -0.0340 without the pull, -0.0272 with it, walk-forward -0.0304 and -0.0514. TE lam 0.1: -0.0104 and -0.0157. A third of the QB gain without the pull came from dropping the pull,
   not from recency (lam 0: -0.0091). **Use the pull and one number for both, lam 0.15** (a game's weight halves about every 4.6 games): QB -0.0256, TE -0.0187. It is the middle of the grid, not the best cell. Untested: counting the weighted games, not all of them, in the pull.
2. **Leakage in `cmp_z_p3`:** none from the future. See fault 3. The 2024-2027 inputs do need the same table.
3. **Multiple testing:** see the table. TE and RB don't survive it.
4. **PR #2:** merged.

## Before anything is filed for January
- **Three looks, no more:** QB completion % (+ starts), QB recency, TE recency. Each with its margin and pass rule written first, against the live model.
- **Grade QB on all its marks, not 20+ alone.** The January exam already averages them, and at 16+ this idea is worth nothing.
- **2024 is the only class with three seasons.** 2025 and 2026 have two and one, so "best two seasons" can't be graded in full. The exam's own simulation puts QB noise near .009 on 35 players: it can stop these ideas, not prove them.
- **Nobody is blind on the 2024 quarterbacks.** How that class turned out is common knowledge, and completion % was picked after it. Treat a pass on that class as weak, and wait for the 2027 grading before a model changes.
- **The locked odds and the exam rule don't change.** These would be new entries with their own plan.

## Where I'd look hardest for my own error
- The counted search here is 31 QB forms, 28 TE, 28 RB and 9 WR, built from the repo's input files. The real one was larger, so the luck counts above are kind to the ideas, QB's included.
- The shuffles keep a class together but break the link between college numbers and draft slot, as the lab's did.
- The rookie re-run uses the lab's simple draft-day odds, not the site's.
- WR's nine forms include one built from results (`best_one`) that slipped into the list. It is scrambled in every shuffle, so it doesn't help the idea, but it shouldn't be there.
- I didn't re-run the usage lab: its data file isn't in the bundle. I read its code and found no future data in it.

`qb.py`, `sel2.py` (the search), `rk.py`, `order.py`; `pro.py` holds the shared fit. Paths point at a scratch copy of the repo's inputs.
