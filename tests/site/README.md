# Site checks

Run by `.github/workflows/site-checks.yml` on every push to the pages, data or these tests, once a day, and by hand
(Actions → Site checks → Run workflow). A red run means a check failed; open the run's **Summary** to see which.

| Script | What it checks | Fails when |
| --- | --- | --- |
| `check_syntax.mjs` | every inline `<script>` in every page compiles | a syntax error would blank the site |
| `check_data.py` | the JSON in `data/` and `ktc.json` | a file doesn't parse; pick-odds rows don't add to 100; Year 2–3 odds out of 0–100 or hit above starter; this season's stats file missing |
| `check_site.mjs` | the site in headless Chromium at 1280 and 390, with a made-up 12-team league (`fixture.mjs`: owners "Team 1" to "Team 12", players from `ktc.json`) | a page error on any tab; a phone tab that scrolls sideways; pick odds that differ from `data/pick-odds.json`; a player's latest saved value off his value today (R28-04); Stats → Players renumbering under search (R28-05); the header search missing a valued or a stats-only player (R28-07) |

Notes (hyphens used as minus signs, hyphenated year ranges, "n=" without spaces) are listed in the Summary and never
fail the run.

No real league, team or manager is used, and nothing is written back to the repo. External calls are stubbed:
Sleeper's league endpoints answer from the fixture, FantasyCalc and Sleeper projections fail on purpose (the site
falls back to the repo's copies), fonts and avatars are empty. Tailwind's CDN and Sleeper's NFL schedule load for
real on GitHub's runner.

Run locally: `node tests/site/check_syntax.mjs . && python3 tests/site/check_data.py . && node tests/site/check_site.mjs .`
(needs `npm i playwright` and `npx playwright install chromium`; with no network, set `OFFLINE=1` and `TW_CSS` to a
built Tailwind stylesheet).

When a new bug is fixed, add a check for it here so it can't come back quietly.
