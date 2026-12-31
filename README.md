# Dynasty trade calculator

A static site (GitHub Pages: https://calverrd.github.io/dynasty-trade-calc/) for dynasty fantasy football leagues on
Sleeper. It has a trade calculator built on market values (KeepTradeCut and FantasyCalc), plus models that the site
built itself: prospect and Year 2–3 hit odds, weekly projections, a Role Forecast from usage, playoff odds, Streamers,
and the Weekly Report. Builders in `scripts/` run on a schedule in GitHub Actions and write the `data/` files the pages
read. Nothing runs on a server.

This page is the starting point for someone reading the repo cold, including someone who does this professionally.
It says where the numbers come from, how they were checked, and where the evidence is.

## Documentation map

| File | What it answers |
|---|---|
| `NUMBERS.md` | Every hand-set number (priors, cutoffs, tiers, weights, thresholds, season windows, fit settings): its value, what it does, where it came from, and whether it was tested. Numbers with no recorded source are marked that way and put on a rework list. |
| `METHODS.md` | For each model: inputs, target, fit, seasons used, how it was tested, results, known weak spots, and the NUMBERS.md rows behind it. |
| `scripts/backtests/<lab>/` | Each lab's plan and pass rule (written before the run), its code, its printout and a README with the result. |
| `NOTES.md` | The working log for people changing the site: features, data files, workflows, decisions, open items. It is long and chronological, not a methods paper. |
| `CLAUDE.md` | Working rules for anyone changing the repo: how metrics must be stamped, using every season the data supports, documenting every hand-set number. |
| `tests/site/` | Checks run on every change (scripts compile, data files have the expected shape). |

## Data sources

All free and public. No shipped model uses paid data, and none is stored in the repo. Paid college charting data was
tested once in a local lab and rejected (NOTES.md, lab 48); it stayed out of the repo.

| Source | What the site takes from it |
|---|---|
| nflverse (`nflverse-data` releases) | Weekly player stats, snap counts, play-by-play, participation (route counts), injury reports, schedules with closing betting lines, draft picks, combine, player IDs |
| ffverse `ffopportunity` | Expected fantasy points (xFP) per player-game |
| DynastyProcess (`dynastyprocess/data`) | The player ID crosswalk (nflverse to Sleeper and others) |
| FantasyPros weekly expert consensus ranks (DynastyProcess's public copy) | A third source in the weekly projection once the week's ranks are out (since Dec 28 2026); the yardstick for kickers and D/ST |
| sportsdataverse | College box scores and play-by-play for the pre-draft models |
| bigboard.cc | Consensus pre-draft big board ranks (expected draft slot before a class is drafted) |
| KeepTradeCut, FantasyCalc | Dynasty market values (refreshed daily) |
| Sleeper API | Leagues, rosters, matchups, player statuses and Sleeper's own weekly projections |

## Layout

| Path | What's there |
|---|---|
| `index.html` | The hub: calculator, league tools, Scout, Rookies, Prospects, Stats, Weekly Report, How it works. Its model code is inline. |
| `newlook.js`, `newlook.css`, `glass.css` | The site's look on every page; `glass.css` is the opt-in Glass style, loaded only while its switch is on |
| `tidy.js`, `tidy.css`, `tidy-pc.css`, `tidy-look.css`, `tidy-frames.js`, `tidy-frames.css` | New layout, on by default since Dec 30 2026 (DESIGN.md); switched off, the pages are the old look, untouched |
| `report.html` | Weekly Report (the hub's Report tab) |
| `trades.html` | Trade Log: real dynasty trades, search only, no values (the Trades tab's third view) |
| `draft-board.html` | Draft Board (the hub's Draft Board tab) |
| `prospects.html` | 2027 Prospects (prospect-model odds) |
| `rookie-wr-tracker.html`, `rookie-rb-tracker.html`, `rookie-te-tracker.html` | Rookie tabs; their data is embedded in the page and rewritten by the Tuesday refresh |
| `rookies-beta.html` | Rookies 2.0 Beta (the Rookies tab's second view) |
| `beta-classes.js` | The class menu of the two beta views, Rookies 2.0 Beta and Prospects 2.0 Beta: one class, any set of them, or all |
| `bucket-explorer.html` | Profile Buckets: the prospect models' tiers, every class's players, and Compare |
| `ktc.json`, `ktc-history.json`, `fc-history.json`, `depth.json`, `draft_latest.json` | Written daily by `update-ktc.yml`: KTC values and history, FantasyCalc history, depth charts and injuries, draft picks. Kept at the top level because the pages and workflows read these paths. NOTES.md section 4 says what each holds. |
| `ppg.json`, `signals.json`, `bf.json` | Written by the Tuesday refresh (`stats-refresh.yml`): veteran PPG, the rookie signals, each RB's backfield share. NOTES.md section 4. |
| `data/` | Every other file the builders write and the pages read (NOTES.md section 4) |
| `scripts/` | The builders: `proj/` weekly projections and Streamers, `predraft/` prospect models, `y2/` Year 2–3 odds, `report/` Weekly Report, `refresh/` rookie tabs and checks, plus value, stats, signal and trade-log builders |
| `scripts/backtests/` | Labs: one folder per test |
| `.github/workflows/` | The schedules that run the builders |

## How results are checked here

These are the house conventions. Each lab's README states which ones it used and its exact numbers.

- **Out of sample only.** A model is graded on seasons or draft classes it never saw. That's either leave one season
  (or class) out, or walk-forward, where each season is predicted by a fit on earlier seasons only.
- **Every season the data supports, from 2011 on** (the floor, CLAUDE.md rule 5, Dec 28 2026). A lab that uses fewer names the years and the reason before it runs. Allowed
  reasons are a data limit, an unfinished season, or a holdout kept back on purpose.
- **Plan first.** The plan, its pass rule and the clock time go in the lab folder before any result is seen. Step 0
  reproduces the shipped numbers exactly before anything new is tried.
- **Metrics.** Log loss or Brier score for odds, mean absolute error for points, within-class rank correlation
  (Spearman) for rankings, AUC where stated (pooled across classes unless the text says within class). Calibration is
  checked by band: said vs did, within 5 points, the top band especially.
- **Uncertainty.** Ranges come from resampling whole seasons, classes or players (usually 5,000 draws), never single
  rows. When several variants are tested at once, the bar is Bonferroni-adjusted.
- **Population, target and date stamped.** Every quoted metric names its population filter, its target definition
  and its data snapshot, printed by one script run.

## Glossary

| Term | Meaning on this site |
|---|---|
| PPR | Full point per reception scoring. TE figures add 0.5 a catch (1.5 a catch) where stated. QB marks use 6-point passing TDs. |
| Hit / Starter marks | A Year 1–3 season at Hit: WR 14+, RB 15+, QB 20+, TE 12+ PPG. Starter: WR 12+, RB 12+, TE 10+, QB 16+. The older rookie tracker pages use their own 12+ definition (see Known gaps). |
| B2S | Best two of a player's first three NFL seasons, averaged (PPR PPG; 7+ games, Weeks 1–17; a shorter season counts as 0). |
| xFP | Expected fantasy points for a player's usage in a game (ffopportunity). |
| Role Forecast | A usage score (RB, WR, TE) from snap share, rush share, target share, air-yard share and PPR PPG, fit to predict PPR points a game over the next four games. The page shows the score with the PPG it points to. |
| Year 2–3 odds | For a drafted player, the odds his best season in Years 2–3 reaches the Hit mark |
| Blend | KTC and FantasyCalc values combined. FantasyCalc is mapped onto KTC's scale by player rank, then the two are mixed by the blend weight. |
| Walk-forward | Each season predicted by a model fit on earlier seasons only |

## Known gaps

These are listed so a reader doesn't have to find them.

- **The register isn't finished.** `NUMBERS.md` covers every prior and the weekly projections folder so far. Some numbers
  there have no recorded source; they're on its rework list to be tested in January. Model changes wait until after
  the fantasy playoffs.
- **Some labs don't run from the repo as they are.** They read local caches of the public files above. Their scripts
  document the method and their printouts hold the numbers. A lab's README says when this is the case.
- **The pinned Year 2–3 AUC table** (NOTES.md 6a) was reconciled against a panel export that isn't in the repo, so
  part of it can't be reproduced from here today.
- **Older stats seasons have gaps at the source.** The Stats tab goes back to 1999, but routes start in 2016, snap counts
  in 2012–13, and targets are missing for 2003–2008. Unrecorded values show as "—" (NUMBERS.md, Stats files).
- **Two meanings of "hit".** The older rookie tracker pages (`rookie-*-tracker.html`) use a 12+ PPG hit, while the rest
  of the site uses the marks in the glossary.
