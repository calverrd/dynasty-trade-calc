# Lab 61 — the calculator's ungraded rules (plan, filed Sun Dec 13 2026, before any run)

Three rules on the trade card and League tab were set by hand and never graded as cut points: R42, R43 and R44 in
NUMBERS.md's rework list. None is a bug, since each tag's record already shows on the page (STRAT_TRACK, the card's
disclosed weights, the team-type note). The tests need history this workspace doesn't have today, so this plan names
the data, the method and the pass rule for each, so each one runs as written.

## R42 — strategy-tag cut points (N85)
- **Data:**
  - **To rebuild:** the 2020–2025 backtest `scripts/backtests/strategy_tags/ctags_backtest.py`. Its inputs were built
    in a sandbox that's gone: the FantasyPros rest-of-season rank archive (`rp_archive.csv`, `rp25_*.csv`), the id map
    and the nflverse weekly files.
  - **Already here:** DynastyProcess's history (values-players.csv by commit) and its FantasyPros archives are in the
    local clone of github.com/dynastyprocess/data, which this workspace can reach.
  - **The first step:** rebuild the inputs into `scripts/backtests/lab61/inputs/` (gitignored), regenerate
    `ctags_trim.pkl`, and reproduce `cuts_out.txt` to the digit (Step 0). No Step 0 match, no test.
- **Grid** (fixed now): rank gap 4 / 5 / 6 / 8 (per position as shipped: QB, TE vs RB, WR); starter ranges ±20%;
  young ages ±1 year.
- **Method:** each tag's edge at its own horizon (as `cuts.py`), walk-forward. Pick on 2020–2022, score on 2023–2025.
- **Pass rule:**
  - Change a cut only if its 2023–2025 edge beats the shipped cut's, with a 95% interval (bootstrap by player) that
    excludes 0, and the tag keeps at least 60% of its shipped count.
  - Otherwise keep it.
  - One change at a time, in the order the tag's count is largest.

## R43 — trade card weights (N86)
- **Why no history:** the card reads each team's lineup, timeline and fit, so grading it needs rosters at the trade
  date. The trade log has no rosters or league ids, by design.
- **Data, forward:** add to the Tuesday prediction log (`pred-log.yml`; not built yet) a record, for every real trade
  in the owner's four leagues that week, of:
  - the card's call for each side and the four reads (Market, Hold, This season, Hit);
  - both sides' assets, with KTC and FantasyCalc values that day.
- **Grade:** at 6 and 12 months, against what the assets' values did (the same target as the Hold read's 58% / 61%).
- **Pass rule:**
  - Before a call can change, a weight must beat the card's current call on at least 60 graded trades, with the
    right-rate difference's 95% interval (bootstrap by trade) above 0.
  - Until then the card keeps saying its weights are judgment.
- **First grade:** June 2027 (6 months).

