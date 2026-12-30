# Rookies 2.0 (lab, Dec 22 2026)

## Since Dec 28 2026 the tab's odds are over Years 2-4 (owner; PLAN.md, Amendments 6 to 14)
**The question:** the chance his best two of Years 2-4, averaged, reach each mark (QB: his best one). His rookie year is what the odds learn from and isn't counted. The rest of this page, from "What the Rookies 2.0 Beta tab shows" on, is about the Years 1-3 odds the tab showed before; the lab still builds them.
All numbers: `ahead.txt`, drafted rookies of classes 2011-2022 (950: WR 381, RB 265, TE 168, QB 136), each class by fits that never saw it, full-sample differences.
- **The odds are the average of four forms** (Amendments 11 and 13), not the one that did best on the other classes. Picking cost more than any form was worth. At the season's end the error is 0.0096 lower than with picking [90% 0.0070 to 0.0127]: WR, TE and QB gain, RB doesn't. **It missed its filed rule by a hair and is in on the owner's word (Dec 29); the class of 2024 tests it in January, on its Years 2 and 3 (Amendment 14).**
- **Tight ends stay at draft-day odds all season and move once, when it's over; quarterbacks wait until Game 12** (the owner, Dec 29; tight ends on Gemini Neon's view, Fable's was to hold). Their games haven't been shown to beat draft-day odds before that. At TE the whole rookie year leans that way (order at the season's end 85.8% of pairs, 83.4% if held) and luck could still explain it.
- **Draft-day odds** are his chances at all six marks from the Prospects 2.0 models (Amendment 10), refit to Years 2-4, with nothing else in them.
- **Against draft order,** pairs of one class in the right order at the season's end: WR 89.6% against 81.5%, RB 86.2 / 80.9, QB 92.1 / 85.5, all clear of 0 on 95% ranges; TE 85.8 / 82.9, not clear (+2.8 [-0.6, +6.2]). On draft day, WR (+1.3 [+0.1, +2.3]) and RB (+2.3 [+0.2, +4.3]) are a little ahead of the draft, TE and QB level. Draft order can't see his games, so most of the lead is his games.
- **The highest odds rest on few rookies.** At 80% or more at the main mark, after any game: 28 rookies, said 88%, 82% did. The gap is inside luck (the range is in `ahead.txt`), so it isn't shown that they run high.
- **For ranking alone, rookie points a game does about as well.** The odds say how sure to be.
- **January:** `LEARN` to 2023 once Year 4 is over (the 2023 class graded on Years 2-4), and the class of 2024 read once, on Years 2 and 3, by Amendment 14's rules (`january24.py --grade`). **The next class needs `current.py` to run before its 4th game;** the old Years 1-3 odds stop it now (`own.min() >= 4`), so that has to be mended before September.
- Files: `ahead.py` (`ahead.txt`, `ahead.json`, `<pos>_ahead.csv`; the first run: `ahead_first.txt`), `pick_run/` (the picked form, as the tab was planned on Dec 28), `mean_run/` and `mean.txt` (Amendment 11), `like.txt` (the same with both on one start), `fresh23.txt` (Amendment 12), `january24.py` and `locked24.csv` (Amendment 14: the class of 2024's odds, locked; don't open its results before January), `prior.py`, `prior.txt` (Amendment 10; its TE rows also carry the change of start), `nextup.py` (`year4.csv`, the target; `nextup.txt`: an order built and dropped the same night). Second build: `../beta_confirm/rookies_y24_asbuilt.py` (Fable, Dec 29; `../beta_confirm/rookies.py` is of the old odds).

### How the odds are built, step by step (`ahead.py`)
Written Dec 29 after Fable 5.2 rebuilt the odds twice: from the plan's words alone they came out 1 to 3 points away on average at the main mark; from the full description in separate code they match to 0.00 points (`../beta_confirm/rookies_y24_asbuilt.py`). These are the steps the words had left out.
1. **Rows.** One row a rookie for each of his team's games 0 to 15 (QB 0 to 16) and one for the season's end. Each rookie counts once, however many rows he has.
2. **Games counted (n):** WR, RB and TE every game he had a stat in, was on the field for, or was healthy and not used in (a 0 each time; out hurt, ill or suspended is left out); QB the games he threw or ran in. **Share of the season gone (t):** his team's games so far / 16 (QB 17 from 2021), at most 1. **Share he has played (on):** games played / 17.
3. **His points a game, pulled toward his draft-day odds.** A line (weighted by games, never under 0) turns draft-day log-odds into the points a game to expect. The pull, in games, is the usual spread from one of his games to the next over the spread between rookies around that line (rookies with 4+ games; the second is never under 0.5). About 2.3 games at WR and 2.9 at TE.
4. **Four forms.** `two`: a logistic fit at each mark on draft-day log-odds, pulled points, each of them times t, t, and t squared. `three`: the same and `on`. `raw`: `three` with his plain points a game in place of the pulled ones. `points`: a ridge fit (strength 1) of the B2S itself on the first five of those inputs; how far off it runs is a second line, on its answer and t, never under 1 point; the odds are read off 200 even steps of past rookies' misses around his answer.
5. **Marks.** The odds stay level or fall from each mark to the next. A mark nobody reached gets 0.1%.
6. **The average** of the four, then **one stretch** for all six marks (one slope and one level, no pull), learned on odds the other classes got from fits that hadn't seen them. Odds are held inside 0.1% to 99.9% before the stretch and in every error (`forms.lgt`, `forms.ll`; NUMBERS N249).
7. **The draft-day odds shown** (and held at QB and TE) are a logistic fit at each mark (strength 1) on the draft-day log-odds alone (`plain`). That input is held out twice: `draft_day` fits it again without the class being scored and without the class it is learned on. `live_on_b2s.csv` holds a class out once, so it won't give the same number.
8. **`<pos>_ahead.csv` and the first block for each position in `ahead.txt` are the model's own odds, before the holds.** The page's are after them (`make_beta_json.py`).

### Where I'd look hardest for my own error
1. **The classes are used.** Amendments 5 to 12 all read 2011-2022. The averaging is the fourth change made on them; its gain is probably smaller than it looks. Fable's shrink test and the 12-of-12 row argue it is real, not its size.
2. **The holds, tight ends' one move after the season, and the averaging were all chosen after a result.** None is a pass.
3. **Few hits.** 20 tight ends and 29 quarterbacks decide everything said about those positions.
4. **Earlier classes are scored by fits that learned from later ones.** That is the lab's rule throughout, and it flatters every row the same way.
5. **The marks and the weeks of one rookie move together.** The ranges redraw whole classes, which is the honest unit, and there are 12.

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
- **The career number** (a hit season at any point) is context, and no verdict uses it. At the end of the rookie year it is an ordinary logistic fit on classes 2011–2020, or 100% once that year was a hit. On those classes it said 58, 50, 26 and 33 players (WR, RB, TE, QB) and 58, 50, 26
  and 33 did. The first version ran low and was replaced (PLAN.md, Amendment 1).
- **During a season it is two chances put together** (`career.py`; PLAN.md, Amendment 3, filed before its test): this season ends as a hit, or it doesn't and a later one is. The first part plays out the team games left, Week 18 included. Until Dec 22 it was the logistic alone, which doesn't know a season is
  about to end as a hit: rookies at the mark with 6+ games played after team games 14 and 15 were given 84%, and all 44 made it. Now they're given 97%. Error on classes 2011–2020 0.3238 to 0.3204, better in 7 of 10 classes and a little lower at every position (`career_test.txt`).
  Where the first part says 90% or more it said 98% and 98% did. In Week 15 of 2026 Jonah Coleman went from 50% to 92%, Carnell Tate from 89% to 95%, Emmett Johnson (10.6 a game, no hit this year) from 38% to 27%.
- **The quarterbacks' own odds have a milder version of that blind spot,** because the live model, converted, is a logistic too: at 20+ with 8+ games after team games 12 to 15 it said 85%, and 95% did (11 quarterbacks, 2011–2023). Nobody is near it in 2026, and a finished 20+ year is marked done. Not changed.
- **Early in a season the career number can run high:** of the 32 rookies (2011–2020) who ever stood at 50% or more while they had played one to three games, 17 got there (it said 68%). From four games it holds (4–6: said 76%, 79 of 106; 7+: said 79%, 93 of 119). So the tab shows it from his 4th game.

- **The opened row** (owner, Dec 22; PLAN.md Amendment 4, `ladder.py`, `ladder.txt`): his own odds at six marks over Years 1–3 and over his career, in the tiers' colors, and his projected B2S (QB: best season).
  - **The projection** is the middle of the model's outcomes, so it is at a mark exactly when his odds there are 50% or more. Each class held out, it missed by 2.1 points a game on average at WR, 2.7 at RB, 2.0 at TE and 3.9 at QB. A line on rookie points a game missed by 2.4, 3.0, 2.5 and 4.8, and the
    90% range for the gain leaves out zero at all four. At QB most of a big miss is a passer who never gets a season that counts.
  - **RB and QB use even marks only,** the ones on the page among them. The live model is a separate fit at every mark, and in-between marks jump. The first version asked every whole mark (missed by 2.69 and 3.80 against 2.70 and 3.92 now), and the second build showed one player moving 2.3 points with the marks asked.
  - **Career marks:** the career number above, worked out at each mark. All 24 passed: on classes 2011–2020 they said within two players of what happened at the season's end (the classes that part is fit on, so a check of the totals, not a test). After team games 4–15 they run 4% to 20% low.
  - This season's numbers are columns in `<pos>_current.csv` (`current.py`), so the Tuesday run covers them.

## The tab's rules
- **What a game is.** WR, RB, TE: he has a stat line that week, the site's rule for a season. QB: he threw or ran. A rookie can be on the field in more games than that (380 were), so the file counts the rest: "out" (hurt, ill, suspended or on an exempt list; the row prints it), "on the field" (a snap, no stat) and "not used". The opened row listed all three until Dec 22, when the owner found the list confusing.
- Draft-day odds are read from the Prospects 2.0 Beta tab's file, so the two tabs print the same number. Four decimals are kept until the page rounds down.
- Tiers are the live rookie page's: A 50%+, B 25–50, C 10–25, D under 10. Odds and points are rounded down.
- **100% is only for what is done** (Gemini, Dec 22): with games left, odds that round up to 100 are kept at 99.9, which prints as 95%+. Before that a rookie could read 100% with games to play: replaying 2025, Tyler Warren's career 8+ did so in Week 8. `check_rookies_weekly.py` and `check_rookies_beta.mjs` test it.
- Past classes stand as they did at the end of the rookie year. 2025 doesn't include its second season. 2024 is left out until January's own tests are done.
- A back or a quarterback with 0–1 games has no odds, because the live model gives none.
- **Two season rules, both shown.** B2S counts weeks 1–17 and 7+ games. A career season counts Week 18 and 8+ games. Colston Loveland (2025) is 10.9 by the first and 12.1 by the second, so his row says "12.1 with Week 18".
- **Each rookie stands at his own team's game.** One whose team changed before its bye has a game more than the others. Until Dec 22 all of them stood at the lowest count, so he was a game behind (Justin Joly, no stats either way).

## The Tuesday update (owner, Dec 22)
- **It runs by itself:** job `beta` in `stats-refresh.yml`, once the live refresh is over and has pushed its work. `python3 refresh.py RAW --weekly` downloads this season's files, checks them against the schedule, builds this season's class alone, scores it and
  writes the page's data. Six seconds with nothing new, about fifteen with a new week. It commits the page's file and this season's lines in the files here, nothing else.
- **Only this season's rows move.** `season.py` runs `build.py`, unchanged since its hash was filed, on this season's files. Past classes, and the rows the models are fit on, stay character for character.
- **What counts as in:** stats and snap counts by the live refresh's rule (`scripts/refresh/check_games.py`, N175: enough rows, and stats whose points add up to the final score), a roster of 40 rows a team, injury reports for the week, and the week is over (N174). A gap changes
  nothing: a yellow note on Tuesday, and Wednesday's slot ends red.
- **Two looks before the new data counts:** at most 5% of the games already counted may have changed (N174), and the page's data may differ only in this season's rows, their counts by tier and the week. If either fails, last week's files go back and the run ends red.
- **The season's end.** WR, RB and TE finish the weeks B2S counts after Week 17, quarterbacks after Week 18. From then on this season's class is scored the way the past ones are, with Year 1 known. After a quarterback's 16th game the converted live model, one fit over the whole
  season, is read at game 16. The career line waits for Week 18 at every position. The first version would have gone wrong here: a game behind after Week 17, an error after Week 18.
- **How it was tested:** last season replayed through it, cut at Weeks 7, 8 and 15 to 18, ends with all 86 rookies of 2025 exactly as the page has them (`tests/refresh/check_rookies_weekly.py`). Made-up Weeks 16, 17 and 18 of 2026 went through in order, and `../beta_confirm/rookies.py`
  agreed with each (61 of 61). `tests/site/check_rookies_refresh.py` covers gaps, failed steps and the job itself.
- **By hand, every class:** `python3 refresh.py RAW` (it needs every season's files), then `../beta_confirm/rookies.py RAW`. `make_beta_json.py` won't write without a passed check (`source_check.json`).
- **It stays on 2026** until `NOW` in `build.py` moves. After Week 18 the Tuesday run finds nothing new, and next season's class needs a build of its own.
- **A game that never gets a final score blocks every refresh from its week on,** until the schedule drops it. That is on purpose. The only one called off so far, Buffalo at Cincinnati in 2022, was dropped.
- **Why the check exists:** the first build mixed a weekly file from Monday night (Dec 21, 9:34 pm, during New England at Kansas City) with a schedule from Tuesday morning, so that game's rookies counted as not playing. The first guard compared with the
  live rookie file. That can't see a gap both files share, or run when they are on different weeks (Fable).
- **Past seasons pass too** (`refresh.py RAW --all`): 2001 to 2025 have every game. The source has no stats for three older ones (1999 week 1, Baltimore and St. Louis; 2000 week 3, Kansas City and San Diego, and week 6, Buffalo and Miami). Two more are 4 and 6 points short of their score, plays the file credits to nobody (2003 week 5, Minnesota; 2005 week 1, San Francisco). Those classes only
  helped pick the form.

## Files
`PLAN.md` (hashes in `PLAN.sha256`), `build.py`, `forms.py` (the models), `career.py` (the career number) and `career_test.py` (its test, `career_test.txt`), `dev.py` (1999–2010, one question), `grade.py` (`scorecard.txt`, `summary.json`, `<pos>_odds.csv`), `recheck.py` (all four rebuilt with separate code: typical gap 0.1 points), `after_review.py` (Fable's review rerun: `after_review.txt`, `after_review.json`), `refresh.py` (the Tuesday run, the update by hand, and the checks), `season.py` (this season's class alone), `current.py` (2025 and 2026),
`ladder.py` (the opened row: `ladder.txt`, `ladder.json`, `<pos>_ladder.csv` for past classes), `make_beta_json.py`. A second build of the whole tab: `../beta_confirm/`. `locked_2024_2026.csv` (sha256 in `locked.sha256`) is for the record only: whatever it shows, no model changes because of it. It is written once. It was written from the first build, without Monday night's game, so three 2026 rookies are a game short in it (Eli Raridon,
Emmett Johnson, Cyrus Allen). With the game in, the new model moves Raridon from 10.8% to 16.2%, and the converted live one moves him from 11.6% to 15.1% and Johnson from 22.4% to 19.5%. The page has the game.
The receivers' own test, plan and red team are in ../wr_rookie_b2s. Hand-set numbers: NUMBERS.md N169–N174, N248, N249.
