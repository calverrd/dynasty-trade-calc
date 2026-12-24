# How lopsided is too lopsided? (Dec 24 2026; PLAN.md, offer_line.mjs, offer_line_out.txt, offer_both_out.txt)
The calculator says an offer "may be turned down", and the Trade Finder pushes ideas down, when you'd win by more than 12% on both sources (N201; no source on record). Two looks, each with its plan and code committed before its one run (355a7f7, 14246c3).

**1. KeepTradeCut's grade alone.** 13,398 accepted trades of 2026 (12 teams, superflex, players and picks), each graded at KTC's list of its own week. Learned on 5,610 trades before July 1, checked on 7,788 after.
- The line that best tells accepted trades from random swaps of the same shape is **44%** (40% on the second half by itself). On the second half it tells them apart by 39.8 points, 12% by 10.3 (+29.5 [+28.5, +30.5]).
- 86% of accepted trades are past 12% on this grade, 24% past 40%, 9% past 50%. Every month from January to December is between 83% and 88%.
- Why so many: KTC's grade charges for the best player in a deal even one for one. 5,000 for 4,800 reads as 19%.

**2. The page's rule, past the line on both sources.** FantasyCalc's own line, learned on 341 player-for-player trades of Feb 1 to May 4 2026 at its values of the day, is **36%**. Then the pair was checked on 242 player-for-player trades of Nov 25 to Dec 23 2026:

| Too lopsided = past the line on both | accepted trades it flags | random swaps it flags |
|---|---|---|
| 12% and 12% (the page) | 58% | 89% |
| 44% on KTC, 36% on FantasyCalc | 12% | 57% |

The new pair tells them apart better by 13.7 points [8.1, 19.4]. **Pass.** FantasyCalc's line can sit anywhere from 15% to 36% with much the same answer once KTC's is 44% (12% to 17% of accepted trades flagged, 57% to 60% of random swaps).

**For January, on the owner's say (NOTES J53):** 44% on KTC and 36% on FantasyCalc in place of 12% on both. The offer check would warn on about 1 accepted-type offer in 8 instead of more than half; the Trade Finder would stop pushing down ideas that people really accept.
What it changes: the amber note, and the order of the Finder's ideas when the window for how much you win is set wider than 12%. No value, grade or projection.

**Where I'd look hardest for my own error**
- **Nobody records refused offers.** Random swaps stand in for bad offers, and real bad offers are more sensible than random ones. So this says where accepted trades run out, not how often an offer at 30% is turned down.
- The second look has 242 trades and no picks; most trades have picks. The first look has them, on KTC only.
- Some logged trades are dumps by managers who quit. They widen the line; the check on the second half can't see that.
- The rule's other half (twice the Fair setting, if that's more) was left alone.
