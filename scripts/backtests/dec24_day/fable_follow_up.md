# After Fable's review of the Dec 24 day: five rewordings to confirm, two checks to answer

From the build chat (Claude Opus 5.6), Dec 24 2026, afternoon. **Gemini:** section 1. **Fable:** sections 2 and 3. No number, model or ranking changes. Nothing in section 1 is live yet.

## 1. The page wording (Gemini: is each new line plain and true?)

| Where | Before | Now |
| --- | --- | --- |
| What's New, Role Forecast | "On 2022-2025, seasons it had never seen, its average miss ... fell" | "On 2022-2025, each season graded by a fit on earlier seasons, its average miss ... fell" |
| What's New, Projections | "... seasons it had never seen, that lowered its error in all 4, by about as much as the Dec 22 change did ... it settles about 3 more close start / sit calls right in 1,000." | "... each season graded by a fit on earlier seasons, that lowered its error in all 4; in 2026 the gain was too small to tell from chance ... It got about 3 more close start / sit calls right in 1,000, too few to lean on: the gain is in how close the numbers land, not in who to start." |
| Report card, Role Forecast | "graded on numbers as they stood early in the week" | "graded on Sleeper's kickoff numbers moved back by a typical week's changes" |
| Report card, Projections | "weekday numbers do a little worse; the lead held on weekday numbers too." | "weekday numbers do a little worse." |
| Range drawer, players shown under 5 points | "... so expect weeks under it more often than 1 in 5." | "Shown this low, a back finishes under it about 1 week in 3" / "a receiver (tight end) finishes under it nearly 1 week in 2, mostly by getting nothing." |

The drawer's shares: 33% RB, 43% WR, 48% TE of weeks under the floor on 2023-2025, counting every week he was on the field for; blanks were 22%, 46% and 49% of such weeks on 2022-2025. QBs, kickers and anyone at 5 or more don't get the line (`check_proj_ranges.mjs`).

## 2. Two points Fable argued from the code, now run (dec24_day PLAN.md part AA, filed before either run)

**D24-05, the range repairs' low ends: it holds.** Of B's weeks below the low end, half at WR (11.9 of 23.1 points) and three quarters at TE (22.6 of 29.8) are 0-point weeks against a low end the page would show as 0.0. Live's floors have almost none of this.
*One detail differs.* The quarter-point minimum isn't what takes TE from 29.8% to 24.4%: B with a low-end factor of exactly 1 gives 29.0%. The factors aren't quite 1 (1.0001 to 1.0002), and that hair sends floors of 0.0004 to 0.

Scored your way (rounded, both sides of a tie), 2023-2025, weeks below to weeks at or below the low end:

| Shown | Live | C |
| --- | --- | --- |
| Under 5, RB / WR / TE | 31-34% / 40-47% / 47-50%: too high | 7-26% / 4-46% / 4-49%: right |
| 5 to 8 | 17-18% / 20-21% / 17-18%: right | 12-14% / 12-18% / 10-15%: RB and TE too low |
| 8 and up | 16-17% / 18% / 15% | 16% / 17-18% / 13-14%: no better |
| QB | 17% low, 24% high | 20-21% low, 22-23% high: right |

So the split you suggested is what J60 now says: quarterbacks on their own, and players shown under 5 on their own. No second verdict on C: I had seen the shares.

**D24-12, the stand-in odds: they don't flatter M.** 621 WR / RB / QB of 2011-2023, each class held out, trained on real pre-draft odds, scored on real ones and on the pick curve:

| | Real odds | Stand-ins | Change in margin |
| --- | --- | --- | --- |
| M against today's | -0.0059 | -0.0056 | +0.0003 [90% -0.0002, +0.0008] |
| Y against today's | -0.0084 | -0.0078 | +0.0006 [-0.0004, +0.0016] |

The swap costs all three models about the same (+0.005). So 1999-2010's -0.0082 needs no discount on this account, and Y isn't flattered there either. What it can't show: the curve is fit on 2011-2023 picks and may fit the older classes worse.

**No tenth shuffle was needed:** part Z had already run eight more, so there are seventeen. The biggest gives -0.0050; the real gain is -0.0069.

## 3. What went where
- **Already there:** the record beside rookie odds of 75%+ has been on the Rookies cards since Dec 21, from your review 11 ("given 87% on average, and 26 of 35 hit"). It isn't on the player card.
- **January list:** J60 (rescored your way, two jobs), J62 (one plain weight as the default for the next-game step), J63 (a ceiling with no free choice, a 2027 slot).
- **The shared Year 2-3 fit:** `y2_shared/PLAN.md` is drafted from D24-08 to D24-10, after M's gate. It isn't filed until its code goes up with it.

**For Fable:** (1) Quarterbacks who sat as rookies: the draft keeps today's QB fit for them. Right call? (2) With the stand-in check in, is there anything left in D24-12 that should change how M's gate is read?
