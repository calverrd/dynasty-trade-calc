# J34. How much of the betting lines' help is there on each build day (part A)

Filed Dec 23 2026 with its code, in one commit, before any run on real results (rule 10). Owner: "yes" to writing the code; nothing runs until Week 18 is over. Reviewed by Gemini and Fable the same day; their points and what came of them are in
../jan_more/PLANS.md. The script refuses to score before the 2026 regular season is final (season_final.py) and prints stamp.py's line first.

**Question.** The projection is trained and graded on closing lines, but the page shows a Tuesday number built on Tuesday's lines. METHODS lists this as a weak spot. How much of what the backtests credit
to the lines is there on a Tuesday?

**Rows.** The git history of nflverse's schedule file holds the lines as posted, many commits a day. The last commit at or before each day's build, by the workflows' own clocks (UTC): Tuesday 20:13, Wednesday 13:13, Thursday 14:23, Saturday 15:23, Sunday 16:41 (stats-refresh.yml, proj-refresh.yml). GitHub starts them late, by an hour at times, so the page's own lines are a little newer than these. A game that has kicked off keeps the line of its last build. Seasons 2021–2025, Weeks 2–18, walk-forward;
2020 has only 85% of the lines and is reported apart; nothing exists before (rule 5). 2026 Weeks 2–18 are a check, not a decider (already a veto season).

**Part A, an audit (no look, no pass rule).** The shipped model, trained as today, scored on closing lines (what we report), on each build day's lines (what the page had), and on no lines (each team's average implied points in this season's earlier weeks only, pulled toward last season's; never the week being scored or later ones).
Report squared error, bias and start / sit pairs by position, and the share of the lines' gain that is left on each day. METHODS and How it works take the table, not one Tuesday number.
**J7 depends on it.** Rule, to be written in REGISTER before the read: J7 ships only if it passes on Tuesday's lines **and** on closing ones. The audit can stop J7; it can't pass it.
**How J7 is read on Tuesday's lines** (corrected the evening of Dec 23). J7's rule is JANUARY_PROCESS §7's, filed Dec 20: judged on `tdgm` in its backtest (proj_topdown/blend_groups.py, 2022–2025), bias-matched, with 2026's live weeks as a veto only. The older "4 of 5 weeks" was stopped the same day, because it passes 19% of the time by chance. So the Tuesday reading is that backtest a second time, with Tuesday's lines from lines_asof.py in the betting-line step: 2022–2025 have them for 99.3% of the games or more. The saved live snapshots (Tuesdays of Weeks 14–17) can only veto. Limit: Sleeper's half in that backtest is its final number, not Tuesday's. The script, its plan and the veto's exact form are still to be written, in one commit, before J7 is read. This lab doesn't do it. (A first version of this paragraph, and the question put to Gemini, took the stopped rule for the live one and asked for 3 or 4 of 4 weeks. No count of weeks is needed.)

**Part B, one look (waits for a slot, and for part A).** It runs only if part A shows a third or more of the lines' gain gone on Tuesday: with less than that there's too little for a shrink to win back. One extra shrink on the line inputs: distance from the team's average so far, times s, with s fit on earlier seasons only. 2020's lines (85% there) are the seed for 2021 and are not scored, which leaves five scored seasons, 2021–2025. Pass: squared error lower on Tuesday-built numbers with its range
below 0, at least 4 of 5 seasons, bias rule kept.

**Seen (Dec 23).** Even weeks 2–16: every line present 2021–2026; the commit used was 0.2 hours old in the middle case, 15.7 at most. From Tuesday to kickoff a team's implied points move 0.73 on average, and 2 or more in 7% of
cases. No projection has been scored on them. Lines for later weeks are in the history only for some seasons (next week: 38% in 2021, 93% in 2023, 90% in 2026, about none otherwise), so Schedule Edge's look-ahead can't be tested this way.

**Checks.** The commit's time, not the file's date, sets "as of"; a test plants a line posted a minute after Tuesday's build and it must not be used. Lines keep moving to kickoff, so Sunday's aren't closing ones: of the early Sunday games, 61% have the same spread and total at Sunday's build as in today's file (0.18 points apart on the spread on average), and Monday's games 21%. That is why "sun" and "close" are two versions.

**Hand-set.** The five times above (when the refreshes run); a third; 4 games of weight on last season's average in "no lines" (the builder's own 4, NUMBERS P2); start / sit tiers QB 6–16, RB / WR 12–36, TE 6–16 (active_odds_lab's).

**Where I'd look hardest for my own error.** A commit can carry an old line: check that lines do move within the week. Injury tags have the same fault (the backtest knows Sunday's), and this doesn't touch it, so don't call the result
"what a Tuesday number is worth".

## The code
- `lines_asof.py`: one row a game and build day. Lines only, so it was run on Dec 23 for 2020 through 2026 Week 16; the January run adds the last weeks. Every game has a line on every build day in 2021, 2022 and 2025; 2023 and 2024 miss 0.4% and 0.7% on Tuesday; 2020 has 87% on Tuesday and 99% on Sunday. From Tuesday's build to today's file a team's implied points move 0.59 to 0.78 on average, 2021–2026, and less on each later day (Sunday: 0.17 to 0.26), as they should. No game is without a build before its kickoff.
- `lab.py --step0`: the harness against the lab recipe's copy, on closing lines, 2024. **Run Dec 23: gap 0.** (Its miss there, 4.7183, is today's model, not a new version.)
- `lab.py --score`: the audit. First it checks that the frame's lines equal the schedule file's; then one fit a season and seven versions of the same games; bias-matched by position; ranges by season-week.
- What it grades: **our own number**, not the shown mix. Sleeper's half has lines of its own that can't be rebuilt, so the loss on the page is smaller than what this prints.
- Part B isn't written. It needs part A's answer and a slot first, then its own commit.
