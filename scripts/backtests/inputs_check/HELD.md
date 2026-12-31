# January's mended inputs, built ahead (branch `inputs-mended`, on `take-it`)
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

## In January, in this order (about 70 seconds without the downloads)
After step 3's one-time tests, which need the inputs as they are now, and with `lcs`, `DONE` and `SHUT` moved (JANUARY_PLAN step 5, item 1):
1. `scripts/predraft/build.py` and the live prospect files (the new count for the class of 2027)
2. `prospects_v3/wr_build_inputs.py`, `pos_build_inputs.py`, `qb_build_inputs.py` (they need `snaps_<year>.csv` from 2013 as well now)
3. `prospects_v3/live_on_b2s.py`, `order.py`, `make_beta_json.py`
4. `rookies_v2/build.py`, `season.py`, `nextup.py --years`, `grade.py`, `ladder.py`, `ahead.py`, `current.py`, `make_beta_json.py` (through `refresh.py`, whose stamp it asks for)
5. `prospects_v3/export_fit.py`, `draft_list`, `order_export`, the page tests

## Where I'd look hardest for my own error
1. **On the copy, step 2 wasn't run:** the college files of 2004-2026 aren't all on this Mac. The result columns were put into the inputs files by the new `season_ppg` instead, and the birthdays' override has only been checked by name.
2. `college_seasons` in mended.py is a second writing of the lab's count. They agree on 32 of 32, all of one class.
3. A game with a snap is one from 2013 on; 2011 and 2012 have no snap file here and keep any stat line, so those two seasons are counted by another rule.
4. `beta_confirm/` (the second build) and `y24_update/build.py`'s check still count games the old way and will stop. That is meant: a second build is the checker's to write.
5. The Rookies model's own evidence count (`n`) still takes a stat line, a snap or a healthy day off, as it was fit. Only results and what the page prints have moved.
