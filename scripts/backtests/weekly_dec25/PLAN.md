# Gemini's weekly projection candidates, checked on the live form's own inputs (filed Dec 25 2026, before any run)

**Why.** Gemini audited the weekly projections (its handoff, Dec 25) and reports two gains on 2022-2025 that it thinks belong in January. It said itself that its copy of the live form lacked the seven missing-teammate inputs and 2018-2021, and that one of its columns knew the starting QB.
So its numbers aren't against the live model. This puts them there.

**What is known already:** Gemini's results on 2022-2025, for about 25 forms, and on 2026 Weeks 1-15. So 2022-2025 can only confirm it. **2018-2021 is the fair part:** Gemini never used it. Those seasons did help choose the live form's inputs and fit strength (stack_lab, dec24_day), which makes the live form a hard one to beat there. (Penalties of 300, 1000 and 10000, the same for every position, were tried on them on Dec 24; 3000 stayed.)

**Rows:** players Sleeper projected and who were on the field, 2018-2025, 8 seasons: every season with Sleeper's numbers. 2026 is not read.
**Live form:** ridge (penalty 3000) and trees, averaged, by position, on what the fixed blend missed, with the 85 inputs of mix_model_team.json, made by team_context.py. No expert ranks.

**Four candidates (4 looks, counted in 2026):**
- **A.** The ridge penalty is half the position's rows instead of 3000.
- **B.** A, plus six inputs made from ones it has: Sleeper's number squared, its log, times the gap, the gap's size, times the team total, times the spread.
- **C.** `last_snap`, his snap share in his last game with a stat line this season, among the correction's inputs only.
- **D.** C, and `last_snap` in our own model too, fit again walk-forward from 2013.

**Fits:** 2018-2021, each season held out of the other three. 2022-2025, walk-forward from 2018.

**A candidate passes if all four hold,** squared error against the live form:
1. all eight seasons: lower, with its 98.75% range below 0 (four candidates; the wider of player and season-week clusters);
2. 2018-2021: lower, in 3 of 4 seasons;
3. 2022-2025: lower in 3 of 4 seasons, and no position worse with its 95% range wholly above 0;
4. bias-matched miss not higher, start / sit pairs not lower.

**What passing means:** a place on the January list, for a refit with 2026 in. Nothing ships from this. **Not passing:** it's dropped, and the register says so.
**Beside it, not a candidate:** `last_snap` handed to other players of the same position and week. It must not help.

**Where I'd look hardest for my own error:** (1) the live form's inputs come from today's downloads, so its own numbers may differ a little from dec24_day's printout (-0.150 against the form before it). (2) D changes our half and the correction at once, so it can't say which did it; C is there for that.
