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

## Hand-set numbers

| Number | Value | From |
|---|---|---|
| Pregame match | 0.1 point, 95% of players | this plan (no source) |
| Seasons won | 3 of 4 | Stage 1's two-thirds, as the range rerun |
