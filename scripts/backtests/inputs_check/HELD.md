# January's mended inputs, built ahead (branch `inputs-mended`, on `take-it`; the rebuild itself on `step-five`, on top)
Dec 31 2026. Everything README.md here and the labs J107 to J109 say to mend, as code, so that January is one rebuild. **Nothing is live and no data file is changed on this branch.** The checker hasn't read it.

| What | Where |
|---|---|
| The facts, each with its source: 11 fullbacks, 8 Combine flags, 5 catch shares, 11 birthdays, 2 more nicknames | `scripts/predraft/mended.py` |
| Receivers' college seasons, counted right (J107). Classes to 2026 read them from `wr_inputs.csv`; a class on the mock boards gets them from the live builder | `prospects_v3/live_on_b2s.py` `frame`, `scripts/predraft/wr_model.py` |
| Backs: the flags (J108), the shares, fullbacks out (J109) | `prospects_v3/live_on_b2s.py` `frame`, `rookies_v2/build.py` |
| Nicknames, for backs' and tight ends' college shares | `scripts/predraft/rbte_model.py` |
| **A game is an offensive snap** (the owner, Dec 21), for backs, receivers and tight ends: in every season's result, both models, and in the points a game the Rookies page prints | `wr_build_inputs.py` `season_ppg` (`pos_build_inputs.py` uses it), `rookies_v2/build.py`, `nextup.py --years`, `make_beta_json.py` (a new field, `pl`: games played) |
| The page's words ("A game counts once he plays a snap.") and both pages' tests | `rookies-beta.html`, `tests/site/check_rookies_beta.mjs`, `check_prospects_beta.mjs` |

## Tried on a copy, start to finish
On the raw files kept here, the league's to Week 15 of 2026. Classes of 2024 to 2026 stay blank as they are now.
- `python3 scripts/predraft/check_mended.py`: 15 of 15.
- **The old builder on these files gives the repo's result columns to the digit** (1,273 rookies of 2011-2026), so what follows is the change and nothing else.
- **Results:** the average of the best two moves by half a point or more for 64 of 414 receivers, 26 of 283 backs and 59 of 183 tight ends, as `label.py` said; **no hit changes** at 14+ (tight ends 12+). One career mark does: Zac Stacy's best season is 13.1, not 14.1. Quarterbacks don't change.
- **The class of 2027, from this season's college files:** the live builder's new count agrees with the lab's on all 32 receivers the lab has. Three ranked ones change (Reed Harris, Deuce Alexander, Anthony Evans III) and four unranked; the four backs with a nickname get a share.
- **Both 2.0 models, rebuilt:** receivers' error at 14+ 0.2519 to 0.2455 (that is J107 again, not a new result). For classes from 2025 on, 30 of 101 receivers change tier on Prospects 2.0, 4 of 58 backs, nobody else. Backs' errors read higher than before because eleven easy misses, the fullbacks, are out of the count.
- **The receivers' list is 0.4 ahead of draft order (84.6% of pairs against 84.2, 95% -0.65 to +1.38), where the page says 0.9 and clear.** `short_career/PLAN.md`, last section. The page reads that from `order.json`, so its words have to follow.
- Page tests on the rebuilt data: Rookies 417 of 417; Prospects' file and tab checks 114 of 114.

## The rebuild, practised (Dec 31, branch `step-five`)
Both models built again as January will, on made-up data: the class of 2024's second year was other men's, dealt at random, and so was the rest of the 2026 season. No result of a shut class was read. What came of it:
1. **The dates were typed into ten files.** They are in one now, `scripts/predraft/seasons.py`; both pages' tests read it too, and `tests/proj/test_refit.py` fails when a builder has a year typed in again.
2. **It would have stopped at `export_fit.py`.** Prospects 2.0 copied three things from the original model's files: receivers' and tight ends' "any year" odds, everybody's projected B2S, and quarterbacks' odds. So the college seasons counted right (J107) never reached a receiver's "any year" odds, and nothing copied would have learned from the class of 2024.
   All three are 2.0's own fits now, in the same forms (`live_on_b2s.py`). On today's files: receivers' "any year" moves by up to 25 points (Marquise Brown 40 to 65, whose seasons the original miscounts), tight ends' by up to 5, projections by up to 1.5 (Kenneth Gainwell, whose share of the catches was wrong), quarterbacks' odds by 0.2 at most. Nothing else on either page changes.
   On the classes held out, "any year" own against copied: receivers' error 0.355 to 0.347 (95% range of the difference -0.019 to +0.004), said 73.6 of the 74 who did, was 65.7; tight ends' 0.333 to 0.331. **A description, not a test: it was read after the change was made, and nothing was chosen by it.**
3. **The page said "The  class is closed until after this season." with no class in it,** once none is. Mended, and the note under the Rookies list works out which classes are waiting.
4. **Odds were saved to three decimals, then rounded down for the page.** A 3.29959 saved as 3.3 showed 3.3 where the add-a-prospect box had 3.2. Six decimals now.
5. **The box can tell a new list from old weights.** It went by a version that was a date typed in; now it is worked out from the rows. Run `export_fit.py` after `make_beta_json.py`, or the box says nothing.
6. **The draft list** had 2023 and 2025 typed in, so it would have left the new season out without a word, and `draft_list_v2/record.py` stopped dead: the fullbacks are in its price file and out of the odds now (J109). It goes by `seasons.py` too, and `refit.py` builds it last. With today's odds in, the new code gives its record to the digit and its fixtures byte for byte;
   12 of the file's 504 rows differ by a point or two in 500 from the file on the site, the old code's own drift since Dec 24. **With the mended inputs the list is as good as it was:** on real rookie prices, classes 2011-2023, 7.9% ahead of drafting by the price in superflex (it was 7.9%) and 6.6% in one QB (6.3%). The frozen record that January's exam goes by (`out/history.json`, `locked_2024.csv`) is never written again.
On today's dates the new code gives Rookies 2.0 to the digit, and the page tests all pass (Rookies 417, Prospects 1,404, the box 58). On January's they pass but for four that can't on made-up data: three hold its games against the live rookie file, which is real, and one holds the tight ends' words against made-up results. **That last one can fail in January too, and then the words have to change:** "about the same order as draft slot" needs the two within 0.02.

## In January
JANUARY_PLAN step 5, item 1. By hand, before it: `scripts/predraft/build.py` and the live prospect files (the new count for the class of 2027), and the three `*_build_inputs.py` when the college files are on hand (new nicknames and birthdays reach the inputs only through them; `refit.py` fills in results alone). After it: the page tests.

## Where I'd look hardest for my own error
1. **On the copy, step 2 wasn't run:** the college files of 2004-2026 aren't all on this Mac. The result columns were put into the inputs files by the new `season_ppg` instead, and the birthdays' override has only been checked by name.
2. `college_seasons` in mended.py is a second writing of the lab's count. They agree on 32 of 32, all of one class.
3. A game with a snap is one from 2013 on; 2011 and 2012 have no snap file here and keep any stat line, so those two seasons are counted by another rule.
4. `beta_confirm/` (the second build) and `y24_update/build.py`'s check still count games the old way and will stop. That is meant: a second build is the checker's to write.
5. The Rookies model's own evidence count (`n`) still takes a stat line, a snap or a healthy day off, as it was fit. Only results and what the page prints have moved.
