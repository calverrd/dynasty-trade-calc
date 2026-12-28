# J67: does `last_snap` still earn its place? January's check (filed Dec 28 2026 with its code, before any 2026 row is read for it)

Owner, Dec 28: "Keep it for now and we'll check it again in January", then "write the J67 pass rule and have Fable check it". Builder: Opus 5.6. Checker: Fable 5.2, before the run.

## What it is
`last_snap`: his snap share in his last game with a stat line this season. It goes into our own model and into the correction on top (weekly_dec25's form D). One candidate. Nothing about it is tuned here.

## What is known already
Squared error against the page's number, lower is better, full PPR, player-games Sleeper projected and who were on the field:
- Dec 25, before the expert ranks were in: 2018-2025 -0.036 [98.75% -0.058, -0.015], 8 of 8 seasons.
- **On the page's form (ranks in), 2022-2025, 23,144 player-games: -0.0123 [95% -0.030, +0.004]**, 3 of 4 seasons, most of it 2023 (-0.044). The ranks take away 0.018 of what it had (r2_last2/out/why.txt).
- So 2022-2025 is used up: seen three times. **2026 is the fair part.** No run of ours has scored `last_snap` on any 2026 week. Gemini's own runs of Dec 25 included 2026 Weeks 1-15; it gave us no 2026 figure for `last_snap`, so I
  can't rule out that it saw one. The idea was chosen before Dec 25 on 2022-2025, and Weeks 16-18 were not played then.

## Rows, seasons, form
- **2022-2026, 5 seasons,** each by fits on earlier ones. Not from 2011: Sleeper's archived numbers start in 2018, the ranks archive in 2020, and the correction needs seasons before it to learn from. Our own model inside it is fit from 2013 (snap counts).
- 2026 is all of Weeks 1-18. Weeks 16-18 alone are printed, report only: three weeks can't show a gain this small.
- **Both sides are built from the same downloads by the same code:** today's form, and the same with `last_snap`. If January's bug fixes (J30, J39, J42) are in the builder by then, they are in both. ESPN (J24) comes after and is in neither.

## Rules: all four, or J67 is closed for good. 1 look, scored in 2027
1. **2026 by itself:** at least 0.02 lower (the unrounded difference).
2. **All five seasons:** lower, with the 95% range wholly below 0 (the wider of player and season-week clusters). The run's own draw decides: its upper end moves by about 0.001 from draw to draw, and there is no second draw.
3. **No position worse** over the five seasons with its 95% range wholly above 0.
4. **Bias-matched miss not higher, start / sit pairs not lower,** over the five seasons.

Pass: it goes into January's refit. Fail: closed, no re-run, no second form (the correction-only form C included). Either way nothing on the site changes from this run.

## Why these bars
- **0.02** is JANUARY_PROCESS section 14's yardstick 3: a hand-set judgement, not tested. NUMBERS N238.
- **Put on 2026 alone, not on the five-season average.** Four of the five seasons are known, so on the average 2026 would have to come in at -0.051; the best season so far is -0.044. If the true gain is the -0.012 measured, that passes 1 time
  in 100: a check in name only (out/power.txt).
- **As written,** 2026 needs about -0.023, because rule 2 is a little harder than rule 1 on today's data. What that lets in and keeps out, by rules 1 and 2 (rules 3 and 4 can only lower these):
  - **wrong passes:** an input with no gain at all passes about 1 time in 11; one worth the -0.012 measured, which yardstick 3 calls too small to matter, about 1 time in 4;
  - a true gain of exactly 0.02 is close to a coin flip (43%); a true 0.03 passes about 2 times in 3.
- **The middle option, for the owner** (the checker's): 2026 alone with its own 95% range below 0. That needs about -0.034; no gain passes 2.5% of the time, -0.012 10%, -0.030 41% (out/power.txt). The checker would keep the rule as written.
- **Rule 1 is not just rule 2 again:** the seen seasons move when the data is downloaded again (-0.041 on Dec 25 and -0.031 on Dec 28, both without ranks). If they move in its favour, rule 1 still asks 2026 for the full 0.02.
- **What this lets through:** a pass can leave the five-season average near -0.015, under yardstick 3. That is softer than the bar R2 was closed on (0.02 on its eight-season average). R2 would have failed rule 2 here as well: on the page's form,
  2022-2025, -0.0128 [-0.0315, +0.0059]. That is the same size as J67's -0.0123: R2 was closed and J67 gets a look at 2026 because the owner chose so. The other reasons to allow it: 2026 is the only season not already looked at, and the refit happens anyway. **The owner can ask for the strict bar instead; that is the same as dropping J67 now.**

## When, and how
After Week 18 is final and the downloads are refreshed, before the mix refit. In a new LAB_DIR and RAW_DIR, not the hand-cut ones in ~/dec22_* (new folders have no Week 15 cut; none of the scripts makes one):

    export RAW_DIR=<new> LAB_DIR=<new> J67_DIR=<new> REPO=<main's checkout> SL=<a folder with main's scripts/backtests/stack_lab and role_v3 scripts> PYTHONPATH=$SL
    # main's stack_lab/README.md (stack_lab is not on this branch): fetch.py, dump_frame.py, run_base.py, xframe.py, join.py, build_stack.py, ecr.py; rosters, then dec24_day/wk_module.py build. It writes tc_rows.pkl, then compares it with wkfeat.pkl:
    # with no such file it should stop there, after the write (read by the checker, not run)
    python3 j67.py selftest; python3 j67.py ours; python3 j67.py score      # score writes out/run.txt once and won't run again

It stops, and scores nothing, if 2026 is not whole: not 272 games, a game with no score, a team with no rows in a week it played, team inputs missing on more rows than any seen season, or any week under these floors (NUMBERS N239):
| Each week | Floor | Lowest whole week, 2022-2025 | 2026 Weeks 1-15 (coverage only) |
|---|---|---|---|
| Rows with a rank, Weeks 2-17 | 50% | 74% (2024's Weeks 2-3 had none) | 68% |
| Rows with `last_snap`, Weeks 2-18 | 80% | 84% | 85% |
| Rows with a number of ours | 80% | 83% | 86% |
| Rows a team | 9 | 10.1 | 10.8 |
| The same three shares **within each position** | 50% | ranks 73% (WR), `last_snap` 73% (TE), ours 76% (TE) | 66% (RB), 78% (TE), 83% (WR) |

This catches files that are missing, by week or by position. It does not catch thinning: 30% of one week's ranks lost still gets through. A cancelled game (2022 had one) also stops it: then the owner decides, and `GAMES` is not edited quietly.

If the ranks can't be had for 2026, J67 waits; it is not scored without them. Weeks 1 and 18 are scored with or without ranks (no seen season had them there).

## Runs before filing, and what was seen
- `selftest`: each rule fails by itself, 13 kinds of hole each stop the run (six at filing; seven added after the checker's two reviews).
- `dry`: the scoring code on 2022-2025, seen seasons only: -0.0123 on 23,144 player-games, equal to r2_last2's (out/dry.txt); since the review it also damages 2025 in six ways and each stops. It splits 2025 off (-0.004) and its Weeks 16-18 (-0.017 [-0.105, +0.062]); the second had not been printed before.
- `power.py`: the arithmetic above (out/power.txt). The bars were set after seeing it, and after knowing the -0.012.
- The model step (`ours`) on 2018, 2022 and 2025 in a scratch folder: equal to the stored numbers, largest gap 0.
- `score` on today's data: refuses (48 games with no score, no rows for Weeks 16-18). No 2026 number was printed.

## The checker's review (Fable 5.2, Dec 28, on dc4c727): "fix first", all taken before any run
The rule stays as filed. Two faults in the guard: ranks missing for Weeks 16-17 got through (which leans toward a pass, since `last_snap` gains more without ranks), and so did a blank `last_snap`. Both checked here and true. The floors above are
the fix. The checker's idea, a floor "anywhere" under the seen weeks' 74%, would have refused a whole 2026 near the top of that span: its Week 12 has ranks on 68%. **Second pass (on 1dfd882): one more hole.** The floors pooled the positions, and the ranks come one page a position, so a season with no TE ranks would have been scored. Recounted here and true; floors within each position added.
**Third pass (on 9593633): confirmed,** nothing left; it blanked one position in one week 408 ways on 2023 and 2025 and all stopped.
Also added: the wrong-pass rates, the middle option, the limits marked (checker) below.

## Where I'd look hardest for my own error
- **Weeks with no ranks (checker).** The site falls back to the model without ranks there (N237, on `main`); the lab scores those rows on the ranks model with the ranks blank. Week 18 is about 6% of the seen rows.
- **Week 1 (checker).** 2026's Week 1 has ranks on 87% of rows and no season before it had any, so the ranks model has never learned from a ranked Week 1. Both sides get the same rows.
- **The blend weight between Sleeper and us is not refit around `last_snap` (checker).** The same weight is on both sides, so the comparison is fair; the refit might use a slightly different one.
- **I set the bar knowing 2022-2025.** Rule 2 leans on those seasons, so only rule 1 is a clean test.
- **The ranks.** The lab reads Friday's saved ranks; the page reads them at each build. Weeks 1 and 18 had none in 2022-2025.
- **"Page's number" is the lab's copy:** no weather step, full PPR, and Sleeper's archived numbers, whose timing against kickoff nobody has shown.
- **The 27% is rough:** a normal curve, and 2026 taken to be as noisy as an average season.
