# J64. One draft list a league: half the market's price, half our value

Owner, Dec 24 2026: "The goal is to beat the market", with one list someone who knows nothing about the rookies could draft straight off; "It could be a toggle that just automatically sorts the prospects."
**Status: built on branch `draft-list`, not live.** No ranking changes before Week 18 is over. It ships, or doesn't, by the 2024 rule below.

## The list (frozen Dec 24 2026)
`value = sqrt(what his market place returns x what our odds say he's worth)`. Sort by it; take the top name left. Both halves are in the league's own points over a replacement, Years 1-5.
- **Our half:** his Prospects 2.0 odds (star / hit / starter / bust, on best two of Years 1-3; QB best one) times what each outcome has been worth in that lineup and scoring.
- **The market's half:** what each rookie pick has returned, all positions together (a falling curve on log pick and pick), read at his place in the rookie market.
- **Replacement:** each season, fill every lineup with the best by PPG (6+ games; fixed spots, then FLEX, then SUPERFLEX); the mean of the next teams / 2 men at the position.

## How it was found, looks and all (Dec 24, sandbox; classes 2011-2023 only)
Everything below had been seen before this folder was written, so `--history` is a rebuild in clean code, not a fresh test.
1. Our value alone, best man of everyone left, graded slot by slot: lost Round 1 with real prices. **A bad test, withdrawn:** three men counted 6 to 8 times each. On whole drafts our value alone is about even with the market in superflex and ahead in 1QB, with a range that crosses 0 (history.txt, weight 0.00).
2. A fixed nudge by position (TE and QB places x 0.5 to 3): failed its bar in all four leagues.
3. Does our value say anything the price doesn't? Yes in superflex: price + ours beat price alone in 5 of 5 classes with real prices (2019-2023); 1QB 4 of 5, range touching 0.
4. Weights 0, .25, .5, .75, 1 on ours, each also with a "wait if he'll last" rule: .5 best or tied; waiting added nothing worth its trouble. Weight picked on the other classes, one for all leagues: .5 in 13 of 13.
5. Draft slot in place of the odds: no gain in superflex, about half of it in 1QB. **So the superflex gain is the site's odds, and those were designed on these same classes** (each class is scored by a fit that never saw it, but the inputs were chosen with all of them in view).
6. Real drafts of 2021-2023 replayed: superflex +0.5, 162 drafts, +16% over the managers' own picks; the 44 begun within three days of the NFL draft, +28%; up in all three classes. 1QB, 34 drafts: +10%, and -17% for 2023. The owner's own two finished 2023 drafts: about even in one, behind in the other.
7. 24 other settings: up in 24. Trade value two and three years later (public values): about even with the market. **It wins on points, not shown on price.**

8. After the list was frozen, a look back (pairs.py, out/pairs.txt; decides nothing): two men at one position whom our odds and the price order differently, League A. Where the list sided with us our man gave more 62 times, theirs 35; where it sided with the price, 64 to 62. Receivers with real prices, list with the price: 16 to 28.
   League C: 45 to 35, and 44 to 53. Within a position our odds alone are no better than the price; the blend backs them where the gap is big.

**The clean rebuild (out/history.txt):** four leagues together +17.0% over the market [+8.5, +26.0] on Years 1-3, up in 12 of 13 classes; +10.2% without the two best. **By league it's uneven:** A +8.2%, B +9.0% (superflex prices), C +22.1%, D +28.7% (one-QB prices, where most of the past prices are a stand-in and real drafts were weakest, item 6). The sandbox version built the list on whichever years it was graded on and was up in 10 of 13; this one always builds on Years 1-5.

## The market orders (market_orders.csv: class, place, position, NFL pick; no league or draft in it)
2019 and 2020: public dynasty values from the weeks after the draft. 2021-2024: median place in real Sleeper rookie drafts, started within 3 days of the NFL draft where there are 10 or more (superflex), else the whole summer's (1QB).
2011-2018: the site's stand-in (N71).

## The 2024 test (one look; runs once, after the 2026 season is final)
- **Rows:** the 2024 class, Years 1-3 (2024-2026), Leagues A-D. **Its results haven't been opened by this lab.** Its lists are locked: `locked_2024.csv`, sha256 `4013b121c09489c08ce99cd397dc41071ec6cf1d5a4b28f144722424399e1675`, built from classes 2011-2023, the odds frozen in `../prospects_v3/live_on_b2s.csv` (Dec 22) and 2024's draft prices.
- **Main:** the list's haul over the market's from every seat, % of the usual market haul, four leagues averaged.
- **Rule.** SHIP: main above 0, and the 14-class average's 90% range above 0. SHIP, LABELED "IN TESTING": main at or below 0 but not under the floor, same range. DON'T SHIP: main under the floor, or the range touches 0. Floor = the worst one class in twenty should be, from 2011-2023 (out/history.json: average +17.0, sd 20.1, floor -16.0).
- **What one class can say.** Not much. If the history is right, main is above 0 about 4 times in 5; if there's nothing there, 1 in 2. A pass is a small step, a result under the floor a real one. The 2025 class repeats it in January 2028. Two classes in a row below 0 and it comes off (JANUARY_PROCESS section 2's removal rule).
- **Reported, not a bar:** 2024's real superflex drafts, replayed. (`../j33_rookie_order/fetch_drafts.py` makes the file, outside the repo.)
- If January's refit changes the odds, the list is rebuilt on the new ones and `--history` run again before it goes live; the 2024 verdict is for these odds.

## The page (draft-board.html, Best available)
A fourth sort, "Draft list". It sorts the rookies by the value above for the league on the board, from `data/draft-list.json` (one row a setting; `--settings` says which settings move the list) and `data/prospects-beta.json`. Ghost picks, odds and the next-pick panel stay on the market.
- **Needs before draft weekend 2027:** `data/prospects-beta.json` is a one-time file (Dec 14 board). It has to be rebuilt on the class's real picks that Saturday night, or the sort falls back to the market for anyone whose NFL pick isn't in it. JANUARY_PROCESS's B2S refit replaces the file; the sort then reads the refit's.

## Hand-set
50/50; Years 1-5; 6 games; 60 picks; teams / 2; the file's settings grid; a rookie with no odds keeps his market place. NUMBERS.md N228 to N230.

## Where I'd look hardest for my own error
1. **The odds were designed on these classes.** Item 5. 2024 is the first clean one.
2. **2017 and 2020 carry a lot.** history.txt prints the average without the two best classes.
3. **Eight of 13 classes have no real prices.** The stand-in is NFL order; a real room of 2015 would have been sharper.
4. **The list is built on Years 1-5 and graded on Years 1-3.** A class's own Years 1-5 never reach its list, but 2022 and 2023 can't teach it five-year worth yet.
5. **Zero-floor worth.** A bad year costs nothing here; on a short bench it costs a spot.
6. **The page's market isn't the lab's.** The lab used real rookie drafts; the board uses today's values, or an estimate from the big board before there are any.
