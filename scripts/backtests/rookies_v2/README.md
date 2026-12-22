# Rookies 2.0 (lab, Dec 22 2026)

What the Rookies 2.0 Beta tab shows (rookies-beta.html, data/rookies-beta.json). A side project: not on the January list, and nothing live reads it.

**The hit is B2S** (WR, RB 14+; TE 12+ at 1.5 a catch) or, at QB, his best single season of Years 1–3 (20+). His rookie year is one of those three years.

| Classes 2011–2023, held out, rookies with 2+ games | New model | Live rookie model, converted | New minus live, error | Verdict (PLAN.md) | The tab shows |
|---|---|---|---|---|---|
| WR, 327 players, 39 hits | AUC .959, top tier 21 of 28 | .938, 17 of 28 | −0.036 [−0.065, −0.009], 10 of 13 classes | better | new |
| RB, 228 players, 35 hits | .872, 19 of 25 | .865, 19 of 24 | +0.003 [−0.027, +0.039], 10 of 13 | level | live, converted |
| TE, from 2013 (the live model's snap counts start there), 118 players, 13 hits | .905, 3 of 6 | .863, 3 of 6 | −0.021 [−0.076, +0.030], 7 of 11 | leaning better | new |
| QB, 84 players, 29 hits | .892, 14 of 17 | .890, 22 of 31 | −0.012 [−0.061, +0.029], 9 of 13 | leaning better | **live, converted** (Amendment 2) |

## Read these first
- **Only the receivers' lead is shown.** TE rests on 13 hits.
- **QB's lead was never a lead** (Fable's review; after_review.txt). It is the 11 quarterbacks whose rookie year was already a 20+ season, which is the hit. On the other 73 the new model is behind (0.4424 against 0.4240). So the tab shows the
  live model there, with a finished 20+ rookie year marked done (PLAN.md, Amendment 2, the owner's call).
- **The highest odds run high.** With the answer still open, the new model said 95% or more 14 times and 11 hit; at 90% or more, 17 of 21 (WR 8 of 9, RB 8 of 10, TE 1 of 2). The live one has the same fault (8 of 11). No single part explains it:
  the size of the Year 2 spread fits at every level, and the chance of playing in Year 2 is a little high at the top (said 96%, 92% did). The tab prints 95%+ at most until it's settled, and says how the 90%+ rookies did.
- **A 95% cap in the model would flip RB's verdict** (+0.0034 to −0.0125). It wasn't tried before the tests, so it isn't used.
- **Next time, file a margin.** "Any lead at season end and over the season" passes a no-better model 37% to 46% of the time.
- **"Better" is against the live model's inputs.** Against a plain logistic told the same things (draft-day odds, points a game, Year 1), WR is −0.005 [−0.011, +0.002], RB +0.005, TE −0.005, QB −0.009: none clears zero. On the next two years alone the receivers' form does
  beat that logistic (−0.010 [−0.015, −0.006], 12 of 13 classes).
- **At WR the live model has been ahead on the next two years alone in each of the last four classes** (2020–2023; ../wr_rookie_b2s/after_review.txt, Fable's point).
- **It finds the same names as rookie points a game.** AUC of points a game alone: WR .955, RB .881, TE .853, QB .855.
- **RB lost on two players.** It gave Trent Richardson and Doug Martin (2012) 98% or more; they finished at 13.0 and 13.4. It was closer in 10 of 13 classes and still lost overall.
- **The career number** (a hit season at any point) is context: an ordinary logistic fit on classes 2011–2020. On those classes it said 58, 50, 26 and 33 players (WR, RB, TE, QB) and 58, 50, 26 and 33 did. The first version ran low and was replaced (PLAN.md, Amendment 1).
  **Early in a season it can run high:** of the 32 rookies (2011–2020) who ever stood at 50% or more while they had played one to three games, 16 got there (it said 68%). From four games it holds (4–6: said 73%, 81 of 115; 7+: said 75%, 93 of 123). So the tab shows it from his 4th game.

- **The opened row** (owner, Dec 22; PLAN.md Amendment 3, `ladder.py`, `ladder.txt`): his own odds at six marks over Years 1–3 and over his career, in the tiers' colors, and his projected B2S (QB: best season).
  - **The projection** is the middle of the model's outcomes, so it is at a mark exactly when his odds there are 50% or more. Each class held out, it missed by 2.1 points a game on average at WR, 2.7 at RB, 2.0 at TE and 3.9 at QB. A line on rookie points a game missed by 2.4, 3.0, 2.5 and 4.8, and the
    90% range for the gain leaves out zero at all four. At QB most of a big miss is a passer who never gets a season that counts.
  - **RB and QB use even marks only,** the ones on the page among them. The live model is a separate fit at every mark, and in-between marks jump. The first version asked every whole mark (missed by 2.69 and 3.80 against 2.70 and 3.92 now), and the second build showed one player moving 2.3 points with the marks asked.
  - **Career marks:** Amendment 1's model fit at each mark. On classes 2011–2020 all 24 said within two players of what happened. That is the data they were fit on, so it is a check of the totals, not a test.

## The tab's rules
- **What a game is.** WR, RB, TE: he has a stat line that week, the site's rule for a season. QB: he threw or ran. A rookie can be on the field in more games than that (380 were), so the file counts the rest: "out" (hurt, ill, suspended or on an exempt list; the row prints it), "on the field" (a snap, no stat) and "not used". The opened row listed all three until Dec 22, when the owner found the list confusing.
- Draft-day odds are read from the Prospects 2.0 Beta tab's file, so the two tabs print the same number. Four decimals are kept until the page rounds down.
- Tiers are the live rookie page's: A 50%+, B 25–50, C 10–25, D under 10. Odds and points are rounded down.
- Past classes stand as they did at the end of the rookie year. 2025 doesn't include its second season. 2024 is left out until January's own tests are done.
- A back or a quarterback with 0–1 games has no odds, because the live model gives none.
- **Two season rules, both shown.** B2S counts weeks 1–17 and 7+ games. A career season counts Week 18 and 8+ games. Colston Loveland (2025) is 10.9 by the first and 12.1 by the second, so his row says "12.1 with Week 18".
- **It doesn't refresh itself.** To update: `python3 refresh.py RAW`. It downloads this season's files fresh, checks them against the schedule, then runs `build.py`, `current.py`, `ladder.py` and `make_beta_json.py`. Every finished game needs stats, snap counts
  and a roster for both teams, and the last week has to be over. Without that `make_beta_json.py` won't write the page's data (`source_check.json`). Then run `../beta_confirm/rookies.py RAW`: it builds the tab a second way and compares.
- **What counts as in** is the live Tuesday refresh's rule (`scripts/refresh/check_games.py`, N175): enough stat rows, stats whose points add up to the final score, and enough snap-count rows. A roster needs 40 rows a team (N174). A row count alone let half a game through (Fable).
- **A game that never gets a final score blocks every refresh from its week on,** until the schedule drops it. That is on purpose. The only one called off so far, Buffalo at Cincinnati in 2022, was dropped.
- **Why the check exists:** the first build mixed a weekly file from Monday night (Dec 21, 9:34 pm, during New England at Kansas City) with a schedule from Tuesday morning, so that game's rookies counted as not playing. The first guard compared with the
  live rookie file. That can't see a gap both files share, or run when they are on different weeks (Fable).
- **Past seasons pass too** (`refresh.py RAW --all`): 2001 to 2025 have every game. The source has no stats for three older ones (1999 week 1, Baltimore and St. Louis; 2000 week 3, Kansas City and San Diego, and week 6, Buffalo and Miami). Two more are 4 and 6 points short of their score, plays the file credits to nobody (2003 week 5, Minnesota; 2005 week 1, San Francisco). Those classes only
  helped pick the form.

## Files
`PLAN.md` (hashes in `PLAN.sha256`), `build.py`, `forms.py` (the models), `dev.py` (1999–2010, one question), `grade.py` (`scorecard.txt`, `summary.json`, `<pos>_odds.csv`), `recheck.py` (all four rebuilt with separate code: typical gap 0.1 points), `after_review.py` (Fable's review rerun: `after_review.txt`, `after_review.json`), `refresh.py` (one command to update the tab, and the schedule check), `current.py` (2025 and 2026),
`ladder.py` (the opened row: `ladder.txt`, `ladder.json`, `<pos>_ladder.csv`), `make_beta_json.py`. A second build of the whole tab: `../beta_confirm/`. `locked_2024_2026.csv` (sha256 in `locked.sha256`) is for the record only: whatever it shows, no model changes because of it. It is written once. It was written from the first build, without Monday night's game, so three 2026 rookies are a game short in it (Eli Raridon,
Emmett Johnson, Cyrus Allen). With the game in, the new model moves Raridon from 10.8% to 16.2%, and the converted live one moves him from 11.6% to 15.1% and Johnson from 22.4% to 19.5%. The page has the game.
The receivers' own test, plan and red team are in ../wr_rookie_b2s. Hand-set numbers: NUMBERS.md N169–N174.