## R44 — team types (N94)
- **Data:** run in GitHub Actions, the only place Sleeper is reachable from (as Lab 59 did), with pooled output only.
  - **Seasons:** the owner's leagues' 2023–2025 seasons.
  - **From Sleeper:** each team's roster at Week 5 and its final standings.
  - **Values:** DynastyProcess values on that date (the local clone's history, uploaded as an artifact).
- **Method:** label each team as the page does (`teamArchetype`, the same thresholds: 55 / 58 / 60% and 36 / 40%).
  - **"Right" for Contender:** a top-half finish that season.
  - **"Right" for Rebuild:** a bottom-half finish, or the team's value rising over the next 12 months.
  - **Then:** the thresholds ±3 points.
- **Pass rule:**
  - Change a threshold only if a variant's right-rate beats the shipped one by 5+ points on the pooled seasons, with
    the difference's 95% interval (bootstrap by team-season) above 0.
  - Fewer than 60 labelled team-seasons means no test.

## Order
R42 first: its data is already local and it only needs a rebuild. Then R44: it needs a new Actions runner. R43 only
gathers data from now on.

## R44 amendment (filed Sun Dec 13 2026 4:56PM CT, before any R44 run or runner existed)
Corrections to the R44 section above, made while writing its runner. Nothing has been labelled or graded yet.

- **The thresholds were misstated.** "55 / 58 / 60% and 36 / 40%" isn't what the page does. `teamArchetype`
  (NUMBERS.md N94):
  - **Contender:** win% 58%+ after 4+ games, or 50%+ with a top-quarter lineup; before 4 games, a top-third lineup.
  - **Rebuild:** win% 36% or less, or 42% or less with a bottom-35% lineup; before 4 games, a bottom-third lineup.
  - **Retool:** the rest.
  - **The grid, corrected:** each win% line ±3 points, one at a time: 58 → 55 / 61, 50 → 47 / 53, 36 → 33 / 39,
    42 → 39 / 45. The lineup cuts are held.
- **Two checkpoints a team-season, graded apart** (never pooled, so no team counts twice):
  - **Week 1:** before any games, so the lineup-only rules. Roster from the Week 1 matchups. Reported only: the grid
    doesn't touch these rules.
  - **After Week 4:** the win% rules. Record from Weeks 1–4, with median-game results where the league uses them (as
    the page counts them). Roster from the Week 5 matchups. The pass rule applies here.
- **The lineup measure:** the page uses FantasyCalc redraft values once they're loaded, and dynasty starting value
  before that. History has no redraft values, so the runner uses the page's dynasty path:
  - **Values:** DynastyProcess values (`value_1qb` / `value_2qb` by the league's format), from the last snapshot on
    or before Sep 7 (Week 1) or Oct 8 (Week 5) of the season.
  - **Ids:** mapped through DynastyProcess's `db_playerids` (`sleeper_id` → `fantasypros_id`).
  - **Lineups:** the page's own `solveLineup` and `teamArchetype`, read verbatim from index.html, on the league's
    starting slots as the page reads them (`fetchSleeperLeagueMeta`'s `validSlots`).
- **The window (house rule 5):** every finished season the owner's league chains reach (`previous_league_id`), not
  just 2023–2025. DynastyProcess's history starts Apr 2019, so 2019 at the earliest. 2026 isn't finished, so it's out.
  The printout states the seasons and counts found.
- **Where it runs:** Actions clones github.com/dynastyprocess/data itself (public, file history only), instead of
  uploading the local clone.
- **"Right", defined:**
  - **Finish:** the regular-season standing (wins, then points for; median games included where the league uses
    them). Top half = rank ≤ teams / 2.
  - **Rebuild's "value rising":** the team's share of its league's total roster value (DynastyProcess; every
    rostered player; picks aren't in matchups, so not counted). Week 5 next season against Week 5 this season, same
    roster id. A team with no next season is left out of that half and counted. Each half of the Rebuild rule
    (bottom half, value rising) is also reported on its own.
  - **Retool:** not graded; counts reported.
- **A coverage rule, added** (a stricter line always looks more right): a variant must also label at least 80% as many
  team-seasons as the shipped line. The rest of the pass rule is unchanged: 5+ points better on the pooled seasons,
  the difference's 95% interval above 0 (bootstrap by team-season, 2,000 resamples), 60+ labelled team-seasons.
- **Also reported:** the same interval bootstrapped by league-season. Teams in one league-season share one standings
  table, so by team-season is too narrow; with only one or two dozen league-seasons, it's a rough check.
- **Output:** pooled numbers only (public Actions log). No league id, name, team, user or per-league row.

## R44 second amendment (filed Sun Dec 13 2026 5:10PM CT, before any run on real seasons)
Found by the runner's self-test on made-up seasons (`r44.mjs --selftest`; no real league read yet). After exactly 4
games, win% can only be 0, 25, 50, 75 or 100% (eighths with median games). So moving the 58% or 42% line by 3 points
can't change a single label after Week 4, and most of the grid would test nothing. The page labels teams all season,
so:
- **Checkpoints:** after Weeks 4, 6, 8 and 10 (those before the league's playoffs). Each uses the record through that
  week, the roster from the next week's matchups, and the last DynastyProcess snapshot on or before Sep 7 + 7 days a
  week (after Week 4: Oct 5, which replaces the first amendment's Oct 8). Week 1 stays as filed: reported only.
- **Pooling:** the pass rule pools the four checkpoints. Every checkpoint of a team-season counts, and the bootstrap
  resamples team-seasons (all of a team-season's checkpoints together), or league-seasons for the rougher check. No
  team-season counts as several independent cases.
- **The minimum:** 60 team-seasons with the label at one checkpoint or more, under the shipped line.
- **Unchanged:** the value-rising half of Rebuild still compares Week 5 next season with Week 5 this season (snapshot
  on or before Oct 5).
- **Also reported:** each checkpoint's shipped right-rates on their own.

## R44 third amendment (filed Sun Dec 13 2026 5:36PM CT, before any run on real seasons)
From Gemini's review of the runner (Dec 13), checked here by counting every reachable win% (no real data). At the
even weeks 4/6/8/10, three grid moves can't change a label in a league without median games: 58 → 55, 42 → 45, and
50 → 47. The last can't change one in any league: no record from Week 4 to Week 14 lands in 47–50%, ties aside.
- **Checkpoints:** every week from 4 to 10 (seven), pooled as before. Each week uses its own record, next week's
  matchup roster and its own snapshot date. With odd weeks in, every move but one changes labels in leagues without
  median games.
- **The 50% line moves down to 44%, not 47%.** 44% is the first line below 50% that a league without median games
  reaches by Week 10 (4–5 after 9 games). The other seven moves stay at ±3 points.
- **Also reported (pooled):** whether Sleeper's matchup rosters include IR and taxi players. The page's dynasty
  lineup path counts every rostered player, as the runner does; the count shows whether a matchup roster is that
  same set.

## R43 logging spec (filed Sun Dec 13 2026 6:55PM CT, before any trade is logged)
The R43 section above calls for a weekly record of the card's call on every real trade in the owner's leagues, graded
at 6 and 12 months. This is how that record is made. It changes nothing on the page. The only page change is that the
card's dry mode, which the Trade Finder uses, now also returns the Market and This season reads (`val`, `nowP`).
That change was checked against the version before it on 30 calculator states at 1280 and 390: page text and pixels
identical.

- **Where:** `scripts/log/card_log.mjs`, called by the weekly prediction log (`page_log.mjs`, `pred-log.yml`) for each
  built-in league after the page has loaded it. Records go in that week's `data/pred-log/<date>.json` under each
  league's `cards`.
- **Which trades:** every completed two-team trade in the league's last 8 days. The runs are weekly; one day of overlap
  covers a late run, and the grader drops repeats by trade code. Trades with 3+ teams, with an asset the page doesn't
  value (a drafted pick, a retired player), or with a team the page can't find are counted and skipped.
- **How the card is read:** exactly as the page reads it when a past trade is opened in the calculator from the trade
  history. Side A is the first team and sends what the second team received; the call comes from the page's own
  `renderTradeTake` in dry mode, as the Trade Finder's `ideaCard` gets it.
  - **Before the call:** the two teams' rosters and the page's ownership map are put back as they were before the trade
    (each team's players minus what it received, plus what it sent), so the card reads both teams' timelines,
    lineups and fit as when the trade was offered.
  - **After the call:** everything is restored exactly; the self-test checks this.
  - **Values:** those of the logging day, within 8 days of the trade. The page has no older values.
- **Each record:**
  - **The trade:** the trade log's one-way code (the same hash, so it joins `data/trades`; the Sleeper transaction id
    is never written) and its time.
  - **For each side:** what it received (Sleeper player ids and picks as season.round), with each asset's KTC,
    FantasyCalc and Blend values that day.
  - **The card, for each side:** the call; the score and the score before any cap; the team type it used; the points
    by category (value, sources, this season, 2-year value, fit, aging, roster, rookie, picks, depth, 30-day move); and
    the four reads (Market %, Hold %, This season %, Hit = expected hits received minus sent).
  - **Settings:** the league's format is already in each league's entry. The value source, blend weight and fair
    range in force are logged per league.
- **Not written:** league ids or names, team names, usernames, roster numbers, which side is the owner's, the card's
  text lines (they name teams and players), or Sleeper's transaction id.
- **Grading (unchanged from R43 above):** at 6 and 12 months, against what each side's received assets' values did
  (the same source's values then); first grade June 2027; the pass rule as filed.
- **Note (filed Sun Dec 13 2026 7:03PM CT, before any trade is logged):** the prediction log runs January and September–December only, and
  dynasty leagues trade all year. So the card log runs every week: February–August the weekly job logs the trade cards
  only (`CARDS_ONLY`, a second schedule in `pred-log.yml`). Nothing else in this spec changes.

## R43 logging spec, amendment (filed Sun Dec 13 2026 7:47PM CT, before any trade is logged)
From Gemini's audit of the logger (Dec 13), each point checked against index.html before this was filed. Nothing has
been logged on a real trade yet (the logger isn't pushed).
- **The window: 14 days, not 8.** One missed or late weekly run would otherwise lose a week's trades. A trade inside
  two runs' windows is logged twice; **the grader keeps each code's earliest record** (the one closest to the trade:
  rosters one trade deep, values nearest the trade date). The 14 is a hand-set number (NUMBERS.md).
- **The undo carries every roster field the card reads**, not only `T[k].ids` and `OWN`. Each moved player's IR or
  taxi status (`T[k].res` / `T[k].tx`) moves back with him, as he is now on the team that holds him, and the
  active-player and IR counts (`T[k].nAct`, `T[k].nRes`) change by the players moved. The card's open roster spots
  read `nAct`. "Status travels with the player" is a stand-in: the sender's status for him before the trade isn't kept
  anywhere. The roster-keyed caches the card can read (`TS_CACHE`, `FA_CACHE`, `REP_CACHE`, `ARCH_CACHE`) are cleared
  before and after each trade.
- **The card waits for its data.** Before reading any card, the logger waits (up to 45 seconds per league) for
  everything the card reads that loads on its own: Year 2–3 odds, the four prospect models, the age curves (the Hold
  read and the 2-year value), the pick odds, the depth chart's injury list, FantasyCalc's redraft values (the This
  season lineup), and the league's matchups (the This season scale). Each league's entry records which of these were
  there (`ready`). February–August the weekly job skips the sections that waited for these before.
- **Raw inputs, so a reweighting can be recomputed exactly** (R43's pass rule tests weights; points by category
  can't be rescaled, since value and 2-year value are squeezed and several lines are clamped or capped). The card's
  dry mode also returns, for the trade: the bigger side's value, each source's signed edge, how many sources vote,
  whether KTC and FantasyCalc split sharply, and the league-depth factor; for each side: its value edge, 2-year change,
  This season change and the scale on it, the vote counts, incoming players out long-term, the fit flags (fixes a
  weak spot / opens a hole), cut cost, free-agent gain, incoming players who don't start, the 2028+ pick value moved,
  the net player count, the aging share and the young-contender flag. Settings add each source's value adjustment.
- **`scripts/log/card_replay.mjs`** recomputes a side's points, score and call from those inputs and a set of weights.
  At the page's own weights it must equal the page's score: the self-test checks this on the logged trades and on
  many made-up trades, and fails if any category's branch is never reached (or names the ones the made-up league
  can't reach and why).
- **Unchanged:** which trades are logged, how the card is read, what is never written, the grading and the pass rule.

- **Correction (filed Sun Dec 13 2026 8:13PM CT, before any trade is logged), from Gemini's second check:** two lines of
  the amendment above misstate what the code does, and one gap is closed. (1) The age curves: the card's 2-year value
  and the Hold read use the page's own age table (`AGE_2Y`), not `data/age-curves.json`; the log still waits for that
  file (the sell table and next-year odds), which the card's points don't read. (2) FantasyCalc's redraft values are
  recorded in `ready`, not waited for: they come with the FantasyCalc values the page loads before any league. (3) The
  page turns a failed matchup fetch into an empty week, so matchups can be there with no scores; `ready.scaleWeeks`
  records the weeks of scores behind the This season scale (0 = the starter-count fallback). Nothing else changes.

## R42 result (Dec 19 2026; r42_grid.py, r42_out/)

- **Step 0 passed:** the rebuilt inputs reproduce cuts_out.txt to the digit (r42_out/STEP0.md).
- **Grid:** 10 variants, one change at a time.
  - Gap per group: QB + TE 4 / 6 / 8, RB + WR 4 / 5 / 8.
  - Starter ranges × 0.8 / × 1.2.
  - Young ages −1 / +1.
  - Each tag is scored at its own horizon, picked on 2020–2022 and scored on 2023–2025, against the Hold medians of the
    shipped run.
- **Result: no change passes. Every shipped cut stays.**
- **Correction made before any decision.** The first grid run let each variant's own Hold group set its baseline.
  Two "changes" passed there (rsell_age at gap RB + WR 4, csell_ir at starter range × 0.8), but each tagged exactly
  the same players as shipped (same n). They passed only because the comparison group moved. With the shipped Hold
  medians held fixed, neither passes. Both runs are in r42_out.
