# J65. One draft list a league: three quarters the market's price, a quarter our value

Owner, Dec 24 2026: "The goal is to beat the market", with one list someone who knows nothing about the rookies could draft straight off; "It could be a toggle that just automatically sorts the prospects."
**The weight was 0.5 until the evening of Dec 24 and is 0.75 now** ("Decided", under the 2024 test). Items 1 to 8 and Fable's first read were run at 0.5; each figure says which.
**Status: live on main since the evening of Dec 24 2026, labeled "In testing", on the owner's word and ahead of this plan.** The plan was no ranking changes before Week 18 is over, and then live or not by the 2024 rule below. Asked whether he wanted it merged to main and live now, ahead of the January test, with Gemini's last confirmation still owed, the owner said "Yes". Nothing about the 2024 test changes: no 2024 result has been opened, the lists are locked, and the rule still runs in January. What it decides now is whether the sort stays: a kind of league under its floor has its button taken away through the data file (`off`), and one at or below 0 says so beside the label. Was: built on branch `draft-list`, not live. Fable read it the same day; what that changed is in "Fable's read", and the rule was tightened for it before any 2024 result was opened.

## The list (frozen Dec 24 2026, 2024 unopened)
`value = (what his market place returns)^0.75 x (what our odds say he's worth)^0.25`. Sort by it; take the top name left. Both parts are in the league's own points over a replacement, Years 1-5.
- **Our part (a quarter):** his Prospects 2.0 odds (star / hit / starter / bust, on best two of Years 1-3; QB best one) times what each outcome has been worth in that lineup and scoring.
- **The market's part (three quarters):** what each rookie pick has returned, all positions together (a falling curve on log pick and pick), read at his place in the rookie market.
- **Replacement:** each season, fill every lineup with the best by PPG (6+ games; fixed spots, then FLEX, then SUPERFLEX); the mean of the next teams / 2 men at the position.

## How it was found, looks and all (Dec 24, sandbox; classes 2011-2023 only)
Everything below had been seen before this folder was written, so `--history` is a rebuild in clean code, not a fresh test.
1. Our value alone, best man of everyone left, graded slot by slot: lost Round 1 with real prices. **A bad test, withdrawn:** three men counted 6 to 8 times each. On whole drafts our value alone is about even with the market in superflex and ahead in 1QB, with a range that crosses 0 (history.txt, weight 0.00).
2. A fixed nudge by position (TE and QB places x 0.5 to 3): failed its bar in all four leagues.
3. Does our value say anything the price doesn't? Yes in superflex: price + ours beat price alone in 5 of 5 classes with real prices (2019-2023); 1QB 4 of 5, range touching 0.
4. Weights 0, .25, .5, .75, 1 on ours, each also with a "wait if he'll last" rule: .5 best or tied; waiting added nothing worth its trouble. Weight picked on the other classes, one for all leagues: .5 in 13 of 13.
5. Draft slot in place of the odds: no gain in superflex, about half of it in 1QB. **So the superflex gain is the site's odds, and those were designed on these same classes** (each class is scored by a fit that never saw it, but the inputs were chosen with all of them in view).
6. Real drafts of 2021-2023 replayed (out/checks.txt): superflex +0.5, 162 drafts, +9% over the managers' own picks (2021 even, 2022 even, 2023 +16%); the 44 begun within three days of the NFL draft, +24%, up in all three classes. 1QB, 34 drafts: +10%, and -17% for 2023. (This said +16%, +28% and "up in all three classes" for the 162: the sandbox's numbers, not this code's. Fable caught it.) The owner's own two finished 2023 drafts: about even in one, behind in the other.
7. Other settings: up in 24 of 24 in the sandbox, and in 36 of 36 with this code (superflex +8% to +14%, one QB +9% to +17%; out/checks.txt). Same classes and same odds, so that says it isn't one lineup's luck and no more. Trade value two and three years later (public values): about even with the market. **It wins on points, not shown on price.**

8. After the list was frozen at 0.5, a look back (pairs.py, out/pairs.txt; decides nothing; not rerun at 0.75): two men at one position whom our odds and the price order differently, League A. Where the list sided with us our man gave more 62 times, theirs 35; where it sided with the price, 64 to 62. Receivers with real prices, list with the price: 16 to 28.
   League C: 45 to 35, and 44 to 53. Within a position our odds alone are no better than the price; the blend backs them where the gap is big.

