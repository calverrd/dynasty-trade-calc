# NOTES — read this first

Single source of truth for every chat that works on this repo. **Read it before changing anything, and update it when you finish.**
Last updated: see `git log -1 -- NOTES.md`. Since the January merge this one copy has both: the site's own fixes from `main` and the lab entries from `swarm/dec-updates`.
The two join at the January merge.

> This repo is **public**. Keep league strategy, trade plans and notes about other managers out of it. Those live in the owner's private doc.

> **Hand-set numbers:** every number someone chose (priors, cutoffs, tiers, weights, thresholds, season windows) is listed in `NUMBERS.md` with its source, or marked as having none and put on the rework list (CLAUDE.md rule 6).

---

## 0. Hard rules (learned the hard way)

1. **Work from the live files.** Several chats push to this repo, often on the same day. Before editing, get the current version from GitHub (see section 1), check `git log` / the commit history for recent work, and edit *that*.
   - Nov 25: a chat uploaded a stale `index.html` and workflow and wiped two days of features. It was restored with a 3-way merge.
2. **Upload only the files you changed**, and before pushing, diff them against live `main`. The diff should contain only your change.
3. After pushing **any rookie page**, run the `rookie-refresh` workflow so its embedded `DATA` is current again.
4. After pushing, confirm on the live site and check the browser console for errors.
5. Update this file (sections 3–8) in the same push when you add a feature, file or workflow.

## 1. How to read and push

- **Repo:** `calverrd/dynasty-trade-calc`
- **Live site:** https://calverrd.github.io/dynasty-trade-calc/ (GitHub Pages; deploys about 1–2 minutes after a push)
- **Reading live files**, by session type:
  - Some sessions can reach GitHub from the shell. Test with `git ls-remote https://github.com/calverrd/dynasty-trade-calc`. If it works, `git clone` and `git diff origin/main`.
  - If the shell has no network, fetch `raw.githubusercontent.com/calverrd/dynasty-trade-calc/main/<file>` from a github.com tab with Claude in Chrome's javascript tool.
- **Pushing:** `git push` from the clone, only after the owner types `push` (CLAUDE.md rule 1). Fixes: a branch off `origin/main`, then
  `git push origin HEAD:main`. Labs and plans: `swarm/dec-updates`. **Only if a session has no git access,** Claude in Chrome on GitHub's upload page:
  1. Go to `github.com/calverrd/dynasty-trade-calc/upload/main[/subfolder]`. Use `/scripts` and `/.github/workflows` for files in those folders; each folder is a separate commit.
  2. Find the file input, then use `file_upload`. Only paths inside the session's working folder are allowed, not `/tmp`.
  3. Type a commit message and **click** "Commit changes". Pressing Enter doesn't submit.
- **Running a workflow:** open Actions, pick the workflow, click "Run workflow" (sometimes it takes two clicks), then the green Run button.
- **Chrome:** it disconnects when the owner is on his phone. Stage the files and ask him to come back to the computer. Two browsers may be connected; use whichever `list_connected_browsers` shows.

## 2. Leagues (on Sleeper)

Repo docs call the leagues League A–D, with no league names or ids (owner's rule). **Since Dec 30 2026 none of them is in the public code** (owner: "I'd prefer if they were taken out"): a browser knows the leagues
saved in it and no others. The owner's list is a link the site makes (+ League, "Copy a link to my leagues"), kept as the Actions secret `MY_LEAGUES` and, on a computer, in `~/.dtc_my_leagues`; its order is A, B, C, D (scripts/my_leagues.mjs).
League A–C's house rules are in index.html's `HOUSE`, by a short code of the league ID (`lgCode`; no lock, see "No league is built in"). League D (added Dec 7) has no house rules and no row here yet.

| League | In the link | Format | Notes |
|---|---|---|---|
| League A | 1st | 12 teams, superflex, TE +0.5/rec; 6-team playoffs (2 byes, re-seeded), one-week rounds, no trade deadline | **Rookie draft order: lowest Max PF first** (owner, Nov 25; `draftOrder: 'maxpf'`) among the teams that miss the playoffs; the playoff teams after them in the order they go out, champion last (Dec 24, from its three drafts since 2024; `playoffRun`). |
| League B | 2nd | 24 teams, 1 QB, TE +0.5/rec; starts QB, RB, 2 WR, TE, 2 FLEX; 6 bench + 3 taxi, no IR | Valued as **superflex**: 24 starting QBs is the same QB demand as a 12-team superflex league. Picks are mapped onto the 12-team curve by overall pick number. Two 12-team divisions with promotion/relegation (Sleeper division 2 = "Top Division", 1 = "Bottom Division"; 2 move each way every year). **Playoffs (rules sheet): 8 teams = top 6 of the Top Division + top 2 of the Bottom Division, seeded in that order** (`QUOTA_LOTTERY_RULES` in `index.html`; reproduces Sleeper's 2025 first round exactly), re-seeded, one-week rounds, consolation losers bracket (`playoff_type` 1). Weekly median game (two results a week). Trade deadline Week 12; 24-hour counteroffer rule. **Rookie draft order: the bottom 10 go into a weighted lottery for the top 10 picks** (owner, Nov 25): slots are projected by standings, with teams outside the current quota playoff field first (1.01–1.16) and the field last (1.17–1.24), each worst-first (`draftLottery: true`; from the first playoff result on, the field goes in the order the teams go out, champion last: Dec 24, from its three drafts since 2024), and the playoff card's last column is "Last place", not the 1.01. |
| League C | 3rd | 12 teams, 1 QB, full PPR, no TE premium; starts QB, 2 RB, 2 WR, TE, FLEX, K, DEF; 5-round draft; trade deadline Week 13 | The owner's phone kept losing it when added with + League (browser storage), which is why the leagues were built into the page from Nov 25 to Dec 30; the bookmarked link does that job now. **Playoffs:** 4 divisions of 3 (1–2 = East, 3–4 = West); the top 2 of each make it; round 1 is each division winner vs its sister division's runner-up, then the East and West winners meet, final East vs West; fixed bracket (`DIV_BRACKET_RULES`; reproduces Sleeper's 2025 bracket exactly). **Draft:** the 4 non-playoff teams play a Toilet Bowl for picks 1–4 (winner 1.01); playoff teams eliminated before the final pick 5–10 worst record first (lower points break ties); runner-up 11, champion 12. In-season projection: Toilet Bowl teams best-first at 1–4, then the field worst-first; from the first result on, the brackets say who can still land where (Dec 24); the playoff card hides the 1.01 column. |

## 3. Site map

Every page has `<meta name="robots" content="noindex, nofollow">` in its `<head>` (added Nov 25), so search engines leave the site out and it stays a link-only tool. Keep it on any new page. (A project site can't use robots.txt; that would have to sit at the root of calverrd.github.io.)

**`index.html` — hub and trade calculator.** One file. Tabs:
- Trade chart
- Trade calculator
- League
- Scout & Waivers
- Weather (Weekly → Weather, Dec 23 2026: `renderWeather`; data/venues.json, data/weather-effect.json, and the forecast service, asked by the visitor's browser)
- Profile Buckets
- Rookies (one tab; a QB / WR / RB / TE switcher, `#rookiePosBar`, over the four Year 2–3 odds cards, `renderY2`. Internal tab ids stay `qbs` / `rookies` / `rbs` / `tes`, so those hashes still open the right position; the Rookies tab reopens the last one, `dtv_rookie_pos`.)
    - **QB (Dec 9, patch 81):** y2_model.py QB block (20+ / 16+ with 6-point passing TDs; a game = a pass or a carry; pdl + ppg + A) and y2_stage2.py QB (F + N; QBs who sat as rookies are listed with `sat` and start from their pre-draft odds, with a `sat` input). The Rookies card reads per-position marks (`P.marks`, QB 12-26) where the file's shared `marks` lack the QB mark.
    - **Retired Dec 9 (patch 79):** the two folds under each card: the Game 4 weekly odds chart (`renderRookieOdds`, `ROK`, data/rookie-odds.json; 12+ PPG in Years 1–3) and the Model B Week 4 / Week 8 tracker iframes (rookie-wr/rb/te-tracker.html). The hub no longer loads either. The tracker pages, rookie-odds.json and the refresh steps that write them stay until the January cleanup (two workflows to edit). `rokOpen(p, pos, yr)` now takes the Year 2–3 data's season and loads that stats file on the first tap.
- Prospects
- How it works

The embedded tabs are iframes. They talk to the hub with `postMessage`: `dtc-league` (teams with fit/send/recv/arch, plus players), `dtc-theme`, `dtc-height`. The hub makes each frame as tall as its page, so the hub does the scrolling and the frame never does. Two rules keep it so (Dec 30, `tests/site/check_frames.mjs`): the height is rounded **up** (`offsetHeight` rounds to the nearest pixel, so a fraction under a half was lost) and any change of a pixel or more counts, and in the hub the framed page has `overflow: hidden` on its own `html` (Real trades gets it from the hub, once it's sized). Without them the frame is up to 0.41 px short at about half of a phone's widths (measured), and an iPhone most likely gives it the swipe: the draft list sprang back each time (the owner's recording, Dec 30). The Weekly Report had the same on Dec 9 (W-08) and was the only page mended then.

**Glass (Dec 12, owner's request; opt-in style):** `newlook.js` links `glass.css` and sets `html.glass` only while localStorage `dtc_glass` = '1'. The switch is the header's Glass button on desktop and More → Glass on phones (`glassSync` / `glassToggle` beside the theme button's handler); the storage event carries it to the embedded pages. Off = the plain New look: checked by pixel and page-text diff at 1280 and 390, light and dark, on four tabs, where only the new button differed (plus 1–2 colour-level antialiasing noise). Style only: frosted header, phone bottom bar (a floating capsule), menus, sheets, search and player card; content cards stay opaque with 18px corners. The header menus are nearly solid on purpose: a blur can't reach past the frosted header they sit in.
**Stats card colors (Dec 13, owner's report from his phone):** under "All" the phone cards' boxes that weren't All-table
columns (QB Cmp/Att, Pa Yd, Pa TD, INT, EPA/G; WR/TE Tgt%, AY%, WOPR, Tgt/Snap, Re TD; RB Rush%, Tgt%; Role Fcst) had no
color scale (`heatKeys` came from the table columns only), and the PPG chip kept `bg-white` beside `data-heat`, which the
live CDN's unlayered `.bg-white` beats (the offline layered sheet hid it). Fix: `heatKeys` also takes every `ST_SETS` key (since Dec 29 every rate column of each position, `colsOf`: the boxes are gone);
the chip drops its white class when colored, as the boxes do; Pts takes the PPG color. Under a position filter nothing
changes (same within-position ranking). check_site.mjs now fails on any heat cell not showing its color (tests/site/README.md).

**The header on a computer (Dec 25, owner: "one thing to look into is making the header smaller on a web browser. it takes up a lot of space"):**
two rows are now one: 127 px tall became 62 on a 1280 px window (169 became 110 at 1024, where the menus keep a row of their own under 1230 px). In the row: the league menu, the sync label over the KeepTradeCut and
FantasyCalc links (FantasyCalc's terms ask for one in view), the three page menus, Search (its icon alone from 1230 to 1359 px, and while "+ League" is in the row), settings, ? and Sync. The settings button (`#hdrSet`) opens the rest: the league's format (from 1360 px; narrower, the league menu's tooltip says it), value
settings, + League, light / dark, Glass and its slider. It is the value settings' own fold (`dtv_vals_open`), so it stays as it was left. A first visit, or a league with nobody marked as you, keeps "+ League" in the row
(`hdr-new`). How: CSS in index.html from 768 px up; the boxes the pieces sit in are taken out of the layout (`display: contents`, class `hdr-r1`), so the markup and the phones' header stay as they were (32 phone pictures,
360 to 767 px, usual and New layout, plain and Glass, shut and open: every word and position the same, 26 identical to the pixel, six off by a shade of 1 or 2 in 255). The league's name is the menu; the h1 is still there for a
screen reader. check_header.mjs tests it with the longest league, page and sync wording.

**New layout for phones (Dec 24, owner: "What if we create the new ui as a toggle, like we did when we first built the glass option before we made it the standard?"; opt-in until Dec 30, now the default):**
**The default since Dec 30 2026** (owner: "make New layout the default for everyone", and then: "i'd just have everyone use the new layout and phase out the old"): `wanted()` in tidy.js and tidy-frames.js reads anything but a saved 'off' as on. The switch
writes 'off' since that day; the '0' it wrote before doesn't count, so whoever had switched it off is on it too. The switch stays as a way back until after Week 18, then it and the old look are taken out (January). Its sheets are asked for with `blocking="render"`: on a slow line Chrome drew the page before they were in, half built, with arrows as big as a phone's screen. Tests open the pages as a visitor gets them;
`LOOK=old` in front of one runs it with the layout off, and check_header part D (the phone's old header) always does. Below, "on (= '1')" and "off unless" are from before.
`tidy.js` adds a "New layout" row to the phone's More menu. On (localStorage `dtc_tidy` = '1', under 768px wide only) = `html.tidy` + `tidy.css`; `?layout=1` / `?layout=0` = this visit only (sessionStorage
`dtc_tidy_visit`). Off = nothing asked for, nothing added but that row. In the page itself there is one line, the script tag. What it does: one bar at the top (the section's name, the league as a picker, help, search,
settings), a row of tabs for the pages that go together, five buttons at the bottom (My Team, Trade, Players, Models, More), slim rows on League → Rankings and Trade Chart. It draws no number and moves no control: its buttons
press the page's own (`GROUPS` says which page sits where; **a new page needs a place there**, check_tidy.mjs fails until it has one). The settings button brings back the usual header rows; the value settings it unfolds are folded
again, so the saved fold (`dtv_vals_open`) stays as it was. The ? opens "How to use this tab", or on League the open sub-tab's own notes. Always in view: the KeepTradeCut and FantasyCalc links (FantasyCalc's terms ask for one
near the data) and whatever the sync pill says that isn't Live or Ready in green, or Syncing…; a tap on that opens Sync. Not done yet: a home page, the embedded pages' own insides.
**Second stage (Dec 24, evening; owner: "Yes. Continue building"):** (1) *Trade Calc on one screen.* Both sides are one card; + on a side opens that side's own search box and roster list (one side at a time), its label says You send or You get from (from the "(YOU)" on the team menu). The verdict's short view keeps the call, the
four reads, "For you", the banner, KTC and FantasyCalc, and every warning (value-only read, a side holding someone else's player, "Less reliable", last season's Hit). **See why** brings back the whole cards; **Even it out** shows the page's own balance picks. With one side empty there's only what would balance it.
(2) *The player card.* Four numbers on top of Overview (value and its move, in 2 years, a game, this week), copied from the text of the page's own value and season boxes; if those boxes are worded another way the copy is left out and the usual box stays. The small print that explains a box goes behind a ? button by a list (`NOTES`, tidy.js): a line that isn't on it stays in view, so a new warning can't be hidden by accident.
**Loaded with the switch on (found on real leagues, Dec 24):** tidy.js runs in the head, so its sheet then comes before the page's own `<style>`, and rules of equal weight lost to it: Trade Calc's five buttons were back on two rows (live from 71b1a4a to this version). Every rule starts with `html.nl.tidy` now, one class heavier, so the order doesn't matter;
check_tidy compares five pages box by box, switched on in place and loaded.
**Stage 2 of DESIGN.md, the computer (Dec 26, owner: "Push it and start stage 2"):** from 768px up the same switch sets class `tidy-pc` and links `tidy-pc.css`, nothing else: no bar, nothing moved or copied, and no phone rule reaches it. The button (`#btnTidy`) is in index.html beside Glass, out of sight until the header's settings
open. Styles only on Trade Calc and Trade Chart; every word and number is the same (check_tidy part P compares them, off against on), but Trade Calc's one-line intro is gone. At 1280 by 900 (made-up league, saved prices of Dec 24): whole players on Trade Chart's first screen 3 to 12, a row 77px to 41px (56px with a strategy tag),
the call on Trade Calc from 679px down to 454px. Other pages: only slimmer above, and their numbers in the page's font. With Glass on, the bars under the header are clear until the page is scrolled (`glass-edge`), on phones too: they showed as a pale box. The phone's numbers now `inherit` their font: naming Inter left them in another font than the
words around them on an iPhone with Glass on. check_tidy takes PART=phone or pc; GitHub runs them in "between" and "check", and both in "safari" (limit 20 to 25 minutes).
**New layout, computer: fewer columns on Trade Chart (Dec 26, owner: "We should probably look for ways to simplify what we are showing to people ... there is a ktc/fc column and a ktc vs fc column. Those probably don't need to be shown"):** hidden by tidy-pc.css, still in the page. Value is the two sources' blend, the lightning mark flags a 20%
gap, and the player card's Value tab has both prices and the gap. Sorted by "Crowd higher" or "Trades higher", KTC vs FC comes back, since the list goes by it. With the room, all 150 players are on one line at 1280px (42 took two). The usual layout keeps both columns. Also: Projections' Proj number was still in the typewriter's font.
**New layout, tabs and wide fonts (Dec 26, owner: "I think trade chart should get moved to the trade tab. Then pull projection out from stats and make it its own tab in the players tab"):** phones only, in tidy.js `GROUPS`. `proj` is a name for Stats with its Projections button pressed (`pageNow`); `go` presses the page's own buttons, and Stats comes back to the view you left.
**Stage 4, the pages in a frame (Dec 27; owner: "every framed page gets the Obsidian Glass look and dtc_density support").** `tidy-frames.js` + `tidy-frames.css` on Draft Board, Prospects, Profile Buckets, Real trades, Rookies 2.0 and the Weekly Report. Each page's only change is the script's line; off, the script adds nothing.
- *In the hub* a page copies `tidy` / `tidy-pc` / `data-density` from the hub's `<html>` and watches them, so `?layout=1`, the switch, the density and turning a phone reach it with no message. *By itself* it reads the same saved choices.
- *No ground of its own:* `body` is see-through in the hub. A browser only does that when both pages have the same `color-scheme`, so `.tidy-in` sets it to normal (Profile Buckets sets dark on its own).
- *No new class names after the page draws (Dec 28).* The site's styles come from Tailwind's script, which looks for class names it hasn't seen every time the page changes and builds the whole sheet again. Nothing keeps two builds apart, and the one that ends last is the one that stays, even if it began first. The short call added eight names of its own about 15ms after the page drew a verdict; in WebKit 27.2 the older build won, and the verdict's 21 new styles (`dark:text-amber-200` among them) were gone until another new name came along. So whatever tidy.js adds after load is marked with data attributes (`data-tc`, `data-tds`, `data-tidycall`), never a class. `oneBuild` in check_tidy watches the page as that script does. The page's own code can do the same thing (League's My Players, Stats, Scout and the player card each bring two sets); no test has seen it lose anything. A ready-made sheet in place of the script would end it for good.
- *Is it really see-through?* check_tidy lays its own ground under a frame before it measures contrast, so a frame painted white would have passed. `groundOf()` (Dec 27) photographs a bare spot with the frame there and with it hidden; the two have to match. Shadows are switched off for it, by a rule that outranks the look's own `!important` ones (Dec 28): in a card's shadow the spot was 5 shades off.
- *Safari's engine and the 110% page (Dec 27, GitHub's Safari job after the push; older than stage 4, New layout on or off):* from 1024px up the hub is at `zoom: 1.1`. That engine lays a frame out at its full drawn width and then draws it 1.1 times as big, so a tenth of every framed page fell off the right side. A script in index.html's head tries a small frame once and sets `frame-zoom` on `<html>` only where that happens; the frames then stay at 100%, so their text is a little smaller than Chrome's. The zoom has to be exactly 1/1.1: .90909 leaves a 1px white line.
- *Which versions (Dec 27, checked in both):* the cut-off is in WebKitGTK 2.52, the engine here. GitHub's build, WebKit 27.2, draws the pages whole: a mark on each edge of all six, at 1280 and 1024, New layout on and off, was in the picture every time (branch `safari-look`, a one-off, not for main). There the script adds nothing. 27.2 has two wrong answers about a page inside the 110% hub: the document's `scrollWidth` is 1.1 times what it draws, and `elementFromPoint` looks a point up without the 110%. No page here uses either on the document. check_tidy takes both into account in `looks4` and `groundOf`. Not seen on a real Mac.
- *Safari's engine here:* `WebKitWebDriver` with webkit2gtk's MiniBrowser under `xvfb-run` opens the site. It isn't Safari itself (drop-downs are drawn by Linux), but it lays pages out the same way.
- *Sliding blocks:* a short copy of tidy.js's `pillAt`; keep the two in step. Chips that share a line with something else (Players, Odds, Best available) make the strip out of their own borders and light up without sliding.
- *Offline tests* need the framed pages' own Tailwind classes: `FR_CSS` is that sheet, as `TW_CSS` is the hub's. GitHub uses the CDN.
- check_tidy `looks4()`: every tab, an open row, the pick editor, a tier's window and the phone's filters on all six: contrast (hints too), the same words with and without the two sheets, old colours, pinned columns, sideways room, 16px boxes, no tap made smaller, Compact never longer, nothing left when it's off, and each page by itself. Buckets' tier window, layout on and off, all four positions: every tier's row 44px, its name, range, rate and count each on one line inside its column, the bar at least 40px (Dec 29; `tierRows`, and eight faults put in on purpose, `rowFaults`).

**Stage 3B, the rest of the main site (Dec 27; the owner: "We want every page on the site switched over to the Obsidian Glass look when New layout is on").** Styles in `tidy-look.css`, the sliding blocks and the plain labels in `tidy.js`; index.html changes only in the Updates list. Off is untouched.
- *Pages:* rules start `[id^="view-"]:not(#view-calc)`, so a page added later gets the look by itself. A white bordered box is a card, one inside another a tile. The framed pages (Draft Board, Prospects, Buckets, Real trades, Rookies 2.0, Weekly Report) are stage 4.
- *Rows of buttons:* `SEGS` in tidy.js finds them by what they are (a box of buttons only). The block remembers its place by the row's name, so a row the page draws again on each tap still slides.
- *Filter bars* (owner, Dec 27, after the first pictures): League's and the phone Trade Chart's chips, Scout's depth filter and How it works' groups are the same frosted strip, no longer solid blue.
- *Phone Trade Calc:* the owner approved a picture first. Labels lose their emoji on a phone in the New layout only (`words()`): on the five buttons and the finder's name anything before the first letter, on the warning line only a picture, never a sign, because numbers sit beside it.
- *Colours that didn't reach 4.5:1 and do now, New layout only:* the odds pages' thin-data numbers (they were see-through; now gray), the greens and reds in light, white on green and white on rose badges, Scout's hurt players on the depth charts, the Sync window's green button, the hint in an empty box.
- *Checks changed because the approved look changed them:* a Trade Chart line is 58px at most in Comfortable (46 in Compact, as before), a League row 58 (was 48); the other pages are no longer than the usual ones in Compact (3% allowed) and under a fifth longer in Comfortable (My Players 15%).
- check_tidy: `looks3()` opens 20-odd pages and tabs and every window at 390, 360, 1280, 1024 and 768 in both densities: contrast, the same words with and without the sheet, no box left in an old colour, the block on the button in use, solid pinned columns, no blur in a list, nothing off the side, nothing left when it's off. `phoneCalc()` covers the approved Trade Calc. The suite runs six of the twenty mixes of size, light or dark, and Glass; the other fourteen were run once by hand on Dec 27, all passed. On GitHub the New layout has a job of its own now (`layout`, a phone and a computer side by side): the job it shared was at 34 of its 40 minutes. A change to tidy-look.css or tidy-pc.css alone starts the site checks now; before, it didn't.

**"Obsidian Glass", stage 3A (Dec 26, the owner's brief; DESIGN.md sections 1 and 3 have every value).** A third sheet, `tidy-look.css`, for phones and computers alike: colours, room and motion for Trade Calc and the player card. tidy.css and tidy-pc.css still lay the pages out. Off = not linked, and nothing it needs is left on the page.
- *Weight:* its rules start with `html.nl[class]`. The `[class]` does nothing but outrank the two layout sheets, whichever loads first.
- *Lit tab:* `pillAt()` in tidy.js measures the open tab into `--pl` and `--pw` on the row, and the sheet draws one block there. Until it's measured, the tab keeps its own colour.
- *Comfortable / Compact:* `dtc_density`, buttons beside New layout (computer) and under it in More (phone). They're added by tidy.js, so the usual page never has them.
- *The player card's four numbers and its ? button* are on computers now too (`cardInit()`, moved out of the phone-only part). Still copied from the page, still the same `NOTES` list.
- *The -52px margin* on Trade Calc's buttons is gone: they share a grid row with "How to use this tab".
- *Safety:* `::before` can't sit inside `:is()`; the less-motion rule had it there and did nothing until the test caught it.
- check_tidy `looks()`: five sizes, both densities, light and dark, Glass on and off. The card's words against the usual card's, the four numbers, contrast of every word, nothing off the side, 44px taps, no blur on a row, the block on the open tab, less motion, reduce transparency, and nothing left behind when it's off. Safari's engine runs it on GitHub only; its job's limit went from 25 to 40 minutes.

**Showing less (Dec 26, owner: "We should probably look for ways to simplify what we are showing to people"; he saw a picture of each page and said yes).** New layout on a computer only; the usual page and phones are as they were. Nothing is deleted: each thing left out opens from the row, a link (`data-tpmore`, a class on `<html>`, not saved) or the fold that explains it.
- *League Rankings:* 12 columns of 17. Max PF, age, young core and start value are tiles in the row that opens (picks were already in the cards there); "All columns" brings the table back. A column the table is sorted by stays. What makes the Fit ("you→TE") is in the opened row in words.
- *Trade Calc:* the four reads show their number; the words open with "How this rules-based read works". Playoff odds, league ranks and the sums sit behind one link. Every warning stays in view (tested).
- *Projections:* Sleeper and Ours open with the player, "All columns" brings them back, the sorted one stays.
- *Trade Chart:* the 7-day change stays, the 30-day one is on the player card; the colour key and the Strategy note open with "How to use this tab".
- *Scout:* a note that only repeats its row's two role numbers is left out (`sameLine`, whole-text match, so any other words keep it); what the tags mean opens with "Record and method".
- check_tidy part P: with everything opened, each page has every word and number the usual one has, in order; the few exceptions are named in the test.

**The glass finish everywhere, stage 5B (Dec 29, owner, with three pictures: "We'd need to finish applying it to all the other pages, player cards, etc."):** styles only, in tidy-look.css and tidy-frames.css under "Stage 5B". What a thing is decides how it looks: the table in DESIGN.md section 3.
- *How a button gets it:* by the class names the pages already give a button (`border-[#d6dbe3]`, `border-slate-200`, `pmn-tile`...), so a new button written like the others has it. A strip's own buttons are left out by what holds them. Pressed, pointed at and switched on are variables (`--ob-now`, `--ob-do`; `--ob-lay`, `--ob-rim`, `--ob-face`) that the one rule reads. A rule of its own for "switched on" lost its blue line to the glass rule, which weighs more; and the header's "?" is marked by the class `active`, not `aria-current`, so on How it works it was white on white until Fable saw it. A new kind of switch has to be added by its own mark, to the rule and to the test's `ON`. It happened a third time: the cheat sheet's Hide others is the one button that writes its blue as `!bg-blue-600`, so the rule's `bg-blue-600` missed it, and on it was white on white in light (Gemini, Dec 29).
- *What the test couldn't see:* the made-up league in `check_tidy.mjs` had no schedule and no projections, so whatever needs a week's games never drew: the cheat sheet, live scores, a player's Sched # badge. `open({ at })` now takes a moment of the season from moments.mjs, `rest` opens those views in one, and part `press` presses everything. It found, on views nobody had opened: the grey Sched # badge, a phone's + Side A and + Side B, and too-faint words in five windows (the leagues window's red ×, the search window's position marks, the Year 2-3 lists' points, a pick's odds bar and a small ≈ PPG on the player card).
- *What moved:* the player card's 7D / 30D / All (6px taller) and seasons (8px) are strips now, and so is Starters / All players under See why. A window's × is 1.5px wider on a computer (it was an oval), and the trend chart's is 44px on a phone. Nothing else changed place, size or words: 36,165 boxes on 82 views (41 each at 390 and 1280, dark, Glass on, saved prices of Dec 24), measured before (main at 3f1311d) and after on Dec 29's data. The trend chart isn't among the 82.
- *The check:* part `rest` opens every page, tab, fold and window at four sizes and sorts every button, box and badge into DESIGN's kinds; anything that fits none fails, unless it's on the test's list `LEFT` with a reason. It switches on what can be switched on and wants the blue line, puts the cursor in every box and wants a ring or an outline, and puts fifteen faults in on purpose each time and has to find them (the first version let five of Fable's through, the second three). By eye the work had looked done; this found more than a dozen places with the old look (behind See why, in folds, in the framed pages' other tabs), a rule of the finish that had leaked into a strip, and, once stricter, six windows whose × had nothing round it. It can't tell a wrong word or symbol from a right one: words with nothing round them pass.
- *Quiet words on glass* are a step lighter in dark (`--ob-quiet`): at the card's own grey "Trend" read at 4.1 to 1.

**After stage 2 went live GitHub's Chrome and Safari failed four lines of part P:** their machines have no Inter, and a wider font (1) dropped the New layout button onto a line of its own, (2) put more Trade Chart players on two lines, (3) made League 220px longer, its numbers being wider than the typewriter's. The value settings now wrap inside their own room
(`#valBar` flex-basis 540px, both layouts), League's number columns give the width back (1635 to 1357px in Inter), Trade Chart's buttons are slimmer. `NOINTER=1` runs check_tidy as such a machine (DejaVu takes Inter's name): 56 of 56 with it and without.
**Stage 1 of DESIGN.md, phone fixes (Dec 26, owner: "Go ahead and commit DESIGN.md and build Stage 1 (phone fixes) on its own branch off main"):** styles only (tidy.css), so off is untouched. (1) Every box to type in or pick from is 16px: an iPhone zooms the page in on less (the hints stay 14px, 13px in
Trade Calc's search; the zoom goes by the box). At that size some no longer fit beside each other at 360px, so the League window's two boxes, a saved league's box and buttons, the idea finder's player and Filters, and Projections' two names go one under the other. The League window's username box already ran off the screen at 360px before this.
(2) Every tap is 44 by 44px but links in running text, the Weather page's names and the bar's two source links. **Live fault with it:** Stats → Usage's two lists had rows 19px apart under 44px names, so a tap on one man could open the next man's card; the rows are 44px now. (3) Every number is in the page's font, its digits one width.
check_tidy's part S reads all of it on 32 pages, pop-ups and tabs at 390 and 360; on main's tidy.css 11 of its 13 lines fail. **Ids and classes go in separate rules:** `:is(.num, #totA)` gives `.num` an id's weight, and check_tidy's wide font then couldn't reach the League ranks: that check passed without testing them until this was
found the same day. It now asks first whether the wide font is on every part. The test takes about two minutes longer; GitHub's "between" job took 28 of its 40 before it. The usual layout still has the small boxes and the iPhone's zoom.

**A phone turned sideways and back (Dec 24, found while testing the new layout):** the header lay over the top of every page until a reload. From 640px wide `hdrMeasure` sets `--hdr-full` to 0 but kept the old height in `hdrFull`, so back upright the same height counted as no change and the page's room for the header stayed 0. It forgets the height now. check_tidy turns a phone twice, in both layouts.

**Glass Stage 1 polish (Dec 13):** `?glass=1` / `?glass=0` = on or off for the visit only (sessionStorage `dtc_glass_visit`, shared with the embedded pages; the Glass button clears it). Clear ↔ Tinted slider (`dtc_glass_tint`, 0–1, default 0.45 = the Dec 12 look; beside Search from 768px, More → Glass on phones). Header clear at the top and frosted once scrolled past 8px (`html.glass-edge`). Glass on segmented controls, the jump chips and the toast. Solid under "reduce transparency" and "increase contrast". `viewport-fit=cover` added to the viewport tag only while Glass is on. The player card's body is solid (it wraps scrolling tables; only its tab row is glass). The stacking order is the page's existing one, written out in glass.css and checked by the site checks. Glass off is unchanged: page text identical and pixels within 1 colour level at 1280 / 390, light and dark. `tests/site/check_site.mjs` runs every tab, the League / Scout / Weekly Report sub-tabs and Stats search again with `?glass=1` (errors, sideways scroll, visit-only, layer order, no blur or clipping around a scrolling table); site-checks.yml now also runs when glass.css changes. Stage 2 (a sidebar / the 5-section menu) and Stage 3 wait for the owner's review of Stage 1 on desktop and iPhone.

**Player popup bucket bar (Nov 26; removed Dec 14 with the legacy profile buckets, see the Dec 14 entry):** the hub's player popup shows the Hit / Starter / Bust bar plus Hit, Elite, Repeater and n for the player's profile bucket, from `data/bucket-stats.json`. That file is written by `scripts/export_bucket_stats.py` from bucket-explorer.html's RAW_BUCKETS (run automatically by `build_buckets.py --write`; same arithmetic as the bucket detail), so the two can't drift. No bar for players without a named bucket (the hub's value-based guess). `getBucket` also tries the FantasyCalc→KTC nickname list (Kenny Gainwell → Kenneth Gainwell). Tapping the bar opens that bucket's detail on the Profile Buckets tab (`dtc-open-bucket`, sent once the frame posts `dtc-ready`). Note: the hub's own BUCKET_STATS / BUCKET_PLAYER_LISTS copies still drive the badge; they matched the explorer on Nov 26.

**Signal log comparison group (Nov 26, log_schema 2):** the daily log also records every rookie on the rookie tabs (this class and last) and every 12+ PPG veteran the sell table covers, flagged or not (`cohort` rookie / veteran, `flags` []), with the CHEAP/PRICEY ranks for the whole pool. Flag rules unchanged (rules v2). About 200 players / 55 KB a day. Offseason audit: flagged vs unflagged peers at the same position and price tier, 6 and 12 months on, and KTC + FC agree vs KTC only.

**CHEAP / PRICEY run Weeks 5–8 only (Nov 26, `mvExpired` in the hub and rookie tabs, `mv_expired` in log_signals.py):** off from the Tuesday after Week 8 (Week 1 = the Thursday after Labor Day; calendar, not games played). Why: the backtest set flags at Week 5 against Week 5 prices; the site kept recomputing Weeks 1–4 odds against each day's prices all season. Week 12 check: 5 of 6 showing flags were contradicted by Weeks 5–11 usage (Emmett Johnson PRICEY with usage 7.1 → 18.3; Lance / Meyers CHEAP with roles shrinking; Thompson CHEAP with no games since Week 4); only Cyrus Allen's PRICEY held. The log keeps the would-be flag in `mv.flag` with `mv.stale: true` (not in `flags`).

**Offseason test queue:** (1) missed games in the rookie odds model (rookies who missed early time hit 14% in the tracker backtest, but the odds model only sees usage per game played, e.g. Caleb Douglas 56%). Unlike the rejected role shares, games missed isn't already inside usage per game. **Read-only test (Nov 26, `research/usage_swaps.py`, not in the repo; same harness as the role-feature test, test classes 2019–23, train on classes ≤ Y−3, usage swapped as the single input):** baselines WR 0.1212 (G1–4) / 0.0887 (G1–8), RB 0.0951 / 0.0920. WR: dividing usage by games played + 2 instead of games played improved Brier in both windows (−0.0074, 95% −0.0138 to −0.0005; −0.0118, −0.0209 to −0.0030); + 1 also better (−0.0053 / −0.0087); team games (missed = 0) −0.0103 (crosses 0) / −0.0162. RB: none of these helped (per team game slightly worse); recency ramp (weights 1..N) and ffopportunity xFP per game were flat for both positions; RB target weight 2.0× / 3.0× flat vs the live 2.5×. Candidate: WR usage = sum / (games played + 2). 2026 effect (G1–8 live → +2 → team games): Caleb Douglas 56% → 47% → 24%, Omar Cooper 47% → 37% → 17%, healthy WRs up (Denzel Boston 76% → 86% → 91%). Before shipping, re-run with the 2024 class settled and check top-end calibration (do WRs pushed into 75–90% hit at that rate?), comparing + 2 vs team games. (2) A late-season market signal: rolling last-4-games usage and second-half trajectory (last 4 minus first 4, with a volume floor), backtested at Week 13 against DynastyProcess values like the Week 5 test; only goes live if it clears the same 95% bar. (3) Profile Bucket × live tag, using coarse buckets instead of the 48 small ones (2–3 players per cell would overfit): (a) 3 broad hit-rate tiers (High / Mid / Low), (b) an out-of-fold `Bucket Hit %` numeric prior (target-encoded inside each walk-forward fold so there's no leakage), (c) broad archetype groups (WR Alpha vs Beta, Hog vs Runt; RB Bellcow vs Committee). Test whether each improves 2015–2025 walk-forward Brier score on top of usage + draft pick, or clearly separates PPG outcomes when paired with WR BUY / Y2 JUMPED / PRICEY. Only goes live if it beats the existing baseline. (4) Continuous odds-vs-price score to replace the CHEAP / PRICEY rank cutoffs (diagnostic Nov 26, `research/flag_variants.py` + `sens.py`, not in the repo; 2020–2025 DynastyProcess rows). Gemini's tighter filters failed: a 20% gap + value ≥ 1000 left 0 CHEAP and 4 PRICEY flags; CHEAP limited to Rounds 1–2 fires once at Week 5 in six seasons (Round 3+ CHEAP, n = 41: +39% at 12m, 95% −12% to +120%). Continuous check, all players, class × position fixed effects: at the same starting price, +1 logit of model odds → log value change at 12m of +0.38 at Week 5 (95% +0.20 to +0.60), holding under a 3-knot spline on log(start value) (+0.40), value terciles (+0.24, +0.08 to +0.40) and v0 ≥ 200 (+0.43 to +0.50). Week 9 looked significant (+0.26) but drops to about +0.02–0.09 (CIs cross 0) once v0 < 200 rows are excluded, so the Week 9 result was floor-level mean reversion, not signal; Week 9 stays off. Offseason spec: show model-implied value vs market price (or an Overpriced ↔ Undervalued bar) for Weeks 5–8, no outcome-tuned cutoffs; if badges stay, use fixed bands set in advance (e.g. |z| ≥ 1.0 on the log residual, ≥ 1.5 strong) with KTC + FC agreement as the confirmation; log the score in the daily signal log from the 2027 class. Show the score only above a minimum market value (cutoff to test in the offseason, somewhere around 500–1,000 KTC / FC): below it, low-value rookies are the same floor noise that faked the Week 9 result (e.g. Dohnte Meyers, Reggie Virgil, Bryce Lance topping the Nov 26 gap list at 3–15% odds and 170–360 FC). **Replacement backtest (Nov 27, `research/track3.py`, not in the repo; same 2020–25 pools and odds as backtest_market.py, odds reproduced within 0.0005 on all 491 rows):** score = SDs that log value sits below (+) / above (−) what logit(odds) implies (class effects within decision point × position; no outcomes used). Week 5, +12m change in log value per +1 SD at the same starting price: +0.42 (no floor), +0.58 (floor 200), +0.50 (500), +0.35 (1,000), all CIs above 0; +0.28 at 1,500 (crosses 0, n 41). Week 9 only holds with no floor (floor noise again); stays off. Fixed bands at Week 5, floor 500: PRICEY (≤ −1 SD) n 23, −61% at 12m vs matched FAIR (−76% to −37%), vs rules v2 PRICEY n 5, −65%; same edge, 4–5× the flags. CHEAP (≥ +1 SD) fires 3–5 times above a 500 floor, never significant: stays display-only. WR damped odds (games played + 2) sharpen the score slightly (floor 200 +0.61, floor 1,500 becomes significant at +0.36). Same data as the Nov 26 diagnostic, so not an independent confirmation. January spec: Weeks 5–8 continuous score, floor ~500, PRICEY ≤ −1 SD as the one badge. Before shipping, refit the price-vs-odds curve on prior classes only, and give Week 9 PRICEY (floor 500: −48%, n 24) one check while Week 9 stays off by default. Rules v2, the odds model and log_signals.py stay frozen until then. (5) TE odds target and inputs (read-only check Nov 26, `research/te_check.py`, not in the repo). Draft pick alone beat the live usage + draft-pick model in both windows (Brier 0.1042 vs 0.1281 in G1–4, 0.1064 vs 0.1305 in G1–8; change −0.024, CIs just cross 0; 14–16 hits), and matched or beat it under every 12+ target; only 10+ PPG in Years 1–4 had usage helping (−0.028, CI crosses 0). Damped usage (games played + 2) was flat to slightly worse, so TEs act like RBs on missed games; the G1–4 recency ramp (−0.012) is likely noise (about 20 comparisons; the TE tab doesn't use G1–4). Censoring: 12+ any season hits 21–24% for 2015–20 classes vs 11% for 2021–24; counted over Years 1–4 only, 16% / 22% / 13%. Label mismatch: Dalton Kincaid (2023) shows 12.1 PPG in 2025 under the nflverse TE-premium calc (PPR + 0.5 per catch; 10.5 plain PPR, 12 games), but he's a miss: the repo owner confirmed (Nov 26) the 12.1 is a scoring error and the Hit Rates sheet's red tier is right. He's the only TE where the two disagree. Any fixed-window TE target built from nflverse must reproduce the sheet (count him as a miss) before it's trusted. Offseason plan: move TE to a fixed Years 1–4 target that matches the sheet, then test draft-only vs a heavier draft-pick weighting vs the live model, with a 10+ PPG option. Live TE odds stay as they are until then. Also test draft pick + TE athleticism (HASS, plus RAS where available; the sheet's FREAK type ≈ HASS > ~112.5 with a strong Combine score) once the target is settled: Pick + tier + type was the only pre-draft model that beat pick alone in the Nov 27 benchmark (TE 12+, walk-forward −0.0064, 95% CI just below 0; not significant in leave-one-class-out; 1 of ~48 comparisons, so treat as a lead).

**Tried and rejected, Nov 26 (don't re-run without new data):** (1) Role shares in the rookie odds model: snap share, target share, air-yards share / WOPR, carry share added to [usage, log pick], walk-forward 2019–2023 (TE 2019–2024), nflverse 2015–2026. No candidate's Brier 95% range sat below zero (best: WR + snap share −0.0014, −0.0037 to +0.0009); WR target share / WOPR at G1–8 and RB carry share made it worse. Usage per game already carries the volume. Route data (nflverse participation, `route` column) exists 2016–2025 only, not in-season. (2) TD regression for veteran sells: TD share of points, TDs above expected per game (league TDs per scrimmage yard), and a TD / non-TD PPG split added to [age, age², PPG], 12+ PPG seasons 2015–2024, walk-forward 2018–2024. No improvement at any position; RB TD share made it worse (+0.0055, +0.0004 to +0.0107): high-PPG RBs with a high TD share repeated 83% vs 74% low (lead-back role, not luck). In-sample, +10 points of TD share ≈ −0.45 (WR) / −0.82 (RB) PPG next season among those who played. `sellInfo` unchanged. (3) QB rushing vs passing aging: QB seasons 2015–2024 (8+ games), walk-forward 2018–2024, baseline [age, age², PPG], candidates rushing share, rushing share × age, passing/rushing PPG split. 18+ PPG (n 60): rushing share helped (Brier −0.027, −0.055 to +0.003; AUC 0.61→0.72) but the range crosses zero, and rushing QBs repeated MORE (≤26: 73% vs 29% pocket); × age added nothing; no 30+ rushing-heavy QB1 seasons in the data. 15+ PPG (n 148): no gain; rushing-heavy QBs 27–29 / 30+ repeated 47% (n 15) / 43% (n 7) vs pocket 67% / 60%, too few to act on. No QB sell flag. Revisit the 18+ rushing-share effect when more seasons exist. Earlier rejections: usage shrinkage, efficiency feature.

**CHEAP / PRICEY rerun + consensus + ask price + window tilt (Nov 26):** `backtest_market.py` 2020–2025 (DynastyProcess). Live rule at Week 5: 5 CHEAP, 5 PRICEY; all 5 PRICEY lost value vs matched peers (median −60% at 12m). Looser cutoff (min_gap 0): PRICEY 17, −48% at 6m / −56% at 12m (95% −72% to −31%); CHEAP 18, +54% / +53% (95% −29% to +253%). Week 9: neither flag works. 17 of 18 CHEAP flags were round 3+, so no round-based caution. Changes: CHEAP worded as "worth a look", PRICEY as the strongest sell signal; `signalPlayers` reruns the rule on FantasyCalc (`p.f`, KTC scale) → `mv.both` ("KTC + FC agree" vs "KTC only"), consensus ranked slightly higher; SELL rows show the higher of FC/KTC as the asking price (FC priced 12 of 15 flagged veterans above KTC on Nov 26); Buys & sells reorders by your team's `teamArchetype` (rebuild: SELL rows +1; contender: SELL WINDOW −1, buys + up to 0.3 by redraft value). signal log rules v2 adds `mv.fc_flag`. Rookie tabs still flag on KTC only.

**Daily signal log (Nov 26, `scripts/log_signals.py`, workflow step "Log today's signals"):** each run writes data/signal-log/YYYY-MM-DD.json: every player with WR BUY, Y2 JUMPED, MISSED TIME, CHEAP, PRICEY, SELL NOW or SELL WINDOW, with that day's KTC (SF + 1QB), FantasyCalc (SF dynasty + redraft), model odds (hp/he by window), usage, draft slot, the CHEAP/PRICEY ranks and the sell table's repeat odds. Rules copy the hub's (`signalPlayers`, `sellInfo`) on plain KTC superflex, so a flag near a cutoff can differ from a league's own view. Purpose: point-in-time prices for a forward test (6- and 12-month value and PPG after each flag). About 16 KB a day. Nothing on the site reads it.

**Profile Buckets reverse-engineering, closed (Nov 27; read-only, `research/buckets_*.py`, `cfbd_2b.py`, `phase3.py`, not in the repo; CFBD season stats, usable for classes 2010+).** How the sheet's labels are built, as far as free data shows: CLOGGER = Round 4+ (100%); TE FREAK/GIFTED ≈ HASS + Combine athleticism (98%); WR Alpha/Beta = 5'11"+, 195+ lbs, BMI 26+ (92% with nflverse whole-inch heights, ceiling ~97% with exact heights; ~16 labels fit no height); QB type ≈ previous-2-seasons college rush yards per team rush attempt (> ~1.33 KONAMI, ~0.48–1.33 SCRAMBLE, below POCKET; 90% vs 56% base; college rushing includes sacks, which likely explains Murray / Richardson / Watson just under the line); RB type 82% vs 68% base (WORKHORSE vs COMMITTEE still blurs); WR HOG floor best-season YPTPA ~2.36 (~3.06 if not an early declare; repo dataset scale, CFBD's is lower). Round 1–3 tier beyond draft pick was not recoverable (+0–4 points; Aiyuk and Doctson still miss with a 2-season window). **Does any of it predict NFL hits better than draft pick? No** (`phase3-benchmark.md`; classes 2011–21, walk-forward test 2015–21 trained on ≤ Y−3, plus a leave-one-class-out check; Brier vs log(pick) logistic): Ian's tier + type + round, an untuned continuous college/Combine model, and pick + tier all failed to beat pick alone for WR 12+, RB 12+/18+, TE 17+ and QB 16+/20+; for RBs, adding buckets or tier was worse (significantly in the leave-one-class-out check). Only leads: TE type (see item 5 above) and WR 16+, where buckets (−0.006 / −0.008) and the free-data model (−0.003 / −0.005) leaned better in both tests, CIs crossing 0; revisit only if a WR ceiling-odds target is ever added. Decision: Model B's draft-pick input stays as-is for WR/RB; Profile Buckets stays a comps / range-of-outcomes view, not a probability input; no recruiting-grade, games-played-split or college aDOT pulls.

**Tried and rejected, Nov 27 (read-only, `research/track1.py`, `track2.py`, not in the repo):** (1) Draft-pick curve shape: against log(pick) (classes 2006–21, test 2015–21 and 2010–21, train ≤ Y−3, Finalized Hit Rates), pick^−0.3 / −0.5 (= 1/√pick) / −0.7 were worse, significantly for WR 12+, RB 12+/18+ and QB, and worse the steeper the curve; chart-style exp(−pick/32 or /64) flat to worse; a 3-knot spline flat. Only a piecewise-linear curve (knots 32, 64) helped WR 16+ in one window (−0.0073, CI just below 0; −0.0027 n.s. in the other). log(pick) stays. (2) NFL routes in the rookie odds model: routes = on-field dropbacks (nflverse participation × play-by-play; complete 2016–2025; for TEs it includes pass-blocking snaps). WR, test 2019–23 walk-forward / 2016–23 leave-one-class-out, Δ vs live usage: damped usage (games played + 2) −0.0067 / −0.0041 (G1–4) and −0.0135 / −0.0110 (G1–8, both CIs below 0), confirming item 1 on a second sample; adding TPRR, YPRR or route share to damped usage changed Brier by under 0.001; swapping usage for TPRR or YPRR (shrunk +50 routes) was significantly worse (+0.028 to +0.041). TE: 37–104 rookies, no input beat live usage in both tests. First downs per route run (1D/RR, from play-by-play first downs over the same routes) behaved the same: + damped usage within 0.001, as a swap +0.027 to +0.030 (`track2b.py`). Don't add route stats. (3) College receiving charting from a paid service (Track 4): closed, nothing used. Details kept off the repo (owner, Dec 30).

**Senior Bowl, tested Nov 28 (read-only, `research/sb_test.py`, `sb_filters.py`; the WR tracker's `sb` flag, 2015–23 classes, 441 WRs, 108 attendees; label Years 1–3 best PPG ≥ 12):** context only, as the tracker note says. Raw hit rate 18% vs 12% is draft position; at the same pick range attendees hit the same or slightly less (picks 1–32: 40% vs 52%, n 5; 33–64: 39% vs 41%; 65–100: 27% vs 27%). Adding the flag never helped (Brier vs pick +0.0006 / +0.0001; vs Games 1–4 usage +0.0034 / +0.0014, the second CI above 0; vs damped Games 1–8 usage +0.0068 / +0.0013, CI above 0; walk-forward 2019–23 / leave-one-class-out). Filters (14 tried, round ranges × usage thresholds): with usage known, attendees and non-attendees hit at the same rate (G1–4 usage 15+ 67% vs 67%, 20+ 67% vs 68%; G1–8 usage 15+ 61% vs 64%, 20+ 73% vs 72%; slow start 8% vs 7%); attendees only look better vs draft slot because they come from later picks. Lone lead: Day 3 + G1–4 usage 10+, 3/7 vs 4/17 (p ≈ 0.4, ~28 comparisons); recheck as classes settle, no filter.

**Era shift by type, checked Nov 28 (`research/era.py`; Finalized Hit Rates, classes 2006–13 vs 2014–21, actual hits minus log(pick)-expected):** WR unchanged (22% → 23%; HOG still above its draft slot, RUNT slightly below). RB slightly up (31% → 33%; COMMITTEE −8 → −2 pts). QB up (27% → 34%; SCRAMBLE +9 / +11 pts both eras). **TE down (24% → 17%; −0.84 log-odds at the same pick): FREAK +8 → +27 pts (n 9 recent), GIFTED +3 → −8 pts.** Older classes have had more seasons to log a 12+ year, which inflates the older era a little (likely part of the TE drop). Live rookie odds already train on 2015+ classes only, so they track the recent era; Profile Buckets pool 2006–2025 evenly, so GIFTED TE bucket odds likely run high and FREAK low. Offseason: weight recent classes (e.g., 2014+ double) or show both eras in the buckets; TE is the one where it matters.

**Prospects projected tier, Nov 28:** prospects outside the consensus top 100 now count as projected Round 4+ (Clogger) with "board: X" shown; the click-to-edit pick still lets any sleeper be tested at a Round 1–3 slot. Offseason (with the weekly Proj. pick upgrade): extend projections past 100 with Mock Draft Hero's 500-player consensus board, so Day 3 prospects get real projected picks (#105 vs #220) for the draft-capital odds and only players off that board fall back to Clogger.

**League B lottery pricing (Nov 26, `lotteryDist`, `LEAGUE_RULES[<League B id>].lottery`):** the 10 worst teams get chips 1,2,3,4,5,7,9,11,13,15 (70); chips are drawn for 1.10 first, a drawn team's other chips leave the bucket, the last team left gets 1.01 (owner's league note). The lottery sets the whole draft order (owner, Nov 26), so the next draft's projected .01–.10 in every round (1–4) are valued at the exact lottery expectation of each source's slot values (KTC and FC separately), so each round's 10 picks keep about the same total: 1.01 −4%, 1.10 +8%. The pick card shows the odds ("lottery: 53% at 2.01, expected slot 2.4") and mixes the rookie outcome odds over the lottery. Uses today's projected order, not the playoff sim's finish distribution. Future years and leagues without the rule are unchanged.

**Card view retired (Nov 26, bucket-explorer.html; the matrix itself was removed Dec 14 with the legacy profile buckets):** the matrix now carries what only the cards had. Draft-class filter: `mxRecompute` rebuilds every matrix rate from the bucket player rows for the chosen classes (same rules as build_buckets.py, Rule A included; with no range it reproduces BUCKET_MATRIX exactly, checked for all 4 positions), and a bucket opened from the filtered matrix lists only those classes (`bm.years`). WR (Raw) has no player list on the page, so the filter and player search are off there. Player search: the matrix search box matches bucket names or, from 3 letters, player names (including the rookie tabs' names via CMP_ALIAS) and lists the matched players under the bucket row with owner + Offer. Owner + Offer also show in the player detail header. Removed: the card HTML, renderBucketsGrid, outcome pills, pre-2019 bust toggle.

**Buys & sells — one list (Nov 26, Scout & Waivers tab, `renderBuySell`):** combines only the backtested signals: WR BUY and Y2 JUMPED (signals.json `sig`), CHEAP / PRICEY (Weeks 1–4 odds vs KTC rank, the rookie tabs' exact rule), SELL NOW / SELL WINDOW (`sellInfo`). Each row shows 12+ and elite odds (rookies: `hp` / `he`, Games 1–8 when available; veterans: next-season 12+ from the sell table, k of n) and the class average. Ranked by the player's own odds first, signal second. A player with a buy and a sell signal shows in both with a MIXED tag. The older Sell-High / Buy-Low radars (untested heuristics) stay below it. Rookie Buy Targets now uses the same Weeks 1–4 CHEAP flag (was Games 1–8, which the backtest didn't support); both read `signalPlayers().mv`.

**24+ team pick discount (Nov 26, `lgPickMult` in the pick builder): retired Dec 13 (Lab 60).** It priced 24+ team picks at ×0.90 / 0.80 / 0.70 by round on top of the 12-team-mapped value. It was fitted to 5 trades while FantasyCalc's half inflated deep picks; on real 24/32-team trades the prices fit best without it (scripts/backtests/lab60/).

**One market value everywhere (Nov 26):** the hub also sends `dtc-values` (`sendValuesToFrames`, on every recompute and frame load): the calculator's own value for every player under the active source (Blend by default), in the active league's SF/1QB and TE format, keyed `POS|letters-only name` (suffixes dropped — the same key the rookie tabs, Compare and `scripts/check_names.py` use), as `[value, KTC, FantasyCalc, position rank, KTC only]`. The rookie tabs show it as the market column (header follows the source; KTC / FC on hover; a "KTC only" tag when FantasyCalc doesn't list him); CHEAP / PRICEY still compare odds with the KTC rank (`p.kFlag`), the price that rule was backtested on. Compare ranks the market by that one value (standalone: a 50/50 Blend built the hub's way from ktc.json + the FC cache). Opened outside the hub, the rookie tabs fall back to KTC superflex. Trend arrows were already Blend-to-Blend (`srcHistVal` skips dates without FC). The daily workflow logs current rookies KTC / FC can't match by name (`scripts/check_names.py`).

Main features and where they live:

| Feature | Code |
|---|---|
| Value sources and blend | `valueFor`, `modeValues` (cached), `recompute`, `buildScaleMap` (maps FC onto KTC's scale) |
| KTC-matched value adjustment | `ktcRaw`, `evalValues`, `evalTrade` |
| Consensus / offer check | `renderConsensus` |
| League-trade calibration | `loadTradeHistory`, `gradeTrade`, `calibrateAdj`, `renderTradeHistory` |
| Picks | `parsePickName`, `buildPickTable`, `anchorValue`, `pickValueFrom`, `pickOddsHtml` |
| Value history and trend graphs | `loadHistory`, `srcHistVal`, `histSeries`, `trendWindow`, `graphMode` / `listMode`, `openPlayerModal` |
| Lineups and rank impact | `solveLineup`, `teamStrength`, `tradeRankImpact` |
| Hub cards | playoff odds (`#playoffCard`, 2,000 seeded simulations of the rest of the regular season and the playoff bracket: Playoffs / Bye / Title / 1.01); team timeline (AGE_R curves); pick-ownership grid; handcuffs and stash alerts (DEPTH/BFSH, `SID_OWNER`); rookie targets (`signalPlayers`); sell windows (`sellBadge`) |
| Trading tools | Fit score (`computeFit`); Copy DM Pitch (`buildPitch`); acquire flow (`data-acquire` → `startAcquire`); Trade ideas section (`#tradeIdeasSection`) with three modes: shop one player (`renderTradeIdeas`), Trade Finder for one target (`acquireIdeas`), and **ideas with one team** (`#ideaPartnerSel` or the League tab's Ideas button → `partnerIdeas`) |
| Saved settings (localStorage) | adj, adjModel, fair, src, w, theme |

**Other pages:**
- `bucket-explorer.html` — Profile Buckets: the prospect models (WR / RB / TE / QB tier tables, the class list, the tier
  popup and share image) and Compare. Since Dec 14 every player on the page is a model row (data/predraft-*.json,
  classes 2011 on plus the upcoming class; `addModelPlayers`): the header search, Compare's list and the page's own
  card (his tier, his seasons at the model's marks, model odds, comps). New look sub-tabs: Models / Classes / Compare.
  - Removed Dec 14 (owner: "remove the legacy tab. everything should just be our new models"), kept here as history:
    the **Bucket matrix** section (`BUCKET_MATRIX`, `renderMatrix` / `wireMatrix`) and the bucket cards (`RAW_BUCKETS`) are both written by `python3 scripts/build_buckets.py <Updated Hit Rates.xlsx> --last-done <newest completed season> --write`, from the player rows of the sheet's "Updated Hit Rates" tab (one source; the sheet's own summary rows are ignored, they had drifted). Every player is named on the cards. Repeater % uses Audit 4 Rule A: the newest completed class's one-season hitters are left out of the denominator. Hit-mark repeaters: QB 20+, RB 15+, WR 14+; TE cards use 12+ (the TE hit mark; `te12` on TE buckets). Colors: one red → yellow → green scale (0% / 50% / 100%). Compact toggle on by default under 640 px. The scripts (build_buckets.py, build_matrix.py, export_bucket_stats.py) and data/bucket-stats.json are deleted.
- `rookie-wr-tracker.html`, `rookie-rb-tracker.html`, `rookie-te-tracker.html` — data embedded as `const DATA = [...]` and regenerated by the refresh workflow. Edit both the page and its template in `scripts/`.
- `prospects.html` — 2027 Prospects (draft-capital odds), and Prospects 2.0. `draft-picks.js` (whose pick counts), `draft-feed.js` (the live picks) and `beta-odds.js` (2.0's odds at a moved pick) are shared with `draft-board.html`.
- Keeper: the menu's Keeper item opens the separate redraft / keeper calculator (https://calverrd.github.io/redraft-trade-calc/, repo calverrd/redraft-trade-calc). The old `keeper.html` was removed Dec 20 (owner: "we don't need the old keeper site anymore").
- `model-facts.js` — **one place for what the model numbers mean** (Dec 30 2026, branch `one-place`; the owner: "It seems silly that we should have to be updating them in so many places."): the hit, starter and
  top marks, the tier lines and names, the tier colours, and the years ("Year 2–3", "Years 2–4"), in two sets: "one" (the original models) and "two" (Prospects 2.0, Rookies 2.0). The line `use` says which set
  the pages go by, for `prospect`, `rookie` (this year's rookies), `young` (second- and third-year men, who stay on the original after the switch), `pick` and `season` (a finished season). It loads first on every page that
  names a mark. In code `mf('rookie.name')`; in a page's own text an element marked `data-mf` with `{rookie.name}` in it; `two:` or `one:` in front asks for a set whatever `use` says. Python: `scripts/model_facts.py`
  (each builder asks for its own set by name, so the switch never changes what an old model is fit on). Tests: `check_facts.py` (no page and none of the eight original builders keeps a copy; `KEEP` lists the lines that may, each with its reason. 2.0's own builders, `pos_model.py`, `wr_model_v3.py` and `make_beta_json.py`, still hold their marks and tier lines themselves: the check holds their files to this one. "Years 1–3" is typed on the pages, since it is also how the best-two results are counted),
  `check_facts_pages.mjs` (the pages with every fact turned to 2.0, and with the file missing). The odds stay in their own data files. **A rule built on the odds (the BUY at 50%, the report's 10, 25 and 40) isn't covered:** when the odds change meaning it is tested again.
- `data/two/` — **2.0's odds in the old files' shape** (Dec 31 2026, branch `switch-two`, not live): `wr.json`, `rb.json`, `te.json`, `qb.json`, `rookies.json` from `scripts/predraft/site_two.py` (2.0's odds, tiers and results on the old
  files' men and facts) and `pick-odds.json` from `build_pick_odds.py --two`. The pages load them only for the kinds the `use` line says "two" for; `site_two.py` stops, and writes nothing, when the two sets disagree about a pick, a
  result or a season. Made again after every rebuild of either set (`tests/predraft/test_site_two.py` fails if they are behind). The day's steps: JANUARY_PLAN step 5; every reader: `scripts/backtests/swap_check/SWITCH_LIST.md`.
  Rehearsed on Jan 1 2027 on a copy with a made-up finished 2026 season, the class of 2024 open and the line turned: what failed there came from the made-up files only (three rookies' games, one tier count).
- `report.html` — the Weekly Report (hub Report tab, lazy iframe). Movers has a second view, Usage 2.0 Beta (section 8, Dec 29).
- `draft-board.html` — the Draft Board (hub Draft Board tab, lazy iframe): Picks, Players and Odds views; the odds' method is in scripts/backtests/draft_avail.
- `trades.html` — the Trade Log (third view of the hub's Trades tab): real trades from `data/trades`, written daily by
  `trade-log.yml`. Search only, no values.

## 4. Data files and workflows

**data/stats back to 1999 (Dec 12, owner's request):** `build_stats.py` FIRST = 1999 (NUMBERS.md N19). Seasons before
2015 are built once, on the first stats-refresh run after this change, downloading their weekly stats, snap counts and
play-by-play themselves (fetch_nflverse.py still starts at 2015). Newest season first, and a season that throws is
recorded as a problem without stopping the others. Unrecorded columns in finished seasons are null, not 0 (`COV_COLS`;
NUMBERS.md explains the rule); each finished file lists them in `missing`. `data/stats/players.json` = every player's
first and last season (by gsis id, Sleeper id, "name|POS") so a card's season row and Career load only his seasons.
`build_ranges.py` stays on 2016 on (N20). Tested offline on cached 1999–2015 files (no play-by-play there, so no long-TD
bonuses or D/ST block in that test).

**The clock (Dec 30 2026, scripts/clock/README.md):** since Dec 24 GitHub has begun most cron lines 4 to 11 hours late. `clock.yml` wakes up about every half hour and starts each due job through its "Run
workflow" button, with the cron line in the job's `slot` box and in the run's title. The jobs keep their own cron lines: a late start that finds the work done stops in its first step. A new scheduled job
needs: its name in `JOBS` (scripts/clock/clock.py), or in the left-out list of `tests/site/check_clock.py`; the `slot` box, the run title and the `slot` job, copied from trade-log.yml; and
`(github.event.schedule || inputs.slot)` wherever it asks which line started it. check_clock.py fails until it has them. To stop the clock: Actions → Clock → Disable workflow.
**Reviews (Dec 30, on 48f61ff6):** Fable: three to fix first (the values job tried four times on a day KeepTradeCut fails; the pass rule had no code for its third part and counted a start as work done; ten planted breaks the check let
through). Gemini Neon: two; one doesn't hold (the commit step runs when the values read fails, so FantasyCalc's times are saved), the other is meant (a failed projections run gets a second try). Its small one, a person's three starts
stopping the clock, is mended too. Their second look: Gemini found runs stopped by a time limit pressed again (mended in 3dfd52ab, which it confirmed); Fable, on 3dfd52ab, two more: an answer from GitHub cut off half way
stopped the values job, and the report called work "done twice" when a run that saves and ends red was built again as meant. Both mended, with seven more planted breaks caught. Fable on those (45145fe4): **READY**; its four small points are done too (a strange list counted as no runs, one run read twice over two pages,
one odd job ending a tick, part 3 failing for a gate that was right to let a job run): **Gemini CONFIRMED all of it** (2be38271). **Live Dec 30** on the owner's "Push the clock". Not seen on GitHub yet: whether 48 lines of one file each get their own start.

Every workflow (rebuilt from the yml files Dec 9, audit A-04; times are UTC, and GitHub's own starts are often hours late):

| Workflow | When | Runs | Commits |
|---|---|---|---|
| `clock.yml` (Clock) | 48 lines a day, one each half hour | `scripts/clock/clock.py tick`: starts the jobs below that are due and haven't begun | nothing |
| `update-ktc.yml` (Update KeepTradeCut Values Daily) | daily 11:17, backup run 15:43 (does nothing if the values were saved since 11:17) | `scripts/fetch-fc-cache.mjs`, `update-fc.mjs`, `update-ktc.mjs`, `build_context.py`, `check_names.py`, `log_signals.py` | `ktc.json`, `ktc-history.json`, `depth.json`, `draft_latest.json`, `data/fc/*`, `fc-history.json`, `data/sleeper-names.json`, `data/depth-chart.json`, `data/player-context.json`, `data/signal-log` (each JSON only if it parses) |
| `trade-log.yml` (Trade log) | daily 09:23 | `scripts/trades/crawl_trades.py` (league list in the Actions cache, `.trade-state`) | `data/trades` only |
| `wr-model.yml` (Prospect Models) | daily 12:41; the big board refreshes Mondays or on a manual run | `fetch_board.py`, `sync_boards.py`, `wr_model.py`, `rbte_model.py`, `qb_model.py`, `b2s_proj.py`, and on `board-job` `prospects_v3/refresh_board.py` | `data/predraft-{wr,rb,te,qb,b2s}.json`, the four `data/*-board.json`, `data/board-consensus.json`, and on `board-job` `data/prospects-beta.json`, `data/prospects-beta-fit.json`, `tests/site/fixtures/beta_odds.json` |
| `stats-refresh.yml` (Tuesday refresh) | Jan and Sep–Dec: Tue 14:47, 16:11, 20:13 and Wed 13:13 (the Wednesday run allows a stale week) | `fetch_nflverse.py`, `check_games.py` (Dec 22: nothing below runs while a finished game has no stats, except on Wednesday), `build_stats.py`, `build_missed.py`, `weekly_state.py`, `refresh_rookies.py`, `build_context.py`, `check_outputs.py`, the projections steps below, `build_report.py`, then `write_column.py` only after a new edition | `data/stats`, `data/reports`, the rookie tabs + `ppg.json` / `signals.json` / `bf.json` / `data/player-context.json` / `data/refresh-state.json` (only if their gate passed), and the projections outputs |
| `proj-refresh.yml` (Weekly projections) | Jan and Sep–Dec: Mon, Thu and Fri 14:23 (Mon and Fri since Dec 23: a game-day forecast for that day's games), Sat 15:23, Sun 15:07, plus Sun after inactives (about 11:41am and 3:05pm Eastern; a gate job picks the daylight- or standard-time cron) | `scripts/proj/build_proj.py`, `build_lines.py`, `kdst_log.py`, `scorecard.py`, `scripts/y2/y2_model.py`, `y2_stage2.py`, `log_y2.py` | `data/proj.json`, `data/lines.json`, `data/lines-log.csv`, `data/projlog`, `data/proj-scorecard.json`, `data/kdst-scorecard.json`, `data/rookie-y2.json`, `data/y2-log` |
| `playoff-backtest.yml` (Backtest playoff odds) | manual only | `scripts/backtests/playoff_odds/playoff_odds_backtest.py` on the built-in leagues' past seasons (Sleeper) | nothing: pooled Brier scores in the run log |
| `lab-runs.yml` (Lab runs (Sleeper)) | manual only | Labs that need Sleeper's API: `lab62b` (Lab 62 Part B, the Auto adjustment's pull; reads the trade crawler's league list from the Actions cache, read-only) and `r44` (Lab 61 R44, team types, on the built-in leagues' finished seasons and DynastyProcess's value history); self-tests first | nothing: pooled numbers in the run log |
| `sleeper-archive.yml` (Archive Sleeper projections) | manual only (seasons input, default 2022–2025) | `scripts/backtests/sleeper_archive.py`: Sleeper's archived weekly projections, QB / RB / WR / TE / K / DEF | `data/archive/sleeper-proj-<season>.csv.gz` (for backtests of the real blend; a season with a failed week isn't written) |
| `pred-log.yml` (Prediction log) | every week, Wed 03:13 (Tue 9:13pm Central), plus manual: Jan and Sep–Dec everything; Feb–Aug the trade cards only (`CARDS_ONLY`) | `scripts/log/page_log.mjs` (the live page, headless, in each built-in league, with the trade cards from `scripts/log/card_log.mjs`; then every tab; New look only since Classic was retired Dec 10) | `data/pred-log` only; the run fails if the page check finds `${`, NaN, undefined, [object Object] or a page error |
| `snapshot-class.yml` | the 1st of every month 13:37, plus Mondays Apr–Jun | `scripts/snapshot_class.py` (repo files only) | `data/snapshots` |
| `backup.yml` | Sunday 07:23 | `git bundle` of every commit | nothing: a downloadable artifact |
| `build-predraft-data.yml` | Feb 20 and May 3, 09:23, plus manual | `discover.py`, `build.py`, then starts `wr-model.yml` (Dec 14: it no longer grades the models itself) | `data/predraft_*`; the model files come from that run |
| `rookie-refresh.yml` | manual only (the Tuesday refresh took over its schedule) | `fetch_nflverse.py`, `refresh_rookies.py`, `build_context.py`, `check_outputs.py` | the rookie tabs, `ppg.json`, `signals.json`, `bf.json`, `data/player-context.json` |
| `pick-odds.yml` | manual | `fetch_nflverse.py`, `scripts/build_pick_odds.py` | `data/pick-odds.json`, `data/pick-odds-report.txt` |
| `backtest-market.yml` | manual (inputs first_class, last_class, min_gap, min_value) | `scripts/backtest_market.py` | nothing (run summary) |

Shared files: the Tuesday refresh and Weekly projections both write the projections outputs and push with `git pull --rebase -X
theirs` (the run's copy wins a conflict). Since Dec 9 (A-05) each run first prints a warning naming any of its files that main
also changed while it ran. Weekly files the pages check against Sleeper's current week (A-03): `data/proj.json` (Projections
and Matchups say when this week's file isn't built) and `data/stats` (Stats says when the newest week is missing). `depth.json`
is dropped by the pages after 4 days, but it comes from the same daily job as `ktc.json`, whose header pill turns "KTC stale"
after 48 hours, so the pill warns first.

What each file holds:

| File | Written by | What it holds |
|---|---|---|
| `ktc.json`, `ktc-history.json` | `update-ktc.yml`, daily at 11:17 UTC (15:43 backup run) | KTC values (Playwright fallback, since a plain fetch gets bot-blocked); 120 days of history |
| `data/fc/*.json` + `data/fc/manifest.json` | same workflow, via `scripts/fetch-fc-cache.mjs` (runs first) | The site's only FantasyCalc source: pages never call `api.fantasycalc.com` (FC terms: cache and reuse across users). 18 files `fc-{1qb|sf}-ppr{0|05|1}-{none|tep1|tep2}.json`, all at 12 teams, overwritten daily. Each: `updated`, `params`, `fields` (`sleeperId, name, pos, team, age, val, rval, t30`), `players`, `pickFields` (`name, val, fcId`), `picks`. `val` = dynasty value; `rval` = the `isDynasty=false` value (TE premium included), else the dynasty payload's `redraftValue`. 36 GETs a day, 0.75 s apart. A failed format keeps yesterday's file (marked `stale` in the manifest) and fails the run. ~22 KB per file (~5 KB gzipped). |
| `fc-history.json` | same workflow, via `scripts/update-fc.mjs` (reads `data/fc/fc-sf-ppr1-none.json`, no API call) | FantasyCalc dynasty SF values for 12 and 16 teams, keyed `sid:<SleeperID>`, 120 days. First day saved Nov 25. FC currently returns identical values for 12 and 16 teams. |
| `depth.json`, `draft_latest.json` | same workflow | RB depth charts and injuries; nflverse draft picks |
| `data/archive/injury-daily/<season>/<date>.csv.gz` | injury-daily.yml (twice a day, Sep–Feb) | the current week's injury report and practice status as nflverse has it that day (nflverse keeps only the latest); for the January active-odds lab (Fable's review, Dec 20); nothing reads it yet |
| `ppg.json`, `signals.json`, `bf.json`, rookie-tab `DATA` | the Tuesday refresh (`stats-refresh.yml`); `rookie-refresh.yml` is manual only now; both via `scripts/refresh/refresh_rookies.py` | Veteran PPG (ppg.json: latest 8+ game season `ppg` / `gp` / `s`, plus `pv` = the season before, 8+ games, since patch 118), rookie signals, buckets; bf.json: each RB's backfield share |
| `data/player-context.json` | `scripts/build_context.py`: after the Tuesday rookie refresh, and daily in `update-ktc.yml` (after the FC cache and KTC) | Slim copy of the three rookie tabs' `DATA` (`fields` + one array per row) plus veteran ages (`vets`, `"POS|normname": age`). Ages use the hub's order: FantasyCalc `maybeAge` (from `data/fc/fc-sf-ppr1-none.json`) first, then `ktc.json`, so both pages put a player in the same age band (Nov 25: 306 FC, 43 KTC). ~100 KB, 29 KB gzipped. Read by the comparison tool instead of the rookie pages (~1.4 MB). |
| `data/streamers.json`, `data/streamlog/<season>-w<week>.json`, `data/stream-scorecard.json` | `scripts/proj/build_streamers.py` + `stream_grade.py`, in `proj-refresh.yml` (after the projections) and `stats-refresh.yml` (after the Weekly Report) | Weekly Report → Streamers: the pinch-start list for the coming week (from the newest projection snapshot), every run's list frozen for grading, and the weekly grade (usable start = QB1 / RB2 / WR3 / TE1 finish) |
| `data/stats/missed/<season>.json` | `scripts/refresh/build_missed.py`, in `stats-refresh.yml` right after the stats (this season's; earlier ones once, by hand) | Why a player has no stat line in a week, 2002 on (Dec 29): `p` by gsis id, `r` = runs of weeks [first, last, team, code, injury, report status, report week] (`np` / `pk`, on the field without a stat line: his share of the snaps in the injury's place). Read by the player card's Stats table and the Stats tab's game log, nothing else |
| `data/next-game.json` | `next_game` in build_proj.py, every projections run (Dec 24) | Sleeper's full-PPR number for the coming week (`season`, `week`, `teams` that play, `p` by Sleeper id; RB / WR / TE), for the usage forecast's ≈ PPG |
| `data/proj.json` "wx" | `scripts/proj/wx.py`, in every projections run (Dec 23) | The weather in Proj: `built`; `games` ("AWAY@HOME": hours to kickoff, roof, kinds of weather, temperature, wind, chance, mm, snow in cm; `none` = no hours came back); `adj` (team → percent for QB, RB, WR, TE, K). Teams already played keep theirs. No block = no forecast that run |
| `data/venues.json` | `scripts/proj/build_venues.py`, in `proj-refresh.yml` and `stats-refresh.yml` (after the lines) | The Weather tab's schedule: every game's week, teams, kickoff (UTC) and stadium; each stadium's name, place, coordinates and roof (scripts/proj/stadiums.json). A stadium with no coordinates is a note in check_data.py: add it there |
| `data/weather-effect.json` | by hand: `scripts/backtests/weather_report/parts.py` (static; rerun each January) | Each kind of weather's change in points at each position since 2000, with 90% ranges and the games behind it. Read by the Weather tab and wx.py |
| `data/age-curves.json` | by hand (static; rebuild only if the nflverse study is rerun); `nextYear.WR` by `scripts/age/next_year_wr.py --write` each January | `sell.table` (next-season 12+ odds by position / age band / above-median PPG, cells `[hits, players]`), `ageCurves.table` (next-season PPG retention by age) and `nextYear.WR` (the WR next-year formula, patch 118). One copy, read by `index.html` (SELL badges, next-year odds, team timeline), `bucket-explorer.html` (comparison) and `scripts/log_signals.py`. |
| `data/predraft_*` | `build-predraft-data.yml` (manual; discover or build mode) | Pre-draft prospect dataset |
| (run summary only) | `backtest-market.yml` (manual; inputs first_class, last_class, min_gap, min_value) | CHEAP/PRICEY backtest against DynastyProcess history. Never commits. |

Daily workflow safety:
- If FC fails (cache or history), KTC still runs (`continue-on-error`).
- `data/fc/*.json` files are committed only if they parse.
- The commit step uses `!cancelled()`.
- `fc-history.json` is committed only if it parses.
- A final step fails the run, so GitHub emails the owner, if FC failed.

Rookie refresh safety (`scripts/refresh/check_outputs.py`, runs before the commit):
- Every committed file must parse: the three pages' `DATA` (100+ rows, each with name, class and tier), `ppg.json` (200+ players, PPG −10 to 70, a season), `signals.json` / `bf.json` (season, non-empty players), `data/player-context.json` (row counts equal the pages', 100+ ages).
- Against the last commit: no file loses more than 15% of its rows (ppg/signals/bf compared only within the same season), and the season can't go backwards.
- On failure the workflow restores the committed files and fails the run (GitHub emails the owner). `build_context.py` also exits non-zero on missing or tiny `DATA`.

## 5. Value math (calculator)

- **Sources:** KTC, FantasyCalc (FC) or Blend (`w`% KTC).
  - FC is mapped onto KTC's scale with a quantile map.
  - FC TEs get FantasyCalc's own flat TE premium (×1.149 at 0.5 TEP, ×1.29 at 1.0; checked Dec 1 against FC's tep1 /
    tep2 cache files), applied to the `none` files (Dec 9, Trades audit T-09: this line used to say KTC's ratio).
  - The KTC TE tier is chosen from the league's `bonus_rec_te`.
- **Value adjustment** (the "stud premium") matches KTC's calculator exactly on reference trades:
  - Formula: `ktcRaw(p,t,v) = p·(0.09356 + 0.27519(p/t)^1.3 + 0.07029(p/(v+2000))^1.28)`.
  - It's solved with bisection and added to the side that holds the best single player (evalValues' studA), not the
    side with the bigger raw total (Dec 10 audit R16-02: this line used to say the latter).
  - The slider runs 0–1.5×; ×1.00 = KTC's own setting. The default is Auto (adjAuto: true), which sets the strength from
    the league's own past trades (calibrateAdj / refreshAutoFit; Blend floor ×0.40); moving the slider turns Auto off.
    **From `cuts-january` (after Week 18):** no fit from a league's trades any more. KTC 1.00, Blend 0.50, FantasyCalc 0.15 in every league (`ADJ_OWN`; J54, P15); "Back to standard" puts it back.
  - Blend grades the trade on KTC and on FantasyCalc and mixes each side's share (mixEvals), so even at ×0.00 a side's
    total can differ from the sum of its Blend rows; the page labels that difference "source mix", not "value adj."
    (R16-01).
  - Reference checks: 9999 vs 8804 → add 4501; 9999 vs 5624+5101 → VA +6863, add 6138; 5624 vs 5101 → add 2159.
    The "add" numbers match KTC exactly; the second trade's value adjustment itself is 6863.72, which the page rounds to
    6,864 where KTC shows +6863 (KTC drops the decimals). One point, display only (Dec 9, Trades audit T-06).
- **Fair:** within ±5% of the bigger side by default (slider).
- **Offer check** (`renderConsensus`; rewritten from the code Dec 9, audit R10-02): grades the trade under KTC, FC and Blend,
  but the red and amber calls use the two real markets only, KTC and FantasyCalc ("Blend isn't a third market"). The
  line for "win by too much" is max(12%, 2 × Fair). Six states, checked in this order:
  - Red: KTC or FantasyCalc (or both) says you lose.
  - Green "Safe to send": every source, Blend included, calls it fair (within ±Fair). When an asset is priced by only one
    source it reads "Looks fair under every source — but some values below come from only one source" instead.
  - Amber "Lopsided your way" ("Likely rejected" until Dec 23): KTC and FantasyCalc both say you win by more than the line. A caution, not a
    prediction: 57% of 389 accepted player-for-player trades were past it (N201).
  - Amber "Split market": one of them says you win by more than the line and the two are 20+ points apart; names what
    the other source's users see (fair / a smaller edge / favors them).
  - Amber "Might be rejected": one of them says you win by more than the line, the two within 20 points.
  - Green "No value source says you lose this trade": everything else (a normal winning offer), then "KTC and
    FantasyCalc both say you win it" or the one that does (Blend isn't a third vote; 8d64fd9).
- **League check:** grades the league's recent Sleeper trades (last 120 days, at today's values). It shows which adjustment setting and which source fit what leaguemates actually accept.
- **Picks:**
  - The next draft has per-slot values, from KTC/FC early/mid/late anchors interpolated by projected slot.
  - Later drafts use generic values.
  - Rounds 5+ (League C only; Nov 25, re-anchored Dec 9): neither source prices them, so they're estimates (`est: true`): 98% of each source's last round-4 pick (4.N) at the top of round 5, sliding to 52% at its end, halved each later round, on each source's own scale (FantasyCalc's 4.N is mapped to KTC's scale first, like round 4's own). Until Dec 9 the anchor was 4% of the 1.01, which left a 5.01 at an eighth of a 4.12 (273 vs 2,327 in Blend; audit R10-06). If a source has no round-4 price the 1.01 anchor is used.
  - Why League C's 4ths run above KTC's own (e.g. 4.03 = 2,611 Blend vs 2,383 KTC): FantasyCalc is translated onto KTC's scale by player rank, and FC's 4.03 (870) ranks with its ~200th player, which KTC values at ~2,840. Below ~#200 FC's values fall off fast while KTC's stay above 2,000, so FC's small pick values land high on KTC's scale. That's a real difference in how the two sources price late picks against fringe players, not a bug, so rounds 1–4 are unchanged.
    Dec 13 (Gemini's audit pass 2, reproduced here on the page's own values: 12-team superflex TE +0.5, Dec 13 ktc.json
    and FantasyCalc cache, ranks among the 386 players both sources value): both rank the 2027 3.12 with their #202–203
    player; FantasyCalc puts the 4.01 at #205 and the 4.12 at #229, KTC at #257 and #295. So it's in the ranks, not the
    conversion: FantasyCalc's trade market prices 4ths about 50–65 player places higher than KTC's crowd. Which price
    balances real trades is untested (a real-trades lab, owner's call).
  - Leagues over 12 teams map each overall pick onto the 12-team curve.
- **Lab 60 (Dec 13; plan filed first): what real trades say picks are worth.** The trade log's 24- and 32-team trades
  (27 since Nov 23 at trade-date KTC values; 278 since Sep 1 at today's): the site underpriced deep picks once the
  FantasyCalc fix landed (implied ×1.44 / ×1.35). The sources' own step between priced rounds (×0.83 a round, not
  ×0.6) with no 24-team discount fits (×1.17, 0.91–1.35; ×1.04, 0.95–1.12): adopted (N81, N82 retired). 12-team
  leagues unchanged. Part A (12-team 3rd/4th prices) can't be read: pick receivers lean +11–14% under every price,
  and a control added after looking shows why: in player-only trades the side taking more pieces is +17% ahead even
  after KTC's full value adjustment. Real managers pay more to consolidate than KTC's formula credits. That's the
  value adjustment's strength (P15, the owner's setting): reported, not acted on.
- **Gemini calculator audit, pass 2 (Dec 13; owner: fix the calculator's bugs now, since it's in use, rather than wait
  for January).** Every claim checked on the page's own code: index.html through the site checks' hook on a made-up
  league of each shape (no real league); the 12-team superflex shape reproduces League A's live 2027 4.03 exactly
  (KTC 1,944, FantasyCalc 914 → 2,386, Blend 2,165).
  - Fixed, 24-team rounds 3–4 (12-team rounds 5–8, past what either source prices): FantasyCalc's half was decayed in
    raw FantasyCalc units and then put on KTC's scale, where FC_SCALE's low end is steep, so it ran 1.8x KTC at 3.01 and
    6.4x at 4.24. Now the last priced anchor is mapped first and decayed after, as rounds 5+ already did
    (`pickValueFrom`'s toScale): about 1.25x KTC throughout (the round-4 market gap). Blend, 24-team 1QB shape:
    3.01 1,054 → 837, 4.01 691 → 302, 4.24 518 → 156; lottery picks the same way (3.01 1,048 → 822).
  - Fixed, one-anchor future rounds: a late slot past the round's single FantasyCalc anchor read as the mid value, so a
    future 4.12 equalled a mid 4th and future 5ths (anchored on the 4.12) priced above the next draft's on FantasyCalc.
    It now carries the slope from the round before, between the anchor and ×0.85 of it (N81's floor). 5-round 1QB
    shape: 2028 5th FantasyCalc 1,999 → 1,937 (2027's mid 5ths 2,010); 2029 1,990 → 1,938.
  - Unchanged, checked: the 12-team superflex shape (0 of 72 picks moved), 24-team rounds 1–2, every KTC value, and
    every pick inside the priced rounds.
  - Fixed, wording: the trade history chips and the offer check's last line counted Blend as a third vote; they now
    count KTC and FantasyCalc, as the trade card does ("KTC and FantasyCalc: X won / fair / split"; "FantasyCalc says
    you win it"). Display only (the Auto fit doesn't use these counts). The "might be rejected" line shows one decimal
    under 10%, so a fair −4.9% no longer prints as −5%.
  - Not bugs: the round-4 gap (above), and KTC_ADJ. The two Dec 13 morning trades were 21–31 points off KTC's live
    calculator; 18 more trades read that afternoon (every shape, 9,999 down to 597) put the shipped constants at RMSE
    10 points, largest miss 31 (one of those two), no trade on the wrong side. A refit on the same 20 reaches 8.6, so
    the constants stay (scripts/backtests/ktc_adj/; only 3 of the 4 constants are free, since scaling all four
    changes nothing). The rest is J18.
  - Gemini's confirmation pass on pass 2's fixes (Dec 14), each checked here on the page's own code:
    - TC-C1: in a 13+ team league with 5 rounds, rounds 5+ anchor on each source's 4.N, which there is past
      FantasyCalc's priced rounds (overall > 48); its half was decayed in raw FantasyCalc units and mapped after, the bug
      pass 2 fixed for rounds 3-4 (a 14-team 5.01 1,973 above the 4.14 1,640; a 24-team 2028 5th above the 4th). Now
      mapped first, decayed after (`fcOnKtc`). Unchanged at 12 teams and fewer. It came with 8d64fd9, which fixed rounds
      3-4 but not this anchor (before it both were off together, so no pick was out of order: the order rule passes on 514e1c2).
    - TC-C2: the trade analysis' Consolidation line said "KTC-style value adjustment ... credited to the side getting the
      best player" at Blend ×0.00 (there is none: the source mix) and on a near-total blowout (the totals split by the
      share, N99). It now says which; the green offer line above reads as the page does.
    - TC-C3: scripts/update-ktc.mjs keeps yesterday's Sleeper ID for a missed player only while today's Sleeper list
      still has it at his offensive position (`keepPrevIds`; 0 of today's 464 dropped, by Gemini's count).
    - Tests: tests/site/check_calc_picks.mjs (40 checks; a Site checks step): made-up leagues of 8-32 teams, superflex
      and 1QB values, 5 rounds: no later pick worth more in any year, one FantasyCalc / KTC ratio past the priced rounds
      (stated as not reachable at 8 teams), and the Consolidation line at ×0.00, ×1.00 and on a blowout. 14 fail on
      813b726; on 514e1c2 (before pass 2) the ratio rule fails at 14-32 teams. check_ktc_names.mjs adds keepPrevIds (21
      checks; 3 fail on 813b726). Not built: Gemini's lottery-sum and wording / decimal checks, and its f/k band of
      1.0-1.4 (the one-ratio rule is stricter and sets no band).
- **League rules by ID** (`HOUSE`, by `lgCode`, a short code of the ID; `LEAGUE_RULES` is empty and only for tests): League B's division playoff quotas, League C's division bracket, and the leagues' draft order are keyed by Sleeper league ID. **At each season rollover** Sleeper issues a new league ID. (Dec 24) The page now follows it by itself: it offers the switch, and the rules and settings carry over (`rulesOf`, `renewed`). By hand, once each league has renewed: copy the link again for the secret `MY_LEAGUES` (an old one still finds its way: the page and the trade crawler follow a league to its new year). **No new codes go into `HOUSE`** (Dec 30, Fable: the code can be worked back to the ID): a renewed league's rules come by its earlier IDs, which the browser keeps and the new link carries, or by last year's, which Sleeper gives. A league added by username from 2028 on, in a browser that never had it, has only the 2027 ID there and gets no house rules: the link brings them. Quotas only apply when Sleeper reports roster divisions. **Still to check by eye in each new league:** its `metadata.division_1` / `division_2` names, since the quota assumes division 2 = "Top Division" and division 1 = "Bottom Division"; and for League C that divisions 1–2 are still the East and 3–4 the West.
- **Trade playoff odds** (Nov 25): the calculator shows Playoffs / Bye / Title before → after for both teams (`tradeOddsStrip`), and one-team idea cards get a badge when any of them moves 1+ point for either team (`fillIdeaOdds`, filled a card at a time).
    - Engine: `playoffModel()` builds once per league data (cached by records, Win Now and PF): per-team scoring means, the remaining Sleeper schedule, and pre-drawn standard normals from a seeded PRNG (mulberry32, seed = league + weeks played). `runPlayoffSim(m, mu)` replays those same 2,000 seasons (about 2 ms), so baseline and "after" differ only through the two teams' means. A bench-only or picks-only trade gives exactly 0 for all teams.
    - Points per Win Now: only above-replacement scoring moves with lineup value. The slope is fit per league (team PPG on Win Now) and clamped to 30–50% of mean / average Win Now; it's used in both the baseline lineup term and the trade change. League A, Nov 25: 47% (r = 0.90), about 2.2 points a week per 1,000 Win Now (the first version used 100%, 4.8 points, which was too steep).
    - A trade moves a team's mean by that slope × the change in its best this-season lineup (FantasyCalc redraft values, picks 0). Past points per game were scored by the old roster, so mu' = w·(PPG + Δ) + (1 − w)·(lineup term + Δ) = mu + Δ.
    - Bracket: standard seeding with byes for the top seeds (6 teams → 2 byes, 12 → 4); `playoff_seed_type` 1 re-seeds each round (confirmed on League A's 2025 bracket: seed 1 played seed 6 in round 2); round length is `playoff_round_type` (`playoff_type` is the losers-bracket style): 0 = one week (both leagues; League B's 2025 bracket ran 3 one-week rounds), 1 = two-week final and 2 = two-week rounds are assumptions; each week of a two-week round gets its own draw; higher seed wins ties. Hidden once the regular season is over (live bracket odds are a separate item).
- **FantasyCalc input:** `fcFromCache` turns `data/fc/fc-{1qb|sf}-ppr{0|05|1}-none.json` back into FC's row shape for the sync code (the cache also holds FC's `-tep1` / `-tep2` files; index.html reads `-none` and applies the flat premium itself). The sync pill's tooltip shows the cache time.
- **Trend graphs:** follow the selected source once FC history has 2+ days; until then they show KTC. Blend history reuses today's FC→KTC map (an approximation).

## 6. Rookie-tab model (validated)

- **Usage per game:**
  - RB: carries + 2.5 × targets
  - WR: 2.2 × targets + receptions + 0.12 × yards + 0.5 × TDs
  - TE: targets + 10 × snap share
- **Hit / elite:**
  - Hit = a completed season of 8+ games at 12+ PPG (PPR, TEs +0.5 per catch).
  - Elite = WR 14+, RB 15+, TE 17+.
  - Tiers come from the owner's Hit Rates sheet (`scripts/refresh/sheet_tiers.json`), with an nflverse fallback.
- **Odds:** L2 logistic regression, C = 0.3, leave-one-class-out by draft class. Features per
  position (`scripts/y2/y2_model.py` FEAT): WR `[pdl, U, A]`, RB `[pdl, ppg, A]`, TE `[lp, U, A]`.
  WR and RB start from our own pre-draft odds (`pdl`); only TE still uses log draft pick (`lp`).
  Do not quote one AUC band for the whole tab — the positions differ materially. Use the
  canonical scorecard below.

### 6a. Canonical scorecard (pinned Dec 7 2026 — cite this, do not re-derive)
Any per-position AUC quoted anywhere — chat, handoff, column, commit message — uses this
population. Reconciled independently on Dec 7 against the stage-1 panel export; figures matched to four
decimals on both sides. NOTE: that export is NOT in this repo — it was a local file handed out for
replication, so nothing here reproduces these numbers today. Checking the panel in (with `ppg`
added, see below) is what would make this block independently verifiable.

    scored == 1  AND  done == True        training window 2011-2023
    TE additionally snapdata == True      so TE is 2013-2023. Without it TE is 136 players and
                                          lp AUC falls 0.8530 -> 0.7891, because 2011-2012 snp = 0
    target = best >= mark                 the best of YEARS 2-3, never a Year-2-only label
    marks  WR 14 / RB 15 / TE 12 (1.5 TEP)
    report AUC_all (every checkpoint row) AND AUC_fin (fin == 1, one row per player)

| pos | players | feature | AUC_all | AUC_fin |
|-----|---------|---------|---------|---------|
| WR  | 315     | `pdl`   | 0.8929  | 0.9141  |
| TE  | 118     | `lp`    | 0.8530  | 0.8930  |
| RB  | 222     | `pdl`   | 0.7911  | 0.7945  |
| QB  | 84      | `pdl`   | 0.7455  | 0.8047  |

**QB (added Dec 9, patch 81):** population = drafted QBs with 2+ rookie games (scored); mark 20 with 6-point passing TDs
(PPR + 2 x passing TDs); inputs pdl + ppg + A. On the 16+ starter mark: 0.90. Raw pre-draft odds on the same 84: AUC_fin
0.739. Research: ~/y2qb (local).

**Capped vs uncapped (Dec 9 audit, script rerun with print lines on the same cached data).** The WR and TE rows above are
the hit model BEFORE the "hit odds <= starter odds" cap; the odds the site shows are after it. AUC_fin, uncapped / capped:
WR 0.9141 / 0.9137, TE 0.8930 / 0.8940, QB 0.8041 / 0.8047 (the QB row above is the capped one), RB 0.7945 / 0.7945. RB's
figure is from the script itself (scripts/y2/y2_model.py rerun with print lines, same cached data), so it no longer
depends on the export. Pinned Dec 9 (patch 83) and quoted on How it works as RB 0.79. An earlier note here that "the file method gives TE 0.9065" was a rounding artifact: one TE's 11.98 best was
written to the file as 12.0 and counted as a hit. Since patch 82 the file never rounds a PPG up onto a mark (`shown()`).

**RB (pinned Dec 9, patch 83).** It was pending because the replication export has no `ppg` column, which RB's FEAT
needs. It is now computed in-repo by the build script itself (see "Capped vs uncapped" above), so the export isn't needed
for RB. The export remains WR / TE only.

**Pooled vs within-class (Dec 9, How it works audit H-01).** Every AUC above pools all classes: a hit in one class is
compared with misses in every class. Counting only hit / miss pairs inside the same class (recomputed from
data/rookie-y2.json, end-of-rookie-year odds `now`, settled classes to 2023, sitters left out): WR 0.9304, TE 0.9037,
RB 0.8638, QB 0.8558 (pooled from the same file: WR 0.9141, TE 0.8942, QB 0.8047, RB 0.7947; the TE / RB fourth
decimals differ from the table only because the file rounds odds to 1 decimal). The site quotes the pooled figures and
says so; the within-class ones are in the card's note.

**The mistake this block prevents** (Dec 7, mine): filtering `y2done` with a Year-2-only label
gives WR 0.877 / RB 0.779 / TE 0.806 on 161-108 players. That is a different *question*, not a
different filter, and it silently looks like a worse model rather than a wrong target.
- **Views:**
  - WR: Weeks 1–4, 1–8
  - RB: Games 1–4, 1–8, Last 4
  - TE: Games 1–8, Season to date
  - Year 2: Games 1–4 by default, plus a 1–8 toggle
- **Presets:** click-to-load. Hidden range syntax: `ge:N`, `lt:N`, `rng:A:B`; draft groups `r12`, `r13`, `r3p`, `d3u`.
- **CHEAP/PRICEY flags** show only in the Games 1–4 view (WR/RB), per the market backtest:
  - Week 5 PRICEY (2020–2025 rerun, Nov 26): live rule n = 5, −59% at 6 months and −65% at 12 months vs matched FAIR rookies, all 5 below the FAIR median at 12 months; looser 15%-only gap n = 17, −48% / −56% (95% −73% to −31%).
  - Week 9 flags didn't help.
  - Rerun the backtest each season.
- **Refresh fields:** `tdn`, `b3` (typical best PPG in Years 1–3), `y2w8`, `u28`, `g28`.

## 7. Testing

- **Playwright:** `/opt/npm-tools/node_modules/playwright` or `/opt/node-tools/node_modules/playwright/index.mjs`, depending on the session; Chrome at `/usr/bin/google-chrome`.
- **Tailwind CDN** is blocked in tests: stub it with `addInitScript(() => { window.tailwind = { config: {} } })`.
- **Mocks:** mock Sleeper, FC and the data files with `page.route`, or serve the repo with `python3 -m http.server`.
- Unmocked Sleeper calls (matchups, `state/nfl`) show up as `ERR_FAILED` in tests. That's expected; real page errors show as `pageerror`.
- **Before pushing,** check the KTC reference trades in section 5 still match.
- **The Value chart** has its own self-test, `tests/site/check_chart.mjs` (Dec 13, after Gemini's audit; a site-checks step):
  filters, sorts, Show more, the Tier Grid on each source, strategy tags and their pills, a league switch, the player
  card's Career view with a failed season, alias-keyed rows, phones. Offline it needs `OFFLINE=1 TW_CSS=<tailwind sheet>`.
- **The Prospects page** has its own self-test, `tests/site/check_prospects.mjs` (Dec 14, after Gemini's audit; a
  site-checks step): the page's formulas against every row the model files scored, the caps and the model-shape guard,
  filters, sorts, the pick editor and its saved edits, injected draft / missing / slow files, phones, and every
  prospect's player card in the hub, and the page after the draft on `tests/site/fixtures/postdraft/` (the builders'
  own files for a made-up draft; rebuild with `tests/site/fixtures/make_postdraft.py` when the class changes).
  `tests/site/check_postdraft.py` tests the class snapshot and the daily draft-name alarm on the same kind of draft.
- **The Prospects 2.0 Beta tab** has its own self-test, `tests/site/check_prospects_beta.mjs` (Dec 22; a site-checks step):
  all four positions against `data/prospects-beta.json`, row by row, and the live board the same with and without that file.
  Offline it needs `OFFLINE=1 TW_CSS=<tailwind sheet>`.
- **Draft night's real picks** have `tests/site/check_draft_live.mjs` (Dec 30; a site-checks step; `PART=A` to `I`, `SHOT=<folder>` keeps pictures) and `tests/site/check_beta_odds.mjs` (no browser; in quick.py).
- **The Rookies 2.0 Beta view** has its own self-test, `tests/site/check_rookies_beta.mjs` (Dec 22; a site-checks step): the page
  alone, then inside the hub, with the four Year 2–3 cards compared before and after. Offline it needs `OFFLINE=1 TW_CSS=<tailwind sheet>`.
  Its sources and its Tuesday run have `tests/site/check_rookies_refresh.py` (no browser, no pandas); `tests/refresh/check_rookies_weekly.py`
  replays last season through that run (needs the raw files).
- **The League tab** has its own self-test, `tests/site/check_league.mjs` (Dec 14, after Gemini's audit; a site-checks
  step): an orphan and a co-owned roster, the lottery's exact odds, both draft orders, playoff odds and their trend, a
  league's own playoff field, Rankings against the playoff model's numbers, Fit, the filter pills, matchups, a traded
  pick, Trade History across league switches (and one while trades load), an injected finished season, phones. It
  serves two made-up leagues built from fixture.mjs. Offline it needs `OFFLINE=1 TW_CSS=<tailwind sheet>`.
  The four nickname lists (index.html `BOARD_ALIAS`, prospects.html `PROS_ALIAS`, draft-board.html and
  bucket-explorer.html `BOARD_ALIAS`) copy `scripts/predraft/sync_boards.py` ALIAS, and the tests fail if they drift
  (check_prospects.mjs: the hub's and the Prospects page's; check_draft_board.mjs and check_buckets.mjs: theirs = the
  hub's): add a nickname there and in all four pages.
- **The Draft Board** has its own self-test, `tests/site/check_draft_board.mjs` (Dec 14, after Gemini's audit and F14's
  Draft Board part; a site-checks step), embedded in the hub on the made-up league: the handoff, the lottery draw
  against `lotteryDist` (40,000 draws), Lottery / What-if / Reset, pick edits in both saved forms, the big-board players,
  the sorts and ghost picks, a made-up live league draft with a nickname pick and replay, the board on
  `tests/site/fixtures/postdraft/`, phones. Offline it needs `OFFLINE=1 TW_CSS=<tailwind sheet>`.

## 8. Open items

- **Dated test plan, January and February 2027 (written Dec 11 2026, owner: yes).** No model changes during the
  fantasy playoffs. Every test below runs the house way (each class or season held out, 90% ranges by resampling, one
  change at a time) and has its pass rule written here before the first run; what fails is logged under "Tried and
  rejected" with its numbers, and the shipped version stays. Blend weights stay the owner's call (report, don't propose).
  **Then, an improvement pass (owner, Dec 11):** once Fable's registry is complete (every forecast graded and its check
  re-runnable from the repo), try to make each established formula better, one at a time, the registry's order by how
  much it moves decisions: a challenger per formula, its pass rule written first against the shipped version on
  unseen seasons, one change at a time; what fails is logged and the shipped version stays.
  **January (after Week 18, once the season's stats are final):**
  - J1. Sell table (SELL NOW / SELL WINDOW) cells refit with 2025 -> 2026 outcomes. The SELL rules don't change (owner).
    Build both age-curves.json tables (sell.table, ageCurves.table) with a script in scripts/age/ for the first time
    (Fable R41-06: today they are "by hand"; Fable's agetable_lab recount reproduces sell.table exactly and seeds it).
  - J2. WR next-year formula: `scripts/age/next_year_wr.py --write` with 2025 -> 2026 added. Then two tests (R39-05):
    a tighter fit (L2, C below 1.0) and a shrink for seasons still in progress (11-12 games against the full seasons it
    was fit on). Pass: log loss better with a range that clears zero, and the top band within 5 points of what happened
    (85%+ said 91%, did 81%). If it passes, the 90%+ display cap comes off; if not, the cap stays.
  - J3. Missed-season veterans (R39-02, under 8 games last season; now "no percent"): last full season's PPG plus a
    missed-season flag. Pass: Brier skill over the flat base rate (15 of 73, 21%) with a range that clears zero, and
    every 10-point bin within 5 points. Then the card shows a percent again; else the line stays without one.
  - J4. RB and TE next-year: recheck the age table against a formula like the WR one (TE passed narrowly in Dec; Fable
    advised waiting). Same pass rule as the WR rebuild.
  - J5. Injury cutoffs, graded on the season's pred-log / signal-log snapshots: the redraft cut (rdv / RDV_MED 25%) that
    separates season-ending injuries (Fable: maybe 42% of C:SELL injury players play again that season), and rbuy_ir's
    horizon (6-month flip, where the ungated rule hit 86%, or 12-month hold, where the model gate helped). The horizon
    is the owner's call once the numbers are in.
  - J6. QB blend weight on the clean 2022-25 Sleeper archive (sbt_blend.py and the weight fit): report only; the shipped
    0.60 against the live-scale range. Owner decides.
  - J7. Betting-line step (top_down_blend_test, graded live since Week 13: 4.264 -> 4.247): move it into the live blend
    for next season if it misses less in at least 4 of Weeks 13-17 and start / sit isn't worse; else it stays a
    scorecard line.
    **That rule was stopped Dec 20 (JANUARY_PROCESS §7, `swarm/dec-updates`):** J7 is judged on `tdgm` in the 2022-2025 backtest, bias-matched, on closing and on Tuesday's lines (J34); the live weeks can only veto.
    Plan and code filed Dec 23: scripts/backtests/j7_lines_step. The yardstick is the number the page shows now, the learned mix, not the old blend. JANUARY_RUNBOOK step 20.
    **N1 cutover (Dec 18 2026): from Week 16 the projection trains from 2013, not 2020 (NUMBERS N1).** Weeks 13-15 of
    this check were graded on the 2020-trained projection, Weeks 16-17 on the 2013-trained one. Both sides of the
    comparison use our projection, so the switch moves both; read Weeks 13-15 and 16-17 apart before calling it.
  - J8. Playoff odds with division seeding: pull the simulator out as a pure function, model division winners'
    automatic bids (the division quotas and bracket already in LEAGUE_RULES), regrade with the playoff backtest. Pass: division
    leagues' Brier skill up (today +5.6% overall against +15% without divisions) and no league worse.
    Gemini's review (Dec 12): the page already seeds division quotas and fixed brackets (playoffSeeds); the backtest is
    what ignored them (it seeds the overall top teams), which is why its division seasons ran hot (said 94%, 85%
    happened). Plan: port LEAGUE_RULES down each league's previous_league_id chain into the backtest, with the page's
    field size, bracket slots and seeding, 0.5-win median ties, and the same random numbers for model and records-only.
    Step 0 first: at 0 games left, the port's playoff field must match the real field in every finished season. Pass:
    the 4 division seasons' Brier below 0.1202 with the top band closer than 94% / 85%, their skill over records-only
    above -1.3%, all 10 above +5.6%, the 6 others unchanged at +15.0%, no season worse. Needs Sleeper (Chrome or
    Actions). The pure-function refactor of the page is code: January, after the playoffs.
    Lab 59 (Dec 13, GitHub Actions run #3, the page's own code via po_core.mjs; scripts/backtests/lab59/):
    - parity with Dec 10 on the 6 no-division seasons: +15.4% vs +15.0%;
    - the custom division rules reproduce Sleeper's playoff field in only 2 of 4 division seasons;
    - in those 2 the model is level with records alone (playoffs −1.7% equal-season, −0.0% pooled); the 2 mismatched
      seasons +1.2%;
    - all 10: playoffs +8.5% equal-season / +6.9% pooled, bye +6.9%, title about 0.
    So applying the page's division rules doesn't close the gap: division-specific work needs its own plan, after a
    private per-league look at why the division seasons lose. Part B (Sleeper's default division rule) had no
    reachable season to check, so it can ship in January only as a correctness fix. How it works' line could move to
    the fairer all-league numbers (owner's call).
    Owner (Dec 13): the league's first season ran differently, to sort teams into the stronger and weaker divisions.
    That explains one mismatch. Private per-league check (Dec 13, the owner's browser), the quota league's actual
    playoff field each season:
    - 2023 (first season): the top 8 overall;
    - 2024: all 8 from division 2;
    - 2025: 6 + 2, which the current rule matches;
    - 2026 (in progress, bracket set): the top 8 overall (5 + 3), not 6 + 2.
    Owner's decision (Dec 13): model the playoffs on 2025's rule (6 + 2). It is the league's rule, so the page keeps it,
    and Sleeper's 2026 bracket (the top 8 overall) isn't treated as the rule. Lab 59's division-rule group is already
    the 2025 seasons, so its result stands; no rerun with older rules.
  - J9. Already on How it works' list for Jan 11: next-draft pick aging; the rookie WR odds-riser card (fresh check).
  - J10. Fable brief 41 follow-ups (patch 124 did the wording). Team timeline (R41-01): re-grade with base season 2025
    (Fable's tl41.py / tl41_teams.py, now in scripts/backtests/brief41/), and try to improve it: one flat ratio per
    position (it missed less than the age curve for single players on unseen seasons, 4.38 against 4.59) and a curve
    refit by the new script, each against the shipped curve, rule written first. Waivers "Strong role" (R41-02): the
    newcomer half carries most of it (+1.8 PPG against +0.7 for the jump); test the two halves as separate tags.
    A trade's effect on playoff odds (R41-03): grade it once the prediction log holds two seasons of rosters and
    redraft values (saved since Dec 10). The Day 3 RB card note, parked until the season ends.
    Lab 53 (Dec 12, base 1999-2024, the shipped curve graded on the 16 seasons it never saw): keep the curve. One flat
    ratio per position loses team order badly (tilted 1 year -0.166 against the curve), and a refit by the same recipe
    ties it (-0.001; walk-forward -0.023). On 16 seasons the curve beats plain PPG in age-tilted leagues (+0.155, 2.5th
    +0.053; brief 41's 5 seasons had a range through zero), and its badges hold up (Window closing teams fell 83% of the
    time against 51% for unlabelled teams at the same rank). Single players: still no better than plain PPG (-0.007).
    January: re-grade with base 2025 only; no new curve.
  - (Dec 18) J10 Strong role (scripts/backtests/j10_strong_role/, plan first; brief 41's rows, 2016-2025, reproduces its
    numbers): newcomers +1.77 PPG over the next 4 weeks vs same-PPG free agents, jumps +0.72; newcomers lead by +1.05
    (+0.51 to +1.62), 8 of 10 seasons -> the plan's rule says split into "New starter" and "Bigger role". Against
    non-jumpers over the same xFP bar, jumps add only +0.09 (crosses 0): the "Bigger role" edge is the xFP level, not
    the jump. Same seasons that raised the question; 2026 is the fresh check (runbook step 15). Page change in
    January, with Gemini's audit. J19 parked for January (owner).
  - (Dec 18) D/ST lab, the streaming site's ideas (scripts/backtests/dst_lab/, plan filed first; 4,544 scored team-games
    2017-2026, walk-forward, against a refit of the live projection, k = 4): opposing starting QB's sack / INT rates
    +0.0052, opponent-adjusted offense (SOS ridge) +0.0060, pace -0.0027 (range crosses 0, 5 of 10 seasons), weather
    as played +0.0018 (an upper bound): none passes. The live D/ST projection (MAE 4.646) stays.
  - (Dec 18, owner) For the January merge: the prediction log's tag rows add rdv and RDV_MED (J5 schema; on the branch in
    460d87f as two columns at the end, `rdv` and `rdv_med`; logging starts once pred-log.yml runs it from main). J16: P6-P7 need
    Sleeper's head-to-head games (Actions only) and P4-P5 wait for the B2S switch; J19 needs its Step 0 inputs rebuilt
    (scripts/backtests/JANUARY_RUNBOOK.md, "Not runnable from this workspace").
  - (Dec 18, later) Staged, nothing scored, each refuses or reports "waiting" until 2026 is final:
    - J13 `scripts/backtests/j13_rb_odds/j13.py`: lab 52's rows reproduce the shipped RB odds exactly (b0 -0.3109,
      n 2178); the W3 candidate is fit on 2016-2025 and frozen in j13_candidate.json (b0 -0.2805, x1 0.243, x2 0.027,
      td 0.2518: the td weight is positive as in lab 52, and x1 takes most of x2's weight once td is in); `--confirm`
      scores both on 2026 weeks 5-13 once (ship if the gain is above 0).
    - J3 `scripts/backtests/jan_age/j3_missed_season.py`: lab 50 Part D's rows and model from 2001 (J12; **from 2011 since Dec 28, the floor**); on 2011-2024
      it reproduces lab 50 (87 graded, 23 repeated, 935 fitted rows, Brier -0.0144, walk-forward -0.0185). Bins with
      under 20 players read "can't tell" (P50-5). Base season 2025 scored once.
    - J7 `scripts/backtests/jan_prework/j7_betting_line.py`: reads the live scorecard; Weeks 13-14 graded so far (tdg
      better in both on MAE; pooled start / sit 0.638 vs 0.640, a hair worse so far); 13-15 and 16-17 printed apart.
    - J5 `scripts/backtests/jan_prework/j5_injury_cuts.py`: 33 players tagged csell_ir and the rbuy_ir list, at their first
      snapshot (Dec 10 / 16); played-again outcome after Week 18. The 25% cut itself can't be moved from these logs (they
      keep redraft rank, not rdv): add rdv and RDV_MED to next season's tag rows to test other cuts.
  - (Dec 18, owner's calls) Filed before 2026's last weeks are seen: J11's tiebreak (the formula if it beats the base
    rate and PPG alone on base season 2025, else PPG alone; jan_age/PLAN.md); P1 × 0.75 / R4 alpha 10 / R2 last 3 → 2
    re-scored one by one and together on 2026 Weeks 15-18 (jan_prework/PLAN.md "January confirmation"; **closed Dec 28 by the owner, not re-scored**); TE's lower
    tail (2026 alone 17-23% or the TE lower quantile reopens). QB-vs-QB start / sit divisor 11.2 wired (N142).
  - (Dec 18) Staged, nothing scored: J1 `scripts/age/build_sell_table.py` (parity with the shipped table on 2015-2024,
    every cell; the age-curve table isn't reproducible from a recount and keeps its by-hand numbers until its recipe is
    pinned; band edges and pooling → R60); J6 report (N6: shipped weights inside their ranges except WR 0.30, just
    outside 0.20-0.25, +0.0014 MAE; owner's call); J14 `scripts/backtests/j14_signals/audit.py` (dry run to Dec 16:
    integrity clean, values withheld; note before Jan 11: with the 35% / 3-peer rule only 3 of 11 SELL NOW and 5 of 8
    SELL WINDOW players have enough peers on KTC. Owner, Dec 18: the 35% grade stays primary, and SELL NOW / SELL
    WINDOW are also graded with peers within 50%, reported beside it (FALLBACK in audit.py; picked on peer counts only:
    8 of 11 and 5 of 8 on KTC)); J6: owner keeps the weights as they are; J17 `scripts/backtests/j17_role_refit/refit.py` (R33 chain, cap p95
    filed, N147; `--confirm` on 2026).
  - (Dec 18) J2 / J4 / J11 staged: scripts and pass rules in scripts/backtests/jan_age/PLAN.md, `scripts/age/next_year_qb.py`
    (J11) and `scripts/backtests/jan_age/jan_age_lab.py` (J2, J4), tests in tests/age/; both refuse to score before the 2026
    season is final. B2S migration plan (owner, Dec 18): scripts/backtests/b2s_migration/PLAN.md (P-04 held).
  - J11. QB next-year odds (lab 50 passed, Dec 12): ship the formula (6-point passing TDs, 16+ next season, 8+ games)
    with scripts/age/ code like next_year_wr.py, after confirming on base season 2025 (outcome 2026), scored once.
    The card shows it like the WR line. Lab 50 also reran J3 (missed season: no) and J4 (RB, TE: no) on 2011-2024.
    Gemini's audit (Dec 12, PASS) adds two steps before it ships: a check that age earns its place for QBs (the
    formula against PPG alone and PPG + last season, reported, no rule), and the production script's scaling to
    match next_year_wr.py (pandas std, ddof 1; the lab used numpy's ddof 0). For J4: the TE formula on PPG without
    touchdowns (lab 50 B2: AUC 0.596 -> 0.731, 90% range clear of zero, missed the 97.5th by +0.0039 and ran 9
    points hot in its top band, n 28) is worth one recheck beside J2's tighter fit, with base season 2025.
    Fable's points (P50-1 to P50-7, after the run; lab50 README): the smoothed table changes nothing; but most of the
    QB gain is this season's PPG alone: the formula beats a PPG-only line by -0.0086 (90% -0.0203 to +0.0027, 9 of 14
    seasons, walk-forward -0.0154). Owner's call in January: the WR-style formula (age and last season help a little,
    not clearly) or PPG alone (the simplest line that passes).
    Gemini's workshop (Dec 12, 2000-2024 from the next-labs package; design data now, so January's new evidence is
    base season 2025 alone, scored once). Rerun here, same numbers. Tried, all: WR C 1.0 / 0.5 / 0.25 / 0.15 / 0.10 /
    0.05 and in-season shrinks (toward last season at m 2 / 3 / 4, toward the mean at 3, a games-left form at 4 / 6);
    TE B1 and B2 at C 1.0 to 0.10 against fixed, smoothed and in-fold rebuilt tables; QB PPG alone, + last season,
    the formula at C 1.0 / 0.5 / 0.25; RB the formula at C 1.0 to 0.10. Results:
    QB: the formula beats PPG alone -0.0228 (90% -0.0351 to -0.0105, 20 of 25 seasons; walk-forward -0.0193), but
    the margin is mostly 2000-10 (-0.0500); on 2011-24 it is -0.0104. Top band 88 / 87.
    TE B2 (no-TD PPG, C 0.25): -0.0538 against the fixed-cell table (97.5th -0.0043; -0.0575 against an in-fold rebuilt
    table), 15 of 25, every era better. Its top band reads 87 / 84 pooled but 88 / 80 on 2011-24 (n 35): 8 points
    hot on recent seasons, the same pooled-era trap Gemini found for WR.
    WR J2: tighter C changes nothing (-0.0001); 85%+ said 89.7 did 92.9 in 2000-10 but 91.3 / 83.1 in 2011-24, so
    pooling hides recent overconfidence and the 90%+ cap stays. The games-left shrink helps at 8 games (-0.0055,
    90% -0.0113 to +0.0008) and is flat by 11-12 (-0.0015 / -0.0004).
    January candidates (one test each, rule written first): TE B2 at C 0.25 against the rebuilt table; QB the formula
    (C 1.0); WR C 0.25 and the games-left shrink (w = 4 x (16 - games) / 16), low odds. RB stays on the table.
    Before either ships: an outside audit (Fable) rebuilds the veteran season table from the raw nflverse files and
    compares it to ours (scoring, TE premium, QB TD points, games played, age). Every check so far, Gemini's and the
    rerun here, used our own build, so a mistake in it would repeat in both.
    Recent-season calibration (owner's call, open): Gemini proposes the pass bar stays pooled and a 2011+ top band
    more than 5 points hot only triggers the 90%+ display cap. Checked here (2011-24): that fixes WR (80-90% said 84
    did 83; 90%+ said 94 did 87) but not TE B2 at C 0.25 (80-90% said 85 did 78, n 23; 90%+ said 94 did 83, n 12), so
    a 90%+ label would still overstate. TE repeats less now (62% of 2000-10 cases, 55% of 2011-24); QB more (61% to
    72%). If the rule is a cap, the 2011+ band should set where it sits (TE: 80%+), not just whether there is one.
    Settled Dec 12 (Gemini agreed; owner forwarded it): the pass bar stays pooled on 2000-2025; the 2011+ top band
    sets where the display cap sits. TE B2: 80%+ (2011-24: 60-80% said 71 did 74, 80-90% 85 / 78, 90%+ 94 / 83);
    WR: 90%+ as now; QB: no cap while its 90%+ band stays within 5 points (2011-24: 94 / 89).
  - J12. Wider windows (owner, Dec 12: "use every season the data supports"; CLAUDE.md rule 5). The sell table (J1)
    is built on 2015-2024 by an old choice: recount it on every season nflverse covers (weekly stats from 1999,
    so base seasons from 2000); the SELL rules don't change, the cell counts do. The WR formula (J2), the RB / TE
    recheck (J4) and the QB line (J11) refit and grade from 2000 too. Each plan states its window first.
    **Dec 28: reversed by the 2011 floor (owner; CLAUDE.md rule 5, NUMBERS N236, JANUARY_PROCESS section 13). The sell table
    recount and J2 / J3 / J4 / J11 start at base season 2011, not 2000.**
  - J13. Weekly Report starter odds, RB (lab 52, Dec 12): add points over xFP (season PPG minus season xFP per game) as a
    third input. It passed every condition, but the bound cleared zero by 0.00001 and the gain is 0.7 skill points, so
    low odds. Its weight is positive: RBs who outscore their xFP keep doing so. Refit on 2016-2025, then confirm once on
    2026 weeks 5-13 after the season is final (gain > 0). Every swap of actual points for xFP did worse at RB, WR and TE.
  - J14. Jan 11 signal-log audit, rules filed Dec 12 before any outcome was looked at (Gemini's draft, checked here).
    Unit: one row per player and flag, at the first day the flag is logged (player-days reported as a second table).
    Live flags (SELL NOW, SELL WINDOW) graded apart from flags still logged as shadows: WR BUY, Y2 JUMPED and CHEAP /
    PRICEY (retired Dec 8; every CHEAP / PRICEY row so far is after Week 8) and MISSED TIME (no longer on the hub: only
    the unlinked tracker pages carried it). Counts are small
    (SELL NOW 11, SELL WINDOW 8, WR BUY 5, Y2 JUMPED 6, MISSED TIME 35 of which 24 priced), so Jan 11 is a direction and
    integrity check only: nothing is retired or promoted on it. Value: log change in KTC superflex (FantasyCalc as a
    second read) from the first logged day to Jan 11, minus the median of unflagged players logged that same day at the
    same position within 35% of his value (3+ peers; no age match, because SELL NOW flags every older player and an age
    match left 0 of 10 with peers; rookie flags also match rookies only); 5,000 player resamples. On the field, Jan 11 can
    only settle the sell rows built on last season (sell.last, against the 21% that past players coming off a missed
    season repeated): every other sell row's odds are about 2027. Logs before Dec 11 (schema 2) lack sell.last and used
    today's age: derive last from sell.season, and grade the odds only from schema 3 (Dec 11 on). SELL rules are the
    owner's: report only.
  - J15. **Dropped Dec 31 2026:** the view came off with the accuracy list the owner said yes to (it was a third way to say "scoring above or below his role"). As filed: Usage Chart, "Role Forecast vs PPG" view upgrade (owner, Dec 12): tier lines on the score axis set from where
    the position's qualified players sit (median, the starter line such as WR24 / TE12, the top 5), a trend line beside
    the diagonal, a tap-to-pin player card (usage score and next-4 forecast, season PPG, rest-of-season finish ranges,
    next week's projection, key shares) and name labels thinned on phones. Team-colored dots, no player photos, and none
    of the outside chart's score names. Waits for the final Role Forecast (Gemini's usage-score workshop and the
    last-season PPG call), then a mockup for the owner, then the build.
  - J16. The rework list at the end of NUMBERS.md (Dec 12: P1–P9 and R1–R12 so far; it grows as the register
    covers more files). Hand-set priors: test P1–P9 against values fit only from earlier seasons. P1–P3 (weekly
    projections, including QB 15.5) in the walk-forward backtest behind scripts/proj/README.md's 2022–2025 table, run in
    GitHub Actions because it needs the xFP and injury files; P4–P5 in the Year 2–3 stage 2 frame, held out by draft
    class; P6–P7 on the real head-to-head games the Bessel check used. P8–P9 act only before games are played. Plan and
    pass rule filed before any run, every season the data supports (rule 5). A Dec 12 descriptive check of P1 (no pass
    rule) is in scripts/backtests/priors_check/: QBs with no last season averaged 10.15 PPR a week in 2020–2025.
  - J17. **Dropped Dec 22 (JANUARY_PROCESS §7): Role Forecast v3 replaced it on the current season.** As filed: Role Forecast "≈ PPG" calibration, WR (lab 57 passed, Dec 13): a quadratic curve on the forecast (Q; the hinge
    H passed too, weaker) removes WR's bowl-shaped bias. The bias reads low at both ends and high in the middle: top
    decile −0.39 → +0.11, full-curve MADB 0.32 → 0.14, jackknife t 3.96, MAE −0.009, ranks unchanged. RB and TE: no.
    Before shipping (Gemini's review, checked):
      - refit the base weights first in one reproducible script (UTIL_W → UTIL_W2 → WR Q), because the Dec 4 UTIL_W
        weights don't reproduce from role_forecast_blend.py's refit; confirm the refit matches or beats them on 2026;
      - ship Q, not H;
      - cap the bend, not the output: above a cap point, keep Q's bonus fixed and continue at slope 1. Uncapped, Q
        over-corrects the top 1% of WR forecasts (−0.53 → +0.70, 20 players; lab57/q_shape_after_out.txt). Choose the
        cap point in the January plan, before looking at 2026;
      - Q is increasing from 0 up (vertex −22.7);
      - confirm once on 2026 when it's final.
    Owner's choice (Dec 13): the curve changes WR's "≈ PPG" only; the 0–100 Role Fcst score keeps its linear formula
    for every position (consistent with RB / TE and J15's tier lines). Feeding the score would have pulled mid-tier WRs
    down about 4 points (8 PPG: 44 → 40) and lifted a 0 PPG WR to 6.
    Cap point: Gemini proposed 16.5 (where the bonus equals the top 1%'s −0.53), then withdrew it on Dec 13 because it
    was solved from the 2016–2025 residual we had already looked at. A cap at the 99th percentile (18.24, bonus +0.975)
    would still overshoot the top 1% (about +0.45). The January plan picks a round training quantile on principle
    (p95 or p97.5 of the training forecasts), written down before 2026 is looked at; 2026 is the test.
    Lab 58 (last season as a starting point) runs
    after the 1999–2015 stats files build.
  - J18. Done Dec 13 (owner: fix the calculator now). Was: calculator leftovers from Gemini's audit pass 2. (a) the
    KTC job fix went live and a hand-run (run 40) gave all 464 KTC players Sleeper ids, up from 458, with none changed;
    (b) the dead code is removed (60 of 60 page texts and screenshots identical); (c) blowouts split by the share (N99).
    The original items:
    (a) scripts/update-ktc.mjs: six KTC players have no Sleeper id (five nickname spellings, plus Travis Hunter, whose
    primary Sleeper position is CB, so `sleeperIndex` / `buildNames` skip him and data/sleeper-names.json lacks him).
    The page recovers five through FantasyCalc and its name aliases; Gabriel Davis (KTC-only, 560) can't be placed on a
    roster. Fix: accept `fantasy_positions`, strip accents in `normName`, an alias list; run the workflow by hand once
    and compare ktc.json before it goes on the schedule (the job needs Sleeper's full player list, which only Actions
    fetches). (b) Dead code: `renderTradeTake`'s `cv.override` / `majLose` / `majWin` and `renderConsensus`'s 'think it
    favors them' can't run now that only KTC and FantasyCalc vote; remove with an exact DOM-text diff (CLAUDE.md rule 4).
    (c) `blendOnRows`: on near-total blowouts (a side worth ~99% of the trade) the shown Blend totals blow up (the
    share's s / (1 − s) term); the % and the verdict are right. Display only.
  - **January WR challenger (Dec 20, prospect_ideas_lab test 4):** college EPA per target (peak season × class-year
    factor), from the ESPN usage files the dataset build already reads, added to the WR model: RPS −0.0034, 12 of 13
    classes, both eras, walk-forward too. Explosive plays per target carries the same signal. Through the red-team
    checklist in January; test the class-year factors against a fitted age curve first.
    **Drift (Dec 20, wr_epa_preview.py):** college EPA per target has climbed since 2022 (class means 0.53–0.56 for
    2013–2021, 0.63 for 2022, 0.69–0.79 for 2023–2026), so the raw input lifts every recent WR (2024–26 class mean 14+
    odds 9–10% → 12–16%; Travis Hunter 42% → 72%). The within-season z-scored version keeps class averages flat (9–10%)
    and still beats today's model (RPS 0.0600 vs 0.0622; 0.0588 raw). January candidate: the z-scored version (or raw with
    a per-season adjustment); raw EPA is not shippable as is.
    Also before trusting big moves (owner question, Dec 20: KC Concepcion 33% → 14%, read off his 2023 freshman season
    at the 10th percentile, ×1.25): test which season EPA is read from (peak yard-share season vs latest vs last two
    pooled) and an adjustment for his QB / offense, both pre-registered with the challenger.
    **Ran Dec 20 (prospect_ideas_lab test 5, run_t5.py):** the peak season reads best; latest (+0.0015 worse than peak,
    range above 0), last two and all seasons are worse. QB-adjusted peak (his EPA per target minus his teammates') beat the
    base the most (−0.0031 [−0.0057, −0.0006], 10/13) but not the peak version (−0.0008, crosses 0). January: peak
    z-scored stays the candidate; QB-adjusted peak goes in as its challenger. Concepcion: 33% today, 14% peak, 19%
    QB-adjusted (his 2023 teammates averaged 0.37 EPA per target, so most of his low number was the offense).
    **Test 6 (Dec 20, run_t6.py; Gemini's sign-flip catch):** z × class-year factor punishes a below-average freshman
    hardest, and fixing it helps. Raw EPA × factor, then z-scored within season: −0.0034 vs base [−0.0055, −0.0012], 11/13,
    beating z × factor by −0.0012 [−0.0023, −0.0001]. Percentile × factor gave −0.0033, 12/13. Class means stay at
    10–11%. **January candidate is now raw × factor, then z.** Concepcion 22% (today 33%). QB-adjusted EPA can go
    negative too, so its weighted version needs the same fix before it's tested again.
    (Gemini check, Dec 20: Concepcion's 2023 margin over his teammates was +0.14 against a +0.22 average for WRs with
    30+ targets that season, sd 0.28, so z −0.28. Not a sign bug.)
  - **January TE projection check (Dec 20, Gemini):** does TE projected PPG do better with draft pick alone (MAE 2.57 vs
    2.59 with yard share)?
  - **Fable's third review (Dec 20): ideas by position.** Eight tests are pre-registered in jan_ideas_lab/PLAN.md for
    after the January refit:
    - QB sack rate and career starts;
    - RB + TE early declare, pooled;
    - WR breakout from game-level shares (inside F2);
    - recruiting rating, pooled;
    - RB shared backfield;
    - TE / QB pooled pick slope;
    - two conditional tests.
    The rules are outcome-free screens first, one form per idea, and a cap of 8 new looks per dataset per year. The
    same file lists the stopped lines. TE is at its ceiling for college inputs (effort goes to the Year 2–3 model) and
    RB nearly so. The recruiting test needs pyarrow, so it runs in GitHub Actions.
  - **Fable's second review (Dec 20): the January process and the live prospect models.** JANUARY_PROCESS.md (repo
    root) now decides January: the page's label (Years 1–3, one label function), the bar (beat the incumbent, a bias
    gate in every weekly lab, a removal rule, one register per dataset: scripts/backtests/REGISTER.md), the order
    (input fixes → label switch → challengers → one refit → tiers → readers), and the readers list.
    RED_TEAM_CHECKLIST.md is rewritten as runnable lines.
    - **Checked:** the RB cap (no row in today's files has 15+ above 12+, but an edited pick could, so it's added in
      the refit); the season-final month test copied into four scripts; and the label gates (best-two 7+ games in
      weeks 1–17 vs the hit's 8+ in all weeks).
    - **The active-odds label changed:** the weekly roster's ACT was wrong for 77 of 79 Out players it marked active.
      The label is now "played an offensive snap", which agrees with INA / RES every time.
  - **Fable's design review (Dec 20) of the WR EPA challenger and the active-odds lab:** both amended before any run.
    The WR spec is in prospect_ideas_lab/JANUARY_SPEC.md: all-FBS pool, target shrinkage, percentile, one decay
    number, class-year audit, frozen form and hashed odds, search-replay shuffle, shortened-label vetoes, class-year
    ablation; the QB-adjusted and TE EPA challengers are dropped. The active-odds amendments are at the end of its
    PLAN.md. **Separate owner decision:** the live WR / RB / TE hit label is "best season ever" (build.py), so older
    classes have had more seasons to hit. **Owner, Dec 20: yes, Years 1–3 for WR / RB / TE in the January refit**
    (staged; live unchanged during the freeze; labels, models, tier records and the Prospects legend change together).
  - **Game-day active odds for Questionable players (Dec 20, active_odds_lab; pre-registered, smoke-tested only):**
    Stage A is a status × practice model of whether an injured player is active (2019+ nflverse injury reports and
    weekly rosters, scored 2020–2026). Stage B is projection × P(active) for Questionable players vs today's yes/no tag.
    The lab frame has no rows for weeks a player sat, so Stage B carries his last projection into those weeks (its
    weakest assumption, checked with his next one). Run steps are in its README.
  - **January near-miss challengers (Dec 20, nearmiss_lab rounds 1–2; second looks, so each must also hold on 2026):**
    (a) WR weekly: target shares without garbage time (win probability 0.10–0.90) added, −0.0068 MAE [−0.0100, −0.0035],
    5 of 5 seasons; about 0.3× of that reaches the page through the WR blend. (b) ESPN projections in the weekly blend:
    WR fitted weight 0.25–0.3 (−0.021, 3/3) and TE a third each (−0.024, 4/4) pass; QB a fixed 0.25 shift is 4/4 but its
    range touches 0 (−0.020 [−0.043, +0.003]). All three still need the ESPN pregame-snapshot check (J24 Step 0).
    (c) TE weekly fit trained on TEs only: closed Dec 20 (te_own_fit_lab). Against the live split recipe it's worse on
    2018–2021 (+0.009, start/sit −1.5); R2-B's −0.0246 was the lab recipe without the split. TE rows × 3 helps ours
    (−0.009) but not the page. (d) Young TEs: new paid competition at TE
    lowers next-year 12+ odds (Years 1–4 −0.0066 [−0.0149, +0.0010], 12/17; the 10+ PPG version clears 0), too few
    breakouts (49) to pass yet. Closed: team-range leans (2025 drift), QB simulated ranks (gain shrinks with 2022 in),
    RB tiered fits, TE EPA angles, young-WR cap share (mostly draft slot, corr −0.59), QB quality for young players.
  - **Pre-draft snapshots (Dec 20, owner):** wr-model.yml's "Weekly pre-draft snapshot" step saves the upcoming class's
    pre-draft odds (all four positions, with board rank, tier and projected PPG) to
    data/archive/predraft-snapshots/<class>/<date>.json once a week while the files say "projected" (N155). Past classes'
    pre-draft odds were never kept; 2027 is the first class that will have both pre-draft and post-draft numbers.
  - **Hold card (Dec 19, owner):** the trade calculator's Hold read leads with the edge in 2 years (+24%, coloured like
    Market) and shows the change from today as a small coloured number beside it (−7.2%), so a shrinking edge no longer
    reads as a losing trade. Its subline now says how often similar trades ended ahead after 2 years (same 2-year edge
    band and Hit read; N154, hold_read/hold_hit_cells.py: e.g. edge +15 or more with Hit plus 78%, Hit minus 67%), in place
    of the fixed "right about 6 in 10".
    Dec 20 (Fable's fourth review): the 18 cells became one smooth fit, the logistic of ahead-at-24-months on the 2-year
    edge and Hit read (N154, hold_read/hold_hit_fit.py). It runs on the leave-season-out age curve (hc24): the cells used the
    shipped in-sample curve and jumped at band edges, so +16% read 78% where the fit says 67%. Shown rounded to the nearest
    5: about 30% at −25, 50% even, 70% at +25, Hit moving it about ±5. The subline says "in simulated player trades like
    this"; the glossary says 2020–2024 values, seasons up to 8 points apart, and no picks in the simulation.
  - **Ask AI button (Dec 21, owner):** a "🤖 Ask AI" button beside Copy summary on the calculator copies a ready-made
    prompt for the trade on the card, to paste into the AI app the user likes. The site calls no AI (no key, no cost).
    buildAiPrompt writes only what the page already has:
    - the league settings (teams, superflex, PPR, TE premium, starting lineup);
    - each asset's KTC and FantasyCalc values, injury-report status, and Years 1–3 odds (or a pick's hit rate);
    - both teams' records, team types, top players by position and picks;
    - the card's reads (Market by source, Hold with its "ahead" odds, Hit, This season) and the verdict.

    It tells the AI to search for dated news on every player first and to treat the site's numbers as given. It's
    written from the user's side when a team is marked as theirs, otherwise for both sides.
    Test: tests/site/check_ask_ai.mjs. Reworked the same day after a review:
    - **Built on click** from a snapshot the card stores with a key of the trade; a stale key redraws first.
    - **Copying:** a build error says so; a blocked clipboard opens a sheet with the text.
    - **Reads:** passed as the card's own formatted strings.
    - **Team names left out:** MY TEAM / THEIR TEAM labels, one-pass and longest-first, since "Team 1" once rewrote
      "Team 10".
    - **The card's caveats:** the rules-based verdict, the Hold odds as a rough guide with a pick in the deal, and
      last season's frozen odds.
    - **Dates and wording:** the scale note, "status in my data", dates for values and injury statuses, a no-search
      fallback, each player's own hit mark.
    The test has 34 checks and fails with the stale guard off.
  - **Fable review 7, the League tab (Dec 20):** (1) Bug: with no Win Now values (FantasyCalc redraft values didn't load)
    each team's playoff mean was its raw points per game, with no pull toward the league mean (Fable's simulation: said 97%,
    89% happened; said 3%, 11%). It now uses the league mean with the same G / (G + 8) weight (P6). (2) po_core.mjs: it
    hadn't run since 982eaa0 (Dec 14) because it didn't read playoffFieldSize; fixed. Its note now says all-0 Win Now is
    the league-mean shrink. po_core_step0.mjs checks that all 0 equals all equal and differs from raw points per game
    (it fails on the old page). (3) The trend says it uses today's values, not what the card said, and that moves under
    about 6 points between weeks are simulation noise (500 runs a week). (4) A league with divisions but no LEAGUE_RULES
    entry says division winners' spots aren't modelled. (5) The card's test line says it was an earlier version (no Win
    Now term, no division rules) and that Title was no better than records alone (10 champions). Trade checks and idea
    cards no longer show a Title change. (6) Trade odds changes show whole points, or "under 1". Not changed: Fable's must-fix 7
    (mute C: tags or say "eliminated" for a team out of the playoffs). Owner, Dec 20: teams out of the playoffs keep
    their Contender tag.
  - **Fable review 6, the advice signals (Dec 20):** wording fixes, live during the freeze. (1) Every strategy-tag record
    (stratTrack) says its seasons are the ones its rules were chosen on, except the young BUY (live), whose rule was fixed
    first. It shows the rate counting each player once with the player count (STRAT_ONCE, from strategy_tags/cuts_out.txt
    and gapvar_out.txt: cbuy_gap 239 players, not 781), "50% = no edge", and the sources it was graded on (DynastyProcess
    mapped onto KTC's scale and FantasyPros ranks; the live tags use KTC / FantasyCalc). (2) csell_ir shows no percentage.
    cbuy_top12 is "too few to grade (7 players)". rbuy_ir (57% of 21 once each) and rsell_gap (57% of 103) say "not shown to
    beat a coin flip". (3) The column's top-24 / top-12 odds say "if he plays two or more of them" (bt_odds rows need 2+
    games). (4) Streamers' backtest note adds 2026 Weeks 1–13 at 29% of 888 (streamers/bt_stream_out.txt) and one week's
    range (23 of 73: 23–42%, 90% exact). Not changed: Fable's "the young BUY's edge came in 2021–22", which has no
    by-season split on record (a before-January re-grade). Test: tests/site/check_strat_track.mjs.
  - **Fable review 5, the weekly projections (Dec 20):** three live fixes. (1) The scorecard graded Sleeper's QBs on its
    stored pts_ppr (interception −1) against actuals at −2; the page fixed this Dec 11 (R30-02). Snapshots now carry
    Sleeper's projected pass_int and the scorecard grades pts_ppr − pass_int; Weeks 13–16 stay on −1 (`qb_int_rule`
    says how many QB rows). (2) projOf zeroes Doubtful, as the builder (RULED_OUT) and INJ_OUT_WK do; it showed Sleeper's
    number alone. (3) Each snapshot stamps its model (FIRST_TRAIN, commit), so Weeks 13–15 and 16–18 can be read as two
    records (N1). Tests: tests/proj/test_scorecard_qb_int.py. Before-January items and ideas: JANUARY_PROCESS §7.
  - **Range column (Dec 19, owner):** Projections shows each player's floor (P20) to
    ceiling (P80) as a bar between Player and Proj from 768 px, a tick at the median and a diamond at Proj, one scale for
    the rows shown (gridlines every 5, N152). Leagues that don't score exactly full PPR no longer hide ranges: the full-PPR
    range × league Proj / full-PPR Proj (N153; checked in scripts/backtests/range_scoring_lab: half PPR and PPR + 6-pt pass
    TD + yardage bonuses + TE premium hold 20% / 20% within 3 points; standard scoring runs a little low). The drawer says
    when a range was scaled. K and D/ST still hide in other kicker / DEF scoring (not tested). Checks:
    tests/site/check_proj_ranges.mjs section 9 and the updated section 3.
  - J19. **R42 done Dec 19: Step 0 reproduced to the digit, then no cut change passes; every shipped tag cut stays**
    (lab61/PLAN.md "R42 result", lab61/r42_out/). Was: Lab 61 (plan filed Dec 13, scripts/backtests/lab61/PLAN.md): the calculator's ungraded rules. R42 tag cut
    points (rebuild the 2020–25 tag backtest's inputs from the local DynastyProcess clone; Step 0 reproduces
    cuts_out.txt), R44 team types (an Actions runner on the owner's 2023–25 seasons), R43 trade card weights (forward
    logging from now; first grade June 2027). R44 done Dec 13: all four team-type lines kept
    (scripts/backtests/lab61/README.md). Lab 62 (P15) the same day: Part A (the start) is the owner's call; Part B
    (the pull) was no test, too few leagues with enough trades → NUMBERS.md R48. R43's weekly trade-card log was built
    the same day (scripts/log/card_log.mjs, every week of the year from the next Tuesday run); first grade June 2027.
  - J20. Tier hit rates "hit by Year N" (filed Dec 14; the owner: early hitters belong in the career hit rates; Gemini's
    review of the plan). Today every tier rate (Profile Buckets, Prospects, the card) counts only classes with 3+
    finished seasons, so the 2024-25 classes' 13 early hitters (163 drafted, tiered players) are left out, and counting
    only their hits would push every rate up. Rule to test: right-censored cohorts by horizon. "Hit by Year 1" uses every
    class with 1+ finished season (2025 on today), "by Year 2" every class with 2+, "by Year 3" every class with 3+
    (through 2023); never pool classes with different season counts in one rate. Needs per-year hit flags in
    data/predraft-*.json (today only career sc6 counts): the builders export a season-by-season 8+ game PPG list from
    nflverse. Plan filed with the real clock before the run (CLAUDE.md rules 2 and 5: every class the data supports,
    window and counts printed). Until then the pages show "N of M in '24-'25 already hit" beside each rate, not in it.
  - J21. QB: where to place our bets (filed Dec 14; owner: "Finding out how to differentiate where to place our bets at
    QB should be one of the biggest things we focus on." A top January item, with P-04 and R30).
    - Finding (scripts/backtests/qb_tiers/qb_tiers.py and its _out.txt; 150 QBs, classes 2011-2023, held-out odds,
      file at 80a5551): Blue Chip and Cornerstone hit 20+ in Years 1-3 at the same rate (7 of 10, 12 of 17) and differ
      only on the 16+ floor (10 of 10, 13 of 17). Moving the line doesn't separate them; the model barely ranks its own
      top group (AUC 0.612 for 20+ inside the 27 QBs at 40%+, against 0.868 over all 150).
    - What separates them so far (same file, not yet a test): not the pick (median #2 for the 19 hits, #3 for the 8
      misses), but rushing share (median 24.6% against 15.4%). The model has rushing share already; among top picks its
      effect may be larger than the one pooled slope gives (a pick x rushing term, or a pick effect that flattens near
      the top). Cornerstone's hits are the rushers drafted 7-32 (Mahomes, Allen, Jackson, Watson, Fields) and the pocket
      #1s (Goff, Luck); Blue Chip's misses are Bryce Young, Anthony Richardson and Jameis Winston.
    - Plan, written and filed before any run (CLAUDE.md rules 2, 5 and 6; Gemini reviews it first). Targets: the Years
      1-3 20+ event and the 16+ floor. Every class the data supports (2011-2023 today: 13 classes, 150 QBs; 2024 joins
      when its Year 3 finishes). Each class held out. Score: held-out log loss gained over today's odds, and the
      top-group AUC (0.612 today), each with 90% ranges from class resamples, and each candidate against a
      shuffled-input noise floor. Candidates named before the run: (a) pick x rushing share; (b) the best-season
      rushing version (untested, the Dec 12 denominator note); (c) passing efficiency (yards per attempt, TD and INT
      rates) from the same ESPN college box scores qb_model.py already reads; (d) age at draft and early declare;
      (e) college experience (6+ game seasons). All free and built in Actions.
    - Then the tiers (R30): write down what Blue Chip should mean at QB (a higher 20+ rate, or the floor it shows
      today), and set the lines from that, the R16 way. R50 (the QB type cuts) uses the same rushing share, so it runs
      in the same window.
    - Dec 14, the same day: Gemini ran (a) and the other inputs already in data/predraft-qb.json, leave one class out
      (reproduced here, scripts/backtests/qb_lab/verify_gemini.py): rushing x pick in three forms, pick-curve
      reshapes, QB class rank, a capped share and C 0.1 / 1 / 3 all fail; the top-27 rushing gap above comes from
      picking that group by the model's own odds (a later pick only clears 40% with a high rushing share).
    - Lab (scripts/backtests/qb_lab/: plan committed in 13981e1 before any run, then qb_lab.py and README.md): (b)-(e)
      plus size, 15 candidates on the 150 QBs: none passes (90% class range of the 20+ log-loss change below 0, Round 1
      AUC up, beats 95% of 200 within-class shuffles). Best-season and career rushing are worse than the final season;
      experience, sack rate and passing efficiency are inside the noise; age at draft, early declare and weight are worse.
      Closest, final-season TD rate (Round 1 AUC 0.792 -> 0.806, beats 94.5% of shuffles; range -0.028 to +0.015, 16+
      worse) is the near miss chance gives among 15; the 2024 class, once its Year 3 finishes, is its only fair check.
    - So the January QB work is the tiers (R30): its starting point is TE's 50 / 25 / 10 cuts on the QB odds (Gemini's
      proposal, reproduced: 24 / 14 / 32 / 80 QBs, 71% / 43% / 9% / 5% with a 20+ season in Years 1-3, the top tier
      ahead of the second in 96% of resamples against 48% today). The owner decides (he did, Dec 14: shipped, below).
    - R30 lab (Dec 14, owner: "investigate that"; scripts/backtests/qb_tiers/: plan committed in 54bd55d before the run,
      README for the result): four tiers against five on class resamples, the plan's rule not met in full. Four tiers
      separate the top (Blue Chip over Cornerstone in 92% of class resamples, five tiers 52%) and keep more of the odds'
      skill (78% against 69%, inside the noise), but their bottom pair separates in 76% and Cornerstone holds 14 QBs.
      They'd move Mestemaker and Sellers to Cornerstone and open the young-player BUY check to QBs at 25%+ (it follows
      the tier names): a separate choice. WR and RB's five tiers separate every pair; TE's four fail their middle pair.
    - Where I'd look hardest: 27 QBs at the top, so the cut variants and the rushing split above are hypotheses graded
      on the players that suggested them; missing rushing shares are filled with the fold median (Wentz and Lance, both
      in Cornerstone); the 2023 class's Year 3 only just finished.
    - **Shipped Dec 14 (owner's call, overriding the playoffs pause; from Gemini's checklist, each point checked on the
      code):** qb_model.py `QB_TIERS` = TE's 50 / 25 / 10; data/predraft-qb.json rebuilt (only the tiers changed, plus
      one college stat refresh, JJ Kohl's rushing share); data/rookie-y2.json's QB `ptier` rewritten with y2_model.py's
      own join (37 QBs; ptier is display only, the odds read `pd`; the next rebuild writes the same); the post-draft
      fixture rebuilt with make_postdraft.py (the boards had moved, so its made-up picks moved too). The strategy tags'
      young BUY: QBs Blue Chip only (`stratPreOk`, 50%+; 40%+ before), so the 2026 class's Cornerstone QBs (Ty Simpson)
      and the 2027 class's (Mestemaker, Sellers) stay out. The Draft Board's QB runout counts Cornerstone or better
      (25%+), as TEs did. Text: How it works (legend, glossary, Prospect Models, Strategy call), Prospects, Profile
      Buckets' QB blurb, the Draft Board note. New checks: check_data "tiers vs odds" (the QB and TE tiers, each row's
      tier from its odds, rookie-y2's pd / ptier = the pre-draft files, planted errors caught), check_chart's young BUY
      pre-draft check. On the file (settled, 2011-2023): 23 / 15 / 32 / 80 QBs, 17 / 6 / 3 / 4 hit 20+ in Years 1-3.
    - Gemini's confirmation pass (Dec 14, on 39fcaac and be3c345): nothing wrong in the change. Fixed after it: QB4-C1, the
      Draft Board's runout chip names the tier it counts (TE / QB Cornerstone-or-better), with a check_draft_board check
      that fails on the old text; QB4-C2, check_chart's gate test now injects a young Cornerstone QB priced on his future
      (Ty Simpson, redraft value cut to 1): no BUY with the QB rule, a BUY without it, and it fails with the old hand-written
      check put back. Ask A: qb_model.py logs each live college file's fetch time and size (JJ Kohl's rushing share came
      out 13.8 on GitHub and 13.5 here on the same day; not reproduced from here, and he has no odds). Ask B, the at-a-cut
      rule (Jake Locker 49.96 stored 50.0, in Cornerstone, shown "50%"; six rows in all): Gemini agrees with option 1, round
      to one decimal and then tier in every builder; January, with R30. be3c345 also moved 8 QBs with no games this season
      from `s2_thru` 14 to 13: the first Year 2-3 build since 7faea25's `league_weeks` fix (3447cfa, 14:40Z, ran before it).
  - J22. Profile Buckets Compare ranking (Gemini's confirmation pass, Dec 14; owner's call; labels only until then):
    D1, rank a TE at his 12+ hit odds (`now`), on one 12+ bar with WRs and RBs as the old comment meant (b09f236 labels
    his 10+ odds today); D2, rank Years 1-3 on the live hit odds (`y.now`, as youngOdds and the Rookies tab) instead of
    the rookie-end starter odds, which also gives the 2024 QBs (unranked since PB-C3) a number again. With P-04.
  - J23. A pre-built Tailwind stylesheet in place of the CDN script (filed Dec 19; owner: "lets add it to the january
    list"). Pages that load `cdn.tailwindcss.com` today: index.html, bucket-explorer.html, draft-board.html, prospects.html,
    keeper.html and the three rookie trackers (8 pages). The CDN script builds styles in the browser after the page loads, so there's a flash of
    unstyled content, and the browser tests stub it with a local file (`TW_CSS`).
    - Plan: the Tailwind v3 CLI (the pages use v3 classes and `darkMode: 'class'`), one built file scanned from every
      page, and a CI check that fails when a page adds a class the built file lacks.
    - Pass: pixel diffs plus an exact-zero DOM-text diff at 1280 and 390 on every page (rule 4, zero-behavior refactor),
      and the browser tests run against the real built file instead of the stub.
    - The same idea came up for the redraft site the same day; its own chat handles that repo.
  - J24. A third weekly projection source, ESPN (leads lab, Dec 19; scripts/backtests/leads_lab/README.md). ESPN's public
    API still serves past weekly projections (checked 2018, 2019, 2024; 2017 errors), so a backtest is possible now.
    - Plan: fetch 2018–2025 in GitHub Actions on a lab branch. Then score ours + Sleeper + ESPN against ours + Sleeper
      on 2022–2025 (Sleeper's archive), and ours + ESPN on 2018–2025. Plan and pass rule filed first.
    - Check first whether the archived numbers are pregame projections, not later rewrites.
  - J25. DynastyProcess as a third value source (leads lab, Dec 19).
    - Finding: it disagrees with KTC and FantasyCalc in a consistent way (+10% on WRs 28+, −7% on players 23.5 or
      under), but there's no past KTC / FC history to test who's right.
    - Next: log its values weekly beside KTC and FC from January, and grade them in a year (like R43's card log).
  - Tested Dec 19, not pursued (leads lab): QB Next Gen Stats inputs in the weekly QB projection (+0.011, worse);
    rookie-season xFP in the Year 2–3 model (no position clears 0; worse in place of points at RB); an expected-pick
    fill for unranked board players (rank agreement 0.09–0.19 among picks 151+).
    And the QB-change lab (Dec 19, scripts/backtests/qb_change_lab/): his QB's quality, or next year's QB change, in the
    WR / TE next-year odds, 2000–2024: nothing passes (WR's own-QB quality comes closest, −0.002, range crosses 0; TE's
    QB change hurts, +0.011).
    Second round the same night (leads_lab README): an athletic composite like the public score (adds nothing to the
    pick at any position), a bias shift on Sleeper's feed (worse at every position). Weak lead only: WR shares with
    garbage time removed (−0.0035, 4 of 5, at the edge of the bar): one blend-centred check in January.
    Third round, Dec 23 (leads_lab README; reported by another chat, not re-run here): receiver separation for next-season PPG adds nothing (WR +0.005, TE +0.011 average miss; adjusted for depth and cushion
    the same). Weak lead only: TE yards after the catch over expected (−0.093 [−0.232, +0.048], 5 of 9 seasons). ESPN's Open Score is untested: it needs a hand copy.
    Fourth round, Dec 24 (the same README; reported by another chat, not re-run here): three prospect ideas, none in the model. QB pressure-to-sack rate 5.7% less error on 88 QBs, could be luck, worse in Round 1; injury-shortened seasons 0.3% less; school track record (WR, RB) 0.7% more.
    Don't run them again. The one more look on the 2024 class would use one of 2027's eight; Fable decides whether it or its relative, QB sack rate, gets the slot (REGISTER.md).
  - J26. Rookie odds and the middle guess that contradict (filed Dec 22, the card audit; owner: "If two models disagree, tell me and put it on the
    January list"). The hit odds and the projected best Year 2–3 season are separate fits, so a man can have 61% for 15+ beside a middle guess of
    12.6 (Jeremiyah Love); also Fernando Mendoza (78.8% at 16+, guess 15.7), Denzel Boston (54.2% at 12+, 11.5) and Germie Bernard (53.3% at 12+,
    11.3). The card says they disagree; the Rookies tab shows both with no word. On record (data/rookie-y2.json, Dec 22; settled
    classes 2011–2023, 6+ rookie games, held-out odds, target best Year 2–3 season at the hit mark): 25 of 588 had odds over 50% and a guess under
    the mark; 13 of them hit (52%; the odds said 57.7% on average). One had it the other way round. Too few to say which to trust. Test: the guess
    read off one set of odds (the mark where they fall through 50%, as the Rookies 2.0 Beta does, N191) against the ridge fit, median miss and
    log loss, each class held out.
  - J27. The 2024 class after its Year 3 (filed Dec 22, the card audit). **Built early, Dec 23 (branch `card-dec23`, its
    own commit; live Dec 23 on the owner's push). Gemini's pass, Dec 23: no other reader shows a finished class's rookie-year odds as live; ship it now.** The owner had said right after Week 18 (Dec 22: "I'm fine with right after week 18"), a
    window of one day; a review he passed on (Dec 23) asked for it before Jan 12. It does nothing until the file marks the
    class finished: on Dec 23's files 0 of 479 valued players and 0 of 12 teams differ; on made-up January files only the
    2024 class does (49 men; two calls, Harrison Jr. and Xavier Worthy, rebuild BUY to SELL; expected young hits down by 0
    to 0.8 a team; no team type changes). Profile Buckets' own edit is in (`y2Over`: the search, his card and Compare show
    what he did). Checks: check_card part `settled` (5, 2 fail before), check_buckets 17 (5, 4 fail before), and its check 10
    holds on both sides of that Tuesday; the January file they use is made by moments.mjs `finishY2`. **Left to do: look at
    the live page after the Jan 12 refresh.** As first filed: when: Monday, Jan 11 2027, after Week 18's last game (Jan 10) and before Tuesday's stats refresh
    (Jan 12, 8:47 am Central). That run marks the class finished in data/rookie-y2.json (`last_done` 2026) and drops its
    live odds. Left alone, `youngOdds` goes back that morning to the odds from the end of each man's rookie year (Marvin
    Harrison Jr.: 0.1% live today, 79% then), and everything that reads it follows: the young-core counts, the strategy
    tags' rebuild gate, the trade card's Hit and Hold, Trade Finder, the price tag. The card, the Value chart's badge and
    "PPG ahead of odds" already read what he did.
    What to do: three edits in index.html, tried on a scratch copy. (Not the one line first filed here, `lifeStage`
    returning 'vet' for a settled row: a man whose first hit came in Year 3, Bucky Irving, would have dropped out of the
    young core, and his chart badge would have read 0× 15+ until March.)
    - the Year 2–3 loader, after `Y2IDX.season = d.season;`: `Y2IDX.done = Number(d.last_done) || 0;`
    - `lifeStage`, before the line that returns stage 'y2': `if (yr + 2 <= Y2IDX.done) return { stage: 'vet', m, y: y && y.yr === yr ? y : null,
      early: !!(y && y.yr === yr && y2ResHit(y)), res: true };`
    - `bucketBadge`, before its 'vet' line: `if (L.res && L.y) return y2Badge(p, L.y);`
    On today's files the edits change nothing: 0 of 482 players, 0 of 12 teams. On made-up January files (Week 18 final,
    the class finished), against leaving it alone: two calls change, Harrison Jr. and Xavier Worthy, rebuild BUY to SELL;
    the 49 without a hit carry no odds; Irving counts 100%, like the 8 who had already hit (they keep it until the next
    season's file, as now); expected young hits fall by 0 to 0.8 a team and no team type changes. check_card 107 of 107;
    check_chart, check_league, check_ask_ai, check_scout_audit pass.
    For that brief (rule 8): Gemini's card pass (Dec 22) says January too, but gives the reason backwards ("deferring past
    Jan 12 avoids shifting active tags/counts"). The shift comes from the file on Jan 12, not from this change: on the
    January files, leaving it alone puts Harrison Jr. and Xavier Worthy on a rebuild BUY and lifts expected young hits by
    up to 0.8 a team. It has to be live before that refresh, not after it.
  - J28. After the card audit (filed Dec 22, from testing Gemini's review). (a) **Before Feb 16 2027:** Scout goes quiet
    when the card does. The card drops the Weekly Report's riser, hot and cold calls six weeks after an edition
    (`rptCurrent`, N193). The season's last edition is Week 18's, out Jan 5 (build_report.py writes none once the season
    is final), so the cards go quiet on Feb 16. Scout reads the edition whatever its age: on a February, a May and a Week
    1 clock it still said "Buy · role risers: 9 targets", until the next season's first edition in late September. Use
    `rptCurrent` in `renderBuySell` and the strip's counts, with a line saying when the calls come back. (b) Wording: in
    `pmnWhyBoth`, `si.last` (no percent on the card) reads "SELL badge: by his age", without the year.
  - J29. Old injury tags: grade the return-date rule (filed Dec 22, from Gemini's pass on it: "can't tell" until real return dates are in).
    JANUARY_PROCESS.md (`swarm/dec-updates`) already tests three ways to show a player with last week's tag on a Tuesday: 0, the Thursday
    rule, and Sleeper's number × the share who play (the Cheat Sheet's half, N196, is one of those). Add the live rule (N197) as the fourth. Each projlog run holds what it needs from the
    first build after the push: `back` = {Sleeper ID: [tag, return date, game date]} for every tagged player it still projects. Print how many
    whom Sleeper had back for the game played, Out and IR apart, by day of the week, beside what each way would have shown.
  - J30. Training games lost to old team codes (filed Dec 23, from the second build of Dec 22). The schedule file calls the Rams, Chargers and Raiders
    STL, SD and OAK until they moved; the stats files call them LA, LAC and LV in every season. Two builders join one to the other by team, so those
    players drop out of training. `build_proj.py` (our own projection, and the history its ranges are fit on) loses 2,184 of 70,007 games: Rams
    2013–15, Chargers 2013–16, Raiders 2013–19. `ros_model.py` (the Cheat Sheet's rest of season) loses 448 of 30,548 rows, a player at a cutoff:
    Chargers 2016, Raiders 2016–19. The builders that rename them already (`TEAM`): build_stats.py, build_lines.py, kdst_log.py, y2_model.py. Size,
    codes matched against not: our number 0.06 PPG on average and 0.52 at most, the shown projection 0.02 and 0.30 (399 players, Dec 22, the second
    build's copy of the model, not the live builder); the Cheat Sheet's points a game 0.02 and 0.15, its chance to play 1.95 points and 7.8 (611
    players, Dec 23, the live code), hardly more than it moves by itself (J31). Do: the same rename where both files read games.csv, and a check that
    no team-season in the stats is missing from the schedule. Test: the usual walk-forward error on every season each trains on, before and after.
    It's a bug fix, so the question is only whether anything gets worse. Evidence: scripts/backtests/second_build, out/impact_teamcodes.txt and
    out/impact_ros.txt.
  - J31. **Fixed Dec 28 2026 (owner: "fix these"; branch `dec28-fixes`; test: scripts/backtests/ros_steady on the notes branch, rules filed first).** The chance is now the average of 20 boosted fits a position, each on about half the
    player-seasons (`Halves` in ros_model.py; the half goes by an MD5 of player and season). On 2019–2025, 8,064 player-cutoffs, no tags: average miss 4.053 PPR points a team game against 4.056 for one fit (−0.004 [−0.018, +0.011], lower in 3 of 7
    seasons; of the last four, three lean the other way, by 0.011 to 0.018), the chance's squared error 0.0714 against 0.0715: level, as asked. It holds still: one past player-season left out moves it 0.27 points on average and 1.1 at most (was 1.39 and 6.3); every row changed by a billionth, 0.31 and 1.5 (was 1.28 and 6.1).
    The first build after it ships moves the chances 2.1 points on average, 11.8 at most (5 or more for 44 of 611 players), once. The Tuesday build takes about 45 seconds longer. The weights in ros_coef.json are still the single fit's.
    **The redraft site has its own copy;** until it changes too, port_check.py's 605 of 605 no longer holds. As filed: The Cheat Sheet's chance to play moves by itself (filed Dec 23). data/ros.json changed from Tuesday night to Wednesday morning, Dec 23, both
    through Week 15, with no stat a game moving more than 0.001. The chance to play moved 1.1 points on average and 7.4 at most: 2 or more for 138 of
    598 players, 5 or more for 19 (Jaxon Smith-Njigba 89% to 86%, Jameson Williams 78% to 82%). By points times chance, 32 WRs in the top 48 and 8 TEs
    in the top 18 changed places, by 5 at most; no QB or RB did, so the two builds' old seasons probably differ by a WR or TE row (GitHub's copy of
    them is cached). The model behind it (`_avail` in ros_model.py, one boosted fit a position) takes another path when its training data changes at
    all: one past player-season left out moves it 0.4 to 0.7 points on average and up to 9.3, one input changed by a billionth 1.5 and 7.3. The same
    data gives the same numbers, so this isn't the random tenth that was switched off on Dec 22. Points a game don't move. Until then, read one
    player's chance as give or take a few points. Our own projection and its ranges have a version of it too (the second build's README, "The random
    tenth": ten refits, 0.28 PPG from lowest to highest on average, 1.5 at most). Test: the average of several fits on random draws of the training
    rows against today's single fit, on the seasons and folds of scripts/backtests/ros_tags/PLAN.md: error no worse, and how far a number still moves
    when one player is left out. Evidence: scripts/backtests/second_build/impact_ros.py, out/impact_ros.txt.
  - J32. Two men with one name (filed Dec 23, from Gemini's pass on the rest of the card audit). (a) `movePids` follows a man whose Sleeper ID is gone from the new list to a namesake at his
    position, even one with another ID, and takes the first of two men who share a name and position. **Done Dec 23** (branch `after-audit`; Gemini confirmed it). (b) `modelRow` goes by name, so a
    valued player with no model row of his own would wear a past player's: his badge, his card, the young-core count. Nobody does today: no two valued players share a name and position, and
    the 411 with a row were 20.9 to 27 in their draft years (the 27 is right: Devaughn Vele). 68 have none. Look before the 2027 class comes in (April). (c) Prospects 2.0 Beta, All: a row's id
    is class and pick, no two alike in 1,277 rows; with the position in it, none ever could be.
  - J33 to J39. Seven more, drafted Dec 23 (owner: "yes. write the plans for january."): scripts/backtests/jan_more/PLANS.md. J33 real rookie draft
    order for the pick odds, 2021–2023 only (a correction, not a test); J34 lines as they stood on each build day (part A before J7 is read; J7 must pass on both); J35 Questionable teammates (parked: too small to see); J36 FantasyCalc's own
    adjustment for uneven trades (when 300 new trades are in, about April); J37 wind gusts (logged from now, tested after 2027); J38 a percent for "will he last to my next pick" (2027
    drafts, two windows; **a task before the draft:** the script that rebuilds the board's daily order and a daily count of picks made, on `main` from draft night); J39 neutral-site games. J34 B and J37 have no slot in 2027's weekly budget. Gemini and Fable reviewed them Dec 23, J33's rewrite included.
    **J33, J34 part A and J39 (with J30) have their scoring code (Dec 23, branch `jan-code-dec23`):** scripts/backtests/j33_rookie_order, j34_line_days, j39_neutral, each with its PLAN.md; commands in JANUARY_RUNBOOK.md, steps 17 to 19;
    25 tests in tests/proj/test_jan_labs.py. Nothing has been scored, and the scripts refuse to before the season is final. The other plans still need theirs (rule 10). Gemini read the code that evening and found nothing wrong.
    J7's own backtest, on closing and on Tuesday's lines, was filed the same evening (scripts/backtests/j7_lines_step; 14 tests, tests/proj/test_j7_lab.py); Gemini read it that evening too and found nothing wrong.
  - J40. Sleeper's "NA" tag (not active; filed Dec 23, from Gemini's read of the tag lists). 14 of the 15 players who carry it in the Week 16 projections have no team. The other is Rashod Bateman ("Personal"):
    Sleeper projects nothing for him, our model 6.2, and Proj shows 1.9 with NA beside him. Whether NA should mean 0, as Out does, can't be told yet: he is the only one in the projection logs of Weeks 13–16. Do: count
    who played among players tagged NA with a team, from the logs by then, and put it in `INJ_OUT_WK` and the builder's `RULED_OUT` (which has no NFI either) if hardly any did.
  - J41. A second source of rookie-only drafts (filed Dec 23, from Fable's read of J33). MyFantasyLeague has an export of rookie-only draft positions. If it covers the older classes it could replace the stand-in (RB 18) for 2015–2020 in the pick odds.
    First check, nothing else before it: does it reach 2015, and can superflex and TE premium be told apart? Neither is known. Read its terms too.
  - J42. Two-way players in the projections (filed Dec 23, with the stats fix). (a) scripts/proj/build_proj.py and ros_model.py drop them the same way (`position.isin(POS)`), so Travis Hunter has no number
    of ours and no rest of season on the Cheat Sheet. Both fit on those rows, build_proj on every run, so letting them in moves everyone a little: January, with the refits. The page drops Sleeper's
    number for him too: its feed lists him at DB, and `projOf` reads the feed's position before our names file's (WR), so he shows no projection and counts 0 in lineups (Sleeper had him at 3.6 for
    Week 16). Whoever changes that line checks who else comes in with him: the names file has fullbacks as RBs. (b) Finished seasons keep their files: his rookie season (7 games, 63.8 points) isn't
    in data/stats/2025.json, and Connor Heyward's games there are zeros. The next rebuild of past seasons puts both right (it changes other players' files too, so it isn't done for these two).
  - J43. The Cheat Sheet's HURT mark on a man who hasn't played (filed Dec 23, from Gemini's audit of the sheet). With a tag left over from last week he reads DNP if he has stats this season and none from that game, and HURT
    otherwise. A player with no stats at all this season reads HURT, and he missed it. A label only, on numbers this small: on Tuesday, Dec 22, 4 of the 66 tagged players who could be on the sheet, projected 0.1 to 0.8 points.
    `missed` in `csData` can't tell him from a player whose stats row has no Sleeper ID (8 of the 619 in data/stats/2026.json). Do: read DNP unless his name is among those. With the next change to the sheet.
  - J44. Model ideas from the two Dec 23 audits (filed Dec 23; each needs its own plan before a run). (a) "Expect next" from the current Role Forecast: average miss down 0.17 over the next 2-3 games and 0.21 over four weeks, better in
    8 of 8 seasons, 2018-2025. (b) The top-24 / top-12 odds on the same forecast: squared error 0.149 to 0.146, 6 of 6 seasons. (c) Role Forecast with Sleeper's coming-week number: 2.72 to 2.64, but rescaling alone gets 2.68; log
    Tuesday's number first. (d) A season-end Year 2-3 fit on rookie PPG: unproven (log loss -0.011, its 95% range touches zero). Hit flags on one rule are in the label plan already; Compare on live odds is J22.
  - J45. Weather in Proj (filed Dec 23; scripts/backtests/weather_proj). (a) Refit the shares (N205) with all of 2026 and the live log's percents in, on the shown number itself. (b) Heat by itself: above 85 °F the change went the
    wrong way on 2022-2026 forecasts (squared error +0.42 on its rows, 49 games; Proj was already 0.3 to 0.4 low there). It can't matter before September; taking it out on Dec 23 would have been picking after looking. (c) Showers:
    the live service counts them, the lab's forecast file doesn't; compare how often each calls a game wet. (d) The WR-only rain logger (`weather-shadow.yml`, N133) has done its job: stop it, or point it at wx.py. (e) When the service answers but one
    stadium's hours are empty, that game gets no weather, though the last run's would do (as it does when the whole service is down). Never seen; the tab says it had no forecast. (f) A high chance with no amount: four days before
    Week 16's Sunday a game read "Big effect" on a 51% chance with no rain in any hour's amount and a partly cloudy sky. That far out the chance and the amount come from different models. On the 2024-2026 forecast archive
    (504 games with a chance on file) a 50%+ chance with no amount turned into 1 mm or more in 9 games of 17, and 1 mm or more with a chance under 30% in 1 of 5. Since Dec 24 a level more than 36 hours out says "Early look".
    January: count levels by how many days out, and see whether a chance with no amount should count as "a little rain".
  - J46. Two-part starter odds (filed Dec 24; scripts/backtests/outlook_lab, branch swarm/dec-updates): his chance of playing 8+ games × his chance of being a starter if he does. (a) One more candidate form in the next-year tests (J2, J4,
    J11), under each one's own filed bar; register it first. Why: one formula on points per game runs past what availability allows. Two years out it said 94% where 76% did it, and only 86% played. The WR formula's 90%+ cap
    (J2) is there for the same reason. (b) The 2-year odds met every 2-year condition on base 2004-2023 (log loss -0.0104 [-0.0171, -0.0041] against points per game and age, slope 1.01, top tenth 76% said, 74% did), but the look
    failed on its 3-year half, and its plan spends nothing more this year. Whether the 2-year odds alone get one scoring on the 2026 season (base 2024, unseen), and then a line on the player card, is the owner's call with a reviewer's.
  - J47. From KTC's own past prices (filed Dec 24; hold_read/README.md H1-H5, same branch). (a) How it works' Hold line can add that Hold also held on KTC's prices, 2020-2026: 60% after a year, 62% after two. (b) The value curve's refit
    should look at where KTC differs: RB 27+ kept 0.77 against the curve's 0.63, QB 30+ 0.82 / 0.69, QB 21-25 0.91 / 1.00 (30-71 players each). (c) The 2027 look "a replication on a second market" is done, so its slot is free.
    (e) A likely range for a player's price a year out (H6, H8): **all four checks met.** On KTC's Septembers it held 50% and 80% exactly, 48-53% every start year; from December, on the experts' slow prices, 62% (60 allowed), so it stayed a no
    until a weekly archive of KTC's own list turned up the same night: from December to December, with ranges learned only on what was over by then, 56% / 86% of 400 players (H8, filed before its run). For the owner after Week 18: "in a year, half
    of players like him are worth X to Y" on the player card.
    (d) Tested and dropped, so nobody runs them again: a forecast-against-price gap, the experts' view beside KTC's (KTC leads), a best time of year to buy or sell, and rookies on Sept 1 (fading; the 2026 class is the next reading).
  - J48. Free agents and the coming rookies (filed Dec 24). **Built the same night** (branch `dec24`; "Winter, checked against last winter's own price lists" below), when last winter's lists showed them there from mid-February, not late April. Left: look at
    Waivers on the first day the 2027 class is on KTC (about Feb 17), and again the day after the NFL draft.
  - J50. Team types between seasons (filed Dec 24; scripts/backtests/winter_types, branch `swarm/dec-updates`). From the day a season is over until four games of the next, by where the best lineup ranks, not last season's record: it passed on base
    2020–2024 of real leagues. January: its one check on base 2025 against 2026 with the page's own Win Now values (`--jan`, filed before the season is over), then the owner's say. A renewed league works that way already.
  - J51. The ⚑ "could land early" on the pick grid (filed Dec 24; scripts/backtests/future_firsts, branch `swarm/dec-updates`; three looks on 4,892 teams of real leagues, plan filed first). A thin lineup is a real sign: 60% of those teams' firsts landed in
    the first third after the next season, 23% of the others'. An aging roster isn't, for the next season (31% against 33%; old but not thin, 22%); two seasons on it is, a little (41% against 30%). So: thin only for the next two drafts away, thin or
    aging for the one after, with the shares in the tooltip. **Built on branch `calc-january-2`** (check_calc_picks part G).
  - J52. A future first priced by whose it is (same lab). The calculator prices every one at KTC's Mid. By the third the team's lineup is in, a 2028 first is worth 5,282, 5,010 or 4,815 against Mid's 4,860 (weakest, middle, best); the error falls from 497
    points to 422, better in 5 of 5 seasons. The owner's say, and the card replay first: it moves values.
  - J53. The offer check's 12% line (N201; scripts/backtests/offer_line, branch `swarm/dec-updates`; two looks, plans filed first). At the values of the day each was made, 58% of accepted player-for-player trades are past 12% on both sources, so the note warns on
    more than half of what people take. 44% on KTC and 36% on FantasyCalc tells accepted trades from random swaps better: 12% of accepted trades past both, 57% of random ones (13.7 points better [8.1, 19.4]). Another form of the same note: where the offer sits among accepted trades (on KTC's grade the middle one is at 28%, 8 in 10 are within 42%, 9 in 10 within 49%). It moves the note and the Trade Finder's "may be
    rejected", check mark and order; the Finder also looks at Blend, which has no line of its own yet. The owner's say. Refused offers aren't recorded, so it stays a caution, not a prediction. **Built on branch `calc-january-2`** (`REJECT_AT`, part F); the Finder has no line for Blend there.
  - J54. The calculator's Auto value adjustment (P15, N100; filed Dec 24; scripts/backtests/adj_year and league_rate, branch `swarm/dec-updates`; four looks, plans filed first). **Candidate: KTC grades at 1.00 in every league, and a league's own trades stop moving it.** On 330 real leagues' trades of
    2025 and 2026 Auto came no closer to what a league paid next than plain 1.00 (mean miss 1.217 against 1.219, −0.002 [−0.006, +0.002]), though it had moved the grade for 64% of the deals, to anywhere from 0.71 to 1.28. Leagues don't have a price of their own to find: 0.2% of the
    spread between deals is between leagues. The fit also reads low (`calibrateAdj` takes the smallest median gap, and a lower strength shrinks every gap: made-up leagues that trade at 1.00 fit at 0.40). People do pay more for a star than KTC's formula says, about what a roster spot
    is worth; with the spot counted the two sides are even, on the day and 26 weeks later, so 1.00 stays as the grade. Not tested: FantasyCalc's strength, one-QB leagues, leagues that aren't 12 teams. The settings are the owner's. It moves grades in every league with trades, so the card
    replay (scripts/log/card_replay.mjs) goes first. **Built on branch `calc-january-2`** (`ADJ_OWN`, part E), with J51, J53, J56 and J59. **Dec 31: the League tab's "Value adjustment check" and all the fitting code are off as well, on `cuts-january`.**
  - J55. The chance a rookie is still there at your pick (filed Dec 24; scripts/backtests/rookie_lasts, branch `swarm/dec-updates`; three looks, plans filed first). Learned on 197 rookie drafts of 2025, tested on 248 of 2026: a plain curve on how far his KTC rank is from the pick
    holds in every band (said 30%, there 27%; 50%, 46%; 72%, 69%; squared error 0.0677 against 0.0903 for strict KTC order). It doesn't once a draft is under way (said 30%, there 37%), so it shows only on a board nobody has picked from, and only after the NFL draft (late April), as tested.
    On the Draft Board, on the owner's say, before the spring drafts. The 2027 class is its next test.
  - J56. The 1.01's price (N81, R40; filed Dec 24; scripts/backtests/slot_price, branch `swarm/dec-updates`). The line through KTC's Early, Mid and Late runs out at slot 1: it says 6,897 for a 2027 1.01 on Dec 23's prices. Everything I have says that's low: KTC's own slot-by-slot lists of
    Sept 8 and 15, 2026 (1.22 times the line), 9 real trades of a 2026 1.01 before its draft (1.36 [1.25, 1.50]), the rookies taken there (1.22 in 2026, 1.13 in 2025). **It didn't pass as filed:** the plan wanted KTC's 1.22 inside the trades' range, and people paid more than that. So it's the owner's
    call with a reviewer's: the 1.01 at 1.30 times Early (8,458 on Dec 23's prices), every other slot as it is. It matters from January to the rookie drafts, when slots are known. FantasyCalc's thirds have the same line and weren't tested. **Built on branch `calc-january-2`** (N211; check_calc_picks part D), KTC's half only.
    **Only once the order is final** (`orderFinal`; found on the Dec 24 retest): the first version gave the price to whoever was projected at 1.01 in October too, and every piece of evidence above is on slots people already knew. During a season it stays on the line, as today.
    On record from the same night, nothing to change (scripts/backtests/pick_price): in deals for players alone a future first bought 0.89 of KTC's Mid in January to June and 0.94 since, a future second 0.93 and 0.85, a future third 0.90 and 0.78; this year's picks 1.05, 0.97 and 1.00.
    And no kind of player by position and age sells away from KTC's price (type_price; quarterbacks lean 4% to 16% dearer).
  - J57. The built-in leagues' IDs once they've renewed (filed Dec 24; after the last of the four has its new one, no hurry). The page finds and offers the new league by itself, the weekly trade-card log follows it (`moveOver`, scripts/log/card_log.mjs), and the trade crawler's seeds lead to the
    new leagues through their managers. What stays on last season's IDs is a browser that has never saved a league: it opens the old one with the offer on top. The four IDs are in index.html, one of them the Draft Board's default. Give each new entry its old ID in `was`, so a browser that still
    has the old one drops it (`notPast`), and check that a saved username and draft order survive.
  - J58. A startup league drafted in winter (filed Dec 24, from Sleeper's own 2027 leagues that night). It's `in_season` the day its startup ends, so `beforeDraft` says no and the page takes the next rookie draft to be the year after: the rookie draft it still holds in spring is missing, with the picks already traded
    in it (one league had 62 of 2027 to 2029). The live page does the same. A startup finished before the NFL draft can't have had that year's rookies in it, so its rookie draft is ahead until a rookies-only draft is complete or September. There's no last season to order it by, so those picks would show without
    a slot, at Mid.
  - J59. "Which source fits your league best" (League → Trade History; filed Dec 24). It stars the source with the smallest median gap on the league's trades and says it "matches your league's accepted trades noticeably better" from 2 points on, with a button to switch. In made-up leagues of 12 random swaps, which
    follow neither source, it says so 53% of the time. **January's version drops the pick:** the box keeps each source's median gap and share graded fair, counts the trades each has closer to even, and says not to choose a source from it (branch `calc-january-2`, check_calc_picks part H).
    **Why there's no verdict at all:** the first version (N213, never live, its id retired) named a source only when a coin flip would split the trades that far less than 1 time in 20. The Dec 24 retest found the coin flip is wrong: random swaps come out closer to even on KTC 42% of the time in superflex, 54% in 1QB,
    so 17.5% of random leagues with 20 trades got a name and 27% with 40. Before mending the yardstick, the question behind it (scripts/backtests/source_fit on `swarm/dec-updates`, filed first, one run): **leagues don't lean.** 2,181 trades of the last 120 days in 300 public 12-team superflex leagues: two trades of one league
    are no more alike in which source has them closer than chance (−0.018; 95% of shuffles are under 0.015; it asked for 0.05). 1QB and 24-team leagues weren't tested.
  - J49. The trade card's roster points between January and a league's rookie draft (filed Dec 24, from Roster room). The card counts today's open spots, so two players for one can read as free when the rookies will need the spot. Candidate: while the
    draft is ahead, the cut goes by Roster room's count and is worth what he has above the league's last spot (`rosterRoom`), for both teams. It changes the card's score, so it goes through the card replay (scripts/log/card_replay.mjs) and Lab 61's check first.
  - J60. The projection ranges (ranges.py; filed Dec 24; lab: scripts/backtests/dec24_day, PLAN.md parts X and Y). Two faults, both older than that day's projections, which didn't move the ranges. (1) The models learn only from games with a touch, so counting
    weeks he was on the field and never got the ball, 28% of 2023–2025 weeks finish under the floor instead of 20% (players shown under 5 points: 33–48%). (2) Around the learned mix (the shown number since Dec 22; nobody had read the ranges on it), 23–24% of QB and TE games finish over the ceiling.
    Candidate C: learn from every game he was on the field for, then move each end by a factor per position from earlier seasons. 2023–2025: 20.4% under, 20.1% over; the eight ends miss 20% by 1.4 points on average, was 4.9 (2026: 1.9, was 6.7), range error −0.053
    [97.5% −0.063, −0.045]. **By its own rule it didn't pass:** RB floor 16.8%, TE floor 24.4%. **How to score a second try (Fable, D24-05 and D24-06, rechecked in part AA):** those two shares turned on floors a hair above 0. Round ends and results to a tenth; a floor is right when at most 23% of weeks are below it and
    at least 17% at or below it (the ceiling mirrored); read it by shown points (under 5, 5 to 8, 8 and up), with the range error as the headline. Two jobs, filed apart: **quarterbacks** (C's factors, which already fit: 20–21% under, 22–23% over) and **players shown under 5** (keep today's models as his range in weeks he gets the ball, add
    one small model for the chance he's blanked, and combine; an idea, not tested). At 8 and up neither repair helped the floor. The page changes with it: a floor of 0 can't promise "1 in 5 weeks below".
    Until then the drawer says how often players shown under 5 points finish under it (N227).
  - J61. The lineup scale in a renewed league (`lineupScale`; filed Dec 24, from a site check). It starts over from the number of starters until three weeks are played (0.90 against 1.25 in the made-up league), so a trade's reasons can change order overnight. Candidate: last season's scores until then.
    It changes the card's score, so the card replay first, as J49.
  - J62. One plain weight for the usage forecast's step toward his next game (N225; filed Dec 24, Fable D24-04). On average miss it does as well as the shipped five numbers a position (2022–2025: RB 3.031 against 3.054, WR 2.811 / 2.804, TE 1.908 / 1.916; 2026: 3.043 / 3.051, 2.669 / 2.665, 1.847 / 1.867), and the shipped form
    is ahead on squared error. At the refit file one weight as the default and make the fuller form beat it: 3 numbers to keep instead of 15. Watch WR: in 2026 the shipped form ran 0.23 low there, was 0.08.
  - J63. A ceiling on the Year 2–3 odds (filed Dec 24, Fable D24-13; a 2027 slot). At 75% and up, 37 of 51 rookies of 1999–2023 hit, given 87% on average. A plain shrink is the wrong shape: the 50–75% band runs the other way on 2011–2023 (said 61%, 68% hit). Only a ceiling with no free choice: the hit rate of the training classes' own
    75%+ players, each scored without his class. Until then the Rookies cards carry the record (`y2TopBand`, N158, there since Dec 21).
  - J64. When our number and Sleeper's are far apart (filed Dec 24, from a public guide to betting models; scripts/backtests/j64_gap, plan and code filed together, nothing scored). Is the shown number still off for players whose two numbers are 3+ points apart? A check of the number as it is on 2022–2025,
    not a look; it fires only if a far band leans 0.5+ points with its 97.5% range clear of 0, the same way in 3 of 4 seasons. If neither does, it's closed. If one does, one form (our number capped at 3 points from Sleeper's) needs the owner's word and a place in the weekly budget, which is full for 2027.
    Seen first, 2026 Weeks 13–15, RB / WR / TE with ours 3+ above, 41 player-games: our half ran 3.15 too high, the number on the page 0.30 (standard error near 0.9), Sleeper 0.87 too low. Sleeper was *closer* 32 of 41 times, which says little: most of these players land low and a few land high. My odds that it fires: about 10%.
  - J65. The draft list: one order a league to draft straight down (filed Dec 24, the owner: "The goal is to beat the market"; "It could be a toggle that just automatically sorts the prospects"). scripts/backtests/draft_list, branch `draft-list`. Three quarters the market's price, a quarter our value (Prospects 2.0 odds x what
    each outcome is worth in the league). Against drafting by the market, classes 2011–2023: +11% on four lineups together [+7, +15]; superflex +8%, one QB +14%, each up in 10 of 13 (at 0.5, until that evening: +17%, +9%, +25%). **It isn't clean:** the odds were designed on those classes, and with draft slot in their place superflex is 0. On 2005–2010, which they never saw, superflex +4% and no better than with draft slot (older.py). Fable rebuilt it at 0.5 and expects about +5% of a new superflex class; the weight was picked on these classes too, and on trade
    value it's about even. January: `lab.py --jan`, one look at the 2024 class with its lists locked on Dec 24. Superflex and one QB judged apart, each by its own floor; the "In testing" label stays until 2024 and 2025 are both above 0: PLAN.md's rule, tightened after Fable's read, before any 2024 result was opened. **Before draft weekend:** `data/prospects-beta.json` has to be rebuilt on the class's real picks that Saturday night (one-time file, Dec 14 board).
  **February (the Feb 20 pre-draft rebuild):**
  - F1. Compare the rebuild's breakout ages with the eleven set by hand in patch 121; add Marquise Brown (2019) to
    check_data.py's list; expect early declare to flip for Fuller and Brown (their college seasons now read).
    Fable R42-02 (brief 42): the committed dataset is not what build.py writes. With the aliases the rebuild gives
    Marquise Brown a breakout age of 20.2 and early_declare 1 (two seasons), Will Fuller early_declare 1 (three), and
    Olabisi Johnson early_declare 1 (three 6+ game seasons of four: the "3 or fewer seasons" rule misreads a short first
    season; decide whether that rule should count seasons played at all). Before the rebuild commits: print every row
    whose breakout_age or early_declare differs from the committed CSV, and stop unless the list is read and accepted.
  - F2. WR breakout form D (the number where there is one, a "no breakout found" flag, and a separate "no college data"
    flag). Pass, the builder's rule: 14+ each class held out with a range that clears zero, better walk-forward from
    2016, not worse at 12+. Beside it, lab 45's V3 (the same number in ONE column, "none found" and "no
    data" at zero; Dec 11 the right way at every view, not past a four-test bar): rerun l45_run.py on the rebuilt
    dataset with the 2025 class unseen; a pass there is the first breakout form to clear the house rule. Compare both
    with log_rank + early_declare alone (no breakout input), walk-forward: the cutoff trailed it by +0.0098 on Dec 11. Also report the cutoff's own walk-forward result (+0.0110 worse than draft slot and early
    declare alone at 14+) and decide whether the cutoff stays.
    V3's February rule (filed Dec 11, before the 2025 class settles; Gemini's proposal, sent on by the owner; Gemini
    rebuilt the WR fit from the review files, matched all 449 held-out and 151 current rows, and its V3 numbers were
    rerun here). V3 replaces the cutoff (same columns, no new input) if, on the rebuilt 2011-2025 data: (a) it beats
    the shipped cutoff at 14+ and 12+, each class held out; (b) it beats it walk-forward 2016-2025 at 14+; (c) it does
    not lose on the unseen 2025 class (average log loss over 14+ and 12+); (d) it still beats log_rank + early_declare
    alone at 14+ and 12+ held out, with the 90% range clear of zero at one or both (Dec 11: 14+ -0.0098, 90% -0.0172
    to -0.0024, 10 of 14 classes; 12+ -0.0163, -0.0310 to -0.0011, 12 of 14; the cutoff clears neither). Keep a
    breakout input unless both V3 and the cutoff fail (d). Point estimates, not the four-test bar: a same-column swap,
    and with about 71 hits that bar would reject a truly better form most of the time. Read with care: (a), (b) and
    (d) mostly reuse the classes V3 was picked on (one of four forms), so the new evidence is (c), one class, plus
    whatever the F1 / F8 input fixes change. Form D stays in the race on the house rule.
  - F3. A 2009 start (PD_FIRST=2009, 65 more WRs, 14 more hits) against the current fit, graded on the recent classes
    only (walk-forward 2016 on), rule as F2. **Struck Dec 28: the 2011 floor (CLAUDE.md rule 5) rules out classes before 2011.**
  - F4. RB and TE transfers: the same check patch 121 ran for WR breakout age, on RB / TE college features (carry and
    target shares, best and final seasons). Fix only inputs shown wrong; refit only if a fixed input changes odds.
  - F5. R37-02: drop fullbacks from the RB frame and retest the no-forty flag (nf_d3); also whether its weight should
    shrink now that skipping the forty is common (52% of the 2026 backs). Pass: brief 37's rule.
  - F6. QB rookies with 6-10 games (20+ in Years 1-3: 6 of 18 did, priced near 15%): a late-season start input (started
    any of his team's last 4-6 games) in y2_model.py. Pass: held-out log loss at 20+ better with a range that clears
    zero; else the card note stays.
    Lab 49 (Dec 11): an 8-start cap on the games share (with PPG over 15+ attempt games) moved this group from 15% to
    23% said (33% did), 20+ -0.0103 held out, range through zero; rerun it here with the 2024 class settled.
    Gemini's audit (Dec 12): the cap did the work. The 15+ attempt filter alone was worse (+0.0113 held out, +0.0163
    walk-forward), and adding the cap moved 20+ by -0.0216 / -0.0364. The filter's fallback (all games when a QB has
    no 15+ attempt game) made the games share run backwards: 0 starts and 5 cameos got 5 / 8, 1 start and 4 cameos
    1 / 8. February's test: the shipped PPG with min(games played, 8) / min(team games, 8), no attempt filter.
    Lab 54 (Dec 12, Gemini's Q10): QB PPG -> 0.5 x season PPG + 0.5 x last-4-games PPG passed every condition on
    classes 2011-2023 (84 QBs): 20+ season end -0.0221 (90% -0.0397 to -0.0057, 8 of 13 classes, -0.0181 without the
    best class), walk-forward -0.0209, 16+ -0.0133, games 8 / 12 -0.0042, top band 62 said / 57 did. It was picked as the
    best of 12 QB tries on these same classes, so this is a replication, not new evidence. February: score it once on
    the 2024 class (6 QBs: catches a disaster, can't prove a gain), recheck stage 2's QB fit, and test it beside the cap.
    Gemini's audit of lab 54 (Dec 12): PASS, both cautions agreed.
    Lab 51 (Dec 12) ran that test early (picked after lab 49): 20+ -0.0092 (90% -0.0388 to +0.0148), 16+ worse,
    Games 8 / 12 level: no. Its gain is two classes (2015, 2017); it lifts late or hurt starters (Watson, Goff,
    Purdy) and lowers full-season rookie starters who hit (Wilson, Prescott, Lawrence). F6 stays open: rerun it once
    the 2024 class settles, or try the late-season start input first named here.
    Gemini's audit (Dec 12, PASS): retire the hard cap; the other 11 classes average +0.0015 without 2015 and 2017.
    If F6 tests the games share again, a smooth form that keeps 16 games above 8 (Gemini: sqrt(games / team games))
    is the only one worth a try, picked after looking; leaving the QB model as it is, with the 6-10 game note, is fine.
  - F7. Young core on one clock: pick odds count a hit within about five seasons (build_pick_odds.py), Year 2-3 odds
    two seasons, and Young core adds them in one count. Give Young core and the Trade Finder percentiles a Years 1-3
    pick-hit rate; the Trade Chart's pick table keeps its own. A definition fix, checked against brief 41's horizons.
    Gemini's recount (Dec 12; the shipped table reproduces exactly, no bug): (1) window. Old seasons score differently:
    QB 20+ seasons ran about 5 a year in 1999-2010 against 12-15 since 2011, TE 12+ (1.5 TEP) 4-9 against 12-13, and RB
    15+ the other way (14-15 against 10-13; rechecked here on the vet table). So "every season the data supports" would
    mix in a different game; Gemini proposes classes 2011-2023 (n 1,030 against 714 today), the prospect and Year 2-3
    models' start. That reason is not one CLAUDE.md rule 5 lists (data limit, unfinished season, holdout): owner's call.
    **Dec 28: the owner set 2011 as the floor for every fit, backtest and check (rule 5, NUMBERS N236). The table's first class
    becomes 2011 at the January rebuild (N69, R75).**
    (2) Horizon: a settled Years 1-5 table stops at the 2021 class; Years 1-3 (this item's clock) runs through 2023.
    2011-2023 SF hit, Years 1-3: 75 / 42 / 38 / 24 / 21 / 13 / 4 / 3 (picks 1-4 .. 49+); 1QB 65 / 46 / 37 / 28 / 23 /
    10 / 7 / 3. Career (today's definition), 2011-2023 SF: 79 / 54 / 52 / 32 / 24 / 17 / 7 / 4. (3) Fable's Dec 9 gap,
    re-read on the old marks: classes 2011-2014 did run cooler at picks 9-24 (16 players a group: not separable from luck).
  - F8. Early declare for transfers (Fable R42-01): early_declare counts 6+ game seasons at one school (college_rows),
    so 14 transfers read as early declares and one (Luke McCaffrey) the other way; 9 are 2025-2026 rows (Stribling,
    pick 33, draft age 23.4, among them). Count college_seasons from career_rows when it returns rows. That input is
    shown wrong, so it is fixed and the model regraded, not tested as a challenger; report every move. Then the
    check_data watch list (15 names, patch 125) becomes a failure. Same pass: career_rows drops a season in which the
    player was under 17.5 on Sep 1 (two namesake merges today, neither moving a breakout age yet).
  - F9. Lab 44's N3 again once the 2025 class settles (RB drafted before 22 with a top-quarter best reception share,
    added to the RB fit; Dec 11 it pointed the right way everywhere and its range touched zero). Same rule; rerun
    scripts/backtests/lab44/l44_run.py N3 on the rebuilt dataset. One retest only: if it misses again, it's closed.
    Lab 51 (Dec 12, read-only): N3's edge sits in 2016-19 (-0.0073; 2011-15 +0.0011, 2020-24 -0.0022), and
    without 2017 its range crosses zero (-0.0019, 90% -0.0048 to +0.0011). It nudges Day 3 receiving backs up a
    few points (Riddick, Pollard, Kyren Williams, Achane, Hunt); 7 backs sit just past the 22.0 cutoff (2 hit). The
    retest above stays the one retest.
    Gemini's audit (Dec 12, PASS): unlike the WR breakout input, N3's edge sits in the newer classes (better in 7 of
    9 classes since 2016); 2017 was dropped as the best class by total, 2023 has the largest gain per back.
  - F10. Top-end RB / TE projections (lab 46's C3, spline on draft capital). Dec 11 the right way at RB and TE, not
    past the bar, and the gain rests on 9 backs and 3 tight ends picked in the top 15. The shipped straight line shows
    Jeremiyah Love (2026, pick 3) at 24.4 PPG; the spline 19.3. The 2024 class cannot test it (no first-round back, one
    top-15 tight end), so waiting for more data takes years. Owner's call: keep the straight line, or adopt C3 as
    tested, knowing it has not cleared the house rule. No new form chosen after seeing the results.
  - F11. **Struck Dec 28 (the 2011 floor, CLAUDE.md rule 5: a 2009 start is out).** Prospect classes from 2009 (CLAUDE.md rule 5). build.py starts at PD_FIRST = 2011 by a setting; the college
    files start in 2004, so 2009 is the first class with full college data (Fable's breakout addendum: a scratch
    rerun with PD_FIRST = 2009 left every 2011+ row identical and added 65 WRs and 14 hits). Rebuild with 2009, then
    refit and regrade every prospect model, the B2S projection and the Year 2-3 models' pre-draft input on it.
    Pre-draft TE athletic inputs, closed until then (Gemini, Dec 12, 195 settled TEs 2011-2024, shipped odds reproduced
    exactly): swapping lbs over 258 for speed score, forty, raw weight or BMI, a fast-heavy exemption, or adding speed
    score or forty all did worse at 12+ (+0.0013 to +0.0125). Only early declare helped (-0.0061, 90% -0.0201 to
    +0.0093, 10 of 14 classes), the best of 9 tries and nowhere near passing. 25 TEs over 258 lbs: 2 hit 12+, 0 hit 17+
    (about 1 expected at the 5% base rate). Speed score had already failed on B2S twice (v1 report, lab 46).
  - F12. The Feb 20 dataset build and the season roll (filed Dec 14, from Gemini's v2.1 review of the Prospects page).
    Every builder and check rolls the last finished NFL season on March 1 (`_LCS`, `lcs`: the year before from March).
    So the Feb 20 build (build-predraft-data.yml, "last season's results settle") still has LAST_SETTLED one class
    back and fetches stats only through the season before: the season just finished reaches the settled classes' outcomes
    only through the owner's sheet that day, and the models' season counts take it on March 1's daily regrade. Decide in
    the February window: move that build to March 2, or roll on the day after the Super Bowl everywhere. Owner's call;
    nothing changed during the playoffs.
  - F13. QB type cuts (filed Dec 14, the owner: "Our notes should say why we have our qb rushing thresholds ... Include
    how we decide on those thresholds"). What's on record is in NUMBERS N56: Konami 25%+, Scramble 12-25%, Pocket under
    12% of his team's rushing yards in his final college season (sacks out) came with the first QB model on Dec 4, set
    for carry share and never re-derived when the input became rushing-yard share; no data reason is recorded. They are
    labels: the odds use the share itself. What they decide is which past QBs the site groups together (the card's "QBs
    of his type in this tier", the Prospects QB filter, Profile Buckets' By QB type bars). How we decide them (R50):
    1. Data: every drafted QB class with a rushing share (2011 on; CLAUDE.md rule 5), scored where settled (3+ finished
       seasons), on the model's own held-out odds (st 'oof').
    2. Candidates: the lower cut from 8% to 16% and the upper from 18% to 32%, each by 1 point (12 / 25 included); each
       pair must move at least one QB's label (rule 4), and every group needs 15+ rated QBs.
    3. Score (Dec 14, rewritten from Gemini's v4 review before any run): a label earns its place if knowing a QB's type
       improves on his odds. For each pair, fit hit (20+) on his held-out odds (logit, as a fixed offset) plus two type
       indicators, each class held out; the score is the held-out log loss of that fit minus the odds' own log loss
       (Brier alongside), with a 90% range from resampling QBs. The first draft scored the spread of each type's hit
       rate minus its average odds; Gemini showed that spread is biased (smaller groups spread more by chance). Rerun
       here Dec 14 on the same population (142 settled rated QBs with a share, classes 2011-2023, st 'oof', full-sample
       figures): 12 / 25's spread is 7.8 points (groups 74 / 41 / 27), while 3,000 draws with no type effect at all
       (outcomes drawn from the odds, seed 50) average 9.9 points, 95th percentile 19.7.
    4. Noise floor: the same score with outcomes drawn from the odds themselves (no type effect), 2,000 draws, taking
       the best pair of the grid each draw. A pair counts only if its gain beats the 95th percentile of that best-of-grid
       gain (searching many pairs finds a good-looking one by chance). Keep 12 / 25 unless a pair counts and beats them
       by more than its own 90% range; ties go to the cuts in use.
    5. If no pair counts, the label is description only: set the cuts on the drafted-QB distribution (Pocket the lower
       half, Konami about the top fifth: the median of the 176 drafted QBs is 12.0%, and 34 of them, 19.3%, are 25%+, so
       the same numbers with a stated reason) and say so on the page.
    6. Plan filed before the run, with the real clock; the result goes in N56 and closes R50. Owner's call on the
       outcome; labels only, so it doesn't wait for the odds' February window if the owner wants it sooner.
    - **Run Dec 14 (evening; Gemini first, reproduced here: scripts/backtests/qb_type_cuts/).** 142 settled QBs with a
      share, classes 2011-2023: the type made the odds worse for all 118 pairs (log loss and Brier; 12 / 25 gain -0.0240,
      best 13 / 28 -0.0142), and no pair beat the noise floor. Step 5: the types are description only; 12 / 25 stay on
      the drafted-QB spread (median 12.0%, 25%+ = 34 of 176, 19.3%). Profile Buckets' QB blurb and How it works say they
      don't change the odds. N56, R50 closed.
  - F14. After-the-draft audit of Profile Buckets, the Draft Board and the Rookies tab (filed Dec 14, Gemini's v4
    review; the Draft Board's part done Dec 14, check_draft_board.mjs section 8; Profile Buckets' part Dec 14,
    check_buckets.mjs section 13; the Rookies tab's part still open)
    review), before April: run each page on tests/site/fixtures/postdraft/ the way check_postdraft.py and
    check_prospects.mjs run the Prospects page (a nickname, an off-board pick, drafted rows with bd null). Gemini's
    pointer: bucket-explorer.html had no PROS_ALIAS / BOARD_ALIAS or draft_latest.json handling and 13 st === 'proj'
    checks (counted on 4ea5cf1, before the legacy buckets came out). Not a model change.

- **As-of leakage audit (Dec 18; SWARM_BOARD `test_asof_leakage_audit`).** `tests/proj/check_asof_leakage.py`, run by
  `proj-leakage.yml` when the builder or the test changes. It runs `build_proj.py`'s own feature code twice (a temp copy
  that stops after the feature frame), the second time with one finished week's box score changed, and checks:
  - that week's 45 inputs don't move;
  - the next week's do;
  - a builder copy with a lag that skips its shift is caught.
  First run (2025 Week 10, local cache): 312 rows, nothing moved; 32 of 45 inputs moved in Week 11.
- **Rookie trackers after January (Gemini's tracker audit, Dec 18; reported, not yet verified by Claude except RT-A3).**
  No page links the three tracker pages since Dec 9. Four scripts read their `const DATA` lines (backtest_market.py,
  build_context.py, check_names.py, brief41's repro / ladder). Gemini's recommendation: move the data to JSON and retire
  the pages after the January B2S migration, not during the freeze. Owner to decide then. Open items, each to be checked
  first: RT-A1 (WR Usage / g on team games 1–4 vs the Week 1–4 cells shown next to them); RT-A2 (season_team() keeps one
  team, so a traded player's game during that team's bye is dropped); RT-A4 (the pages' ladderBest / typBest use pick 300
  for undrafted, the script 262, P16); RT-A5 (TE page: Year 2 has no Games 1–4 button, and its y2note has RB text);
  RT-A6 (standalone loadKtc() has no NAME_ALIASES); RT-A7 (phone tap targets under 44 px, the outerHTML click forwarding,
  dead iframe messages); RT-A8 (hand-set numbers without NUMBERS rows: backfield 0.03 share and 4 weeks, ppg 8+ games,
  td8 >= 7, typBest 15 neighbours, LADDER_TS 2–30 by 0.5, SMALL / FULL 1-2 / 4-7 games, mvm n < 6, RB outL >= 2).
  If the pages are retired, RT-A5 and RT-A7 go with them; RT-A1, A2, A4, A6 and A8 still apply to whatever keeps the data.
- **Four fixes from a second build of the numbers (Dec 22, branch `fixes-second-build`; the owner said yes to all four).** The second build (scripts/backtests/second_build,
  its README) worked this week's start / sit and trade numbers out again from raw data with its own code, and found these four. Each fix has a test that fails on the page
  before it, and the second build, with its own version of the tag rule, matches the fixed page (after_fixes.py): 4,823 projections, 82 lineups, 41 win chances.
  1. **A tag left over from last week no longer zeroes a projection** (`injLeft`, `injOf` in index.html; N197). On Tuesday, Dec 22 Sleeper still listed 27 players as Out or IR whom it had back for this
     very game and projected (Lawrence 20.5, St. Brown 18.2, Irving 17.1 in full PPR). Each read 0, in the lineup check, win chances and Title odds too: 13 of the 23 real Week 16 games in the
     four leagues whose bracket gives the pairs were 5+ points of win chance off, the worst 46. The tag is set aside while Sleeper's return date is on or before the game and it still projects him; he reads "was Out" (or "due off IR").
     - The owner approved the return-date part. Two guards on top: nobody Sleeper has stopped projecting comes back, and Out and Doubtful count again once the final injury report is due (N197), so nobody
       ruled out on a Friday, or just before kickoff, does. IR isn't settled by that report: 6 of the 8 IR players Sleeper still projected for 3+ on a Saturday in Weeks 13–15 were activated by Sunday
       morning, and it had dropped the other two.
     - **Not tested on past weeks:** the return dates weren't kept. build_proj.py logs them from now on (projlog `back`), for January's test of old tags (JANUARY_PROCESS.md on `swarm/dec-updates`), which
       has the only evidence so far: of 31 players with an old tag on two Tuesdays, whatever their return date, 22 played; Sleeper said 10.2 on average and they scored 5.7. So the
       number shown probably runs high. By squared error 0 was further off (82 against 45); by average miss the two were about level (5.7 and 5.9).
     - **Left alone:** Scout's injury fill-ins and waiver labels, the chips on the chart and rosters, and the Streamers list read the tag from the daily files, which carry no return date. On a Tuesday they
       still call him Out.
     - The redraft site has a copy of `projOf` and needs the same change (its Cheat Sheet has its own rule, `tagsFreshFrom`).
  2. **The lineup check knows who is in an IR or taxi slot** (`offSids` on each roster, read in `muLineupCheck`). It looked for them on Sleeper's matchup rows, which don't say, so nobody was ever left out:
     10 of the 36 lineups in the owner's two taxi leagues counted a taxi player, the worst by 17.1 points.
  3. **The day or two before Sleeper settles a playoff round** (`brFill`, `muBracketNow`, `muIdleOf`, `poRankOf`, `playoffNow`). Sleeper leaves the results and the next round's teams blank until then. Every
     team in a bracket read "Knocked out", there was no opponent, win chance or lineup check, and Title odds played the finished round again (the owner's three: 6%, 17% and 16%, with the real results 12%, 13%
     and 30%). Now a finished game goes by its score and the next round's teams by Sleeper's own "winner / loser of game N"; the games are paired from that until Sleeper posts them.
     - **Who goes through**, checked on the owner's leagues' finished brackets, 2019–2025 (249 games): the higher score, except in a Toilet Bowl (`playoff_type` 0), where Sleeper sends the lower one on (42 of
       42 games). All 256 teams it then moved on are the ones its links name. A level score goes to the higher seed; in a Toilet Bowl it waits.
     - A re-seeded league's pairs aren't in the bracket, so its teams read "Still in, opponent not posted yet"; Title odds already pairs best against worst there. Two-week rounds stay as Sleeper has them.
     - Same function: a bye team that lost later read "Knocked out" in its bye week too. After the final, the champion is named from the score until Sleeper has one.
  4. **Fourth-down stops count for a D/ST** in leagues that pay for them (`def_4_and_stop`): a new column in the season file's D/ST rows (`stop4`, build_stats.py `build_def`), the key kept at the sync and read by
     `defPoints`. Checked against Sleeper's box scores, 2021–2026: the same count in 3,156 of 3,166 team-games, never more than one apart (3,134 before leaving out stops that end in a return TD or a safety,
     which Sleeper doesn't count). One of the owner's leagues pays 2 a stop: its D/STs project 0.6 to 2.1 points more this week (Houston 14.8 → 16.9), now the same as from Sleeper's own box scores, 32 of 32.
     - data/stats/2026.json has the column already (`backfill_def.py --redo 2026`: every other number in the file the same); each refresh writes it from now on. 2016–2025 get it at January's rebuild (nothing
       reads their D/ST rows). The live K and D/ST record is in standard scoring, so it doesn't move.
     - The redraft site has copies of `build_def` and `defPoints` and needs the same change.
  - **Gemini's pass (Dec 22): no blockers.** Fixes 2, 3 and 4 confirmed. Fix 1 is "can't tell" until real return dates are in (January), and every choice above is kept. Its other points, each tested here:
    - A champion named from the score didn't say so: true. The card adds "By the final's score. Sleeper hasn't made it official yet." until Sleeper has one.
    - The player card could contradict the projection: true. Irving's read "Out · ankle", "Week 16 proj 17.1" and "He's listed Out, and these odds don't count that." The projection there wears "was Out" now, and
      the line under it says "Sleeper still lists him Out, but has him back for Week 16." (`pmnPj`, `pmnRangeBlock`). Its header still shows Sleeper's own tag.
    - The Cheat Sheet and `injOf`: true, and the one that mattered most. The sheet went live on main the same evening and takes its tag from `projOf`, which these fixes empty for an old one. Main
      merged in as it stood, 28 players had twice their number on the sheet (Lawrence 13.4 → 26.7, and too much for the weeks after), and none of its 115 checks noticed. It reads Sleeper's own tag
      now (`x.inj || x.was`, kickers too): all 3,111 players on it have the numbers and marks they have on main. (In the league that pays for fourth-down stops its 32 D/STs rise with fix 4, as on
      Projections.) Four checks added; its small print says what Projections shows now.
    - **Full or half, left as built (Dec 23):** such a player has his full number on Projections, in Matchups and in Title odds, and half on the Cheat Sheet. The counts are nearer half: of the 27 whom
      Sleeper had at 3+ points with an old Out or Doubtful tag on two Tuesdays, 19 played, and together they scored 56% of its number (scripts/backtests/ros_tags/leftover_count.py). But it matters for
      about a day: of the 42 such players with 1+ points in the first run of Weeks 14 and 15 (a Tuesday), one still had the tag in Wednesday morning's (data/projlog), and by 7 am on Dec 23 it was 1 of
      24. The rest had turned Questionable or lost the tag, and a Questionable player has his full number everywhere, the Cheat Sheet too (Lawrence there 13.3 on Tuesday night, 26.7 on Wednesday
      morning, on the same projection). Half on Tuesday alone would only make the numbers jump. One rule for the whole week is January's test (J29).
    - **The lineup check, a player who might not play and a slot with nobody in it (Dec 23, branch `lineup-check-dec23`; the owner said yes to both).** Its call and % look only at the gap (`muCall`), so a
      Questionable player was a "clear call (70%+)" over a healthy one: Irving over Marks, on a morning when reports had Irving a long shot to play. And it said nothing about an empty K or D/ST slot.
      Now (`muLineupCheck`, index.html):
      - A change it suggests for a player with a tag (Questionable, or an old one set aside) starts with "If he plays,". When the benched one's game is on an earlier day it says which: Marks plays Thursday,
        and Irving's last injury report is Friday.
      - The other starters with a tag are named under the list ("Counting on Joe Burrow to play (Questionable)"), also when the lineup is already the best one. Not once his game has started.
      - An empty kicker, D/ST or IDP slot comes first in the list, with the kicker or D/ST on his bench whose game is still to come. It goes away once the week's last game has kicked off.
      - Found on the way: an empty slot that nobody on the bench fits read "Start" with no name after it, and "1 empty starting slot filled".
      No projection, total, order or win chance changes. On the owner's six leagues that morning: 82 lineup checks, 22 the same as main's and 60 that differ only by those words. check_matchups.mjs part D (161
      checks in all, was 129; 17 fail on the page before); 14 deliberate breaks, all caught.
      Gemini, Dec 23: all five parts confirmed, and the five changes after its first pass. One gap it named was real: the note compared days, not kickoffs, so a starter in a Sunday noon game locked hours before
      a Questionable player's Sunday night one and nothing said so. That week, 4 of 31 suggested changes in the 82 lineups (none of them the owner's).
    - **Which game comes first (Dec 23, branch `kickoff-dec23`; the owner said yes to it now, not in January).** When both play the same day, the note now goes by data/streamers.json's kickoffs: "Malik
      Willis plays first, Sunday at 12:00 PM" (the visitor's own clock) when he kicks off 90 minutes or more before the Questionable player (`MU_INACT`, N200): teams name their inactives 90 minutes before
      a game, so he has locked by the time anyone knows. Kickoffs missing or for another week: nothing is said about the same day, and an earlier day still is. Found on the way, live since that morning:
      the day itself came from Sleeper's projection row, and Sleeper sends no date for a player it projects at 0 (Aidan O'Connell, whom our model has at 5), so nothing was said about him on any day. It
      comes from the schedule now, the row's date only until that's in. `muKoOf` is the one place that reads a team's kickoff; the live win chances (`muLeft`) read it there too, unchanged. On the owner's
      six leagues: 82 lineup checks, 78 the same as main's, 4 with the new note, nothing else different. check_matchups.mjs 192 checks (was 161), part D built on teams with known game days; 8 fail on the
      page before; 9 deliberate breaks, all caught.
      Gemini, Dec 23: all three changes confirmed (the kickoffs, the day from the schedule, one `muKoOf` for both) and 90 minutes the right line; no blockers. Live the same day. Known and left as they are: a
      game moved after the last projections build shows its old time until the next one, and overseas an earlier day is the NFL's date while a same-day kickoff is in the visitor's own time.
    - The IR and taxi list was only as new as the last sync: true, and worse than said. A player moved up from the taxi squad and started with the page open gave "Set 130.7 · best 120.1" in the test. The
      ten-minute refresh of the week's scores now asks for the rosters too (`muFetchWeek`, N189), and nobody in Sleeper's lineup counts as being in such a slot.
    - N192 used twice: true. Main's card audit has N192 and N193 and the Cheat Sheet N194 to N196, so the tag rule is N197. Main is merged in.
- **The weekly numbers rebuilt (Dec 22, branch `models-dec22`; owner: "make sure they are accurate, if you can find ways to make them better then do it").** Projections (kickers and D/ST
  too), Role Forecast / usage score, Schedule Edge. METHODS §2, §3, §11; NUMBERS N176–N188; labs stack_lab, role_v3, sched_edge_v2, kdst_v2 (a PLAN.md each: forms frozen and committed before their scores).
  - **Accuracy first, on raw nflverse and Sleeper files:** the live projection recipe rebuilds exactly (MAE 4.7005 on 25,131 rows); Weeks 13–15 as published match the
    rebuild (correlation 0.994); data/stats 2026 matches the source on all but 5–9 rows a stat. Sleeper's archive is pregame: 80.5% of 1,033 saved snapshot numbers unchanged to
    0.05, 7 moved 2+ (**this closes January's archive rewrite check**), and it goes back to 2018, not 2022.
  - **Bugs found.** (1) Two definitions of a game: 2026's stats file (and 2013–2015's) counts a game he was on the field for with no touch, 2016–2025's (built Nov 29, never
    rebuilt) mostly don't. The Role Forecast was fit on the second kind and shown on the first, so it ran high. Only a refit cures that: fed games with a touch alone, the old forecast
    misses by more (2026: RB 3.30 → 3.39, WR 3.02 → 3.16, TE 2.21 → 2.56), and so do the card's top-24 finish odds, so both keep every game (role_v3/finish_lookup.py, N183). (2) Retractable roofs (ARI, ATL, DAL, HOU, IND) are blank at the source until the game is over, so coming games there read as outdoors: our QB
    number 0.55 low, WR 0.37. Counted as closed until played, for players only (squared error −0.117 [−0.184, −0.048] in those games); kickers get nothing from it, as the
    Dec 18 roof lab found (N144). (3) proj-scorecard.json's last digit moved from run to run (a set's order).
  - **Kickers and D/ST** (owner, same day: "include dst and kicker projections"; kdst_v2, N187–N188, METHODS §2):
    - **Scoring bugs, found by checking every K and D/ST game since 2018 against Sleeper's own box scores:** a blocked FG / PAT is a miss at Sleeper and wasn't here (5% of kicker
      games a point high); points allowed kept safeties the offense gave up and TDs off a kick its returner fumbled, and filed those TDs under special teams (they're `def_td`, which matters
      in a league with ST TDs at 0); a second fumble on a play wasn't counted; a returner's safety went to the wrong team. Now, 2021–2026: points allowed the same in 3,166 of 3,166, the
      D/ST score in 97.7% (was 96.2%), kickers in 99.8% (was 94.7%). 2026's file gets it at the next stats run; 2016–2025 wait for January's rebuild (nothing on a page reads those rows).
    - **Kickers: the spread was missing.** With the implied total known it still says a lot (t +6.3 on 2002–2017). The second formula adds it and a cut for outdoor games from Week 13 on.
      It had been struck off: a Dec 9–10 check on 2016–2025 saw nothing (the first formula's weights came from those very seasons), so January's kicker lab dropped its spread block. The spread's
      weight is there in every era (t 4.4, 4.2, 3.3 since 2017); the gain in ordering since 2018 is small (+0.14 against the live weights, +0.33 with both refit).
    - **D/ST: nothing beat the live formula.** Adding the spread won on 2004–2017 (+0.31) and failed its test (2018–2025 −0.05, 3 of 8 seasons).
    - **Tried and dropped, both positions** (don't re-run without new data): Sleeper or the experts in the mix (ours already beats both), ratings by stat for D/ST in place of total points (the
      small early-December pass for "D/ST from parts" had the spread in it; with the spread on both sides the parts order teams no better), opponent-adjusted ratings with last season carried in, low / middle / high totals, division, rest, prime time, pace, drives, red zone, fourth-down habits, margin variance, surface, wind of the place, kicker
      accuracy, new kickers, boosted trees. Past field goals predict nothing (r² .001); extra points, sacks and points allowed do.
  - **What shipped:** the learned mix (Proj), Role Forecast v3 and a this-season-only 0–100 score, the Edge as Schedule Edge's default. Numbers in METHODS.
  - **Built but off until Dec 28:** the expert consensus inside the mix (`CONSENSUS_ON` in build_proj.py; N177). Dec 18 the owner set that feed as
    comparison only, and its publisher's terms (read Dec 22) want written permission before its content is republished. **Dec 28: the owner turned it on, with team context kept on** (N237; "Proj reads the expert consensus" below). No permission from the publisher is on record.
  - **After an outside review (Dec 22, same day).** Fixed: (1) the builder's carry-over kept a played team's own number and range but dropped its mix, so its Proj went back to the fixed blend at the next run
    (`carry_over`; a Saturday replay with Thursday's and Friday's games final shows it); (2) a missing model input was filled with its usual value without a word (`mix.check_inputs` names it and that run
    keeps the fixed blend); (3) wording: start / sit is 57.0% → 57.3% against the page before, not 56.5% (that's Sleeper); 2026's range ends at −0.004; kickers are behind Sleeper in 2026 so far; WR forecasts of
    4–10 PPG run half a point high. Found while checking it: the finish odds' new lookup made the top-24 odds worse, so it's back to the live page's (N183). Held up: the mix on early-week numbers (stack_lab
    amendment 2), and the order of the commits (score files are written seconds after each freeze; verdicts now carry a stamp, scripts/backtests/stamp.py).
  - **The bug fixes alone** are on branch `fixes-dec22` (kicker and D/ST scoring, retractable roofs, the scorecard's last digit), merged into this one.
  - **The redraft site has the same models** (owner, Dec 22: "both sites are using the same thing"; the redraft-trade-calc repo, branch `weekly-models-dec22`): its stats.html, builders and engines carry copies of
    `projOf`, `kProjector` / `dstProjector`, `usageScore` v3, `seEdges`, mix.py and build_def / build_k. A model change here has to go there too; its tests/site/check_models.mjs holds the numbers together. On the same data
    files the two gave the same answer for every player, team and week (540 forecasts, 2,176 edges, 96 K and D/ST games, 3,306 projections in each of three scorings).
  - **Data the pages wait for:** proj.json's "m" (next projections run) and "rf" in data/stats/2026.json (next stats run). Until each lands the page shows the old number, by design.
  - **January:** rebuild 2016–2025 stats files (`--rebuild`; every season then counts a game one way, so past games, PPG and Role Forecasts move a little, and past K and D/ST rows get the Dec 22 scoring), rebuild
    finish-ranges.json on v3, refit all three with 2026 in (export_model.py, role_export.py, se_final.py). These replace J17 and R33 on the current season, and J6's weights are
    now only the mix's first step. 2026 Weeks 1–15 have been looked at once for each of the three; Weeks 16–18 not at all.
  - **This reopened a stop.** On Dec 20 the owner had dropped second looks on weekly data (JANUARY_PROCESS §7); his Dec 22 ask reopened it. New here: Sleeper's archive goes back to 2018 (the labs
    had used 2022 on), so 2018–2021 could be used to build and 2022–2025 to test. Every look is in the swarm branch's REGISTER.md.
  - **Tried on the way and dropped** (don't re-run without new data): a learned mix with no correction (−0.007), our half trained on no-stat games (−0.013), his own record against
    Sleeper (+0.016), a running position bias (−0.031); for the role, xFP, age, games missed, team total, curves, boosting, and
    **a usage score with no fantasy points in it** (2013–2019, average miss RB 3.498, WR 3.193, TE 2.179, against 3.421 / 3.107 / 2.155 with them and 3.474 / 3.151 / 2.223 for the score then live;
    role_v3/out/dev2_2013_2019.txt); for schedules, a ridge offense / defense fit, plays allowed,
    the QB rating, and every rating measured against past opponents with the offense's own games left in (that one looks huge and is an artifact).
- **Kickers and D/ST, a third look (Dec 23, branch `kdst-v3`, shadow; owner: "try to make it better. Look at our notes to see what has been done and if there were flaws or we missed anything").**
  scripts/backtests/kdst_v3 (PLAN.md filed before any score, amendment 1 before test H; printouts in out/). **Nothing live changed: `kProjector`, `dstProjector` and kdst_log.py are as they were.**
  - **Reproduced first:** kdst_v2's filed runs rebuilt from the raw files (14,344 kicker and 14,376 D/ST team-games; the kicker lines to the digit, D/ST within 0.01). kdst_log.py's rebuild of Week 16
    is the logged snapshot for all 32 teams; tests/proj/test_kdst.py 10 of 10.
  - **Flaws found in the notes.** (1) **R67's premise overstates the trend:** own pace's weight is not "about 0 to 0.37 and growing". By blocks: about 0 through 2012, +0.26 on 2013-2016, +0.56 on
    2017-2020 (2017 alone is the outlier), +0.20 on 2021-2025, which is what K2 carries (0.19). (2) **The retractable-roof stop (N144) rested on a miss (MAE) bar** on the first formula; kdst_v2 then
    measured by pairs but took N144 as given, so the roof was never scored the way K2 was. (3) **The input screen stopped in 2017,** so nothing that began to matter later could show. (4) **P11-P13's
    pulls had no record of an alternative.** (5) **dst_lab's QB inputs read a passer with little history as average,** so inexperience itself was never an input.
  - **Tested, none passes** (rows and measure are kdst_v2's): season weights for K2 on 2018-2025 (half-life 6 the best, +0.21 pairs [-0.04, +0.44], 7 of 8 seasons, squared error no better);
    the cold week (10, 11, 12, 14 against 13 on 2004-2017: all within 0.05); cold by the stadium's own temperature (-0.01); kicker pull 4 / 16 (-0.01 each, but see the caution); D/ST pulls 8 / 32 and
    4 / 16 (within 0.02); a green or stand-in quarterback across from the D/ST (+0.26 on 2006-2017, then +0.06 on 2018-2025, 4 of 8; a stand-in is worth about a point in level, not in order).
  - **The screen on 2018-2025 (report only)** found two things at |t| 3.5+: kickers under a retractable roof (t +5.0; +2.0 on 2002-2017) and D/ST against an offense that gives up QB hits (+3.5; +2.7).
  - **Retractable roofs for kickers: found, not shipped.** K2 runs low there in every window: +0.29 points a game on 2004-2017, +0.59 on 2018-2025, +0.78 in 2026 Weeks 3-15; +0.45 over all
    1,290 team-weeks (standard error 0.13), the visiting kicker (+0.43) as much as the home one (+0.46), so it is the roof and not the five home teams' kickers. Counting such a stadium as indoors
    (test H, filed as an amendment after the screen, so **chosen after looking**) **did not pass its filed rule**: no gain in order on 2004-2017 (-0.01 pairs, 7 of 14 seasons; squared error -0.010),
    though it held on 2026, the one window the screen had not seen (+0.73 pairs [+0.05, +1.54], squared error -0.042), and on 2018-2025 where it was found (+0.31, 7 of 8, squared error better in 8 of 8).
    **Owner, Dec 23: "Only if it makes it better."** It hasn't been shown to: by the rule K2 itself had to pass (kdst_v2's), H1 over 2004-2025 is +0.11 pairs [-0.04, +0.26] and better in 14 of 22
    seasons where 15 were needed, with squared error -0.030 [-0.056, -0.004] (17 of 22). The points under those roofs come out closer; which kicker ranks above which is not reliably changed. **So no change;** R68 keeps it.
    If that ever turns, the form is H1 (weights by the fit through 2025: implied 0.0693, spread 0.0721, indoor 0.4814, own pace 0.1897, cold -0.2583, constant -0.1653), about
    +0.4 for a kicker in Arizona, Atlanta, Dallas, Houston or Indianapolis against the rest; page, kdst_log.py and the redraft copies together, with Gemini's pass. NUMBERS R68.
  - **Kicking from different parts of the field (owner, same day: "like [a streaming site] does"; amendment 2, test I).** Checked before: all tries, tries from 50+, drives reaching the 38, red-zone drives,
    the kicker's makes by distance (none mattered, either era). New here: the field in four bands (kicks under 30, the 30s, the 40s, 50+), as a curve of where this offense and this defense stall
    turned into points, and as tries by band. Neither passes (-0.03 and -0.07 pairs on 2004-2025; +0.03 each on 2018-2025). Where drives stall does not repeat: past stalls in a band predict the
    next game's worse than the league average does. Only tries from 50+ repeat, faintly. Not his model: his bands have their own models with other inputs; ours were each band's own past counts.
  - **Calibration (report only):** a projected kicker point is 0.94 of a point on 2018-2025 (fine). The live D/ST formula's is 0.87 [0.77, 0.97] (0.76 on 2004-2017, 0.88 in 2026): its numbers are
    spread about an eighth too wide. The order of D/STs doesn't feel it; D/ST against other positions (lineup totals, the redraft site's value over replacement) does, a little. R70.
  - **Cautions:** the kicker-pull test ran only on 2004-2017, when pace carried no weight, so it shows nothing about the pull now (with R67 in January); closing lines throughout; 2026 is 13 weeks.
  - **Not testable yet:** the books' kicking-points and field-goals-made props (data/propslog, logged from Week 15) are the one input nobody has scored; a season of them is needed. R71.
  - **Gemini, Dec 23 (the whole branch):** sound as a shadow lab, no blocker, agrees nothing ships and the roof waits (R68). Its points were tested (kdst_v3/PLAN.md, last section): the QB test's
    "starter" is the most-dropbacks passer, the listed starter in 96.7% of 9,122 games (it leans toward that test, which failed anyway); the weighted fits' penalty goes into R67; two lab caveats.
  - **January:** R67 as filed, with the pull beside it; R68 on 2026 Weeks 16-18 and 2027; R70; R71. R69 (QB hits allowed) was closed Dec 26.
- **While a league loads (Dec 22, owner: yes to fixing the League tab, which said "No league synced yet" while his league was loading; branch `league-loading`).** All in `syncLiveSleeperAndFC` and
  what it calls. Four faults, all live until this:
  - **The League tab's text.** It had one line for "none saved" and one for "Sleeper is down", drawn only if the tab was open when the load failed. Now `lgNoTeams`: loading (which league), didn't load and
    why (`SYNC_FAILED`: 'sleeper', 'gone', 'values', 'other'), with Try again. An error on the rosters alone counts (it had read as no league at all). The hints on the calculator, Stats and Scout that said
    to sync a league follow the same state (`syncHint`).
  - **Two loads at once.** A league picked while another was loading: the first load's answer took over the page's current league, so the wrong one was saved with the other's username, draft order and QB
    setting, and the page could end up back on the first. Only the newest load may write now (`SYNC_RUN`). What was mixed up before can't be told from a setting someone chose, so nothing is repaired; the
    changelog says to check.
  - **The old league's teams under the new one's name.** If the new league failed to load they stayed for good. They go when it fails (`clearTeams`; the Weekly Report and Profile Buckets are sent an empty
    league). While it loads, only the League tab hides them: clearing every tab for a second or two would also reset the chart's owner filter and the report's.
  - **Players by their place in the list.** A trade, the Finder's player and an open card hold an index into `P`, and a load rebuilds `P`. A trade built while the page was loading, or before a QB setting
    change, turned into other players (Ja'Marr Chase into Josh Allen). `movePids` moves them by Sleeper ID, then name and position; a pick the new list doesn't have leaves the trade and is named.
  - tests/site/check_sync.mjs, 167 checks. A Sleeper that never answers kept "Loading" up until the browser gave up on it; the sweep below gives it 20 seconds a try.
- **The in-between sweep (Dec 23, owner: "What needs to be overlooked. I have a lot of usage to use up."; branch `in-between`, on top of `league-loading`).** The page checks open one league
  with everything loaded. This reaches the same place by another road (another league was up before; the tab opened before the league was in; a file landing last; a slider out and back; a lost
  answer; a phone turned) and asks for the same page. No model, projection, odds formula or ranking changed; the title odds and the Finder's calls below are the same formulas with an input that had
  been left out. All of it was live until this. tests/site/check_paths.mjs, its own GitHub job (`between`) with check_sync.mjs.
  - **Answers kept after what they were worked out from had changed.** The Trade Chart's owner menu was filled before a new league's values, so its team tags were worked out against the last league's
    lineups (`populateDropdowns` is in `recompute` now). The injury file landing after the league only redrew the page, and lineups, waiver levels and the best free agents are kept until values change, so
    they went on counting players on IR (`recompute`). The Finder's calls didn't follow the league's weekly scores once they landed (the lineup scale: 3 of 48 ideas said something else than their own trade
    card), and the every-team list ignored the Fair and adjustment sliders: both keys are `ideaRev` now. Back on Auto after the blend slider had moved, the blend had lost its fit (`refreshAutoFit` first).
  - **Things only another tab loaded or wrote.** A kicker's projection carried no team, so the title odds and the win chance during games counted him as done until the names file was in,
    which only an opened matchup, the Cheat Sheet or Usage's rookie filter asks for (up to 0.4 points of title odds on the owner's two kicker leagues, Dec 23). Depth charts opened before the league stayed on All 32 instead of Handcuffs. Only Stats → Players wrote the "Points: … scoring" line, so Usage, Schedule Edge and
    Projections kept the last league's name over this one's numbers. How it works' Auto line missed the trades landing. Profile Buckets read its width once, at load, when the frame can still be narrow.
  - **No answer read as "none".** Sleeper not sending the trades: "No completed trades found", and the league's saved Auto adjustment was wiped (KTC ×0.89 to ×1.00 in the made-up league), which moves every
    trade verdict; now it says so, keeps the fit, and offers Try again (`TH_BAD`; a 404 is an answer: a deleted earlier season). One week of matchups missing: the season was simulated from Week 1 and the card
    said "14 regular-season weeks left" in December; now there are no odds until all of them are in (`playoffFailed`). Also said plainly now: the sell lists without ppg.json or the age table, a stats file
    that failed ("Loading 2026…" for good), the Draft Board's tier runout without its models, value changes without KTC's history (half a blend was headed "Blend").
  - **One lost answer.** `newlook.js`, which every page loads first, asks again twice for any read that drops, comes back 429 or 5xx, or hears nothing for 20 seconds. Measured in the made-up league with 5% of
    answers lost at random, 10 openings, 12 tabs each: 82 of 120 tabs read differently on 8c08231, 1 of 120 now (`fetch` in every page goes through it; nothing but reads).
  - **Phones.** Back with a filter sheet open changed the tab and left the sheet over it. Scout's lists and the trade list kept the wide layout after the phone was turned upright.
  - **How it was looked for:** 34 places on two unlike made-up leagues, both ways round, at five moments of a season; each tab opened first against last; every answer in a random order; 37 files or answers
    missing one at a time; 477 switches flipped and set back; settings kept through a reload; the window resized. On the owner's four leagues, live version against this one: the two without kickers read the same
    everywhere; the two with them move in the title odds and the Finder only.
  - **A page left open (a third commit, same branch).** Most files are asked for once a visit, so a page opened on Sunday and read on Wednesday still had last week's projections, stats, injuries, schedule and
    matchup, under a green "Live", and pressing Sync brought only values and rosters (14 of 18 places didn't match a page opened that day, before Sync and after it). Now `syncAll` loads the whole page again once it's an hour old
    (N199) when Sync is pressed, another league is picked, or someone comes back after an hour away (`visibilitychange`). The tab and league are kept as ever; the trade goes through `sessionStorage`
    (`dtc_again`) and `movePids`. The site has to answer first: with no connection the old page stays. A page left on the screen past the day it was opened says "From Sun, Dec 20: press Sync" (`pageDay`).
    Filters, an open card and the scroll position aren't kept. Pasted KTC values keep the short Sync, since a load would drop them.
  - **What the browser holds.** With storage off (cookies blocked, some in-app browsers) the hub stopped before any league loaded; with it full, How it works and other choices read back from storage did nothing.
    `newlook.js` now keeps them in memory for the visit, shared with the embedded pages. A broken row in the saved leagues, or a saved KTC copy that isn't a list, stopped the page the same way. A KTC copy pasted
    long ago stands in when ktc.json doesn't load, and read "Live": the pill says "KTC from a saved copy". Two tabs: every sync wrote its own older list over the saved leagues, so one added in the other tab was
    lost (`LG_KNOWN`). Adding a league already there wiped its username, QB setting and draft order.
  - **Elsewhere.** Seven places compared a game's date with the visitor's own (the seventh, `injLeft`, came in with the old-tag rule): in Europe or Australia, Thursday night's game read "played" before it kicked off. `nflToday()` is New York's date, turning at 4 a.m.
    (N198). In a German browser everything reads the same but the number and date formats.
  - **Other leagues, and Safari's engine.** 90 made-up leagues of other shapes (4 to 32 teams, odd ones, two-QB, no tight end, K, D/ST and IDP, IR and taxi, 4 to 8 playoff teams from Week 14 to 16, a median
    game, divisions, orphans, an empty roster, odd team names), every place read, sums checked. With one week left the Cheat Sheet's second button read "Week null" (every league gets there in its last week); the
    season check's junk rule let it through (it allowed "null" after a word) and doesn't now. A long team name in Projections' roster menu made a phone scroll sideways. And a team name with HTML in it ran as
    HTML in one place, the pick grid's tooltip (not escaped; section X tries it on every place). In WebKit (2.52, the engine of Safari) 31 places, two leagues, phone and desktop widths, read the same as in
    Chrome; a `safari` job runs part of check_paths.mjs there from now on, without failing the run yet.
  - **Gemini's pass, Dec 23: no blockers, and three questions, each checked** (its steps open the brief and the results files, none of the code). (1) Is the move in the title odds only the kicker's game being
    looked up? Yes: with that one line undone the odds go back to the old ones to the hundredth in both leagues, and once the names file is in the old page gives the new odds exactly; a kicker's points are the
    same in every run. Our kicker scoring of the real kicking lines is Sleeper's own points in 424 of 424 kicker weeks (both leagues' settings, Weeks 1–15, 2026). (2) Do the second tries pile up? No. Opening a
    league asks Sleeper for about 70 things, before and after, 78 in the busiest minute; with Sleeper down 114 to 169 (43 to 106 before), and then nothing more while the page sits there; every read failing
    could make it 234 at most, and Sleeper's own limit is 1,000 a minute. With the real Sleeper on Dec 23, 306 answers, the slowest 0.56 seconds, no second try. On a line as slow as 25 KB a second with 3 seconds
    to the first byte everything loads, nothing reaches the 20-second limit, and it reads as before. The connection check (HEAD) asks this site only. (3) The numbers N197 to N199 are used the same way
    everywhere, and the time zone and rotation lines it saw failing are the old version's.
  - **A second reading (Dec 23; branch `after-audit`).** Since that pass didn't open the code, Claude read all of it again line by line, tried what looked doubtful on the live version, and found five faults, all rare:
    - Storage off or full, and an hour away: the page loaded itself again and a league added that visit was gone, with his choices (they lived in the page's memory). What isn't in the browser goes along in the
      tab's name now, the one thing a reload keeps without storage (`dtcCarry` in `newlook.js`), the trade too.
    - Storage full: nothing was written any more, even what fits, and what was cleared came back on the next visit, so it would have stayed full for good. Writes and removals go through to the browser again.
    - Two tabs: a username, QB setting or draft order changed in one was written over by the next sync in the other (older; only leagues added or removed had been covered). `saveLeaguesToStorage` goes setting
      by setting against the list as this tab last saw it (`LG_KNOWN`); the open league's come in with its next sync.
    - A card opened in the second before a reloaded page's league was in could turn into a player of the trade coming back (`movePids` runs on the page's list and the trade's one at a time).
    - A waiver row opened out ("+2 more") was remembered by the player's place in the list, so another league's player there showed all of his (`wexpKey`).
    - And the wording of the pill: the NFL's day turns at 4 a.m. Eastern, the middle of a morning in Europe, so a page opened at 9 there read "From Wed, Dec 23: press Sync" at 11 the same Wednesday. It gives the
      time now.
  - **Gemini reads the code (Dec 23, afternoon; `after_audit_review.zip`, its five code files in full).** The fixes above and the loading of a league check out, each with the line it checked. Three finds, each tried
    on the page first, all real, fixed on the same branch:
    - Storage full at the start, and room again before the page loads itself (he cleared a pasted KTC copy): what came along in the tab's name was dropped, the trade with it. It's written now (`newlook.js`).
    - `loadPlayoffData` didn't check for a league picked meanwhile. Nothing of the old league's ever showed, since every reader checks whose weeks they are, but the new league's odds waited for the old one's
      weeks: 5.8 seconds where those took 6, 0.8 now. Each league's load runs by itself. Every tab was then tried with a league picked while the other's answers were on their way: 16 of 16 as if opened alone.
    - A Doubtful kicker kept his full number: `projKRows` had an older list of tags. Four more lines of Projections had it too, so beside a Doubtful receiver's 0 stood our healthy number and a range, the range's
      note gave a wrong reason in other scorings, and the comparison didn't say why he projects 0. There is one list now (`INJ_ZERO` is `INJ_OUT_WK`). Its other example, "NFI", doesn't come up: in the 3,274
      rows of Sleeper's Week 16 projections the tags are Out, Doubtful, Questionable, IR, PUP, Sus and NA (NA: J40).
    - Found beside them: a playoff bracket Sleeper didn't send read "hasn't posted this league's bracket yet", and a playoff week it didn't send "No game", for the whole visit. Both say they didn't come, are asked for
      again after a minute, and have Try again (`muBrackets`, `muFetchWeek`). With last week's scores missing the odds still count that round as open, as on Dec 22, and now say so.
    - Its four small points, left: `wexpKey` is text already; an empty week of trades that Sleeper answered with a 404 would read "didn't answer" for good if the open league's 404 stopped counting as "none"; no saved
      setting is ever deleted, only changed; and on the night the clocks go back the NFL's day turns at 3 a.m., with no game on (N198 says so).
  - **Two from its reviews of other chats' work (Dec 23, 3 p.m.; same branch).** Each checked on the page first:
    - Schedule Edge's Next 3 and Next 4, and the Sched # on waiver rows and player cards, counted Week 18 for a league whose final is in Week 17 (the full audit of that day found it: 9 to 19 of the 32 teams
      five or more ranks off, by position). They stop at the league's last playoff week now, as Rest of season always did (`seHi`). In its last week that leaves one week, and one week with posted lines goes by the
      line formula in the table, so the table and the Sched # now read each game's edge from one function (`seEdgeOf`). No rating changed: same games, same numbers, fewer weeks averaged.
    - `movePids` followed a player whose Sleeper ID was gone from the new list to a namesake with another ID, and took the first of two men with one name and position. Now he leaves the trade and is named. No two
      valued players share a name today, so nobody was moved wrongly.
    - The rest of that audit (the trade card in Week 16, close one-for-one swaps, its labs) is January's, and that chat's to file.
  - **Gemini's confirmation (Dec 23, 4 p.m.; `after_audit_2.zip`, its four code files in full).** The fixes, both finds from the other reviews and the 62 small changes check out. One thing left in
    `loadPlayoffData`: another league and straight back, so two loads of this league were on their way at once, and the older one failing first threw the newer one's good weeks away ("Sleeper didn't send all
    of this season's matchups" until Try again or a minute later). Of the eight orders the two can end in, that one and one more were wrong. Good weeks count now whichever load brings them, and a failure only
    when it's the newest load's and nothing good is in (`PO_RUN`; the plain counter it suggested fixes its order, leaves the other wrong and breaks a third). It confirmed that fix the same evening, no blockers. Its two nits, left: `ensureYoungCache` goes by the season of
    rookie-y2.json, which loads once a visit; and with two finished rounds both missing the title odds name only the later one.
  - **Found here, mended in two steps** (only from May to the first Tuesday of the season): the page kept one season's NFL schedule at a time, and by then the stats and the league are on different seasons. Since Dec 30
    each season's is kept once it's here (`SCHED_ALL`, live), which ended the endless asking. Jan 1 2027, for the switch: the readers that took whichever came last (the coming week, the week being played, "no more
    pickups", a card's "playing now", My Players, the Cheat Sheet, last week's tags) name their season through `schedOf(year)`. Nothing on a screen was seen wrong before it: each tab asks for its own first. It
    replaces the branch `sched-by-season` (Dec 23). check_paths part N opens Week 1 of 2027 with the stats still on 2026.
- **How sure a start / sit call reads (Dec 28; `muCall`, NUMBERS N142; branch `dec28-fixes`; test: scripts/backtests/startsit_shown on the notes branch, rules filed first).** Owner, on the 70% cap and the divisors: "fix these".
  - **The divisors stay.** Fit again on the number the page shows, 1,014,058 pairs of 2022–2025, none beat today's. The worry that they had been fit on our number alone came to nothing.
  - **The caps go up:** the % stops at 90 (was 70, and 83 for a QB against another position), and at 80 for two QBs (was 70). In every 5-point step up to there the chance shown was within about 2 points of what happened; 2026 Weeks 1–15 agree
    (same position, 70 to 90%: 78.2 shown, 78.5 won). Which player is picked and the words don't change.
  - **Limits.** "90%+" reads a hair high for RB / WR / TE: those pairs won 89.2% (same position) and 89.5% (mixed), 92.2% for a QB against another position (the checker's count, rounded as the page rounds). Full PPR, both players on the field, before the weather step; a league's own scoring isn't tested. Players under the 6 / 12-point floor do better than shown (71 shown, 79 won), so those calls read a little shy. For two QBs only 2026 Weeks 16–18 are still unseen (R59).
- **A player who changes teams in the middle of a week (Dec 28; `no_game_left`, `carry_over`, `tm` in proj.json; a bug fix, owner: "fix these"; branch `dec28-fixes`).** Found by Gemini on Dec 22 as a fault in `carry_over`.
  Reading it through, there were two faults. (1) The builder goes by the team of his last game, so a man who left a team still to play for one that has played, or is on its bye, was projected again for the old team's game. Now he gets no number
  (`p`, `m` and `r`), and the run prints his id. (2) `carry_over` kept a number when the team he is on today had played, though it was made for another team's game. The file now stores the team each number was made for, and that decides.
  A number made for a game he did play stays, unless his new team is still to play.
  - **How often.** In the logs of Weeks 13–16 (36 runs) nobody changed teams inside a week in a way that hit either fault, so no shown number is known to have been wrong from it. Files without `tm` are read as before.
  - **Not fixed (J68, January; `swarm/dec-updates`, JANUARY_PROCESS section 14).** A traded player is still projected on his old team, with its line and opponent, until he plays for the new one: two players in the same logs, once each. And three players in
    the Dec 28 file have a number of ours while Sleeper has them on no team.
  - The redraft site's copy of build_proj.py needs the same change.
- **A point off a man who missed the last practice (Dec 29; NUMBERS N260; `mix.missed_last_practice`, `mix.cut_missed`; lab: scripts/backtests/no_practice on the notes branch).** Branch `no-practice`.
  Listed Questionable on the final report, last practice line "did not participate", a body reason: 1.0 full-PPR point off the shown number, after the mix. Page, ranges and log all carry it; `doc.mix.missed` and the snapshot's `missed` name the men.
  - **It failed the rule filed for it, and goes in on the owner's word.** 259 such games (176 men who played), 2016–2026 Week 15: 0.95 below their number [95% 0.20 to 1.65 below]. On the 63 games no look had seen: 0.72 below. Better in 2 of 4 seasons on squared error.
  - A man with no number of ours this week (no game in his last four weeks on file) is left alone, though Sleeper projects him.
  - A midweek day off can't set it off: "Questionable" is only on the final report. In Week 16's daily copies (injury-daily, notes branch) only teams playing within the next two days had any game status, on all four days.
    So a Sunday player's point first comes off in Saturday's run: Friday's run is before Friday's reports.
  A report with a column missing cuts nobody and says so in the build's log. The code finds the lab's men exactly on 2016–2026 Week 15 (2,308 report lines), plus two the lab left out as edited after kickoff.
  - **Tested end to end (Dec 29):** two real builds on the same saved files, main against this branch, with six men planted as Questionable and out of practice and two as limited. Five lost 1.00, the sixth stopped at 0 (0.45 to 0), in Proj, the range's centre and the log's two fields; the other 464 players, the ranges' and the log's other rows, and the two side files are the same.
  - Fable checked 467f3eb: no code fault, every number recounted; one row here to reopen, wording, and two untested lines, all mended in the next commit. Its own view: "I would not have put it in on this evidence ... it is a fair call for the owner either way."
  - The report gives his last practice, not his week: a man limited on Wednesday and out on Friday counts (one of last week's did that).
  - The redraft site's copy of build_proj.py and mix.py needs the same change if it's to match.
- **Proj reads the expert consensus, with team context kept on (Dec 28; `CONSENSUS_ON`, `mix.pick_model`, `mix_model_team_cons.json`; lab: scripts/backtests/proj_dec28 on the notes branch, PLAN.md Amendments 1 and 2).**
  Owner, Dec 28, after the lab's results: "turn the consensus on with team context kept on". Branch `consensus-team`.
  - **What's new.** Until now the switch for the consensus turned team context off, because the team model was fit without the ranks; flipped as it was, it scored no better than the page (+0.042, RB clearly worse).
    The new model is the Dec 24 one on a base 35% of the way to the consensus points, with the rank among the correction's inputs. Nothing was tuned.
  - **Which model a run uses** (`pick_model`): this week's ranks in → the new one; no rank for any player Sleeper projects (the list hasn't turned over to the new week, or the feed is down) → the Dec 24 model, so the page shows exactly what it showed before; no team context → the Dec 22 model.
    A model fit without the ranks is never handed them.
  - **Graded.** 2022–2025, each season by a fit on earlier ones, against the number shown before: −0.137 [−0.217, −0.057], 4 of 4; as built −0.144 [−0.222, −0.065]. 2026 Weeks 1–15, a veto only: −0.177 [−0.341, −0.020].
    Pairs 57.35% against 56.93%, 5 of 5 seasons. The gain is at WR; RB shows none. Shuffled ranks made it worse.
  - **Parity.** The page's code against the scored scikit-learn model on every 2026 row through Week 15 (4,988), also end to end through `mix.shown()`: largest gap 0.000000005 points. tests/proj/test_mix_cons.py.
  - **Not known.** It has no fresh test yet (2022–2025 picked both of its parts; 2026 Weeks 16–18 and 2027 will be the first). The weather step's shares were fit to what the Dec 22 number missed; the experts' Friday ranks may already carry the forecast, so some weather may now count twice (J45 in January).
    Parity is against the lab's rows; the first live run with ranks in can only be watched. (A build on pinned inputs on Monday, Dec 28 did use ranks, for 25 of 25 players: the list stays this week's through Monday night.)
  - **How old the ranks are (the checker's test, Dec 28; report only, on seasons already used; proj_dec28/weekday on the notes branch; rerun by the builder, same numbers).** The lab scored Friday's ranks. With the ranks as they stood each morning
    (DynastyProcess's file history; our fits unchanged; Sleeper's numbers still the kickoff ones), against the number shown before, 2022–2025 · 2026 Weeks 1–15: Wednesday −0.065 [−0.147, +0.020] · −0.078 [−0.262, +0.149]; Thursday −0.128 [−0.215, −0.046] · −0.110 [−0.283, +0.104]; Friday −0.173 [−0.258, −0.093] · −0.180 [−0.340, −0.022]; Sunday −0.207 [−0.292, −0.118] · −0.251 [−0.398, −0.109].
    The gain grows as the ranks get newer. Wednesday's is not clear of zero, and RB leans worse that day (+0.118 [−0.032, +0.273]). Same players, Thursday's ranks against Friday's: worse by 0.040 [0.019, 0.061]. No rule for the day of the week was built from it.
    In 2026 the week's list was up by Tuesday morning in 4 of 15 weeks, Wednesday in 13, Thursday in 14: Week 1's file carried no kickoff times, so the build would have used no ranks that week. Builds run Tuesday (three), Wednesday, Thursday, Friday, Saturday, Sunday and Monday.
  - **Fixed after the checker's review (Dec 28).** (1) Ranks are matched to the players Sleeper projects before the model is picked: one rank for a player with no Sleeper number used to pick the new model and run it with nobody ranked. (2) `load_model` checks the
    parts the code reads, their shapes, that every number is a number and every tree link points inside its tree, so a file that parses but has lost or spoiled one falls to the model before, not to the fixed blend (a file with whole trees missing still passes). (3) The run log kept the number the run would have shown with the ranks off (field 11; left blank since Jan 1 2027, check 40: the ranks are graded from the raw files instead) and keeps which fitted mix made it
    (`model.mix`): without it the fresh weeks could not be graded against the number this replaced. It is there from the first run after this goes live: the logs already on main, Week 16's among them, don't have it. (4) The note printed 57.5% when team context had failed and no ranks were in (the run's own rate is 57.3%). (5) The tooltip for a player with no number of ours said
    "moved toward the expert consensus" whenever anyone was ranked; now only when his own number was moved. (6) The short note gives the lead over Sleeper (1.4 points, 1.1 without the rankings), since 57.3% beside the old 57.5% reads as a step back and isn't one.
  - **The ranges, re-checked around this number (Dec 28; report only).** Re-checked Dec 28 (proj_dec28/out/ranges_cons.txt on the notes branch; report only; 26,637 player-games of 2022–2025 and 2026 Weeks 1–15 with a number of ours): players with a stat line fall under the floor / over the ceiling 19.8% / 23.1% of the time around the Dec 24 number and 20.2% / 22.4% around this one on 2022–2025, 23.1 / 23.3 and 23.1 / 23.1 in 2026; no end left the 17–23% bar on those rows and four came into it. One sub-row left it (ranked RBs in 2026, floor 17.5% to 16.8%, 944 games). The older faults are not this build's: in 2026 the WR and TE floors sit too high.
  - **Also not done.** The redraft site carries copies of these files and shows the Dec 24 number until it has them. The live scorecard counts the Dec 22, Dec 24 and Dec 28 versions as one "New mix" (the log now says which made each run). If the ranges step ever fails,
    `carry_over` drops the ranges of teams that have played (older than this change).
  - **Open, the owner's:** the publisher's terms (N177) want written permission before its content is republished; none is on record. The checker (Opus 5.6) would have waited for the fresh test.
  - **This changes a live number during the playoff pause,** on the owner's instruction. `PROJ_CONSENSUS_OFF=1` in the workflow, or False at the line, puts the Dec 24 number back.
- **Proj checks his whole team (Dec 24; `scripts/proj/team_context.py`, `mix_model_team.json`; lab: scripts/backtests/dec24_day on the notes branch, PLAN.md part W).** Owner, Dec 24: "Refine our usage score and projections. Make sure to backtest and
  double check your work."
  - **What's new.** Sleeper projects players one at a time. The learned mix's correction now also reads 25 team inputs: Sleeper's numbers added up by team against the betting line and against themselves, his share of them, teammates out or coming
    back, his place at his position, this week's QB against the team's QBs so far, rest days. Same form and strengths as the Dec 22 mix, trained without the consensus ranks (they're off).
  - **Graded.** Chosen on 2018–2021, frozen in writing, scored once on 2022–2025 against the number the site showed: squared error −0.166 [−0.214, −0.118], 4 of 4 seasons; as built −0.150 [−0.198, −0.101]. 2026 Weeks 1–15, a veto only: −0.040
    [−0.142, +0.051] as built (−0.046 as scored in the lab). Close pairs over 2022–2026: 57.5% right against Sleeper's 56.4%, 5 of 5; 57.4% against 57.1% for the Dec 22 version, better in 2 of 5. So the misses shrink every year and few lineups change.
  - **What was checked for leaks.** An input made from players who ended up on the field ("our own numbers added up by team") looked good in development and was thrown out: it knew who sat. Sleeper's archive is its number at kickoff, so the gain was
    split by whether a Questionable teammate was a late scratch: −0.130 on team-weeks without one. With the report not in, reserve lists only: −0.149.
  - **Live.** `add_context` (build_proj.py) needs the weekly rosters file (new download) and Sleeper's past weeks (read once each, kept in data/projlog/qbs). It can't stop a build: on any trouble the log says so and the Dec 22 model runs.
    `PROJ_TEAM_OFF=1` turns it off. "mix.team" in proj.json says which model made the numbers; the note over the Projections table goes by it.
  - **Where I'd look hardest for my own error:** 2022–2025 has been read by several weekly labs, this form once. The weather percents (N205) were fit on what the older number missed. The redraft site needs the same files (team_context.py, mix.py,
    both model files, build_proj.py and its page note); until then the two sites' Proj differ by about 0.2 points a player.
- **The usage forecast leans toward his next game (Dec 24; `RF4_W`, `rfNext`, `usageNext` in index.html; data/next-game.json; NUMBERS N225; lab: dec24_day, PLAN.md part U).** The ≈ PPG only; the 0–100 score reads no projection (owner, Dec 13).
  - **Why.** On its own the forecast can't know a starter went down or is coming back. Sleeper's number for his next game does. That morning: a back whose starter was out went from ≈8.8 to ≈11.2; a receiver out since Week 9 came down 1.4.
  - **Graded** on 2022–2025 with early-week numbers: miss RB 3.12 → 3.05, WR 2.87 → 2.80, TE 1.96 → 1.92, 4 of 4 seasons each; 2026 the same way at RB and WR, nothing at TE. It repeats what another chat found on Dec 23 and set aside for January (J46c), so the owner's "refine our
    usage score" moved it up. **Tried and dropped:** his own hurt exits read from play-by-play, teammates missing, the Schedule Edge of his next four games.
  - **When the page uses it:** only for rows that run through his latest game, in the season going on, when the file is for the week after the stats on file and his team plays. Else the number from before, to the digit (check_role.mjs part 7).
  - **Where I'd look hardest:** one game's weather or matchup is in Sleeper's number and leaks a little into a four-game forecast; the finish odds still read the older forecast (`comp`), on purpose.
- **First downs, long plays and yardage bonuses (Dec 24; `projOff`, `xtLine`, `STATS_FD_TD` in index.html; NUMBERS N226).** The redraft site's fix from that morning, on its January list as "live here, not on the dynasty site". Two things, both only in
  leagues that score them. (1) Finished games: nflverse counts a touchdown as a first down and Sleeper doesn't. Checked here on data/stats against Sleeper's own counts: 2,624 of 10,800 player-games were off (2025, and 2026 Weeks 1–15), 7 are now. Points a
  first down by position, 20-carry and 25-completion games and a quarterback's rushing touchdowns are counted too, and a 200-yard game in a league with only the 100–199 bonus gets nothing, as on Sleeper. (2) Projected games: Sleeper projects about 2.5 times
  the first downs players get, and no yardage bonuses. Proj and the Cheat Sheet's later weeks take them from his yards, catches, carries and touchdowns. The mix's points are added as before. tests/site/check_mix.mjs part 10 holds the numbers to the
  redraft site's (fixtures/extras.json). Two of the four
  built-in leagues score some: one pays 3 for a touchdown of 50+ yards, one pays for 100 / 200-yard and 300 / 400-yard games. Sleeper's line had nothing for either, so Proj goes up there by 0.1 on average and 0.6 at most (Week 16). On 2026 Weeks 1–15,
  which the rates never saw, the points added match what players got: 0.17 against 0.19 a game for QBs, 0.17 / 0.16 RBs, 0.15 / 0.15 WRs in the yardage league, 0.28 / 0.36, 0.09 / 0.08, 0.09 / 0.13 in the other; squared error is level (they are small points). **Where I'd look hardest:** the rates were fit on the redraft site's rows, not refit here; only the size of Sleeper's error was checked again.
- **The big board stopped on Dec 14: its source moved a column (Dec 24; `scripts/predraft/fetch_board.py`).** On Monday, Dec 21 bigboard.cc's position pages had the school ahead of the position rank, where the reader looked for the name,
  so every name came back as a school. Its own check (60% of the names on file must come back) refused the page, so the 2027 class kept Dec 14's ranks instead of getting wrong ones, and the only sign was a warning inside a green run until
  `check_data.py` called the board stale on Dec 24. Now the name is the first cell after the overall rank, past the player's initials (the first fix, 0159b28, didn't know about those: it was written from a page summary that left them out, and its trial run on GitHub found nobody and wrote nothing), and either column order reads the same; the old reader also dropped every player after the first from a school, which is how it showed.
  A board over a week old is now tried every day, not only on Mondays (wr-model.yml). `tests/predraft/test_fetch_board.py` holds both layouts, two players from one school, `Texas A&M` / `Miami (OH)` / accents, and that a misread page is
  still refused. The Dec 21 weekly snapshot (data/archive/predraft-snapshots/2027/) was graded on Dec 14's ranks. **Live Dec 24, 10:16 am:** 288 players read, the page's own counts at QB, WR and TE (47, 113, 54), 86% of the old names among them. 25 names dropped off, seven of them with odds until then (LaNorris Sellers 35%, Dante Moore 17%, Nico Iamaleava 17%, Aidan Chiles, DJ Lagway, Benjamin Brahmer, Julian Sayin); none has odds now.
- **The weekly backup kept no copy on Dec 20 (Dec 24; `.github/workflows/backup.yml`).** The bundle was good (it holds every branch), but the job proves it with a plain `git clone`, which copies main and the tags only. Once another
  branch had commits of its own the counts differed (1,023 against 1,042) and the job stopped before saving, so the newest copy is Dec 13's. The check now fetches the other branches out of the bundle too, and the manifest's restore lines say
  the same: followed word for word on the real repo they bring back all 8 branches, both tags and all 1,575 commits. **Live Dec 24, and run by hand at 10:11 am:** saved, 35 MB, every branch in it.
- **A starter on his bye was never benched (Dec 24; `muLineupCheck` in index.html).** The lineup check asks the NFL schedule whether a player's game has started. No game for his team came back as "nothing known", and the older rule behind it (his team isn't
  in the projections file, so it must have played) said started. So a starter on his bye was held in place like a player in progress, and the check could call a lineup with an empty spot the best one. With the schedule in, a team without a game is on its
  bye: he can be benched, and the line says "projects 0, on bye". Without the schedule the older rule stands. No byes are left in 2026. Found by the site checks on that day's prices, not by reading; `check_matchups.mjs` part A now holds it
  whatever the prices (it fails on the page before the fix). The redraft site has its own code for this (`gameClock.js`), which knows a bye.
- **Site checks that failed on Dec 24's prices (Dec 24; tests/site).** The made-up leagues are drafted from the day's real prices, and that day's broke six checks. One was the bye above. The others were the tests: a made-up final that ended level (`check_matchups`), two
  drafts with no player in common (`check_mine`), a team's only quarterback as "the starter with someone behind him" (`check_scout_audit`), no waiver row with three notes (`check_paths` K), last season's final score on the tile, and two of a trade's reasons
  swapping places after a renewal (`check_new_year` L). Each now sets up what it needs. `check_paths` Z also read the time a file was built as if it had to be the same in every time zone. **Worth a look in January:** the reasons swap because the lineup
  scale (`lineupScale`) starts over in a renewed league, from the number of starters, until it has three weeks. A number, so not now: J61.
  The afternoon's prices broke three more, all in the tests: a better quarterback on the bench of the team whose empty slots are read (`check_matchups` D), a league page whose team had missed the playoffs (`check_paths` M), and the trade ideas' count, kept from before the lineup scale was pinned (`check_new_year` L).
  **This will come back:** any day's prices can break a check that leans on them. Once it found a real fault, so the live prices are worth keeping in the daily run; a fixed set of prices for the checks on a push would stop the false alarms. Built that evening: the next entry.
  The checks' time limit is 40 minutes, was 25: that morning the browser took 12 minutes to install, and the last eight checks never ran.
- **The player card's News tab (Dec 25, owner: "just nested in the player card as a news tab", "If we can't get real news, then we'll scrap the idea", then "Build the news tab"; branch `news-tab`).** RotoWire's headlines on each player: practice, injuries, in or out, recaps, with the time and a link to his page there. No number on the site reads it.
  - **Where it comes from.** RotoWire's free NFL feed, which it offers for blogs and personal websites. Only the headline, the time and the link are kept, never the note. The credit and the link are on every card. The trial (Dec 24, branch `news-trial`): 489 checks in 16 hours, none refused, 48 notes, all matched to a Sleeper player on our lists.
  - **How it gets here.** The feed holds only its five newest notes. `.github/workflows/news.yml` looks at it every 15 minutes in season (`scripts/news/watch.py`, N233): seconds when it's quiet, and when three or more notes are new it stays until they stop, two hours at the most. It writes to the branch **`news-data`**, not main, because a commit to
    main rebuilds the site: news.json (what the page reads: the last 10 a player, a year back), state.json, ids.json (Sleeper's RotoWire numbers, once a day) and log/ (every note, matched or not). The page asks for news.json from raw.githubusercontent.com when a News tab is first opened, then every five minutes at most.
  - **It isn't always on, on purpose (Gemini's review, Dec 25).** The first version watched all day, each run starting the next. GitHub's terms ask that Actions not carry a load out of proportion to its use or stand in for a server, and every daily update here runs on Actions. The light one uses about 3½ hours a day instead of 24. What it costs:
    under 1 note in 43 on the trial's Thursday, about 1 in 6 on a made-up Sunday. If that's too many, a small server of the owner's own (Gemini names Cloudflare's free one) could look every two minutes and write the same file; it needs an account only he can make.
  - **To stop it:** Actions → Player news → "..." → Disable workflow. The tab keeps what it has and, after three days, says since when nothing has come.
  - **`news-data` started with the trial's 48 notes** (Dec 23 and 24). The first look (Dec 25, 11:23 a.m., 7 seconds) found four of the feed's five already there, so nothing was missed overnight.
  - **Not tested on real news:** a Sunday, when inactives and recaps come in bunches. If a check finds five notes it has never seen, its log says some may have gone by: look for that after Dec 27.
  - **Fixed the same day (`news-fix`):** after a refused push the watcher couldn't catch up on GitHub's machine, which has no name set for commits: only one of its git steps gave one. GitHub's first run of the test found it. With one run at a time a push is only refused if someone else writes to `news-data`. The tab's own test failed there
    too, for a reason of its own: it drew the page with no stylesheet. The tab was fine. With the stylesheet in, one check was left: at 360 px, in the wide font GitHub's machine falls back to, "Overview" ran a few pixels past its button. In the site's own font it fits; the row now lets a tab grow to its word, and looks the same otherwise.
  - **Where I'd look hardest for my own error:** (1) how often GitHub really starts it: its schedules run late here, and the simulation guesses at how many it drops. (2) A player with no RotoWire number at Sleeper gets no news; he's in the log.
- **Gemini's audit of the whole repo (Dec 24, evening; read at 0df7438; branch `audit-fixes`).** 27 findings by its count. By its own word not every line of index.html or the old labs, and no phone, Glass, New layout or live league. Each was tested against the code before anything changed (CLAUDE.md rule 8). Nothing in it was made up; its severities run high.
  - **Fixed here** (bugs only; no model, number setting or ranking changed; each fails on 0df7438 and passes now, `tests/site/check_outside.mjs`):
    - **Another site could write into this one's saved data and run code here** (its C1, proven in Chrome by a link and by `window.open`). newlook.js read a note from the tab's name, which any site can set, since Dec 23 (23a53da, the storage-off work). The note waits in the page's own history entry now, which a reload keeps and no other site can touch,
      and it's read once. (Its own fix, by the referrer, would have broken the reload, which keeps the first visit's. My first one, by how the page was loaded, lost the note in check_paths' storage-off trip, whose clock hides that.) Behind it, a saved league's number fields that aren't numbers are dropped (`lgClean`), and
      positions are letters only (`posTag`, `buildKtcIndex`). There are no logins or keys here to take; what was exposed is the saved leagues, and what the page shows. The redraft site shares this address, so it was exposed through this one.
    - **Tight ends' FantasyCalc 30-day change** in TE-premium leagues was in points without the premium: 68 of them in Leagues A and B, 13% short. As a percent it was worse: one FantasyCalc hadn't priced a month ago read "30d riser +689%" on Scout.
    - **The kicker filling in** for one ruled out had Sleeper's number alone; our model stayed on the man who's out (`projKRows`). The one who's out keeps his row, at 0, and the Cheat Sheet gives the fill-in the same number by its own injury rule (check_cheat caught the first version dropping the hurt man's later weeks).
    - **A trade for FAAB alone** counted in the Auto fit as a 100% gap. None of the owner's four leagues has one in the last 120 days, so no number moves today.
    - **Asked once and never again:** projections when neither our file nor Sleeper's came (`projLoad`), a month of the Trade Log that didn't load.
    - **The Draft Board opened on its own** (`?league=`) read a year too far in a renewed league. In the hub it was right.
    - Trade Log had no `noindex`. `.trade-state/` wasn't in .gitignore. backtest-market.yml put its boxes straight into a command (only the owner can fill them). propslog.yml's weekend lines ran from February to August. Site checks: steps stop when a newer push takes over (`!cancelled()`).
  - **On the owner's four leagues, before and after** (every tab, every player's and pick's prices, on the same saved answers): the only differences are the tight ends' change above and the one Scout chip that came from it.
  - **Real, for January (J66), each after its own plan or with the item named:**
    (a) *Vacated shares* (its C2; build_proj.py 405-410): a teammate's share is read before his last game, so a Week 2 injury counts for nothing. On 2013-2025: Week 2's 90 team-weeks have 0 where 9% of targets and 8% of carries are vacated; from Week 3 on it's nearly the same number (correlation 0.95 and 0.98,
    average gap 1.7 points of share). Its "leak" is 1 player-week: 5 of 4,494 listed Out or Doubtful played. A refit and a walk-forward test, with the other projection items. (b) *Pick prices*: the fallback curve gives 1.01 and 1.02 one price (used only when neither source has any), and a round 5 of a year no
    source has reads 0. With the calculator items, `calc-january-2`. (c) *One season's lines on another's games* (`linesIdx`, `projDstRows`, kdst_log.py, build_streamers.py): only in a league of an earlier season opened by hand, and in Week 1 of 2027. With `sched-by-season`, by the season of the games shown. Not by the stats file's, as the audit has it: in Week 1 this year's lines on last year's kicking form are the right pair. (d) *The February build* (its C3) is F12; it adds what F12 didn't say: from March 1
    the pages count the 2024 class as finished while the file has its first two seasons only, so a WR, RB or TE who first hit in Year 3 reads as a bust until May 3. The January refit's explicit `lcs` has to reach the file too. (e) *Workflows*: `-X theirs` on files two jobs write, jobs that start in the same minute, a
    site build for every log commit, actions pinned by tag, Node 20 in pred-log.yml, three jobs without a time limit. (f) *Speed*: about 1.2 MB of price files fetched whole on every visit; comments and the Classic paths in index.html. (g) *Screen readers and keyboards*: dialogs without a role, rows that only a
    mouse opens, sliders without a name. (h) wr_model.py's college match doesn't prefer the latest season, as RB and TE do. (i) build.py's report still says `<= 2023`; ecrlog.yml's months before September (that job is gone since Jan 1 2027). (j) From the review below: until Sleeper settles a finished playoff round, the draft order could go by its scores, as Matchups does. (k) The
    same: a playoff bracket that didn't come isn't asked for again by itself in a renewed league, nor a losers bracket that fails twice; the page says it's missing and Sync brings it.
  - **Already on record, or not a fault:** the dead Classic paths, prospects-beta.json's date (a one-time file) and old league ids in git's history (a rewrite; the owner's call). `.json()` without a look at the status, storage without a guard: each sits inside one, or newlook.js's own. The swap button on Trade Log and
    tidy.js's watcher: no way found to see either go wrong.
  - **Gemini's review of two bundles, the same night** (`gemini_open_items.zip`, `fable_number_check.zip`). Tested the same way; on this branch too:
    - *Weather:* from 36 hours before a kickoff to the next projections run, the badge had dropped "Early look" while the line under it still said to wait until 36 hours before. It names the last run now.
    - *Trade card:* a team over its roster limit was credited with free agents for spots it doesn't have. The cut line says "likely": how many have to go is sure, who isn't (a real manager cut the man nobody values 43 times in 121). Two spare kickers read as "2 spare kickers".
    - *Draft order:* a team Sleeper posted second in its game met the best team left, not the worst (`playoffRun`). Both draft-order backtests give the same numbers with the new rule, so it was never met there. The notes say a finished round can take Sleeper a day or two, and that teams out in the same round go worst record first
      (133 of 272 pairs in real drafts did, so it's a guess); "this is how they finished" claimed more.
    - *New layout:* the four reads' numbers stay on one line, tested at the longest they can be ("+1040%"). The last one's label follows the season ("Next season"), as the card's own words do.
    - *Saved prices:* the second try after a failed daily check no longer says "Today's prices" when there was no time to try those again, nor "Not the prices" when something else failed on the saved ones. A check that crashed early counts as a minute. The copy's marker is tested.
    - *A correction to the number check's note:* "no grade uses it today" (the best-fit sweep) holds for League C only, where Blend's floor of ×0.50 holds it. Blend's own Auto value sets the Hold read and the Finder's Hold, so in a league that starts nine or more the right sweep can move them. The fix itself stands.
    - *Its confirmation (Dec 25, 6:21 a.m.): no blockers.* It found one more: Schedule Edge's K and D/ST views put the league's own name on the page as it was, so whoever runs a Sleeper league could have run code for anyone who synced it there. Proven, fixed, and tested with code in every name Sleeper sends (league,
      teams, divisions) on every tab: nothing else let it through. `taxiYears` and `rosterCap` joined `lgClean`'s list. Its third point, a heading in y2_price/PLAN.md, was already changed; it had read the removed line. On record from it: the Cheat Sheet and Projections can name different kickers when the top one
      is out (early in the week, with a return date, or on IR but projected), because each goes by its own injury rule, as they do for every position.
    - *Gemini confirmed that fix too (Dec 25, 7:11 a.m.): no blockers.* It named what the test didn't open: draft names and phone-width views. Checking that turned up a gap of its own: the test watched the main page only, and the Draft Board and the Weekly Report run in frames, so code there would have
      passed unseen. Now it watches every frame, wide, on a phone and in the New layout, with code in the drafts' and picks' names too, and opens both pages by themselves (part K). **Nothing ran anywhere; no page needed a change.** Eleven raw names planted in the two
      pages: all caught, three of them only after the test learned to open the what-if order and a team with no picks left. Every page that listens for messages checks they come from this site.
    - *Not changed:* the FAAB point was fixed here already. A losers bracket that fails twice, and scores before Sleeper settles a round: J66 (j) and (k). One half-posted game with an upset winner beside an empty one still pairs the best two left (`playoffRun`): rare, J66 (l).
  - **The owner's to decide:** the built-in leagues' ids and names are in the public page, with the username of the man whose team the owner took over in League D.
  - **Where I'd look hardest for my own error:** (1) the history entry was tried in Chrome only here (corrected Dec 25: this said GitHub runs the storage-off trip in Safari's engine too. It ran R, L and P there, not K; K was added to that job and passed in it Dec 25). (2) `lgClean`'s list of number fields is by hand; the check puts code in
    every field of the made-up league, not in fields only some leagues have. (3) The kicker change moves a projection the week a kicker is ruled out, which is the point of it.
- **Saved prices for the site checks on a push (Dec 24, owner: "Stop the false alarms in the site checks"; branch `saved-prices`; tests only, no page, model or number changed).** How to use it: tests/site/README.md, "Saved and live prices".
  - **What runs on what.** A push: one saved day's prices, `tests/site/fixtures/prices-2026-12-24` (22 files: ktc.json, both histories, all of data/fc). The daily run: the day's own. By hand: pick. `PRICES` is set once in site-checks.yml and read once, in
    `tests/site/prices.mjs`; every check that can see a price runs through it. `check_data.py` always reads the real files and stops if it's handed a folder with saved ones; `check_postdraft.py` runs it on a copy, so that one reads the real files too.
  - **A copy of the repo, not another folder.** On saved prices the check runs inside a full copy with the price files swapped, itself included (about a second a step). Handing the checks a different folder would have mixed two days: `check_card`, `check_moments`, `check_matchups` and
    `check_new_year` build their league from the folder they sit in and serve the page from the one they're given, and `r44.mjs` and `test_odds_line.py` take no folder at all.
  - **The daily run** has its own concurrency group, so a push can't cancel it. What fails on it runs once more on the saved prices at the end of its job, if there's time before the job's limit, then once more on the day's; the Summary says whether it was today's prices, something else, or timing.
    "Today's prices" is not the same as harmless: the bye was one. It says so.
  - **Refreshing:** `node tests/site/prices.mjs save`, commit the folder. **Around Feb 17**, when the 2027 rookies join KTC, and in the summer with `moments.mjs`.
  - **Tested.** On GitHub, the first full push run (Dec 24, 51716069345) passed all five jobs, Safari's included: 45 steps on the saved prices, none on live, the longest job 22 minutes of its 40. Locally, every check passes. 53 of them ran with the site's own price files emptied, so one that still read those would have broken; check_data and check_postdraft ran on the
    real ones. Every price file the checks opened over four of the other days was logged: all in the copy. The 31 checks run with the page's clock on today pass with the saved day made 62 days older.
    Ten faults put back one at a time, the bye among them, each caught on the saved prices; the bye is caught by a line older than its own test as well. A made-up daily run on Dec 20's prices with a real fault in the page sorted the two apart.
  - **Still lean on the day's prices** (six other price sets: Dec 24's morning, Dec 23, 20, 16, 10 and 4). On prices alone they can only go red on the daily run, and the Summary will say so. Left as they are:

    | Check | Failed on | Why |
    | --- | --- | --- |
    | `check_order_cuts` F | Dec 10, Dec 20 | whether your own future 1st is among the balance chips |
    | `check_sync` S | Dec 10 | the Weekly Report has to name a player the first league's teams own |
    | `check_tidy`, a row that opens | Dec 10 | the third team in Rankings was your own, which has no Ideas or Trade button |
    | `r44.mjs --selftest` (the labs' copies) | Dec 10, Dec 20 | each cutoff has to move at least one made-up team |
    | `check_paths` K and L | prices from before about Dec 21 | the made-up week is Dec 16 to 23, and the page calls prices over 48 hours old stale; newer prices can't do this |

  - **Two checks could fail on any prices, saved ones too; fixed.** `check_scout_audit` SC-B2 needed that day's projections to have come in, and the first free agent on the list to be good enough: it now goes by value alone. `check_order_cuts` B drew the likely drop and read it in two steps, and the tab's own
    redraw could land in between. Each still catches the fault it's there for.
  - **Timing, not prices:** `check_cheat` F, `check_paths` F and M and `check_new_year` A each failed at least once while four checks shared two processors, and passed alone on the same prices. Not touched.
  - **`check_matchups` D no longer depends on the day (owner, that evening: "Yes. Then push.").** It failed on Dec 10's and Dec 20's prices, and on Dec 23's projections with the saved prices, so it could still have gone red on a push. Its two teams are now made up whole, players and projections
    both: Team 1 has two changes to make, Team 2 none. It passes on all six other price sets and on Dec 23's projections; 14 faults put into the lineup check one at a time are each
    caught.
  - **What this doesn't stop:** projections, injuries, depth charts, names and stats are still the day's own on a push. Tried once: 26 checks on the saved prices with those files as they were on Dec 23 (projections, streamers, lines, injuries, depth charts, names, ages). Only `check_matchups` D failed, and that is the one fixed above.
  - **Where I'd look hardest for my own error:** (1) the daily run hasn't happened yet: live prices, its own group and the second try after a failure are proven here and in check_prices.mjs, not on GitHub. (2) A new check added without `prices.mjs` would be back on live prices; check_prices.mjs reads
    site-checks.yml for that and fails. (3) The saved day has to be good at catching faults, and only ten were tried.
- **Gemini's pass on the Dec 24 day (`Dec_24_review.zip`, sections 1 to 8, that afternoon): no blockers.** Checked against the code before it was written down: the team inputs read earlier weeks only, `add_context` returning None does load the Dec 22 model, `projOff` takes the extras out before it adds its own,
  the board reader and the backup's fetch are as it says; test_team_context (16), test_fetch_board, check_mix (61) and check_role (36) pass. It left one question open, whether another place takes a bye for a started game: `waiverWeekInfo` keeps the two apart, and nothing else asks. Sections 9 and 10 (rookies,
  the tests themselves) wait for Fable. It also read the redraft branch and would hold it until after Week 18.
- **Fable's review of the Dec 24 day (that afternoon; D24-01 to D24-14): keep everything live, reword five lines.** It read the plans, code and printouts, without the data. Each point was checked first.
  - **Reworded:** the two What's New entries said 2022–2025 were seasons the change "had never seen" (the fits hadn't, the ideas had); the 3 more close calls in 1,000 now come with "too few to lean on" and 2026's miss; the usage forecast was graded on kickoff numbers moved back, not on real early-week ones; the range drawer says how often a player
    shown under 5 finishes under his floor. One it missed: the report card said the mix's lead "held on weekday numbers too", which is the same simulation, and moving players one by one makes team sums disagree, the very thing the new inputs mend. Cut.
  - **Where the check disagreed:** the record beside odds of 75%+ was already on the Rookies cards. And the stand-in pre-draft odds of the 1999–2010 test didn't flatter the challenger (dec24_day part AA: its margin is −0.0059 with real odds, −0.0056 with stand-ins).
  - **For January:** J60 rescored, J62, J63, and a drafted gate for the shared Year 2–3 update (y2_shared/PLAN.md on the notes branch), after M's.
- **Library versions are named (Dec 24; `scripts/requirements.txt`, tests/site/check_pins.py).** Every job took the newest pandas, numpy and scikit-learn of the day. That morning's was scikit-learn 1.10, where the rookie odds' setting (`C`) is marked for
  removal in 1.14. Pinned to last night's run's versions; the rookie odds are the same on them as on the older set (2,784 numbers). Move one on purpose: change the file, compare both versions.
- **Draft Board: the draft list as cards or rows (Jan 1 2027, `board-look`, not live; goes in with the switch to 2.0).** The list has a tab of its own at every width ("Draft list | Picks | Players | Odds") and a first visit opens on it, as cards and in the draft list's order (it was the market's order, under the picks on a computer); tab, look and order are
  remembered. **Cards** are the Prospects page's: tier, the six marks of his best two of Years 1–3, projected points, the pick he has now. **Rows** have four numbers: career odds and B2S odds at his position's mark, in the Prospects page's colors (`HEAT3` is its `heat`), projected B2S, and the chance he's there at your next pick; on a phone the pick stands beside
  the tier. A tap opens a man in either look: both bars, trade value, where the market (on draft night: real drafts) has him, where he's projected to go, "Make him a target", "Find on Picks". Over the list: "Take next", your next pick (`turnSay`), your targets as buttons. What didn't load is said over the list (`dlWarn`), no longer inside the folded note. `put` draws a
  part again only when its words changed, so a live draft doesn't close an open menu. Nothing in how the list is worked out changed. check_draft_list.mjs part 8 holds the two looks to the same numbers, and the bars to the Prospects page's own (81 men); it taps with its own mouse, since the hub shows the page 10% larger on a computer and Playwright's click lands beside it.
  - **Fable's check of it (Jan 1 2027, 16f8bab8): ready, two points to settle first and twelve small ones, all right and all taken.** A quarterback's row shows his card's "if he does" points with a star (it had the file's middle guess, which no card shows). What the page before this one saved no longer keeps the draft list away: it opened on the market's order and saved that with every other choice, so a saved "market" without a saved look starts on the list; anybody who wants the market's order picks it once more. **A pick that comes in on its own no longer moves the man being read** (`refresh`): the page scrolls with him, in the hub too; at the top of the list it stays put. An older odds file without the bars says so; with no odds file the second line no longer gives the wrong reason; a missing mark can't stop the page. "B2S" is spelled out in the note. A tap on an opened man's facts leaves him open. The colour behind the points is N356. The "drafted" look inside the list is gone: the list only holds men who are still there. On the smallest phones a long name keeps to whole words.
  - **Fable's second check (Jan 1 2027, 692e87a5): ready.** Two small things taken: in Rows, ordered by projected points, a line over the list says how the quarterbacks are ranked; and the page scrolls with the man being read only when something moved. (It said the hub's half of `refresh` has no test. It has: check_draft_list's part named "check 45" runs inside the hub at 390 and 1280.)
- **Profile Buckets as cards (Jan 1 2027, `bucket-cards`, not live; goes in with the switch to 2.0).** The table of tiers is gone at every width; each tier is a card in the look of the Prospects page: its name, "9 of 21 hit", the odds it stands for, the share of its finished classes at six marks (`MF.own(…, 'b2m')`, the tiers' own event first: his best two of Years 1–3 on 2.0, a season at each mark on the old numbers), and the newest class by name. A tap opens it: the other six marks, the three best, the classes too young to count, and what those have done so far. No number is new: all come from `wrmTierStats`, as the popup's and the card's do.
  - Gone with the table: Compact, the second search box (it searched tiers and one position; the one box left finds everybody), the Hit / Starter / Bust bar (the six marks say it), "1 in '25" chips (the names say it), the repeater columns and the QB's Years 1–3 pair (on 2.0 the tiers' own event is Years 1–3). The tier's popup keeps its sorting, types and shares. Classes and Compare are as they were.
  - The draft years are on one button; its two menus are drawn again only when they'd differ, so an open one stays. Fewer than 15 finished players: said beside the odds (N113). "How this works" at the foot has the inputs, the counting rules, and the record against draft order.
  - check_buckets.mjs part 18 works out every number on every card again from the files, closed and open, on both sets of numbers (216 looks each), and presses a number, "All" and a name on each position.
  - A box inside a white panel: New layout flattens a `rounded-xl` one (tidy-frames.css line 23), so the search box and its list carry `rounded-lg` and take their corners from the page.
  - **Fable's check of it (Jan 1 2027, 42e2fdd3): two things to fix first and ten small ones, eleven taken.** "How this works" counted the 11 backs who have no odds, and now counts the men in a tier and names the rest. Words left selected on the page stopped every card's button; only words selected on that card do now. A tier with nobody in the chosen years says so and has no "All 0 players" button. A redraw keeps the keyboard's place and leaves the "no odds yet" list open. One class is "The class of 2027 only". A test now taps a number and reads the names it lists against the count.
  - *Left:* on the old numbers a quarterback's card counts a hit in any year, while the six marks beside it are Years 1–3. With 2.0 the two are the same event, and the cards only go live with 2.0.
- **Draft Board: the Draft list sort (Dec 24; LIVE that evening on the owner's word, labeled "In testing". It was to wait for Week 18 and J65's rule; asked whether to merge it to main ahead of the January test, the owner said "Yes". The 2024 rule still runs in January and can take the sort away through the data file).** Best available gets a fourth sort beside Market, Hit odds and Proj best 2 yrs. `dlRow` reads the league's lineup and scoring off Sleeper and finds its row in `data/draft-list.json`
  (504 settings, N230); `dlRank` values every rookie of the class at his place in the board's own order (N229), drafted ones too, so a place never moves as picks are made; "Take next" is the top name left, targets included. No odds: his market place exactly, the others sorted into the places left (N231). "mkt N" beside a place is the market place it was worked out from, the whole class counted (until Dec 24 it was his rank among those left, so the two numbers drifted apart as picks were made). January's outcome and an off switch for each kind of league come from the file (`dlOff`). Veterans get no place. No file, or the 2024 class: the market order,
  and the note says why. Ghost picks, odds and the next-pick panel stay on the market. The rows' "% hit" is still the live model's; the list uses the 2.0 odds it was tested on. tests/site/check_draft_list.mjs, check_draft_list_maths.mjs, tests/proj/test_draft_list.py. The board's market isn't the lab's (today's values, or an estimate, against real rookie
  drafts).
- **No league is built in (Dec 30 2026; live that day, b428025d).** Told that the public code held their league names, ids and username, the owner said: "I'd prefer if they were taken out. Would it just load a generic league page? Or what?"
  - **A browser with no league** (`NO_LEAGUE`, N293): every general page works on standard settings (12 teams, superflex, 1 point a catch), the top says "No league added", and the pages about a league say how to add one. Sleeper isn't asked about any league. Nobody is a free agent there (`isFree` needs a team in): the waiver list is empty and says to add a league, Value movers lists everybody and has no My team or Free agents button, and Trade Chart has no owner filter (one left on goes back to All). The Draft Board shows its title and how to add one, no empty boxes (`data-bare`).
  - **A browser that has leagues keeps them.** Every sync has always written the whole list to the browser, so the owner's own devices don't change. One that lost its storage no longer gets them back by itself: that is what the link is for.
  - **Three ways in:** + League by Sleeper username (`leaguesOfName`: this season's NFL leagues, dynasty first; "add all" takes dynasty and keeper leagues), or by ID as before; `?me=<username>` in the address does the same on opening; and **"Copy a link to my leagues"** (`myLink`, `?my=`), which carries each league's ID, username, draft order, lottery and QB
    setting. Opened on a browser that has them all, neither asks Sleeper anything more. The link shows which teams are yours, so the window says to keep it to yourself, and once the leagues are in it leaves the address bar (it stays when some didn't load or nothing can be saved). "Bookmark my leagues" puts it back there until the next load, for a bookmark or an icon on the home screen: a phone's browser can forget what was saved (League C, above), and a bookmark made without the link brings nothing back. Opened on a browser that has leagues of its own, either only offers the new ones, in the + League window: the link could be somebody else's.
  - **House rules** (League B's quotas and lottery, League C's bracket, League A's Max PF order) go by a short code of the league ID (`lgCode`, `HOUSE`), so they work on any device and the page names no league. It is no lock: a season's worth of possible IDs could be tried in hours (Fable), and the five coded ones were public before. So no new season's code goes in ("League rules by ID"); the link carries a renewed league's earlier IDs.
  - **The jobs that open the owner's leagues** (the weekly prediction log, the trade log's seeds, two lab workflows, five backtests) read the same link from the Actions secret `MY_LEAGUES`, or `~/.dtc_my_leagues` on a computer (scripts/my_leagues.mjs and .py). Without it the prediction log writes its file with a note and ends red. It takes long numbers and the link out of every message it writes, whatever ends it, and on GitHub, whose logs are public, its page check prints where and what it found, not the words around it.
  - **What a visitor of before still has:** a browser that had opened the site without a league of its own saved League A, with no team as theirs. It stays there until they remove it. Old commits have everything (above). A KeepTradeCut list somebody once pasted in by hand isn't read any more (its name in the browser had the league's nickname in it); it only ever stood in when ktc.json didn't load.
  - **Gemini on 48f70510 (Dec 30): not yet, three blocking points and four small ones, all right and all taken.** (1) With no league every NFL player was a "free agent" on the waiver list, in Value movers and on "+ Calc" from Profile Buckets. (2) Removing the last league left its teams and picks on an open Draft Board. (3) check_paths.mjs still wrote to the old KeepTradeCut key and waited for a built-in league. Small: the League tab had no "Add your league" with the tidy layout off; the Draft Board's empty boxes; Trade Chart's filter left on out of sight; `?me=` giving a name to a league saved without one showed only after a reload.
  - **Fable on 48f70510 (Dec 30): fix first, one blocking point besides Gemini's, all taken with the small ones.** The weekly log opened the page with the link in the address, outside any catch; had the page not loaded, Playwright's error would have printed it in a public log (GitHub hides the secret's own text only). Everything that ends that run goes through `noId` now; check_own_leagues K shows the old one leaking in three ways and the new one in none. Small: the open league stays open when it renews; the code is no lock; the link left in the address bar; a link opened where there are leagues; the page check's words in a public log; "My team" and "Free agents" on Stats and "sync a league" with none to sync; a stale line in lab59's plan.
  - **Gemini on 12f104f7 (Dec 30): confirmed, no blocking point, six small ones, taken but for one.** The Finder's "Sync league rosters"; Schedule Edge's words while a league loads; Stats' filter count after the last league goes; a link that half loaded and was opened again read as somebody else's (the tab remembers it now: below); an old link where the new year was added by itself (`lgHave` reads `prevId`); the bookmark's address follows the list. Left: the leagues a link offered are still listed when the window is opened again on the same visit, which also saves somebody who closed it by mistake.
  - **Fable on 12f104f7 (Dec 30): ready, seven small points.** Three were Gemini's too and in 58db8df9 already (the Finder's words; a league taken out leaves the bookmark's address; a half-loaded link). Taken after: a link with both years of one league gives the new year its own draft order, lottery and QB setting, not the old one's
    (`fresh` in `addLeagues`; the copy of the old year kept by hand still doesn't come across); what an error quotes is left out of the weekly log's output, since it can be a piece of what was being read, a league's name in it (`noId`); the log's page check is run on a stand-in page with a made-up team's name beside a bad value,
    where it only matched the source before; and the Draft Board moved to a league that doesn't load has a check. Left on purpose: offered leagues aren't offered again after a reload (the link itself does that).
  - **Gemini on 6a078b61 (Dec 30): fix first, one blocking point, three small; all true, all fixed.** `more=1`, put in the address after a half-loaded link so the rest would come in by itself, let that address add its leagues to anybody's list when it was passed on. The page remembers it in the tab now (`half`, sessionStorage), not in the address.
    Small: the bookmark's address follows every save, so a renewal or a draft order changed after "Bookmark my leagues" is in it (`LG_BAR` in `saveLeaguesToStorage`); a league three seasons long keeps its earliest ID when two of its years are in one link; `lgHave` finds nothing for an empty ID.
  - **Gemini confirmed 4442f285 and Fable found it ready (Dec 30); four small points, taken.** Two years of one league in a link are one row before anything is added or offered (`lgNewest`, in place of `fresh`): offered and added one at a time, the new year took the old one's settings. The tab's memory of a half-loaded link is only kept once some of it is in,
    and goes when the page is opened without that link. On My Players, last season's copy of a league open beside its new year is in the list, with its year. Known: the weekly log hides what an error puts in double quotes only. And an address written by hand with both `?my=` and `?me=`, with one league in both, offers that league twice; nothing on the site makes such an address.
  - **The phone layout check found two things in the + League window (Dec 30):** the fold "Or add one by its league ID or link" was 16px tall under a thumb (44 now), and at 360 the hint "Sleeper username" lost its last 2px ("Username" now, under a label that says whose).
  - Tests: check_own_leagues.mjs (115 checks: no league at 1280 and 390 on every tab and every part of Scout; by username; both links, broken, half gone, with Sleeper down, renewed; a browser with leagues as it was; house rules by code; somebody else's link; the open league renewed; the last league removed, also with the Draft Board open; the Draft Board on its own; no Sleeper-sized number in a public file; the two readers of the link; the weekly log's messages). check_new_year B, check_trades; check_cheat B, check_sync N, check_outside B, check_paths K and check_moments expect the new words.
    Every tab's text on the made-up league is letter for letter, and in place and size, what it was before (12,639 lines at 1280, 8,134 at 390; none differ).
  - **Where I'd look hardest for my own error:** (1) a league the owner has on one device only and not in the link they save. (2) A username that is in leagues of other sports or best ball: best-ball leagues are listed with the rest. (3) The prediction log's L1 to L4 are the link's order: a link copied from a browser with another order would swap them, and the grading goes by L number. The file has each league's format, so a swap shows.
- **Trade Calc: what was tested (Dec 29 2026; branch `calc-tested`, live Dec 29 on the owner's push; wording only, no number, call or order changes).** The labs are J73 to J76, scripts/backtests/trade_outlook (PLAN.md to PLAN4.md, out/); J77 (the Finder's other goals, PLAN5.md) and J78 (the partner matcher, PLAN6.md) are done too, neither passed, and the page's words for them are live since Dec 30 (next line). On the page: three report-card lines (`AB_GRADES`, test word `replay`): the Finder's suggestions, the trade card's parts, players for picks; the Finder's every-team list says "Tested on player-only trades" under the two goals that were run (Rebuild, Win-Now), and only on the settings the replay ran: every position, ±5%, every partner, the team's own tag, no close ideas (check_paths part F); the card's heading names the parts with a sign and without one. tests/site/check_calc_tests.mjs holds every figure against the labs' files. **Fable's check (Dec 29):** the result stands, its figures reproduced; eleven wordings fixed: the 18% is the average trade's edge, not a ratio of totals; most of the gain from sending more men is the made-up leagues' free agents (about a third of it with none); every summer has estimated prices; the note only where the replay ran. **Its second pass (Dec 29):** the note's own words say player-only, since both goals also reward moving picks and the replay had none; it goes away at ±3% / ±10%, with one kind of partner or a tag set by hand; the parts line says the 2-year edge was 50% on 1,287 real trades (J76). **Gemini's pass (Dec 29):** no number, call or order changed, the figures match the labs; taken: "most", not "part", of the gain from sending more men is the free agents; the picks line says points over a replacement, that a pick two drafts out plays one of the two seasons, and that at real prices next year's first came out ahead one for one; value showed no sign *in near-even trades*, in the heading's tooltip too; a scale beside the rank correlation.
  - **J77 and J78 (Dec 29; branch `small-fixes`, live Dec 30 on the owner's push; words only).** The goals: the one that fits a team (Win-Now for a contender, Rebuild for a rebuilder) did as well as Closest Value Swaps and no better (−0.01, +0.05 points of % a trade), so the Finder still opens on Closest. Chance at a Hit for a rebuilder, on the 2.0 odds: +0.94% against +0.48% (lead +0.45 [+0.23, +0.68], 8 of 9 summers), and it missed its rule on one count: the partner ends 0.06% down where Closest leaves it 0.22% up. It goes first on the summer of 2024 in January. The page's goal still reads the older odds. The Fit score: +0.016 for contenders (5 of 9 summers), +0.078 for rebuilders (6 of 9, a lean): not shown to pick the partner; the order stays. On the page: two report-card lines, the Fit column's tooltip, the League tab's help. Fable checked both result sections against the files (right; four wording notes on the plans).
  - **Not tested, and it says so or is listed here:** whether the sources agree and pick timing (parts of the card), trades with picks in the Finder, the one-player and one-team Finder, the goal Upgrade Young-Core, the partner filters, the Model read, the size of a trade's move in the playoff odds (its tooltip says so), Ask AI.
  - **A red run says why (tests/site/prices.mjs `errorNotes`):** GitHub shows a job's log only to people signed in, so each failed line is an error note too. The New layout check has been red on GitHub since 3f0bfcc2 (computer half) and passes here.
- **Player card, Stats: every week (Dec 29 2026; branch `card-games`; live Dec 29 on the owner's push; display only).** The owner: "can a players stats page/player card show all of their games, including their byes and games they may have missed due to injury?" and "can the snap% column be slid over next to pts so you can see whether they played". The season table and the Stats tab's game log list every week through the newest one in the file.
  - **The rows (`statsWeeks`, index.html).** Which weeks a team played comes from the season's file (its D/ST rows and players' lines): a team's first week off is its bye, a second one a game that was never played (Buffalo and Cincinnati, Week 17 of 2022). Why a man missed a week comes from `data/stats/missed` (`build_missed.py`, from nflverse's weekly rosters and injury reports). Where the two disagree the season's file wins. A game that is on the schedule with no stats in (a Wednesday run can go ahead without one) reads "Stats not in yet", never a bye; the script reads nflverse's games.csv for that. In a season being played, a team missing from the newest week shows a bye only when the reason file says so.
  - **What it can't say.** 2016 on, the roster's status is that week's; a man who isn't in the file that week reads "Not on the active roster" (it leaves out some reserve lists, and in 2016 nearly every cut and practice-squad man), "Not on a roster" only where the file has him cut. 2002–2015 it is where a man ended the season (76% of the "reserve" rows marked active have a stat line that week), so only the week's active / inactive flag is read: a man who left the file reads "Reserve list" if he ended the season on one and never came back, else "Not on the active roster". 2016–2018 don't tell an inactive man from one who dressed and didn't play ("Did not play"). 1999–2001: byes only. The R, P and E codes have no published key; each was read from players whose case is known (named in the script) and from which code follows which. An injury carries through injured reserve only from a game report in the same absence, so many read "IR" alone.
  - **Columns (`statsLead`):** Snap% right after points, on the card, its Career table and the log. A season with no snap counts keeps it where it was. A TD column was added with it and taken out the same evening, before it was live: the owner found the touchdowns already there (Pa TD, Ru TD, Re TD). A receiver's rushing touchdowns are in his points but in no column, as before.
  - **Not changed:** totals, PPG, games, Role Forecast, colors. Old page against new on 63,915 cells at 1280 (text, color and tip): no difference; the Stats tab's main table too.
  - **Fable's check (Dec 29): fix first, all ten points taken.** Three codes read wrong (R49 is the non-football illness list, RSR is one of 2020's own, R62 the opt-outs), and Tom Brady's 2016 suspension read "Not on a roster". An injury report that can't be fetched now keeps the old file and ends the run red (it had turned every "Out" into "Inactive" in silence). **Second pass (Dec 29): fix first, one point.** RSR (2020, Weeks 1-7) is the COVID list only for a man who wasn't already on a reserve or PUP list; 15 of the 29 men with that code were (Denzel Mims, back from injured reserve), and theirs reads "Reserve list" now.
  - **Gemini's pass (Dec 29, on the live page): one blocking point, right, missed here and by Fable (branch `card-played`; live Dec 29 on the owner's push).** The 2016–2025 stats files list a man only in games he has a stat in (2013–2015 and 2026 list every game he took a snap in, and the older ones follow after Week 18), so 7,824 weeks he was on the field for read "No offensive snaps" or "Did not play" (Brandin Cooks, Week 10 of 2025: half the snaps). The script reads nflverse's snap counts itself now, from 2013 on: `np` "Played 50% of snaps, no stats", `pk` for a fullback whose stats aren't kept here. The snap counts win over the roster file, and an old injury ends when he plays. Not among his games or PPG, as before: his stat lines alone count. Its small points, taken too: a week he was cut between two stints with one team shows no opponent (319 weeks); no "why he missed" line without a reason file; a team with no game yet can't stop the script; the log's opponents spelled and lined up as the card's; the line about rosters through 2016 under the log; and a current player's card has a button for a season he missed whole (Aiyuk 2025, McCarthy 2024). The reason files also gain 283 men with no stat line all season (each has a played-no-stats week). Fable's check (3b8004ea): ready; its own count finds no played week left unmarked, 2013–2026, and every share right. Its open points: no test covers old team codes in the snap counts, the log's opponent spelling or the tooltip's last sentence; five fullback weeks with only a two-point or return score read "no stats" (no card reaches them); Travis Hunter's 2025 says there are no stats above rows that say he played.
  - Tests: check_weeks.mjs, check_missed.py (every code in the script, every year the reading changes, the whole script with each of its six files missing: the old file stays).
  - **Where I'd look hardest for my own error:** (1) the rarer codes: R09 is one row under a name nobody here knows; (2) weeks between two teams: he gets no opponent unless one of them was off; (3) the roster file is one snapshot a week, so a man cut two days before a game can read as his old team's.
- **Draft Board: draft night (J71, Dec 29 2026; live that day).** The owner's first rookie draft starts right after the NFL draft ends (Saturday May 1 2027, 7 pm), before anyone has a market. scripts/backtests/draft_night: plan, four looks, results; scripts/backtests/draft_list_v2 (J72, the same day): the usual list and the evening again, on real rookie prices. Until that Saturday only two things show: the "there at" line, and the usual list's record in its note, now at real prices.
  - **What it does.** From the draft's last day to three days after (`near`, N269) the rookies' order starts from an estimate: his NFL pick, his place in the experts' last order from before the draft ended, his position (`nightOrder`, N266). Real drafts, also those under way, are mixed in as they come (`placeAll`; J72 step 4). A man the file doesn't list counts as passed over only once three drafts are finished, on any day (live until then: one was enough). Until three of the format are finished (`night`) the list is half that price and half our value (N267); with one QB a man also slides as the room passes him (`slid`, N268). Then the usual weights (three quarters, N229) are back by themselves. Ghost picks, odds and "likely there" go by the same estimate that evening. The row says "est N" where it says "mkt N" otherwise, and the note says which NFL rounds are real, how many picks were typed, who has no pick in the file, how many real drafts are mixed in and how old the experts' order is.
  - **His NFL pick:** by draft-picks.js since Dec 30, the same rule as Prospects ("Draft night: the real picks" below): a real pick typed there, the draft file's, a what-if typed there, the big board's. Before, a what-if beat the file.
  - **The file:** `data/draft-night.json`, written by `scripts/drafts/draft_night.py` in rookie-adp.yml from April 25. That workflow reads the real drafts every half hour from 3 pm to midnight Central on the draft's last day (GitHub can start a job an hour late: press Run workflow at 6:30). Anything wrong with the experts' file leaves the one already written. Run the workflow by hand in mid-April for the rehearsal.
  - **"NN% there at 1.05"** (every day, not only that evening): on the Draft list each man's chance to be there at the highlighted team's next pick, or the one after when it's up now, and the same in "Take next". The Odds view's own number (`lasts`).
  - **How sure (J72; J71's +4% and +19% are withdrawn, its wrong prices were random ones and Fable's check found the figure moved with the seed).** Against a room that already knows the real prices (no room does that evening, so a hard test), classes 2011-2023: superflex +1.5%, ahead in 4 of 13 (drafting by the estimate alone −1.3%); one QB −2.8%, 6 of 13 (−21.7%). Over 2021-2023, the only classes with the page's own estimate: −4.5% and −23.0% (the estimate alone −26.0% and −30.3%). So behind more often than ahead, better than the estimate alone, and too wide to call. Our model with no price at all: +0.2% and +0.3%, median class −7 and −6. What the list has shown is on real prices: +7.9% over the market in superflex (11 of 13) and +6.3% in one QB (8 of 13). Its lead over our model alone (+7, +6) isn't proven.
  - **What was tried to beat the usual list and didn't pass (J72, 14 looks):** half and half, a curve for each position, a fit on top, looking a pick ahead, our model alone. Half and half is January's challenger in one QB (`draft_list_v2/locked_2024_v2.csv`, scored once by `jan_oneqb.py`; the sign of 2024 decides). A flat number for each position by league (J71) didn't pass either, so the premium and superflex count through our half, and through which market is read.
  - **Rookie prices for 2011-2018** come from MyFantasyLeague's public averages (`draft_list_v2/orders.csv`); the stand-in the list was first tested on was 9 places off over the first 36. After any `draft_list/lab.py --build`, run `draft_list_v2/record.py` again: it writes the record the note shows (out/record.txt has it by class). The note's line on the classes of 2005-2010 (+3.6% superflex, +0.7% one QB, no better than with his NFL pick) is off beside a record at real prices: old stand-in prices, and before the 2011 floor. The figures stay in the file.
  - **Built Dec 30 (branch `draft-live`, NOT LIVE):** the list's odds were on projected picks until the model ran again. They follow the real picks now (`dlOdds`; next entry). Still owed (JANUARY_PROCESS section 17): the picks arriving by themselves, and the rehearsal on a phone.
  - Tests: check_draft_night.mjs, check_draft_night_file.py, check_draft_list_maths.mjs section 9 (the page's maths against the lab's cases).
  - **Where I'd look hardest for my own error:** (1) one QB's price is fitted on whole-summer drafts, not on the first three days: too few of those. (2) The experts' file is from Friday, so it can't know Rounds 4 to 7; the QB's own slope is what corrects it. (3) A picks file saved in the middle of Round 7 reads as finished, so the last few men of that round stand as undrafted; they're past any rookie draft's first three rounds. (4) A league's rookies-and-veterans pool: veterans keep their market place, never tested.
- **Draft night: the real picks, live and typed on Prospects (Dec 30 2026; branch `draft-live`, NOT LIVE).** The owner: "Can I have the option of updating player draft picks as the draft goes on?" and "I'd need prospect information immediately". A pick typed on Prospects moves his odds, tier, projection and place on both lists there, and on the Draft Board's draft list, at once. Nothing is fit in the browser and no number changes until a pick does.
  - **The box** (`#dq`, both lists; shut until opened). Type part of a name, tap him, and his pick is the next number; or change the number. It keeps the last picks with an Undo each, asks before two men share a number, and says what it did. "I'm entering every pick" means whoever isn't typed yet is still there, so a man whose expected pick has passed counts as going next. Without it a typed pick moves nobody else, except receivers, whose model counts how many went before them. The pick button on a row does the same ("He really went here", "Undrafted", Reset).
  - **Whose pick counts (draft-picks.js, both pages):** a real pick you typed; the draft file (`draft_latest.json`); the live list; a what-if you typed; the big board. The draft is over, and whoever isn't in went undrafted, once one of three says so: a settled file (`whole`: Round 7 is in and update-ktc.mjs's next run found nothing added; a file from before that was written counts with a Round 7 pick), a live list with every pick, or you ("The draft is over", offered while "I'm entering every pick" is on and once Round 7 is in the file or on the live list: until Dec 30 it wasn't there for somebody who only followed the live list, whose draft then never ended if the page's last rows didn't come). Before that a file is partway: whoever it lacks keeps his number, or goes next once that has passed. An undrafted man leaves the 2.0 list (its model has only seen drafted men; the line under the list names him) and keeps his market place on the draft list. Saved in this browser only, for this class: `{ season, picks, made, all, over }`. What isn't a pick (0, a fraction, text) is dropped when it's read.
  - **One man a number, and two copies of the page:** the box and both row editors refuse a real pick you already gave somebody else, or that the draft file has for a man on our lists, and say whose it is (if the file is wrong, its man is entered where he really went first). **The live list never refuses you** (Gemini, Dec 30): the number is your man's, whoever it had there gives it up, and the box says so. He's back on the board's number, or next if that has passed; with the draft over he stays where the list had him, so nobody is "undrafted" because of what was typed for somebody else. One exception: a list with every pick in it that has your man at another number adds up as it is, so both stand and the clash is said. Every change is made on what the browser holds at that moment, and a copy of the page with a row open takes in what the other one saves without closing the row. (Fable's two blockers on 9f8eed54: a tab with a row open wrote its old copy over the picks entered in another, and a row could be given a number somebody had.)
  - **The live picks (draft-feed.js, N292):** Wikipedia's page for the draft, read by the page itself through Wikipedia's own API, every minute at most (every 15 once all the picks are in, for corrections), from half an hour before the first pick to four days after the last, only while a page is on screen; Prospects and the Draft Board share one clock and one copy. First a small question (has the page changed?), then the page. Off by one tick in the box. Credit and link stand beside it (CC BY-SA). Why Wikipedia: ESPN's terms don't let a program read its feed (JANUARY_PROCESS section 17). It is never the only way in: typing works without it.
    - What it does with a page that isn't right: a list with holes counts only up to the first hole for who's "still there"; a version that lost more than three picks isn't taken; a refusal waits five minutes and says so; 15 quiet minutes are said, except between the days; men it has that our lists don't are named, so a different spelling is seen.
    - Tried on the 35 saved versions of April 2026's page (April 23-25): all 80 of our 80 picks matched, a fullback there who's a tight end here included, and nobody else at our positions but one back our lists didn't have. **Untested: the 2027 page itself.** It exists, with no pick rows yet, so its template has to be looked at in April (section 17), and the phone rehearsal comes before that.
    - **Fable on the live picks (568a240f, Dec 30): fix first, one fault and nine small points; all taken.** A row that broke late in Round 7, or rows cut off the end, made the list look whole, and a whole list ends the draft: everyone not on it went undrafted. Now a broken row is skipped and the ones after it are still read, and a list counts as whole only with no broken row and no fewer rows than it has ever had. Small: a note
      inside a number was read as part of it; up to three names blanked on the page stay as they were (one gone at pick 9 had put everyone past 49 back to "still there"); a browser that won't save asked every ten seconds; one page's five-minute wait after a refusal is every page's; Wikipedia's "busy" answer is asked again after a minute; Escape in a row could give a man back a number somebody else had been given since.
    - **Gemini on the live picks (1831af35, Dec 30): not yet, four blocking points and five small ones, all right and all taken.** (1) A man typed under our spelling and the same man on the live list under another (Cam, Cameron) took two places among the receivers, and a wrong man at a number couldn't be typed over: "One man a number" above. (2) "The draft is over" couldn't be reached with the live list alone. (3) The Draft Board's rows still showed the odds from before the draft beside a real pick: "The Draft Board's rows" below. (4) Clear while the row of a man no board lists was open left the 2.0 list frozen.
      Small: a small letter or note after a name (`<sup>`, `<small>`) was read as part of it; an ask stamped by a clock that was ahead stopped the asking until that time came; "busy" on the first ask was shown as "can't be read"; pick 1 missing with others in read "none yet"; Reset on the live board left the typed number in the open editor. A whole draft now has at least 250 rows, not 224 (Fable). Found by our own new test: the closed box's title says when the live picks want a look (quiet, refused, a name we don't have), also when nothing new has come.
    - **Gemini again, on 62575c8b (Dec 30): confirmed, all points closed, two small ones more, taken.** "The draft is over" stayed on screen, unticked, after the file or the whole live list had ended the draft, and ticking "I'm entering every pick" on and off cleared it with Round 7 in; and the draft list's own explanation still said its odds aren't the ones in the rows, which is only so before the first real pick.
    - **Fable on 62575c8b (Dec 30): ready, one narrow point, older than that commit, taken.** A draft file saved partway with one man at a number where the finished live list has another: the list's man lost the number and read "undrafted". With the draft over he stays where the list had him now, and if the file's man is one nobody here has, at his position, that is him under another spelling and takes no second place among the receivers.
    - Left as it is: a wrong name put in and later blanked stays until a real one comes, since up to three blanked names are kept. Rows taken off the page for good keep it from counting as whole. The draft then ends when the file says so or by the box's own tick. And the file's "same last pick in two runs" can't tell a finished draft from two runs with no pick between them; the runs are hours apart.
  - **Prospects 2.0 follows the big board by itself, and Rookies 2.0 starts a new season by itself (Dec 31 2026; branch `board-job`, NOT LIVE; in with January's switch, JANUARY_PLAN step 5 item 7).** `scripts/backtests/prospects_v3/refresh_board.py` takes the class from
    the four live board files, works every man out at his new pick with the weights on file (export_fit.py's `work`, no fit) and writes the page's file, the weights' file and the test's answers, all three or none. It stops, and the old files stay, when the four live files aren't one class on one board, a
    name is in a class twice, a position has nobody, or the weights don't give the page's own numbers. While a draft is under way it leaves the rows alone (the page puts the real picks in); once `draft_latest.json` is whole they go in. On today's files nothing moves but 11 blank schools, which it fills in.
    Rookies 2.0: `current.py` used to stop until every rookie's team had played four games, `refresh.py` took a new season for a broken file, and check_rookies_beta wanted Week 15 or later. All three would have stopped the first Tuesday of September 2027. Now run on a made-up class after Weeks 1 to 4.
    Checks: test_refresh_board 5, test_beta_board 6 (two of them already failed on the January branch), check_rookies_refresh 84, check_beta_odds 70. After Week 4 the old and the new `current.py` write the same four files to the byte. check_prospects_beta holds the class on the board to the weights once a board has moved (`MOVED`), and the older classes to
    the lab's file as before. The four draft checks run on a saved board once the class has a real pick (`prices.mjs` `BOARD`, `prices.mjs board`; check_prices.mjs section G). Found on the practice data and mended: two men level on odds and points could swap places when a third man's pick was changed (`beta-odds.js` `move`). **Where I'd look hardest for my own error:** the practice class wears the class of 2023's games, so a kind of row that class didn't have wasn't seen (a rookie traded in Week 1, one cut before it); the real draft file may name a man differently from the boards (the live models' aliases are used, as before);
    and the 2028 boards have never been seen, only a made-up next class.
  - **The Draft Board on Prospects 2.0 all year (Dec 30 2026; branch `board-two`, NOT LIVE; it goes in with January's switch, JANUARY_PLAN step 5).** The owner: "right now, i think the draft board is showing the original prospect model. I want it switched over to show the 2.0 model", then "sounds good"
    to doing it together with every other page, so that the board and the player card never show two numbers for one man. Every row's tier, hit % and projection are Prospects 2.0's, before the draft at the big board's pick and after it at his real one; so are the Hit odds and Proj best 2 yrs sorts and the tier runout. The original's
    files are read for two facts only: the board rank every page shares and who's in the class. **Nobody falls back on the original's odds:** without the 2.0 file nobody has any and the page says so; without the weights that move them, the file's own stay, marked "from before the draft"; a prospect on no mock board is Pending, as before.
    With 2+ NFL games (or a hit season) a man still shows the hub's Year 2-3 odds, one season at the old marks (RB 15+), until the hub switches. A veteran in a league that drafts them has 2.0's while he hasn't played, and none from his fourth year: until now he showed his odds from before his own draft.
    The pick bars still count one season at the old marks (the pick-odds table), and the page says how that differs. Tests: check_draft_night.mjs `PART=rows` (16), check_draft_board.mjs (46). The next bullet is how it stood on `draft-live`.
  - **The Draft Board's rows** (Dec 30, after Gemini). Once this class has one real pick (the file, the live list or typed), a rookie's row there shows the 2.0 Beta's tier, hit odds and projection at the pick he has now, the ones the draft list uses, with its own marks (RB 14+) and the words beside them; no pick, no odds ("Went undrafted"). Two NFL games in, his Year 2-3 odds take over as before. Before the first real pick, or if the 2.0's own weights don't load, nothing there changes. Under the note: how far the live list is, whose it is, and who's on it that nobody here has; and any pick you typed that differs from the real one.
  - **The odds (beta-odds.js):** the 2.0 form worked out again at the new pick from its own weights, `data/prospects-beta-fit.json`, which `prospects_v3/export_fit.py` writes after every `make_beta_json.py`. It checks 324 players of 2024-2027 against the page's file and stops if one is off. The pages check too (`fits`): the class's men, at the file's picks, have to come out at the file's numbers, or the weights aren't used, the file's odds stay and the page says so. The live tab does its own sums, as before; its receivers count the ones taken before them now.
  - **The 171 prospects of 2027 on no mock board** aren't on the 2.0 list. Once one has a pick he joins it (the file's `more`).
  - Tests: check_draft_live.mjs (195 checks: the order of trust, the box, the rows, a file partway and whole, the Draft Board the same, phones, no weights or the wrong ones, two copies at once, taken numbers, the live list on a made-up page in Wikipedia's template with holes, blanked, refused and quiet, the time it takes: 0.2 seconds at most from the first key to the new list), check_draft_night.mjs `PART=rows` (12: the Draft Board's rows before the draft, on the live list, on the file, after two games, and the line under the note), check_beta_odds.mjs (the page's sums against Python's, no browser), check_draft_list_maths.mjs section 9.
  - **Fable read the sums first (Dec 30, 4e5ae98e): ready, with conditions before a page read them,** all met here: a blank or 0 pick came out as a 100% hit; no "undrafted"; two men could share a real pick; receivers off the list have to be counted; and weights from a rebuild on the same board got through.
  - **Where I'd look hardest for my own error:** (1) a name typed one way and filed another: the two pages key names differently, and the tests know the nicknames we know. (2) The Day 3 rule for backs switches on at pick 106 for a real pick and fades in from 90 to 120 for a guess, so a back's odds can jump when a guess is confirmed. (3) On the night the file and the typing can disagree; the typed one wins until Reset, also when it was the typo. The row shows both. (4) The live list is a page anybody can edit, and its template can change by April; a wrong name in it looks like a real pick until somebody corrects it.
  - **A what-if saved before this** moves the 2.0 odds and the draft list too now, not only the board's odds; the draft list's note counts them. "Reset all pick edits" on Prospects takes them back.
- **Draft Board: Players, Odds and what waiting costs (Dec 24; live that day).** Held for after Week 18 at first; the owner, after Gemini's review: "Push when ready". It changes no other page. The owner, that morning: "I like how it greys people out so you can see who is drafted and where the
  value is. I also like the heat map that shows how likely a player will be there. Not sure if that's doable without adp though." It is: a ranked list is enough (scripts/backtests/draft_avail, RESULTS.md). This replaces the unpushed branch
  `still-there` (b2d608d, its N210).
  - **One switch: Picks | Players | Odds** (`viewNow`, `#dbNlSub`; phones add Best left). *Players* (`playersView`): every player a tile in the board's order, grey once drafted with his pick and how far that was from his spot; a yellow ring on
    someone who has slid (N214); a tap opens his card with his chance at each of your picks. *Odds* (`oddsView`): the heat map, rows = players still there, columns = the highlighted team's picks or every pick. A finished draft shows the odds from before pick 1 and outlines where he went. Whoever is under 3% at every pick shown is named in one line above it.
  - **The odds** (`race`, `boardOdds`, N214): a race on the log of his place, given who's gone. No random draws. The same code grades nothing else on the site.
  - **Next-pick panel** (`renderNext`): names with a 40%+ chance to be there, the tier runout as an expected count, and "if you wait" (`waitCost`): how much trade value the best one left at each position loses, on average, between this pick and your next one (in value, not percent: "costs most" goes by value). On phones the last two fold under one line.
  - **Real drafts' averages** (`data/rookie-adp.json`, `scripts/drafts/rookie_adp.py`, N215; workflow `rookie-adp.yml`): the trade log's league list, read every two hours from the end of the NFL draft to May 9, then daily to August. Drafts under way count, because on the Sunday
    the owner's leagues draft next to none are finished. The file holds the class of 2026 (1,220 superflex and 188 1QB drafts), so replays of 2026 go by where players went that spring, not by today's values.
  - **Nicknames that land late** (`keyed`, `KEYED`; found on the preview): name lookups are built from their files, and the hub's nicknames could arrive after them. KC Concepcion then had no tier (live since the Dec 4 switch to the model files) and, new here, no real-draft average, so he
    fell to the bottom of the 2026 board. The lookups are built again when the nicknames come. check_draft_board.mjs has a check.
  - **A player nobody drafts** (found while checking Gemini's review): the averages file leaves him out, and the board kept him at his market spot. Now he counts as passed over by every finished draft (`passed` in `placeAll`), as in the lab, unless a name near his spot at his
    position matches nobody on the board: that may be him, so the nearest player missing from the file keeps his spot (one name, one player). RESULTS.md has the before and after.
  - **Before April:** the workflow has never run on GitHub. Run it once by hand after the NFL draft ends on May 1 (Actions → Rookie draft averages), and check that it finds the trade log's league list for the 2027 leagues.
  - **Where I'd look hardest for my own error:** (1) the site ranks by market value, the test by expert ranks (RESULTS.md, limit 2). (2) The first pick or two from a list alone (limit 1). (3) How fast picks come in on that Sunday (test 5's check). (4) League C's veterans are in the list with the rookies; that was never tested.
- **A league's new year: the picks of a draft still to come, and last season's rosters read as live (Dec 24; live that morning).** Found while looking for what the dynasty side needs in winter.
  - **What was wrong.** Sleeper gives a renewed league a new ID and the new season. The page took the next rookie draft to be the season after the league's (`y0 = season + 1`), so in a renewed league every pick of the draft still to
    come was gone: 0 of 48 in the made-up league, 3.9% of all its value, from every team, the calculator, the Finder and the Draft Board, until the draft was held. The slots went by the new league's 0-0 standings, that is by roster
    number, and the Draft Board called Sleeper's placeholder slot table "Sleeper draft order". And a page still on the old ID kept showing the last rosters of the old season under a green "Live": every trade after the renewal is only in
    the new league.
  - **When.** In 157 renewed public dynasty leagues (Sleeper's API, counts only), 21 had renewed by Dec 31 2025 and 81 more by Jan 15; the rookie draft ended a median of 121 days after the renewal. Three of the owner's four renewed on
    Dec 31 or Jan 1.
  - **Now.** (a) `fetchSleeperLeagueMeta` keeps the league's status and draft ID. Before the draft (`pre_draft`, `drafting`), with players on the rosters, the next draft is the league's own season (`DRAFT_DUE`); from Sept 1 it counts as held (N207).
    (b) The order is last season's finals (the old league's rosters and brackets, by `previous_league_id`; roster numbers stay the same), with the league's usual rule, until the order is set on Sleeper (`draft_order`); then that one, and no
    lottery average. In the sample, the slot table was 1..n by roster number in all 5 leagues with no order set, and right in all 96 finished drafts. (c) While the draft is on, picks already made come off the teams. (d) `rulesOf` finds a
    league's house rules by its ID, its saved entry's earlier IDs (`was`) or last year's ID. (e) Once a league's season is `complete`, your leagues for the next season, then its first two commissioners', are looked through for the one with its ID as `previous_league_id` (nothing in
    the old league points forward: checked on 140 pairs; the first commissioner's list alone had 40 of 40); asked again by a Sync a minute or more later, so a league that renews while the page is open is found; found, a bar on every page and a line on My Players offer the switch (or "Switch all", when other saved leagues are in the same list), which keeps the entry's place, username, QB setting and draft order. + League with the new link does the same.
    A saved league another entry came from (`was`) goes at the next load or save (`notPast`): a second tab still on it wrote it back, and My Players would have counted that team twice. Added back by hand to look at, it stays (`keep`). (f) A
    rookies-only draft that's complete on Sleeper is held, even while the league is still marked as before it.
  - **The rest of the page, until the draft** (the same evening, from reading every page of the same made-up league on the same January day, before and after it renews). The league was in its new season eight months before the NFL is, and
    the page went with it: Scout said "Week 1" and "All healthy" with no usage on any waiver row, the trade card's notes on roles and injuries were gone, and every record read 0-0. Now `scoutSeason` never runs
    ahead of the calendar (before August, last season), and until the draft a league's records, points and Max PF are last season's, marked with its year. A trade, the chart, the rankings, the draft strip and Scout read the same line for line as
    in the old league that day (check_new_year, part L), but for the team types.
  - **Team types do change with the renewal, on purpose.** The old league's go by last season's record; the new one's season has no games, so there the lineup decides, as in any season's first weeks. I had carried the record over until a test on
    real leagues said which is right (scripts/backtests/winter_types on `swarm/dec-updates`, plan filed first): over 414 pairs of seasons of 152 public leagues, January's best lineup went with next season's wins better than the record did (rank
    correlation 0.416 against 0.368, +0.048 [+0.033, +0.063], 5 of 5 seasons), and by dynasty value better still (0.485). Whether every league should switch the day its season is over is January's call (J50).
  - **No schedule, no odds.** Sleeper has no schedule for a league before its draft (every week comes back empty; checked on two). The playoff card then simulated seasons with no games: half the league read 100% and the other half 0%, and the trade
    card's strip with it. `poNoGames`: the card says the schedule isn't posted yet, and the strip stays away.
  - **IR slots by the league's own rule** (`irAlso`, `irTakes`, `irWho`). Scout said an open IR slot was for "a player tagged as out (if Sleeper allows him there)". The league says who may go there: IR and PUP anywhere, Out, Doubtful and suspended
    players where its `reserve_allow_` settings say so. On 157 public leagues with IR slots, all 124 Out players in one were in the 104 leagues that allow it. Scout's line and tags and My Players use it.
  - **The weekly trade-card log follows a renewed league** (R43; `moveOver` in scripts/log/card_log.mjs, called by page_log.mjs). It opens the four built-in IDs and looks back 14 days, so from the day a league renewed it would have read a finished league and missed every trade of the winter for good.
    It moves over the way the page's button does; the entry's `season` says which league it read. The page check at its end opens My Players and Weather too now.
  - **No number moves for a league that hasn't renewed.** Team values, slots and picks in the made-up league are the same to the digit before and after the change, and the same in the old league and its renewal before the draft.
  - **Checks:** tests/site/check_new_year.mjs, 124; 76 planted bugs, all caught (these counts hold the next write-up's checks too). Tried privately on real Sleeper answers: two public leagues that renewed last winter and never drafted (every pick with the team Sleeper has it with, last season's order), and the
    owner's four leagues of last season, each found and switched to this season's. And a rehearsal on the owner's four leagues as they'll be the day after they renew (real players, picks, owners and house rules; 0-0, before the draft): offered, switched,
    and every one of the 60 teams with the same value, slots and picks, all 240 picks of the 2027 drafts among them. On the live page those 240 were gone and the owner's team read 11 to 15% lower in three of the four.
  - **Where I'd look hardest for my own error:** (1) No dynasty league here has renewed yet this winter. The shape is from last winter's: two renewed leagues that never drafted and 140 old and new pairs. Two public leagues of another kind had renewed for 2027 by
    Dec 24, and both were found, offered and switched on Sleeper's live answers. When the first of the owner's renews, look at it on the page the same day. (2) A league that drafts away from Sleeper keeps its picks on the page until Sept 1 (its rookies would be on rosters and its picks too). (3) A snake rookie draft (3 of 92 rookies-only drafts) is still
    priced as linear, as before. Gemini's note that a pick already made could come off the wrong team there doesn't hold: in 26 real snake drafts (3,222 picks after round 1, 7 drafts with a third-round reversal) Sleeper's `draft_slot` is the team's column every time, which is what `gone` reads. (4) `drafting`: whether Sleeper puts a drafted player on the roster at once or at the end isn't known, so a team can be short a player for the days a slow draft takes.
- **How it works said "undefined →" beside Weather, live since Dec 23, 10 p.m. (Dec 24; live that morning).** The button takes its tab's name from `AB_TAB`, which never got the new tab. It sits in a closed fold, and every page check reads the text on
  screen, which leaves closed folds out; the weekly log's own page check reads every text node, and a run of it by hand (before changing it) said so. Both new tabs have their names now. My Players had its line there and no rule, so it never showed: it has one, and so do Roster room and a league that renews.
  - **Checks:** check_site reads every section of How it works with its folds, and wants a rule for every line and a line for every rule; check_moments reads inside every closed fold on every tab, at every moment (it failed on the page before, on that one place only).
- **Winter, checked against last winter's own price lists (Dec 24; live that morning).** Two public archives keep what the price sites served last winter: KeepTradeCut's list every week (Dec 2025 to now) and FantasyCalc's answer
  three times a day (Feb 1 to May 4 2026), the same answer this page reads. Neither is in the repo. Three things in them the page wasn't ready for:
  - **The coming rookies are on both lists from mid-February.** Both added all of the 2026 class between Feb 10 and 18 (45 names on KTC, the first at 6,354; FantasyCalc on Feb 17 or 18), with Sleeper IDs, two months before the NFL draft.
    J48 had this down for late April. Until a league's own draft nobody has them, so they'd have been the best free agents in every league: first on Waivers, in what an open roster spot is worth on the trade card (`topFreeAgents`), and in the
    waiver level that fills an empty starting spot (`waiverLevel`). `isFree` replaces "not on a roster" in each: a player whose rookie year is the next draft's isn't free (`notYet`). The year is Sleeper's own (`rookie_year`, a 5th column in
    data/sleeper-names.json for anyone with no season behind him, from the next daily run); without one, our own board of the coming class, by name. The chart and the player card call him a 2027 rookie, he gets no buy or sell tag, Roster
    room's last spot leaves him out (each pick is a rookie there already), and My Players goes league by league. After the league's draft, one nobody took is a free agent.
  - **Win Now is next season's by Feb 1, injuries included.** On Feb 1 2026 FantasyCalc had Malik Nabers, out since September, at 5,601, and its order was already May's (rank correlation 0.95). The page leaves players on injury lists or in IR
    slots out of Win Now, team types, the timeline's Now and the trade card's This season. In winter that says nothing: of the players on a reserve list in Week 18 last season, 33 had a Win Now value on Feb 1, 11.8% of all of it, Patrick
    Mahomes (7,837) first. `longOut` stops once the season's 18 weeks are played (`seasonDone`, N208) and starts again in August, with the new season's lists.
  - **"Now" on the Team timeline** is the season those values are for, so its columns say In 1 year and In 2 years, not 2027 and 2028, which were a year off from February on.
  - Fine as they were: KTC kept Early, Mid and Late picks of the 2026 draft until September, then listed them slot by slot ("2026 Pick 1.03", a form the page reads) for two weeks; the 2029 picks came in by Sept 22.
  - **Where I'd look hardest for my own error:** (1) I haven't seen January: when FantasyCalc's values turn between the season's end and Feb 1 isn't known. Before they do, an injured player's value is close to 0 either way. (2) Whether Sleeper gives a
    prospect his rookie year in February isn't known either; 42 of last year's 45 have it today, and our board knows 38 by name. One that neither knows would read as a free agent. (3) A veteran with a prospect's name and position is told apart
    by his years in the league, so not without the names file.
- **Roster room for the next rookie draft (Dec 24; live that morning).** League → Draft & Picks, between Pick ownership and the timeline (`rosterRoom`, `renderRoom`). In spring a team has its players plus a rookie for each pick,
  and the same spots: somebody has to go. The card says how many each team is over and which of the players it would let go are good enough to be missed.
  - **What counts.** Everyone on the roster, IR and taxi too (IR spots are gone once players are healthy in spring); not kickers and defenses, nor the spots they start in. A taxi spot counts if the team has someone who may sit there: its
    rookies, and players within `taxi_years`. Sleeper doesn't document that setting; on 153 public dynasty leagues with a taxi squad (counts only) the most years of experience on it was at most the setting in 151 of them, and 0 meant anyone. Years of
    experience are aged to next season by the draft years in the model files, so it doesn't matter when Sleeper turns them over.
  - **What it costs a team.** The first version added up the trade value of everyone past the limit: up to 17,000 a team in the owner's four leagues. That's mostly players no better than free agents. Now only what's above the league's last spot
    counts: with 240 spots in all, the 240th best player or pick, free agents included. By that, 20 of the 60 teams lose anyone at all. No hand-set number.
  - **Checks:** tests/site/check_room.mjs, 43; 25 planted bugs, all caught. Looked at privately on the owner's four leagues; a second count in Python gave the same players, rookies, taxi room and overs for all 60 teams.
  - **Where I'd look hardest for my own error:** (1) Rookies count at their pick's price; by the draft they'll have their own. (2) Teams don't cut in order of trade value. (3) A league that adds bench spots for next season changes everything on
    the card; it reads this season's until the league renews. (4) In a league that drafts from everyone (League C), a pick can bring a veteran, which doesn't change the count.
- **Every number on League, Trade Calc and Trade Chart against Sleeper (Dec 24; branch `check-dec24`; live that afternoon).** Owner: "Check every number on the League, Trade Calc and Trade Chart tabs against
  Sleeper for all four of my leagues. Fix bugs only". The page was opened on the four leagues' real answers and about 140,000 of its numbers, and 24,000 trade-card roster lines, were worked out again in separate Python from Sleeper's, KeepTradeCut's and FantasyCalc's own files.
  Rosters, records, points, Max PF, picks owned, every price, rank, total, grade, title chance and age were right. No model, weight or price changed. What was wrong:
  - **The projected draft order ignored the playoffs' results** (`playoffRun`). League C had 1.01 on a team that had lost its Toilet Bowl game (1.03 at best), with the right two teams on the Title odds card beside it. In Leagues A, B and D
    the whole playoff field stood worst record first. All 9 drafts those three have held after a season on Sleeper went in the order the teams were knocked out, champion last. On their 60 picks the old rule missed by 1.9 on average; with round 1 in
    it's 0.8, with every result 0.4 (scripts/backtests/draft_order). On 273 other public dynasty leagues of the same managers
    (never looked at before; 1,654 picks) it's 0.32 against 1.30, closer in 249 and further in 6. Nothing changes before the first result, and an order set on Sleeper still wins. The brackets are asked for once, with the teams, and Matchups reads the same answer;
    if they don't come the page says so, and a later try works the order out again (check_paths part M caught the first version leaving the old order up). For A, B and D it's read off drafts, not a rules sheet. The owner, Dec 24: A,
    "i think that's how it goes"; B "has the weighted lottery depending on how you placed" (the bottom ten, as before; picks 11 to 16 by record and 17 to 24 as they went out, all three years); D, "not sure". D's three drafts leave no doubt:
    every year the six that missed the playoffs picked 1 to 6, worst record first, round 1's losers 7 and 8, round 2's 9 and 10, the runner-up 11, the champion 12. To take it back for those three, delete `if (po) inn.sort(byRun(po));`.
  - **The trade card's cuts** (`net`, `noValue`, `freeCuts`). A man sent from IR or the taxi squad counted as opening an active spot, and players nobody has a value for, spare kickers and spare defenses were never offered as the cut. On 12,000 sides of random
    near-even trades 2,633 cut or spot lines were wrong, now none; the call changed on 541 (4.5%). Scout's likely drop is the same helper and moves with it (scripts/backtests/roster_cuts). A spare defense or kicker goes first: the owner said yes, Dec 24.
  - **Small ones:** Roster (n) left out everyone with no value; Trade History's Trades column counted graded trades only and didn't say so; the best-fit sweep graded the step equal to Blend's Auto value on the two sources' own strengths (League C read
    ×0.50, it's about ×0.30; no grade uses it today); the sell card's PPG is full PPR and didn't say so in a half-PPR league; "Start 7" in leagues that start nine; a balance chip could offer a draft slot already in the deal, and didn't put a team's own future first forward when the other side sent one like it; and the card's "missed 7 of CHI's 14 games" counted every week without an
    offensive snap (all the stats file knows), wrong for 10 of the 68 players it was said of and 1 of 9 "hasn't played since": backups who dressed for special teams. It says "no offensive snaps" now (68 of 68 and 9 of 9 right by Sleeper's snap counts). The chart's career badges ("7× 20+") didn't say a quarterback's PPG is with 6-point passing TDs. Ask AI's text said
    FantasyCalc's numbers were converted to KTC's scale and printed FantasyCalc's own (a player at 4,349 and 2,146 reads as a big disagreement and isn't one), and left the kicker and defense out of the lineup.
    Under See the math a capped score showed only the cap, so the points above it didn't add up (5 of 320); it shows both now.
  - **Looked at, not changed.** The card still counts this season's lineup after a league's trade deadline (the owner's call, filed before). Teams out in the same round pick by worst record or by their placement game: a coin flip (133 of 272 pairs in the other
    leagues), so worst record stays. The career badges' counts come from the prospect files and weren't touched: scored their way (6-point passing TDs, 2 off for an
    interception), 218 of 231 equal Sleeper's season totals and 13 are one season apart, each a season right at the line (those files count games with a stat, Sleeper games dressed). League B's second round followed Sleeper's bracket, not a re-seeding, for the fourth season of four (`playoff_seed_type`; the January item on the season simulation).
  - Checks: `check_order_cuts.mjs` (new, 60; 38 fail on the page before). `moments.mjs` now says `post_season` in the playoff weeks, as Sleeper does. Five test files
    were failing on main that day. I put all of it down to the day's prices; the other chat found that one failure wasn't: the lineup check never benched a starter on his bye (825a650). My check missed it because no team has a bye in Week 16.
  - **Gemini's pass, Dec 24 (on f8c046d): no blockers, keep all 13.** Its one optional guard, for a Toilet Bowl whose round 1 losers move on, isn't needed: in Sleeper's data `w` is the team that moves on, whichever score that takes. In 445 finished
    losers brackets of the managers' leagues (307 Toilet Bowls, 138 consolation) no link toward first place names a loser, and `playoffRun` reads all 445, and all 796 of them cut off after a round. **Fable hasn't read it yet.**
  - **Known limit:** Sleeper leaves a finished round blank for a day or two. Until it fills the round in, the order treats those games as still to play (Matchups and the title odds go by the scores).
- **Scout & Waivers, January's version of Signals (Dec 30 2026, branch `scout-january`; not live before Jan 10).** Owner, Dec 29: "Go through each feature of it and make sure it's accurate and backtested. Check the buy and sell and that they are actually good recommendations … You Could pull upgrades and downgrades from the weekly report, players from the rookie 2.0 page that we should be buying and selling, and anywhere else in the website that gives actionable advice like that."
  - **What's new** (`renderBuySell`, `TAG_HELD`, NUMBERS N282): the Trade Chart's tags that held up in lab J79, each a card only for the kind of team it was tested for. Contender: Buy · points this season, Sell · paid for the future. Rebuilder: Sell · price ahead of production, and his record on the age card.
    With a synced league, Add · next man up: the free back next on the chart behind a starter who is out (lab J80); the card is second or fifth when there is a man, last when there isn't, and gone when the season is over. A free back who isn't on the price list is named too.
  - **Left out, and said so on the page:** the young Rebuilder BUY, the SELL for receivers and tight ends of 28 or older, a back whose starter is only old. The Trade Chart still shows its first two; what happens to them there is the owner's call after Week 18.
  - **The strip** counts the buys for this season beside the risers, the sells by price beside age and cold (a man who is an age sell too counts once), and how many of the open handcuffs sit behind a starter who is out.
  - **Evidence for every other part of the page:** scripts/backtests/scout_audit/EVIDENCE.md on branch `scout-labs`. Still to come: a buy or sell card from Rookies 2.0 if lab J81 passes; the Usage 2.0 list once January has graded it on 2026.
  - **Checks:** tests/site/check_scout_held.mjs, 89 checks; 25 planted faults, all caught (two got by at first: a team in between, and a man who is both an age sell and a sell by price).
  - **Fable (medium, Dec 30):** every figure matches the two labs; ready to wait for January. Mended after it: the contender's two cards are empty from the end of Week 18 to Feb 1 (the redraft values are about the season just played until then) and say "next season" after; the 🧲's words said a back behind an
    aging starter is worth a spot, which J80 didn't show; N282 named a folder that isn't there; a man on two sell lists counts once on the strip; a starter on the NFI list under 26.5 now gets the 🧲.
  - **The "30d riser" chip on the waiver list came off** (Dec 30, lab J81): free players up 15% in 30 days beat similar players over the next year 44% of the time (286 cases, 2019-2025), 37% over six weeks. check_scout_held has it stay off. Rookies to buy: the 2.0
    odds worked early in the season (83% of 81 after Games 4 to 10, 53% of 47 later); a card waits for the class of 2024 in January and would start in the season of 2027 (scripts/backtests/rookie_prices/PLAN_2.md).
  - **Where I'd look hardest for my own error:** (1) the tags were tested as they read in the summer; the cards show them all year, and the page says so. (2) 34 of a 12-team league's players can be contender buys at once, sorted by price, not by how strong the case is: no order among them was tested. (3) next man up rests on 51 cases.
- **My Players, a new page (Dec 29 2026; live Dec 30 on the owner's push, 1f384ad4; replaces the Dec 24 one just below).** Owner, 11:04 p.m.: "The my players page needs to be changed. It's not very useful. I would scrap it and start over. I'd do a section that
  shows my entire roster as well as the optimized lineup based on that leagues settings and format. A section with news about my players for the week. A section that shows my starter rankings amongst my league mates for the week as well as
  a filter to adjust for rest of season and dynasty." Three cards for the open league (`renderMyPlayers`):
  - **Lineup** (`mypBest`, `mypTeamWeek`): the best one for the week from Proj (kickers and D/ST from Matchups' numbers) in the league's own slots; nobody from an IR slot or the taxi squad, and a man whose game has started stays where
    he is. W/R beside W/T slots can't be filled slot by slot (two of each and no FLEX came up short, Fable, Dec 30), so there the men go in dearest first, each if a chain of moves makes room, which finds the best sum. What it gains on the lineup set in Sleeper, START and SIT beside the names, Matchups' lineup check under "Who to start". Then the bench, IR slots and the taxi squad, each with this week, the rest of the season and dynasty value.
    No projections (winter, Sleeper down): the same lineup by dynasty value, and it says so.
  - **News** (`mypNews`): the player card's headlines file, seven days, newest first, eight and a Show all.
  - **Ranks** (`mypTeams`): every team, the best at 100, overall, by position or slot by slot. This week = each team's best lineup; rest of season = each team's best lineup by points a game so far (`mypSoFar`: the PPG on Stats in the league's scoring, hurt or not; a kicker by his team's kicking, a D/ST by its own; nobody with one game; from Week 5; the league's last week is that week's own order); dynasty = every player's value
    added up, no picks. Lab J82 (Dec 30, NUMBERS N281) tried five other sums and none passed its test. For the rest of the season the model's numbers and points a game so far came out level (rank match 0.483 and 0.485; the model ahead in 3 of 9 seasons); the rule filed for that says points so far, the builder and Fable leaned to the model, and **the owner settled it on Dec 30: "Keep points for rest of season on the my players tab."** (read as points so far, the wording the question used, and told back to the owner that way). The lineup card's Rest column and the player card stay the Cheat Sheet's numbers; How this works says the two differ. Under the overall order a line says how often its first team ended in the top 3 of 12. A button that's off says why under the buttons, not only in its tooltip.
  - **The player card's Overview** (`pmnWeekPanel`, Dec 30; owner, 11:07 p.m., with a picture of FantasyPros' card: "this rankings/projections could be added to the overview tab of the player card as well as the matchup/weather"): his place at his
    position this week, for the weeks the league has left and in value, each the number the page itself prints: Stats → Projections' (`projList`, with our own file's players when Sleeper is down), the Cheat Sheet's (`csOrder`) and the Trade Chart's (`valueRanks`); his game, its kickoff, Schedule Edge's rank for this week alone (`schedEdgeNext4(pos, 1)`) and the Weather tab's
    forecast. No number of its own. Regular season only. The season panel under it leaves out the projection line it used to have. The first card opened now also asks for the forecast (one request for all the week's outdoor games, at most
    once an hour).
  - **Sizes** (DESIGN section 2): section headings 15px, a player's name in a phone row 15px. START, SIT, injury and weather tags lead the row's second line, so a row is always two lines at 390 (beside the bigger name they made some four).
  - **What went:** the leagues side by side, who you own twice, shares of your value, the hurt list, and who's free in another league. With more than one league saved, buttons switch between them, and one that has renewed still says so
    (each other league is asked for at most once in ten minutes, and only on this page).
  - **A username that isn't in the league** (`ME_STAND`): the rest of the site takes the league's first team as yours after a message that fades. This page says the name isn't there instead of showing that roster as yours.
  - **Checks:** tests/site/check_mine.mjs: every lineup worked out a second way (every way of filling the slots), every total and rank again from the rosters. The old page's checks went with it. 40 planted faults over the page and the card's block: 36 caught, and the four that got by change nothing anyone can see (each has a second guard). check_moments found
    the one real bug left (Dec 30): with the NFL schedule down the page stayed on "Loading", and once mended everyone read "bye"; both fixed and tested. **Fable (medium, Dec 30):** My Players ready; the card had one fault to fix first: with Sleeper's projections down nearly every card read QB1 or RB1, since it ranked against Sleeper's list alone; and tied players shared a place where the pages number them one
    by one. Both fixed with four smaller ones (the lineup above, the old league's lineup under the new one's name for a moment on a switch, the reason for an off button, the card's weeks named). The card's places are now checked against what the three pages print, also with Sleeper down; 12 more planted
    faults, all caught. The three pages read letter for letter as before (116 views at 1280 and 390, with and without Sleeper's projections).
  - **The New layout and the card** (Dec 30): the big numbers on top of the card read the week from the new block (`data-pmnrk="week"`), since the season panel under it no longer has that line; without this the week's number was missing there (`tidy.js`).
    check_tidy knows the block, My Players' links in words, and the schedule rank where it stands now. All its parts pass on this branch but one that also fails on main ("Season+1040%", a very wide font).
  - **Where I'd look hardest for my own error:** (1) the ranks take each team's best lineup, not the one its manager sets; a careless manager is worse than his rank. (2) a saved league with no list of
    starting slots (old copy, Sleeper's league page down): who has started still counts, but the page can't tell in which slot. (3) The rest of the season counts every team to the league's last week, also one already out of the playoffs. (4) A headline's day is RotoWire's own time.
  - **Gemini Neon's read (Dec 30, on f2b82f0f): not yet, three blocking points and five small ones; each checked here against the code and true, all fixed the same night.** (1) A man who was out or on a bye could come off the bench into an empty slot with a START
    beside him and 0 points. Nobody at 0 is started from the bench now; the empty slot says "Nobody left who projects points". (2) "Who to start" could disagree with the page: it left the kicker and the D/ST as set, and with both a W/R and a W/T slot its two orders of filling
    could miss the best lineup. `muLineupCheck` uses the page's own `mypBest` now, on Matchups too (whose box was wrong in the same leagues), and My Players hands it the kicker and D/ST changes, listed with no %. (3) The card's game stayed on dots for good when Sleeper's NFL schedule didn't answer:
    the Weather tab's list of games stands in, else it says the schedule didn't load, with Try again; `loadSched` asks again a minute after a failure (it never did). Small: a receiver set in a defender's slot was listed twice and counted; locks fall back on the page's own copy of the
    schedule; a new kicker read "no team"; in the league's last week "Rest of season" left out the games already played while saying it was that week; January with the schedule down read as in season. One more found while testing: a man whose team has no game that week counts 0 whatever a
    projection says, as on the card. check_mine part J and two checks in part I hold all of it: on the page before the fixes 11 of J's 14 fail.
  - **Fable's read of those fixes (Dec 30, on bce0e89b): they hold (6,000 made-up lineups against the best one worked out by brute force); one older fault to fix first, and four small ones, all taken.** In Week 1, until the first stats refresh, the newest stats file is last season's
    while the projections are this season's: in a league with a D/ST the page asked for the two NFL schedules in turn, without end (647 times in 8 seconds). `loadSched` keeps each season's schedule now (`SCHED_ALL`), so a second ask is answered at once with no redraw, and a D/ST is projected against its opponent on
    the projections' own schedule (My Players, Matchups and Stats → Projections: it was last year's Week 1 opponent there). Its form is still last season's then, and the note under Projections says so. Small: a game listed with no status counts as not started; an empty slot somebody fits, but projects 0 in,
    is said that way in Matchups too; the line under the rest-of-season order says what J82 counted, the points from there on; and J82's record says "none passed its test", not that none ranked better. check_mine part J has the loop, the opponent, Schedule Edge asking for last season's beside it, and the bare status.
  - **Gemini Neon's second read (Dec 30, on a9da9566): not yet, two blocking points and three small ones; each checked against the code and true, all fixed.** (1) The player card read the NFL schedule before asking for it: in Week 1, with Schedule Edge open on last season's, it said the schedule didn't load (Fable saw
    the same thing as a small point). It looks again after asking now (`pmnSched`). (2) A lineup a tenth of a point better comes to 0.0999 in decimals about half the time, and Matchups' box then said "already the best" under My Players' START and SIT. Both use one line now (`MU_GAIN`, N291). Small: an empty slot whose only man has played says that; a receiver
    set in a defender's slot is no longer one of the box's close calls; with a W/R and a W/T and no other flex, a call through a third man (a tight end in for a back while a receiver moves over) has its "over" line and %. check_mine part K holds all of it: 5 of its 6 fail on the page before. Fable, on the same commit: READY.
  - **Gemini Neon's third read (Dec 30, on 5cea9cdb): not yet, four blocking points and four small ones; each checked against the code and true, all fixed.** (1) Best ball: Sleeper picks the lineup itself, but the page listed starts and sits as if you could set one. It says so now and lists none, on Matchups too. (2) A defender's slot
    with a man in it read "Empty in Sleeper". The site has no numbers for defenders, and says that. (3) With the stats file down, "Points a game" stayed on "Loading". (4) A league that has finished, or a past season's, read as in season. Small: the kicker note shows only in a league with a kicker's slot; one line says what the two
    numbers beside a team are; the injury chip also stands in "By starter". check_mine part L holds all of it: 20 of its 27 fail on the page before.
  - **Fable on 5cea9cdb (Dec 30): READY.** One check of ours rounded where the page doesn't (Stats' PPG starts from the season's points to a tenth, so it can sit 0.005 away); it works the average out from the games now. Known and left: a man with no Sleeper id counts for nothing (six this season), and J82's lab stopped at Week 14, so ranks in
    Weeks 15 to 17 are the same sum in weeks it didn't test.
  - **The leagues are one list (Dec 30; live that day, 14d4e467).** Owner, with a picture of the row of buttons: "In the my players tab, turn the teams into a drop down filter otherwise it would get cluttered with a lot of leagues." One `select` in place of a button for
    each league: one line however many there are, 44px tall on a phone; with one league there is none, as before. The page draws again as each file arrives, so the list keeps its place (`put`): redrawn, one opened on a phone would close by itself. A league that can't open leaves the list on the open one. check_mine part G holds
    it, with twelve leagues at 390 and 1280 (191 checks in all; 185 before). **Gemini on 387f0282 (Dec 30): confirmed**, two small points taken: a switch of leagues
    drew the list anew and lost the keyboard's place in it (the list no longer says which is open, `put` sets it), and its value is written only when it differs. **Gemini and Fable on ece61d84: confirmed.** Known and left for the next change (Fable): with last season's copy of a league open, kept by hand beside its new year, the list is empty until you pick.
  - **Lineups in all my leagues (Dec 30, branch `lineups-all`, merged with New layout on `lineups-live`; live as f06983dd on the owner's "Push the lineup box").** Offered to the owner as one screen that lists only the leagues that need a change; "Yes. Work on things in that order". A card above the rest with two or more leagues saved (`myaCard`, `myaOf`, `myaLoad`). The open league is
    the page's own copy; each other one is asked for once (settings, rosters, managers), again after ten minutes, or by "Check again", which also asks for new projections and tags (Sleeper's injuries come with them). It adds no rule and no number of its own: the best lineup, the pairs (`muPairs`, pulled out of `muLineupCheck`)
    and "clear call" (63% and up, `muCall`) are the ones the league's own page shows, worked out with that league's slots, scoring, playoff weeks and IR rules, which those functions now take as an argument. It lists an empty slot; a starter who is out, on a bye, without a team or at 0 points (a kicker at 0 only while Sleeper's list of
    kickers is here, a D/ST at 0 only on a bye: their file may just not have come); a clear call; and a starter who is out with nobody to put in. A gain that is no clear call is one line at the end. Best ball, a finished season and next season's league are left out. Without Sleeper's projections or the NFL schedule it says so and names nobody.
    What didn't answer, has no username or doesn't hold it is said, never counted as fine; one that answered before and doesn't now keeps what it sent, marked with the time. After the week's last kickoff it says there's nothing left to set. check_mine part M: twenty-odd made-up leagues, each with one thing wrong or none, what is said about each and its gain worked out again from the rosters.
    **Reviews of d0e145ae (Dec 30):** Fable: three to fix first; Gemini Neon: five, the first the same as Fable's. All fixed, each with a case in check_mine part N and the fix taken out again to see it fail: with last season's league open the box was gone (`seasonDone`);
    another league's last week went by the open league's teams and divisions (`playoffFieldSize`); a kicker who is out, or whom Sleeper no longer projects, was called fine (his tag is only in Sleeper's kicker list; the league's own lineup card shows it now too); Check again could wipe every page's kicker numbers when that list
    alone failed (`projLoad`), and didn't ask for this season's games when the open league is an older one (`loadSched(y, true)`); a league that failed the second time was still counted as fine. Smaller ones, done too: the keyboard's place after a redraw, a deleted league, the names file coming late, a name that fits several teams.
    Found while testing them: the box wasn't drawn again when the open league's own reload failed. **Known, left:** in the playoff weeks it also lists a league you're out of or have a bye in, as the lineup card does; How it works says so.
    **Where I'd look hardest for my own error:** Sleeper's `starters` for a league never opened here (order of the slots, the odd league type), and a tag that comes later than the page's last look: the card gives the time of that look, and nothing asks by itself while the page stays open.
  - **GitHub's run on the page (52768122279, Dec 30): two checks red, both the checks' own.** check_weather still looked for the card's old "Week 16 proj" line; the block that replaced it has the chip, beside the game's weather, and the check reads that now (223). check_mine part H measured rows in the font GitHub's Linux falls back to, a fifth wider than an
    iPhone's: there it is drawn in Arial now, a little wider than an iPhone's (`PLAIN=1` does the same here). check_weather hadn't been run before that push; it is on the list of checks for the player card.
- **My Players: every saved league at once (Dec 24; live that morning).** Owner, Dec 23, 10:26 p.m.: "start exploring ways to make all of the ideas and features better … specifically look at the dynasty side of it". The site
  only ever looked at the open league. My Team → My Players (`#mine`, `renderMyPlayers`, `mypData`) reads your roster in every league saved in this browser and puts them side by side:
  - each league: your rank by player value, record, how many are hurt; a tap opens it. Who's on more than one of your teams. Share of all your value by player (top 8) and by NFL team (top 6). Players of yours nobody has in another
    of your leagues, when KTC has them above the least valuable player on your active roster there (named, with his price). Who's out, doubtful or on a reserve list, and where an IR slot is open for him.
  - **Choices:** KTC's price only, in each league's own format (`ktcFormatValue` and `buildKtcIndex` take a league now; every other caller still gets the open one). KTC has every player in both formats; the page's FantasyCalc file is only
    loaded for the open league's. Players only, no picks. Everyone not on KTC's list (kickers, defenses, deep stashes) is counted and said to count for nothing. Read when the tab opens and again after 10 minutes, a league that didn't answer
    after a minute; three requests to Sleeper a league (users, rosters, settings). Nothing is saved or sent. The 10 rows, 8 players and 6 teams are display.
  - **Checks:** tests/site/check_mine.mjs, 57 on five made-up leagues, each number worked out again from ktc.json and the rosters; 33 planted bugs, all caught (three got through at first: the checks are tighter). check_paths found the last real one: a player's Questionable tag was there only if Scout had been opened first. The tab is in check_site, check_moments and check_paths too. Looked at
    privately on the owner's four leagues: every rank matched a recount.
  - **Where I'd look hardest for my own error:** (1) "free" means on nobody's roster by Sleeper's list a few minutes ago; a player on waivers reads free. (2) The least valuable player isn't always the one to drop: he may be a starter in a thin
    week, or a handcuff. The line names him and doesn't say "drop". (3) An open IR slot goes by the league's own rule since that evening (below); a league saved long ago shows it after its next load.
- **Weather: a tab, and in Proj (Dec 23, evening; branch `weather-report`).** Owner, 6:42 p.m., with a weekly weather report and an outside weather study: "I really like this weekly weather report. Can we add something
  like this under our weekly tab?" Then, 7:37 p.m., told that Proj didn't have it and that a change of numbers waits for January: "No. If it effects our projections, i want it implemented immediately. That would effect
  the decision i'm making this season", and "also, how does weather effect kickers and dst". **So weather in Proj is the one number change allowed before Week 18 ends;** everything else still waits.
  - **The count** (scripts/backtests/weather_report; METHODS section 13): 27 seasons, 5,080 outdoor games with measured weather, the parts fit at once. Our own numbers; the study's were a check on the cut points only.
  - **The test** (scripts/backtests/weather_proj, plan, pass rule and code filed before any score; METHODS section 2; N205, N206): does the shown number still miss in weather, and does a share of the count fix it, on the
    forecast the site would have had? QB, RB, WR, TE and kickers passed, D/ST didn't. On the number the page shows the gain is small and its range crosses zero (−0.036 [−0.089, +0.022], 4 of 5 seasons); on the simpler
    blend the rule was written for it clears it (−0.062, 5 of 5). The page quotes the 4 of 5. A second calculation with separate code agrees (`second.py`).
  - **Why it wasn't in before:** the Dec 18 lab tried rain on our own number alone and each term by itself (N133), and early-December tries as inputs to our model made it worse. This one starts from what 27 seasons
    did, on the shown number, with three learned shares only.
  - **How it runs:** each projections run asks the forecast service once for every open-air game in the next 36 hours (scripts/proj/wx.py) and writes percents by team and position to proj.json ("wx"). The page multiplies
    (`projWx`, in `projOf` and `kProjector`), so every scoring and every place that reads Proj has it. Ranges, the projection and kicker logs, and Streamers take it from the same block. The weather in a number doesn't change after
    kickoff: a team that has played keeps what its number had (`carry_over`), and so does a game under way (`for_build`; the Sunday 2 p.m. run still lists the noon games as to play, their scores aren't posted yet). No answer: the last run's numbers for up to a day, else no weather, a warning in the log, and the tab says so. `PROJ_WX_OFF=1` turns it off.
  - **New runs:** Weekly projections also go Monday and Friday at 14:23 UTC. Before, Monday night, Black Friday and Christmas Day had only a day-old forecast. Tried on the real files as of Monday, Dec 21 (one game left: 2 teams
    projected, 422 other players unchanged, every later step ran). The same for that Sunday, 2 p.m., with the noon games under way.
  - **Heat and snow wording (Dec 25; PR #2, wording only).** Checked with weather_report's own code before it went in (regular season 2000–2026 through Week 15; full-sample points against the player's other games that season,
    90% ranges). Above 85 °F: 177 of 222 games (80%) are in Weeks 1–4. RBs in fair weather in Weeks 1–4: -8.1% [-10.0, -6.0] in 613 games, and -0.9% [-2.2, +0.4] after; it holds in 2000–12 and 2013–26. So heat by itself is smaller than
    the table's number for RBs: against fair weather in the same weeks, -3.9 points [-8.0, +0.3], not clear (J45 b). Heavy snow, RBs: +11.2% [+2.2, +20.9], but only 32 games, and the 16 since 2013 aren't clear alone (+8.8%).
  - **Double check of the live tab (Dec 29, owner; branch `weather-small`).** The schedule against nflverse's own file (272 games: kickoff, teams, stadium; one stadium code differs, Week 5 in London, and ours is right), the roofs and coordinates,
    the week's 12 outdoor games worked out again from the raw forecast (level, kinds and all six percents the same in 12 of 12), the National Weather Service beside it, and Week 16's use in Proj. All sound but two things shown wrong:
    - *A top gust under the hour's own wind* ("14 / 13"), in 240 of 1,428 hours the service sent that morning: its gust and its wind come from different sources. The hour table shows the higher of the two. Display only: the levels, kinds, percents and words read the numbers as they came.
    - *Week 18's times.* nflverse lists all 16 games at Sunday noon Central until the league sets them, so from late Monday Jan 4 the tab would have shown that time for every game. A week that is all one kickoff (`tbd`, in `wxWeek`) says "Day and time not set yet",
      with one line naming the hour the forecasts are for. It goes by itself once the schedule file has the real times. (If the file never got them, the tab would call the season over at 4 p.m. Central that Sunday, as it would have before. Both projections runs rebuild the file, so left alone.) Proj isn't touched: its own run reads the schedule fresh.
    check_weather.mjs has 223 checks now; five of the new ones fail on the page as it was. Fable checked it the same day: a game with no time switched the notice off (fixed), and the card's point below.
  - **The tab** (`renderWeather`, Weekly → Weather): the week's games worst first; level, hours from kickoff, the usual change by position, your players with their Proj, and whether that game's weather is in Proj yet, went in,
    was missed, or has cleared since the last run. The forecast there is live, asked for by the visitor's browser; Proj has the one from its last run, and the card names the time. Levels are red, orange, yellow, green (owner, 7:30 p.m.).
  - **One rule, two places:** the kinds of weather in a game are worked out in index.html (`wxRead`) and wx.py (`classes`); tests/site/fixtures/wx_classes.json (340 games) holds both. `python3 tests/proj/test_wx.py --write` after a
    change on purpose.
  - **Graded live:** each run's log has the percents, so the scorecard has a "weather" block (the shown number against the same without it); look at it in January.
  - **Checks:** check_weather.mjs (204), tests/proj/test_wx.py (21) and test_venues.py (19), check_data.py's Weather files, the season moments and in-between checks with the tab in them.
  - **Where I'd look hardest for my own error:** (1) the forecast service can't be reached from where this was written: its answer is known from its documentation, the shadow logger's own requests (weather.py, running since
    Dec 18) and made-up answers, and check_weather asks it once on GitHub (`LIVE=1`). (2) The live service counts showers; the lab's forecast file didn't, so live games will read as wet a little more often. (3) Shares fit
    on the simpler blend are used on the number with the learned correction, which already trims some of the same miss; after the change those games run 0.05 low against 0.07 low everywhere else, so not twice.
    (4) Heavy rain (17 forecast games) and 20+ mph wind (3) lean on the 27-season count, not on the projection's own record.
  - **Gemini's pass (Dec 23, 10 p.m.; `weather_review.zip`, dd4b4c0): no blockers, all six questions confirmed.** Each line it cites was opened here and says what it describes; it recomputed the 84 sample rows. One reading is a
    little strong: weather games running 0.05 low against 0.07 low elsewhere rules out counting weather twice on average, not kind by kind, so J45 still refits the shares on the shown number.
  - **January:** J45.
- **Cheat Sheet on Waivers (Dec 22, owner: "On the redraft website, we have a cheat sheet section. Can we directly copy that into the dynasty website as well? It could be
  nested in the waivers section somewhere"; "it's easy to look and see who is available. And I like that it can be sorted between rest of season rankings and weekly rankings").**
  - **Where:** Scout & Waivers → Waivers has a switch, Free agents | Cheat sheet (`csView`). `renderCheat` draws it from `csData` (every player's points by week) and `csRank` (one
    position's list). Nothing is fetched until it opens, nothing else reads it, and the free-agent list is as it was.
  - **Not a file copy.** The two sites are built differently (that one is modules on its own value table), so the layout and rules were rewritten here. What differs from the
    redraft page: our own numbers; four columns, K under QB and D/ST under TE (this site is at most 1,280 px wide); a list runs on until ten available players are on it, and
    a phone's All shows each position's first ten and its five best available (in the made-up 12-team dynasty league the first available QB is 25th, the first RB 48th); K and D/ST are left out of
    All in a league that doesn't start them; the page applies injury tags itself.
  - **The numbers have no expert ranks in them.** The redraft site's rest-of-season file does, and the owner set that feed as comparison only here (Dec 18). He was offered both (3.6
    points a game off this season with fresh ranks, 3.8 without, that site's test) and told it would be built without them unless he said otherwise. The model is that
    site's, refit without the ranks: scripts/proj/ros_model.py, METHODS §2, N195. The two sites' Rest of season lists therefore differ a little.
  - **data/ros.json** is built in the Tuesday refresh after the projections (build_ros.py, about a minute since Dec 28, J31). It holds each player's chance of playing before injury tags and the games in a row
    he has missed; the page adds the day's tag (`csChance`), so a Friday "Out" counts at once and no other job needs to rebuild it. Before Week 4 is in, and after the season, nothing is written and the page
    offers Weekly alone.
  - **Leftover tags.** On a Tuesday an "Out" is about the game just played. Here he gets half his projection until Wednesday evening (`CS_HALF`, N196; `csOldTags`, the
    redraft site's rule, read by the week), or until the evening before a game that comes sooner (Thanksgiving Eve). Once his team has played, a tag is about that game. He's marked DNP if he missed that game and
    HURT if he played in it or its stats aren't in yet; the redraft site says DNP for both, and on Dec 22 nine of the 62 players tagged Out or Doubtful (with a rest-of-season
    number) had played in Week 15. **Stats → Projections, Matchups and Title odds show him at his full number, marked "was Out", while Sleeper has him back for this game, and at 0 if not**
    (N197, from "Four fixes from a second build" above; they showed 0 for everyone when the sheet went live), so the two disagree early in the week, and the
    sheet says so. One rule for both: a test on the January list (JANUARY_PROCESS.md, "Last week's Out tags"; J29).
  - **The weeks after a tag.** The first version moved a tagged player's chance by one amount for every game left and put this week's share into the weeks after. A second reader caught what
    that did with two games left: ruled out this week meant 100% for the next game (they play about 1 in 3), and just put on IR 82–88% (nobody is back before four games out). Now each
    later game has the share of such players who were back by then. The first test had graded only season totals over everyone, which is how it passed.
  - **Tested** (scripts/backtests/ros_tags; each plan, its rules and code filed before its run). PLAN.md: this week's tags help in 7 of 7 seasons; old ones with their own weights won 4 of 7,
    short of the 5 asked for. PLAN_2.md: counted return rates beat the one shift (Out and Doubtful 0.2175 against 0.2489, 6 of 7 seasons; IR 0.1626 against 0.2051, 3 of 3) and the
    reviewer's cap (0.2490, 0.1974); half and then the rates beat leaving an old tag out (0.2216 against 0.2323, 5 of 7).
  - **Two older faults found on the way, fixed with it:** every click inside Scout counted as a click on a sub-tab (`#view-scout` carries `data-scsub`); and with both projection sources down,
    `projLoad` asked for them again on every redraw, over a hundred times in a few seconds (now once a minute).
  - **Where I'd look hardest for my own error:** the league's injury report stood in for Sleeper's tags in the test; a player who changed teams this week is on his new team's schedule with
    his old rate; the IR rule takes a Sleeper projection of 1+ points as "may be back" (4 of 5 in the logs played); HURT and DNP players get the same half:
    over two Tuesdays all of them together scored 56% of Sleeper's number, but of 20 hurt in their last game only 5 played the next one (all 3 whom Sleeper had at 3+ points); a player hurt in this week's early game and put on IR has it counted among his four missed games, one too many; kickers get the other
    positions' return rates; suspended players the ruled-out ones.
  - **Seen while testing:** the League tab said "No league synced yet" for as long as a saved league took to load. Fixed next (above). The season check read that page before the sync gave up on a busy
    machine and failed on the live page too; it waits for it now.
  - **Opened in the owner's four current leagues** (Dec 22, 12 to 24 teams, two with K and D/ST): every mark matched the rosters. The only rostered players in no list were a cornerback who
    plays some receiver (Sleeper files him under DB, so Stats → Projections leaves him out too) and a kicker on IR.
  - **Later:** Weeks 1–3 have no rest-of-season numbers (as on the redraft site). A league that scores first downs gets them this week (Sleeper projects them) but not in later weeks (since Dec 24 in both: `projOff`); none
    of the owner's four does. The daily commits of data/depth-chart.json hold this season's Tuesday tags, so what a HURT player goes on to do can be counted in the January window. Also for January: a player with no tag has one chance for every game left (80% on average in the test), when such players
    played 91% of their next games and 81% of the sixth after; a model of weeks to return in place of the counts, fit after Weeks 15 and 16 too.
- **Rookies 2.0 Beta (Dec 22, owner: "We are going to put these new rookie models on the website as a nested tab under the current rookies
  page").** The Rookies tab gets a switch, Year 2–3 odds | Rookies 2.0 Beta. The beta is its own page (`rookies-beta.html`, a lazy iframe) on its
  own file (`data/rookies-beta.json`); the position bar drives both views, and the four live cards are only hidden, never changed.
  - **B2S first, a career number beside it** (owner, Dec 22: "I want the model based on B2S, but I also like to include a career hit rate").
    Each rookie's odds of B2S at the mark (QB: his best season of Years 1–3), with Year 1 counted as he plays it, then his odds of a hit season at
    any point. Past rookies show their result and how many of their seasons were hits.
  - **Which model:** a new one at WR (better than the live inputs refit to B2S: error 0.2012 to 0.1653, 10 of 13 classes, top tier 21 of 28 against
    17 of 28) and at TE (a small lead, not proven). RB and QB show the live model refit to the target: the new one wasn't closer. At QB its lead was only
    the 11 whose rookie year had already made 20+, so a finished 20+ rookie year is marked done there (Fable's review; owner, Dec 22). The lab, its plans
    and Fable's reviews: `scripts/backtests/rookies_v2/README.md`, `scripts/backtests/wr_rookie_b2s/README.md`; N169–N173.
  - **How it prints:** an open chance never reads above 95%+ (past rookies at 90%+ made it 12 of 16 times), and the career number starts at his 4th game.
    B2S counts weeks 1–17; a career season counts Week 18, and the row says so when that decides it (Loveland 2025).
  - **The opened row** (Dec 22, owner: "all this information under the players name in the rookie 2.0 tab is confusing. Can you just put the colored matrix row there instead"): his own
    odds at six marks, over Years 1–3 and over his career, in the tier table's colors; the list of facts is gone, and past rookies get one line on what they did. A **Proj. B2S** column
    (QB: Proj. season) is the middle of the model's outcomes, with its average miss in the note under the table (2.1 points at WR, 2.7 RB, 2.0 TE, 3.9 QB). `rookies_v2/ladder.py`, PLAN.md Amendment 4, N191.
  - **What a game is there:** a week with a stat line (QB: a pass or a run). "Out" covers hurt, ill, suspended and exempt; games on the field without a stat are
    in the file only. Draft-day odds are the Prospects 2.0 Beta tab's own numbers.
  - **It updates on Tuesdays** (see "The Rookies 2.0 Beta updates itself"), this season's class only. It stays on 2026 until `NOW` in rookies_v2/build.py
    moves, so next season's class needs a build of its own. By hand, every class: `python3 scripts/backtests/rookies_v2/refresh.py RAW_DIR`, then
    `scripts/backtests/beta_confirm/rookies.py RAW_DIR`, which builds it a second way and compares. Either way the schedule comes first: every finished
    game has stats, snap counts and a roster for both teams (N174, N175). The first build mixed a weekly file from Monday night with a schedule from Tuesday morning, so three rookies were a game short (Raridon 10.8% should have
    been 16.2%, Emmett Johnson 22.3% / 19.4%, Cyrus Allen 0.1% either way). Fixed the same day; the page's data can't be written without a pass.
  - **The live Tuesday refresh has the same check now** (see "The Tuesday refresh waits for missing stats").
  - 2024 is left out until January's own tests are done. Nothing here is on the January list or changes it.
  - **Since Dec 28 the odds are over Years 2-4, from Game 1** (owner: "When it says 80%, I expect that the player has an 80% chance at a particular points threshold in years 2-4"; "We could start it in week 1 if you can find supporting data").
    So the marks, tiers, results, projection and draft-day column are all about his best two of Years 2-4 (QB: his best one), and the Years 1-3 wording above is history. The page carries its own check, "Does 80% mean 80%?". What held and what missed:
    `scripts/backtests/rookies_v2/README.md`, first section; N248, N249. The Prospects tab still asks about Years 1-3, so draft-day odds differ between the two.
  - **Dec 29: the four forms are averaged, and two positions wait** (owner: "Call one, yes" to the averaged odds; "hold" for quarterbacks; tight ends "Go with Geminis opinion"). WR and RB odds move from Game 1, QB from Game 12, TE once: a tight end shows his draft-day odds,
    projection and tier all season and they move when his rookie year is over (`HOLD`: 16 is after the season, 17 never). The averaging missed its filed rule by a hair and is in on the owner's word; January's one read of the 2024 class (Years 2 and 3, odds locked Dec 29) tests both. rookies_v2/PLAN.md Amendments 11 to 14, N256, N258.
  - **Checked against the draft on the page** (owner, Dec 28: "I want to be able to check it with draft capital"): "Vs draft" sorts by places above his draft spot, each row says "3rd of 36 · drafted 7th ▲4", and a card gives how often our order and draft order had the better
    rookie higher, on draft day, after games 1, 4, 8 and 12, and at the end. The Prospects 2.0 tab has the same ("Ours WR3 · Draft WR5"), and each position there opens in our order, his odds at all six marks added up (prospects_v3/plans/order.md, N255); All still opens on the odds.
- **One class, any set of them, or all: both beta views (Dec 22, owner: "can we add a feature to select which classes I want to view as well as an
  all classes filter. Then I'd be able to look at all Blue Chip Tight ends for example").** The class menu starts with All classes and Pick classes,
  then each class. Pick classes opens a button for every year, with All, With results (the finished classes) and Clear beside them; it starts from the class
  on screen and remembers the last set. `beta-classes.js` holds the menu, the buttons and the words; each page draws its own list.
  - 2024 can't be picked and isn't in All classes, and the count beside the menu says so ("15 of 235 tight ends, all classes but 2024").
  - The tier stays when the position changes (it used to clear), unless the position doesn't have it: Contributor is WR and RB only.
  - A search still looks through every class, picked or not. A list over 60 rows grows 50 at a time.
  - It only filters what is listed. The tier matrix, the AUC table and every number are the same.
- **Prospects 2.0 Beta (Dec 21-22, owner: "I want this on the site to play around with so lets nest this under the prospects
  tab as a Prospects 2.0 Beta").** A third tab on prospects.html, New look only, with an All / QB / RB / WR / TE switch, the class
  menu (one, any set or all; shared with the rookie beta, see above), a row per prospect that opens to more facts, the tier matrix and an AUC table.
  - **Cards since Dec 31 (branch `prospect-cards`, NOT LIVE; January's switch).** One card a man: his chance at each of his position's six marks, best two seasons on the card, any year behind its arrow. The six come from the same fits as the
    odds and the points order (`live_on_b2s.py` `strip`): the marks shown elsewhere (the hit, second and top marks; the career mark) stay exactly as they are, the ones around them are kept between their neighbours, and a career box is never under
    the best-two box at the same mark. `beta-odds.js` does the same at a moved pick, and refuses a weights file whose strips aren't the page's. Whole percents, rounded down like every odds number here. Gone from the page, still in the file: his odds
    from draft slot alone, starter odds in words, the live board's odds beside them, reception and yard shares.
  - **All (Dec 22, owner: "can we get an all filter as well, so I can see all the prospects at once rather than just by one particular position").** The tab
    opens on it, as the board does. The four lists in one: every row keeps his own position's marks, odds, tier and facts, so "Best odds" compares each
    player's chance of a hit at his position. Marks and tier cuts differ by position (Blue Chip starts at 50 / 50 / 35 / 25% for QB / RB / WR / TE), so a
    Blue Chip can sit under a Cornerstone; a short table under the list says what counts as a hit at each. The tier matrix and the model's record stay
    with one position. No number changed. A whole class (75 to 86 players) opens in one tap; longer lists go 50 at a time, as before.
  - **It shows the live models with one change: a hit is B2S** (owner, Dec 22: "Yes. Just on the beta page."). Same inputs, same
    form, same code (`scripts/backtests/prospects_v3/live_on_b2s.py` imports the live scripts), retrained on classes 2011-2023.
    QB already ran on his best season of Years 1-3 (Dec 18), so its odds and tiers are the live file's. "Any year" is the live odds at
    WR and TE; an opened row shows the live board's odds and tier beside the B2S ones.
  - It reads `data/prospects-beta.json`, a one-time file; no workflow refreshes it, so it stays on the Dec 14 board and the Dec 17-18
    grades. The Draft Board's draft list reads its odds (Dec 28); **no other live model, tier, card or tag does**. Since Dec 30 (branch `draft-live`) a pick you type moves its numbers in your browser.
  - How it does (live_on_b2s.txt): on 2011-2023, each class held out, it puts B2S hits in about the order the live odds do (AUC WR
    .822 against .833, RB .863 against .870, TE .869 against .884), and about where plain draft order does (.820, .857, .877). It said "a little better
    than draft slot" until the confirmation pass: that was a fitted slot, not the site's own no-fit rule (How it works, Dec 9). Keeping the live
    order and only rescaling the odds to B2S came out level (error within .0011; looks/convert_compare.txt), so the plain retrain stays.
  - **Its odds run lower than the board's** (all 207 WR, RB and TE of 2025-2027; 39 sit in a different tier), because averaging two seasons at the
    mark is harder than reaching it once. They aren't what the January plan would print either: that counts one season in Years 1-3. The tab says it
    is a side test (Fable's third review, Dec 22).
  - **12 past results differ from the live page** (Jordan Matthews 13.5, live 16.0): the live file gives a receiver who later moved to tight end the
    tight end's extra half point a catch. Settled by the owner Dec 18 (b2s_migration/PLAN.md): score the position he was drafted at, from January.
    The tab already does, on all 880.
  - **The prospect lab v3 came first and isn't shown anywhere.** New models for all four positions (Dec 21-22, owner, about 660 looks):
    odds a little closer than the live models retrained on the same target, names no better (55 hits each in 103 top names). Fable
    reviewed it three times. Its odds for 2024-2026 are locked for the record; five backs in them carry a wrong no-forty flag (EXAM_AMENDMENT.md,
    Amendment 3). `scripts/backtests/prospects_v3/README.md`; N161-N168.
  - **A side project (owner, Dec 22: "Don't pull anything from our January list. This is a side project I wanted you to work on.").** The
    January list, its label (JANUARY_PROCESS §1: a season in Years 1-3, decided Dec 20), its looks and its order stand as filed.
  - RB's Blue Chip line is 50%, not 35% (owner, Dec 22: "I'm seeing a lot of rb busts in the blue chip tier").
  - The 2024 class isn't in the file or on the tab: January still has to grade it. **By the April draft:** promote, rebuild or remove the
    tab; after the draft its 2027 picks would be wrong.
- **Audit status (CLAUDE.md rule 7; update with every page's fixes and every confirmation result).** A page is done when
  Gemini's confirmation pass on its fix commits, and on every later change to it, finds nothing new.
  Dec 14: Gemini's check of 0d410ff found nothing new (fcLast is per draft year; the waiver fill on all three timeline
  years is right), and its pass on the Value chart and Prospects (1e86992) found nothing new: every audited page is done.
  Still ahead: F14 (the after-the-draft audit before April) and the January items.
  Dec 20 (owner: "filter by draft year so it's not just 2027"; the design-canvas mockup): Prospects gets a class menu
  (the board class, every drafted class 2011–2026, all) and four columns: Pre-draft odds (moves with the board), Post-draft
  odds (locks at the real pick; a past class's come from the model files' own odds), Proj best 2 (moved out from under
  the odds bar) and, for past classes, Result (the files' outcome fields once a class finishes; before that, seasons so
  far, as the tier records count early hits) with a visible legend. Pre-draft odds weren't saved before the 2027 class,
  so past classes say "Not saved". Gemini audited it (4 fixes, 2 nits) and confirmed the fixes. **April item:** after
  the 2027 draft, the Pre-draft column should read the last weekly snapshot (data/archive/predraft-snapshots/2027/,
  N155) instead of moving to the one locked column. check_prospects 12.
  Dec 14, later: the QB four-tier change (J21) touched Prospects, Profile Buckets, the Draft Board, the Rookies tab's
  pre-draft tier and the strategy tags (Value chart, card). Gemini's confirmation pass on 39fcaac and be3c345 found
  nothing wrong in them and two small things: QB4-C1 (the Draft Board's runout chip) and QB4-C2 (check_chart's gate test
  couldn't fail), both fixed after be3c345 (a80b706, deab696); Gemini's pass on those found nothing new, so every audited
  page is done again. Gemini's call on Ask A: no combined refresh of the three college files (the log line shows a split,
  and an old copy refreshes itself within 6 days).
  Dec 14, later still (the owner: "the qbs have lost their column that says pocket, scramble, konami"): the QB tier popup
  dropped its Type column on any window where the row didn't fit (wrmFitCols, Patch 105), which in the hub, with each
  name's owner, Offer, value and + Calc, was every window. Type is off the drop list now and sits right after the pick
  (check_buckets 16). Gemini confirmed it and a800129 (R50) Dec 15, nothing new: every audited page is done.

  Dec 23: every page of the hub is loaded again by Sync or after an hour away once it's an hour old, and works with storage off (branch `in-between`, "A page left open" above). Gemini's
  pass, Dec 23, on that bundle (live as 31492b2): no blockers, from the brief and the results; its steps don't open the code. Claude's second reading then found five small faults ("A second reading" above,
  branch `after-audit`). Its second pass, that afternoon (`after_audit_review.zip`), read the code of a page left open, loading a league, the kept results, and kickers and days in full: those fixes check out, and
  its three finds are fixed, with two more beside them ("Gemini reads the code" above). It confirmed those that afternoon, with the 62 small changes no bundle had shown it (`after_audit_2.zip`), and found one
  more thing, in how the playoff odds load (9103bab; the League row). It confirmed that fix too, that evening (`playoff_load_fix.zip`), no blockers. It audited the Cheat Sheet (Scout & Waivers) that evening too, no blockers, so nothing live waits for it now.

  | Page | Gemini's audit | Fix commits | Confirmation pass | Not yet seen by Gemini |
  |---|---|---|---|---|
  | The held pages and jobs, read by Neon on Jan 2: the three card pages' mends, the trade card and the nine cuts, the daily refresh of the 2.0 board, the quarterback tags, kickers and defenses (branch `switch-two`) | Jan 2 | 960e40f7, 22074f09, then ae583955 from its second read | Jan 2: all of 960e40f7 confirmed but the Ask AI line's cap; 22074f09 confirmed but three rare states of the board job. All four fixed in ae583955; its third read confirmed those and found that the fetch counted shared ranks, not the men sharing them (one number read for everybody passed): fixed | that one line goes with the read after the switch |
  | League: firsts, playoff and title odds (branch `league-odds`); one rest-of-season number (`one-engine`); past seasons and the second source (`second-source`) | Jan 2 (Neon) | 6422873d, then 2141e335; the `one-engine` commit of Jan 2; 4d3597b6 | Jan 2: past seasons, the second source and the rest-of-season number **confirmed**; League confirmed but for a draft order nobody chose, fixed in 2141e335 | 2141e335 (small): with the next League read |
  | Trade calc | pass 2, Dec 13 | 8d64fd9, 142e3ef, 372e64b, 19e1b17 (J18), 674111d (Lab 60's pick decay), 0d410ff (TC-C1 to TC-C3) | Dec 14: pass-2 fixes confirmed; TC-C1 to TC-C3 fixed; 0d410ff confirmed, nothing new. Dec 18: reopened, 493310f (Dec 17, swarm Pass 2: calibrateAdj grades each source at srcAdj(m); teamArchetype's lineup fills empty slots at waiver level) was never confirmed for this page; check_arch_cal.mjs added; Gemini confirmed 183deb5 and 493310f's hunks, nothing new. Dec 20: reopened for the Hold odds refit and the pick-fallback year fix (Fable's fourth review); b18233a, 1f5e0c9 (Gemini: edge clamp, tooltip, number season, check_hold_odds.mjs); Gemini confirmed 1f5e0c9, nothing new. Dec 20: reopened for Fable review 7's fixes (see the note under Fable review 7): 3bb4a05; Gemini confirmed it, nothing blocking. Dec 21: reopened for the Ask AI button (see the note under Ask AI): 884c2ea and 2c34323; Gemini confirmed them, no blockers (it added the value-only check G). **Done** | none **Reopened Dec 22** (branch `league-loading`; "While a league loads" above): a trade and the Finder's player stay on the same players when the list is rebuilt; its hint while a league loads. **Reopened Dec 23** (branch `in-between`; "The in-between sweep" above): the Finder's calls follow the scores and the sliders, Auto keeps its fit, no odds from half a season; a trade is kept when an hour-old page is loaded again. Gemini, Dec 23: no blockers, then its read of the code. Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** (`after-audit` adds: the trade also comes back with storage off, and an open card stays on its player) **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push; "After the push" in the Player card note): an open search list is drawn again after a load. Gemini's pass, Dec 23: no blockers **Reopened Dec 23** (branch `fix/dec23-top3`; "Three fixes from the Dec 23 audits" under this table): the offer check's wording. Live Dec 23 on the owner's push. Gemini's pass, Dec 23: confirmed, no blockers **Reopened Dec 24** (branch `check-dec24`; "Every number on League, Trade Calc and Trade Chart against Sleeper" above): cuts and opened roster spots, the best-fit sweep, a balance chip; pick prices move with the draft order. Gemini's pass, Dec 24: no blockers; Fable's still to come. Live Dec 24 **Reopened Dec 29** (branch `calc-tested`, wording only: what was tested; "Trade Calc: what was tested" above): Fable's check and Gemini's pass are in, their points taken, and Fable confirmed the result. Live Dec 29 on the owner's push. Gemini, Dec 29: all seven of its points closed, confirmed, no blockers. **Done**; one small point taken after it (the line on picks two drafts out names this page's prices; branch `scout-fix`, wording). **Reopened Dec 29** (branch `small-fixes`, wording only): the Fit column's tooltip says what the test of it showed (N276; nothing in the test passed, so the page's order stays). Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) |
  | Value chart | Dec 13 | 9dcb7a9, 67b9a53 | its third pass, Dec 13 (3 more, fixed in 67b9a53); Dec 14: 67b9a53 confirmed, nothing new. Dec 14: 39fcaac (QB four tiers) and be3c345 confirmed, nothing new for this page. **Done**  Dec 18: 460d87f (J5: strategyTagMap carries RDV_MED for the prediction log) confirmed, nothing new. Dec 18: reopened for 493310f's teamArchetype (the grid's and sheet's archetype dots) and a Tier Grid fix (FantasyCalc view: a player with no FantasyCalc value is placed by the number his chip shows); Gemini confirmed 183deb5, nothing new. Dec 20: reopened for Fable review 6's wording fixes (tag records: players once, in-sample seasons, sources; see the note under Fable review 6): 15e7b96; Gemini confirmed it, nothing blocking. Dec 21: reopened for the pooled pick-odds rows (Fable review 8: Mid 1st and Late 1st showed the same 54 / 17 / 29 with no word that build_pick_odds.py pools them; each pooled row now says "pooled 5–12, 72 players", with each group’s own rate in its tooltip; a run counts as pooled only where it differs from its raw groups; check_pick_pooled.mjs, 21 checks, in site-checks). Gemini confirmed 9627c77, nothing blocking (nit: keep "% hit" on one line, done). Pushed to main Dec 21 as 5f89feb, e865fa1, 2d489db (owner's push; e865fa1's pooling-from-raw rule, check G and "about" counts and 2d489db's nit not yet confirmed). Then Fable's review 8b: the test's expectations come from the file in both formats (a January rebuild that pools other rows no longer fails CI for nothing), a made-up file with known pooled runs, audit rows used only when their pick ranges line up with the table, "about" only past 100 players (check_pick_pooled 52 checks; 23 fail on c2e9e81, 6 on 2d489db). Gemini confirmed e865fa1, 2d489db and 0205e07 Dec 21, nothing new (its note: `if: always()` also runs on a cancelled workflow; `!cancelled()` is the alternative if site-checks.yml is ever reworked). Accepted blind spot until January §11: a starter-only pool that moves a number by exactly 1. **Done** | **Reopened Dec 22** (branch `card-audit`, df9d41a; the Player card note under this table): words only. A Year 2 hitter's badge tooltip names that season's PPG, a class whose Years 2–3 are over shows its result in place of its old odds (from January), next-year odds name the year. Gemini's pass, Dec 22, with the card: no blockers. **Done** **Reopened Dec 23** (branch `in-between`; "The in-between sweep" above): the owner menu's tags after a league switch; value changes without KTC's history. Gemini, Dec 23: no blockers, then its read of the code. Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push): J27, the badge of a class whose third season is over, from Jan 12. Gemini's pass, Dec 23: no blockers, J27 can go now **Reopened Dec 24** (branch `check-dec24`; "Every number on League, Trade Calc and Trade Chart against Sleeper" above): no code of its own; this year's pick rows change hands with the draft order, and the header's starter count. Gemini's pass, Dec 24: no blockers; Fable's still to come. Live Dec 24 |
  | Prospects | two passes, Dec 14 | 4546c68, e6b7541, f6e0b14, 9674ead (+ bac67ea's part) | v2.1, v3, v4 (Dec 14); Dec 14: the last four confirmed, nothing new. Dec 14: 39fcaac (QB four tiers) and be3c345 confirmed, nothing new for this page. Dec 20 redesign (past classes; Pre-draft / Post-draft / Proj best 2 / Result columns): audited and fixes confirmed by Gemini, nothing new. Dec 21: reopened for the 2028 watch list and its look-back (owner; Fable reviews 10e-10f): a new section reading data/prospects-2028.json (the frozen 2028 lab model's draft-round odds; WR / RB / TE only, QB after the April forward test; no position totals); check_watch_2028.mjs, 29 checks. Gemini audited 6ead992: one display fix (a 2027 chance of exactly 0 showed "<1%") and polish (1st ordinal, empty look-back guard, year in the phone subline, hidden under the new look's Tier track records tab, the tally note, plainer look-back labels), all in the follow-up; check_watch_2028 34 checks, 5 fail on 6ead992. Gemini confirmed 8861610 Dec 21, nothing new (nit, left as is: the 2026 label and its trailing sentence repeat each other). **Done** Dec 22: reopened for the Prospects 2.0 Beta tab (see the note above). Gemini audited it: one fix, the file still carried how many of the 2024 class sat in each tier and the matrix drew them as '24 chips (tier counts, no results). They're out of the file, and check_prospects_beta.mjs fails if a closed class comes back. **Done by Claude's pass, Dec 22** (Gemini was out of usage; the owner: "you'll have to do the double checking"): the tab was built a second time from the raw files (scripts/backtests/beta_confirm/, 49 checks) and every number held but one row: "Draft slot alone" was graded through a fit, too low by up to .022, so the tab's "slightly better than draft slot" came out. check_prospects_beta 353 | Dec 22: Gemini confirmed Claude's fix (the draft-slot row and its sentence), no blockers. Its wording idea, optional: draft slot is the rank among WRs for receivers, the overall pick for the rest. Dec 22, later: reopened for the class menu on Prospects 2.0 Beta (all classes or any set of them; owner; the shared `beta-classes.js`; it filters what is listed, no number changed; check_prospects_beta 454). No Gemini pass on it: the owner's call, Dec 22 ("Mark them done"). Dec 22, evening: reopened for All, the four positions in one list (owner; prospects.html's beta tab and `beta-classes.js`'s Show all; no number changed; check_prospects_beta 484, 3 fail when rows are drawn with one position's marks). Read by a second reviewer the same evening, not Gemini (relayed by the owner): nothing wrong; it reran the three page checks (484, 397, 163) and its counts were recounted here, all right. What it didn't run is covered: the season check passes with All in it, and GitHub ran the page check on the real stylesheet. Whether it stands in for the confirmation pass is the owner's call (asked). Its first suggestion is in: the table under All gives each position's past hit rate, from the tier matrices' counts (check_prospects_beta 485). Its second, sorting Proj points and Result by points over the position's mark, isn't: the list would no longer follow the number it shows. Gemini's pass, Dec 23, on both commits (32553f2, fdd283e; a zip made from the repo, the column counted again from each player's result): confirmed, no blockers. **Done** **Reopened Dec 24:** no page code; the big board's reader (`fetch_board.py`), stuck on Dec 14's ranks. Gemini's pass, Dec 24 (`Dec_24_review.zip`): confirmed, no blockers. **Done** |
  | Rookies tab | Dec 14 | 7faea25 (+5f8a949, dae905b), 0d410ff (RK-C1 to RK-C3) | Dec 14: confirmed; RK-C1 to RK-C3 fixed; 0d410ff confirmed, nothing new. Dec 14: 39fcaac (QB four tiers) and be3c345 confirmed, nothing new for this page. Dec 21: reopened for the highest-odds line (`y2TopBand`, N158; owner, from Fable review 11) and two What-changed lines on How it works (0bb57cb); Gemini confirmed 0bb57cb, nothing new (if the line is ever reworded: "Past rookies ending at 75%+"). Dec 22: reopened for the Rookies 2.0 Beta view (rookies-beta.html, the switch and `rookView` in index.html; owner) and the player card's "Before the draft" label. Gemini audited them: one fix, the tight ends' comparison covers classes 2013–2023 (118 players) but the page said 2011–2023; the file now carries both spans and check_rookies_beta.mjs recounts them. Its small notes are done too: "last team game", the unused `now0`, and the card's footer says which seasons the pre-draft odds cover. Found while testing the longer label: on phones under about 370 px the change since the last game ran into the games line; it sits under the number now. **Done by Claude's pass, Dec 22** (Gemini was out of usage; the owner: "you'll have to do the double checking"): the view was built a second time from the raw files (scripts/backtests/beta_confirm/, 57 checks): players, games, results, tiers, tables and the 2025–26 odds all held. Fixed: three quarterbacks' points a game (rounded twice), Lamar Jackson's two rookie numbers, "hurt" for suspended rookies (now "out"), no word on what a game is, draft-day odds a point off the prospects tab for twelve players, and the source check's half-game gap (Fable). The label holds: the live files' own flags match any season ever at WR, RB and TE (872 of 880) and Years 1–3 at QB (150 of 150). check_rookies_beta 261, check_rookies_refresh 20. Dec 22, later: the beta updates on Tuesdays (owner), one sentence and the season-end labels changed on the page; check_rookies_beta 266, check_rookies_refresh 58 | Dec 22: Gemini confirmed the phone fix, Monday's game, the schedule check, Claude's fixes and the Tuesday update, no blockers. Dec 22: reopened again for Rookies 2.0 Beta's opened row and projected B2S (owner). Gemini audited bea83b3 (all 1,196 rows): one fix, odds could round to 100% with games left; 100 is now only for what's done, on every odds number (check_rookies_beta 286). Gemini confirmed c30aece, nothing blocking. Left open, neither happens on any player: a 7-game rookie year at twice a mark would read as a sure 8-game career season, and a past class's line of odds would hold 99.9 instead of 99. Done. Dec 22, later: reopened for the class menu on Rookies 2.0 Beta (all classes or any set of them; owner; the shared `beta-classes.js`; it filters what is listed, no number changed; check_rookies_beta 397). No Gemini pass on it: the owner's call, Dec 22 ("Mark them done"). Done. **Dec 28: reopened, waits for Fable's check, Gemini's pass and the owner's push:** Rookies 2.0 Beta's odds are over Years 2-4 from Game 1 (owner; branch `rookies-whats-next`; every odds number, tier, result and projection on the view changed). check_rookies_beta 382, check_rookies_refresh 64, the season replay 86 of 86 |
  | Rookies 2.0 Beta since Dec 28 (Years 2-4, every game, the averaged forms, the holds, "Vs draft"; branches `rookies-whats-next`, `two-oh-compare`) | **none yet** | | Fable checked the numbers to 5d86b4b and Amendments 11 and 12 (Dec 29); Dec 29, 7:44 am: Fable checked the page (d0f1fc7, a64b9ee): every number recounted matches; three sentences and two test holes, mended in ba4e071; 7:54 am: Fable confirmed the mends, nothing new to fix. Gemini read c8a7a4a (Dec 29): it recounted every player (1,196 rookies, 1,277 prospects over the two pages) and every number matches, but it did not confirm: five wording points over the two pages and a few small ones, all mended in the commit after cf917d3 (check_rookies_beta 417, check_prospects_beta 528). Dec 29, 8:21 am: Gemini confirmed the mends (17a63e3), nothing new on either page. **Done.** Live Dec 29 on the owner's push. Dec 29, 9:31 am: the first Tuesday update after that push stopped with an error and the page stayed on Week 15 (nothing wrong went up). The fix is in the weekly build, not the page: see "A traded rookie stopped the Tuesday update" (section 8). Fable checked it (Dec 29): right, and on Week 15 the page's data comes out byte for byte the same. The page itself didn't change. Live Dec 29 on the owner's push. Dec 30: Gemini read the fix and its wording (571d9d8f, ab6e5634) and **confirmed** both, nothing to fix; its one suggestion, a tight end in the test, is in check_rookies_refresh. |
  | Prospects 2.0 Beta since Dec 28 (opens in our order, "Vs draft", the card against the draft; branch `two-oh-compare`) | **none yet** | | Fable checked the order's numbers and the page (Dec 29); the mends (ba4e071) confirmed 7:54 am, nothing new to fix. Gemini read c8a7a4a (Dec 29): it recounted every player (1,196 rookies, 1,277 prospects over the two pages) and every number matches, but it did not confirm: five wording points over the two pages and a few small ones, all mended in the commit after cf917d3 (check_rookies_beta 417, check_prospects_beta 528). Dec 29, 8:21 am: Gemini confirmed the mends (17a63e3), nothing new on either page. **Done.** Live Dec 29 on the owner's push. |
  | Prospects 2.0 as cards (prospects.html `betaRow`, `btStrip`, `btSix`, `btHead`, `betaRows`, `btPatch`, `betaFrame`, `dqPlace`, the sheet's `bt-` rules; beta-odds.js `strip`; the file's `b6` and `c6`; tidy-frames.css, one rule less; check_prospects_beta.mjs, check_beta_odds.mjs, check_draft_live.mjs) on `prospect-cards`, not live: goes in with the switch to 2.0 | **none yet** | | Dec 31, the owner chose it from pictures: "It seems easier to read and doesn't have all that other info that I don't really need to know", "Maybe collapse it so it doesn't show the career hit rate. When you click the arrow, then it reveals the career hit rate row too", "I like that for the prospect page." It takes the place of Dec 30's table (`one-place`), which Fable never read. Closed: name, school, position, tier, his chance at each of six marks for his best two seasons, projected points, pick. The arrow opens the same six for a season in any year. Each man's own odds, not his tier's record (J127: closer to what happened in 10 and 12 of 13 classes). The tier table, the model's record, the draft list's words and "how to read" wait in four closed boxes under the cards; the draft-night box is under them until April 1 or the first real pick. Dec 31, later: the points under the strip are read off the same odds (J130, N321): "Proj best 2 14.5 PPG", and for a quarterback "92% to play · 20 PPG if he does"; "How to read these cards" says what they are and how far off they were | everything; Fable hasn't read it either |
  | The Draft Board's draft list in the look of the Prospects cards, as cards or rows (draft-board.html `renderRail`, `dlWarn`, `dlNote`, `turnSay`, `put`, the `dl-` rules; tidy-frames.css, the old joined filters gone; check_draft_list.mjs part 8, check_draft_night.mjs, check_draft_list_maths.mjs) on `board-look`, not live: goes in with the switch to 2.0 | **none yet** | | Jan 1 2027. The owner: "Didn't we update the visuals so that it showed two bars for career hit rate and b2s?", "Do both for cards/rows"; the small bar beside the odds taken out ("we probably don't need that little bar") and a career number put in its place ("Like the box number that has the b2s in it"). Fable, Jan 1 (16f8bab8): ready; its fourteen points are in, and it hasn't read the fixes. Then Gemini |
  | Draft night: the real picks (Prospects, Prospects 2.0 Beta, the Draft Board's draft list; draft-picks.js, beta-odds.js) since Dec 30 (branch `draft-live`, not live) | **confirmed** (Neon on 62575c8b, Dec 30; not yet on 1831af35: four points, fixed) | | Fable read the sums and the weights file (4e5ae98e, Dec 30): ready, its conditions met in the commit after. The pages (9f8eed54, Dec 30): fix first, two blockers (a second copy of the page lost picks; two men could share a number from a row), fixed in the commit after with its smaller points and the live picks. The live picks (568a240f, Dec 30): fix first, one blocker (a broken row could end the draft early), fixed with nine smaller points; re-read on 1831af35: ready, with small points. Gemini Neon on 1831af35 (Dec 30): not yet, four blocking points and five small, all taken in 62575c8b; **Gemini on 62575c8b (Dec 30): confirmed**, with two small points (one tick box, one line of words), taken in 1f07f1c8. **Fable on 62575c8b (Dec 30): ready**, one narrow point (a man at a number the file gives another), taken in b88b7130; **Gemini on b88b7130 (Dec 30): confirmed**, one narrow point (a man you moved by hand no longer hides the file's man at his old number), taken after. **Fable on b88b7130** (Dec 30): not yet, for that same point and no other; **both on 7f9271e3** (that point): confirmed | The merge with the live site of Dec 30 (no league built in, My Players, the league menu) hasn't been read by either. The owner's push; then the phone rehearsal on 2026's saved pages, and the 2027 page's template in April (JANUARY_PROCESS section 17) |
  | No league built in (every page; index.html `NO_LEAGUE`, `HOUSE`, `leaguesOfName`, `myLink`, the + League window; draft-board.html `SAVED`; scripts/my_leagues.mjs, .py) since Dec 30 (live that day, b428025d) | **confirmed** (Neon on 12f104f7, Dec 30; not yet on 48f70510: three blocking points and four small, taken in f34ee533) | | Dec 30, the owner: "I'd prefer if they were taken out". Fable on 48f70510: fix first (the weekly log could print the link), taken with its small points in 12f104f7. **Gemini on 12f104f7: confirmed; Fable on the same: ready**, small points taken after. **Gemini on 6a078b61: fix first**, one point (`more=1` in the address), fixed. **On 4442f285: Gemini confirmed, Fable ready**, four small points taken after. **On ea8dfe0f, with those four, and on 10d32e4a, with two phone fixes in the + League window: Gemini confirmed** | Nothing from a reviewer. The secret `MY_LEAGUES` is in (the owner, Dec 30); its first use on GitHub is the weekly log of Jan 5, 9:13 p.m. Central |
  | Sentences on the live pages that our own tests say are out of date (branch `fixes-dec31`; index.html, prospects.html; no number, order or call changes) since Dec 31 | Dec 31 (27a67dbc) | 2184aae5 | Fable, Dec 31: ready. The owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate". Every number on the site was listed with its test (`ACCURACY.md` on `swarm/dec-updates`); these lines disagreed with REGISTER: risers' gain, the premium's Auto, team types, future firsts, the 2-year Hold read, the best trade fit, WOPR and target share (J97), "was Out" (J100). Gemini's first read, Dec 31 (27a67dbc): one point, a defense's Proj hint promised Sleeper's number, mended. **Dec 31, 8:32 pm: Gemini confirmed the mends (2184aae5), nothing new on the page.** **Done.** Goes live with the owner's "Push when ready" of Dec 31. | Nothing |
  | Five shorter pages: Scout, the player card's Outlook, League, the Weekly Report, Stats (branch `shorter-pages`, on top of `first-cuts`; index.html `lgTuck`, `pmnFold`, `FOLD_OPEN`, `whyC`, `uvSaid`, `pjBar`; report.html `nTuck`, `nYoung`, `nNoteOf`; one selector in tidy.js; no number, order of players or call changes) since Dec 31 | Dec 31 (27a67dbc) | c0fafd3b (Fable), 2184aae5 | Fable, Dec 31 (a8506f15): ready on all five parts, no number, order, tag or warning lost. Mended after it: on the old look the Usage Chart says again that a dot opens his card and Trade History's hint names something that is there; the Weekly Report says "3 of 5 takeaways match the filter" again; a takeaway man's note comes back under More notes when his headline shows an odds line instead of it. **Gemini's first read the same evening (27a67dbc): fix first on all four parts of the bundle, and every point held when tried.** Mended: a takeaway's headline says Questionable, and "under half his usual snaps", before Read why; League Rankings no longer promises needs it doesn't list. The owner, Dec 30: "We probably need to simplify some of the data we are showing"; shown a picture of each of the five on Dec 31: "Yes to all of those". Nothing was taken away: what isn't needed first waits behind one line, and an open one stays open while the page redraws. `tests/site/check_shorter.mjs` (its self-test breaks the pages eighteen ways); a second tool opened every fold on the old and the new page and compared the words. Left out as plain repeats: "Needs WR (#11)" beside a team (its opened row has the rank), a mover's note that only says his card's own two numbers again, a takeaway's own player under More notes. The order of Scout's cards changed for everybody but a contender: buys, running cold, running hot, then the age sells and the young players' odds, both closed (a rebuilding team had the age sells first; that table ran at half the real rate this season and is refit after Week 18) **Dec 31, 8:32 pm: Gemini confirmed the mends (2184aae5), nothing new on the page.** **Done.** Goes live with the owner's "Push when ready" of Dec 31. | Nothing |
  | The cuts from the accuracy list (branch `first-cuts`, on top of `fixes-dec31`; index.html, report.html, bucket-explorer.html, draft-board.html, tidy.js, tidy.css, tidy-pc.css; no number, order or call changes) since Dec 31 | Dec 31 (27a67dbc) | 53808715 (Fable), 2184aae5 | Fable, Dec 31 (8f835ac8): all five parts ready; three sentences put right after it (the count of men still tagged Out is three weeks old and still running; the Stats tab has the old box's numbers during the season). Once the season is over the top of a player card shows value, 2 years and points a game, and no longer last week's projection. The owner, Dec 30: "We probably need to simplify some of the data we are showing", and on Dec 31, to the list of 54: "Yes. You can make the cuts". The same morning, shown the six they had once asked for: "Get rid of the role forecast chart but make sure it stays in the stats columns. Keep the rest". So 50 go and four stay (the player card's dynasty place, "ahead about X%", Profile Buckets' tier record, "Both can be right."), and the share image. **The player card, from their phone the same morning:** "The box in red can probably be removed from the player cards" (Overview's "This season" line: every number in it is on the Stats tab, and his points a game stay at the top of the card), "I kind of like the rest of season bar to stay" (it has its own box), "You can probably remove that box and just have a button that says trade log" (Value). The bar was graded again the same day (J115, on `cuts-january`): the finish odds hold, "Missed half" runs about double and is mended with January's rebuild. 37 are on this branch: what only repeated or explained another number. **9 wait for after Week 18** because they change a grade, a call or a trade idea: the league's own Auto adjustment and its "best fit" card, R: BUY, R: SELL, the WOPR view (Waiver Breakouts opens on it), both WATCH tags, Best trade fit and the Fit score. **4 go with the 2.0 switch**: the tier letters on both Rookies views, Prospects' hit-rate tables and "Drafted in" %. The Role Forecast chart is off and its column stays. **Schedule Edge, one week, the same day** (index.html's `sfWeekBoard`; owner, on the picture of it: "Sure. Make the change"): a window of a single week is one list a position, the easiest matchup first, the number once and in color, each player with his Proj and who has him, the four positions side by side on a wide screen. The numbers are the table's own (`seEdgeOf`), the table stays for longer windows, a hand-picked From and To, Raw FPA, D/ST and K; `check_se_week.mjs` (51, and eight ways to break it), NUMBERS N320. The player card says so again when this season's stats don't come (its removed line used to). `check_first_cuts.mjs` fails if any of the words comes back, or if one of the things they keep goes. **Gemini, Dec 31 (27a67dbc): fix first.** Mended: on a computer a kicker's row had lost our own number and who has him (the sheet hides the fifth and sixth columns, and without Range those were his); in the week's list on a phone the next man's button lay over a name, so a tap could open the wrong card; after the season the list came up for every window and its menus were gone (the table is back then); D/ST's Proj said "mixed" where it is ours alone; two lines of How it works named things the cuts had taken. Each has a test **Dec 31, 8:32 pm: Gemini confirmed the mends (2184aae5), nothing new on the page.** **Done.** Goes live with the owner's "Push when ready" of Dec 31. | Nothing. Left on purpose: on a computer the Kickers table still has an "All columns" button with nothing behind it (Gemini, not blocking; goes with January's batch) |
  | The nine held cuts (branch `cuts-january`, on `step-five` and `first-cuts`; index.html, report.html, write_column.py, bucket-explorer.html, tidy-pc.css) since Dec 31 | **none yet** | | **For after Week 18: these change grades, calls and trade ideas.** KTC grades at 1.00, Blend at 0.50 and FantasyCalc at 0.15 in every league (`ADJ_OWN`, P15; the league's own fit and its "Value adjustment check" card are gone, J54); the Contender and Rebuild calls lose their injured-star BUY (`rbuy_ir`; a young star out for the year is a HOLD) and their 28+ receiver / tight end SELL (`rsell_gap`); the Usage Chart's WOPR view is gone and Waiver Breakouts opens on expected points (J114: as good a list); WATCH on risers is BUY, or WAIT A GAME when his newest game fell off (Scout, card and Weekly Report by one rule, on old editions too: report.html `upTag`); Best trade fit and the Fit score are gone, and what he needs and what you need stays as words. The ideas for one of your players no longer favor a partner for that score (up to 15 points; on a made-up league 39 of 70 searches now open on another idea): for the owner to hear. The card's rest-of-season bar reads its tables by weeks left (`frRanges`, J115), and promises a man who is out nothing where there is no table. `check_first_cuts.mjs` (25 checks), `check_strat_track.mjs` and `check_finish_bar.mjs` hold it. **Fable, Dec 31 (2af891a2): the calls, "Both can be right", the Usage Chart, the fit, the bar and the merge ready; mended after it: the risers' rule, and the words on the value adjustment (the test was on KTC values; FantasyCalc's and Blend's numbers weren't tested by themselves).** Gemini not yet | its confirmation |
  | League tab | review and re-check, Dec 14 | 982eaa0, 0d410ff (LG-C1, LG-C3, the loader guard), b99ec38 (Dec 18: Matchups' QB-vs-QB start / sit divisor 11.2, R59) | Dec 14: confirmed; LG-C1, LG-C3 and the guard fixed (LG-C2 withdrawn); 0d410ff confirmed, nothing new. Dec 18: b99ec38 confirmed by Gemini (`qb_startsit.diff`), nothing new. Dec 20: reopened for Fable review 7's fixes (see the note under Fable review 7): 3bb4a05; Gemini confirmed it, nothing blocking. Dec 21: reopened (owner: "Audit everything for bugs and ways to make it better"): playoff-week and game-day bugs (c89b9ad), win chance during games and Title odds (8147956), and the season-moments fixes. Gemini audited them (two edge cases, two small notes; e54038a, bf27b26) and confirmed Dec 22, nothing blocking. **Reopened Dec 22** (branch `models-dec22`): no code of its own; Matchups' projected totals read the new Proj. Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Done** **Reopened Dec 22** (branch `fixes-second-build`): old injury tags reach the lineup check, win chances and Title odds; IR and taxi players out of the lineup check; playoff rounds Sleeper hasn't settled yet, in Matchups, the snapshot tile and Title odds. Gemini's pass, Dec 22: no blockers. Changed after it, waiting for its confirmation: the note under a champion named from the score, and the lineup check's IR and taxi list asked for again every ten minutes. Live Dec 23 (the owner's push); Gemini confirmed both that morning. **Reopened Dec 22** (branch `league-loading`; "While a league loads" above): what it says while a league loads or doesn't, and two loads at once. check_sync 162. **Reopened Dec 23** (branch `in-between`; "The in-between sweep" above): kickers in the title odds and live win chances, matchups or trades that didn't load, HTML in a team name (the pick grid's tooltip). Gemini, Dec 23: no blockers, then its read of the code (since then: a league's odds don't wait for the last league's weeks; a bracket or a playoff week that doesn't come). Gemini confirmed it that afternoon (`after_audit_2.zip`), but for one thing: two loads of the same league at once could lose the good one. Fixed the same day (9103bab); Gemini confirmed that too, that evening (`playoff_load_fix.zip`), no blockers. **Done** **Reopened Dec 23** (branch `lineup-check-dec23`): the lineup check's "If he plays", who it counts on, and an empty slot. Live Dec 23 (the owner's push); Gemini confirmed it, no blockers. **Reopened Dec 23** (branch `kickoff-dec23`): that check's "plays first" note goes by the schedule, and by kickoff on the same day. Gemini confirmed it that day, no blockers; live Dec 23 (the owner's push). **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push): J27, the young-core counts from Jan 12. Gemini's pass, Dec 23: no blockers, J27 can go now **Reopened Dec 23** (branch `weather-report`; "Weather: a tab, and in Proj" above): no code of its own; Matchups' totals, the lineup check and the title odds read Proj, which has the weather in it. Gemini's pass, Dec 23: confirmed, no blockers. Live on the owner's push **Reopened Dec 24:** the lineup check benches a starter on his bye (`muLineupCheck`, "A starter on his bye" above). Gemini's pass, Dec 24 (`Dec_24_review.zip`): confirmed, no blockers. Live Dec 24 on the owner's push. **Done** **Reopened Dec 24** (branch `check-dec24`; "Every number on League, Trade Calc and Trade Chart against Sleeper" above): the projected draft order, the roster count, trades graded, the sell card's label. Gemini's pass, Dec 24: no blockers; Fable's still to come. Live Dec 24 **Dec 28, branch `dec28-fixes`, not pushed: Matchups' start / sit % stops at 90, 80 for two QBs (`muCall`). Checked by Fable 5.2, right. Gemini confirmed 59f720a Dec 28 (`gemini_four_fixes_review.zip`), no blockers. Live Dec 28 on the owner's push.** **Reopened Dec 29** (branch `small-fixes`, wording only): "How to use this tab" says what the Fit score was tested for. Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) **Reopened Dec 30** (branch `mine-new`; the My Players note): Matchups' lineup check fills the slots with My Players' own `mypBest`: exact where a league has both a W/R and a W/T slot, nobody at 0 offered for an empty slot, and a man on a bye counts 0. Fable: ready, Gemini: confirmed (3bee2c56). **Live Dec 30** (1f384ad4, the owner's push) |
  | Draft Board | Dec 14 | d990e3b, 34dd18e, 993a329, 360691b | Dec 14: nothing new; three first-pass claims withdrawn. Dec 14: 39fcaac and be3c345 confirmed; QB4-C1 (the runout chip said Contributor-or-better for QBs) fixed in a80b706, its check made independent of which chips show in deab696; Dec 14: a80b706, deab696 confirmed, nothing new. **Done** | none **Reopened Dec 23** (branch `in-between`): the tier-runout line when a model file is missing. Gemini, Dec 23: no blockers, then its read of the code. Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 24** (branch `draft-views`): the Players and Odds views, odds in the next-pick panel, real-draft averages. Gemini, Dec 24: six questions confirmed, no blockers. Checking its answers turned up one bug it had passed (a player nobody drafts kept his market spot); fixed, live with the rest. Gemini confirmed that fix the same day, no blockers; the one thing it couldn't tell (does the new check catch the bug?) was settled here by putting the bug back: it fails. Its note on the guard (one unmatched early name switched the fix off for the whole position) led to one more change: a name keeps only the nearest player's spot. Live 251b23a; Gemini confirmed it that afternoon, no blockers. Known and left: a misspelled early pick can still drop if he goes over a round past his spot, or if a player nobody drafts sits nearer to where he goes; the cure is his line in the alias list. **Done** **Reopened Dec 24** (branch `check-dec24`; "Every number on League, Trade Calc and Trade Chart against Sleeper" above): no code of its own; it takes the order and its note from the League tab. Gemini's pass, Dec 24: no blockers; Fable's still to come. Live Dec 24 **Reopened Dec 24** (branch `draft-list`, not live): the Draft list sort (J65). Fable's two reads, Dec 24: ship labeled, with the claim cut down; then S1 to S10, all taken (draft_list/PLAN.md). Gemini, Dec 24: no blockers on the first version, and S1 to S4 and S9 confirmed. **Needs its confirmation** of what came after: S10's outcome from the file, the weight's words, the older classes' line, "mkt N" as the whole class's place. **Live Dec 24, evening, before that confirmation** (the owner, asked whether to merge it to main ahead of the January test: "Yes"). Fable's sandbox, on the merge with main: check_draft_board 46 of 46, check_draft_list 21 of 21, check_draft_list_maths 35 of 35, lab 8 of 8. **Gemini confirmed all six that night, on the live code (a44f658): no blockers, every number and sentence in the note matches the lab's outputs.** It didn't read sim.c, older.py, second.py, live_on_b2s.py or market_orders.csv, and didn't run the browser checks (run here and by GitHub). Two leftovers from the 0.5 list in PLAN.md, not on the page, fixed. **Done.** Left open on purpose: the 2024 class in January decides whether the sort stays. **Reopened Dec 29** (branch `draft-night`, J71 and J72, not live): the draft-night list, "NN% there at" on the Draft list, the usual list's record at real prices. Fable, Dec 29: J71's tests not confirmed as written (the numbers reproduce, the +4% moved with the seed: withdrawn, the evening tested again in J72), the page ready after 11 points, all taken; its second look at the page: one fault (with one or two finished drafts in, a man the file doesn't list fell far down) and five small points, all taken, each with a test that fails on the old page. Fable on J72: confirmed with changes (every number reproduces; the evening's record, step 5 and the slide were worded too strongly, January's one-QB rule was too easy), all taken. Fable confirmed those mends on 440de135 that evening (its two small notes are in the next commit: January's script says what it reads and checks that the usual haul hasn't moved). Gemini read 59b6a670 (Dec 29): every number and sentence of the record matches, wording honest; not confirmed, five points. Mended: a man all finished drafts took could be left out of the file while 60 or more were in their first round; veterans in a league that drafts them dropped once three drafts were finished; the note says so when the evening's file is missing; the row's second line wraps on phones instead of cutting off the tier; opened outside the hub a one-QB league got superflex prices (older than this branch). Kept, with the reason: a man rated near the top whom one or two finished drafts skip keeps his place (a name spelled differently is likelier than a real fall, and he can be read on the board). Already on January's list: real NFL picks on the page that Saturday (JANUARY_PROCESS 17). Gemini confirmed the mends (1e07602a) that evening, nothing blocking; its two small notes are in the commit after (a lost connection redraws the note; a veteran can't stand in for a misspelled rookie). **Done; live Dec 29 on the owner's `push`: live now or in January.** **Reopened Dec 30** (branch `board-two`, not live): the rows, sorts and tier runout on Prospects 2.0. Neither Fable nor Gemini has read it; it goes live with January's switch. |
  | Profile Buckets | review and re-check, Dec 14 | 80a5551, b09f236, 813b726, 0d410ff (PB-F1 to PB-F3) | Dec 14: all confirmed; PB-F1 to PB-F3 fixed; 0d410ff confirmed, nothing new. Dec 14: 39fcaac (QB four tiers) and be3c345 confirmed, nothing new for this page. Then the QB Type column fix (9199178) and the QB type note in its blurb (a800129); Dec 15: both confirmed, nothing new. **Done** | **Reopened Dec 22** (branch `card-audit`, df9d41a; the Player card note under this table): the closest three comps no longer depend on whose were opened first (`wrmStatComps`, as the card). Gemini's pass, Dec 22, with the card: no blockers. **Done** **Reopened Dec 23** (branch `in-between`): the table's width is read at each draw. Gemini, Dec 23: no blockers, then its read of the code. Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push): J27, a class whose third season is over reads by what each man did. Changes nothing before Jan 12. Gemini's pass, Dec 23: no blockers, J27 can go now |
  | Profile Buckets as cards, one a tier (bucket-explorer.html `renderWRM`, `tierCard`, `wrmTierStats`, `wireWRM`, the `tc-` rules; tidy-frames.css, two rules less; check_buckets.mjs part 18, check_paths.mjs `P`, check_frames.mjs) on `bucket-cards`, not live: goes in with the switch to 2.0 | **none yet** | | Jan 1 2027, the owner, from a drawing: "Your new profile bucket mock up looks way better. Go with that." Waits for Fable, then Gemini |
  | Trade Log | Dec 18, Gemini (`trade_log_audit.diff`: trades.html, crawl_trades.py, trade-log.yml, check_trades.py, check_trades_page.mjs, 9cd3ccc~1 .. 267205f) | 9cd3ccc (crawler: next season's renewed leagues, the seed fallback, weeks since the last read; page: ?pid= by id, the Updated stamp), d14f688 (?pid= lock drops on a typed or cleared search; check_trades_page root path) | Dec 18: confirmed, nothing new (check_trades 22/22, check_trades_page 7/7). **Done** | **Reopened Dec 22** (branch `card-audit`, df9d41a; the Player card note under this table): one Back, not two, after a card's "See his trades"; a name whose Sleeper ID is another man's doesn't open that man's card. Gemini's pass, Dec 22, with the card: no blockers. **Done** |
  | Stats (Schedule Edge, Projections) | Dec 18, Gemini (Gate 1: `stats_audit.diff`, index.html + the projection / range builders, merge base 6539c9e .. 343c608; Gate 2: ranges on the blend; the D/ST drawer review) | 0d2828d (the Gate 1 cleanups); 4d11e1e (the D/ST range drawer on Schedule Edge → D/ST); ed82ff4 (`projRerender` redraws D/ST when proj.json lands; TE ranges on `qgbm_swap`, N136) | Dec 18: 0d2828d, 4d11e1e and ed82ff4 confirmed, nothing new; Gate 1 and Gate 2 (all four offensive positions on `qgbm_swap`) signed off. **Done** (January: recheck TE's lower tail on 2026; 2023 alone was 16% below P20) | Dec 18: Gemini confirmed b5d2705, 7c545fa (one stray `</td>`, fixed in 1608215, which Gemini confirmed), 29f2126 (Projections D/ST view), nothing else new. **Done** | Dec 18: Gemini passed the staged J10 / J11 / J17 changes (99bd2f0) and R51 (d75cd06); its one catch (a QB at 90%+ got the WR "Shown as 90%+" note) fixed in 4fbf968, which Gemini confirmed. **Done** | **Dec 19: Range column + scaled ranges (9cfc261) reviewed by Gemini: one null guard (rngOf on D/ST before proj.json loads; not reachable, renderProj returns first) and two cleanups fixed in the next commit (ad988c1 on the branch), which Gemini confirmed Dec 19 with nothing new. Dec 20: reopened for Fable review 5's live fixes (scorecard QB interceptions, Doubtful zeroed in projOf, model stamp per snapshot): 290e4f8; Gemini confirmed it, nothing new.  Dec 21: reopened for build_lines.py (a posted line is kept while the source is blank, and listed under `kept` with the last run that saw it) and build_proj.py (`fill_games`: the same guard for the projections' own read of the schedule; a team still without a line is named in a warning; lines-log.csv marks a filled line `kept` = 1, for next offseason's closing-line check): 2e70c0f, d0a97de, b2253cf; Gemini confirmed them, no blockers. Its suggested search (Dec 21) found no other live job reading upcoming lines from games.csv: kdst_log.py and build_streamers.py use lines.json, the report scripts use neither. January idea: a small tooltip on Schedule Edge when lines are kept.  Dec 21, later: reopened for the season-moments fixes (the 4+ games filter emptied the list through Week 3; played / playing now on Projections; offseason notes). Gemini audited and confirmed those on Dec 22 (league-audit), nothing blocking. **Reopened Dec 22** (branch `models-dec22`): the learned mix behind Proj, the Edge as Schedule Edge's default (Raw FPA / PAE unchanged), Role Forecast v3 and the 0–100 score on Players and the Usage Chart, retractable roofs. Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Done** **Reopened Dec 22** (branch `card-audit`, df9d41a; the Player card note under this table): a father's seasons no longer open or price his son (`statsCanBe`, N192: Marvin Harrison, Chris Brazzell). Gemini's pass, Dec 22, with the card: no blockers. **Done** **Reopened Dec 22** (branch `fixes-second-build`): old injury tags in Projections, kickers and the two-player comparison (N197); fourth-down stops in D/ST projections and Schedule Edge's D/ST. Gemini's pass, Dec 22: no blockers. **Done**, live Dec 23 (how often the old-tag rule is right: January, from the return dates logged from now on) **Reopened Dec 22** (branch `league-loading`; "While a league loads" above): only the words beside its scoring while a league loads. **Reopened Dec 23** (branch `in-between`; "The in-between sweep" above): the scoring line on every sub-tab, a stats file that failed, the day games count as played, a long team name in the roster menu. Gemini, Dec 23: no blockers, then its read of the code (since then: one list of tags, so a Doubtful kicker projects 0 and a Doubtful player's 0 stands alone; Next 3 and Next 4 stop at the league's final). Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 23** (branch `fix/dec23-top3`; "Three fixes from the Dec 23 audits" under this table): Travis Hunter's rows. Live Dec 23 on the owner's push. Gemini's pass, Dec 23: confirmed, no blockers **Reopened Dec 23** (branch `weather-report`; "Weather: a tab, and in Proj" above): the weather in Proj (QB, RB, WR, TE, K; `projWx` in `projOf` and `kProjector`), its chip on the rows, the words over the tables and over Schedule Edge's K view, the range box. Gemini's pass, Dec 23: confirmed, no blockers. Live on the owner's push **Reopened Dec 24:** Proj's team context (`mix.team`; build_proj.py, team_context.py, the note over the table, How it works), and the usage forecast's step toward his next game (`RF4_W`; also on the player card); first downs and yardage bonuses, in finished games and in Proj (`STATS_FD_TD`, `projOff`; only leagues that score them); the note over Projections folds behind How this works, with the scoring and build time in view (`data-projhow`). Same day: the range drawer's line for players shown under 5 points (`RANGE_LOW_V`, N227). Gemini's pass, Dec 24 (`Dec_24_review.zip`): confirmed, no blockers. Live Dec 24 on the owner's push. **Reopened Dec 24:** wording only, from Fable's review (the drawer's line, the usage forecast's note, the report card, two What's New entries). Gemini, Dec 24: all five confirmed. Live on the owner's push. **Done** **Reopened Dec 28** (branch `consensus-team`, not pushed; "Proj reads the expert consensus" above): the expert consensus ranks in Proj with team context kept on (`CONSENSUS_ON`, `mix.pick_model`, mix_model_team_cons.json), the note over the table (57.3% against Sleeper's 55.9% once the week's ranks are in), How it works (the rule, the report card, What changed); then the fixes from Opus's review (ranks matched to Sleeper's players before the model is picked, `load_model`'s checks, the log's field 11, the note's 57.3% with no team context and no ranks, the tooltip for an unranked player, the lead in the note); then its second pass (How it works said "usually Wednesday or Thursday" where the note says "usually by Wednesday"; the report card's line on the ranks by day). Checked by Opus 5.6 three times. **Gemini, Dec 28, on b592d17** (the review file: the brief, the builder and page diffs, the page's rates): confirmed, nothing new, on all five points asked (every state of the note; the tooltip, rule, report card and What changed against the printouts; `pick_model` and `build_mix`; the log's field 11; the note on a phone). Each was checked against the code before this row was written: the log's readers pick fields by position behind a length check (scorecard.py, build_streamers.py), and the note is folded at every width, which check_mix holds to at 390. Its one note, the −0.137 beside `CONSENSUS_ON`, was not out of date: that is the lab's scored number and −0.144 is the model as built; the comment now gives both (a comment only, no code). What its printout shows it opened: the brief, `1_builder.diff` (the first 12,000 characters and the mix.py part, so not the end of `snapshot()`), `2_page.diff` and `lab/page_rates.txt`; the tests, the docs, the ranges and the weekday files don't show as opened. **Confirmed by Gemini on b592d17. Live on the owner's `push`, Dec 28**, his exception to the playoff pause. Main had moved (Trade Calc's new cards, 9315007 to 9966618), so it was merged in first: one clash, two What changed lines, both kept; the merged tree differs from main in the build's 15 files only. On it test_mix_cons 18, test_mix 20, test_team_context, test_wx, check_mix 68, check_proj_ranges 85, check_syntax, check_site and check_tidy's computer half (235) pass; check_tidy's phone half has one failure on the builder's Mac ("360, in a wide font: the longest reads there can be fit") that main alone has there too. Main moved once more before the push went through (405ff04, the Safari styling fix): merged the same way, the same one clash, and on that tree the four projection tests, check_mix 68, check_proj_ranges 85 and check_syntax pass; check_site and check_tidy were not run again on it (the layout files are main's own, byte for byte). Gemini then read the merges and confirmed them (Dec 28), and GitHub's own checks on e745c44 all passed (the leakage audit, every site-checks job, the deploy). Open: the publisher's permission (NUMBERS N177); Weeks 16–18 and 2027 are the first fresh test. **Branch `dec28-fixes` (Dec 28, not pushed): a player who changes teams mid-week (build_proj.py), the Cheat Sheet's chance to play (ros_model.py, J31), the start / sit % on the League tab's Matchups (`muCall`), and wording in NOTES, NUMBERS and the runbook. Fable 5.2 checked it (Dec 28): the code is right, wording fixed after. Gemini confirmed 59f720a Dec 28 (`gemini_four_fixes_review.zip`), no blockers; its one aside: a fit on a position with only a handful of rows could stop with an error, which real seasons can't do (1,000+ rows a position). Live Dec 28 (be259bd).** **Reopened Dec 29: branch `no-practice` (NUMBERS N260), a point off a man who missed the last practice; two page lines (What changed, How it works → Projections) and the number itself. Fable 5.2 checked 467f3eb: no code fault, wording and two untested lines, mended in 56e9a49, which it confirmed. Gemini read 56e9a49: one sentence in How it works to mend (code words, and 6-point where the code says 5+), small ones, and the table's own note didn't mention the point; all mended in a3ac0a3, which it confirmed, nothing new (Dec 29, 8:41 am). Both checks done. Live Dec 29 on the owner's push.** **Reopened Dec 30** (branch `small-fixes`): Schedule Edge named a receiver or tight end who's Out with no tag beside him, while a back had one (`sfCrew` took a tag only from the depth chart's rows). Everyone named wears `injNow`'s tag now; check_se_roster has it at all four positions and fails on the page before. No rank or number moved. Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) (its small point taken: check_se_roster opens the page straight on receivers and on tight ends, so the tags' file has to be asked for and the list drawn again) **Reopened Jan 1 2027** (branch `close-calls`): in the last weeks Next 3, Next 4 and Rest of season run out of weeks, and in Week 17 all three showed what This week shows, with "Next 4" lit over "Week 17 matchups". A button that would repeat a shorter one is away now, and the lit one is the one whose weeks are on the page (`sameAs`; check_se_week has six points of the season). No number or order moved. None of Gemini yet |
  | Weekly Report | Dec 9 (W-01 to W-12, 6291ce0); Dec 18 full audit (WR-A1 to WR-A6, plain-text bundle) | Dec 18: WR-A1 (GV for older editions), WR-A2 (D/ST taken vs kicked off), WR-A3 (column's live-odds line), WR-A4 (5-95% clamp), WR-A5 (If he sits: this team's games only), WR-A6 (no change: both sides of the QB 6-pt grade match; N151), the find() / status() week note — commit below | Dec 18: Gemini confirmed 7f10c3e, nothing new. Dec 20: reopened for Fable review 6's wording fixes (tag records: players once, in-sample seasons, sources; see the note under Fable review 6): 15e7b96; Gemini confirmed it, nothing blocking. **Done** Dec 21: reopened for the starter-odds line (15e7b96 changed the column's wording and the New look's chip stopped reading it; "Next five weeks" ran past Week 18; both fixed, test_odds_line.py, N159): edf68ad (on main as 3f99cd0); Gemini confirmed it, nothing new (nit for the next touch: the method note says "starter odds", which the column avoids; "top-24 / top-12 odds" is clearer). **Done** | none **Reopened Dec 22** (branch `models-dec22`): only Streamers, whose projection is the shown number now. Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Done** **Reopened Dec 23** (branch `fix/small-risers`; "Small risers" under this table): a small riser the column wrote nothing about shows WATCH. Gemini's pass, Dec 23: confirmed, no blockers. Live Dec 23 on the owner's push |
  | Weekly Report → Movers → Usage 2.0 Beta since Dec 29 | **none yet** | | Fable checked the test behind it (J70, Dec 29: stands, wording corrected). Fable checked the page's code (Dec 29): lists, forecast and record right; six faults in the words under the cards and the team counts (a teammate out over 4 weeks or traded away, "either", suspended called hurt, N263's reason), all mended the same morning with a test each. 10:05 am: Fable confirmed the mends (765768c) and counted every first-look cell of Week 17 itself; two small faults and one sentence after that, mended (a teammate back since the listed man's last game, the namesake test, routes). Gemini read 0c5810b (Dec 29): **not confirmed**, though it recounted all 46 cards and 32 teams and every number matched. Six faults, all right and mended: "most likely to keep" for an order that isn't a likelihood, a teammate whose newest game went the other way, a man benched for weeks under "left early" (the rule changed after a test, J70 look 13), zeros for games not played, three sentences on the cards, N264's missing QB rates; most of its small points too. Gemini confirmed the mends (93d5225, Dec 29), nothing left that must change; its one small wording note ("now on IR") is in the commit after. Fable: the "left early" rule stands, same men in all 450 lists, nothing else moved. **Done.** Live Dec 29 on the owner's push ("push both"), named by the owner as an exception to "bug fixes only" before Week 18: a beta beside the Movers list, no live number moves | January: the list and the QB list on 2026; whether it replaces the Movers list (the owner) |
  | A league's new year (every page's bar, the league load, the League tab's draft order, the Draft Board's order) | Dec 24, with the change itself (branch `dec24`, live 0cf733a) | | Dec 24: Gemini confirmed all of it (`winter_review.zip`, 7484c31), no blockers, then the newest version (0cf733a): the Sync right after a renewal, both years saved, the weekly log, How it works. **Done** (it had reopened League, Draft Board and Trade Calc for the pick years and slots) | the first real renewal, looked at the day it happens |
  | Winter: the season in view, injury lists after the season, rookies nobody has yet (Scout & Waivers, Trade Calc, League, the player card and the chart; scripts/update-ktc.mjs) | Dec 24, with the change itself (branch `dec24`, live 0cf733a) ("Winter, checked against last winter's own price lists" above) | | Dec 24: Gemini confirmed all of it (`winter_review.zip`, 7484c31), no blockers, then the newest version (0cf733a): the Sync right after a renewal, both years saved, the weekly log, How it works. **Done** (it had reopened those pages) | Waivers, on the first day the 2027 class is on KTC (about Feb 17) |
  | Roster room (League → Draft & Picks) | Dec 24, with the change itself (branch `dec24`, live 0cf733a) | | Dec 24: Gemini confirmed all of it (`winter_review.zip`, 7484c31), no blockers, then the newest version (0cf733a): the Sync right after a renewal, both years saved, the weekly log, How it works. **Done** | none |
  | My Players (My Team → My Players) | Dec 24, with the change itself (branch `dec24`, live 0cf733a) | | Dec 24: Gemini confirmed all of it (`winter_review.zip`, 7484c31), no blockers, then the newest version (0cf733a): the Sync right after a renewal, both years saved, the weekly log, How it works. **Done** | **Reopened Dec 29** (branch `mine-new`): the page is a new one, from the owner's own list. Fable: ready (f2b82f0f). Gemini Neon, Dec 30: not yet, three blocking points, fixed that night (the note above). Fable on the fixes, Dec 30: they hold, one older fault (a schedule loop in Week 1) mended after bce0e89b. Fable on that mend (a9da9566): READY. Gemini on the same commit: two more blocking points and three small ones, fixed (the note above); the rest of the season's order is points a game so far, the owner's pick of Dec 30. Fable on that (5cea9cdb): READY. Gemini on the same commit: four more blocking points and four small ones, fixed (the note above). On those fixes (3bee2c56, Dec 30): **Gemini confirmed all eight, nothing new; Fable READY** (small: a league saved before this has no "best ball" mark until its next Sync). **Live Dec 30** (1f384ad4, the owner's push) (it also changed Matchups' lineup check and a D/ST's Week 1 opponent). **Reopened Dec 30** (branch `mine-new`): the leagues are one list instead of a row of buttons. **Gemini and Fable confirmed it (ece61d84). Live Dec 30** (14d4e467, the owner's push). **Reopened Dec 30** (branch `lineups-all`): the box over all saved leagues. Fable and Gemini on d0e145ae: not yet, three and five points, fixed the same day (the note above). On the fixes (0ac36364): **Gemini confirmed all of them, Fable READY**. Two of Fable's small points done after that (a deleted league is known whichever answer comes first; a word in How it works): **Gemini CONFIRMED** (c307039e). Merged with New layout as everybody's default (branch `lineups-live`, 1bcf4e37): **Gemini CONFIRMED 57f3b58e, Fable STANDS** (the box's words are the same with New layout on and off, nothing hidden or cut off at 360, 390 and 1280). After it only words and tests: an old Updates line, a real test of a league with nobody marked as you, and check_mine's part N, which failed whenever part M ran before it (a tag left in a shared list). Not taken: league names too narrow to tap (measured, 44 by 44 on a phone). Live as f06983dd, Dec 30, on the owner's "Push the lineup box"; the Updates sentence after 57f3b58e (562efedb) was read by Fable, not by Gemini |
  | Gemini's whole-repo audit and its review of two bundles, Dec 24 (the tab's note, saved leagues, TE 30-day change, kickers, the Auto fit, retries, the Draft Board on its own, the trade card's roster line, the Weather line, the draft order's notes; "Gemini's audit of the whole repo" above) | Dec 24, with the change itself (branch `audit-fixes`) | | **Gemini confirmed Dec 25: no blockers.** Live Dec 25 on c37655a; GitHub's run 51786352995 passed all five jobs. **The league-name fix it asked for: confirmed Dec 25, no blockers. Nothing here waits for Gemini.** Safari's engine passed the storage-off trip the same morning (run 51798809886); it had reopened Trade Calc, Value chart, League, Stats, Weather, Scout & Waivers, Draft Board, Trade Log, the New layout and How it works for it | the whole branch |
  | New layout, second stage: Trade Calc on one screen, the player card (tidy.js, tidy.css) | Dec 24, with the change itself (branch `tidy-next`) | | Dec 24: Gemini confirmed all of it (`tidy_stage2_review.zip`), no blockers, the two live faults with it (the header after a phone is turned, every page; the sheet's rules when a page loads with the switch on). Live Dec 24 on the owner's push. **Done**; the home page is still ahead | none |
  | New layout, phone: the bars with Rookies 2.0 open (tidy.js `tabNow`, `help`) | Dec 26, the owner's screenshot: Models tapped, Players still lit and Models' other pages missing. With Rookies 2.0 as the saved view the page hides every `view-*` section and shows `#rookBeta`; the bars went by `view-*` alone, so they stayed on the page before. Live since Dec 24. check_tidy never had that view saved; its part 9 does now (12 lines, all failed before) | | Dec 26: Gemini confirmed it at c1be365. Live the same day on the owner's push; Safari's engine agrees (143 of 143). **Done** | none |
  | Stats on a phone, the player cards and their Sort (index.html, `stCardsRender`, `ST_SORTS`, `#statsSort`, `a.xfpt`, `logInner(r, true)`, `colsOf`; dead `#stColBar` selectors out of tidy-look.css and tidy.js; check_tidy part `phone`, STEP=stats) | Dec 29, the owner, with a picture: Forecast, Usage, Box and Market "all seem like they show basically the same thing" (the weekly log under them never changed), then "just get rid of the 12 boxes ... That data is already shown at the bottom ... in the total row"; and "Open his card" "too tight with stuff above and below it" (live as 65666f0e). The switch and the boxes are gone: a card is name, team, games, PPG and Log. Under All the log had the All table's columns (no passing for a QB, no shares, no Role Forecast), so a phone's log has the player's own position's columns whatever the filter, and its Total row the forecast's PPG. The button was caught by the rule that makes names in running rows easier to tap (margins of -14px). Then "add to the sorting filter things like total pts, ppg, usage, xfp/g, xfp": Filters has a Sort menu (PPG, total points, Usage, xFP per game, total xFP, ± xFP; One week: points, Usage, xFP; no Usage for QBs). The number beside the name is the one sorted by, colored as in the table (totals aren't), and PPG stays under the name. Total xFP is xFP/G times his weeks with one, in the league's scoring. Found on the way, on every screen: "Under" then One week ran lowest first; Season to Last 4 undid a sort by points | | Gemini confirmed the cards at 67df67c1. On the Sort it found two ways to a list upside down under a menu that can't turn it ("Under" then "All vs expected"; lowest first on a computer, then a narrow window): both fixed, with dashes last by Usage and no count for over / under in One week, where its menu is away. Gemini confirmed at 5288a18d, no faults. **Dec 30, Fable, of 0e91b101 (the owner asked for its check after it was live): stands, no blockers;** 21,381 cards in three scorings held to its own arithmetic from the file. Its points, all checked here and fixed on branch `scout-compact`: in a week whose xFP comes out late, Total points and Total xFP covered different games and only the fold said so (now "xFP through Wk 15" over the list and "xFP · 13 G" on the card); three faults its tests let by (the totals' words swapped, Total xFP over every game played, Total xFP not carried into One week); 1999 to 2005 offered xFP and Usage with only dashes to show; a phone's Total xFP turned sideways left a table in an order no heading showed; the fold didn't say xFP leaves out yardage and first-down bonuses. Dec 30, Gemini, of c907655a: **confirmed**, with four points, all true and fixed: 2006 to 2012 have xFP but no snap counts, so Usage was dashes there too (and, found while checking it, ± xFP ran in points order: its floor needs snaps), so Sort offers neither before 2013; an old season picked on the sideways table lost "sorted by"; a clumsy phrase; the Buckets gray below. Dec 30, Fable, second look, of c907655a: the page stands in every late case it could make (one team or all, mid-season, null, 0, rows cut short); its points, fixed: the test let a dropped "± xFP · 13 G" by (now every card's count is held to the file), "no xFP yet" and the fold's sentence had no test, and in One week a dash didn't say why (now "xFP not in yet"). Dec 30, of 89cb8af3: **Gemini confirmed, no findings; Fable: stands** (live as d8cecb12). GitHub's phone and Safari jobs then failed on it: in their wider font the count beside "xFP/G" cut the PPG off at 360px. The count is on a line of its own now, the ± xFP box has less padding, and STEP=late reads every card in a wide font too: Gemini confirmed at b0039495, no findings (live as fc912dd0) | None. Left as they are, all small: before 2013 a computer's ± xFP heading sorts by points and Over / Under finds nobody, no one having the snaps the floor asks for (both older than this work); a phone sorted by Total xFP, turned sideways and put on 1999 to 2005, reads "no xFP this far back · sorted by Total xFP" over a list its tie-break has in points order (Gemini wanted the words kept, Fable finds them untrue there; the owner's call); "xFP not in yet" would be wrong of a gap in a finished season, and no file has one |
  | Trade Chart, a veteran's count of hit seasons ("7× 20+") off the rows (index.html, `bucketBadge(p, true)`; check_chart 10) | Dec 29, the owner, with a picture (live as 65666f0e). Table and phone list, both layouts; his price move doesn't take its place on a phone. The player card, League and the trade cards keep the count | | Dec 29: Gemini confirmed at 67df67c1; its three small test gaps closed (rows that could take a price move, buttons counted, a log's weeks colored alike under All). Dec 30, Fable, of 0e91b101: stands; the Updates line now says the count is under Outlook on his card | None |
  | New layout as everybody's default (tidy.js, tidy-frames.js `wanted()`; the phone's + League on a first visit, `.td-new`; tidy.css, tidy-look.css; index.html, words only; tests/site/look.mjs, check_tidy STEP=default), **live Dec 30 as ff461f01** | Dec 30, the owner: "make New layout the default for everyone". then "i'd just have everyone use the new layout and phase out the old". On for everybody, whoever had switched it off too: only 'off', which the switch writes since that day, is off; `?layout=0` / `1` count for the visit, on a framed page by itself too; a browser that keeps nothing is on | Every browser check was run on the new default (42 pieces): 36 passed as they were. It brought out three faults of the New layout's own, fixed: on a slow line Chrome drew the page before the look's sheets were in (a phone showed a half-built page); the player card's Stats tab kept its small print and lost its ? button when its file came late; Weather's table ran past its box under 360px, and at 390 in the font GitHub's machines have. Three checks read words that look says elsewhere, and three say now which look they want. Run whole again on 77ea1e64 with main (b428025d) in it, 74 pieces, both looks, Chrome and WebKit, the layout ones also in the font GitHub's machines have: all pass but one line known from before and also on the live site (at 360 in a wide font the longest "Season" read in check_tidy's base) | Gemini, of d57aa297: NOT YET. A first visit on a phone had no + League in sight, only behind the settings button, and four messages said "on a computer" of that button: fixed, with its small points. **Confirmed at b11e25b5**; its one cosmetic note (the button's shade after a tablet is turned) is fixed too. **Confirmed again at a008a8b4** (whoever had switched it off is moved too, the Updates line, main's "no league is built in" merged in), no blockers. Its small note (with no league saved the League tab on a phone had two blue buttons for the same window) is taken on `lineups-live`: the tab keeps its own. Fable, of d57aa297: stands, no blockers; five of its small points taken (a browser that reads but can't write now keeps ?layout=0 for the page, a framed page by itself with storage blocked too; tests for both, for the switch with storage blocked and for a card opened before its stats are in, each proven on a planted fault). Left: with the computer's sheet dead the switch still says on; nothing on GitHub runs with `LOOK=old`; page_log's look for "NaN" and the like doesn't see text folded behind the "more" links; two lab scripts that read the drawn page (second_build/read_page.py, scout_trade_values/rpt.mjs) were written on the old look, so a rerun wants `?layout=0`; if tidy.js itself doesn't load, a framed page has New layout inside an old-look hub. **Of a008a8b4: stands**, the merge done over by machine and nothing lost, the rule the same in both files over 48 combinations | Taking the switch and the old look out after Week 18 (the owner's decision, Dec 30; January list) |
  | New layout, Compact: Scout's buy and sell rows (tidy-look.css, two style rules; check_tidy `pc`, STEP=base, five widths) | Dec 29, the owner: "Trim those rows in compact" (live as 65666f0e). GitHub's computer layout job had failed on it: Scout in Compact 105px longer than the usual page, 100 allowed. The rows kept the usual page's 10px above and below where Compact's lists have 6, and the 28px position marks (stage 3B) added to that. Measured on a Mac, Compact against the usual page, before and after: 1280 +70 to -89, 1024 +98 to -61, 768 +145 to -31, 390 +135 to +23. Then (live as 0e91b101): on GitHub, in a wider font, 390 was still 135 longer; a phone's cards had 12px of padding on top of the heading's and the rows' own, gone in Compact now: 390 -185, 360 -185 (their second style rule) | | Dec 29: Gemini confirmed at 67df67c1; its three small test gaps closed (rows that could take a price move, buttons counted, a log's weeks colored alike under All). Gemini confirmed the phone cards' padding at 374536da, no faults. Dec 30, Fable, of 0e91b101: stands, nothing to fix here. Its point on the test GitHub's Safari job got that night (a fault of the page's could have switched the menu's shadow check off): the test now asks in an empty frame no page style reaches | None |
  | Profile Buckets, the tier window's list of every tier on a phone (bucket-explorer.html, five style rules under 640px; check_tidy `looks4`, `tierRows`) | Dec 29, the owner: "fix the small Longshot row" (branch `buckets-row`). Every row was 24px, with the layout on or off, not Longshot alone; in Safari's engine Longshot's count broke onto a second line, which made it 40px in the usual layout. The names were cut off too ("Cornerstone ..."). Now 44px, the range under the name, the bar gives way on a narrow phone | | Dec 29, Gemini Neon, of a26a264b: **confirmed, no blockers**, four small points, all true and fixed: the count "n = 237" half a pixel past its column in Safari's engine; the test could have read the window closed, and missed a rate or count out of its column and a name on two lines; a wrong pointer here. Second look, of 93020da2: **confirmed, no faults**. Live Dec 29 as 6ed35998. Dec 30, Fable, of 0e91b101: stands; the range and the count were faint in light in the usual layout (2.2 to 2.6 to 1, older than this row's work), now a darker gray that reads on the picked row too (Gemini, Dec 30: the first one was 4.15 to 1 there; it confirmed this one at 89cb8af3) | None. From 640px up the rows stay 24px, like the page's other rows there |
  | Every framed page's height and scroll (draft-board, prospects, bucket-explorer, trades, rookies-beta: one or two lines each; index.html, the two places that measure a frame, and an Updates line; check_frames.mjs) | Dec 30, the owner: "the draft list page keeps glitching and not scrolling right", with a recording (branch `frame-scroll`) | live as 304e74c7; Gemini's two points on `frames-two`, not live | **Gemini (Neon) on 3aaf1bc4, Dec 30: confirmed,** both cases closed and no new one found across the six frames; Fable, Dec 31: ready. **Gemini on 304e74c7, Dec 30: fix first, two small cases;** the scrolling itself, lists that grow, tab changes and a turned phone hold. (1) Real trades draws its cards before its frame's load event, which waits for the font: until then it sat in a 1,400 px box with a scroll of its own. (2) Four frames didn't notice room added under the page (Glass on: 26 px, 86 on Real trades), so its foot was cut off. Both came out the same here and are mended on `frames-two`, each with a check that fails without the mend. Left: a frame under 200 px keeps its old height (only Rookies 2.0's "didn't load" message; blank room, no scroll). GitHub's machine drew no finger swipe at all on Dec 30 (the bare page wasn't tried), which turned the check red; it now tries two ways, one at a time, and says so when even a bare page doesn't move. Fable on cc558eaa: not yet; the page change holds, the new test went red at random in Safari's engine, the hub ignored a change of exactly 1 px, and two of my sentences were wrong; mended after it. On 391515c4: ready. Not proven on a real iPhone: no simulator here, and Playwright's WebKit is the Mac's. The recording fits it (the frame's own scroll bar, as long as the frame; every swipe back to one spot), and the Weekly Report was mended the same way on Dec 9 | `frames-two`: Gemini to confirm, Fable to read |
  | New layout, the glass finish on everything else, DESIGN.md stage 5B: every button, menu, typing box, badge and tile on the main site, the player card, the windows and the six framed pages (tidy-look.css, tidy-frames.css, styles only; check_tidy part `rest`, `everywhere`; DESIGN.md sections 3, 7, 8) | Dec 29, the owner's three pictures (branch `tidy-glass-rest`) | Dec 29, Fable, four checks. Of 26e914f: no blockers; a switched-on button had lost its blue line, Real trades' two search boxes their focus ring, and the test let five wrong buttons through and never opened the Tier Grid. Of dd9fefb: the header's "?" was white on white on How it works, the test failed at its own 1024 size, three more ways past it. Of 865d3c87: all fixed, fine to show Gemini. Left as they are, both small: the picked name in "all the trends" (a blue line, as in the usual layout; the walk picks none), and the typing check takes any 1px outline. Of 39c94d76 (the answers to Gemini): every fix right in both themes and widths, fine to show Gemini; its test points done (part `rest` reads every button's words, `press` presses rows, sort headers and tick boxes too), which found four faint words in windows | Dec 29, Gemini Neon, of 2c75bd36: **not confirmed**. Hide others on the cheat sheet was white on white in light when on; two ways past the test and three wide exceptions; settings on a computer and Pause auto-sync had no switched-on look; disabled buttons darkened. All true, all fixed. Dec 29, second look, of 735d5756: **confirmed, no faults**. Live Dec 29 as 674a58b6; the owner looked it over: the one thing left was the small row in Buckets' tier window (the row above) | None |
  | New layout, the glass finish: every strip (the main site's, the player card's, the six framed pages'), Trade Calc's four buttons, the header's Blend / KTC / FC, the idea finder (tidy-look.css, tidy-frames.css; check_tidy part F `finish`, and the strips on every page of `looks3` and `looks4`; DESIGN.md sections 3, 4, 8) | Dec 28, the owner's picture (branch `tidy-glass-finish`) | Dec 28, Fable's check of 0cb2e4b: no blockers, eight small points. Fixed: Glass's blur is off every strip (the filters' sheet, the settings, the player card's tabs), a split strip's two ends close, DESIGN's words on what lights a button, and the gaps in part F (every team's ideas with Show more, a trade the page calls yes, the strip's own blur, the track against its card, every stop of the blue, each rule's class, pointer looks, the finish leaking into `newlook.css` or `glass.css`). Fable's recheck of a75fee9 the same day: all closed, three small points on the test itself, two fixed (a pointer look is known by what it sets too, and a blur on any track counts). Still gets past it: a leak into index.html's own styles, or one in those two sheets that names none of the finder's parts | Dec 28: Gemini confirmed it (`gemini_glass_finish_review_v2_NOT_NAME_CHECKED.zip`, read at f1af5eb), no blockers; it opened the two sheets, not the test or the pictures. After the zip only the test and this row changed: Fable read f756e9b and f1af5eb ("fine"), and its one point is 7a3c9e1. Safari's engine on a Mac at f1af5eb: 345 of 350 and 304 of 304, the five misses main's own. **Live Dec 29** on the owner's push (4593a30). GitHub's Safari job has failed on this check since; the cause isn't known yet (its log needs a login, so from the next push each failure is a note on the run too). It covers, in the New layout only, every page that has a strip: Trade Calc, Trade Chart, League, Stats, Scout, Year 2-3, How it works, the player card and the six framed pages | none |
  | New layout, class names brought in right behind the page's own (Trade Calc's cards, and the player card since stage 3A): tidy.js, the sheets, check_tidy `oneBuild` | Dec 28, GitHub's Safari job at 9966618 | | Dec 28: Gemini confirmed a98a78d (`gemini_one_build_review.zip`), no blockers. GitHub's Safari job after the push is the proof | none |
  | New layout, Trade Calc's cards: the short call and the two sides, both widths (tidy.js `tradeInit`, tidy-look.css; check_tidy `tradeCards`; DESIGN.md section 4) | Dec 28, the owner's two pictures | | Dec 28: Gemini confirmed 9315007 and 0eb4c94 (`gemini_trade_cards_review.zip`), no blockers. Live Dec 28 on the owner's push. GitHub's Safari job after it: 507 of 516 in the New layout part. All nine misses fit one bug of these cards (next row). To look at once live: small numbers in emerald and rose on an even trade, and a computer's swap button beside a tall trade | none |
  | The six framed pages in Safari's engine from 1024px up: right side cut off, New layout on or off (index.html, `frame-zoom`; check_tidy `groundOf`, and the wait for a sliding block's mark) | Dec 27, GitHub's Safari job after stage 4 went live | | Dec 27: Gemini confirmed a1205ca (`gemini_safari_frames_review.zip`), no blockers. Live Dec 27 on the owner's push. GitHub's Safari job after it: 439 of 444, all five the test's (WebKit 27.2 draws the pages whole; see "Which versions"). The test's fix and one changelog word (176bef8, branch `tidy-safari-test`): Gemini confirmed Dec 27, no blockers; live Dec 27. Safari job: 443 of 444, the miss a spot `groundOf` read in a card's shadow (Rookies 2.0). That fix (e0a1298, branch `tidy-ground-spots`; no page code): live Dec 28, Gemini confirmed it after, no blockers. The Safari job then was cut off at 80 minutes, 37 of them installing the browser, with nothing failed and the spot check passed at all five sizes; it gets 120 now. Not yet seen on a real Mac | none |
  | New layout, DESIGN.md stage 4: "Obsidian Glass" and Comfortable / Compact on the six framed pages (tidy-frames.js, tidy-frames.css, one line in each page; check_tidy `looks4`) | Dec 27, with the change itself (branch `tidy-stage-4`) | | Dec 27: Gemini confirmed 3b3a9ef, 12702b3 and 489adc5, no blockers. Live Dec 27 on the owner's push. GitHub's Safari job: 434 of 439, all five misses on the Draft Board (next row). A live draft hasn't been looked at in the new look | none |
  | New layout, DESIGN.md stage 3B: "Obsidian Glass" on every other page of the main site, the windows and sheets, and the phone's Trade Calc as approved Dec 27 (tidy-look.css, tidy.js `pillRows`, `words`, `.td-say`; check_tidy `looks3`, `phoneCalc`) | Dec 27, with the change itself (branch `tidy-obsidian-3b`) | | Dec 27: Gemini confirmed it (`gemini_obsidian_3b_review.zip`, read at 80dfd88), no blockers. Live Dec 27 on the owner's push. On GitHub Safari passed 387 of 388 and Chrome's phone half 217 of 218; the one miss, in both, is the row below | the framed pages are stage 4 |
  | New layout, phone: League's Roster room, two names in one cell (tidy.css `#roomCard td:has(...)`; check_tidy, check_sync, check_matchups) | Dec 27, the daily run on that day's prices: names on two lines sat 16px apart under 44px taps, so one could open the other's card. Lines 44px apart now, only in a cell with two or more. Three checks leaned on the day's prices and don't now: a Fit of 0, a Report whose takeaways are on nobody's roster, a close call instead of "If he plays" (branch `daily-prices-fix`) | | Dec 27: Gemini confirmed it (the diff in the chat). Live Dec 27 on the owner's push | none |
  | New layout, phone: the tabs under the title at 360px in a wide font (tidy-look.css `.td-tabs a`; Safari's job 40 to 60 minutes) | Dec 27, GitHub's own font: three or four tabs ran 9 to 12px past their strip, which slid. In the site's font they fit. The room beside each word is 4px at least now and grows to fill the strip (branch `tidy-tabs-fit`) | | Dec 27: Gemini confirmed it (the diff in the chat) | `NOINTER=1` measures about as narrow as Inter with no web fonts, so it can't show this; hide Inter from the machine instead. Live Dec 27 on the owner's push; GitHub green, Safari 388 of 388 |
  | New layout, DESIGN.md stage 3A: "Obsidian Glass" on Trade Calc and the player card, phones and computers; Comfortable / Compact (tidy-look.css, tidy.js `cardInit`, `pillAt`, `density`, tidy-pc.css grid) | Dec 26, with the change itself (branch `tidy-obsidian-3a`) | | Dec 27: Gemini confirmed it (`gemini_obsidian_3a_review.zip`, read at 0066d21), no blockers. Its one note, the call's rise in Comfortable with a font like GitHub's: rerun before the push, 137 of 137. Live Dec 27 on the owner's push. Safari's engine first runs it on GitHub, after the push | none |
  | New layout, computer: five pages show less at first (League Rankings, Trade Calc, Projections, Trade Chart, Scout; tidy-pc.css "what each page leaves out", index.html `.tp-only`, tidy.js `MORE`) | Dec 26, with the change itself (branch `tidy-simpler-2`) | | Dec 27: Gemini confirmed it (`gemini_obsidian_3a_review.zip`, read at 6506aed), no blockers. Live Dec 27 on the owner's push | none |
  | New layout, computer: Trade Chart without the two sources' columns; Projections' number in the page's font (tidy-pc.css) | Dec 26, with the change itself (branch `tidy-simpler`) | | Dec 27: in the diff Gemini confirmed (`gemini_obsidian_3a_review.zip`, main to 6506aed), no blockers. Live Dec 27 on the owner's push | none |
  | New layout: Trade Chart under Trade, Projections a tab under Players (tidy.js, tidy.css); the settings row, League's columns and Trade Chart's buttons in a wide font (index.html `#valBar`, tidy-pc.css) | Dec 26, with the change itself (branch `tidy-tabs`) | | Dec 26: Gemini confirmed it (`gemini_tabs_review.zip`, read at 7340393), no blockers. Live the same day on the owner's push | none |
  | New layout, DESIGN.md stage 2: the computer, Trade Calc and Trade Chart (tidy-pc.css, tidy.js `pc`, `#btnTidy`; and two phone lines in tidy.css: numbers `inherit`, the position bar clear at the top with Glass) | Dec 26, with the change itself (branch `tidy-computer`) | | Dec 26: Gemini confirmed all of it (`gemini_computer_layout_review.zip`, read at db01592), no blockers. The five buttons over the tabs while the page scrolls: checked every 7px to 140px at 1280 and 1024, they never meet. Live Dec 26 on the owner's push, before Week 18 at his word. Safari's engine hasn't run part P yet (only GitHub has it) | none |
  | New layout, DESIGN.md stage 1: phone fixes (tidy.css, check_tidy part S; "Stage 1 of DESIGN.md" above) | Dec 26, with the change itself (branch `tidy-phone`) | | Dec 26: Gemini confirmed all of it (`gemini_phone_fixes_review.zip`, read at 8fe5782), no blockers. Live Dec 26 on the owner's push (67d5454). Safari's engine agrees on the boxes, taps, numbers, hints and edges at both widths; one line failed on the test's own warm-up (13 parts there keep their font when the wide one goes on), which now counts only what shows words. One line after its review, `#uvSearch` and `#projSearch` 156px wide (144 cut the hint by 2px on GitHub's machines): Gemini confirmed it at 13b251b, Dec 26. **Done** | none |
  | New layout for phones (More → New layout: tidy.js, tidy.css; off unless turned on) | Dec 24, with the change itself (branch `tidy`) | | Dec 24: Gemini confirmed all of it (`tidy_review.zip`), no blockers. Live Dec 24 on the owner's push. Its one note, to match the sync label's "Live" exactly, would have shown the warning on every good sync (the label reads "Live + Auto KTC (Dec 24)"); the bar now goes by the label's color too (71b1a4a). The rank cells on League rows grow with the phone's font (41d7396: at 41px "WR #12" was a pixel or two short on GitHub's machines, whose Chrome and Safari draw with a wider font, and the first run after the push went red on that check alone). Gemini confirmed both that evening (`tidy_followup.zip`), nothing new; the site checks are green in every job, Safari's engine included. **Done** for this first stage; the home page, Trade on one screen and the player card come next | none |
  | The header on a computer (every page; "The header on a computer" above) | | | Gemini Neon, Dec 29: confirmed, no blocking point. **Reopened Dec 29** (branch `small-fixes`): the settings button's spoken name and tooltip said "New layout" was not in it. Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) | the button's `aria-label` and `title` |
  | Player card: the News tab | Dec 25, with the tab itself (branch `news-tab`; "The player card's News tab" above) | | Dec 25: Gemini read the first version: the page and the reader clean, no blockers; two notes on the workflow, both taken (one run at a time; not always on). Gemini Neon, Dec 29: the lighter workflow and watcher confirmed, no blocking point. **Reopened Dec 29** (branch `small-fixes`): a day with a new list of players and no news wasn't saved, so the list was fetched again at every run that day; it is saved now (test_watch, 19). Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) | watch.py's `listed()` and `due` |
  | League fixes and sync / loading fixes, Dec 26 (PRs #3 and #5, and f2f4c6c: every tab's league load, League, the News tab's retry) | Claude read both and tested them, Dec 26 | 09ed1d7, f732c5d, f2f4c6c | | Gemini Neon, Dec 29: right but for one blocking point, checked here and true. #3: names shown when an opponent or the draft-order lines are missing, picks known by team and not by team name, the uneven-trade count in Blend. #5: a first load with Sleeper down still gets player values, a failed news load tries again after 15 seconds, files that answer with an error count as failed. f2f4c6c: a re-sync Sleeper only half answers keeps the teams already up (with #5 alone a dropped rosters request took a league from 12 teams to 0). check_sync 209 of 209, 36 of them new. Live Dec 26 on the owner's push. **Gemini's point (Dec 29):** with Sleeper all down, a first load stopped at the league's own settings and never asked for the values, so the page stayed on its 12 built-in players; the note on #5 here said otherwise, and no test had looked. **Reopened Dec 29** (branch `small-fixes`): without the settings the load goes on with the ones saved in the browser: the values come up, the teams too if Sleeper gives them, the top bar still says Sleeper isn't all there, and the message says which of the two loaded. A league with no saved settings, a deleted one, and a re-sync of a league already up stop as before. An answer that isn't JSON (a hotel's Wi-Fi page) counts as failed for users, rosters and picks too. check_sync 223 of 223, in parts (`PART=F`). Fable: ready (1abe6049). Gemini Neon, Dec 30, on 25694436: confirmed, no blocking point. **Live Dec 30** (ef307274, the owner's push) |
  | Weather (Weekly → Weather) | Dec 23, with the tab itself (branch `weather-report`; "Weather: a tab, and in Proj" above) | | Dec 23: Gemini confirmed the whole tab (`weather_review.zip`, dd4b4c0), no blockers. Dec 23, 10:20 p.m.: the first live forecasts looked at (Texans–Eagles −16% QB to −3% RB, worked out again by hand). **Done** for what's live | the “Early look” wording (Dec 24, branch `weather-early`; a label, no number); the heat and snow wording (Dec 25, PR #2); the top gust and Week 18's unset times (Dec 29, `weather-small`; display only). Dec 29: Fable checked the last (a1c2ea0) and Gemini Neon confirmed all three, nothing blocking. **Done.** Left as it is, a wording idea of its own: the heavy-snow sentence could name its 32 games (the table above it does) |
  | Scout & Waivers | Dec 9 (S-01 to S-14, 31b5dff); Dec 18 full audit (SC-A1 to SC-A7, plain-text bundle) | Dec 18: SC-A1 (retry counter), SC-A2 (live-odds text), SC-A3 (fluke TD share on standard PPR), SC-A4 (By team filters), SC-A5 (one inactive chip), SC-A6 (alias joins from ALIAS_PAIRS), SC-A7 (tap targets already set at line 307; NUMBERS N148-N150) — commit below | Dec 18: Gemini confirmed 7f10c3e, nothing new.  Dec 21: reopened (owner: bugs first): injuries at every position in "Starts for you" and the week's fill-ins (weeklyInj skipped depth.json's `inj`), a just-hurt starter still counts in the injured-starters strip (FantasyCalc takes him to 0), "Immediate flex / spot start" by workload, not dynasty value (N160), status chip on waiver rows, no role chip on IR, riser cards show today's status, one "next healthy back" rule; check_scout_audit SC-B1 to SC-B6 (16 fail on 120d8ae). Second commit: a just-hurt starter is found by workload, not price (on all 60 teams of the owner's leagues, Dec 21: 53 of 69 hurt starters caught, 41 before; 13 flagged who weren't started, 4 before). Gemini read both in e28222d and 563188d, clean; the fill-in ranking that 563188d also had is held for January (branch scout-rank); the bug-only commits e28222d, 3b56cb2 (through 14ad771): Gemini confirmed them, nothing new.  Dec 21, later: reopened for the season-moments fixes (fill-ins leave out kicked-off players and stop after the league's season; a schedule reload loop from May to Week 1; "Loading" with a file missing). Gemini audited and confirmed those on Dec 22 (league-audit), nothing blocking. **Reopened Dec 22** (branch `models-dec22`): only the "Sched #N" chip, which ranks by the Edge now. Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Done** **Reopened Dec 22** (branch `card-audit`, df9d41a; the Player card note under this table): a riser's call moved into `riserCall`, shared with the card (same calls), and the "Sched #N" chip shows no rank until the betting lines are in. Gemini's pass, Dec 22, with the card: no blockers. **Done** **Reopened Dec 22** for the Cheat Sheet (owner; branch `cheat-sheet`): its code in index.html (`csData`, `csRank`, `renderCheat`), scripts/proj/ros_model.py and build_ros.py, the Tuesday step, the sub-tab click fix and `projLoad`'s wait. A second reader, before it went live, found later weeks far too high for players ruled out or on IR; fixed with counted return rates (PLAN_2.md). check_cheat 115, test_ros 24. Since the four fixes went live (Dec 23, branch `fixes-second-build`) it reads Sleeper's own tag from `projOf`'s row (`x.inj || x.was`), so its numbers stay the same under the old-tag fix, and its small print says what Projections shows now (check_cheat 119); Gemini confirmed those lines Dec 23. **Reopened Dec 22** (branch `league-loading`; "While a league loads" above): only three hints while a league loads. **Reopened Dec 23** (branch `in-between`; "The in-between sweep" above): Depth charts' first view, late injuries, the sell lists without their files, the lists on a turned phone, the Cheat Sheet's button in a league's last week, the day games count as played. Gemini, Dec 23: no blockers on `league-loading` and `in-between`, then its read of the code; confirmed that afternoon, `after_audit_2.zip` (`after-audit` adds: a waiver row opened out is remembered by player; the Sched # stops at the league's final). Gemini audited the Cheat Sheet itself that evening (`cheat_sheet_review.zip`, the live version, c66686b): no blockers. **Done** Left for January: J30 and J31 (the Cheat Sheet's rest-of-season model), J42 and J43 **Reopened Dec 23** (branch `fix/dec23-top3`; "Three fixes from the Dec 23 audits" under this table): "Starts for you" needs this week's projections. Live Dec 23 on the owner's push. Gemini's pass, Dec 23: confirmed, no blockers **Reopened Dec 23** (branch `fix/small-risers`; "Small risers" under this table): those risers read WATCH, not BUY. Gemini's pass, Dec 23: confirmed, no blockers. Live Dec 23 on the owner's push **Reopened Dec 23** (branch `weather-report`; "Weather: a tab, and in Proj" above): no page code; the Cheat Sheet's this week and the waiver fits read Proj, Streamers the logged number (build_streamers.py: a fallback for a run without the mix). Gemini's pass, Dec 23: confirmed, no blockers. Live on the owner's push **Reopened Dec 24:** the Cheat Sheet's later weeks count first downs, yardage bonuses and long touchdowns in leagues that score them (`csRate` through `projOff`). Gemini's pass, Dec 24 (`Dec_24_review.zip`): confirmed, no blockers. **Done** **Reopened Dec 24** (branch `check-dec24`; "Every number on League, Trade Calc and Trade Chart against Sleeper" above): the likely drop can be a player with no trade value (`freeCuts`). Gemini's pass, Dec 24: no blockers; Fable's still to come. Live Dec 24 **Reopened Dec 29** (branch `depth-hurt`; the owner: Kyle Monangai was missing from the Bears' depth chart): Sleeper drops a hurt player down its list (Monangai from RB2 to RB7), and Depth Charts moved the hurt to the end and showed four names, so he fell off. Now the hurt go highest trade value first, and past the fourth name everyone hurt who has a trade value or an owner in the league is listed ("also out"), by position and by team; My teams and Available count them. Display only; the 🧲 rule is unchanged. check_scout_audit SC-E1 (12 lines fail on the page before it). Fable, Dec 29: the page is right and nobody healthy moves (old against new on the real file, every view); fix first, two test lines that couldn't fail and the footnote with no league in: done; second pass, one more test line that couldn't fail (My teams now has a room only the also-out man finds; each half of the filter, broken alone, is caught): done, and Fable confirmed it. Live Dec 29 on the owner's push. **Gemini's confirmation, Dec 29: the page is right, one blocking point, checked here and true (branch `scout-fix`):** 36 of the 203 men listed out or on a reserve list with a team (Sleeper's players file, Dec 29, 10:20 p.m.), all receivers, Puka Nacua and Terry McLaurin among them, weren't in data/depth-chart.json at all, so the Updates line promised too much. Sleeper keeps a receiver's place in the order on injured reserve and drops his side (LWR / RWR / SWR), and `buildDepthChart` kept only men with one. They are in a list of their own now (`off`), which Depth Charts alone reads: by position they join the others who are out, by team they get a WR line. `teams` is the same to the letter, so the projections' ids, the streamers, the weekly column, the magnet and Next up see what they saw. Its small points taken: the footnote says it (How it works' own list of the by-team lines, and the footnote's "a WR line", which is only for the men with a trade value or an owner, 24 of the 36: branch `small-fixes`); left: a healthy fifth receiver isn't in the four shown by position. check_scout_audit SC-E2 (the builder and the page; five broken pages, each caught). Fable, Dec 29: ready, nothing blocking (ten more broken builders and six broken pages, each caught; every healthy man's row the same, old page against new). Live Dec 29 on the owner's push. Gemini Neon, Dec 29: confirmed, no blocking point. **Done** but for the words above. Fable's notes for the Scout work: depth.json keeps five backs a team, and Schedule Edge's pair of backs can name one who is Out **Reopened Dec 30** (branch `small-fixes`, wording only): the "30d riser" chip's tooltip says it was tested (J81, N148) and isn't a reason to add a player; the chip and the order stay as they are until January. Gemini Neon confirmed the "WR line" words Dec 30. Fable: ready (e88cf40c). Gemini Neon, Dec 30, on e88cf40c: confirmed, no blocking point. Fable's small points after that (39565b85: the tooltip names its seasons): Gemini confirmed those too. **Live Dec 30** (ef307274, the owner's push) |
  | How it works | not yet (number check by Claude, Dec 18) | Dec 18 number check: report card (Proj: the 2013 training start, N1; top-24 odds: the first unseen 2026 check, N43; the RB pinned-scorecard comment) and What's next (B2S per-mark fit, the three staged JAN changes, the odds refit, kicker forecast wind) | Dec 18: Gemini audited 2e43681 (Streamers source, comments, glossary drift, What's next); fixed in 80ee989 | Dec 18: Gemini confirmed 80ee989, nothing new. Dec 21: reopened for the projection scorecard's rule (its live line): everyone with an offensive snap is graded, not only stat lines, and every logged week restated (20f7488); follow-up e998d14 (fallback on team + name, qb_int_rule guard, 16-check test); Gemini confirmed e998d14, nothing new. **Done** | none **Reopened Dec 22** (branch `models-dec22`): the Projections, Role Fcst, Schedule Edge and K rules, three report cards, the changelog and What's next. Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Done** **Reopened Dec 22** (branch `fixes-second-build`): the Projections, Matchups and Schedule Edge D/ST rules and What changed. Gemini's pass, Dec 22: no blockers. Changed after it, waiting for its confirmation: a few words in two What changed lines. Live Dec 23; Gemini confirmed them that morning. **Reopened Dec 23** (branch `in-between`): the Auto line, the changelog. Gemini, Dec 23: no blockers, then its read of the code. Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 23** (branch `lineup-check-dec23`): the Matchups rule and one What changed line. Live Dec 23; Gemini confirmed it, no blockers. **Reopened Dec 23** (branch `kickoff-dec23`): a few words in both. Gemini confirmed them that day; live Dec 23. **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push): two What changed lines. Gemini's pass, Dec 23, with the card: no blockers **Reopened Dec 23** (branch `fix/dec23-top3`; "Three fixes from the Dec 23 audits" under this table): three rules, one glossary line, three What changed lines. Live Dec 23 on the owner's push. Gemini's pass, Dec 23: confirmed, no blockers **Reopened Dec 23** (branch `fix/small-risers`; "Small risers" under this table): the BUY and WATCH badges, one What changed line. Gemini's pass, Dec 23: confirmed, no blockers. Live Dec 23 on the owner's push **Reopened Dec 23** (branch `weather-report`; "Weather: a tab, and in Proj" above): the Projections, K projected points and Weather rules, their one-liners, two What changed lines, one What's next item out (kicker wind) and one in. Gemini's pass, Dec 23: confirmed, no blockers. Live on the owner's push **Reopened Dec 29** (branch `small-fixes`, wording only): two report card lines (the Trade Finder's goals, the Fit score), the by-team list, two What changed lines; every figure in them tied to the tests' own files by check_calc_tests. Fable: ready (1abe6049). Gemini Neon, Dec 30: every figure right but one, and it blocked: the Fit line said "432 teams in made-up 12-team leagues", but 108 of those are in the 24-team leagues, which its two numbers leave out (partner.py averages A, C and D). Checked here against partner.py and out/partner.txt: true, and the test had held the same mistake. It says 81 leagues, four teams in each, now, worked out from the printouts. "No goal did clearly better" is "No goal passed its test". Fable: ready (e88cf40c). Gemini Neon, Dec 30, on e88cf40c: confirmed, no blocking point. Fable's small points after that (39565b85: "two contenders and two rebuilders in each"): Gemini confirmed those too. **Live Dec 30** (ef307274, the owner's push) |
  | Keeper page (keeper.html) | removed Dec 20 (owner); the menu links to the redraft-trade-calc site | — | — | — |
  | Rookie trackers (rookie-wr / rb / te-tracker.html) | Dec 18, Gemini (RT-A1 to RT-A8, plain-text bundle) | RT-A3 fixed (refresh_rookies.py builds as of the season before when the new season's weekly files aren't out; tests/refresh/check_missing_season.py) | Dec 18: Gemini confirmed a217099, nothing new. **Done** (RT-A1, A2, A4–A8 and the JSON / retire decision deferred on purpose: "Rookie trackers after January") | none |
  | Player card (shared, every tab) | Dec 9 audit fixes (d91d490, patch 83); parts inside the Prospects audit (4546c68) | 493310f's Week N proj line | Dec 18: Gemini confirmed 493310f's card hunk with 183deb5. No row of its own until now: the whole card goes in the full-site pass | the whole card as one piece **Reopened Dec 22** (branch `models-dec22`): Role Forecast v3 and its tips. The finish odds are what the live page shows (`rfComp` = v2 on every game). Live 2e0feab, 4f8370d; Gemini confirmed them Dec 22, no blockers. **Dec 22, evening: the whole card audited as one piece by Claude (owner) and its bugs fixed (branch `card-audit`, df9d41a; the Player card note under this table). Gemini's pass, Dec 22: no blockers, signed off. Done** **Reopened Dec 22** (branch `fixes-second-build`): the Week N projection line reads the new tag rule. Gemini's pass, Dec 22: no blockers. Changed after it, waiting for its confirmation: "was Out" beside that projection, and the line under the finish odds. Live Dec 23; Gemini confirmed both that morning. **Reopened Dec 23** (branch `in-between`): two lines for a file that didn't load. Gemini, Dec 23: no blockers, then its read of the code (since then: why a Doubtful player has no range). Gemini confirmed it that afternoon (`after_audit_2.zip`). **Done** **Reopened Dec 23** (branch `card-dec23`, live Dec 23 on the owner's push; "After the push" in the note): a card opened before the values are in, Running hot's record, the namesake cap; J27 (section 8), from Jan 12. Gemini's pass, Dec 23: no blockers, J27 can go now. It asked for one guard, added after its pass: a prospect's card opened early can't become a namesake's. Gemini confirmed the guard the same day **Reopened Dec 23** (branch `fix/dec23-top3`; "Three fixes from the Dec 23 audits" under this table): no code of its own; Hunter's stats, Role Forecast and finish odds. Live Dec 23 on the owner's push. Gemini's pass, Dec 23: confirmed, no blockers **Reopened Dec 23** (branch `fix/small-risers`; "Small risers" under this table): the same risers' call. Gemini's pass, Dec 23: confirmed, no blockers. Live Dec 23 on the owner's push **Reopened Dec 23** (branch `weather-report`; "Weather: a tab, and in Proj" above): the weather chip on the Week N line. Gemini's pass, Dec 23: confirmed, no blockers. Live on the owner's push **Reopened Dec 29** (branch `weather-small`): a man with no game yet this season shows his Week N projection too; the panel had stopped at "No 2026 regular-season games". Found by the card check going red on GitHub that day (saved Week 14 stats under the new Week 17 projections: Mixon, Howard, Allar, Leonard, Milton); on the live page no player was missing one (368 rows compared). Fable's check: a man with no projection had gained a Schedule Edge chip by itself; mended, with a test. Its second: with no league saved the card never asked for the projections; mended, with a test (4cf016c). Fable confirmed a1c2ea0 and Gemini Neon the same evening, nothing blocking (it noted the new line sits a little tight under the one above). **Done** **Reopened Dec 29** (branch `card-games`): every week on the Stats table, Snap% beside points; the same in the Stats tab's log (that page too). Fable's checks, three passes (ten points, then one, then ready); live Dec 29 on the owner's push. Gemini, Dec 29: fix, one blocking point (weeks he played without a stat read "No offensive snaps") and five small ones: done on `card-played`, live Dec 29 (Fable: ready; the owner's push); Gemini Neon, Dec 29: confirmed, no blocking point. **Done**; one word left over (`small-fixes`): a season file that answers with an error counts as failed **Reopened Dec 30** (branch `mine-new`): Overview's new block with his ranks, his game and the forecast. Fable: ready (f2b82f0f). Gemini Neon, Dec 30: every number's source right, one blocking point (dots for good when the NFL schedule doesn't load), fixed that night. Fable: ready, Gemini: confirmed (3bee2c56). **Live Dec 30** (1f384ad4, the owner's push). **Done** |
- **Three fixes from the Dec 23 audits (branch `fix/dec23-top3`; live Dec 23 on the owner's push).** Opus's site audit and its check of Fable's audit found them; Gemini read the code, recomputed the counts and
  confirmed all three as bugs, and warned how each fix could go wrong. No model, weight or projection formula changed. (Their fourth, Schedule Edge's Week 18, went live that afternoon from
  `after-audit`; this chat's own checks of it pass there too: the windows, two leagues that end in different weeks, and Week 18.)
  - "Starts for you" (`lineupFit`, `pickupPts`): he has to make the lineup on this week's projected points and, with everyone healthy, on redraft value. It was value both times. On Dec 23, over all 60 teams of
    the four leagues, 228 tags, 120 of which didn't raise the team's best projected lineup; now 108 and 0. One who makes it this week only is the "Wk N fill-in" (19 before, 135 now, all of
    which raise it; the median gain is 1.2 points). From Monday, when waivers look to the next week and the projections are still last week's, the Cheat Sheet's number for that week stands in. While they
    load there is no tag; if they don't, value decides, as before. Points and values are never mixed in one lineup.
  - Travis Hunter: nflverse lists him at CB, so build_stats.py dropped his rows and the snap-count step put his games back with zeros. A player listed elsewhere now counts at the position that step gives
    him (`offense_pos`). In 2026 that is only him (12 catches for 123 yards, 6 carries for 45). Fullbacks the snap counts list at FB stay out: the site's own list calls six of them RBs.
    data/stats/2026.json has his entry from the new builder and is otherwise the file that was there. Left for January: J42.
  - The offer check says "Lopsided your way", not "Likely rejected" (N201).
  - Tests: check_scout_audit 50 (7 new at each width, 5 fail before), tests/proj/test_two_way.py (5, 2 fail before).
  - Gemini's confirmation (Dec 23, 6 p.m.; `Dynasty_fixes_for_Gemini.zip`, eb1289d): all three confirmed, no blockers. It recounted the tags, the trades and Hunter's rows, and agreed on no smallest gain for a fill-in (that would be a new
    hand-set number). Known and left: on a game day a starter who has already played still counts as if he could be swapped out, as before.
- **Usage 2.0 Beta on the Weekly Report (Dec 29, live on the owner's push; owner: "Its goal is to show players who are upgrading and downgrading their usage").** Movers gets a switch: Movers (as it was, still the
  one that opens) or Usage 2.0 Beta. 40–47% of a typical change on the Movers list came from points scored in the Week 14–16 editions, and it averages three games, so it misses most one-week changes and says little about why.
  - What it adds: lists picked by a forecast of usage with no points in it (N261), quarterbacks (N262), players hurt or gone early kept apart and a line on which teammate was out, back or losing work (N263), and Team by team
    (every team's backs and receivers: season, last 3, newest week; first looks from FTN's charting, inside-10 carries, end-zone targets).
  - Files: scripts/report/build_usage.py (weekly, from stats-refresh.yml), fit_usage.py + usage_model.json (frozen; once a year), data/reports/usage/<season>-wNN.json. Nothing else reads them; if the step fails the rest of the report still goes up.
  - The record is J70 (swarm/dec-updates, scripts/backtests/usage_moves): better than the Movers list in 10 of 10 seasons, 2016–2025. What didn't pass: taking the points out of today's score, a newest-game list, 14 other
    versions of the forecast, a personal "chance it lasts", a smallest move for QBs. 2026 hasn't been scored.
  - **For January's grading:** a saved list isn't quite the tested one. On the day of the run a riser or QB Sleeper lists as out (or doubtful, suspended) is taken off and the next man moves up, and Wednesday's rerun writes the file again
    with that day's injuries. The test had no injury lists. Grade the rule itself from data/stats (`fit_usage.py --grade`, as J70 did), and the saved files beside it, not instead.
  - First looks go game by game: FTN charts a game or two late. A game not charted yet leaves the newest and last-3 numbers blank for its two teams, and out of their season share (N263).
  - First looks need the credit "FTN Data via nflverse, CC BY-SA 4.0" on the page. Routes run aren't there: nflverse has them only after a season.
  - The ideas come from what two analysts' weekly usage reports show for free; no numbers of theirs are used.
  - Tests: tests/report/test_usage.py, tests/site/check_usage.mjs (both in site-checks.yml).
- **Small risers read WATCH everywhere (Dec 23, branch `fix/small-risers`; owner, asked WATCH or BUY: "go with that", WATCH).** The fifth of those bugs. The report's column tags a riser WATCH when he's expected
  under 8 points (N44) but writes nothing about the smallest ones, and Scout called those BUY. `riserCall` (Scout and the player card) and report.html's `upTag` now give a riser with no note the column's own line.
  - Size: the last four editions had 29 BUY tags on Scout; 15 of them (3 to 4 an edition) become WATCH, and nothing else on Scout moves. In the report 18 men with no tag get one: those 15 WATCH, and 3 whose newest game fell off, WAIT A GAME (already so on Scout).
  - Not a finding that small risers lose. The value record leans the other way for cheap ones (75% of risers under 4,100 gained, 57% of pricier ones). It splits by price, not by expected points: R24 grades the tags.
  - Tests: check_scout_audit SC-D1 to SC-D4 (D1 and D4 fail before), check_report (one check, fails before). Gemini's pass, Dec 23 (5cae7bd): confirmed, no blockers. Live Dec 23 on the owner's push.
- **Small things the two Dec 23 audits found, not built (next touch).** Trade Chart tags cut mid-word on a phone (22 at 390 px); the QB rookie tab lights Models, not More; Profile Buckets slides sideways under about 352 px; two rookie
  AUCs on How it works 0.01 low; the scorecard's RMSE averages weeks and counts 33 teams; three lines here still describe keeper.html. The owner's calls: the trade card counting "this season" past the deadline; the pinned header on a
  sideways phone. Every finding, with its size, is in the owner's doc "Fable's audit checked, and one fix list"; the model ideas are J44.
- **Player card audit, the whole card (Dec 22; owner: "Parts of it have been checked, but never the whole card"; branch `card-audit`).** The five
  kinds of card (current player, draft pick, past player, prospect, stats only) read against their source files, against every tab that shows the same
  number, and at each point of a season. No model, projection, odds or ranking changed; the only calls that moved are the card's copies of Scout's (4
  risers). tests/site/check_card.mjs, 108 checks (65 fail on 32553f2); check_moments.mjs opens one card of each kind at every moment and with every
  failure.
  - Whose stats: a past player is matched by stats ID (`statsGidOf`), not by name and position. Seven cards mixed namesakes (Mike Williams 2017 had
    two others' 2005–2014), 21 men listed at another position read "No NFL stats" (Cordarrelle Patterson), fathers' seasons opened sons (Harrison,
    Brazzell), an undrafted rookie was offered every season since 1999. A past WR valued as a TE today links to that card (Waller, Higgins). Outside
    check: the league hands its IDs out in order, and all 160 men found by name have one from their own draft class.
  - Years 2–3: a Year 2 hitter's line named this season's PPG as the hit (Bo Nix 17.3, the hit was 20.9 in 2025). Once a class's Year 3 is over the
    card shows what he did, not the odds he had after his rookie year (about 50 cards from mid-January).
  - Calls: a SELL badge over a contender BUY or HOLD says why both can be right (`pmnWhyBoth`; it names the year the SELL odds are for, so it holds in
    the offseason too), as do hot and cold flags; a riser's call is Scout's (`riserCall`; 4 of 15 differed); the report's calls end six weeks after
    the edition (N193).
  - Injuries: no finish odds on IR / PUP / NFI / suspended, a line under them when he's Out or Doubtful, Questionable without opening Scout first.
  - The season: "Last season" from the spring day Sleeper moves to the new one to the Tuesday after its Week 1; a projection reads played / playing
    now, last season's, or season over; a drafted rookie isn't "not drafted yet"; the ladder says which seasons it counts and when the newest joins.
  - Late files: an open card redraws when the schedule, the betting lines, the depth charts or Sleeper's season come in, and shows no schedule rank
    until then (it kept a rank by raw points allowed). It keeps the folds he opened.
  - Where two models disagree the card says so, and nothing else changed: J26.
  - Checked, nothing wrong: ranks (KTC 464, FC 398), 7-day moves (831), SELL badges (482), tier tables (18), track-record lines (43), 1,522 Profile
    Buckets rows, 1,023 Rookies rows, 538 Trade Log names; 1QB, half-PPR, TE-premium and 6-point leagues; phone Back.
  - Gemini's pass on the whole bundle (Dec 22): no blockers, signed off. Its points, each tested here: (1) the SELL line's year "assumes PPG_SEASON +
    1 matches the active season": wherever the card prints a percent, both name the same year (78 of 78 lines at 7 points of the year); the 27 without
    a percent (under 8 games: Jacobs and Adams now, everyone in Weeks 2 to 9 of a new season) rest on age alone, so the year goes there (J28). (2)
    "Running hot" reads as a certainty: it says "may" and "usually", and its record is printed under it; left. (3) Two namesakes from one class at one
    position can't be told apart without an ID: true, and there is no such pair among the 160 (check_card goes red if one turns up). (4) The card is
    quieter than Scout "briefly": it is mid-February to late September (J28). (5) J27 "past Jan 12 avoids shifting" calls: the reverse, see J27.
  - After the push (Dec 22-23, branch `card-dec23`). **An id is a place in `P`, and every load builds a new `P`**: from one day's FantasyCalc list to the next, 85% of the places hold another
    player, 51% of the top 50 (29 updates, Nov 27 to Dec 22). A trade set on Dec 21's values, Drake London for Ashton Jeanty, read Jordan Love for C.J. Stroud on Dec 22's. Found on this branch and on
    `league-loading` the same night; the fix that went live is that one's (`movePids`), and this branch's own was dropped. Anything new that keeps an id across a load has to go through it. What it
    left, all in the seconds before the first load lands, or for as long as Sleeper doesn't answer:
    - The 12 built-in players carry no Sleeper ID and no KTC key, so their cards said "No 2026 regular-season games." and "not on KeepTradeCut" (under a KTC value). `statsPid` matches by name and position
      while nobody in the pool has a Sleeper ID, and the Value tab says the values haven't loaded (`ktcMissing`).
    - Everyone else's card said "Not in today's KTC or FantasyCalc values", and still said it once the values were in. It says they haven't loaded (`poolBuiltIn`), then turns into his own
      card (`pmOwnCard`): a stats card by the stats file's own Sleeper ID for him, as a tap on his row finds him (by name, a retired father's card became his son's in a first draft: Marvin Harrison);
      a past player's or a prospect's only if the valued man's own card reads the same model row. That guard is from Gemini's pass (Dec 23): a prospect with no odds yet isn't in the by-name lookup, so any
      valued namesake without a row of his own passed for him. It had asked for the draft class to match; the row itself is stricter. Nobody was open to it that day (0 of 1,522), and the same 407 still
      turn into their own cards.
    - A name typed in the header search or the calculator's before the load, and tapped after it, opened or added whoever had his place by then (Josh Allen: Jahmyr Gibbs). An open list is drawn again.
    - check_card parts `nosync` (7 checks, 3 fail on the live page, e318bdb) and `resync` (15, 6 fail). The lists on screen were right already: no name or + button on 11 screens points at another man after a load that
      changes the order, and `resync` goes red if one does.
  - From a review the owner passed on, Dec 23 (same branch; each point checked first). (1) "Running hot: … his trade value usually beats similar players'" was said
    without a look at the record. True today (70% of 198 flags), but it would have stood with any record or none: it quotes the edition's number now, and says nothing
    at half or under. (2) A past player found by name alone could take a namesake who came along any number of years later: at most 4 now (N192). Nobody was wrong today;
    90 drafted men with no stats were open to it. (3) check_card's Week 1 check waits for the new season's schedule: done that night on `in-between` (c56f154). (4) J27: see section 8.
  - Left on purpose: J26, J28; the Weekly Report's links carry a name and a position only (no two valued players share a name today); a lottery pick's
    odds can add to 99 or 101 from rounding; Sleeper's live injury feed and the morning file can differ for a few hours.
- **Profile Buckets audit fixes (Dec 14, Gemini's Profile Buckets review and re-check, verified here on the page's own code).**
  - Status: a player's Hit is a season at his position's headline mark, the count the rates and the tier popup use. The
    card read `r.up`, which for TEs is the 17+ flag, so 24 finished TEs with 12+ seasons (Goedert, Engram, Njoku, LaPorta
    ...) read Bust.
  - Unfinished classes: Bust / Miss and "starter only" only once a player is rated (3+ finished seasons). `settled`
    (`up` set) covers the 2024 WR / RB / TE class after two seasons, so 60 of them read Bust and Miss (Marvin Harrison
    Jr. ...); they read Year 3 / Pending / "so far" now. The seasons line's "so far" follows the same rule.
  - Same-tier comps: misses are finished players who never had a season at the headline mark (the TE 17+ flag and
    unfinished classes could land in it; on 9674ead Jordan Love, a QB who hit 20+ after Year 3, was one).
  - Year 2-3 odds: the page reads rookie-y2.json the hub's way (Y2IDX): a Year 2 / 3 player's live stage-2 number is
    the one shown, and the window is Years 1-3 (the 2024 class's Year 3 odds were dropped). The card and Compare
    showed the end-of-rookie-year number beside a live one in search (Matthew Golden 7% vs 99%). Compare's second row
    is the position's starter mark (WR / RB 12+, TE 10+, QB 16+; it said "12+" for all), the headline lists QB 20+, and
    the footnote names the Year 2-3 model's current inputs. The ranked summary's rule is unchanged.
  - F14 part: the big board's nicknames (`BOARD_ALIAS`, a fourth copy of sync_boards.py ALIAS, merged into the hub's
    alias table) so the draft's "Hollywood Smothers" keys to Daylan Smothers.
  - Small: three sub-tab columns (was four); QB "% carries" is "% of team rush yds"; the Classes summary says "3+
    finished NFL seasons"; the FA chip's year and the popup's "through 2023" follow the files.
  - Numbers: Compare's ladder, TE 15-NN, comps, ranking settings and the share cap (N114-N118; R58).
  - Not changed: the `dtc-open-player-miss` listener already checks the origin (Gemini retracted it).
  - Tests: check_buckets.mjs sections 7-13 (48 checks; 10 fail on 9674ead).
  - Found while building Gemini's confirmation bundle (Dec 14, the same mislabel as Compare's second row): Compare's
    ranked summary said "Year 2-3 odds at 12+ ... one bar for every position" and each row's title "12+ PPG in Year 2
    or 3", but `rankOdds` ranks on `now12`, the starter-mark odds (y2_model.py `STARTER`: TE 10+, QB 16+). The words
    now name each position's starter mark from the file (`y2MarkTxt`, which Compare's two row labels use too) and say
    a Year 2 or 3 player's number is from the end of his rookie year. The ranked numbers are unchanged. Open (owner's
    call, for Gemini's pass): the code comment said a TE was meant to rank at his 12+ hit mark (his `now`), and a
    Year 2 or 3 player ranks on his rookie-end starter odds while the strip under it shows his live hit odds (stage 2
    has no starter-mark number). check_buckets.mjs section 14 (52 checks; 2 fail on 80a5551), with the Year 2-3 file
    missing as well.
  - Gemini's confirmation pass (Dec 14): 80a5551 and b09f236 confirmed (52 / 52; N114-N118 as on record). Four more,
    each checked here on the page's own code and fixed the same day:
    - PB-C1: `y2Live` needed games this season, so the 30 live players with 0 games (Ricky Pearsall, Trey Benson ...)
      showed their rookie games beside a live number, and the 4 'settled' ones (a hit season in Year 2: Bowers, Caleb
      Williams, Nix, Maye) read this season's games as "Year 2". Now "Year 3: 0 games through team game 13" and "Hit
      12+ in Year 2 (17.3 PPG (1.5 TEP))", as the hub (index.html L4277-4282).
    - PB-C2: Compare's career row kept `settled` for "so far" and the best-2 average; now `rated`, as the rest.
    - PB-C3: a 2024 QB's file row has no Years 1-3 result until Year 3 ends, so Compare ranked all 11 on their
      pre-draft odds (J.J. McCarthy 46% above Bo Nix 38%). From Year 3 on no one ranks on pre-draft odds; they fall to
      the veterans, where QBs aren't ranked, until J22.
    - PB-C4: near (starter only) read the QB file's Years 1-3 16+ flag while Hit reads career seasons, so 6 QBs with
      16+ seasons after Year 3 (Garoppolo, Bridgewater, Brissett, Gabbert, Osweiler, Dobbs) read Bust beside their own
      season counts; near is now a season at the second mark in the same counts (wrmOutcome). Wording: the Year 2-3
      odds note says the odds move with Years 2 and 3 (not "final once the season ends"), and QB lines say 6-pt
      passing TDs (the hub's `unit`).
    - check_buckets.mjs section 15 (61 checks; 8 fail on b09f236), players picked by rule from today's files.
  - Gemini's check of 813b726 (Dec 14): the four confirmed across every player in the files. Three more, each checked
    here and fixed: PB-F1, a 2024 QB is still a "rookie" in the model file, so Compare's early-season branch read "no
    rookie model for QBs"; it is Years 1-2 too now, so Year 3 QBs are veterans ("not modeled for QBs"); no WR / RB / TE
    moves. PB-F2, the live text has one level of brackets, the TE / QB unit, and the year from his class. PB-F3, the 6
    QBs who sat as rookies rank on live Year 2 odds, now labeled live (not "0g", "as of the end of his rookie year").
    check_buckets.mjs 65 checks (3 fail on 813b726). Gemini: these three close the page, no further pass needed.
- **Prospects Model odds as a bar (Dec 14; owner, on the mockup: "i like that. That's easier to see a range of outcomes").**
  The column draws each prospect's odds at the position's two marks as one bar with its percentages on it (`oddsBar`):
  WR / RB / QB Hit (headline mark) / Starter only (second mark) / Bust; TE both greens are hits (dark 17+, green 12-17),
  since the TE headline mark (12+) is the lower one. Each share rounded down as everywhere, Bust = 100 minus the lower
  mark's odds, so the three add to 100; a segment under 9% shows no number (the tooltip has all three). Phones: the
  bar takes its own full-width row in the card. Display only: the odds, the sort and the tiers are unchanged.
  check_prospects.mjs checks every row's bar against its own odds at 1280 and 390 (141 checks).
- **Draft Board audit fixes (Dec 14, Gemini's Draft Board review, checked here; with F14's Draft Board part).**
  - Pick edits: the Prospects page saves `{ season, picks }` since 4546c68 (Dec 14) and the board still read the flat
    object, so every edit saved since was ignored. It reads both forms per its own class (`ovFor`), as the Prospects
    page does (N103).
  - After the draft (F14): the board's name key uses the big board's nicknames (`BOARD_ALIAS`, a third copy of
    sync_boards.py ALIAS): Sleeper's or the model files' "Hollywood Smothers" is the list's Daylan Smothers, so his pick
    takes him out of Best available and the post-draft model rows give him odds (he had none, and a pick left him
    listed twice). The hub's values are re-keyed the same way (`reKey`). Best available adds the big-board players the
    Prospects page lists beyond its own list (3 today: two WRs and a TE at the bottom of the board), by the same rule.
  - Numbers registered: the value estimate's settings (N110), the tier runout chip (N111), the 12 x 4 stand-ins (N112),
    the hit marks' line comment (N47); R55 and R56 on the rework list.
  - Not changed, checked: the lottery draw is right. Gemini's simulation never drew the last team left, which made
    the 15-chip team land 1.01 every time; the page's own draw matches `lotteryDist` within 0.15 points over 200,000
    draws, and drawing for 1.01 first (its suggested fix) is off by about 51 points. The What-if headers carry either
    a swap or a highlight, never both, so a swap tap can't move the highlight.
  - Left as is: the board opened on its own (not in the hub) finds "you" by the roster owner's username only, so a
    co-owner's `?me=` finds no team; in the hub the League fix (982eaa0) covers it. A missing board file adds no one
    on the board (the Prospects page falls back to the model files there).
  - Phones: Best available's rows are `min-w-0`. The one-column grid grew to the longest name, so on wider fonts the
    value / hit column went past the edge and was clipped (the GitHub runner: 381 px of content in a 366 px frame; the
    local stylesheet's fonts fit, so the test also runs with text 0.8 px wider a letter).
  - Ghost cells (owner, Dec 14: "do number 2", keep both numbers and label them): a cell's bar is the pick's history
    (past rookies taken in that range of picks, data/pick-odds.json) and read as the ghost player's odds (Drew
    Mestemaker's ghost at 1.04 read 83%, picks 1-4's hit rate, against his own 39%). The bar keeps the cell's full
    width and a line under it says whose number it is ("picks 1–4: 83%"; "#1–4" on 15+ team boards, "lottery avg" /
    "draw avg" on averaged lottery slots; owner: "don't compress the hit rate bar"); New look cells are 4.75rem tall
    (were 4.3) to hold that line. The ghost's line and the phone card carry his own model odds, and the tooltip names
    both.
  - Tests: tests/site/check_draft_board.mjs (28 checks; 7 fail on the board before the fixes, and the two ghost-cell
    checks also fail on 34dd18e), a Site checks step.
  - Gemini's confirmation pass (Dec 14): nothing new. It withdrew three claims from its first pass, all three already
    found wrong here: the lottery draw (its Python loop never drew the last team), the What-if click handlers, and
    draft_latest.json in `pool()`. Done (Audit status).
- **Season moments (Dec 21; owner: "How do we still have so many bugs after these have been audited multiple times?").** The
  audits ran on a normal week; these bugs only show while games are on, in the playoffs or outside the season.
  tests/site/check_moments.mjs opens every tab at 25 moments and with 13 kinds of missing data (tests/site/README.md); on the
  site before the fixes it failed 26+ times. From now on an audit runs it, and reads its text dump, before calling a page done.
  - League, Matchups: `muGameOf(w)` reads each NFL game's status from Sleeper's schedule for the league's own season
    (`lgSched`, apart from `SCHED`, which follows the stats' season). It locks the lineup check, makes a week Final once its last
    game ends, and tells a game's share still to play (`muLeft`). `muIdleOf` tells a bye, knocked out and missed the playoffs
    apart; `brTitleGames` finds the games that still lead to first place (Sleeper gives round-1 losers' next games no place
    number, so they read "Playoffs R2"). Preseason weeks aren't league weeks; a new league year reads "Not started".
  - Win chance during games (`muSide`, `muLiveP`): scripts/backtests/league_live (swarm branch), filed then passed. Title odds
    (`playoffNow`, `bracketOdds`): this week at that chance, later rounds at the playoff model's. The next round's pairs, until
    Sleeper fills them: its stated ones, else re-seeded (matched 3 of 3 seasons), else bracket order (quota leagues, 3 of 3).
    Not worked out for two-week rounds. January: the regular-season simulation still re-seeds the quota league when Sleeper's
    setting says so; its 2025 bracket didn't. Check this year's Week 16 pairs before changing it.
  - Gemini's audit (Dec 21) held the branch for two edge cases, both reproduced first, then fixed: a level playoff game read
    100% for both teams until Sleeper settled it (now the higher seed, Sleeper's rule); Scout said "Season over" on the last
    day of a championship week before its last kickoff (`waiverWeekInfo` now stays on that week; lifting the "over" flag alone
    would have offered Week 18 fill-ins). Its blind spots are moments in the check now.
  - Scout: `pickupsOver()` (no more weeks that count for the synced league) stops the weekly fill-ins; `waiverWeekInfo().begun`
    leaves out teams already playing. `ppReady` uses the league's season (it and the waiver list asked for two seasons'
    schedules in turn, without end, whenever the stats were still on last year's).
  - Dec 22, Gemini's two small notes on the same card: a game Sleeper has already settled now goes by its result in both columns (a commissioner's change or a late
    stat fix can go against the score; the new moment `settled-playoff` failed before the fix), and the kickoff file's season is compared as a number.
- **League tab audit fixes (Dec 14, Gemini's League review and its re-check).**
  - Trade History: a league switch clears the manager filter (`st.thFilter`, kept across leagues, filtered the new
    league's list to nobody), and `renderTradeHistory` falls back to every trade when the filter names no manager in
    the list. A switch while the old league's trades load starts the new league's load when the old one ends
    (`TH_LID` / `TH_AGAIN`; it stayed on "Loading" because the new league's call returned on the old load's flag), an
    old league's failure no longer empties the new league's list, and a sync loads the list on the League tab with
    Auto off too.
  - "You": a co-owner's username (`r.co_owners` through the league's users) finds his team; it fell to the first team.
  - Rankings' Win Now uses `winNowOf`'s lineup (empty starting slots at waiver level, `waiverFill('rdv')`), as the
    playoff model and the trade card's This season do; it read lower for a team missing a starter. `teamArchetype`'s
    lineup (R44) is unchanged.
  - One playoff field size (`playoffFieldSize`: a league's division bracket or quotas, else `playoff_teams`) for the
    playoff model, the matchups' round count and the champion's week (`leagueChampWeek`); the last two read
    `playoff_teams` only. The 6-team stand-in is N109 (R54).
  - Wording: the sell card says "Players on your roster" (it checks every rostered player, not starters); a Max PF
    league's draft note says the teams outside the playoffs pick first and the playoff teams after them; Young Core's
    note says an early hitter counts as 1 (dae905b).
  - (Replaced Dec 21 by Title odds, below.) Kept: the Playoff odds card collapses once the regular season is over (`sim.left === 0`). The simulation doesn't
    read Sleeper's winners bracket, so title odds in the playoff weeks would include eliminated teams.
  - Tests: tests/site/check_league.mjs (32 checks on the made-up league plus a second one; 7 fail on the site before
    the fixes), a Site checks step.
  - Gemini's confirmation pass and its re-check (Dec 14), each checked here on the page's own code. LG-C3: Team
    timeline's lineups had no waiver fill (every other Win Now reader has it), so a team missing a starter read lower in
    Now than in Rankings; Now is now `winNowOf` (the numbers are `timelineRows()`). LG-C1: the sell card's empty state
    said "starters". The trade-history loader's error path returns early for a league already left. LG-C2 withdrawn
    (Sleeper's users list has no username). check_league.mjs 35 checks (the timeline one with the old lineup as a
    control; 2 fail on 813b726).
- **Rookies tab audit fixes (Dec 14, Gemini's Rookies review; the owner approved the early-hitter changes).**
  - Pipeline (scripts/y2/y2_rules.py, tested in tests/site/check_y2_rules.py on made-up inputs, each case also catching
    the old rule): season-end rows need the season finished (every team has 16 games after Week 17, so tiers and "at
    season end" locked a week early; NUMBERS N104 / R51); the current season is the newest with a game played (May's
    posted schedule made every rebuild 404 all summer); a player with no team counts the median team's games, not
    every week number (byes: one too many, and "season over" after Week 17); y2_model.py writes atomically. The
    Tuesday and weekend refreshes build data/rookie-y2.next.json and swap it in only when both stages ran (a failed
    stage 2 used to commit the file with no live odds), as wr-model.yml already did.
  - Page: from January to August this season's class no longer says "live", "tiers lock after Week 18" or shows the
    movers (`inProg`); back on this season's class after sorting a past one by Actual Y2-3 best, the sort is odds
    again; QB marks and PPG say 6-pt passing TDs; an empty class's row spans every column; the phone tile for a
    Year 2 number reads "Y2 so far" / "Y2 · Y3 to come" (was a bare *); the owner pills and rokOpen use the hub's
    normName / boardKey / aliasKey. log_y2.py uses the hub's alias pairs (it logged Matthew Hibner's FantasyCalc value
    as null) and is in check_ktc_names.mjs's sync check. check_site.mjs's stale Rookies frame entry is gone.
  - Young-core count (youngOdds): a Years 1-3 player who already hit reads 100% (src 'hit'). It was his odds of another
    hit this season (Brian Thomas 0.1%, Ladd McConkey 3.1%, Jayden Daniels 9.8%), while a Year 2 hitter already read
    100% through stage 2's 'settled'. It feeds the trade card's Hit read, the League tab's young core, the Trade
    Finder's Hit read and youngScore; 0 of 223 strategy tags changed on the site checks' league. The card's Outlook
    still shows his live odds of another one.
  - Tier tables (Profile Buckets, Prospects, the card): "N of M in '24-'25 already hit" beside each tier's rate, never
    in it (J20 is the method that counts them).
  - Registered (NUMBERS N104-N108, rework R51-R53): season end 16 games, PPG ahead of odds (0.85 × mark, under 25%),
    the blurb's 3-point driver cut and 20 / 10 / 3 comp counts, the WR A 75% split, the 0.5-99.5% logit clip.
  - Tests: tests/site/check_rookies.mjs (26 checks; 11 fail on the site before the fixes) and check_y2_rules.py (17),
    both in Site checks.
  - Gemini's confirmation pass and its re-check (Dec 14), each checked here on the page's own code. RK-C1: the
    write-up said "at season end" at 16 team games (after Week 17, with Week 18 to come), the early lock 7faea25 fixed in
    the pipeline; now only `p.fin`. RK-C2: from January to August the tier column read "in progress", a player's chart
    "now" and the all-players chart "current odds"; now the season-over reading (`D.last_done >= D.season`). RK-C3 (F14,
    no player today): the site-wide Year 2-3 index and its readers carry the big board's nicknames (`boardKey`,
    `y2By`). check_rookies.mjs 30 checks (3 fail on 813b726).
- **Legacy profile buckets removed (Dec 14; the owner: "yes. remove the legacy tab. everything should just be our new
  models").** The owner's Hit Rates sheet buckets (tier + player type, e.g. "Elite Pocket", "Upside Alpha Runt";
  48 buckets, classes 2006-2025) are gone from every page:
  - Hub (index.html): BUCKET_STATS, BUCKET_PLAYER_LISTS, NAMED_BUCKETS, NAMED_YEAR and getBucket; the data/bucket-stats.json
    fetch; the bucket bar; the open-bucket click; How it works' "My roster (buckets)" and "Buckets" rows. Strategy tags
    read a player's years in the league from the model files' draft years (`MODEL_DY`; before the change 0 of 478
    valued players changed years). The young-core score was already the new models (`youngScore`, Dec 4).
  - Profile Buckets (bucket-explorer.html): the Legacy sub-tab and drawer (colour key, bucket matrix), the bucket
    popup, RAW_BUCKETS and BUCKET_MATRIX, the hub's dtc-open-bucket message. Search, Compare and the page's own card
    run on the model rows (`addModelPlayers`), so players drafted before 2011 are no longer on the page. The model
    blurbs' "better than the legacy buckets" comparisons came off the page (the AUCs are in the labs and NOTES).
  - Rookie WR tracker (unlinked): the bucket filter, the bucket x usage table with its two findings, the two presets
    that used a bucket, and the bucket name under each player; refresh_rookies.py drops the `b` field. RB / TE
    trackers: dead bucket reset lines. Draft Board: the dead tier + type odds (`prosOdds`). Prospects: the hand list's
    sheet types (the QB type shown is the model's own `ty`); the class snapshot's board_type is null from now on.
  - Deleted: scripts/build_buckets.py, build_matrix.py, export_bucket_stats.py and data/bucket-stats.json (manual,
    no workflow ran them). Kept: scripts/refresh/sheet_tiers.json, the sheet's season outcomes the models are graded
    on (an outcome label, not a bucket). The lab scripts/backtests/strategy_tags/ctags_backtest.py reads the deleted
    data/bucket-stats.json; it is history (rerun it from git history if ever needed).
  - Tests: tests/site/check_buckets.mjs (no "legacy" / "bucket" words on any Profile Buckets view, no legacy bucket
    name anywhere on the site, search / card / Compare on model rows, the saved "legacy" sub-tab opens Models).
- **Fable's round-4 same-player audit (Dec 10, patch 100).** Values matched on every page for seven assets in two
  leagues. Fixed: R19-01 the Year 2–3 odds carried the RBs' pre-draft odds from before the Dec 10 re-grade (the
  Prospect Models workflow now rebuilds data/rookie-y2.json whenever a predraft file changes; the Thursday projections
  run also rebuilds it); R19-02 League roster rows showed the legacy bucket rate ("48% hit · 70% rep"), now the chart's
  badge; R19-03 "mostly priced" read the active source's value, now the KTC superflex value (the record was measured on
  DynastyProcess value_2qb rank-matched to KTC); R19-04 the rebuilder's R:BUY could still pass on the retired WR BUY /
  Y2 JUMPED / old rookie-odds signals, now only on the Year 2–3 odds or the prospect tier; R19-05 ± xFP is "before
  bonuses" in league values (the card said PPR), the xFP/G tooltips say league values, the running hot / cold lines
  say PPR; R19-06 TE marks and PPG say "(1.5 TEP)"; R19-07 the take-it line floors the pre-draft odds like every other
  page; R19-08 the strategy reason says its ranks are among players with a redraft value (the tested gap is
  pool-based, so the rank stays); R19-09 Split tooltip "either source"; R19-10 "Year 2–3 odds" everywhere (it was
  "Year 2 odds" in about 50 places); R19-12 glossary wording (offer check banners, "more than 20", Schedule Edge
  2016–2025); R19-13 top_down_test names teams_missing. The take-it legend now says value counts about 0.3 points per
  1% inside the fair range. R19-11, the owner "everywhere": injMark() puts the card's injury chip on Trade Chart (table, phone list, tier grid), calculator, League roster and Stats rows, from depth.json (inj: every position's Out / Doubtful / IR / PUP; out: long-term). Rows leave Questionable out: the daily file has it for RBs only, so it would show for some positions and not others; the card and Scout still show it.
- **Streamers (Dec 10, patch 102; the owner: "a list of players that you could possibly start in a pinch … across any of
  the leagues that are synced … a small tag that says if they are available or taken").** Weekly Report → Streamers.
  build_streamers.py: healthy players projected QB13–28, RB25–45, WR30–55, TE10–20 (PPR blend from the newest projlog
  snapshot), tiers by Sleeper's owned % (api.sleeper.app/players/nfl/research/regular/<season>/<week>), reason keys
  (riser, usage, usage_up, matchup, total, legs, i10; thresholds in the script's docstring), "If he sits" backups behind
  Q / D / Out depth-chart starters (with their no-starter games), D/ST from the K / D/ST snapshot. The page reads the
  leagues saved in the browser (dtv_hub_leagues_v2) and asks Sleeper who rosters what: Free / Yours / Taken per league;
  nothing about the leagues is written to the repo. stream_grade.py grades each team from its last list before kickoff:
  usable = QB1 / RB2 / WR3 / TE1 finish (PPR), beat = scored at least the projection; by tier, position and reason key;
  "If he sits" split by whether the starter sat. Untested on past seasons: the backtest of the pick rule and each reason
  is in Fable's round-5 brief. Local check on Week 13 (backfilled from the projlog snapshots with today's depth chart
  and made-up owned %, test only): 21 of 70 usable, 8.4 points against 8.4 projected. No outside source is
  named anywhere on the page.
- **Fable round 5 (Dec 10, patch 103).** Streamers backtested (scripts/backtests/streamers/, two scripts that agree):
  1 listed player in 3 usable (QB 30, RB 30, WR 37, TE 32%), above the band 53–62%, below 9–19%; projections on
  target. Changes: whole-slate ranks (R21-01: a team that has kicked off keeps its pre-kickoff numbers, so Thursday
  doesn't shift the band; only teams still to play are listed); each card shows its slot's usable rate (ODDS;
  Questionable × 0.75, sorted last); reasons only at positions where both backtests leaned positive (KEY_POS: a trim, not a test; the cells are small, none clearly above zero, so the kept ones aren't proven either, and the weekly grade by reason key is the test; stream_grade applies the current KEY_POS to older frozen lists so the by-reason line uses one rule); the
  matchup reason says it's raw points allowed (R21-02; Schedule Edge adjusts for opponents and can disagree); rank
  order and half-up rounding (R21-03); WR backups fall back to the next receiver by team-wide order (R21-04); a frozen
  streamlog entry is never rewritten (R21-05); WR If-he-sits floor 5 → 7, Doubtful / Out first, per-position history
  on each backup card (R21-06); stream_grade adds "said" (the shown % averaged) beside the usable count.
  Brief 22: K / D/ST in search (R22-01; open Projections K or Schedule Edge D/ST); Profile Buckets' My roster box drawn
  (R22-02); pick editor 44 px (R22-03); the two game counts labelled (snap vs touch, R22-04); Ours "—" when a row is
  zeroed for injury (R22-05); prediction log keeps untagged players and each league's free agents, playoff rows are
  roster number and odds only, grading plan restated (R22-06, R22-07; today's file scrubbed); "Pay" amber-700 (R22-08).
  Labs: start / sit divisors refit on 430,299 pairs (scripts/backtests/startsit/: 9.6 / 9.6 / 9.8, was 10.5 / 9.75 /
  9.25) (only the same-position move is outside season-to-season noise; Matchups' footnote now quotes the new bins); the Weekly Report odds + role score stays TE-only (RB gains only on 2021+ splits, the 2019–25 range includes
  zero; WR nothing); the playoff-odds backtest (run in the browser on 10 finished seasons: Brier skill over a records-only read, Playoffs +5.6%, Bye +7.1%, Title −0.1%; leagues without divisions +15%; division quotas not modelled, so those 4 seasons aren't a fair test; the card and the report card now say Title has no edge) is committed with a manual workflow for its Python twin (the sandbox can't reach Sleeper), and so is an archive of Sleeper's past weekly projections (sleeper-archive.yml), so a sandbox backtest can use the real blend.
  Pick odds (Dec 9 flag): closed, the table reproduces on its own definitions.
- **Fable brief 32 fixes + brief 34 (Dec 11, patch 111).** R32-01: a draft-class range with no finished class printed
  a backwards span ("(2027–2023)") in the tier popup header, its footnote and the share image; bucket-explorer.html
  wrmSpan() now says "none yet: the 2027 class hasn't finished three seasons". R32-02: Prospects' "Best 2 seasons avg"
  group used the hit-rate marks (RB >15 / 18 / 22, TE >17 / 20) where Profile Buckets uses the file's b2m list; Prospects
  now reads d.b2m too (RB / TE >10-20 / >8-18; WR and QB unchanged). Brief 34 (RB Year 2-3 odds under 50%): real but
  about half its size at the 15.0 line (six backs at 14.2-14.8); the sort under 50% is weak at every line (AUC ~0.6);
  the source is 17 Day 3 backs with 9+ rookie PPG (said 22%, 0 hit; Irving likely breaks it); no fix clears zero
  (Platt, isotonic, log pick, Day 3 forms); fit left alone. Price: Day 1-2 backs with 5-9 rookie PPG hit 3 of 21 (14%),
  calibrated. Its card suggestion shipped: the track-record line shows the count ("3 of 44") beside the percent. New
  open item: QB Year 2-3 odds too spread out (calibration slope 0.49, 57 QBs; a Platt line -0.027, not proven).
  Fable's projections lab (Dec 10 night): the only gain that survives the Sleeper blend is scaling each team's final
  numbers toward its betting line, runners and passing game separately, half strength (miss 4.585 -> 4.568, 4 of 4
  seasons; start/sit 57.0 -> 57.4%); P-01: the blend's gap is in PPR points, so non-full-PPR leagues are off (standard:
  worse than Sleeper alone); fix needs our projected catches in proj.json. Neither built yet (scripts not received).
- **Fable brief 37: the no-forty flag in the RB Year 2-3 odds; age table off for Years 1-3 (Dec 11, patch 117).**
  Brief 37 (lab, held out by class): keep the flag in the Year 2-3 input as shipped. With it the fit is a little
  better at both marks and every checkpoint (season end log loss 15+ -0.0019, 12+ -0.0052, ranges clear zero; all of
  it Day 3 backs); calibration slope unchanged. The pre-registered fade (pdl x (PPG - 10)) is worse at 15+ (+0.0102):
  closed. Coleman's 42.8 -> 29.9 is about four fifths his own pre-draft input and one fifth the refit leaning harder
  on pre-draft odds. No flagged back ever produced as a rookie (18 with 6+ games, best 7.5 PPG), so his case is
  outside the evidence; Day 3 backs with 10+ rookie PPG (all ran) went 0 of 9 at 15+ and 2 of 9 at 12+, so 29.9% is
  nearer that record than 42.8%. R37-01: the card's age-table panel (pmnAgePanel) and sellLine are off for players at
  lifeStage 'y2' (ageTableOff); the age table stays for veterans and early hitters. A fact line on the card for an RB
  with nf 1, pick 106+, 6+ games and 10+ PPG (the page's pre-draft rows now keep pk and nf). Site check added (no
  age-table panel beside Year 2-3 odds). R37-02 (parked, owner's call Dec 11: take fullbacks out of the RB sample at the
  February pre-draft refresh, not mid-season, so no RB's odds move during the playoffs): 11 of the 57 flagged Day 3 backs are
  fullbacks (6 of them have a Combine forty under FB); without them the flag still helps the prospect model (15+ log
  loss -0.0067 against -0.0086 shipped; 12+ -0.0122 against -0.0161), so "57, 0 hit 15+" is "46 RBs, 0 hit 15+"
  without fullbacks. Dropping FB rows from the RB sample would refit every RB's pre-draft odds. Also from the lab:
  skipping the run is far more common now (52% of 2026's listed backs) than in the classes the flag was fit on.
- **Brief 39 fixes (Dec 11, patch 120).** Fable reviewed 115-118 (headless; Chrome unreachable): every fix holds; these
  are its findings. R39-02 (owner: yes): a next-year line built on last season (under 8 games this season) carries no
  percent anywhere: badge ("SELL WINDOW" alone; the flag rule unchanged), card line ("none (under 8 games in 2026)"),
  Outlook panel (a sentence), strategy reason, Scout and League sell rows, Profile Buckets Compare (not ranked), and
  the calculator's veteran average (left out, not counted at 0%). Fable's count: 73 players since 2016 with 12+ PPG
  then under 8 games; 15 (21%) posted 12+ the season after where their cells averaged 52% (exploratory; grade it in
  January). log_signals.py marks these rows "last": true and keeps the table cell for grading. R39-05 (owner: yes): the
  WR formula prints 90 or more as "90%+" (in-sample its 85%+ band said 91%, did 81%); the raw number still sorts and
  averages. R39-01: the site checks never loaded the made-up league (only the active id was set; the page fell back to
  its first built-in league with empty rosters). Both localStorage keys are set now, and the run fails at once unless
  the page has 12 owners and you (Gemini's guard). R39-06: percents match as whole numbers; the 390 scroll check is
  skipped with a note when Tailwind didn't load; League's 4 and Scout's 4 sub-tabs, the Weekly Report's 5 and one
  player card per life stage (pre, Year 2-3, veteran; all four card tabs) are opened at both widths for page errors,
  scroll and style notes. R39-03: true minus in the Waivers last-3 PPG and across the Weekly Report (one pass over its
  rendered text: Workload 14, Odds 26, a Movers sentence), "Yr 2-3" / "Yr 2" spelled out, the Prospects foot date.
  R39-04: the Day 3 note sits under the odds row (full width on phones) and says "without a Combine forty" (the flag
  covers any reason; 28 of the 57 weren't invited). R39-07: a formula WR's card says "his record and next-year odds"
  (not "the age table"); "Unknown player" out of the Trade Log's search suggestions; "Drafted lo–hi" chips stop at the
  last drafted class; NOTES' 118 count corrected to 24 lines. Left as Fable advised: R29-06's remaining fold names.
- **Breakout college matching (Dec 11, patch 121; Fable audit 13, breakout lab 2 and its cleaned-ages addendum).**
  R40-01: build.py's college_rows keeps one school when a name shows up at two ("recent"), so a receiver who broke out
  before he transferred lost those seasons: 7 of 516 drafted WRs had the wrong breakout age, 4 the wrong
  early-breakout flag (Jordan Addison 2023, Pittsburgh > USC, none found -> 18.6; Tahj Washington 2024, 22.3 -> 19.3;
  Zavion Thomas 2026, none -> 19.5; Barion Brown 2026, none -> 18.7; also Tre Harris 21.5 -> 20.5, De'Zhaun Stribling
  none -> 21.7, Skyler Bell 22.2 -> 20.2, flags unchanged). build.py now has career_rows: when a WR's receiving rows
  sit at two or more teams but never two teams in one season, within six seasons and at most one season missing, the
  breakout age reads all of them (Fable's rule; the other college features keep college_rows' choice, and RBs / TEs
  are untouched until a lab says otherwise). R40-03 and the addendum: COLLEGE_NAME, a hand-checked list of drafted WRs
  the college file lists under another name: Walt Powell 2014 (Walter), Will Fuller 2016 (William Fuller V), Olabisi
  Johnson 2019 (Bisi), Marquise Brown 2019 (Hollywood), D'Wayne Eskridge 2021 (Dee), Josh Palmer 2021 (Joshua). Not
  added: David Moore 2017 (a last-name match found a different Moore; he played at East Central). The dataset only
  rebuilds Feb 20 / May 3, so eleven breakout ages are set in data/predraft_dataset.csv now, from Fable's rebuilt
  values: the seven transfers, and Fuller 20.4, Johnson 21.5, Eskridge 20.4, Palmer 18.9 (Palmer's flag was the third
  wrong one in the training rows; Powell has no 6+ game season in the file; Brown's age comes at the rebuild, since Fable's last-name rule couldn't
  pick among Oklahoma's Browns). Only
  breakout_age changes now; at the February rebuild the aliases also fill those players' other college features,
  which flips early declare for Fuller and Brown (three and two college seasons). The same rule run here on the
  2021-2025 college files gives the four 2026 values exactly, and also moves one undrafted 2026 WR (Harrison Wallace,
  none -> 21.4) at the next rebuild; the WR model reads drafted WRs only. The Prospect Models workflow now also runs
  when the dataset changes, so the refit lands the same day. Local refit (equal to Fable's cleaned-cutoff numbers):
  Thomas 14+ 8.8 -> 17.4 (12+ 10.7 -> 23.4, Longshot -> Upside), Brown 4.1 -> 8.5 (4.5 -> 10.8), Palmer 6.5 -> 13.5,
  Addison 34.0 -> 54.9, Washington 3.3 -> 6.9, McMillan 51.5 -> 50.9, Egbuka 61.6 -> 61.8; everyone else within 0.8
  points (five history rows change tier at a boundary; no 2027 prospect moves more than 0.6). Still without a
  breakout age: about 30 settled WRs with no college rows (mostly schools the file doesn't carry) and 53 none found;
  the cutoff reads them all as "not early". Checks (tests/site/check_data.py): career_rows on made-up rows, the six
  aliases, the eleven breakout ages, and a note when predraft-wr.json's flags don't match the dataset yet. Also
  Gemini's chip edge case: Profile Buckets' Draft class filter set to only the projected class read "Drafted
  2027–2026"; every year chip now reads "Projected 2027" there and "Drafted 2024" for one class (draftedChip /
  wrmRangeChip; tests/site/check_site.mjs opens the WR view and a tier popup filtered to the newest class).
- **Lab 43: grading the forecasts nobody had graded (Dec 11, in progress; scripts/backtests/lab43/).** Plan and pass
  rules written before any run (builder's lab43_plan_pass_rules.txt, 12 forecasts from Fable's registry41; Gemini
  reviews each result; Fable spot-checks L1, L6, L7 after its usage resets). L1, rookie pick odds (both tables),
  each draft class held out with the 1QB shift re-chosen inside each fold (the RB shift of 18 is a fixed judgment):
  KEEP. Brier skill against one rate for every pick: superflex Hit +0.265 (+0.234 to +0.300), Starter or better +0.309;
  1QB +0.248 and +0.301; no slot group outside its range. The rule's group check is close to automatic under
  leave-one-class-out (every class puts the same number of players in each group), so two views that can fail were
  added (logged before they ran, outside the verdict): walk-forward 2018-2023 on the first three seasons (skill +0.24 to
  +0.30, 1 group of 32 outside) and each class's groups (1-7% outside; chance about 10%). Gemini: PASS; its
  improvement-pass challenger is a smooth curve on log(slot) against the eight slot groups. Lead: in walk-forward,
  picks 5-12 hit more in recent classes than older classes said (superflex Hit 36% said, 46-50% did; small groups).
- **Fable brief 42: patches 119-124 reviewed (Dec 11, patch 125).** Fable read 119-121 and 124's report-card words
  (the owner narrowed the brief for usage); R39-01 to -05 and -07 are fixed, R39-06 partly; R40-01's eleven breakout
  ages and the regrade are right. Done here, no numbers changed: R42-03, the daily data check's two edges: the Weekly
  Report rule wants an edition for this season only from Week 4 (build_report.py writes none before Week 3, so it went
  red on good data each September), and from Week 2 every weekly file (ppg.json, Year 2-3 odds, projections, streamers)
  must be for the stats file's season (a file left from last season passed the lag rule). R42-04: the weekly
  projections' report-card word is "Mostly unseen seasons: one weight set after looking" (its own note says the QB
  weight was set after looking at 2026); check_data.py holds a table of every line's word, so a change is deliberate.
  R42-05: the no-percent line says "under 8 games in 2026 so far" (three such players are still playing), not "coming
  off a missed season". R42-06: a prospect model's odds print floored everywhere they show as a whole percent
  (Prospects, the Profile Buckets Models table, class chips, Compare bars and tiles, the share image and the Draft
  Board rounded; the hub, chips and class lists floored, so half the model rows showed two numbers); bucket rates and
  Year 2-3 odds keep rounding, each the same on every page. R42-07: scout_trade_values gets make_identity_maps.py (m3.py
  loads a map no committed script wrote; the numbers don't use it) and a run order; the J10 folder name corrected.
  R42-08 (a): another site's branded usage score was named as what the Usage Chart was chosen over (How it works and the
  Usage Chart notes); now "a composite usage score" (no outside source named on the site, owner's rule); (b) and (c) are
  data sources and citations, which the rule allows. R42-01 and R42-02 change model inputs, so they are February items
  (F1, F8); check_data.py carries a watch note naming the 15 transfers until then.
- **Fable brief 41: every forecast and whether it was graded (Dec 11, patch 124; owner's picks).** Fable's registry
  (registry41.csv, outside the repo): 45 forecasts; 24 graded on unseen data (15 re-runnable from the repo then), 7 only
  counts on the players the rule was chosen from, 2 with no method stated, 11 never, 1 logged only. Done here:
  R41-02 (owner: "Strong role"): the Waivers "Role change" chip is "Strong role", same rule; tagged free agents beat
  same-PPG ones by 1.1 PPG over four weeks in 10 of 10 seasons but same-xFP players who didn't jump by only 0.2; the chip
  and the fluke / spike chips carry what the check found. R41-04 (owner: "everywhere it matters"): each report-card line
  on How it works says how it was checked (AB_TEST: unseen seasons / unseen draft classes / a count of past players,
  not refit; the Scout signals are the one count); the card's intro and the short version's "every signal here was kept
  only if it held up in a backtest" are reworded; counts say so where they show (rookie pages' filter rates, pick odds in
  both formats, Matchups' win chance, the breakout profile, the ± xFP value note, the legacy bucket matrix, the Scout
  "held up" lines). R41-03 and the never-tested rules: the trade's playoff-odds strip says "Not tested" (read it as a
  direction, not a size); the trade verdict is "rules-based" (only its Hold part was tested); "likely rejected", the ACL
  / Achilles return note, the pick grid's "could land early", Next up, the team tag and the rookie comps say they are
  rules or look-alikes; Trade Finder's expected hits say the sum isn't tested; Prospects says how far boards miss the
  slot isn't measured. R41-01 (owner: reword): the team timeline's note says what the check found (on recent seasons a
  team it moves down 3+ places fell more often than a same-ranked team; unproven on seasons it wasn't built from; the %
  isn't a measured size); re-grade and an improvement test in January (J10). R41-05 (owner: commit them): the off-repo
  grading scripts are in scripts/backtests/ as written (scout_trade_values/, hold_read/, y2_stage2/, role_forecast_v2/,
  strategy_tags/ctags_*.py) with a README each; saved inputs (pickles, csv) and handoff notes are not committed; paths
  are the builder's sandbox; outside analysts' names scrubbed from the comments. Fable's lab scripts are in
  scripts/backtests/brief41/ (ladder41.py, repro41.py and wv41.py reproduce their printouts exactly from the repo).
  Still not in the repo: the K / D/ST 2023-2025 table's script, the ± xFP backtest, the rookie tabs' Model B walk-forward
  and the Waivers small-sample rule (January). R41-06: data/rookie-odds.json removed (read by nothing since Dec 9); the
  age-curves.json tables get a build script in January (J1). Checks: check_data.py fails if an old over-claim or the
  "Role change" chip comes back, an untested note goes missing, or rookie-odds.json returns; check_site.mjs fails if a
  report-card line has no test word.
- **Outside names out of the repo (Dec 11, patch 123).** Found while listing every model for Fable brief 41: three
  outside analysts were named in tracked files (the Dec 4 changelog line on How it works, two Schedule Edge comments,
  build_lines.py, build_ranges.py, a projections backtest). Reworded to "public research" or dropped; the method notes are
  unchanged. No automated check: a list of names to block would itself name them in the repo. R29-05 closed (owner).
- **Marks include the season exactly on them (Dec 11, patch 122; Fable R29-02, owner: "it includes exactly 15.0").**
  Every PPG mark means that number or more. The prospect models' season counts were strict (">"): sc6 in
  wr_model.py (10 ... 20), rbte_model.py's counts and qb_model.py's counts and its Years 1-3 targets (up / safe / elite);
  all are at-or-above now, with 1e-9 of slack for float sums (240.0 points / 16 games). wr_model.py's sc (12 / 14 / 16 /
  18, the matrix fallback) and build.py's WR / RB / TE outcomes were already at-or-above. The page's best-two-seasons
  shares and filter (Profile Buckets, the card, Prospects) were strict too; at-or-above now. Seasons that sit exactly
  on a mark, 2011-2025: a handful (two at 15.0, two at 12.0, one at 18.0 in full PPR). Local regrade: six season counts
  move (Torrey Smith 2011 12+ 2 -> 3, DeVante Parker 2015 10+, Tank Dell 2023 10+, David Montgomery 2019 15+ 2 -> 3,
  Elijah Mitchell 2021 15+ 0 -> 1, a hit now in the tier rates, Dalton Schultz 2018 12+ 2 -> 3); no QB target and no
  model odds change. Labels: every ">N" in Profile Buckets (model table columns, phone ladder, tier popup tiles and
  outcome chips, Tier record, share image), Prospects (Hit rates and best-two headers) and the card's Profile tier panel
  reads "N+"; "a season above N" reads "a N+ season" or "at N or more". Shares of a tier or bucket are whole percents
  (pctTxt in Profile Buckets, pmnPct1 on the card), never 0% when someone did it or 100% when someone didn't; a
  player's own odds in Compare are floored like the tier popup. The legacy bucket card's "vs avg" reads "+3 pts" with a
  true minus. The Prospect Models workflow now also runs when wr_model.py, rbte_model.py or qb_model.py change, so the
  regrade lands the same day. Checks: check_data.py fails when predraft-wr.json's sc and sc6 disagree (they must, both
  at-or-above, from the same seasons); check_site.mjs reads every position's model view, its first tier popup and the
  card's tier panel for a ">N" mark or a decimal share. Also from Fable's addendum 2 (back40.py): the model starts at
  2011 by a setting (PD_FIRST); 2009 is the earliest class with five college seasons; a 2009 start adds 65 WRs and 14
  hits at 14+ and changes no verdict (power 11% -> 13%). **(Dec 28: struck with F3 and F11, the 2011 floor.)** February: test a 2009 start against the current fit on the
  recent classes only, rule written first (the 2009-2010 classes are from the era when early breakouts beat draft slot
  by the most: 1.57x, against 0.96x for 2020-2024). build.py's header now says which classes it covers.
- **Not shown better, Dec 11: four inputs from an outside newsletter's class notes (owner: "test them tonight"; lab 44,
  scripts/backtests/lab44/).** Most of its 30 notes were already tested here (draft capital, the WR Breakout Score,
  reception share, weight, Speed Score, draft age, yards per team play, no-breakout WRs) or need paid charting data
  (slot rate, yards per route run, aDOT, YAC, contested catches, missed tackles). Four combinations were new; each was
  added to the shipped RB / TE fit (rbte_model.py reused; the replica reproduces every settled RB's and TE's held-out
  odds to 0.0), thresholds from the training classes only, rule written first (F2's: headline mark better with the
  range clearing zero, better walk-forward from 2016, not worse at the other mark). N1, TE drafted before 22 with
  top-third receiving yards per team pass attempt: those TEs hit 12+ 41% of the time against 15%, but with draft slot
  and weight in the fit the flag is worse (12+ log loss +0.0043, range +0.0003 to +0.0115; walk-forward +0.0130).
  N2, TE with two or more productive college seasons (36% against 12% raw): level (+0.0010, -0.0010 to +0.0030).
  N3, RB drafted before 22 with top-quarter best reception share (43% against 13% raw): the right way at every view
  (15+ -0.0025, range -0.0053 to +0.0005, better in 9 of 14 classes; walk-forward and 12+ better too) but the range
  touches zero: not shown better, the one lead (F9). N4, age-adjusted best-season share (season share minus the
  training slope on age): TE level (+0.0021), RB level (+0.0002; walk-forward 12+ worse). Schedule adjustment not
  tested (needs opponent ratings per team-season). The raw rates are mostly draft capital the fit already has.
  N3 variations (Gemini's four, filed before the run, Bonferroni bar: the 98.75th percentile below zero; l44_n3v.py):
  smooth youth x best reception share +0.0009 at 15+; age-weighted best share in place of the final-season rs +0.0045
  (1 of 14 classes better: the box-score rs carries more than the usage-file share); peak young-season share +0.0008;
  youth x best yard share +0.0007. All four worse than the shipped fit, walk-forward too. The binary flag (both boxes
  clearly checked) is the only form that moved the right way; F9 retests that flag alone.
- **Not shown better, Dec 11: four one-column swaps for the WR early-breakout flag (lab 45, Gemini's list, filed before
  the run; scripts/backtests/lab45/).** Each replaced early_breakout in the shipped WR fit (the replica reproduces all
  449 settled WRs' held-out odds exactly); bar: 14+ held out with the 98.75th percentile below zero (four tests),
  better walk-forward 2016+, not worse at 12+. V1 peak age-adjusted receiving yards per team pass attempt: worse (14+
  +0.0076). V2 peak age-adjusted receiving-yard share: worse held out (+0.0072), better walk-forward (-0.0060, range
  through zero). V3 breakout age as a number (clipped 18.5-22.5, centred on the training mean) with "none found" and
  "no college data" at zero, one column: the right way at every view (14+ -0.0028, 97.5% range -0.0092 to +0.0021, 7
  of 14 classes; 12+ -0.0037, 9 of 14; walk-forward 14+ -0.0068, 7 of 9; AUC 0.845 -> 0.853), not past the bar: the
  best breakout form so far and a February candidate beside F2. V4 -draft age: worse (+0.0073). Diagnostic (not the
  bar): walk-forward 2016+, the shipped cutoff trails log_rank + early_declare alone by +0.0098 (90% -0.0001 to
  +0.0218); V3 trails it by +0.0029, the others by +0.0038 to +0.0095. In modern classes no breakout form has yet
  added to draft slot + early declare; F2's decision on whether the input stays should weigh that.
- **Not shown better, Dec 11: other models for the best-two-seasons projection (lab 46, scripts/backtests/lab46/;
  owner: "if you can make a more predictive model on b2s in another way, do it").** Rule filed first: B2S squared
  error each class held out with the 98.75th percentile below zero (four challengers), better walk-forward 2016+, rank
  not worse. The replica matches every shipped held-out projection (WR 414, RB 283, TE 183). Ridge on every input
  tested so far (24-29 columns), boosted trees on the same, and their blend: worse at all three positions (trees
  memorise: WR in-sample error 7.5, held out 18.4). A spline on draft capital: WR level (+0.14), RB -0.59 (8 of 13
  classes, walk-forward -0.28), TE -0.46 (9 of 13, walk-forward -0.70), neither past the bar; 92% of the RB gain and
  69% of the TE gain come from the top 15 picks (9 backs, 3 tight ends), where the straight log line projects a #2-#4
  back at 23-28 PPG (best actual B2S, 2011-2023: 26.8). Odds made from a B2S score lost to the site's own odds at
  every mark. Read: with 183-414 players, draft capital plus one or two inputs is what the data supports; more inputs
  on the same rows hurt. F10 holds the top-end question.
- **Not shown better, Dec 11: WR odds fitted through B2S first (lab 47, scripts/backtests/lab47/; Gemini's spec).**
  The RB / TE two-stage fit (rbte_model.calibrated reused) on the WR inputs, against the shipped direct fit (replica
  exact on 449). Rule filed first: 14+ held out with the 97.5th percentile below zero, walk-forward better, 12+ not
  worse. Shipped inputs: 14+ +0.0037 (worse), 12+ -0.0023 (13 of 14 classes), walk-forward 14+ -0.0072 (8 of 9).
  With V3: 14+ +0.0021, 12+ -0.0046, walk-forward -0.0127 (90% -0.0211 to -0.0049). Both fail on 14+ held out. The
  loss sits in the older classes (shipped inputs: 2011-15 +0.0066 and 2016-19 +0.0104; with V3: 2011-15 +0.0145,
  2016-19 +0.0005); on 2020-2024 both are better (-0.0040, -0.0084). A guess that fits: 14+ counts any season so far,
  so older classes include late bloomers B2S (Years 1-3) never sees. On B2S itself the 20.0 cutoff ranks better than
  V3 (held out 0.675 vs 0.662; walk-forward 0.662 vs 0.639) while V3 is a hair better on error (4.56 / 3.25 vs 4.59 /
  3.27, log fit): F2 should weigh that beside V3's hit-odds lead. Gemini's audit (Dec 12, PASS) adds, after the fact:
  the two-stage V3 fit (walk-forward 14+ 0.3185) is the only form in labs 45-47 to beat log_rank + early_declare alone
  walk-forward (0.3214, same rows).
  Gemini's stress test (Dec 12, on the review files with the 15 R42-01 early-declare fixes and the R42-02 alias
  fixes applied by hand, a preview of the rebuild): V3 still ahead (14+ -0.0021, 12+ -0.0036, walk-forward -0.0059),
  level across clip bounds 17.5-23.5 to 19.0-22.0; it gives back +0.0291 in Round 1 (Kelvin Benjamin, the 19.5-21
  band) and wins Rounds 2, 3 and Day 3.
- **Closed, Dec 11: a paid service's college receiving numbers for the WR projection (lab 48, local only).** Nothing was used. Details kept off the repo (owner, Dec 30).
- **Not shown better, Dec 11: RB and QB Year 2-3 challengers (lab 49, scripts/backtests/lab49/; Gemini's spec).**
  y2_model.py's own code (step 0: every held-out row matches data/rookie-y2.json, RB 222, QB 84). Rule filed first:
  season-end hit mark with the Bonferroni percentile below zero, walk-forward 2016+ better, starter mark and Games 8 /
  12 not worse. RB: no-touchdown PPG, a last-4 recency blend, + targets per game, + EPA per touch: all worse at 15+
  (+0.0010 to +0.0050). QB: PPG over 15+ attempt games worse (+0.0113); that plus an 8-start cap on the games share
  better at 20+ (-0.0103, 7 of 13 classes; walk-forward -0.0201) but its range runs to +0.0251 and 16+ is worse; it
  lifts the 6-10 game QBs from 15% said to 23% (33% did). + passing EPA per attempt: worse at 20+ (+0.0105), better at
  16+ (-0.0182, 9 of 13) and Games 8 / 12 (-0.0141). F6 should start from the 8-start cap's numbers. Gemini audited
  labs 47-49 (Dec 12): PASS on method and write-ups, with the two notes now in the lab 47 entry and F6.
- **Already tried, written up Dec 12: pre-draft QB rushing yards per game in place of the rushing share.** Gemini
  (Dec 12) asked whether the team-rushing denominator distorts the share. The Dec 4 research (~/qbr/test2.py, not in
  the repo; 129 QBs, 2011-23 minus 2014, each class held out) had already tried non-sack rushing yards per game and
  never recorded it; rerun Dec 12: 20+ AUC 0.848 vs the shipped share's 0.860 (Brier skill 0.367 vs 0.377), 16+
  0.863 vs 0.871 (skill 0.496 vs 0.486). The share stays. A best-season version is untested.
- **Passed, Dec 12: QB next-year odds (lab 50, scripts/backtests/lab50/; January J3 / J4 plus Gemini's ideas).** Plan
  filed first, amended before any run to grade base seasons 2011-2024 (owner). Step 0: every RB / WR / TE sell-table
  cell and the WR formula reproduce exactly. QBs have no next-year odds today, so the baseline is the base rate:
  the WR formula's form (PPG with 6-point passing TDs, age, last season's PPG, no-such-season flag), 16+ next
  season, 331 seasons: log loss 0.5928 -> 0.5331 (98.33rd percentile -0.0229), 12 of 14 seasons, walk-forward
  -0.0596, top band said 89% did 86%: PASS. Adding passing EPA per dropback or rushing PPG passes too but adds
  nothing over it. Not shipped (freeze): J11. RB: all three forms beat the sell table on the point estimate (best,
  + career touches, -0.0164, 10 of 14) but none clears the bar; the table stays. TE: the formula on PPG without
  touchdowns -0.0515 (90% range clears zero, 97.5th +0.0039) with its top band 9 points high; the table stays.
  Missed-season veterans (J3): 87 graded, skill +0.072, range through zero, bins far off: no percent stays.
- **Not shown better, Dec 11: sliding breakout age in the WR prospect model** (owner's question: Egbuka, breakout
  19.9 and WR3 drafted, outranks McMillan, 20.4 and WR2, because early breakout is a yes / no line at 20.0). Lab
  outside the repo (forms and rule written first), wr_model.py's own fit on the 449 settled drafted WRs, 14+ and 12+.
  A = breakout age as a number (clipped 18.5-22.0, none = 22.0) in place of the cutoff; B = cutoff plus that number.
  Each class held out, 14+: A +0.0032 log loss (-0.0024 to +0.0086), AUC 0.845 -> 0.842; B +0.0017 (+0.0008 to
  +0.0026). Walk-forward 2016 on: A -0.0001 (-0.0097 to +0.0099), B +0.0030. 12+: both slightly worse. Neither passes,
  so the cutoff stays. That is "not shown better; too few hits to tell", not "worse" (Fable, R40-02): with about 71
  hits at 14+, if the sliding form were exactly right this test would confirm it only about 1 time in 10 (11% of 400
  made-up outcome sets), and form A put all 93 WRs with no breakout age at the worst age, though as groups they hit
  at or above what their draft slots expected. Fable's form D (the number where there is one, plus a "no breakout
  found" flag): each class held out -0.0031 (-0.0082 to +0.0014), AUC 0.845 -> 0.855, better in 9 of 14 classes;
  walk-forward -0.0063 (-0.0166 to +0.0015), better in 6 of 9; the only form ahead of the cutoff in all four cells,
  and it still fails the rule (its range doesn't clear zero). Repairing the seven transfers doesn't move the verdict
  (A +0.0031, D -0.0021); on fully cleaned ages (transfers, aliases, "none found" and "no data" as two flags) the
  sliding form is level with the cutoff (+0.0012, -0.0033 to +0.0058; walk-forward -0.0035, -0.0089 to +0.0015) and
  cleaning helps the cutoff slightly (-0.0009): part of D's lead was its flag soaking up miscoded players like Addison.
  The limit is hits (71), not data; only more classes help. 2025 pair at 14+: shipped McMillan 51.5, Egbuka 61.6; A 58.4 / 53.3; D 54.7 / 52.1. Also
  from the lab: walk-forward from 2016, the shipped cutoff itself scored worse than draft slot and early declare
  alone at 14+ (+0.0110, +0.0006 to +0.0240); each class held out it helps (-0.0060, -0.0152 to +0.0037). February
  pre-draft refresh: retest form D with "no college data" kept apart from "none found" (cleaned ages: 2025 pair
  cutoff McMillan 50.9 / Egbuka 61.8, sliding 54.5 / 52.1), and look at the cutoff's walk-forward result. Once that
  rebuild fills Marquise Brown's (2019) breakout age, add him to check_data.py's patch 121 list with the other eleven
  (Gemini on 121), and check the rebuild's other breakout changes against the eleven set by hand.
- **Data freshness and model integrity checks (Dec 11, patch 119).** tests/site/check_data.py now turns the daily
  site-checks run red when an updater stalls or a model file ships broken numbers (spec from Gemini, via the owner).
  Freshness reads each file's own timestamp or date key, never file times (a checkout stamps every file "now"):
  ktc.json (and 300+ players), ktc-history.json and fc-history.json (stamp and newest day), data/fc/manifest.json (and
  no format kept "stale" or "failed"), data/depth-chart.json within 48 hours; data/trades/index.json within 72;
  data/board-consensus.json "fetched" within 10 days. In season only (Sep-Jan and the current stats file not final,
  so it goes quiet after Week 18 by itself): proj.json and streamers.json within 8 days; the latest Weekly Report
  edition, ppg.json, the stats file and the newest data/pred-log file within 10; rookie-y2.json "through" no more
  than one week behind the stats file's weeks. SKIP_FRESH=1 skips freshness. ppg.json had no time of its own:
  write_ppg now stamps "built" when the numbers change (an unchanged rerun keeps the old stamp and doesn't commit);
  the committed file carries the Dec 8 refresh's time. Integrity: predraft-{wr,rb,te,qb} (rows, the current class,
  tier names, odds 0-100, WR 14+ <= 12+, RB 15+ <= 12+, TE 17+ <= 12+, QB 20+ <= 16+ and 24+ <= 20+, settled rows'
  six season counts); predraft-b2s (four positions, cols / coef / mu / sd / impute the same length and finite, sd above 0,
  values 0-35); rookie-y2 (four positions, tiers, proj 0-40); proj.json (9+ players a team, PPR 0-60, QB 6-pt
  -10 to 60) and streamers.json (odds 0-100, kickoff times in season); age-curves sell cells (0 <= k <= n, n > 0),
  nextYear.WR's six numbers; ppg.json 200+ players with last-season PPG on half or more. Left out on purpose: "QB
  6-pt >= 4-pt" (the 6-pt format here also takes -4 an interception, and the two are separate fits; 4 QBs project
  lower at 6 points this week, correctly). For email on a red run: GitHub notification settings, Actions.
- **Next-year odds: WR formula, season age, thin cells; Profile Buckets tier record (Dec 11, patch 118).**
  Fable's owner-requested lab on the "Next-year odds (age table)" line (agetable_lab.zip; forms, tests and pass rule
  written first): the table had never been graded. Every cell recounts exactly from nflverse (RB, WR, TE at +0.5 a
  catch). Held out it beats a flat rate everywhere; it sorts RBs fairly (AUC 0.70), WRs and TEs weakly (0.63). WR: one
  cell held 157 of 342 seasons (every WR under 31 at 15.0+ PPG read 76%). Form C (this season's PPG, age on Sep 1,
  last season's PPG with 8+ games, a flag for none) passed all three tests (each season 2015-24 held out -0.0337,
  -0.0681 to -0.0007; walk-forward 2018-24 -0.0359; 2011-14 from 2015-24 -0.0309), AUC 0.63 -> 0.73, better in 8 of
  10 seasons; without last season's PPG it does not clear zero; a finer table (more PPG bands) does not help. RB: keep
  the table (nothing passed). TE: form D (+ share of games) passed narrowly on 114 seasons; held (owner, Dec 11, on
  Fable's advice). WRs 31+ (38 seasons): neither form reliably better. Owner's calls (Dec 11): WR formula only; a player
  with a SELL badge keeps the table's percent on badge and card line (the cell's rate is the evidence for the flag;
  the formula is not better there: 31+ said 28 / 40, did 25; 29-30 under the median said 33 / 39, did 30); SELL rules
  unchanged. Built: `nextYearInfo` (index.html) = sellInfo, or for an unflagged WR the formula from
  data/age-curves.json `nextYear.WR` (Fable's 2011-2024 fit: 471 seasons, 288 repeated; scripts/age/next_year_wr.py
  reproduces Fable's 2015-2024 fit exactly here; the 2011 rows need the 2010 file, so rerun with --write in January
  where nflverse downloads). Every place that prints a player's next-year odds reads it (card panel and sellLine,
  calculator side's veteran average, Profile Buckets Compare `sellOdds`); badges, Scout sell rows, the League sell card
  and the strategy reason read sellInfo (flagged players only). ppg.json gains `pv` (write_ppg now reads CUR-2).
  Today's WRs: 24 with a line (19 on the formula, 5 flagged on the table; Fable R39-07 corrected 29); St. Brown 76 -> 87, Smith-Njigba 76 -> 98, Jefferson 76 -> 60, G. Wilson 58 -> 48.
  R38-01 (fixed): the table was built on age at Sep 1 of the PPG season; sellInfo read today's age, a year past it
  for a last-season line. The cell now uses the season's age (A.J. Brown 30% (7 of 23) -> 43% (13 of 30)); flags still
  read today's age. A last-season line says which season it predicts ("to post 12+ PPG in 2026 ... under 8 games in
  2026"). Thin cells (under 20 players) print the count beside the percent on SELL badges and the strategy reason
  ("SELL NOW · 9% (1 of 11)"). log_signals.py mirrors both (log_schema 3: age_s, pv, wr_formula_odds; repeat12_odds
  stays the table's). Profile Buckets (owner): a Tier record column beside each player's own odds (the tier's share
  above the hit and starter marks, every class, 3+ finished seasons; same numbers as the popup and card), the popup's
  tiles headed "What past <tier> <POS>s did" with the tier's average starter odds on the starter tile, and the card's
  tier tiles labelled "Past <tier> <POS>s (n)". A Longshot RB's own 11% at 12+ and the tier's 12.9% above 12 had read
  as one number disagreeing with itself. Next: January, rerun the WR fit with 2025 -> 2026 outcomes; RB and TE again.
- **Automated site checks (Dec 11, patch 116).** tests/site (README there) + .github/workflows/site-checks.yml: on
  pushes to pages / data / tests, daily at 12:47 UTC, and by hand. check_syntax.mjs (inline scripts compile),
  check_data.py (JSON parses, pick-odds rows add to 100, Year 2-3 odds 0-100 and hit <= starter, stats file present),
  check_site.mjs (Playwright, a made-up 12-team league from ktc.json, "Team 1".."Team 12": page errors on all 12 tabs
  at 1280 and 390, sideways scroll at 390, PICK_ODDS = data/pick-odds.json, latest saved Blend value vs today (same
  day: every player within 5%; a day behind: under 3% of players 30%+ off), Stats -> Players numbering under search,
  header search for a valued and a stats-only player). Style notes (hyphen minus, hyphenated year ranges, "n=") are
  reported, never red. Proven on a scratch copy with R28-04 and R28-05 put back: both failed. Found while building:
  the Rookies ± column and statsFmt (negative stats) now use a true minus; write_column.py writes season ranges with
  an en dash (output otherwise identical) and report.html dashes the ranges of older columns and grades on load. Rule
  going forward: a fixed bug gets a check here. Gemini's hardening, folded in before the push: "same day" uses the
  90th percentile of the gaps (a one-day lag can't pass as same-day), the surname search drops Jr. / Sr. / II-V,
  newlook.js / newlook.css trigger the run, an empty pick-odds table fails.
- **Value-change scale, search and fill-in fixes, wording pass (Dec 11, patch 115).** Fable round 7, briefs 28 and
  29. R28-04: srcHistVal0's blend branch applies the KTC floor (min(FC on KTC's scale, p.kFloor)) for players KTC
  doesn't list, as valueFor does, so trends, Value movers and the card graph share the value's scale (Abdullah: 93 ->
  1,017, not 93 FC-only -> 1,591); the card's 30-day tile says "history starts <date>" when both windows start on the
  same day. R28-05: Stats -> Players numbers rows in the unsearched list (same filters, sort and games filter) before
  the search; a searched player under the games filter shows no number. R28-06: a WR who is out and listed outside the
  top 3 counts as off the chart (the 3rd healthy WR is next up). R28-07: the header search adds up to 4 stats-only
  players from this season's stats file (loaded when the search opens) and opens openStatsCard. R28-08: "Player
  Invalid" (Sleeper's placeholder) shows as "Unknown player" with no position and no card button; the crawler stores
  that form from its next run. R29-01: Waivers modes read Contender / Retool / Rebuild (keys unchanged), the card's
  strategy box "Rebuild", the no-data stance label "Retool"; Scout Buy/Sell's timeline pills were left alone (next to
  the sell-window cards). R29-03: signed() helper (true minus) in five places and the value graph's axis; season ranges
  from the report data get an en dash; "n = 12"; Prospects board date "Dec 10, 2026"; Streamers and Depth times carry
  the zone. R29-04: tooltips on the card's value rank, Projections' rank and Stats' row number. R29-06: the four method
  folds are "How this works"; the five usage folds stay "How to use this tab" (two kinds, two names; Fable asked for
  one). Rookies' B grade badge darkened to #9a6500 (4.96:1). Not done, owner's call: R29-02 (answered Dec 11: a
  mark includes exactly 15.0; done in patch 122) and R29-05 (stance colours share
  blue / green with ownership; owner Dec 11: leave as is and close it. Red is kept for sells and busts, and every
  ownership and stance colour already sits beside its words: FA, (you), a manager's name, Contender / Retool / Rebuild). Gemini's conditional pass, folded in before the push: the phone Stats cards print r.no
  too; boardDay() checks isNaN (Invalid Date doesn't throw); `out` confirmed in the fill-ins closure; the report's two
  literal ranges and Profile Buckets' other five "n=" labels fixed.
- **Sleeper archive QB scale, QB Year 2-3 penalty, young BUY graded, Projections fixes (Dec 11, patch 114).**
  Fable briefs 30, 35, 36 and 28 (start). R30-01: the archived 2022-2025 QB totals count a projected interception +2
  (2026: -1); sleeper_archive.py now scores each QB row from its own stat line at Sleeper's default and stores pass_int
  (Fable's sample: 2026 rows unchanged 52/52, 2022-25 rows drop by 3 x INT for 109/112, avg 2.36). The archive files
  change only when the Archive Sleeper projections workflow is re-run; then re-run the QB rows of sbt_blend.py and the
  weight fit (see the correction under "Streamers on the real blend"). Matchup divisors kept (Fable brief 30 part 2:
  10.0 / 10.1 / 10.1 on the blend, under a point of win chance from 9.6 / 9.6 / 9.8). R30-02: projOf's 4-point branch
  takes Sleeper's side of the QB gap as pts_ppr - pass_int (our PPR counts INT -2, the stored total -1; the QB blend ran
  0.6 x projected INT low, about 0.4; no saved league uses that branch). Brief 35: y2_model.py fits QBs at C = 0.03
  (others 0.3): season-end bands 55.6 / 50.0 / 12.5 / 28.6% (18 / 24 / 8 / 7 QBs), as Fable's; re-run on the Dec 9 data
  copy, Mendoza 21.7 -> 25.0, Nix 66.3 -> 62.7, Ward 60.4 -> 63.1, max move 3.6, WR / RB / TE unchanged; the scheduled
  refresh rewrites data/rookie-y2.json. Card and Rookies QB text: 6 of 18 past QBs with 6-10 rookie games reached 20+
  (odds said about 15%). Brief 36: the young R:BUY passed its pre-registered test (2021-24, point-in-time odds: 62%
  right [54, 69], edge +6.6 [+2.4, +10.4], n 130 / 51 players; 75% once each; without the odds check 45%), so the "?"
  and "Untested" line are gone and STRAT_TRACK.live carries the record with its own seasons. R28-01: Projections ranks
  ("#" and QB14) are counted before the search. R28-02: a blank Ours has a tooltip. R28-03: Scout -> Waivers' Trending sort
  only re-orders value-list free agents in Sleeper's most-added feed (often none in a deep league); a note beside the
  button now says how many are trending, none, or that the feed didn't load. Open (owner's call): brief 36 (c), the
  injury BUY gate (patch 112) removes buys that worked at 6 months (86% right, 7 players) and helps only at 12 months
  (35% vs 86% on 8 vs 4 players); Fable calls it the owner's call on the horizon. Brief 36 (d): if patch 113's 25%
  redraft cut behaves like "beyond CAP" rather than "unranked", 42% of C:SELL injury players play again that season;
  untestable (no redraft archive). Brief 30 part 3 (division-league odds) needs the playoff engine exposed as a pure
  function; not built.
- **Pick odds on the site's marks, strategy-tag rework, Auto fit on uneven trades (Dec 11, patch 113).** Fable brief 31
  R31-01 / R31-02 and brief 33 item 4; the owner chose "rebuild on site marks". scripts/build_pick_odds.py: Hit = QB 20+
  (6-point TDs), WR 14+, RB 15+, TE 12+ (1.5 a catch); Starter only = QB 16+ (both formats; QB_START_1QB gone), WR / RB
  12+, TE 10+; Hit pooled so it never rises later (both tables); both tables written to data/pick-odds.json ("sf",
  "oneQb"); the Nov table on its old marks kept as audit.sfNov2026. Superflex now 83/54/54/33/28/16/6/5 Hit (1-4 ...
  49+); 1QB 75/61/47/41/26/15/8/4. index.html loads d.sf (fallback copy of the same rows), and every label says Hit /
  Starter only / Bust (Chart graph and fold, pick card, pick badge "X% hit · Y% bust", compact pick view, Draft Board
  bars and key, glossary, About). Picks' young odds (youngOdds, Young core, Trade Finder pickYoungScore) read the Hit
  share, so they now sit on the same mark as players' Year 2-3 odds (they were the old "elite" share: higher now, e.g.
  1-4 83% vs 56%). The fold says "within about five seasons" (best season so far; Fable: close to a Years 1-5 window).
  Not pick odds, not changed: the rookie trackers' own "hit 12+ (elite)" summary lines.
  Strategy tags (2020-25 backtest cuts, scripts/backtests/strategy_tags/; trimmed rules): injury tags only when out for
  the season = on IR and FantasyCalc redraft value under 25% of the median of the top CAP redraft values at his
  position (the test's stand-in was "no rest-of-season rank"); Love (77%), Adams (113%), Montgomery (37%) now go
  through the normal rules. rsell_gap: WR / TE 28+, no QBs (as built 53% right, 48% once each; 26-28 44%, QBs 44%;
  28+ no QBs 61%, 57% once each, edge -10.7% [-14.4, -7.1], n 345; the cut is partly in-sample, STRAT_INSAMPLE).
  rbuy_ir: 69% at 6 months, 55% at 12 (edge about 0), so its reason and track line call it a short flip.
  (`rsell_gap` and `rbuy_ir` are both off from `cuts-january` on, Dec 31: counted once a player, neither was shown to beat a coin, 57% of 21 and 57% of 103.) Fine as is:
  cbuy_gap 67%, csell_gap 72% (every Years bucket and week), rsell_age 73%, rsell_gate 70%, dsell 71%. Untested here:
  the model-backed young buy (graded in patch 114 from Fable brief 36).
  R31-03: calibrateAdj fits on uneven trades only (a 1-for-1 can only vote for "off"); with none, no fit (source
  default). The readout says the gaps are the uneven trades'. Stud premium for 24-team leagues: unchanged (Fable: keep).
  Gemini's patch 112 nit: tdg_sums skips a target at or below 0.
  Gemini's patch 113 review, folded in before the push (Dec 11): Draft Board's hitOf is the Hit column alone (it still
  added Elite + Starter from the old marks, so a 1-4 pick read 89% hit next to an 83% bar); calibrateAdj works out the
  source comparison before the uneven-trade check, so a league whose recent trades are all even still sees it.
- **Top-down on the blend, graded only + rebuilder injury BUY gate (Dec 11, patch 112).** scripts/proj/scorecard.py
  now grades Fable's lab form live as top_down_blend_test: the page's number (blend, or the one source that has him)
  scaled toward a betting-line target per team and group (run = RBs, pass = QB / WR / TE), target = a + b x implied
  + c x spread re-fit each season on 2020..S-1 raw stats (2026: run 11.45 / 0.481 / 0.072, pass -2.06 / 2.873 / -0.613),
  sum = every projected player in the group minus Out / IR / Sus / PUP / Doubtful, half strength. "tdg" k = run 1.0 /
  pass 0.97 (the lab's median played share), "tdgm" k = 0.971 / 0.957 (ratio of totals, keeps the average). Lab re-run
  here on our own build (FIRST_TRAIN 2020): blend 4.586 -> tdg 4.559 (4 of 4 seasons; Fable 4.585 -> 4.558), start/sit
  56.89 -> 57.41%, bias -0.16 -> -0.23; tdgm 4.569, bias -0.15. Week 13 live: blend 4.264 -> tdg 4.247, tdgm 4.256;
  played share run 1.0 / pass 0.963 (the lab's k: 1.0 / 0.97). Nothing on the page uses it; decide after a few
  graded weeks. The old patch 99 test (our half, one
  group) stays. Strategy tags: the rebuilder injury BUY (young, on IR, 3,500+) skipped the model check, so Jadarian
  Price (Year 2-3 odds 17%) was a BUY; a Year 1-3 player with model odds now needs the same gate as the other rebuilder
  buy (Year 2-3 odds 50%+, Blue Chip / Cornerstone before 2 games, or a hit season), else HOLD with his odds in the
  reason (kr rhold_ir). Veterans unchanged. The 2020-25 test (69%, n=42) had no gate; its track line now says so.
- **Fable brief 33, items 1-3 (Dec 10 night, lab only; nothing shipped).** (1) Year 2-3 model on a Years 2-4 target
  (stand-in fit, classes through 2022): no range clears zero at any position; per-class spread mixed (steadier at RB,
  less at the WR starter line and TE hit line); WR / TE orders unchanged, RB 2025 moves a little (the 2-4 fit leans less
  on rookie PPG). Not adopted. (2) Day 3 RBs (after pick 105) with a 12+ PPG rookie year: the shipped fit said 34% for
  15+ in Years 2-3 and 0 of 5 did (Morris 2012, Stacy 2013, Howard 2016, Mitchell 2021, Pierce 2022; none beat his
  rookie PPG in Years 2-4); every other cell calibrated. Reproduced here from data/rookie-y2.json. A model term doesn't
  clear zero (two-term version exploratory). Current backs it would describe: Jonah Coleman and Emmett Johnson (2026),
  Bucky Irving (2024). Card note PARKED (the owner, Dec 10): he expects Irving to break it, and Irving is on
  pace (rookie 14.4; Year 2 13.8 in 10 games; Year 3 19.1 through 12 games, 2026). Revisit after the 2026 season with
  Irving counted (classes 2011-2024): if he finishes 15+, the line is 1 of 6, and the case for a note is weaker. (3) WR B2S + draft age on top of the shipped form: rank +0.007 (clears zero), miss -0.014
  (doesn't), walk-forward flat; closed (wr_age.py reproduced exactly). Items 4-6 not reached.
- **Repeater figures removed site-wide (Dec 10, patch 110, the owner).** Tested first (scripts/backtests/b2s/repeater_lab.py,
  classes 2011-2020, each class held out): the tier repeater rate, alone or with the hit odds or the B2S projection,
  added nothing at WR / RB / TE for 2+ hit seasons, a second hit among those with one, or starter-level seasons; hit
  odds alone did best (AUC 0.81-0.85 on 2+ hits). Among players who hit once, nothing pre-draft predicts a second hit
  (hit odds and B2S AUC about 0.5), which is why the rate looked high everywhere and separated nobody. One cell went
  the other way: QB hit odds + tier repeater on 33 QB hitters (second hit AUC 0.835, log loss -0.18); 1 of 12 tests,
  thin, noted only. Removed: Models tier popup tile (now "Best 2 yrs avg": the tier's average actual B2S, PPG, with
  n), Models matrix Repeat column, legacy matrix 12+ / hit-mark Repeater columns (Compact keeps hit rate + 2+ seasons
  at the hit mark), bucket card Repeater tile, bucket modal Repeater Odds (now 2+ Hit Seasons, of the bucket),
  Compare strip Repeat bar, Prospects tier table Repeat column and phone line, player card "Hit again" (now the tier's
  Best 2 yrs avg), help / legend / nav text, the calculator's "Value + Repeater Analysis" line. Kept: the data
  (BUCKETS rep, BUCKET_MATRIX lowRep / hitRep), next-year odds (age table) and SELL cards (a different measure),
  the Trade Finder goal key "repeater" (its label already reads young-core hit odds). Dead code left as is:
  index.html bucket bar (returns early) and the old bucketBadge branch.
- **Draft Board "Proj best 2 yrs" sort (Dec 10, patch 109).** Best available: Market / Hit odds / Proj best 2 yrs
  (byB2s: e.b2 desc, no projection last, ties by market; amber note on All, since PPG isn't comparable across
  positions). A reading aid for rounds 3-4: 56% of Day 3 WRs (36% of Day 3 RBs and TEs) show hit odds under 5%, while
  their projections run about 1-5 PPG at one decimal. Not a draft order: Fable's brief 24 addendum 4 (b2s_order.py)
  found B2S worse than the hit odds in every order form in superflex and nothing beating the draft-week market; B2S as
  the Year 2-3 model's prospect input was also slightly worse than the hit odds at every position (y2_input.py).
  Same patch (the owner): the Models tier popup's tiles and the share image's tiles run Season >starter, Hit, Season >elite
  (low to high; was Hit first). The share image's green value follows the Hit tile (now index 1).
- **WR B2S projection + early breakout (Dec 10, patch 108).** From Fable's lab note (round 6, after brief 25).
  scripts/predraft/b2s_proj.py WR cols lr + bsp + eb (eb = breakout age 20.0 or younger, already in the WR hit odds).
  Rechecked in scripts/backtests/b2s/eb_lab.py: each class left out, rank 0.659 -> 0.673 (+0.014, 90% range +0.002 to
  +0.028, better in 8 of 13 classes), miss 3.26 -> 3.19 (better in 10 of 13); walk-forward 2015 on 0.625 -> 0.651,
  3.25 -> 3.18. Slot + eb without bsp was level or a hair better but chosen after the fact; bsp kept. Upcoming class:
  flagged WRs +0.8 PPG, unflagged -0.3. prospects.html b2Calc now builds its inputs from the file's cols. Tested and
  not added (B2S target, each class left out): RB / TE weight, height, draft age, Speed Score, yards per team play,
  rec yards per pass attempt, a rough teammate score; WR early declare, draft age (11 of 13 classes better but the
  range includes zero; a candidate to recheck), the Breakout Score in the WR 14+ hit odds (worse).
  Also: the outside source's name taken off two Profile Buckets labels (the Breakout pctl footnote and the comps
  strip's "College production" row) and out of code comments; b2s_proj.py's header no longer carries the Dec 9
  head-to-head (it stays in git history before this patch).
- **Fable round 6, brief 23 fixes (Dec 10, patch 105).** R23-01: Streamers drop a team's players at its kickoff
  (build_streamers.py writes "ko", each team's kickoff in UTC from games.csv's gameday + gametime, US Eastern; report.html
  hides started teams' rows, If-he-sits cards and D/ST, says which teams kicked off, and re-renders itself at the next
  kickoff within a day). Before, Thursday's players stayed offered as pickups until Saturday's run. R23-02: the tier
  popup drops its context-only columns, last first, when the table doesn't fit a desktop window (WR Breakout pctl then
  Best 2-yr; QB Best 2-yr then Type; RB / TE Best 2-yr) and says so; phones keep the sideways scroll. Measured at
  1336: WR and QB fit with one column dropped; 1280: QB drops two; 1440: none. R23-03: the TE elite-signal percent is
  floored (14.93% reads 14%, None), table and share image. R23-04: share-image chips, light 7+ = white on #047857
  (5.5:1), dark 4-6 label in the count's colour (6.5:1). R23-05: a tier-colour dot beside each tier name in Models.
- **Classic look retired (Dec 10, patch 107; the owner: "the new ui is great").** newlook.js always puts html.nl on
  every page; a device with dtc_look = 'classic' is moved to 'new' on load (the storage event carries it to open tabs
  and frames). Gone: the Classic header's "New look" button (#btnLook), the New look header's switch and the phone
  menu's "Back to the Classic look"; the lookBtn() wiring. dtcLook keeps its shape (isNew() is always true; set()
  can't pick Classic) so nothing that calls it breaks. page_log.mjs checks the New look only. Still in the pages,
  unused: Classic markup, the Classic-only CSS, and every NLON() / *NlOff() branch. **January cleanup:** delete those
  (and the #btnLook rule in newlook.css / scripts/ui/gen_newlook.py); then, as planned, one small shared .js for rules
  that are copied across pages (name normalization, team-code fixes like LAR -> LA, the 3+-season "rated" cutoff), and
  split index.html's script into a few plain .js files by tab. The iframes stay unless their trapped popups or
  duplicate fetches start to bother.
- **Sunday runs after inactives (Dec 10, patch 106; Fable's inactives lab, the owner said build it).** proj-refresh.yml has
  two more Sunday runs, about 11:41am and 3:05pm Eastern (inactive lists post about 90 minutes before kickoff). Each
  window has a daylight-time and a standard-time UTC cron; a gate job runs the one whose name matches that day's Eastern
  offset (by name, not clock, so a late GitHub start still runs). build_proj.py now reads Sleeper's players file once a
  run (injury_status, else IR from status, as update-ktc.mjs reads it): a player Questionable on the final report whom
  Sleeper lists Out / Doubtful / IR / PUP / Sus counts as out (no projection; teammates get his vacated share) and
  proj.json's "late_out" lists them. Questionable players only: the lab found adding every absent player over-bumps
  (+0.32 across the board). Lab: same-position teammates of a Questionable player who sat were projected 1.17 too low;
  told he sits, +0.30 (5 of 5 seasons). Test here (Week 14 files, a made-up Questionable Chase ruled out): only CIN
  players moved, Higgins 13.76 -> 14.63, the other CIN WRs +0.8 to +0.9, TEs +0.4, RBs up to +0.4. The projlog snapshot's
  status now comes from the same players file when it loads (the projections feed's copy lags, and Sleeper drops a
  ruled-out player's projection row, which left Thursday's Outs blank); else the feed's copy as before. Not covered:
  healthy scratches never on the report (the lab found their teammates already fine), and Thursday / Monday nights.
- **College production profiles: nothing added (Dec 10, owner question; Fable brief 25).** Tested against the shipped
  Prospect Models' held-out odds: dominator and weighted dominator (WR), team and backfield dominator (RB), an "elite
  WR" checklist (top-40 pick, 6'0"/200, sub-4.60, breakout at 19, 600/6 early), an "elite RB" profile (14 items) and an
  "elite TE" profile (7 items). None adds out of sample; the model's odds already match what happened for each group.
  Route and charting items (YPRR, target rate, first downs per route, YAC, missed tackles) need paid charting data: not tested.
  RB early production (1,500 scrimmage yards in one of the first two seasons) looked like a lead, then tested inside
  the RB model (scripts/backtests/rb_early_production.py): 2011-24 15+ log loss 0.3299 -> 0.3275 (classes resampled,
  range includes zero), walk-forward slightly worse, the 2011-14 holdout worse but too small to call; most of the gain is
  13 backs in 2015-19, and readings by age or rushing only show nothing. Not shipped; recorded as not shown. Retest
  when the 2025 and 2026 classes settle (the continuous version, log of early yards, is the steadier one).
- **Profile Buckets phone tiers: Starter / Hit / Elite (Dec 10, patch 104c; owner request).** In Compact (the default
  under 640 px, both looks) the Prospect Model tier table shows three columns, the share of the tier with a season above
  the starter / hit / elite line (WR 12 / 14 / 16, RB 12 / 15 / 18, TE 10 / 12 / 17 at 1.5 TEP, QB 16 / 20 / 24),
  the same three as the tier popup's tiles, in place of the hit column, QB's Years 1–3 column and Repeat. Each is the
  season-above-mark column (over[i], tap for the players). The full table (Compact off) is unchanged. The new-look phone
  cards take their label from the header's data-lab.
- **Profile Buckets share image (Dec 10, patch 104a; owner request).** The Models tier popup has a "Share image"
  button (header and above the table) that draws the table's current list (filter, sort, year range, QB type) as one
  1080-wide PNG on a canvas, up to SHARE_MAX = 60 players (about 1080 x 10,600 px at the cap, inside phone canvas
  limits), in the page's light / dark theme: header tiles as in the popup, then per player the name (a "Yours" chip
  for the owner's players, no other manager's name), draft year, pick, the position's note (TE: rec-yard share and
  the Strong / Some / No elite-signal tag), P(head+) and P(second+), the outcome and a chip per season mark. A preview
  overlay offers Share (Web Share with a file, where the browser allows it; the hub's Profile Buckets iframe has
  allow="web-share") and Save image (a download link); press-and-hold works on phones. The popup is max-w-[96rem]
  (was 5xl) with tighter cells and shorter projected-pick text (the detail is in the tooltip): every column fits at
  1440 wide for all four positions, and TE fits at 1280.
- **Streamers on the real blend (Dec 10, patch 103c).** Fable's sbt_blend.py (reproduced here to the digit) joins
  Sleeper's archived weekly numbers (data/archive/, sleeper-archive.yml) to the walk-forward projection. Those numbers
  already knew Sunday's inactives (Out / Doubtful 0% projected; Questionable who sat averaged 0.5), so this is a best
  case next to a midweek list, and it can't test the Questionable x 0.75. Blend miss 4.59 vs ours 4.77, Sleeper 4.69
  (19,823 player-weeks). Band on the blend 33.3% usable (ours alone 32.7%); thirds within 1-5 points of the card
  table, so ODDS stays. Reasons, with minus without at the same blend projection: matchup +3.3 [+0.8, +6.0] and team
  total +3.1 [+0.8, +5.5], 4 of 4 seasons (at the kept positions +4.1 and +4.4); usage +0.1 [-2.2, +2.3]: dropped as a
  reason (KEY_POS usage = none; the xFP stays in the facts line); usage up, legs, i10 lean positive, unproven; matchup
  at RB / TE +2.3 with the range through zero, not restored. Counted on the new rule: none 31.2%, one 36.9%, two or
  more 42% (273). Sleeper's archived QB number runs about 3.3 over what QBs scored in 4-pt PPR; the live snapshot
  stores the same field (stats.pts_ppr, Sleeper's default scoring, interceptions -1) and runs the same way (Week 13
  QBs: Sleeper 16.5 vs ours 14.4), so the archive is on the live scale. Ranks within QBs are unaffected; the page's own
  Projections score Sleeper's stat line in league scoring, so only snapshot tools (Streamers, scorecard) carry it.
  Candidate, not done: score the snapshot's Sleeper number from its stat line. Least-squares blend weights on these
  seasons came out QB 0.70, RB 0.30, WR 0.42, TE 0.64 (the shipped weights are a standing decision; not changed).
  **Correction (Dec 11, patch 114, Fable R30-01): the archive was NOT on the live scale for QBs.** In 2022-2025 the
  stored pts_ppr counts a projected interception as +2 (from Week 5 of 2022 on; earlier 2022 weeks fit neither +2 nor
  -1); every 2026 week counts -1. Checked on Sleeper's raw JSON for 14 weeks of 2022-2025 and 6 of 2026. So the
  archive's QB number ran about 2.4 above the live scale, and Sleeper's real lean on QBs is about +0.15. On the live
  scale Fable's QB weight curve is flat with its low at 0.45 (shipped 0.6, 0.01 off the bottom); the matchup divisors
  fit 10.0 / 10.1 / 10.1 on the blend (shipped 9.6 / 9.6 / 9.8, within a point of win chance: kept). sleeper_archive.py
  now scores every QB row from its own stat line at Sleeper's default (interception -1) and stores pass_int. Until
  the Archive Sleeper projections workflow is re-run, the QB rows of anything fit or graded on the archive (this
  bullet's QB band and least-squares weight, the projections lab's QB lines) are on the wrong scale; re-run them
  after. The live snapshot is left alone (Fable: its +0.72 against nflverse is the normal rule difference, and the
  blend there already runs a little low).
- **Prediction log (Dec 10, patch 101; graded later).** `pred-log.yml` freezes each Tuesday night what the site said
  before that week's games, in data/pred-log/<date>.json (leagues L1..L4 with their format; rosters by number; no
  names or ids; playoff rows are roster number and odds only, Fable R22-07). How to grade each part, once there are
  enough weeks (Fable R22-06: everything each comparison needs is logged from the second file on):
  - Strategy tags (C: / R: with the rule key): C: against the player's points over the rest of the season, R: against
    his KTC value about a year later, each rule against the untagged players logged beside it ("hold": same position,
    value and the two ranks). Grade each player once, at his first appearance with that tag: the same players repeat
    every week and would make the sample look ten times its size. The "R:BUY?" rule has no history: grade it first.
  - Waiver top 10s: each mode's picks against the rest of that day's logged free agents ("free", same league), on
    rest-of-season points (balanced, compete) and value a year later (rebuild); Trending and Usage the same way.
  - Playoff odds: Brier score of playoffs / bye / title per roster against what happened, against a records-only
    baseline rebuilt from Sleeper's matchups (same record, same games left). Weeks with one game left are nearly all
    0 or 100 and say little; weight the earlier weeks. Odds are logged to one decimal from the unrounded simulation (from the second file on), so ">99%" isn't stored as 100.
  - Pick values: one scale, value against later value: the pick's logged value against the drafted player's KTC value
    one and two years after the draft (a value can't be set against a Year 2–3 hit probability).
  - Trade cards (each league's `cards`, from Dec 2026; Lab 61 R43): the card's call for both teams on every two-team
    trade of the league's last 14 days, read on the rosters as before the trade (IR and taxi status and the roster
    counts moved back too). Each record has the score, the points by category, the four reads, every asset's KTC /
    FantasyCalc / Blend value that day, and the raw inputs behind the points (`raw`). Repeats: keep each `code`'s
    earliest record (the trade log's one-way hash; two runs' windows overlap by a week). Grade at 6 and 12 months:
    each side's received assets' values then (same source) against what it gave up. To test other weights, replay
    each side with scripts/log/card_replay.mjs (at the page's weights it gives the logged score). `ready` says which of
    the card's data were loaded when the cards were read. The pass rule is in
    scripts/backtests/lab61/PLAN.md (R43). February to August the run logs the cards only.
  The first file (2026-12-10) predates the hold / free lists and had its playoff rows trimmed the same day.
  The page check (every tab, both looks) is the other half: a red run means a visible ${, NaN, undefined or
  [object Object], or a page error. The changelog sections carry data-pagecheck="skip" (their text names fixed NaN
  bugs).
- **Tier rates count only players with 3+ finished seasons (Dec 10, the owner: "a 2025 rookie who hasn't hit 14+ yet isn't
  a miss; he's unfinished").** "rated" in index.html (MODEL tiers, modelTierStats) and bucket-explorer.html is now
  class year ≤ last completed season − 2 (QBs also when their Years 1–3 flag is set); early hits aren't counted either,
  which would push the rates up. WR Cornerstone: 43.5% (20 of 46) → about 51% (20 of 39).
  (Gemini's Patch 100 review) prospects.html's Tier track records use the same rule (its own copy of the last-season
  read); WR Cornerstone 20 of 39 there too. The Profile Buckets modal reads 2011–2023.
- **AGE_2Y young RB / young WR split: withdrawn, table unchanged (Dec 10, Fable's re-check, rbwr.py).** Rebuilt on the
  table's own recipe (November starts 2020–24, DynastyProcess value put on KTC's scale by rank, 3,000+, superflex and
  1QB pooled, relative to the 21–23 median 0.85 vs the comment's 0.84): RB 21–23 0.98 (table 1.01), RB 23–25 0.92
  (0.92), RB 25–27 0.78 (0.80); WR 21–23 1.03 (1.02), WR 23–25 1.07 (1.00, the table never rises after 22), WR 25–27
  0.95 (0.97). RB minus WR at 21–23 −0.05 (range −0.25 to +0.14). The Dec 9 gap came from every-month starts and a
  lower price floor: cheap young players keep less at either position. Closes the "re-check first" item.
- **Fable round 4, brief 20 (Dec 10): stopped early (Chrome dropped).** Usage Chart (30 charts), tooltips for three
  players, the Breakout filter, K and D/ST projections (12 recomputed by hand) and the report card's projection
  numbers all matched; R20-01 (the xFP view's "PPG" is before bonuses) fixed in patch 100. Items 1c–3d are still open
  for a later pass.
- **Strategy call (Dec 10, the owner).** The untested rebuilder rule shows as "R:BUY?" with an "Untested" line in its
  reason (both removed Dec 11, patch 114, once Fable brief 36 graded it); the chart's note explains the time frames (C: this season's points, R: about a year of trade value, Scout's
  cards 6 weeks to 6 months).
- **Pace and pass-rate inputs: not added (Fable's lab, re-run here Dec 10).** scripts/backtests/proj_topdown/pace.py:
  4.729 → 4.736 with all 11 inputs (0 of 5 seasons better); no gain on top of the top-down step. Neutral-script pace
  needs play-by-play and wasn't tested.

- **Top-down projection test, live and graded only (Dec 10, patch 99; Fable's lab re-run here, the owner said build).**
  Idea: scale each team's projected players toward a team total from the betting line, target = 25.7 + 2.63 × implied
  total (all QB / RB / WR / TE PPR points; fit 2020–25), new = ours × (target ÷ team sum) ^ 0.5. Lab (walk-forward
  2022–26, our half only, scripts/backtests/proj_topdown): −0.028 MAE, 5 of 5 seasons, ranks starters better (0.409 →
  0.424), stacks with Fable's small changes (−0.048). Catch the lab couldn't see: live, the team sum is the projected
  set, which holds about 3 players a team who don't play (16.6 projected points), so scaling to it projects everyone
  about 0.6 low (looks better on MAE, is wrong); dividing out the played share (0.854) leaves −0.016 (4 of 5).
  scorecard.py now grades three versions on the real pre-kickoff snapshots (Sleeper's Out / IR / Sus / PUP / Doubtful
  out of the sum; the run's own logged lines): td (raw sum), tdk (× 0.854), tdw (the season's earlier weeks' played
  share). Output: weeks[...].top_down_test in data/proj-scorecard.json, with played_share and the median factor. The
  page doesn't read it. Ship only if one version beats the current blend on MAE without adding bias, over 4+ weeks.
  Real Week 13 snapshot, median factor before the share correction: 0.97 (the live sum runs about 6% over the line's
  target, fewer phantoms than the lab's 17%, so tdk may over-correct; played_share will say).

- **Trade-value records restated on KTC's scale (Dec 10, patch 98; Fable C-01, re-measured here, the owner said fix them).**
  The Scout / Weekly Report records were measured in DynastyProcess units (DP's value scale is much steeper than KTC's,
  so +20% / +42% for role risers overstated what the calculator would show). Re-run with the site's own pipeline
  (report_audit/market_after.py + t4_helpers.py on the full-history DP repo, flags.csv; ~/sig_check/m3.py, rows_k.csv),
  each DP value put on KTC's scale by rank (the KTC value at the same overall rank). It reproduced the old DP numbers
  exactly first. On the KTC scale, gain vs similar players / share that beat them:
    up (role risers)  +4% at 6 weeks, +9% at 6 months; beat 69% / 70% (n 220)
      under KTC 4,100 +7% / +12%, beat 75% · 4,100+ +1% / +4%, beat 57% -> Buy rows at 4,100+ say "mostly priced"
    hot               +4% / +7%; beat 70% (n 198)      cold  −2% / −7%; beat 39% (n 216)     down  −1% / −1%; beat 45%
  The records now lead with beat rates; graded.value carries unit: "ktc" and every reader ignores a value block without
  it (report.html GV(), index.html VG, write_column.py). The 2026-w14 edition was re-graded and its column rewritten.
  Not reproduced: Fable's faller drop (−8% / −13%); the site pipeline gives −3.6% / 0% in DP units. The faller card stays
  retired (the owner, Dec 10). First flag vs repeat flags: inconclusive, no "new this week" mark. C-05 (strategy call
  "untested") was wrong: STRAT_TRACK shows each tag's 2020–25 record; only its value edges (DP units) were dropped.
- **Take-it 30-day trend lines: notes, no points (Dec 10, patch 98; Fable's take-it lab, the owner's call).** They scored
  ±0.5 for "buying the dip" and against "buying near a 30-day high". On DP weekly history 2020–26 (vs similar players
  that had not moved, worth 1,000+): rose 15%+ -> +4% / +15% over 6 weeks / 6 months (271 cases), fell 15%+ -> −3% / −9%
  (175); 2020–23 strongly so, 2024–26 flat; buying the dip never paid. Sizes are about a third as big on KTC's scale.
  They now show under "Worth knowing (not scored)". The same lab's Hold read (61–66% right) stands on any scale; the
  card says "right about 6 in 10" when Hold moves 3+ points. Its AGE_2Y rebuild was withdrawn by Fable after the
  scale correction; only a young RB / young WR split is left to re-check (pending, the owner: re-check first).
- **Matchups "fit on 71,977 past pairs" has no script in the repo (Fable RT-02, Dec 10).** The divisors (10.5 / 9.75 /
  9.25) and word bands (54 / 58 / 63%) match the code, but nothing here reproduces the fit. Re-derive and commit it, or
  drop the sample size from the rule. Closed in patch 103: refit on 430,299 pairs (scripts/backtests/startsit/), 9.6 /
  9.6 / 9.8, and the pair count left the rule. Still open: that fit used our projection alone, while Matchups shows the
  blend with Sleeper (Fable brief 30).
- **Words (Dec 10, patch 98).** How it works has a glossary (AB_GLOSS, both looks, in search). The Weekly Report's
  "starter odds" are called top-24 / top-12 odds on the page (the code keeps starter_odds). The two age tables are
  labelled value (AGE_2Y) and points (data/age-curves.json, Team timeline only). Draft Board rail prints the hit mark.
  Next (patch 99, the owner Dec 10): pick-odds columns Hit / Starter only / Bust; TE hit 12+ and a 10+ starter mark
  (kept); QB starter 16+ in every format (QB_START_1QB goes) [both done in patch 113, Dec 11]; elite to the owner's ladder:
  QB 24+, RB 18+, WR 16+ (elite+ 18+), TE 15+ (elite+ 17+, 1.5 a catch), where elite shows [still open]. The owner's tracking: bust under the starter mark (TE under 12
  in his own sheet; the site keeps a 10+ TE starter).

- **Schedule Edge: the betting line and the points edge (Dec 10, patch 96; Fable's lab, re-run here, the owner and
  Gemini said build it).** scripts/backtests/schedule_edge_lab.py + schedule_edge_line.py (repo stats 2016–25 + nflverse
  games.csv; run from a scratch folder). Week 5–17 ratings frozen from earlier games, scored by rank correlation of the
  rating with each offense's next-game (or next-4) points vs its own average. Season raw FPA (the default) stays: PAE,
  Last 4, medians, xFP allowed, ridge offense / defense fits, last season's prior and pass-defense blends all tied or
  lost. The one gain: for a game with a posted line, add the offense's implied total minus its own average implied
  total (this season's earlier lines): 0.098 → 0.141, 90% range +0.028..+0.057, better in 10 of 10 seasons (closing
  lines; the Tuesday line is a little less sharp). Page: SE_LINE (points allowed vs league average, implied vs own
  average) QB 0.118 / 0.469, RB 0.225 / 0.273, WR 0.162 / 0.617, TE 0.180 / 0.265; no line: SE_SLOPE 0.278 / 0.300 /
  0.228 / 0.223 per point allowed. The edge (whole position group, per game, vs an average matchup; the fit's
  intercept is dropped since it's the same for every team) is shown under each team's rating and in the cell tips;
  a one-week window with posted lines (This week) is sorted by it; longer windows keep the plain rating sort. Fitted
  on PPR points; in other scorings the edge is approximate. Easiest eight minus hardest eight schedules over 4 weeks
  is about 1 point (QB / TE group) to 2–2.4 (RB / WR group) a game.
- **Model labs, Dec 9 (Fable, in its own sandbox; nothing shipped).**
  - Prospect models: about 50 changes tested leave-one-class-out against the live odds; none helps WR, TE or QB.
    Calibration is fine (WR said 5 / 15 / 29 / 52 / 75%, got 3 / 18 / 36 / 44 / 78%).
  - RB no-forty flag, Day 3 only: SHIPPED Dec 9 (owner's call, patch 93). Input `nf_d3` = no_forty (1 = no Combine
    forty in data/predraft_dataset.csv) × (pick > 105, D3_FROM in rbte_model.py), added to the RB model's own ridge (log
    pick, reception share, nf_d3 → log(1 + best two-year PPG), then the usual calibration). A plain (all-picks) flag was
    tried first and dropped: it halved the odds of early picks who skipped the forty, several of them hits (Jacobs 58 →
    35, Najee Harris 63 → 39, Mixon 37 → 20) and lowered Rounds 1–3 AUC. Backtests (scripts/backtests/rb_no_forty.py, the
    model's own code, repo data only): held out by class 15+ 0.796 → 0.817, 12+ 0.790 → 0.812, log loss better on both;
    walk-forward (each class from earlier classes, 2015–24) 0.799 → 0.824 and 0.823 → 0.848; within class better 16,
    worse 0, same 11; Day 3 flagged RBs (57, 0 hit 15+, 1 hit 12+) said 6.3% → 2.2% at 15+; the other Day 3 RBs 7.9% →
    9.1% against 8.8% actual; cutoffs 64 / 105 / 140 / 176 all help (105 is the end of Round 3); 200 random Day 3 flags of
    the same size matched the gain 1 time (0.5%). Fable's 2006–10 check (classes never seen, linear flag): 15+ 0.867 →
    0.878. It is not speed. Selection caveat: it was the best of ~50 ideas and the Day 3 cut was chosen after looking;
    the walk-forward, the every-class result and the permutation test are the reasons to trust it anyway. A class whose
    Combine hasn't happened gets the expected flag for his pick (model.nf: ~2% at pick 15, ~30% at 200), so only Day 3
    projections move; once nflverse's combine file has that season, a board RB with no forty there is 1 (watch name
    mismatches: combine_forty matches normalized names only). Check after shipping: the 2025 class at the March 2027
    rebuild.
  - Hit labels (a cleaner change than any new input): the WR / RB / TE `up` / `safe` flags are "a season at the mark at any
    point so far" (Hit Rates sheet, else best 8+ game season through the newest season), so a 2012 class has had a dozen
    seasons and a 2023 class three. Only QB's are Years 1–3. One window (Years 1–3) for every class would make the label
    the same for old and new classes; it changes every odds number, so it belongs with P-04 in the January refresh.
  - Rookie Year 2–3 odds: nothing from the rookie season adds to the live odds at any position; WR yards per target is a
    weak maybe (one of 48 tests), worth a look at next season's check.
  - Role Forecast: adding last season's PPG (veterans; today's formula for players without one) cut the next-4-games miss
    in every test season (Fable: RB 3.395 → 3.361, WR 3.202 → 3.125, TE 2.397 → 2.328, walk-forward 2020–2025). Re-run
    here with Fable's role.py: last-season PPG is the input that helps (WR −0.09, TE −0.05, RB −0.02 in that script's
    raw-input version); its exact table spec isn't in role.py. Owner's call: it would make the forecast part role, part
    track record, and the page would need last season's stats loaded and new wording.
    Lab 55 (Dec 12): the usage score beats xFP/G at every position (next-4 PPG miss RB 3.39 vs 3.51, WR 3.16 vs 3.22,
    TE 2.45 vs 2.54; ranges clear zero, 7-9 of 10 seasons); xFP as a sixth input adds nothing. Sent to Gemini with this
    decision for a workshop (usage_score_for_gemini.zip).
  - Weekly projection model (Fable, Dec 9–10; build_proj.py's own features and fit rebuilt from nflverse, walk-forward
    2022–26, 35,195 player-weeks; our half only, no Sleeper blend; not re-run here). As shipped: miss 4.73 PPR points
    (QB 6.07, RB 4.72, WR 4.83, TE 3.74), 0.27–0.38 better than season or last-4 PPG, unbiased and calibrated for
    starters. One change at a time: RB / WR trained on every position −0.02, last game's snaps / targets / carries /
    xFP −0.01 to −0.02, a 25 / 75 ridge / boosting mix for QBs −0.03, starting QB out −0.016 (QB only); rest days, wind
    and cold, own volatility, recency weights and other boosting settings did nothing. All the small gains together:
    4.726 → 4.705 (4 of 5 seasons) with no better ranking of starters (0.409 → 0.408). **Not shipped for now** (owner's call;
    recommended against Dec 10: about −0.01 once blended with Sleeper, no start / sit call changes). **Do not ship** boosting on absolute error:
    it cuts the miss by 0.105 by projecting everyone about half a point low (it aims at the typical game, not the
    average), ranks no better, and would only flatter the scorecard. The bigger levers are outside the model: the
    Sleeper blend (already tested, Dec 8: the v2 blend beat Sleeper in 2025 and 2026) and late news (game-day
    inactives; no nflverse file has them before kickoff).
  - Remaining tools (Fable, Dec 9–10, its own sandbox). Kickers: 4,311 kicker games 2016–25, the K formula misses
    3.62 a game vs 3.70 for the league average; no refit or added input (opponent allowed, wind, 15+ mph, spread, total,
    home, last-4 pace) did better in more than 7 of 10 seasons. Left alone; How it works now says kickers are close to a
    coin flip. Weekly Report starter odds: the role score as a third input, checked here walk-forward 2019–25
    (scripts/backtests/starter_odds_role.py, rows as bt_odds.py): TE 21.6% → 24.0% (90% range +1.3..+3.3, 6 of 7 seasons), RB 29.1% →
    30.0% (−0.6..+2.6, 5 of 7), WR 24.6% → 24.7%. **Shipped for TE only** (patch 97: bt_odds.py ROLE, write_column.py
    ODDS TE b0 −0.8471, w 0.0963 / 0.1435 / 0.2654; RB and WR coefficients unchanged). Pick odds table: slots 1–4 and
    5–8 reproduce on 2011–14 classes; Fable's rough rebuild had slots 9–24 10–20 points lower on hit rate with looser
    definitions. Closed Dec 10: a definition mismatch on Fable's side (its "hit" was the table's "Elite"); the script
    reproduces the report line for line (Fable, and again in brief 31). The table moved to the site's marks Dec 11 (patch 113).
    Picks over time (DynastyProcess pick ranks, 5 cycles, rough): December firsts ~5% under their April price, 2nds /
    3rds 6–14% over; two years on, first-round picks kept about their April value on average vs 0.3–0.8 for most
    veterans, which the trade card's 2-year Hold read doesn't credit. Directional only (one source, small samples); not
    acted on. Untestable today: Waiver Scanner order / Trending sort (no history: start logging the scanner's top 10 if
    it's worth grading next year), Trade Finder's "likeliest to take" (declined offers are never logged). The three
    rookie-*-tracker.html pages are unlinked but still rebuilt on Tuesdays: part of the January cleanup.
- **Public history and league ids (Dec 9 round 2, A-01 / A-02; owner's call, not changed).** Patch 86 took the trade log's
  league list and raw Sleeper transaction ids off main, but every earlier commit still has them (e.g. 25ea265:
  data/trades/leagues.json, 923 league ids). Removing them needs a history rewrite (git filter-repo) and a force-push,
  which the web-upload push can't do; it would also change every commit id. **Since Dec 30 2026 no league id,
  name or username is in the current files** (owner; the entry "No league is built in" below section 7). Every earlier commit still has the four
  built-in ones, and removing those needs the same rewrite: the owner was told, and hasn't asked for it.
  Dec 13 scrub: league names are League A–D everywhere in docs, comments and labels. The
  two rule constants are `QUOTA_LOTTERY_RULES` and `DIV_BRACKET_RULES` (po_core.mjs and lab59 read them by name).
- **Backtests behind two Stats lines are scripts now (R11-01).** scripts/backtests/role_forecast_blend.py reproduces the
  Role Forecast v2 numbers exactly (held-out seasons: RB 3.39 vs 3.44, WR 3.16 vs 3.24, TE 2.45 vs 2.50; better in 8 /
  9 / 9 of 10; fit on earlier seasons only: 7 of 9, 8 of 9, 6 of 8). scripts/backtests/breakout_profile.py re-runs the
  breakout profile with the page's own rule (boProfile): the Dec 1 script wasn't kept, so the page now quotes this run
  (Weeks 9–12 42%, 14 of 33; season to date at Week 4 / 8 / 12 / 17: 61 / 59 / 52 / 48%; round 3+ 15–21%; every year
  1–3 WR with 60%+ snaps under 12 PPG 22–25%). The old season-to-date line (52 / 50 / 48 / 50%) doesn't reproduce.
- **Prospects audit, Dec 9 (PD-01 to PD-06).** PD-01: sync_boards.py writes each ranked row's board position rank
  ("posrank") and the three models take the current class rank from it (wr_model.class_ranks, imported by rbte / qb);
  unranked (Pending) rows follow after. Six board players inside the draft were added by hand (names checked against
  the board; none is a nickname of a listed player): WR Chris Marshall, Eric Singleton, Evan Stewart; TE Andrew
  Rappleyea, Rocky Beers; QB Jaden Craig. sync_boards still lists, and doesn't add, board names our files lack (a human
  call: nicknames). They're also on the Prospects list (prospects.html D.pros, appended at the bottom of the owner's
  order with the default types WR Runt, TE Gifted, QB Pocket; QB type shows the file's own once graded). The page's
  WR class rank counts board WRs from the model file that the list doesn't carry. Offline model run on the Dec 5
  cache: the six get odds (all Longshot), 14 WRs move down one or two class ranks (odds 0.1–0.8 points lower), no tier
  changes, TE / QB rk shifts only. PD-03: the tier tables (Prospects, Profile Buckets) say the Hit rates count any season, and
  for QB only add "What the odds predict: Years 1–3" from the file's up / safe flags. Only the QB model's flags are Years
  1–3 (qb_model.py). The WR / RB / TE flags (build.py) are the Hit Rates sheet, else nflverse's best 8+ game season
  through the newest season: any season so far, the same event as the Hit rates columns (6 / 2 / 1 rows differ, sheet
  nuances). Patch 90 first labelled all four "Years 1–3"; patch 92 corrected it. P-04 stays
  deferred.
- **Stats audit, Dec 9 (ST-01 to ST-07).** ST-01: the 99.8% scoring match was re-measured by the audit with the page's own
  statsPoints against Sleeper's matchup points, 2026 Weeks 1–13, rostered QB / RB / WR / TE: 99.4–99.6% in the four
  leagues (to 0.05 points; most misses under 2 points). The rule now says "about 99.5%". ST-02: our QB projection is one
  number at 6 per passing TD and −4 per INT (build_proj.py qb6); in a −2 INT league the INT part of "ours − Sleeper"
  is on that scale (a fraction of a point). The real fix is a second target at −2 INT in build_proj.py (and a choice by
  the league's pass_int on the page); worth doing with the January plumbing cleanup. ST-03: sfPills() and the
  Projections K pill follow the synced league's starting slots (all pills before a sync); a saved D/ST or K choice in a
  league that doesn't start it falls back to QB / All. (Superseded Dec 17, swarm Pass 2, the owner's report that
  D/ST wasn't on Schedule Edge: every pill shows in every league; see "Swarm Pass 2" below.)
- **Round-3 audit, Dec 10 (R15-01 to R18-02; R15-01 shipped with patch 94, the rest patch 95).** R15-01: the tier-table
  footnote printed `${P.head}` as typed (patch 92 put it in a plain string). R15-02: sync_boards.py adds a big-board
  name inside MAX_RANK that our board file lacks (rank, posrank, "added": board date) and prints it; the Prospects page
  lists any graded current-class row the hand list lacks, at the bottom with the usual starting type (WR Runt, RB
  Committee, TE Gifted, QB Pocket). Check the printed names for nicknames (ALIAS). R15-03: a projected pick's Day 3
  no-forty weight fades in over picks 90–120 (model.d3_ramp) instead of switching on at 106; drafted players keep the
  hard cut (rbte_model.py and prospects.html pmOdds; no change to the fit or to settled classes). R15-04:
  combine_forty waits for 10+ RB / FB forties and 40% of RB / FB rows, re-downloads daily Feb–Apr, counts a forty
  listed at another position as having run, and prints every board RB it flags and every cross-position match.
  R16-01: Blend at ×0.00 labels its leftover "source mix". R16-02: section 5 corrected. R18-01: light-mode grey labels
  on the Draft Board and Prospects are slate-500 (slate-400 stays for dark). R18-02: prospects.html, draft-board.html
  and report.html opened on their own follow ?theme, else the hub's saved theme, else the system setting.
  **(Out since Dec 30: no league is built in.)** R12-02 (owner's call, Dec 10): a browser with no saved leagues gets ONE built-in league (the first) with no
  username, so nothing is "yours" and the owner's other leagues never appear; it adds its own with + League (username
  box empty). A browser holding the owner's copies (a built-in league with its built-in username) keeps getting every
  built-in league, as before. New device: open the site once with `?me=<the owner's Sleeper username>` (each built-in league keeps its own
  username); `?me=<name>` loads all four with that name for anyone else.
- **Round-2 live audit, Dec 9 (R10-04 to R14-06; patch 94).** Offer check "every source says you win by N%+" rounds
  down (R10-04). Draft Board lottery chips print the hub's own lottery average (pk.lotVal: KTC and FantasyCalc each
  averaged over the draw, then blended), not an average of blended slot values, so they equal the Value chart (R10-05,
  up to 1.5% apart before). Rounds 5+ re-anchored on 4.N (R10-06, see section 4). Trade Finder's empty state names only
  the filters that are narrowing it (R10-07). Pick ownership says which rounds it shows (R10-08). Lottery odds print
  "<1%" for a real chance that rounds to 0 (R10-09). A Sleeper users / rosters / traded-picks error is no longer a
  green "Live" pill over an empty league: amber "Sleeper unavailable" and the failed calls in the status row (R12-01).
  Pill words: "FC cache + Sleeper" without ktc.json, "KTC and FC stale" when both are (R12-03). Tab clicks add a
  history entry, so Back steps through tabs (R12-04; the player card's entry logic gains state 3 for a closed card's
  entry left behind a tab). Saved src / sliders / theme are checked and clamped on load (R12-05). Header controls 44 px
  on phones, New look (R12-06). Hashes are matched lower-case and an unknown one is put back to the open tab (R12-08).
  Tier-bar green segment has dark ink (R14-02, 6:1), Stats' muted cells use #5d6672 in light (R14-03), Scout's
  timeline reads Rebuilder / Contender in both looks (R14-04), the Draft Board page clips sideways overflow on phones
  (R14-05), the Trade Log's dark pressed button has dark ink (R14-06). Owner's calls, not changed: R12-02 (a first
  visit opens on the owner's leagues with the owner as "you") and R12-07 (search doesn't find K / DEF).
- **League audit, Dec 9 (L-01 to L-12).** Trade History: gradeTrade marks `faabOnly` (a side got only FAAB) as
  incomplete (Not graded, out of the manager totals); `faab` adds a note that FAAB isn't valued. **Not changed:**
  calibrateAdj / refreshAutoFit still count FAAB-only trades (their filter keeps `a.pos === 'FAAB'`), so the Auto value
  adjustment is unchanged; dropping them would move the fit, and the test harness has no real trades to measure it.
  Decide with a live measurement first (on the site: calibrateAdj over all graded trades vs the same without FAAB-only ones). "(previous manager)": loadTradeHistory
  reads both seasons' rosters; a roster id whose owner_id differs between last season and now is in TRADE_PREV_MGR, and
  that roster's side of last season's trades gets the label, key null (no team link) and no totals. Value rank (was
  Power rank) = total roster value, picks included. Playoff odds vs Matchups win chance (L-04): two models on purpose
  (season strength vs this week's projections); the card now says so. Which one the swing line should use is the
  owner's call.
- **One vocabulary, Scout and the Weekly Report (Dec 9, Scout audit S-02 / S-08; the owner didn't object to the proposal,
  so it went in as proposed).** Running cold = SELL-LEAN everywhere (report.html, write_column.py's takeaway tag,
  Scout). A riser's Scout tag = the column's note tag when the column gives him one (BUY / HOLD borrowed role / WATCH
  small role, WATCH → WAIT A GAME when his newest game fell off), else the column's own rule (from Dec 23: WAIT A GAME, WATCH under 8, or BUY). The
  Offer button and the strip's "targets" count only BUY. Rows that sit on two cards show "also <tag> · <horizon>".
- **Young players card and QBs (S-04).** The card reads the Weekly Report edition; QBs appear with the first edition
  built after patch 85 (the Week 14 edition's odds are frozen without them).

- **Trade log privacy (Dec 9, Trades audit T-02, owner's call: keep it private).** The crawler's league list (Sleeper
  league ids: each returns that league's name, managers and rosters from Sleeper's public API) moved out of
  data/trades/ into crawler state ($TRADE_STATE, default .trade-state/leagues.json), kept between runs in the Actions
  cache (actions/cache restore + save, a new key per run, the newest restored). The first run after the change reads the
  old data/trades/leagues.json, writes the state and deletes the published copy. Each trade's Sleeper transaction id is
  stored as a one-way code ("h" + 15 hex of sha-256 over "dtc-trade-log:" + id); old month files are converted on
  that run, duplicates dropped. Git history still holds the old leagues.json and ids: removing them would mean a
  history rewrite, which the web-upload push can't do. If the cache is ever lost the crawler re-finds leagues from
  SEEDS; the codes keep it from logging a trade twice.
- **Roster spots (Dec 9, Scout audit S-01).** T[key].nAct = Sleeper's own players list minus reserve and taxi. The
  Waivers line and the trade card's cut check use it; ids / res / tx only hold valued players (no K, DEF or unvalued).

- **Weekly Report edition rules (Dec 9, report audit W-01 / W-03 / W-12).** build_report.py: QBs who sat as rookies have
  `now` = null in rookie-y2.json; their live row uses the pre-draft odds as "was" and carries `sat: 1`. Once an edition
  has odds through its own recap week (`odds_through >= recap`), reruns keep its rookies / live / odds_through block:
  the Year 2 file's player rows pick up Thursday / Sunday games of the next week while its "through" still names the
  last finished week. The edition also stores `up_n` / `down_n` (every 8+ riser and faller, IR risers left out), which
  the column's subtitle quotes. The workflow's column step runs only when build_report.py writes `wrote=true` to
  GITHUB_OUTPUT. Team codes stay nflverse's (LA) in the edition, because write_column.py matches them against the
  stats files; report.html shows LAR.

- **Swarm Pass 2, second half (Dec 17; each claim checked first).** Weekly Report: risers carry `ktc_sf` and Year 2–3
  players `rky_hit`; the column's dynasty advice reads the price, so a riser at or above `graded.value.cheap` (4,100, N120)
  gets no "buy before the price catches up"; report.html adds Doubtful to HURT, the "mostly priced" pill, the "also Running
  hot / cold" chips, an All / RB / WR / TE Movers filter and "another X+ PPG (hit as rookie)". The Streamers D/ST pill and
  the empty-cache guard came in part 1. check_report.mjs is now in CI. index.html: Schedule Edge's next-4 cache is per
  position (the Waiver Scanner's All view rebuilt it nearly every call); Scout's open handcuffs read the whole RB room like
  the depth charts (S-11); usageRedraft weights xFP by xFP weeks; Matchups' last week is capped at 18; the trade
  calculator's "which source fits" grades each source at its own Auto adjustment; teamArchetype fills empty slots at
  waiver level like Win Now (LG-C3); the player card's This season panel shows this week's projection (when above 0) and
  the Schedule Edge chip, redrawn when projections load; How it works: the Streamers row's live grade, "back to 1999",
  and a redraw of the page when stats load. scorecard.py's write is atomic. **Checked and not changed:** Matchups' fill
  order (narrow slots first is right); the "kickoff flip" (win odds switch to the season model once the week's first game
  starts: blending live points with projections is an odds-model change, January); renderTradeTake's start count (it
  counts long-out players, but it moves a trade-card score that card_replay.mjs must match: January); the board's
  `nowDrop` ReferenceError (no such variable exists); `pts_ppr` for QBs (left as is on the owner's word). **Not done
  yet:** the board's other player-card items (pmnSignalList, pmnRangeBlock longOut, pmnPriorTable labels, the injury
  pill, teamKey, statsSpanOf aliases: all done Dec 22, the card audit), Matchups' bye-week lock (needs Sleeper's projection rows to confirm), the Scout
  "hit as rookie" label.
- **The Tuesday refresh waits for missing stats (Dec 22; the owner said yes to giving the live refresh the check the Rookies 2.0 Beta
  has).** The schedule can have a final score before the weekly stats have the game: nflverse rebuilds the stats overnight, 3 to 5 am Eastern,
  so a night that job fails leaves a gap. Built then, both teams' players look as if they sat it out, and the rookie tabs keep that until the
  next day's build.
  - `scripts/refresh/check_games.py` runs right after the download. Every finished regular-season game needs stats and snap counts for both teams,
    and the stats' points have to add up to the final score, so half a game doesn't pass (N175).
  - A Tuesday slot that finds a gap builds nothing, commits nothing and stays green with a yellow note; the next slot tries again. Wednesday's slot goes
    ahead without the game, ends red (GitHub emails), and doesn't record the rookie tabs as built, so running the workflow again once the game is in
    fixes everything with no box to tick. A manual run holds too unless a box is ticked. If the check itself breaks, the site is built as before and
    the run ends red.
  - `y2_model.py` and `y2_stage2.py` use the same rule on every run, Thursday, Saturday and Sunday included (Monday and Friday too since Dec 23): a game counts once its stats are in. Until
    then both teams are a game behind, not a game short.
  - It hasn't happened on the site: all eight Tuesday and Wednesday builds since Dec 1 had every game's stats and snap counts. On the
    real gap of Dec 21 (NE at KC, my download during the game) the live code has five players' odds off, Raridon 24% for 31%; the changed code gives
    last week's 28% until the game is in. On complete files it writes the same `rookie-y2.json` as the live code, and the same as the site's.
  - Not touched: the projections and the streamers average the games they have, so a late game is only missing from the averages until their next run.
  - Tests: `tests/site/check_tuesday_games.py` (34, walks the workflow's own `if:` lines), `tests/refresh/check_late_game.py` (both Year 2 stages with the
    newest game's stats taken out; the code before this fails it).
- **The Rookies 2.0 Beta updates itself (Dec 22; the owner said yes to adding it to the Tuesday refresh).** A second job in stats-refresh.yml,
  `beta`, starts once the live one is over, whichever way that ended. It writes the beta's own 14 files and nothing else; the live job is unchanged.
  - It runs `scripts/backtests/rookies_v2/refresh.py --weekly`: this season's files fresh, the schedule check, this season's class built and scored, two
    looks at what changed, then the page's data. Details and limits: `scripts/backtests/rookies_v2/README.md`, "The Tuesday update"; N174.
  - A game that isn't in yet: a yellow note on Tuesday, red on Wednesday. No new stats: it stops there and commits nothing.
  - **The version pushed that morning couldn't have been left to run by itself.** On made-up Weeks 16 to 18 it did the first one right, showed odds a game old
    after Week 17, and stopped with an error after Week 18: nobody had told it a rookie year ends. Now this season's class is scored like the past ones once the
    weeks its hit counts are over (17; QB 18). Last season replayed through the run ends exactly on the page's own 2025 class.
  - **A false alarm fixed with it.** check_rookies_beta.mjs and make_beta_json.py compared games with the live rookie file whenever both said the same week. From
    Thursday on the live file has games of a week that isn't over, so the daily site checks would have gone red on Sunday, Dec 27. They compare
    only the rookies the live file isn't ahead on.
  - One rookie's row changed in the Week 15 data: Justin Joly (TE, no stats, 0%) stood at his 14th team game and has had 15.
  - **A traded rookie stopped the Tuesday update (Dec 29, the Week 16 run).** Justin Joly (TE) changed teams and missed his bye, so the week files give him 16 team games after Week 16. Before the season is over the odds are
    worked out up to game 15 (QB 16), and `make_beta_json.py` asked for a 16th that doesn't exist. It now stops at the same game (`refresh.py`, `shown`). His odds hold until the season ends, like every tight end's. Tested on the real
    Week 16 files and on made-up Weeks 17 and 18: check_rookies_beta 417 of 417 each time (it made the same assumption twice, `upto`). check_rookies_refresh now runs the builder itself on a rookie with 16 team games, with the fix and
    without it. Known and left: a traded WR's or RB's number after game 15 would be worked out again in Week 16 with his 16th game in it, under the same label. Nobody this season is in that spot (tight ends hold).
  - **The career number knows about the season going on** (owner, the same afternoon: "correct it and then push"). It was too low for a rookie about to finish a hit
    season: on classes 2011–2020, at the mark after team games 14–15 with 6+ played, it said 84% and all 44 made it. Now it adds the chance this season ends as a hit to the
    chance a later one does, and says 97% there. Filed before its test (rookies_v2/PLAN.md, Amendment 3), worked out on 1999–2010, tested once on 2011–2020: a little closer at every
    position, 0.3238 to 0.3204 together. Coleman 50% to 92%, Tate 89% to 95%. Only this season's career numbers moved; the B2S odds, tiers and past classes don't use it.
  - **A moved mock board stopped it, found before a Tuesday did (Dec 25).** Gemini reported that `prospects_v3/live_on_b2s.py` stops at all four positions. True, and the weekly job goes through it (`current.py` -> `grade.draft_day` -> `live_on_b2s.frame`): replayed on last season's files, the job
    stopped at its first week. `frame()` wanted the class not drafted yet to match prospects_v3's input files pick for pick, and the first new board after those were built (Dec 23) didn't. Tuesday Dec 29 would have ended red with the tab still through Week 15; visitors saw nothing wrong.
    Now that class comes from the live file, with school and status by name. Drafted classes still have to match. On the day the files last agreed (b58a137) all three outputs are the same to the byte, 2027 included, and the scores on file come out the same today.
    `check_rookies_weekly.py` runs clean from Week 7 to Week 18. Gemini's own patch gave the same odds, but would have blanked the 2027 schools and status and dropped a 2027 tight end's weight once listed.
  - **The daily board job now says so itself:** `tests/predraft/test_beta_board.py` (wr-model.yml) moves the boards as they really move, and the run ends red if the beta tabs' code can't read them. Eight planted faults, all caught.
  - **Gemini confirmed that fix (Dec 25, 8:29 a.m.) and found two more further down,** in `position()`, which only a hand rebuild of the Prospects 2.0 tab runs. (1) Draft slot alone, a line in an opened row, went by the pick in the input files, so every 2027 prospect who had moved got the middle
    rookie's odds. True, and at all four positions, not only WR (Jadan Baugh 6% for 72%). The page was built before the boards moved, so it never showed. Now it goes by today's pick and rank. (2) A prospect with no projection yet stopped the build with a bare KeyError. Gemini would leave him blank, but
    prospects.html draws `r.pb.toFixed(1)`, so one blank would stop the whole table: the build still stops, and says who and what to run. The test now runs `position()` too; seven more planted faults, all caught (the last after a line was added for two receivers at one pick).
  - **Not done:** the Prospects 2.0 tab still shows the 2027 board of Dec 14; it's rebuilt by hand (`live_on_b2s.py`, then `make_beta_json.py`), and nothing schedules it. Players new to the boards since then have no school until prospects_v3's input files are built again.
  - **Where I'd look hardest for my own error:** once the 2027 class is drafted it counts as a drafted class, so the job stops again until prospects_v3's input files hold its picks. That's on purpose, and the new check says so the same day.
- **Swarm Pass 2 Batch A, Dec 17 (pipeline; each claim checked before the fix).** (1) stats-refresh.yml: Streamers and
  Grade streamers run only when the run builds projections (`steps.state.outputs.proj == 'true' || inputs.force_proj`).
  Both read proj_raw, which only the projection steps download; Dec 15's two extra runs ran them anyway and
  stream_grade.py failed (the emails). (2) build_streamers.py: with no games.csv, keep the kickoffs and game days already
  in data/streamers.json for the same season and week (checked on a copy: before, 32 kickoffs → 0 and 74 row days →
  null). (3) build_proj.py: `proj6` floored at 0 like `proj` (qb6's formula, Patch 114's INT rule, unchanged; no negative
  value in today's file). (4) build_proj.py / build_lines.py: a run in February–August on a schedule with no game played
  writes nothing (NUMBERS N119; the crons already skip those months, so this only stops a hand-started run;
  PROJ_OFFSEASON=1 overrides). (5) kdst_log.py: one K / D/ST snapshot per proj.json build. The stamp is proj.json's build
  time, so a second write under it carried later numbers under an earlier time; grading keeps the first copy of a stamp
  logged twice. Week 13 (2026) had one: K ours MAE 3.669 → 3.609 (Sleeper 3.655 → 3.652), D/ST ours 3.891 → 3.905
  (Sleeper 3.721 → 3.725); Week 14 unchanged; the next scheduled grade rewrites data/kdst-scorecard.json. (6) Atomic JSON
  writes (temp → re-read → replace) in build_proj.py (proj.json, projlog), build_lines.py and kdst_log.py
  (build_streamers.py already had them).
- **Combine join drops off-position workouts (found Dec 17, Pass #3; fix in the January rebuild).** build.py L71 keeps
  combine rows only at WR / RB / TE, so 11 drafted players who worked out as FB or CB/WR have no ht, wt or forty and
  `no_forty = 1` (7 Day 3 RBs, 3 TEs, 1 WR; 9 of them ran). The RB model's no-forty input (N54, Day 3 only) reads 6 of
  them wrong. Fix: join drafted players' combine rows by pfr id at any position. Details and names in
  scripts/backtests/p04_years13/PLAN.md ("Decisions"). No data change during the playoffs pause.
  **Code fixed Dec 18 on swarm/dec-updates** (build.py: drafted players' combine rows by pfr id at any position;
  tests/predraft/check_combine_join.py: all 11 get combine = 1 and a weight, 9 a forty; only their rows change; the old
  filter fails the check). data/predraft_dataset.csv and the models are not rebuilt: that's the January rebuild, which
  reports the RB model's change from the fixed input on its own first (p04 PLAN).
- **Swarm Pass 2, Dec 17 (branch swarm/dec-updates; SWARM_BOARD.md has the log).** Trade Log crawler
  (scripts/trades/crawl_trades.py): (1) next season's leagues. Sleeper's state carries league_create_season ("2027" on
  Dec 17) ahead of league_season. Dynasty leagues renew as soon as their own season ends, and the renewed league holds the
  offseason trades, so until Dec 17 the log missed every trade in a renewed league until Sleeper rolled the season over.
  Discovery now also looks up next-season leagues (their own cap: TRADE_MAX_LEAGUES each season) and reads them at week 1.
  The league each renewed from (previous_league_id) is archived, and not read again, once it has been back-filled. (2) The
  seeds are always in discovery's pool: after a lost cache in a new season they fail is_dynasty(), and before this the
  crawler found 0 leagues for good. (3) Each league stores "w", the week it was read through; in the regular season a
  league last read before last week is read from that week through this one, so a gap (an outage, a run past its time
  limit) doesn't skip a week. A failed week keeps the old marker. (4) The run line counts read / found / added / trades by
  season, and index.json gets next_season and next_leagues. No rate, cap or round count changed (RATE 5, MAX 3,000, 2
  weeks normally), so no NUMBERS rows. Budget: see trade-log.yml's header. Already right before the change (checked, no
  fix): 3+ team trades, pick-only and FAAB-only trades, de-duplication by the trade code. Trade Log page (trades.html): a
  card's ?pid= link matches that Sleeper id only. The live log has one shared name, a WR and an LB both named Justin
  Jefferson, and the WR's "See his trades" listed the LB's trades too. The Updated stamp parses with seconds as well.
  Stats: D/ST and K pills, the K projections view and the header search's K / D/ST results show in every league (ST-03
  had hidden them where the league starts none). defScoringNow() / kScoringNow() use the league's own keys only where it
  starts that position, and Sleeper's standard keys otherwise, with "(your league doesn't start a D/ST)" in the label.
  Before, a no-DEF league was scored on its own DEF keys under a "Standard DEF scoring" label, and a no-K league's
  kickers were labeled with the league's K scoring. Matchups and lineup totals still count only the league's own slots
  (checked word for word against the old page on a played week, both leagues, 1280 and 390). The Scout waiver scanner's
  K / D/ST section still shows only where the league starts them (a waiver pick you can't start is noise).
  Tests: check_trades.py (22; the old crawler fails 7 and finds no leagues), check_trades_page.mjs (7; old page fails 3),
  check_kdst.mjs (48; old page fails 18).
- **Tier edges use ">=" everywhere (checked Dec 17):** the Dec 9 note that the prospect scripts bin tiers with ">" is
  out of date. wr_model.py, rbte_model.py and qb_model.py all tier with `p >= t["min"]`, and their mark counts use
  `v >= t - 1e-9`, matching the site. What is still open is rounding: builders tier on unrounded odds and store them
  rounded to one decimal (Ask B option 1, round then tier, queued for January with R30).
- **Graded against plain draft order (Dec 9, How it works audit H-03 / H-04).** The Prospect Models card (How it works)
  and Profile Buckets' test line now compute AUC live from data/predraft-*.json: held-out odds (st 'oof') vs the draft
  input each model uses with no fit (WR `rk`, slot among WRs; RB / TE / QB `pk`). Which label goes with which odds:
  WR p14↔up (14+), p12↔safe (12+); RB ph↔up (15+), p2↔safe (12+); TE ph↔safe (12+), p2↔up (17+); QB ph↔up (20+),
  p2↔safe (16+). Dec 9 values: WR 0.845 vs 0.839, RB 0.796 vs 0.789, TE 0.848 vs 0.846, QB 0.868 vs 0.861 at the
  headline; RB 12+ is a tie (0.790 vs 0.791). The old static lines used a fitted pick-only logistic, which ranks worse
  than the order itself.
- **Hold read, held-out (Dec 9, H-06).** The trade card's 59% / 64% used AGE_2Y, fit on 2020–2024 history that overlaps
  the 2020–2025 test. The same backtest's control with the curve refit on the other seasons gives 58% / 61%
  (~/bt3/bt3_c.txt row 7, local; 54,000 simulated packages). The report card and the Hold tooltip now quote 58% / 61%.

- **League tab team detail** (Nov 25): a Value / Position toggle (`st.rosterSort`) sorts the opened team's players (QB, RB, WR, TE, then value, with position labels) and picks (by year, round, slot, with year labels).
    - The opened detail is pinned (`position: sticky`, width = the table's visible width, refit on resize) so on phones the value column is on screen even though the League table itself scrolls sideways.

- **FantasyCalc API terms** (https://fantasycalc.com/terms-of-usage, https://fantasycalc.com/api-docs, effective Oct 10, 2026; free under 1,000 monthly users with attribution):
    - A visible "FantasyCalc" link to https://fantasycalc.com near the data on every page using it, with at least one in the static HTML. Done: `index.html` header next to the Blend/KTC/FC toggle (Nov 25); `keeper.html` footer already had one.
    - Only `GET /values/current`. Responses must be cached and reused across users; each unique query may be refreshed at most once every 3 hours. Done Nov 25: `index.html` and `keeper.html` read `data/fc/` (see section 4); neither calls the API.
        - Pre-flight (Nov 25): the dynasty payload's `redraftValue` covers the same 194 players as `isDynasty=false` and matches it exactly in SF / 1 PPR, but ignores the TE premium (25 TEs, up to +29%) and drifts 1–3% in 1QB formats. So each file also takes the `isDynasty=false` call.
        - League size: every league maps to 12 teams. FC's 8/10/14-team values differ from 12 by a median ~0.6–1% (max ~3% among the top 150); 16 is identical to 12; TE premium changes only TEs.
        - `index.html` uses the `none` files (it applies KTC's TE lift itself). `keeper.html` uses the league's TE-premium file, falling back to `none`.
    - Use restriction 1b: FC data or derivatives may not be used to replicate or substitute for FC's trade calculator or other key features. **Owner decision (Nov 25): keep using FantasyCalc values for the time being.** Revisit if FantasyCalc objects or the terms change; the options were written permission, FC as a secondary signal only, or KTC-only trade grades.

- **Fixed Nov 25 — Blend outside KTC and FC.** There were two causes:
    1. `evalValues` gave the value adjustment to whichever side led on the raw curve. When that lead flipped, the stud side's premium dropped from about +3,000 to 0, so a near-even stud-for-package verdict could swing about 30 points. Now the side with the best player always gets the adjustment, sized continuously. KTC reference trades are unchanged.
    2. Blend mixed asset values with FC rescaled onto KTC's curve, which changes how players compare to each other. Now `evalIds(aIds, bIds, mode)` grades Blend from KTC's and FC's own results: `mixEvals` mixes each side's SHARE of the trade by the blend weight. That's a convex mix, so Blend always lies between them (0 of 3,941 random test trades fall outside) and each source gets exactly its weight. Normalizing by each source's top value instead had tilted the mix toward KTC's flatter curve.
    3. The adjustment is signed: it's credited to the stud side, or to the other side when that side is the more consolidated package, so |effA − effB| = X everywhere. On blowouts, the inverse search widens instead of capping at 2× the top value.
    - The verdict is steep near even (about 0.12 points per value point against a 3,000 + 2,900 package) but has no jumps. That steepness is KTC's own model, the same one that matches the reference trades.
    - Calibration now shows how many trades are uneven (only those move with the setting) and the best fit for KTC and FC separately.
    - Every trade grade now goes through `evalIds`: calculator, offer check, league trades, calibration, Trade ideas. Asset-level Blend values (`valueFor`) are still used for the chart, totals and "add X" suggestions.
- **Built Nov 25 — player comparison** (`bucket-explorer.html`, "Compare players" section; `wireCompare` / `renderCompare`). Value-free by default: no KTC, no FC, no CHEAP/PRICEY.
  - **Elite odds (Option 3, Nov 25):** `hp` = 12+ odds, `he` = elite odds (WR 14+ / RB 15+, tier green) per window, written by `add_odds` in `scripts/refresh/refresh_rookies.py` (also into `signals.json`). `he` is the 12+ model rescaled (a 1-input logistic of elite on the 12+ score), clamped to ≤ `hp`; the UI shows "<5%" when `hp` < 5. Walk-forward backtest (2019–23): a separate elite model ranked the same (Spearman 0.94–1.00) with no AUC gain; the rescaled version had the best Brier / log-loss in all four WR/RB windows. So no Safe/Upside re-rank: Compare shows elite odds as a second number. TEs (6 hits at 17+) and veterans stay 12+ only.
  - **Model B for WR/RB odds (Nov 26):** `add_odds` trains WR/RB on a 12+ PPG season in Years 1–3 (`b3 >= 12`; elite `b3 >= 14` WR / `>= 15` RB) using only classes with three completed seasons (`yr <= LAST_DONE - 2`), the same target and window as the ladder. Backtest 2019–23 vs the old "12+ ever, through LAST_DONE − 1" model: Brier/AUC a wash (CIs cross 0), WR odds-vs-ladder clashes 13 → 1 (G1–8) and 19 → 1 (G1–4), and the old model ran high (WR G1–8 predicted 29%, actual 24%). TEs stay on the old target (12+ in any season); the stricter window was worse for TEs. `data/player-context.json` now carries `he` too (`scripts/build_context.py`).
  - **Projected best season (Nov 25):** Compare players' "Projected best season, Years 1–3" row. WR/RB use `ladderBest`: logistic fits of P(b3 ≥ t) for t = 2…30 (step 0.5) on standardized usage + log pick (pk fallback 300), 2-game floor, settled classes through newest−3; monotone in t; median = where P crosses 50%; middle half = median + training-pool residual 25th/75th percentiles. Cached per position/window (~90 ms first fit). TEs keep the 15-NN median. Walk-forward backtest (2019–23): best MAE/RMSE for WR and RB (WR G1–8 3.12/3.99 → 2.89/3.62), fewer clashes with the 12+ odds (WR G1–8 18 → 11 of 39 high-odds rookies with a sub-12 median; RB G1–8 9 → 1), middle-half coverage 49–54%. The rookie tracker tabs' own "typ. best" column is still 15-NN.
    - **2–4 players + ranked summary** (Nov 25, `rankSummary` / `rankOdds`). Rule from a walk-forward backtest (to predict class Y, only classes ≤ Y−3; test classes 2018–2023; Brier / log-loss):
        - (These numbers are from this older Compare-players backtest, run before Model B changed the target; they aren't comparable with Model B's walk-forward baselines, WR 0.1212 / 0.0887 and RB 0.0951 / 0.0920.) WR: usage model 0.0701 (Games 1–8 view 0.0675); bucket alone 0.0931; draft round 0.1063; equal 3-way blend 0.0740; weights chosen year by year from earlier years 0.0765. RB: model 0.1278 (Games 1–8 0.1171); nested blend 0.1286. Draft round's best weight is 0% for WR and RB (the model already has draft slot). Buckets can't be tested fairly: bucket lists name most hits but count many busts only as a total, so named members skew to hits (47 of 82 WRs).
        - TE (64 players, 8 hits): model 0.150, draft round 0.128, 50/50 model + draft round 0.121.
        - Typical best season in the comparison uses the same view as the ranking (Games 1–8 when he has 2+ of those games), so it matches the rookie tab's Games 1–8 view (Bernard 12.9 on both).
        - So: WR/RB rookies ranked by the usage model alone (Games 1–8 when he has 2+ of those games, else Weeks 1–4); TE rookies by 50/50 model + draft-round 12+ rate, tagged "TE small sample"; a player whose 12+ season is already on the books shows "already hit". Each row shows a sample tag (e.g. "8g", "4g · thin" under 6 games, "rookie yr" for sophomores). Buckets and draft history stay as context rows.
        - Veterans ranked by next-season 12+ odds (`sellOdds`). Rookies and veterans are never ranked together; a mixed group gets two labeled lists. Players without odds are listed as not ranked, with the reason.
    - **Market line** (opt-in, off by default): loads `ktc.json` and `data/fc/fc-{sf|1qb}-ppr1-none.json` only when switched on; SF / 1QB switch; shows KTC / FC and a market rank (average of the two ranks in the group) and flags "cheap for his odds" / "priced above his odds" when market and odds ranks differ by 2+ (1+ for two players).
    - Name variants between the model files and the rookie tabs (Kevin vs KC Concepcion) are matched by class + last name + first initial when unique (`cmpAddAliases`).
    - Any positions. Search boxes (datalist of every model player, filled as the files load), Swap, and a Safe / Upside toggle that sets which odds line comes first.
    - Safe / Upside = the prospect model's two marks (`cmpMk`): WR 12 / 14, RB 12 / 15, TE 12 / 17, QB 16 / 20. (Dec 14: the bucket `nearTotal` / `hit` fallback for players with no model row is gone; every player has one.)
    - Removed Dec 14 with the legacy buckets: the bucket odds and comps (the owner's Nov 25 rule kept each type's own bucket), the small-sample note and tier-average line (`tierWide`), and the bucket's top hits and recent busts. The model's statistical comps and same-tier hits / misses stay.
    - Lazy-loads `signals.json`, `ppg.json`, `data/player-context.json` and `data/age-curves.json` the first time it's used (about 40 KB gzipped; was about 1.4 MB when it read the rookie pages).
        - Draft-slot history: same round group, settled classes, % hitting 12+ and % reaching the tab's elite tier (Hit Rates sheet tiers: WR/RB `green` = 14+/15+, TE `g17` = 17+).
        - Early usage (WR/RB Games 1–4, TE Games 1–8), model odds (`hp`), flags (BUY / MISSED TIME / JUMPED), BF%, Year 2 usage.
        - Typical best season: `typBestCmp` uses the same 15-nearest method as the rookie tabs, and matches them exactly (Love 17.7, Coleman 6.3).
        - Career: season counts at the model's marks (sc6; a Year 2 / 3 player's so far), this season's PPG (`ppg.json`), and next-season odds to repeat 12+ (`sellOdds`, the same table and SELL NOW / SELL WINDOW rule as the hub's `sellInfo`; RB/WR/TE at 12+ PPG; shows the age band and n).
    - Each Safe/Upside cell prints that player's PPG bar. The "+N" lead pill shows only on same-position pairs.
    - WR header shows within-class rank (WR1 = first WR drafted that year). Odds for older unsettled players are labeled "Rookie-yr odds"; each view needs 2+ games.
- **Fixed Nov 25 — Year 2 preset counts:** a Year 2 bullet's % covers settled classes only (through the newest class − 3; 2023 now), but the filter also lists newer sophomores. The preset bar now says how many settled players the % is based on and how many newer ones are in the list (TE "9+ both years": 7 + 4 = the 11 rows). It doesn't print its own hit rate: the bullets count 12+ seasons in Year 2 or later, which needs season-level data the pages don't carry. Year 1 bars are unchanged.
    - **Maintenance:** the Year 2 cutoff is pinned (`Y2_BULLET_CUTOFF = 2023` in all three rookie pages) to match the static Year 2 bullet text. When the Year 2 bullets are regenerated with newer classes, update that constant in the same push. Otherwise the bar's settled count won't match the bullets.
- **Fixed Nov 25 — dead-looking presets:** four "best filter combination" bullets had no `data-preset`, so tapping did nothing: WR "Usage 8–15 · Day 3 or undrafted"; TE "Games 1–8 · Usage 9+ · Round 4 or later", "MISSED TIME · Round 1–3" and "Round 4 or later · Games 1–8 usage under 6". All 39 presets now load, and their settled-class numbers match the text.
- **Done Nov 25 — ideas with one team** (`partnerIdeas`): owner asked for trade ideas with one chosen team, based on what each team needs.
    - **Focus player** (Nov 25, `#ideaFocusSel`, shown in one-team mode): "Any player" (default) is the unchanged generator. Picking one of your assets ("Move from") or one of theirs ("Target from") builds only packages containing it (same shapes and sweeteners, same offer-check window), skips the need-fit gates (they still rank), ignores Target Pos when the focus is what you get, lets the focus asset repeat across cards, and requires it to be the most valuable piece on its side (so a deep stash isn't shopped as filler). Empty state names the player. Resets to Any when he's on neither roster.
    - Uses both full rosters (assets worth 700+): 1-for-1, 2-for-1 / player + pick, and 1-for-2 / get player + pick.
    - Keeps a deal only if, on the selected source, you don't lose by more than Fair and don't win by more than max(12%, 2 × Fair).
    - It must help you (need score ≥ 0), cost them at most a little (≥ −4), and help overall. Picks-only swaps are dropped.
    - Need fit = filling positions below the league average without opening a hole on the other side, plus timeline (rebuild teams like early picks and youth; contenders don't want picks).
    - Shows up to 12, each with a reason for each side. Ideas passing the offer check under all three sources come first, marked ✓; the rest show which source disagrees.
    - Each asset appears at most twice.
    - The Goal box reshapes the ranking (`goalBonus`):
        - Hit & Repeater: favors receiving higher young-core scores (`youngCond` = `youngScore`, the new models; it was the bucket hit/repeat rates before Dec 4).
        - Rebuild: favors receiving picks (early more) and players ≤ 24.5; penalizes receiving players 28+.
        - Win-Now: favors receiving starters (value ≥ 3,500); penalizes receiving picks.
        - Closest: weights the value gap 4× instead of 1.2×.
    - Near-miss deals get one sweetener from the short side, picked to bring all three sources closest to the window.
    - First live result (before the Blend fix and loosening): 4 of 11 teams got only 1 idea. Sweeteners can now be added to 2-player packages too, up to 4 pieces.
- **About Dec 25:** backtest which source (KTC, FC, Blend) best predicted later value moves, using `ktc-history.json` and `fc-history.json`.
- **Unresolved method differences** (decide, don't silently pick):
  - An older 24-team chat used a stud premium of `Σ 10000·(v/10000)^1.5`, calibrated to both sites' calculators. The site now uses the KTC-matched adjustment above. Compare the two on 24-team trades.
  - That chat pulled FC with `numTeams=14&tep=te+` (FC's real TE-premium setting). Settled Dec 9 (Trades audit T-09): FC TEs now get FantasyCalc's own premium, a flat x1.149 (TE+) / x1.29 (TE++) applied to the `none` files, which equals FC's `-tep1` / `-tep2` files exactly (re-checked Dec 10: every TE worth 1,000+ in both formats, ratio 1.149 / 1.290, no spread; non-TEs 1.000). League size: every league maps to 12 teams (FC's 14 differs by about 1%).
- **Known limits:**
  - League-trade grading uses today's values, not values at trade time.
  - Today's TE lift is applied to past FC values for TEs.
