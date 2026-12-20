# QB ranks from simulated weeks (Dec 19 2026, lab only)

Idea (owner, Dec 19): simulate each week 10,000 times from each QB's range and rank by the likeliest finish, so ranks
reflect floor and ceiling and not only the middle. Run: `python3 run_qb_sim_rank.py proj_raw out` (needs the Stage 3
range panel; ranges are the range lab's qgbm_swap P20 / P50 / P80).

**Result, 2022–2025, 72 weeks, 2,620 QB-weeks: nothing passes; the page keeps ranking by its number.**
- Rank correlation with actual points: the shown number 0.558; every simulated ordering is about 0.009 lower, 1 of 4 seasons better.
- Top-12 hits per week: chance of a top-12 week gets +0.17 (6.56 vs 6.39), 3 of 4 seasons, range [−0.08, +0.42]: no.
- The orderings do differ (top 12 differs in about 60% of weeks); they just aren't better.
- Where I'd look hardest: QBs are drawn independently (no game or weather link), and the two-piece normal is a guess at
  the shape between the three quantiles. A heavier right tail for rushing QBs is the one version not tried.
