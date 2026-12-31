# Who will still be there at your pick? (Dec 24 2026; PLAN.md, rookie_lasts.py, rookie_*_out.txt)
445 rookie drafts of public 12-team superflex dynasty leagues: 197 of the 2025 class to learn from, 248 of the 2026 class to test on, each against KTC's list of its own week. Three looks, each with its plan and code committed before its one run (af5abac, f609c57, f315714).

| | squared error on 2026 | strict KTC order | bands within 6 points | answer |
|---|---|---|---|---|
| 1. Every rookie taken in proportion to a power of his value, by position | 0.0726 | 0.0903 | no (said 31%, there 24%) | no |
| **2. A plain curve on how far his KTC rank is from the pick** | **0.0677** | 0.0903 | **yes, all within 4** | **pass** |
| 3. The same idea once a draft is under way | 0.0801 | 0.1140 | no (said 30%, there 37%) | no |

**The curve (look 2):** x = (rank − pick) / pick^0.75; the log-odds that he's still there = 0.771 + 3.402 × x when his rank comes before the pick, 0.771 + 2.273 × x when it doesn't. The rookie whose rank is the pick is there 68% of the time.

| said | 1% | 11% | 30% | 50% | 72% | 89% | 99% |
|---|---|---|---|---|---|---|---|
| there | 4% | 8% | 27% | 46% | 69% | 86% | 98% |

**What it says about rookie drafts.** The best player left by KTC is the pick 61% of the time in round 1 of 2026 (50% in 2025), 27% in round 2 and 19% in round 3. So a first-round board is close to KTC's list, and from the middle of round 2 on it isn't: at pick 25 the rookie ranked 19th was still there half the time.

**For January, on the owner's say (NOTES J55):** on the Draft Board, before a draft starts and after the NFL draft, each rookie's chance to be there at your next picks. Beside our own hit odds it says who can wait. Once picks are made it goes away (look 3).
**For 2027, filed now:** the same three looks on the 2027 class, learned on 2025 and 2026 together, before anything shows during a draft.

**Where I'd look hardest for my own error**
- Two classes. Both had a clear top; a class without one could wobble more.
- The leagues are livelier than most, all 12 teams and superflex. A 24-team league's third round isn't this.
- Need isn't in it, and neither is a commissioner's trade during the draft.
- The live page would use the day's KTC, the test a list up to 8 days off, so the page should do a little better.
