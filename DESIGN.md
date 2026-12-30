# Dynasty Trade Calc: design spec for the New layout

**Read this before any work on how the site looks.** The colours and sizes live in `tidy-look.css`, at the top, as the tokens named below; use a token, never a copy of its value. If this file and that sheet disagree, the sheet is right: say so and fix the file.

Corrected by Claude, Dec 26 2026, after measuring the live site (main at 739fc86). Lines marked **[changed]** differ from the first draft; the reason is in section 8.

**Everybody's look since Dec 30 2026** (owner: "make New layout the default for everyone", "phase out the old"); before that it was opt-in. The switch stays until after Week 18; then the old look is taken out. Only `dtc_tidy` = 'off', which its switch writes since that day, turns it off (an earlier off doesn't count); `?layout=0` in the address does so for one visit. Phones get `html.nl.tidy` and `tidy.css`, computers (768px and up) `html.nl.tidy-pc` and `tidy-pc.css`. The two never meet. **Off means no class, no extra bar, no style sheet, and the same page mark for mark.** No model or calculator number changes.

## 1. Spacing
- **(Stage 3A)** Two sizes, the reader's choice, beside New layout in settings (`dtc_density`; Compact sets `data-density="compact"` on `<html>`, Comfortable sets nothing). Changing it eases over 260ms.

| | Card | Between cards | Row, up and down | Row, sides | Between rows |
|---|---|---|---|---|---|
| Comfortable (default) | 20px (phone 16) | 16px | 12px | 14px | 8px |
| Compact | 12px | 10px | 6px | 10px | 4px |

  On a phone a trade's row takes 4px less up and down than the table says, so both sides and the short verdict stay close to one screen. These replace the fixed steps below on every page but the framed ones (stage 4).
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

## 3. Surfaces: "Obsidian Glass" (stages 3A, 3B, 5 and 5B, `tidy-look.css`, both widths)
Three levels and no more: the page, a card on it, a tile set into the card. A card has one hairline and a light along its top edge, brightest in the middle (`--ob-lit`). **(5B)** A tile has the same hairline and no light.

**(5B) What a thing is decides how it looks, on every page, the player card and the windows:**

| It is | It gets | Examples |
|---|---|---|
| a button or a menu | glass: `--ob-ctl`, the "in use" line, a 1px light on top | + Ask for, Even it out, the swap and + buttons, Show all, Filters, Glass; a window's × is round |
| the button that does the main thing | blue: `--ob-act`, a soft blue glow under it, white words | See why, Load in calculator, Sync, Add league |
| one of several to pick from | a strip: `--ob-track`, the picked one lit with `--ob-pill`, never blue | tabs, 7D / 30D / All, the seasons, Starters / All players |
| a button that is switched on | glass with a blue line and blue words (`--ob-on`, `--ob-on-line`, `--ob-on-ink`) | Glass, New layout, Trending, Hide others on the cheat sheet, a computer's settings button and Even it out while they're open |
| a box to type in | the tile's ground, the "in use" line, a little shade at its top (`--ob-field-shadow`) | every search box |
| a badge | a pill in the colour the page gave it, with a hairline of the same colour at 34% | Coin flip, Blue Chip, Rebuild, YOU |
| a row or a tile you tap | the tile, with its hairline | a player in a list, a league in the leagues window |
| words you tap | nothing round them | Show more at the foot of a list, a name |

Not badges, and left as they are: heat colours, one-letter grades, the points a game beside a Year 2-3 tier's letter, rank squares, 0 to 9 scores.

