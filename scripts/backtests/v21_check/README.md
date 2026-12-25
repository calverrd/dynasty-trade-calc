# Rookies 2.0 v2.1 and Prospects 2.0 v2.1: Gemini's two patches, checked (Dec 25 2026)

Gemini sent a handoff with three patches. Patch 0, the crash, was real and is fixed on its own branch (`beta-board`; NOTES, "The Rookies 2.0 Beta updates itself"). This is about the other two. **Nothing here is on the site, and no 2024-2026 result was read.**

**Verdict: its numbers are right, its headline isn't.** All four positions' season-end numbers on 2011-2023 came out the same to the fourth decimal, and the prospects' within .001. But "genuinely more predictive" rests on tables that were looked at about 23 times (its count: 14 rookie forms, 9 prospect forms).
These are candidates for one filed test, not upgrades.

## Rookies 2.0 (`rookies_v21.diff`), log loss at the hit mark, season end, each class held out
| | live | 2.0 as shipped | availability alone | the patch | patch minus shipped, 2011-2023 | without its best class | 1999-2010 |
|---|---|---|---|---|---|---|---|
| WR (327, 39 hits) | .2012 | .1653 | .1663 | .1658 | +.0005 [-.0078, +.0097] | +.0033 | +.0013, 5 of 12 |
| RB (228, 35) | .2885 | .2919 | .2921 | .2811 | -.0108 [-.0344, +.0030], 5 of 13 | **+.0011** (2012) | -.0102, 11 of 12 |
| TE (118, 13) | .2805 | .2592 | .2605 | .2388 | -.0204 [-.0425, -.0007] | -.0109 | +.0002, 4 of 12 |
| QB (84, 29) | .3970 | .3846 | .3908 | .3713 | -.0133 [-.0348, +.0091] | -.0034 (2012) | -.0176, 9 of 12 |
| QB, answer still open (73, 18) | **.4240** | .4424 | .4496 | .4271 | -.0153 [-.0416, +.0101] | -.0038 | |

- **No part of it helps in both eras.** Availability is the whole gain on 1999-2010 (RB -.0121, QB -.0241; the full patch does no better there) and nothing on 2011-2023 when added to the shipped form by itself (RB +.0002, QB +.0062). The other pieces are the gain on 2011-2023 and add nothing on 1999-2010. Gemini calls availability the durable driver at RB: not on this check.
- **RB is one class.** Without 2012 the gain is gone, and it's better in 5 of 13 classes.
- **The names barely move.** Hits among as many names as there were hits: WR 27 to 26, RB 22 to 22, TE 6 to 7, QB 21 to 22.
- **QB and TE are the ones worth a test.** QB is ahead in both eras, though the older one has only 4 hits. TE is ahead without its best class, on 13 hits.
- **The career number's own test, which Gemini hadn't run, passes with the patch** (career_test.py: all four parts).

## Prospects 2.0 (`prospects_v21.diff`), against the live forms retrained on B2S
- **WR and TE: no.** The same number of hits among the top names on all three splits. WR's gain is -.0012 [-.0035, +.0009], -.0001 without DeVonta Smith; TE's is -.0030, .0000 without Kyle Pitts.
- **RB: maybe.** -.0145 [-.0327, +.0019], 7 of 13 classes, and 22 hits among the top 36 names instead of 19; walk-forward -.0225 [-.0411, -.0061], 7 of 9. On 2005-2010, never trained on, less error (-.0115, 3 of 6; +.0086 without 2005) but a worse order (AUC .896 to .873; 6 of 16 instead of 7). It waits behind prospects_v3's sealed RB exam either way.

## Before either plan is filed
1. **The rookie plan's rule is scored on 2011-2023, which has been seen,** so it can only pass. It needs a rule on the 2024 class, and a margin a no-better model would clear 1 time in 10.
2. **The prospect plan's rule, less error in 2 of 3 classes, is one a no-better model passes about half the time.** The margin it asks for at RB belongs at every position tested. And only 2024 of the three classes is finished in January.
3. **QB fails its own rule** on rookies whose answer is still open (.4271 against the live .4240), so QB stays on the live model there.
4. One class has about 3 hits a position, so January can't settle this by position. All four together, as one look, is the most it can carry.
5. Its numbers N209 to N215 are taken. Next free: N232.
6. `y2_stage2.py`'s this-season part trains at games 4, 8, 12 **and season end** (N32), not only the first three. Whether it runs low late in a season, as the career number did, is still a fair question for January: one look of its own.
7. These looks are in REGISTER.md. The January list doesn't change (the owner's rule for this side project).

## Running it again
Four copies of `data` and `scripts` from main with the `beta-board` fix: `r1a` as is, `r1b` with rookies_v21.diff, `r1c` with rookie availability (`A`) added to both input lists in `paths()`; run `rookies_v2/grade.py` in each. `v_avail.py` is r1c's forms.py. `p2a` with Gemini's Patch 0, `p2b` with prospects_v21.diff on top.
Then `python3 <script> BASE`. out.txt is what they printed.

**Where I'd look hardest for my own error:** (1) availability alone was added to the shipped form. Gemini's .0049 at RB had the tighter fit (`C_GO` 0.3) in it too; it says so and agrees this is the cleaner test (Dec 25). (2) 1999-2010 uses the pick for draft-day odds, and my numbers there differ from Gemini's by about .001 to .007, so its setup wasn't quite this one. (3) "Without its best class" is a harsh test by design: it takes the best one out and leaves the worst in.
