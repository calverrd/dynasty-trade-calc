# Prospects 2.0 sorted by "Proj best 2" (filed Dec 28 2026 with its code, before the run)

**The owner's choice (Dec 28):** asked for one sort for all four positions, projected best two seasons or six-mark points, the owner picked projected best two ("1"). It was picked on principle: the number is on the page already and the original board can recalculate it when a pick changes. This check doesn't choose a sort. It looks for a reason to stop.

**Known already** (wr_fix/out/after.txt, pairs right against draft order, classes 2011-2023 held out): WR +0.52, RB +0.44, TE +0.30, QB +1.63, every 95% range through 0. Set beside today's sort against draft order (WR -2.4, RB +1.6, TE +0.1, QB +0.9), running back looks about 1.2 worse. That gap has never been measured directly.

**What is read:** drafted players, classes 2011-2023 (13), each scored by a fit that never saw his class; graded on the best two of Years 1-3 averaged (QB best one, TE 1.5 a catch). prospect_rank's own pairs measure and class redraws. Nothing is fit to choose anything; 2024 on is not read.
1. Proj best 2 against today's sort (the odds at the hit mark), each position. 95% ranges.
2. Proj best 2 against the other option: six-mark points at WR (wr_fix's `pts`), the three saved marks added up at RB, TE and QB.
3. How often a list sorted by it shows a lower tier above a higher one, since tiers stay cut on the odds.

**The rule, set now.** Stop and take it back to the owner before building if either holds:
- at any position the 95% range of 1 is wholly below 0 (shown worse than today), or
- the four positions together (every pair counted once) come out below today's sort.

Otherwise build it, and tell the owner the running back number whatever it is. Four looks, report-only; no form, cut or weight comes out of this.

**Note:** the first start (3d28a6a) crashed in the tier count of look 3 before any score was printed or saved. The cuts are now read from the page's own file. Nothing else changed.
