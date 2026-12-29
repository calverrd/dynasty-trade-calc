# Prospects 2.0 at WR and RB: the page's odds averaged with v3's (filed Dec 29 2026 with its code, before the run)

**The question.** `p2_refine` (Dec 28) found that averaging the page's odds with prospects_v3's, in log-odds (`half_v3`), lowers held-out error at RB and WR. It was never put on the page, and the page's order has changed since: it opens on six-mark points (`prospects_v3/plans/order.md`). Does the average make the odds **and** the order better than what is on the page now?

**What is already known, so this isn't a confirmation.** The error part was seen on these very classes (RB -0.0060, WR -0.0044 over nine marks), and v3 itself was picked on them (about 90 looks at RB, 360 at WR). Rules (a), (d) and (e) are close to a repeat; AUC at 14+ was seen too (RB .863 to .872, WR .822 to .834), so the order isn't a blank page either. **The fresh read is the order by six-mark points, and what it said against what happened.** A pass is still a result on classes v3 was built on.

**Can it be shipped?** Yes, checked before filing. v3 needs his pick, his rank at the position and college numbers: WR seasons played, early breakout and adjusted production; RB last-season reception share, career yards per team play and, on Day 3, whether he ran a Combine forty. All are final before the draft; on the night only pick and rank move. Nothing is refit. Its odds are on file, class held out, for 2011-2023 at all six marks (`wr_odds.csv`, `rb_odds.csv`), frozen for 2024-2026, and computable for the 2027 board.

**Window.** Drafted WR and RB, classes 2011-2023: 13 classes, every one the page trains on (2011 is the owner's floor), each scored by fits that never saw it. Target: B2S, his best two of Years 1-3 averaged. Marks: 10, 12, 14, 16, 18, 20. No result of 2024-2026 is read; the script stops if one is in the files.

**The rule, at each position alone.** All five:
- (a) error (log loss) over the six marks lower, its 95% range wholly below 0;
- (b) pairs in the right order by six-mark points: above the page's present six-mark order, and the 95% low end above -0.5 pairs in 100;
- (c) said and did within 8 points at each mark in every band with 20+ players (under 10%, 10-30, 30-50, 50-70, 70-90, 90+);
- (d) lower error in at least 8 of 13 classes;
- (e) error at 14+, which sets the tiers, no higher. Added here: (a) could pass on the outer marks while the tiers got worse.

**A fault in (c), found on made-up results before the run.** Bands of 20 are noisy: odds that are exactly right would fail (c) about four times in five (trial.txt). It stays as briefed and still blocks a pass. Beside it the run prints whether the worst band is further off than exactly right odds would be 95% of the time, and the page's own misses. A position that fails on (c) alone and is inside luck is reported as that, **not as a pass**, and goes back to the owner; its odds file is written so the choice can be acted on.

**Also reported, no rule:** order against draft order; v3 alone; the change at each mark; forward in time from 2016; hits in the first K names (K = the hits at 14+); the biggest movers among past players; the biggest changes for 2025, 2026 and the 2027 board.

**Trial runs before filing:** two, on results shuffled inside each class (the first had one shuffle; the second, trial.txt, 100). Nothing real was scored in either.
On the 100 shuffles luck passed (a) 15% of the time at WR and 4% at RB, (b) 4% and 14%, and both together 2% and 1%, so (a) and (b) are only worth something together.

**Hand-set numbers:** at their lines in lab.py. Equal weights in the average are p2_refine's; no other weight was or will be tried here.

## The January read (filed Dec 29 2026 with its code and the odds it grades, after Fable's check)
The class of 2024 has all three of its years once Week 18 of 2026 is final. No fit, no choice and no look has used its results.
- **Locked now** (`locked24.csv`, `locked24.sha256`): the 35 receivers and 19 backs drafted in 2024, the page's odds and the average at the six marks, both from fits on 2011-2023 with every forty flag right on both sides.
- **The rule, each position alone** (Fable's): the average may stay in the running only if its error over the six marks and its error at 14+ are both no higher than the page's on the class of 2024. Otherwise it is dropped there. Order is printed, no rule on it.
- **What a pass means:** not contradicted, nothing more. It goes to the owner with that word, RB first, and is read again when the class of 2025 is finished.
- **How weak one class is** (`--power`): run on each past class alone, classes v3 was picked on, the average would stay at WR in 7 of 13 and at RB in 10 of 13. A coin would keep it at a little under half. At WR this test says very little either way.
- **Read once,** before any refit takes the class in. Then the same answer decides the like change to Rookies 2.0's draft-day number (branch `rk-v3-prior`): dropped here, dropped there.