9. A second read by Fable, the same evening (second.py, out/second.txt; the same classes, so it decides nothing by itself). **The weight by kind of league**, which item 4 never looked at (it picked on four leagues together, and the rule has judged the two kinds apart since Fable's first read). Superflex: 0.75 on the market gave +8.2% against 0.5's +8.6%, with one class's swing 8.8 points instead of 14.8, worst class -3.5% instead of -10.5%, up in 10 of 13 instead of 9; on Years 1-5, +8.6% against +10.5%; past classes only, +9.7% against +8.6%. One QB: +13.7% against +25.4%, swing 14.4 against 34.2, worst class -5.1% against -26.2%, and over 2021-2023 +4.6% against -2.9%. With untuned odds neither weight gains anything in superflex (-0.2%, -0.9%), and 0.75 loses less in one QB over 2021-2023 (-6.5% against -21.3%). So 0.5 buys the bigger one-QB average, the part of the record that rests on a few quarterbacks at estimated prices, and pays for it in swing everywhere. What was done about it: "Decided", under the 2024 test. Also there: a rookie with no odds moved up the list (N, fixed on the page), and the RB odds lean toward a fit with the class left out (R), which Fable's first read couldn't check.

**The list as it is, 0.75 (out/history.txt):** four leagues together +11.0% over the market [+7.2, +15.3] on Years 1-3, up in 13 of 13 classes; +8.2% without the two best. A +8.2%, B +8.3%, C +11.1%, D +16.3%; superflex together +8.2%, one QB +13.7%, up in 10 of 13 each; over 2021-2023 +10.4% and +4.6%. 162 real superflex drafts, 2021-2023: +7.9% over the managers' own picks (2021 -6%, 2022 +12%, 2023 +9%), +12.2% over the market from the same seats; 34 real one-QB drafts +3.1%, 2023 -18% (out/checks.txt). With draft slot in place of the odds: superflex -0.2%, one QB +5.8%.

**The clean rebuild at 0.5:** four leagues together +17.0% over the market [+8.5, +26.0] on Years 1-3, up in 12 of 13 classes; +10.2% without the two best. The 12 of 13 comes from averaging two kinds of league whose good years barely overlap: each league alone is up in 9 of 13, superflex together +8.6% and one-QB together +25.4%, 9 of 13 each. **By league it's uneven:** A +8.2%, B +9.0% (superflex prices), C +22.1%, D +28.7% (one-QB prices, where most of the past prices are a stand-in and real drafts were weakest, item 6). The sandbox version built the list on whichever years it was graded on and was up in 10 of 13; this one always builds on Years 1-5.

## Fable's read (Dec 24): the arithmetic holds, the +17% doesn't travel
**This section's figures are the 0.5 list's unless they say 0.75.** It rebuilt the whole thing in its own code (+17.2%, 12 of 13, the same 2024 lists) and then asked what a new class should expect. Each point was rerun here with this lab's code (`--checks`, out/checks.txt) before anything was changed.
- **With draft slot in place of the site's odds** (same formula, nothing tuned): superflex -0.9%, one QB +11.7%, four together +5.4%. So the superflex gain is the odds and nothing else, and those were designed on these classes.
- **Worths and curve from classes already finished at the time** (2019-2023): A +8, B +9, C +9, D +15; leaving out only the class itself flatters the one-QB leagues.
- **The one-QB gain is mostly quarterbacks** (94% and 81% of it, with RBs making up what WRs and TEs lose; Fable counts five men as 71% to 82%). Over 2021-2023, the classes with real one-QB prices, C -2.5% and D -3.2%.
- **In superflex it is running backs:** 107% and 98% of the gain.
- **The room matters:** if the others follow the market half as closely as real drafts do, superflex +6.0% and one QB +14.9% at 0.5 (+5.3% and +8.8% at 0.75, out/checks.txt).
- **What to expect of a new class:** Fable said, at 0.5, about +6%, about +5% in superflex, one QB somewhere from 0 to +20. At 0.75 one class swings about 9 points in superflex and 14 in one QB. The classes the odds never saw (2005-2010, below) gave +3.6% in superflex. A few percent is the figure to use, not +11% or +17%.
- It found no class's own results in its own list. The RB odds, which neither of its reads could check, are now: older.py rebuilds 2011-2023 with each class left out and gets the file on record to 0.000 points for RB, WR and TE (QB 0.11, copied from the live file). It couldn't check whether the odds' inputs were picked with the 2024 class's seasons already known; if any were, 2024 isn't fully clean either.

## The market orders (market_orders.csv: class, place, position, NFL pick; no league or draft in it)
2019 and 2020: public dynasty values from the weeks after the draft. 2021-2024: median place in real Sleeper rookie drafts, started within 3 days of the NFL draft where there are 10 or more (superflex), else the whole summer's (1QB).
2011-2018: the site's stand-in (N71).

## The 2024 test (one look; runs once, after the 2026 season is final)
- **Rows:** the 2024 class, Years 1-3 (2024-2026), Leagues A-D. **Its results haven't been opened by this lab.** Its lists are locked: `locked_2024.csv`, sha256 `180f274aae21ed88d26255a1b2da2166617af1ecce11aa46f2013f517b664e22` (the 0.75 lists; the 0.5 lists were 4013b121c094…, in git at 1ac6651), built from classes 2011-2023, the odds frozen in `../prospects_v3/live_on_b2s.csv` (Dec 22) and 2024's draft prices.
- **Main:** the list's haul over the market's from every seat, % of the usual market haul. Two mains, judged apart: superflex (Leagues A and B averaged) and one QB (C and D).
- **Rule (changed Dec 24 after Fable's read, before any 2024 result was opened; stricter than the first one).** Each kind of league on its own:

| 2024 | The sort in that kind of league | What its note says |
|---|---|---|
| above 0 | goes on, labeled "In testing" | "On the 2024 class, its first clean test, it was N% ahead of the market. 2025 is next." |
| 0 or below, not under the floor | goes on, labeled "In testing" | "On the 2024 class, its first clean test, it was N% behind the market. 2025 is next." |
| under the floor | doesn't go on | nothing: the button isn't there |

  Floor = the worst one class in twenty should be, from 2011-2023 (out/history.json): superflex -6.3, one QB -10.0 (at 0.5 they were -15.7 and -30.9). **The label comes off only when 2024 and 2025 are both above 0** (January 2028). Both at or below 0, and the sort comes off (JANUARY_PROCESS section 2's removal rule).
- **Nothing on the page is edited with the result in hand** (Fable S10, on Gemini's word). `jan.run` writes out/jan.json (each kind's main, floor and verdict); `lab.py --build` copies it into data/draft-list.json (`tested()`); the page reads it. The sentence in the table prints beside "In testing", outside the fold (Gemini: a list that was behind has to say so where it's seen), to the tenth `jan.py` prints. A kind of league under its floor loses its button and its list (`dlOff`); a choice of the sort saved from before says why. Words and code written and tested before any 2024 result was opened.
- **What was dropped:** a plain SHIP on 2024 alone, one verdict for all four leagues, and "the 14-class average's range above 0", which could never have decided anything (it only failed far under the floor).
- **What one class can say.** Not much. At +5% in superflex, 2024 is above 0 about 7 times in 10; with nothing there, 5 in 10. Two in a row above 0 with nothing there: 1 in 4.
- **Reported, not a bar, one cut:** 2024's real superflex drafts with TE +0.5, all of them, replayed: against the managers' own picks and against the market from the same seats. (`../j33_rookie_order/fetch_drafts.py` makes the file, outside the repo.)
- **Decided and done Dec 24, evening: the weight moves to 0.75, if one check comes out above 0. It came out +7.9%, so it moved;** every figure below matched, and `locked_2024.csv` is `locked_2024_w75.csv` byte for byte. The owner, asked to choose: "don't have a preference. whichever is best"; Fable's call, Gemini leaning the same way (item 9 has the numbers). Made before any 2024 result was opened, and the last choice about the list: nothing reopens the weight, the older classes below included.
  - **The check, written down before it was run:** with `W_MARKET = 0.75`, `--checks RAW DRAFTS.json`, F2's first line (superflex, TE +0.5, all 162 drafts, against the managers' own picks; +9.3% at 0.5). Above 0: the switch stands. At or below 0: 0.5 stays, and the 0.75 lists are reported beside the mains, not a bar. No other reading of that run changes anything.
  - **What the switch should give** (Fable's scratch run, so a wrong one shows): `locked_2024.csv` comes out as `locked_2024_w75.csv`, byte for byte, sha256 `180f274aae21ed88d26255a1b2da2166617af1ecce11aa46f2013f517b664e22`. Four leagues together +11.0% [+7.2, +15.3], up in 13 of 13, +8.2% without the two best; A +8.2, B +8.3, C +11.1, D +16.3. Superflex +8.2%, sd 8.8, floor -6.3, 10 of 13. One QB +13.7%, sd 14.4, floor -10.0, 10 of 13. The data file's 504 rows don't change.
- **What the floor is.** One class in twenty only if the 2011-2023 average is the true one, and this plan says it isn't. At +5% in superflex a class falls under -6.3% about 1 time in 10; with nothing there, 1 in 4 in either kind of league. A list that is really 5% worse than the market still passes a little over half the time. The floor stops a disaster and not much smaller.
- If January's refit changes the odds, the list is rebuilt on the new ones and `--history` run again before it goes live; the 2024 verdict is for these odds.

## The older classes, 2005-2010 (filed Dec 24 with its code, older.py, before the first run; reported, not a bar)
The odds were designed on the classes they're graded on, 2011-2023. These six never trained them, and nothing in them is held back.
- **Rows.** Drafted QB / RB / WR / TE of 2005-2010 with odds; Years 1-3 (through 2012); Leagues A-D.
- **Odds.** The forms in `../prospects_v3/live_on_b2s.py` as they are, fit once on 2011-2023 (`older_odds.csv`; no result in it). Building it first rebuilds 2011-2023 with each class left out and stops unless that's the file on record.
- **Worths and curve.** From 2011-2023. **Prices:** the stand-in (N71), as for 2011-2018, so it says more about superflex than one QB. **The weight:** as decided above, and only that one.
- **Printed.** A line a kind of league: the six classes' average with a t range, classes ahead, by class; the same with draft slot in place of the odds beside it. No other cuts.
- **What it can say.** Above 0 in superflex with the range clear of 0, and ahead of the slot line, would be the first evidence the odds travel. Around 0, or slot doing as well, says what Fable's first read expects. It moves neither the 2024 rule nor the label.
- **Result (run once, Dec 24, out/older.txt).** Superflex +3.6% [-5.4, +12.7], ahead in 3 of 6; with draft slot in place of the odds +6.1% [-0.6, +12.8], 5 of 6. One QB +0.7% [-20.4, +21.8], 3 of 6; with slot +6.0% [-10.6, +22.6], 4 of 6. **By the reading filed above: no evidence that the odds travel.** The list held up a little; his NFL pick would have done as well. The page's note says so.
- **Known before the run.** `live_on_b2s.txt` already prints how many of these classes' Blue Chips hit. Seasons were 16 games with lighter passing, so worths learned on 2011-2023 fit them less well. Their college inputs are this repo's own files, not the live ones.

## The page (draft-board.html, Best available)
A fourth sort, "Draft list". It sorts the rookies by the value above for the league on the board, from `data/draft-list.json` (one row a setting; `--settings` says which settings move the list) and `data/prospects-beta.json`. Ghost picks, odds and the next-pick panel stay on the market.
- **Needs before draft weekend 2027:** `data/prospects-beta.json` is a one-time file (Dec 14 board). It has to be rebuilt on the class's real picks that Saturday night, or the sort falls back to the market for anyone whose NFL pick isn't in it. JANUARY_PROCESS's B2S refit replaces the file; the sort then reads the refit's.

## Hand-set
75/25; Years 1-5; 6 games; 60 picks; teams / 2; the file's settings grid (built at 6 a passing TD; the note tells a league that scores them otherwise, `DL_PTD`); a rookie with no odds keeps his market place exactly, and the ones with odds are sorted into the places left (changed Dec 24: sorted in at the curve alone he moved up 0.3 to 2.3 places on average in the market's first 36, as far as 7, out/second.txt N). NUMBERS.md N229 to N231.

## Where I'd look hardest for my own error
1. **The odds were designed on these classes.** Item 5 and Fable's read. 2024 is the first clean one.
2. **2017 and 2020 carry a lot.** history.txt prints the average without the two best classes.
3. **Eight of 13 classes have no real prices.** The stand-in is NFL order; a real room of 2015 would have been sharper.
4. **The list is built on Years 1-5 and graded on Years 1-3.** A class's own Years 1-5 never reach its list, but 2022 and 2023 can't teach it five-year worth yet.
5. **Zero-floor worth.** A bad year costs nothing here; on a short bench it costs a spot.
6. **The page's market isn't the lab's.** The lab used real rookie drafts; the board uses today's values, or an estimate from the big board before there are any.