| | Dark | Light |
|---|---|---|
| Page `--ob-canvas` | `#050507`, on a computer with a faint blue wash at the top | `#f4f6fa` |
| Card `--ob-card` | solid `#101319`; with Glass on, a gradient `rgba(24,27,34,.92)` to `rgba(14,16,21,.96)` | `#ffffff` |
| Tile `--ob-inset` (under the pointer) | white at 3.5% (6.5%) | `#f1f4f9` (`#e8edf5`) |
| Line `--ob-border` (in use) | white at 8% (18%) | `rgba(15,23,42,.08)` (`rgba(37,99,235,.28)`) |
| Top edge `--ob-highlight` | `inset 0 1px 0`, white at 7% | white at 90% |
| Shadow | `0 16px 40px -12px rgba(0,0,0,.65)` | `0 10px 28px -10px rgba(15,23,42,.10)` |
| Words, quiet words | `#f3f5f8`, `#8b95a5` | `#0f172a`, `#5b6472` |
| A strip's track `--ob-track`, its line `--ob-track-border`, its shade `--ob-track-shadow` | `#0c0e12` to `#15181e`; white at 11%; 7px of black at 45% from the top | `#dee4ed` to `#e6ebf3`; slate at 11%; 4px of slate at 7% |
| Its lit block `--ob-pill`, `--ob-pill-shadow` | white at 22% to 12%, a 1px light on top at 30%, a soft drop | white, a hairline, a soft drop |
| A button or a menu `--ob-ctl` (pressed `--ob-ctl-on`), `--ob-ctl-shadow` | a faint white gradient, the "in use" line, a 1px light on top | white to `#eef2f8`, the same |
| The blue button `--ob-act` (`--ob-act-on`), `--ob-act-shadow` | `#2f6bef` to `#2563eb`, a 1px light on top, **(5B)** a glow under it in the same blue at 70%: white reads at 4.5:1 on its lightest part | the same |
| **(5B)** A box to type in `--ob-field-shadow` | 5px of black at 30%, inside the top | 3px of slate at 8% |
| **(5B)** Switched on `--ob-on`, `--ob-on-line`, `--ob-on-ink` | blue at 12%, blue at 75%, `#93c5fd` | the same two (the 12% is behind the white, so the line and the words say it), `#1d4ed8` |
| **(5B)** Quiet words on a glass button or the player card's tiles `--ob-quiet` | `#a3adba`: the card's own grey read at 4.1 to 1 there | `#5b6472` |
| **(5B)** A position mark's glow `--mark` | .55 | 0: none |
| The light on a card's top edge `--ob-catch` | white at 42% in the middle, gone at the ends | slate at 13% |
| An idea's ground `--ob-idea` | the tile's; solid (`--ob-inset-solid`) under "reduce transparency" and "more contrast" | the same |

