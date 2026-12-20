# J24: ESPN as a third weekly projection source (filed Dec 19 2026, before any data is fetched)

Lab on `swarm/proj-lab`. Nothing live changes, and the playoffs pause holds.

## Step 0: the data (`fetch_espn.py`, run by `proj-espn-lab.yml` in Actions; `test_fetch.py` checks the parser offline)

- Run 1 (Dec 19): every season answered HTTP 400 to the player filter; the fetch now tries simpler filters, then none (the
  web probe's request), and names the one used. Fetch 2017–2026. 2017 errored on Dec 19 and is expected to be reported as missing. Each season's status and row
  count goes in `espn_fetch_report.csv`.
- **Pregame check.** A manual "snapshot" run saves the current season's not-yet-played weeks with the fetch time.
  After those games, the full fetch's numbers for the same weeks are compared with the snapshot.
  - If they match within 0.1 point for 95%+ of players, ESPN keeps its pregame projection and the archive is usable.
  - Otherwise it's a rewrite, and J24 stops here.
- Player ids: ESPN id → gsis through db_playerids (`espn_id`). The match rate is printed per season and position.

## Step 1: the test (written now; run only if Step 0 passes)

- **Rows:** QB / RB / WR / TE player-weeks with an ESPN projection, in PPR, the scoring ESPN's default appliedTotal uses.
- **(a) 2022–2025** (Sleeper's archive):
  - the page's blend (ours + Sleeper, BLEND weights) against a three-way blend (ours + Sleeper + ESPN);
  - the ESPN weight fit walk-forward, one season at a time.
- **(b) 2018–2025:** ours against ours + ESPN, weight fit walk-forward.
- **Scoring:** MAE, rank within week, start / sit; season-week bootstrap, 3,000 resamples, 90% range, Bonferroni k = 2.
- **Pass:** the MAE range is below 0, better in 3 of 4 seasons for (a), and rank not worse.
- **Partial coverage:** where ESPN has no projection, the row keeps the two-way blend. Coverage is printed.

## Step 1 result, before Step 0's pregame check (Dec 19 2026; `j24_step1.py`, `out/`)

Window: 2022–2025, the seasons Sleeper's archive covers. ESPN data fetched for 2018–2026; 2017 returned 404.
ESPN's projections correlate about 0.70 with the actual scores in every season, which looks like pregame values.
The snapshot check is still needed before this counts.

- **All rows** (21,108 player-weeks, including rows Sleeper didn't project):
  - all four positions pass;
  - QB −0.44 (walk-forward), which looked too big to be true.
- **The QB gain is mostly not ESPN's information.** On the 427 QB-weeks Sleeper didn't project, the page falls back to
  our number alone:
  - ours averages 7.1 points there, the actual 2.4 and ESPN 0.1;
  - these are mostly backups who didn't play;
  - ESPN cuts MAE there from 5.89 to 2.99.
  - The same thing is in RB and WR in smaller doses.
  - A real finding about our own model: **for players Sleeper doesn't project, ours over-projects backups.**
    On the live page that's a QB2 or bench player showing 7 points in a week he won't play. Fix in January:
    either show nothing when Sleeper has no projection, or use ESPN's number there.
- **Rows Sleeper projected** (19,823, the rows the page actually blends; `--with-sleeper`):
  - WR, TE and ALL pass in both views: −0.021, −0.026 and −0.014 walk-forward.
  - QB passes only with each season held out: −0.020, 4/4. Walk-forward range touches 0, so no.
  - RB no.
  - ESPN's weight is about 0.2–0.3: a small, real gain.
- **Sleeper's interception scoring isn't the cause.**
  - Sleeper's archived QB points run 1.02 above actual (projected INTs average 0.77 a game).
  - Charging one more point per projected INT brings that to +0.26, so Sleeper's archive likely counts −1 per INT where
    our target counts −2.
  - The page's QB blend barely moves: 5.895 → 5.892 MAE on 2,193 QB-weeks.
  - So no live-blend problem worth a fix now. It goes on the January list as a note.

- **Pregame snapshot taken Dec 19, 9:35 pm Central** (release asset `espn_snapshot_2026_2026-12-20T03.csv.gz`), before
  Week 16's Sunday and Monday games. Compare with a full fetch after Monday night.

## Hand-set numbers

| Number | Value | From |
|---|---|---|
| Pregame match | 0.1 point, 95% of players | this plan (no source) |
| Seasons won | 3 of 4 | Stage 1's two-thirds, as the range rerun |
| Sleeper-row filter | rows where Sleeper has a projection | Dec 19 result above (the page's actual blend rows) |
