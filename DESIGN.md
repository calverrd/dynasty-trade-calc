# Dynasty Trade Calc: design spec for the New layout

Corrected by Claude, Dec 26 2026, after measuring the live site (main at 739fc86). Lines marked **[changed]** differ from the first draft; the reason is in section 8.

The New layout is opt-in (`dtc_tidy`): phones get `html.nl.tidy` and `tidy.css`, computers (768px and up) `html.nl.tidy-pc` and `tidy-pc.css`. The two never meet. Off by default. **Off means no class, no extra bar, no style sheet, and the same page mark for mark.** No model or calculator number changes.

## 1. Spacing
- `--sp-1` 4px, `--sp-2` 8px, `--sp-3` 12px, `--sp-4` 16px, `--sp-6` 24px.
- **[changed]** Applies to the page's frame: page edges, cards, gaps between cards, rows, section heads. Inside a chip, 2px is allowed. Don't rewrite every inner margin.

## 2. Type and numbers
- **[changed]** Font: the site's own (Inter, with the system fonts behind it).
- Numbers: `font-variant-numeric: tabular-nums` on `body`, so every page inherits it. The monospace numbers become the page font by `inherit`, not by name: with Glass on the page is in the device's own font.
- Sizes:

| Use | Size / line / weight |
|---|---|
| Page title, computer | 20px / 1.2 / 700 |
| **[changed]** Page title, phone | 26px / 32px / 700 (as live) |
| Section heading | 15px / 1.25 / 700 |
| **[changed]** Player name and value in a phone row | 15px / 20px / 600 (as live) |
| Body, row label | 13px / 1.35 / 600 |
| Secondary text | 11px / 1.35 / 500 |
| Chips, rank badges | 10px / 1.2 / 700 |
| **[changed]** Boxes you type in or pick from, phone | 16px, always |

## 3. Surfaces
- Card 12px corners, inner tile 8px, buttons 8px, status and position chips round.
- **[changed]** Glass stays its own switch. The New layout must look right with Glass off (solid surfaces) and on. With it on, use Glass's own values (`--g-a`, `--g-blur`), so the clear-to-tinted slider keeps working. No fixed 16px blur.
- **[changed]** Blur only on the top bar, the bottom bar, sheets and the player card. Never on rows or on each card.
- **[changed]** Keep Glass's solid fallback for "reduce transparency" and "more contrast".
- Text contrast at least 4.5:1 (3:1 for large text and controls), **[changed]** measured with the Glass slider at both ends, light and dark. Never color alone for a warning.

## 4. Pages
**Computer, 768px and up**
- The tokens, sizes, numbers and row rhythm above, on Trade Calc, League (Rankings, Season, Draft & Picks, History), Trade Chart and the player card.
- Keep the one-row header from Dec 25 as it is. No bottom bar.
- **[changed]** The switch: "New layout" beside Glass in the header's settings row (`#btnTidy`).
- Trade Calc, from 1200px: the two sides, then the call on the left and the market check on the right. Trade Chart: a player on one line, a second only for a strategy tag or a note.
- **[changed]** `check_tidy.mjs` has a test that a computer with the switch saved still gets the usual page. Replaced by part P (stage 2).

**Phone, under 768px (mostly live)**
- Five buttons at the bottom: My Team, Trade, Players, Models, More.
- The tabs under them (owner, Dec 26): Trade has Calculator, Trade Chart, Real trades; Players has Stats, Projections, Scout. Projections is still a view of Stats underneath, so its address is `#stats`.
- **[changed]** Top bar as live: the title and three buttons, then the league and the two source links, then the tabs. Not one line.
- Tap targets 44 by 44px. **[changed]** Exempt: links inside a sentence, the Weather page's names in running text, and the two source links in the top bar (38px tall; taller would cover the round buttons). Rank cells and chips aren't taps; the row is.
- League rows 72px at most, Trade Chart rows 64px at most, rank cells `minmax(45px, auto)`.
- Trade Calc: both sides and the short verdict on one screen; "See why" and "Even it out" one tap away; every warning in view.
- Player card: the numbers on top of Overview are copied from the page, never worked out again. Fine print goes behind ? only if it's on the `NOTES` list, so a new warning can't be hidden by accident.

## 5. Framed pages
- `draft-board.html` first, read the way Glass is read. Then Prospects and Profile Buckets. Real trades and Rookies 2.0 last.
- **[changed]** Each framed page switches with the hub while open, and works opened by itself.

## 6. Rules
- **[changed]** Layout only. Wrappers and copied numbers are allowed, as `tidy.js` does now; no change to what a number is or how it's worked out.
- The KeepTradeCut and FantasyCalc links stay near the data.
- The sync label is hidden only when it says Live or Ready and isn't amber or rose.
- `check_tidy.mjs` passes at 1280, 390 and 360px, switched on in place and loaded with it on, and in Safari's engine. **[changed]** Add 768 and 1024, Glass on and off, and light and dark.
- **[changed]** One builder at a time in `tidy.css` and `tidy.js`. Each stage is its own branch off `main`, confirmed by Gemini, live only on the owner's push.

## 7. Stages
1. **Phone fixes:** typing boxes to 16px, small tap targets, numbers in one font. Built Dec 26 (branch `tidy-phone`); Gemini confirmed it the same day.
2. **Computer:** the switch, the tokens, Trade Calc and Trade Chart. Built Dec 26 (branch `tidy-computer`); Gemini confirmed it the same day.
3. **Computer:** League's four tabs and the player card.
4. **Draft Board,** then the other framed pages.

## 8. Why the changed lines changed
- **Typing boxes:** iPhones zoom the page when a box under 16px is tapped. Today the League sort, the Trade Chart search and filters and the idea finder are 12px. The draft's 13px would keep that.
- **Names and title:** the draft would shrink player names from 15 to 13px and the phone title from 26 to 18px, on the layout the owner already approved.
- **One slim bar:** at 390px, three 44px buttons and the page edges leave about 210px for the title, the league's name and two links. They don't fit.
- **Glass:** the draft builds glass into the layout. That would override the Glass switch and its slider, and blurring every card is slow on phones.
- **Spacing:** measured on the live pages, 42 to 88% of the spacing values are off the 4 / 8 scale, nearly all from inner margins and chips. Forcing them all is a rewrite of the page, and it works against the 64 and 72px row limits.
- **Phone fixes, measured at 360px over 32 pages, pop-ups and tabs** (made-up league, saved prices of Dec 24, every fold open; before = main at 739fc86, after = stage 1). This replaces the first version's counts, which were partly wrong: they were taken with the Trade Calc and Trade Chart filters on the page, and on a real phone they sit in a pop-up.

| | Before | After |
|---|---|---|
| Boxes under 16px | 36 of 42 | 0 |
| Taps under 44 by 44px, the exempt links left out | 293 of 1,414 | 0 |
| Numbers in the typewriter font or with digits of uneven width | 3,795 of 4,033 | 0 |

  Most of the small taps: Trade Chart 157 (150 names 42px tall, 7 "why" buttons 42px wide), Projections 60 range buttons 28px wide, Trade Calc's Filters pop-up 11, the League window 12 of 12, search 11 of 11.

Not measured: contrast with the Glass slider at its ends, and the framed pages' own insides (stage 4). Tailwind here is the saved test copy, so a size can differ a little from the live site.
