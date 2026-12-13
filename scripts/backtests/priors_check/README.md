# Priors check (Dec 12 2026)

`pos_prior_check.py` describes what the players who get the weekly projections' position prior (NUMBERS.md P1,
`POS_PRIOR` in scripts/proj/build_proj.py) actually scored. It is a description of the data, not a test: it has no pass
rule, and nothing ships from it. The test is NOTES J16.

Run: `python3 -I pos_prior_check.py <folder with nflverse stats_1999.csv .. stats_2025.csv>` (weekly player stats).
Output: `pos_prior_check_out.txt` (run Dec 12 2026 22:59 CT; sha256 of the script 81c7d61d…, of the output 79561d8e…).
