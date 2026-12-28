# Weekly projections against the top analysts' methods: results (Dec 28 2026)

PLAN.md (with Amendment 1) and the code were filed before each run; `out/` holds the only runs. RESEARCH.md has what the analysts say and where it came from.
Shadow only: nothing live changed, nothing is pushed. Data downloaded Dec 28 2026; 2026 is read through Week 15 only (Weeks 16-18 are cut from the lab's copies).

## The short answer

- **The research mostly confirms what is already built.** Of 20 ideas drawn from the most accurate FantasyPros rankers and Subvertadown, 17 were already tested here, live,
  or on the January list. The leaders publish very little; the strongest public finding is that an average of sources beats a single source.
- **Four new tests of single ideas: none passes** (time of season, the contest's startable pool, a lighter QB penalty, field goals alone in the kicker's pace).
- **One thing does pass: the experts' consensus and team context together.** It is the owner's call (the consensus has been "for comparison only" since Dec 18).
- **Kickers and D/ST fit from 2011 are no worse than the fits from 2000.** January can refit them under the floor without an exception.

## Results

Squared error, lower is better. Point differences on the full sample; ranges by bootstrap (3,000 draws; players: the wider of player and season-week clusters; K and D/ST:
week clusters).

**Players. Rows: player-games Sleeper projected and who were on the field. Against today's live number as built here.**

| Test | Window, rows | Squared error against live | Start / sit pairs | Verdict |
|---|---|---|---|---|
| S1. Week of the season in the correction | 2018-2025, 42,514 | +0.0037 [97.5% -0.0029, +0.0104], better in 3 of 8 seasons | 57.12% vs 57.17% | No |
| S2. FantasyPros-pool rows counted twice | 2018-2025, 42,514 | +0.0174 [97.5% -0.0024, +0.0364], 2 of 8 | 57.01% vs 57.10% | No |
| S3. QBs only, lighter penalty | 2026 Weeks 1-15, 448 QB games | -0.052 [95% -0.137, +0.028] | 48.15% vs 48.15% | Not a lead: dropped |
| **S4. Consensus + team context** | 2022-2025, 23,144 (77% ranked) | **-0.137 [95% -0.217, -0.057], 4 of 4** | **57.07% vs 56.67%** | **Passes** |
| S4 on 2026 Weeks 1-15 (a used veto) | 4,988 (90% ranked) | -0.177 [95% -0.341, -0.019] | 58.39% vs 57.84% | Not vetoed |

S4 by position, 2022-2025: QB -0.226 [-0.592, +0.168]; RB +0.058 [-0.082, +0.194]; **WR -0.263 [-0.401, -0.131]**; TE -0.081 [-0.175, +0.013]. The gain is the receivers'.
Running backs get nothing from the experts.

**Two things about the consensus switch as it is coded today (`CONSENSUS_ON`), which turns team context off:**
- Flipping it would gain nothing: +0.042 [95% -0.046, +0.129] against today's number, and **running backs get worse, +0.323 [+0.148, +0.503]**.
- S4 beats it by -0.178 [-0.225, -0.134], 4 of 4. So the consensus is only worth having with team context kept on, which needs a build change.

**Placebo, after the verdict:** the ranks handed to other ranked players of the same position and week: +0.244 [+0.160, +0.325], worse in 4 of 4. The gain needs the real ranks.

**Today's number against the consensus by itself** (report only; the 17,924 ranked player-games of 2022-2025; ranks turned into points by position): start / sit pairs
58.71% against 57.38%; squared error -1.22 [-1.53, -0.93], lower at every position. Sleeper alone orders pairs about as the consensus does (57.58% vs 57.65%).
So the page's number already orders startable players better than the experts' consensus does alone; adding the consensus to it still helps.

**Kickers and D/ST. Team-weeks, Weeks 3+, standard scoring; fit from 2011, scored 2016-2025 (10 seasons), each season by a fit on the seasons before it.**

| Test | Rows | Pairs right | Squared error | Verdict |
|---|---|---|---|---|
| K1. Live kicker form fit from 2011, against the fit from 2000 | 4,637 | 56.44% vs 56.31%, +0.12 [97.5% -0.14, +0.37], 7 of 10 | -0.012 [-0.054, +0.027] | No worse |
| K2f. Field goals alone in the pace, against K1 | 4,637 | 56.50% vs 56.44%, +0.06 [97.5% -0.17, +0.27], 6 of 10 | -0.001 [-0.026, +0.025] | No pass |
| D1. Live D/ST inputs refit from 2011, against the same from 2000 | 4,640 | 60.33% vs 60.28%, +0.06 [95% +0.00, +0.11], 6 of 10 | +0.015 [-0.023, +0.052] | No worse |

2026 Weeks 3-15 (384 team-weeks, a used veto): none vetoed. Fit through 2025, the kicker's own-pace weight is 0.292 from 2011 against 0.191 from 2000 (the live value);
the other weights barely move. The fit from 2000 printed here gives the live weights to the last digit (NUMBERS N187 on main).

Beside these, not tests: on 2016-2025 the live kicker form is level with the formula before it (-0.08 pairs [-0.57, +0.42]), as it was on file for 2018-2025; its pass
rested on 2004-2025. The live D/ST formula still orders teams a little better than its own inputs refit (60.45% vs 60.28%).

## By position

- **QB:** the consensus helps most in size but not clearly (-0.226, range crosses 0). A lighter penalty for QBs keeps its sign on unseen games (-0.052 on 448) and is too
  small to call; dropped by the rule filed.
- **RB:** nothing new helps. The experts add nothing at RB, and dropping team context for them (today's switch) hurts.
- **WR:** the clear winner from the consensus (-0.263).
- **TE:** small and not clear (-0.081).
- **K:** at its ceiling by Subvertadown's own numbers (weekly rank correlation 0.18 here; he reports 0.15 for most sources, 0.20 for the best). Field-goal volume adds nothing to the points pace.
- **D/ST:** weekly rank correlation 0.28; his target is 0.35 to 0.40 with inputs already tested here (opponent traits, parts). Nothing new to try from the research.

## For the owner to decide

1. **The consensus in the shown number.** With team context kept on it is worth -0.137 squared error and 0.4 points of start / sit pairs on 2022-2025, and it was not
   vetoed on 2026. It needs your OK to use FantasyPros' ranks in the number (your Dec 18 ruling made them comparison only), a build that keeps team context on with it,
   parity tests, and a January slot. **Do not flip today's switch as it is.**
2. **Kickers and D/ST from 2011:** this evidence says refit in January; no exception is needed.

## Not tested, and limits

- **Props:** two weeks of logs. **ESPN as a third source:** January's J24, left alone so its unseen 2026 test stays unseen.
- **The consensus early in the week.** The ranks are Friday scrapes. Earlier in the week the experts' ranks are older; nothing here measures that.
- No test here is a fresh check. 2022-2025 has confirmed about ten weekly looks and both of S4's parents; 2026 Weeks 1-15 are a used veto. S4's fair test is 2026 Weeks
  16-18 and 2027.
- The leaders' own methods are mostly unpublished, so "what the best rankers do" is known only in outline.

## Where I'd look hardest for my own error

1. **S4 passing on 2022-2025 is the expected result,** since the consensus and team context each passed there. The 2026 veto agreeing (-0.177) is the better sign, and it is
   one partial season.
2. **Cutting 2026 Weeks 16-18** was done by hand on the raw files before any table was built; both scripts stop if a later week is in their rows. A file I didn't think of
   would be the hole. The Sleeper archive holds projections for those weeks, not results.
3. **The live form here differs a little from the Dec 25 printout** (RMSE 6.2993 and 5.8351 against 6.3006 and 5.8354; same rows, today's downloads). S1 and S2 are
   no bigger than that difference (about 0.004 and 0.016 in squared error); S4 is about ten times the larger of the two.
4. **S4's consensus points and its 0.35 weight** are stack_lab's as frozen, and the switch form here applies the correction only to players our model covers, as the live
   build does. stack_lab's own printout (-0.276 against the fixed blend) had no such gate, so the two aren't the same number.
5. **`cons.py` first stopped at the counts** (a name clash with `sk.py`'s mode); nothing was scored by that run. The placebo mode was added after the verdict.
6. **K1 and D1 are "no worse", not "the same":** 5 to 14 training seasons, ranges that take in 0.
