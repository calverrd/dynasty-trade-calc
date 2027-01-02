# Who has checked what

Jan 1 2027. The owner: "The big thing is whether we've tested it with t3. Now that opus, fable, and neon are working together, we've been doing a better job refining stuff." and "I want to make sure that everything gets covered by our t3
team." The three have worked together since Dec 28 2026. Opus builds and runs the tests, Fable checks the numbers and the code, Neon (Gemini) reads finished pages and looks for holes.

Counted here: a read since Dec 28 that is on record in NOTES "Audit status", the board or a brief. An earlier Gemini read (before Neon) is marked *older*. "Waiting" means built and not live (WAITING.md). This list says who has looked, not
how good a number is: that is ACCURACY.md.

## Pages

| Page | Opus | Fable | Neon | What's missing |
| --- | --- | --- | --- | --- |
| My Players | yes | Dec 30, ready | Dec 30, confirmed | nothing |
| Weather | yes | Dec 29, ready | Dec 29, confirmed | nothing |
| Player card (live) | yes | Dec 29 and 31, ready | Dec 29 and 31, confirmed | nothing |
| Stats (live) | yes | Dec 30 and 31, ready | Dec 30 and 31, confirmed | nothing |
| No league built in, + League | yes | Dec 30, ready | Dec 30, confirmed | nothing |
| The new look, every page | yes | Dec 28 to 30, ready | Dec 28 to 30, confirmed | the switch and the old look come out after Week 18: both read that |
| The shorter pages and the first 37 cuts | yes | Dec 31, ready | Dec 31, confirmed | nothing |
| Draft night's real picks | yes | Dec 30, ready | Dec 30, confirmed | the January joins, then April's practice |
| Schedule Edge's week buttons, the sideways-scroll check (waiting) | yes | Jan 2, ready | not yet | Neon, short |
| Prospects as cards (waiting) | yes | Jan 1, ready | Jan 1, faults found, mended (b8ea4774) | Neon on the mends |
| Draft Board's new list (waiting) | yes | Jan 1, ready | Jan 1, faults found, mended (b8ea4774) | Neon on the mends |
| Profile Buckets as cards (waiting) | yes | Jan 2, ready with the mends | Jan 1, old words found, mended (b8ea4774) | Neon on the mends |
| Rookies 2.0 | yes | Dec 29, ready | Dec 29 and 30, confirmed | Neon after the switch |
| The weekly refresh of the 2.0 board (waiting) | yes | not yet | not yet | both |
| League: this year's firsts, playoff and title odds (waiting) | yes | Jan 1 (firsts, byes, division winners) | not yet | Fable on the title odds (J161, J163) and the last mends; Neon |
| Trade Calc: the new trade card, the nine cuts that change a call (waiting) | yes | Dec 31, ready | not yet | Neon, before it goes live |
| Trade Chart | yes | Dec 24 | *older* | Neon on its tags after the switch |
| Scout & Waivers | yes | Dec 31, ready | Dec 31 (the shorter page) | both on the injury fill-ins (waiting) |
| Weekly Report, Usage 2.0 | yes | Dec 29 and 31, ready | Dec 31 (the shorter page) | Neon on Usage 2.0, after January's grade |
| Real Trades, How it works | yes | partly | *older* | Neon, one short read each after the switch |
| Past seasons put right, the second stats source (waiting) | yes | Dec 31, ready | not yet | Neon |
| Draft guide (waiting) | yes | Dec 30 and 31; Jan 1: not yet, nine sentences and the squares' ends | not yet | the sentences are mended (Jan 1, late); Fable on them, then Neon; the squares' ends at the spring refit |
| The Draft tab with the live helper, snake drafts and auctions (waiting) | yes | Jan 2, five points, mended (3cb56f5) | not yet | Fable on the mends, Neon, and a real practice draft on each site |
| Keeper and auction pages (waiting) | yes | Jan 1, ready | not yet | Neon |
| The two sites as one (waiting) | yes | Jan 1, ready | not yet | Neon, on the real move |

## Models and numbers

| Number | Opus | Fable | Neon | What's missing |
| --- | --- | --- | --- | --- |
| Prospects 2.0: odds, order, projected best two seasons | yes | Dec 29 to Jan 1, with own code | recounted every player Dec 29; the eight small-school quarterbacks Jan 1 | January's one exam, then Neon on its printout |
| Rookies 2.0 | yes | Dec 29, with own code | recounted every player Dec 29 | the same |
| Quarterback tags (pocket, scramble, Konami) | yes | Jan 1, ready | not yet | Neon, short |
| Weekly projections, QB to TE, and ESPN as a third source (waiting) | yes | Jan 1, ready | scouted ideas Dec 28 and 29, didn't check | Neon after January's exam |
| The ground-up projection tests (J164 to J167) | yes | not yet | not yet | Fable, then only what goes in needs Neon |
| Kickers and defenses | yes | the comparison with other sources, Jan 1 | not yet | Neon, short |
| Rest-of-season numbers, one for both sites (waiting) | yes | Jan 1, ready | not yet | Neon |
| Draft pick prices | yes | Jan 1, this year's firsts; the other rounds not by themselves | not yet | Fable on the rest, with the League mends; Neon |
| The trade card's odds and the trade ideas | yes | Dec 31, ready | not yet | Neon, with the page |
| Scout's buys and sells, next year's prices | yes | Dec 30 and 31, ready | not yet | both after January's refit |
| Power rankings | yes | Jan 1, ready | not yet | Neon, with League |
| Draft guide: the signals, the lists' record, draft plans, VORP (J169 to J174) | yes | Jan 1, with own code: the tests ready, the draft plan a lean only | not yet | Neon; J174 to J177 for Fable |

## The order for closing the gaps

1. **Fable, one bundle:** the Buckets mends with Schedule Edge's buttons (short), the title odds and the last League mends, the ground-up tests, the board's weekly refresh, the live draft helper and the guide's mended sentences.
2. **Neon, started Jan 1 (the three new card pages are read and mended),** one job at a time, what goes live first first: the three new card pages (Prospects, Draft Board, Buckets); the trade card with the nine cuts; League's odds and firsts; past seasons. After the switch: Trade Chart,
   Real Trades, How it works. Then the guide with its model, the rest-of-season number, the keeper pages.
3. **January's one-time exams** (JANUARY_PLAN.md): Fable reads each printout, Neon the two model printouts.

Nothing on the "waiting" list goes live before its own Neon read (CLAUDE.md rule 7). Update a row in the same commit as the read.
