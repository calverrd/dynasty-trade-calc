# Site checks

Run by `.github/workflows/site-checks.yml` on every push to the pages, data or these tests, once a day, and by hand
(Actions → Site checks → Run workflow). A red run means a check failed; open the run's **Summary** to see which.

| Script | What it checks | Fails when |
| --- | --- | --- |
| `check_syntax.mjs` | every inline `<script>` in every page compiles | a syntax error would blank the site |
| `check_data.py` | the JSON in `data/`, `ktc.json`, `ppg.json` and the history files; once the draft file is for the Prospects page's class, every pick matched to the prospect list (a pick that matches no one while an unpicked prospect at his position has the same last name fails: a name form or nickname to add to `sync_boards.py` ALIAS; Dec 14) | a file doesn't parse; pick-odds rows don't add to 100; Year 2–3 odds out of 0–100 or hit above starter; this season's stats file missing. **Freshness** (patch 119), from each file's own timestamp: values, value history, FantasyCalc cache (or any format kept stale) and depth chart over 48 hours old; trade log over 72; rookie big board over 10 days; in season only (Sep–Jan, current stats file not final): projections and streamers over 8 days, the latest Weekly Report, `ppg.json`, the stats file and the prediction log over 10, Year 2–3 odds 2+ weeks behind the stats. **Integrity**: prospect model rows, classes, tiers and odds (0–100, in order); best-two-seasons model lengths, sd and values; Year 2–3 positions, tiers and projections; projection and streamer ranges; age-table cells, the WR next-year formula, `ppg.json` last-season PPG. **College matching** (patch 121): `build.py`'s transfer rule and six name aliases on made-up rows; the eleven fixed breakout ages in `data/predraft_dataset.csv` (seven transfers, four aliases); a note (not a failure) when `data/predraft-wr.json` hasn't been refit to the dataset yet; `predraft-wr.json`'s two season counts (sc, sc6) disagreeing, which means a strict ">" crept back in (patch 122) |
| `check_site.mjs` | the site in headless Chromium at 1280 and 390, with a made-up 12-team league (`fixture.mjs`: owners "Team 1" to "Team 12", players from `ktc.json`), saved and active so it really loads (patch 120); also League's and Scout's sub-tabs, the Weekly Report's sub-tabs and one player card per life stage | the made-up league not loading (12 owners and you, checked first); a page error on any tab, sub-tab or card; a phone screen that scrolls sideways (skipped with a note when Tailwind didn't load); pick odds that differ from `data/pick-odds.json`; a player's latest saved value off his value today (R28-04); Stats → Players renumbering under search (R28-05); the header search missing a valued or a stats-only player (R28-07); next-year odds that differ between card, line and badge, a percent on a last-season row, a WR formula above 89 not shown as 90%+ (patches 118 and 120); the Profile Buckets Tier record off the tier popup; a Profile Buckets year chip that runs backwards or reads "Drafted 2024–2024", or no "Projected" chip with only the projected class picked (patch 121); a ">15" mark or a decimal share in any position's model view, tier popup or the card's tier panel (patch 122) |
| `check_ktc_names.mjs` | the KTC refresh's name matching (`scripts/update-ktc.mjs`): accents, the shared name aliases, two-way players, Sleeper ids kept from the day before | a player would lose or swap his Sleeper id |
| `check_chart.mjs` | the Value chart on the made-up league and a second made-up league (Gemini's audit, Dec 13): every position, owner and strategy-tag filter non-empty and exact, the search, the four sorts and the Picks view's draft order, Show more, the Tier Grid on KTC / FantasyCalc / Blend (every asset once, in its band, its source's number inside the band's printed range, labels, the left-out count, the empty text), SELL flags on the chart (badge or R: SELL tag) and the card, tag rule keys and the chart's pills (records and caveats), a league switch with a team filter on; injected: prospect models gone and back, redraft values gone and back, one season's stats file failing in Career (opened by its own tab), rows under the other spelling; phones at 390 | a filter, sort or band is wrong, a tag or pill disagrees with its rule, the chart is left empty after a league switch, Career waits for good, the phone layout scrolls sideways |
| `check_prospects.mjs` | the Prospects page (Gemini's audit and reviews, Dec 14): the page's odds formula against every row each model file scored with its full fit, and the best-two formula against every projected row (TE on both formats: the disk file, which must carry each fit's own scaling, and the same file with it taken out; the test reads the format itself); WR 14+ never above 12+ (and the cap does something), TE 17+ never above 12+, a missing TE yard share filled and a TE over 258 lb rescaled; each file's last finished season by the builders' rule on the day it was built; the model-shape guard on all four files at once (injected); every position, tier, Pending and QB-type filter non-empty and exact, the search with an apostrophe, every sort over the whole list, Show more (back to page one on any control), all read from the table; the pick editor and WR class ranks (the file's with no edit; with one, up, down or a Pending WR, 1..n with no repeats or gaps, only the moved ones recalculated); edits saved per class; a draft file for this class with a board nickname and a WR no board lists (the listed WRs rank by every WR picked before them), last year's ignored, a 404 TE file, a held WR file (no count until it loads); after the draft on `fixtures/postdraft/` (the builders' own files: board-added players stay, every listed pick lands with the file's odds, the off-board WR moves the ranks, the undrafted say "Not drafted" and read Undrafted, no Player card without a model row); a board file that doesn't load; phones; in the hub, every prospect's player card (Pending ones too) and one real click, an older player's card over a same-name prospect when no class is sent, no card for a prospect request with no row of his class, an exact name before a board nickname, the card's board line by nickname, the nickname lists against `sync_boards.py` ALIAS (read by Python), the tier-record counts against the hub's | a formula drifted from its model file, a guard or fix came undone (each was undone once on purpose and caught), a prospect's card wouldn't open, the page breaks after the draft |
| `check_postdraft.py` | after the NFL draft (Dec 14): `scripts/snapshot_class.py` on `fixtures/postdraft/` (board-added players kept after the list with no order or type, the board nickname matched in the draft file, the model files and KTC, consensus ranks from the board files once the model files drop them, the drafted-class snapshot), before the draft (ranks the model files' own) and the real sequence (after the draft every rank and the board date are the newest pre-draft snapshot's, even with the board moved; one model not regraded keeps its own); `check_data.py`'s draft-name alarm on made-up drafts (a nickname in ALIAS passes, a first-name form and an unaliased nickname fail and name him, NOT_SAME clears a pair) | the snapshot stopped writing after the draft, or the alarm missed (or cried) |
| `check_card_log.mjs` | the weekly trade-card log (`scripts/log/card_log.mjs`, Lab 61 R43) on the made-up league with made-up trades: which trades are logged or skipped, the pre-trade rosters it reads (IR / taxi status and roster counts included), calls equal to the page's own `ideaCard` and to each score's label, page state put back exactly, the data-ready flags (with a stale or missing file injected), nothing identifying written; and the replay (`scripts/log/card_replay.mjs`): equal to the page on the logged trades and on 480 made-up trades, every branch reached, every weight live | a trade is logged wrong or skipped silently, the page is left changed, an id or name gets into the log, or the page's card and the replay disagree (a change to the card's numbers not copied into the replay) |

Notes (hyphens used as minus signs, hyphenated year ranges, "n=" without spaces) are listed in the Summary and never
fail the run.

No real league, team or manager is used, and nothing is written back to the repo. External calls are stubbed:
Sleeper's league endpoints answer from the fixture, FantasyCalc and Sleeper projections fail on purpose (the site
falls back to the repo's copies), fonts and avatars are empty. Tailwind's CDN and Sleeper's NFL schedule load for
real on GitHub's runner.

A red daily run with only "stale:" lines means an updater stopped: the line names the file and when it last updated;
check that workflow's last run in Actions. `SKIP_FRESH=1` turns freshness off for a local run on an old copy.

To get an email when a run goes red: GitHub → Settings → Notifications → Actions, with email on (and "only failed
workflows" if you want only the alarms).

Run locally: `node tests/site/check_syntax.mjs . && python3 tests/site/check_data.py . && node tests/site/check_site.mjs .`
(and `node tests/site/check_ktc_names.mjs .`, `OFFLINE=1 node tests/site/check_card_log.mjs .`, `OFFLINE=1 TW_CSS=<tailwind sheet> node tests/site/check_chart.mjs .`, `OFFLINE=1 TW_CSS=<tailwind sheet> node tests/site/check_prospects.mjs .`, `python3 tests/site/check_postdraft.py .`)
(needs `npm i playwright` and `npx playwright install chromium`; with no network, set `OFFLINE=1` and `TW_CSS` to a
built Tailwind stylesheet).

When a new bug is fixed, add a check for it here so it can't come back quietly.

## Heat colors (Dec 13)

Every tab, in both passes: each visible heat-colored cell (`[data-heat]`) must show its color. The offline Tailwind
sheet sits in a CSS layer, so the page's own color always beat it in OFFLINE runs, while the live CDN's classes are
unlayered and a later `bg-white` won (the phone Stats cards' PPG chips were white on the site). `liveOrder()` appends
plain copies of the background classes heat cells sit on, as the CDN does, before the checks.

## Glass pass (Dec 13)

After the default pass, `check_site.mjs` opens the site again with `?glass=1` (the opt-in Glass style) at 1280 and
390 and checks: Glass is on for the visit without saving it, with `viewport-fit=cover`; the layers stay in order
(header < phone bar < sheets < player card < search); every tab, the League / Scout / Weekly Report sub-tabs and Stats
search have no page errors; nothing scrolls sideways at 390; nothing that wraps a scrolling table has a blur or clips.
The default pass checks that the regular look has no Glass at all. Local run (no CDN, Chrome installed):
`OFFLINE=1 TW_CSS=<tailwind css> CHROME_PATH=/usr/bin/google-chrome PW_MODULE=<playwright index.mjs> node tests/site/check_site.mjs .`

`fixtures/postdraft/` is the four Prospect Model files, the best-two file and a made-up draft file as the real builders
wrote them right after a made-up draft (`fixtures/make_postdraft.py`, which runs the builders on a scratch copy; the made-up draft always has a board
nickname and one WR no board lists). Both
post-draft tests read it. Rebuild it when the class on the Prospects page changes (the Prospects test fails until then)
or when the builders change what they write after the draft.