- Corners: card 16px (phone 18), player card 18px, tile 11 to 14px, position mark 9px.
- Position marks: a square 28px (32 on the player card), a 1px line at 42% of its own colour, a light on top and, in dark, a soft glow round it, in QB rose, RB emerald, WR sky, TE amber, pick violet. In light the letters are the dark step of each hue, or they can't be read.
- What gets which (3B): a white box with a line on the page is a card, whatever tag it is; the same box inside a card is a tile; a table's box, a typing box and a menu are tiles. Windows, sheets and the header's menus are cards. A card whose colour means something (Scout's sell and buy, the injury box) keeps it as a light from the top, at 10 to 12%.
- Rows of buttons: one smoked track, deeper than the card it sits on, with one lit block that slides (`#tradeBar`, League's tabs, Stats' columns, Scout, How it works, Year 2-3, the player card's tabs, the filters' sheets, Comfortable / Compact, the six framed pages). One pair of tokens draws them all (Dec 28, owner's picture). The filter bars are the same strip (owner, Dec 27); one too long for a phone slides under a finger. The lit block is never blue: solid blue is left for buttons that do something (See why, Load in calculator, Sync). Not this strip: the phone's bottom bar and Early / Mid / Late.
- **A row of buttons that do something** (Trade Calc's Ideas, Ask AI, Copy, Clear) is the same track with nothing lit at rest. A button takes the lit look only while it's held, under a pointer, or reached with the keyboard. A finger's tap leaves nothing lit.
- Early / Mid / Late: a strip 32px tall on a phone, the lit one violet at 18%. The tap still reaches 44px.
- Motion: one curve, `cubic-bezier(.22, 1, .36, 1)`, 240 to 320ms. The lit tab is one block that slides (row of tabs, player card, phone bottom bar); `tidy.js` measures where. `prefers-reduced-motion` turns all of it off.
- Glass stays its own switch, with its own slider (`--g-a`, `--g-blur`). The look is right with Glass off (solid) and on. "Reduce transparency" and "more contrast" give solid cards and no blur.
- Blur only on the top bar, the bottom bar, the bars that stick under the top one, sheets, and the page behind the player card. Never on a strip of buttons, a row, a tile or a card, and not on the player card's own panel: it holds tables with pinned columns.
- Every word at least 4.5:1 (3:1 for big ones), measured on both pages, every tab of the card, light and dark, Glass on and off. Never color alone for a warning.

## 4. Pages
**Computer, 768px and up**
- The tokens, sizes, numbers and row rhythm above, on Trade Calc, League (Rankings, Season, Draft & Picks, History), Trade Chart and the player card.
- Keep the one-row header from Dec 25 as it is. No bottom bar.
- **[changed]** The switch: "New layout" beside Glass in the header's settings row (`#btnTidy`).
- Trade Calc: a grid. "How to use this tab" and the buttons share the first row, then the two sides; from 1200px the call is on the left and the market check on the right. The side you're working in lifts. Main numbers 24 to 26px (20 to 24 in Compact).
- Player card: a floating panel with 18px corners, 560px wide; the four numbers on top and the ? button, as on a phone.
- Trade Chart: a player on one line, a second only for a strategy tag or a note.
- **[changed]** `check_tidy.mjs` has a test that a computer with the switch saved still gets the usual page. Replaced by part P (stage 2).

**Phone, under 768px (mostly live)**
- Five buttons at the bottom: My Team, Trade, Players, Models, More.
- The tabs under them (owner, Dec 26): Trade has Calculator, Trade Chart, Real trades; Players has Stats, Projections, Scout. Projections is still a view of Stats underneath, so its address is `#stats`.
- **[changed]** Top bar as live: the title and three buttons, then the league and the two source links, then the tabs. Not one line.
- **(Dec 30)** A first visit, or a league with nobody marked as you: + League stands under the league's name, a blue button across the bar, until a team is yours. A computer keeps + League in its header's row then.
- Tap targets 44 by 44px. **[changed]** Exempt: links inside a sentence, the Weather page's names in running text, and the two source links in the top bar (38px tall; taller would cover the round buttons). Rank cells and chips aren't taps; the row is.
- League rows 72px at most, Trade Chart rows 66px at most (54 in Compact), rank cells `minmax(45px, auto)`.
- Trade Calc, both widths (owner's pictures, Dec 28). **Each side is its own card:** a quiet label ("You send", "You get from") over the team, no A or B beside it; the total, and under it only what the adjustment adds ("+2,445 adj"), nothing when there's none; a phone's + level with the total. A player's row is his mark, name, age, value and ×; his position is on the mark alone, an injury stays beside his name, and on a phone the other marks wait for See why. **The swap button sits on the seam** (beside each other from 1024px, one over the other below it) and stands in for the page's own.
- **The call, short:** a pill in the colour of the card's light (rose Pass / Lean no, emerald Take it / Lean yes, blue Coin flip), one line, who it's for and how many of KTC and FantasyCalc agree, four numbers, the two sources in one bar, the pick to ask for when the page has one, then See why and Even it out. Above a phone's bottom bar for a one-for-one trade at 390 by 844. It is copied from the page's own card (`call()` in tidy.js): nothing is worked out again, a sentence it doesn't know is shown whole, and a card it can't read is left as the page draws it. With no side known to be yours the pill is a blue "Better side" or "Both sides", never the other team's Take it or Pass.
- Plus is emerald and minus rose on every number, however small (owner). The page's own card greys the ones too small to count; See why still does.
- Cautions about the numbers stay in view (a price from one source, last season's odds, a player on the wrong side, no teams picked). The page's sentences ("you lose", "likely rejected", "split market") are under See why on a phone; on a computer the call's open with "How this rules-based read works" and the sources' with "How this adds up". There the amber ones (they may turn it down, a split market) stay in view as well.
- No picture letters on a phone: the page's own labels come back when the layout is off. How the idea finder works is behind its "?".
- **The Player Trade Idea Finder, both widths (owner's picture, Dec 28).** Its card has a quiet white light on the top edge, like the call's but with no colour. Menus, Filters, Show more, the close-ideas button and the two ways back share one finish; the menus stay the phone's own. The close-ideas button's three states differ by more than colour: off is plain, "few" has a dot, on has the page's check mark. An idea is a tile with a line. You and Them are the call's pill, small: emerald Take it / Lean yes, blue Coin flip, rose Lean no / Pass, by what the chip says and not by the trade above. Mixed market is amber. A badge (Year 2-3 odds, buckets) keeps the colour the page gave it; a thin one is fainter by its line and fill, its letters still read. Hold, Hit, Even, Edge and Pay are numbers in their colour, nothing round them.
- Player card: the numbers on top of Overview are copied from the page, never worked out again. Fine print goes behind ? only if it's on the `NOTES` list, so a new warning can't be hidden by accident.

## 5. Framed pages (stage 4)
- Draft Board, Prospects, Profile Buckets, Real trades, Rookies 2.0 and the Weekly Report (owner, Dec 27). One small script (`tidy-frames.js`) and one sheet (`tidy-frames.css`) for all six, after `tidy-look.css`, so a colour or a size is still set in one place.
- **[changed]** Each framed page switches with the hub while open, and works opened by itself. In the hub it copies the hub's own classes, so one switch, one Comfortable / Compact and one phone's width decide for both. It has no ground of its own there: its cards sit on the hub's page, edge to edge with the hub's.
- The same strips, cards, tiles, marks and contrast as section 3. What keeps its colour: the players' tiles on the Draft Board, the odds bars (their green and red a step darker so white reads), heat tables, tiers.
- Picking a team on the Draft Board rings and tints his picks; the others no longer fade to where they can't be read.

## 6. Rules
- **[changed]** Layout only. Wrappers and copied numbers are allowed, as `tidy.js` does now; no change to what a number is or how it's worked out.
- The KeepTradeCut and FantasyCalc links stay near the data.
- The sync label is hidden only when it says Live or Ready and isn't amber or rose.
- `check_tidy.mjs` passes at 1280, 390 and 360px, switched on in place and loaded with it on, and in Safari's engine. **[changed]** Add 768 and 1024, Glass on and off, and light and dark.
- **[changed]** One builder at a time in `tidy.css` and `tidy.js`. Each stage is its own branch off `main`, confirmed by Gemini, live only on the owner's push.

## 7. Stages
1. **Phone fixes:** typing boxes to 16px, small tap targets, numbers in one font. Built Dec 26 (branch `tidy-phone`); Gemini confirmed it the same day.
2. **Computer:** the switch, the tokens, Trade Calc and Trade Chart. Built Dec 26 (branch `tidy-computer`); Gemini confirmed it the same day.
3. **Obsidian Glass**, phones and computers. **3A:** the tokens above, Comfortable / Compact, Trade Calc and the player card. Built Dec 26 (branch `tidy-obsidian-3a`), live Dec 27. **3B:** every other page of the main site (League, My Players, Trade Chart, Stats, Projections, Scout, Year 2-3 odds, Weather, How it works), the windows and sheets, and the phone's Trade Calc as approved Dec 27. Built and live Dec 27.
4. **The framed pages,** all six, with the same two switches. Built Dec 27 (branch `tidy-stage-4`).
5. **The glass finish:** every strip, Trade Calc's four buttons and the idea finder, from the owner's picture. Styles only: no script changed. Built Dec 28 (branch `tidy-glass-finish`), Gemini confirmed it, live Dec 29.
   **5B: the same finish on everything else** (owner, Dec 29, three pictures: "We'd need to finish applying it to all the other pages, player cards, etc."): every button, menu, typing box, badge and tile on the main site, the player card, the windows and the six framed pages. Styles only. Built Dec 29 (branch `tidy-glass-rest`). `check_tidy.mjs` part `rest` opens every page, tab, fold and window and fails on a button or badge that is none of the kinds in section 3's table; what is left out on purpose is a named list there (`LEFT`), with its reason. It can't judge words with nothing round them, and it doesn't see a page it doesn't open: a new page or window has to be added to its walk. For what nobody thought to open there is part `press` (by itself, not on GitHub: 28 minutes for the lot one after another, 8 with four browsers): it presses one of every kind of button, menu, row that opens, sort header and tick box on every page, in a made-up week with games to come and one with games being played, and holds what comes up to the same table. Run it after any change to these sheets or a new kind of button.

## 8. Why the changed lines changed
- **Typing boxes:** iPhones zoom the page when a box under 16px is tapped. Today the League sort, the Trade Chart search and filters and the idea finder are 12px. The draft's 13px would keep that.
- **Names and title:** the draft would shrink player names from 15 to 13px and the phone title from 26 to 18px, on the layout the owner already approved.
- **One slim bar:** at 390px, three 44px buttons and the page edges leave about 210px for the title, the league's name and two links. They don't fit.
- **Glass:** the draft builds glass into the layout. That would override the Glass switch and its slider, and blurring every card is slow on phones. Stage 3A keeps both apart.
- **Stage 3A, off its brief:** the player card's own panel isn't blurred, the page behind it is (pinned columns); two dark hues and all five light ones moved a step so the letters reach 4.5:1; the four reads on Trade Calc are 18px, not 24, so "+1040%" fits its tile.
- **The glass finish, off the owner's picture (Dec 28).** *Ideas isn't lit:* the picture lights it, but it's a button that jumps down the page, and a lit block means "you are here". *No new blur:* blurring rows and tiles is slow on phones, and there is nothing behind them to blur; every strip loses the blur Glass gave it, since its track is solid now and would hide it. *Badges keep their colour:* the page's five hues say which kind of odds or bucket it is. *See why gets Load in calculator's finish,* so the page has one blue.
- **The glass finish, off its brief:** the header's Blend / KTC / FC strip was still solid blue and wasn't on the list; it has the same track and lit block now. The coin flip's blue is a colour of its own (`--even`), since the call's letters turn green or rose with the trade above. "Few" got its dot because amber alone would have been colour alone. Trade Calc's four buttons stand in a track 8 to 10px taller than the row they were (39.6 to 48.2px at 1280, 44 to 54 at 390), so what's under them on the page moves down by that. The phone's bottom bar keeps its old lit block, colour for colour. Safari on a Mac draws a menu itself (about 21px tall, its own corners, no light), as it did before; it takes only the ground, the line and the words from here.
- **5B, choices the owner's pictures didn't settle (Dec 29).** *Badges are pills everywhere,* not in the finder alone. *"YOU" isn't solid blue any more:* it does nothing, so it's a blue pill. *A button that is switched on isn't solid blue either,* for the same reason; it has the close-ideas button's blue line. *Kept in their own colour:* Find offers (amber), Clear Saved KTC (rose), Apply & Save KTC (green), + Calc in the tier window (green), the Draft Board's violet for the team whose picks are ringed. *"Show all" is a button now:* on League's History, My Players and Scout's Waivers it was a dashed blue line. *Left out:* the Draft Board's dashed swap buttons, the Tier Grid's dashed piles of picks and a phone's dashed Add player row (dashed says "a place to fill" or "more in here"), Real trades' menus, which keep the arrow they draw and take the line only, and the pick you can change in Prospects, a dotted underline in a table.
- **5B moves three things,** all rows that became strips: the player card's 7D / 30D / All (6px taller) and its seasons (8px), and Trade Calc's Starters / All players under See why. What's under them moves down by that. And a window's × is 1.5px wider on a computer, so it is round; on a phone the trend chart's is 44px. (Dec 29, after Gemini's check) On a phone, + Side A and + Side B in an opened Trade Chart row are glass, in their own words' colours: one had nothing round it, the other a flat orange ground. A pick's Early / Mid / Late keeps the violet light it was approved with.
- **Spacing:** measured on the live pages, 42 to 88% of the spacing values are off the 4 / 8 scale, nearly all from inner margins and chips. Forcing them all is a rewrite of the page, and it works against the 64 and 72px row limits.
- **Phone fixes, measured at 360px over 32 pages, pop-ups and tabs** (made-up league, saved prices of Dec 24, every fold open; before = main at 739fc86, after = stage 1). This replaces the first version's counts, which were partly wrong: they were taken with the Trade Calc and Trade Chart filters on the page, and on a real phone they sit in a pop-up.

| | Before | After |
|---|---|---|
| Boxes under 16px | 36 of 42 | 0 |
| Taps under 44 by 44px, the exempt links left out | 293 of 1,414 | 0 |
| Numbers in the typewriter font or with digits of uneven width | 3,795 of 4,033 | 0 |

  Most of the small taps: Trade Chart 157 (150 names 42px tall, 7 "why" buttons 42px wide), Projections 60 range buttons 28px wide, Trade Calc's Filters pop-up 11, the League window 12 of 12, search 11 of 11.

Not measured: the framed pages' own insides (stage 4). Tailwind here is the saved test copy, so a size can differ a little from the live site.
