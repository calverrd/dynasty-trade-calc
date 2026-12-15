# QB tiers (R30, NOTES J21)

- `qb_tiers.py` (Dec 14): what each of today's QB tiers went on to do; the top two don't separate.
- `PLAN_R30.md` (committed in 54bd55d before the run) and `r30_lab.py` / `r30_lab_out.txt`: four tiers (TE's 50 / 25 / 10,
  Gemini's proposal) against today's five (70 / 40 / 20 / 10). Read-only; the tier lines are N53, the owner's call in
  January.

## R30 result (Dec 14; 150 QBs, classes 2011-2023, held-out odds, 5,000 class resamples)

The plan's rule (written first) isn't met in full: under four tiers the bottom pair (Upside over Longshot) separates in
76% of class resamples, under the 90% bar, and Cornerstone holds 14 QBs, under N113's 15. So: reported as found.

| 20+ in Years 1-3 | Five tiers (today) | Four tiers (TE's) |
|---|---|---|
| Top pair separates (Blue Chip over Cornerstone) | 52% | 92% |
| Second pair | Cornerstone over Contributor 99% | Cornerstone over Upside 95% |
| Lower pairs | Contributor over Upside 70%, Upside over Longshot 83% | Upside over Longshot 76% |
| Tier sizes | 10 / 17 / 17 / 26 / 80 | 24 / 14 / 32 / 80 |
| Share of the odds' skill kept (Brier, tier rates left one class out) | 69% | 78% |
| Log loss (left one class out; the raw odds 0.3296) | 0.4085 | 0.3768 |

- Four minus five on Brier: -0.0055 (full sample), 90% class-resample range -0.0208 to +0.0089: better on the point,
  inside the noise.
- On 16+ (the floor) both tierings separate every pair at 87%+, four tiers at 95%+.
- Calibration: no tier is off beyond its range except today's Blue Chip on 16+ (all 10 hit, odds 88%); four tiers'
  Upside reads 16% and did 9% (range -13 to +2 points).
- Context: WR's and RB's five tiers separate every pair at 88%+ (414 and 283 players); TE's four tiers fail their middle
  pair too (Cornerstone over Upside 75%). The top-pair problem is QB's; a thin middle tier is what four tiers carry.

## What four tiers would change (described)

- The 2027 QBs: the Contributor tier goes away. Drew Mestemaker (39.6%) and LaNorris Sellers (35.2%) become Cornerstone;
  CJ Carr, Trinidad Chambliss, Arch Manning and Darian Mensah (21.6-24.0%) become Upside; the rest are unchanged.
- The strategy tags' young-player BUY check follows the tier names ("a Blue Chip / Cornerstone prospect-model tier"
  before 2 NFL games), so it would open to QBs at 25%+ instead of 40%+: 2 of the 2027 QBs (Mestemaker, Sellers) instead
  of none. In 2011-2023 the QBs it would add (odds 25-40%, 11 of them) had a 20+ season in Years 1-3 36% of the time
  (Hurts, Herbert among them), against 70% for today's gate and 6% for those left out. That gate was graded with today's
  tiers (STRAT_TRACK.live); widening it isn't.
- Pages that list tier names by hand (prospects.html's tier filter, draft-board.html, bucket-explorer.html's
  WRM_TIERS) would need to read QB's tiers from the file, as they already do for TE.

## For January (the owner's call)

1. Four tiers for QB: the top separates, at the cost of a 14-QB Cornerstone tier (the small-sample cue shows) and a weak
   bottom pair, which five tiers also have.
2. Keep five: today's labels promise a difference between Blue Chip and Cornerstone that 13 classes don't show.
3. Either way, the BUY gate is a separate choice: follow the names (25%+ for QBs, as TE today) or keep a 40% line for
   QBs.
No other cut set was tried: choosing lines on these 150 QBs is the overfitting R30 is meant to avoid.

## Decided (Dec 14, the owner, overriding the playoffs pause)

Option 1, four tiers for QB (qb_model.py `QB_TIERS`), with the BUY gate at Blue Chip for QBs (50%+; index.html
`stratPreOk`), so it doesn't open to 25%+. The hand-listed tier names needed no change: the pages read QB's tiers from
the file, and a missing Contributor tier is skipped as for TE. On the shipped file the tiers hold 23 / 15 / 32 / 80 QBs
(this lab's 24 / 14 tiered the stored, rounded odds: Jake Locker is stored 50.0, unrounded just under, so the builder puts
him in Cornerstone). NUMBERS.md N53, N85, N111; NOTES J21.
