# J137: the experts' long view in the weekly number

Filed Dec 31 2026 with its code, before any long-view rank is set against a result here. One look, one form, 2022-2025.

**Where it comes from.** The owner, tonight: "You can try other things." and "Push harder." The weekly number listens to the experts through this week's rank. That rank is missing in 23% of the games we score: every Thursday, Week 1, Week 18 and the men nobody ranked. The same public archive holds a second list each Friday, the rest-of-season one (before the season, the draft list): a word on how good a man is, whoever he plays. 88% of the games without a weekly rank have one. REGISTER has no look at it in the weekly number.

**Seen before.** That ESPN's number helps (J24, an hour ago: -0.168). That the two lists go together at 0.92 to 0.94. No result against the long list.

**The form.** A man's place at his position on the last list dated before his game's day, no more than 14 days old, turned into points by the same curve S4 uses for the weekly rank. Three columns more in the correction fit: those points (Sleeper's number where there is none), those less Sleeper's, and whether he has a place. The base is J24's form (S4 with ESPN in), since that is the best number in hand; `--run` stops unless it equals J24's to the digit. Folds as there: each season by the ones before it, from 2018; the archive starts on Dec 27 2019, so 2018 and 2019 have none.

**The rule.** All four: squared error over the four positions lower with the whole 97.5% range under 0 (the second look at these seasons tonight); lower in at least 3 of 4 seasons; close calls right at least as often; no position worse with its whole 95% range above 0.

**The trial.** A made-up list with no news: -0.000 [-0.008, +0.008], no pass. One that goes 5% of the way to what happened: -0.608, passes.

**What a pass means.** Held, like J24's. Its exam is 2026, which has never been scored with it: Weeks 1-18, once, in January, beside J24's. The list is in the same daily archive the page already reads for the weekly rank, so nothing new would have to be fetched.

**Hand-set numbers.** 14 days: lists are weekly, and two were missed in September 2024. Set before the run.

**Where I'd look hardest for my own error.** (a) Time: a list is used only if its date is before the game's day, never the same day; the archive's date is when it was copied. (b) A man on the list with an injury: his place falls for weeks he won't play, and we score only games he did play; that can only blur it. (c) These seasons have been looked at many times for this number.

## Result (Dec 31 2026, one run; `out/run.txt`): no pass

2022-2025, 23,144 games: -0.002 [97.5% -0.013, +0.008], 2 of 4 seasons; close calls 57.13 to 57.17. In the 5,220 games with no weekly rank, -0.008. Sleeper's, ESPN's and our own number already hold what the long list knows. No other form of it on these seasons.
