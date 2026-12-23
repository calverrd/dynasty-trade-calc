# The start/sit and trade numbers, worked out a second time (Dec 22 2026)

The owner asked for the numbers behind the weekly and trade advice to be rebuilt from the raw data and compared with what the real page prints. `PLAN.md` has the rules, pass lines and what was seen before each half was filed. **Nothing on the site was changed.**
No new idea was scored, so none of 2026's looks were used. Everything on the page's side is main at 32553f2, read Tuesday evening, Dec 22 (11 of 11 rows of the live address were the same as my copy's). `out/summary.txt` lists all 213 comparisons.

## Results

Typical gap = average of the absolute gaps. "First run" is the first comparison, before I looked at any site code (`out/first_run_*.txt`).

| | Checked | Compared | Typical gap | Biggest | First run | Verdict |
|---|---|---|---|---|---|---|
| 1 | Projection, the written rule, 10 scorings | 4,783 | 0 | 0 | 143 off, by 1.9 at most | Pass |
| 1 | Projection, my model in place of the site's | 362 | 0.12 PPG | 0.78 Jameis Winston | 0.22, 1.82 | Pass |
| 2 | Our own number, 40 starters | 40 | 0.299 PPG (0.19 to 0.27 on ten other random holdouts, `out/ss2_spread.txt`) | 1.07 Tony Pollard | **0.54, 2.44** | Pass |
| 3 | Lineup check: set total, who goes in, 172 calls and percents | 82 teams | 0 | 0 | about half the totals 0.1 off | Pass |
| 3 | Lineup check: best total | 82 teams | 0.55 points | 17.1, League A team 3 | 0.59, 17.1 | **Miss: the site** (1) |
| 4 | Kickers | 128 | 0 | 0 | 19 off by 0.1 | Pass |
| 4 | D/ST, standard scoring and Leagues C, D | 96 | 0 | 0 | 0.12 to 0.18 | Pass on the site's play-by-play counts; 5 are 0.1 off on Sleeper's box scores |
| 4 | D/ST, League F | 32 | 1.26 points | 2.1 Houston | 1.46 | **Miss: the site** (6) |
| 5 | Schedule Edge, next 4 weeks, my fit | 256 | 0.10 | 0.36 Detroit WR | 0.11, 0.37 | Pass |
| 5 | Points allowed, over expectation, one-week view | 763 | 0.01 | 0.2 | up to 0.37, 1.3 | 37 are 0.1 or 0.2 off: three plays credited differently (7) |
| 6 | Ranges scaled to six scorings; kickers and D/ST | 7,389 | 0 | 0 | up to 2.4 | Pass |
| 6 | Ranges, my own models, 150 highest projections | 150 | 0.30 / 0.43 / 0.57 (floor / median / ceiling) | 2.4 Tee Higgins, ceiling | 0.40 / 0.42 / 0.60 | **Miss: mostly noise in the fit** (3) |
| 7 | Win chances, played out 400,000 times | 41 games | 0.25 points | 0.52 | 0.3, 1.2 | Pass |
| 8 | KTC and FantasyCalc blend, six formats | 2,892 | 0 | 0 | 36 to 53 of 478 a format off, by 33 at most | Pass |
| 9 | C: / R: tags | 5,784 | | 1 player, Jordan Addison | 51 players | The same once the rule is read as the page has it (8) |
| 10 | SELL NOW / SELL WINDOW: 16 badges, every cell of the table | 16 and 72 | 0 | 0 | 17 cells 1 off | Pass |
| 11 | Year 2-3 odds, 2026 rookies | 60 | 0.27 points | 0.55 Ja'Kobi Lane | **2.0, 11.6** | Pass |
| 11 | Year 2-3 odds, 2025 rookies, live | 73 | 0.31 points | 0.53 KeAndre Lambert-Smith | **1.6, 17.9** | Pass |
| 11 | Projected best season, both classes | 127 | 0.03 PPG | 0.05 | **0.65, 3.3** | Pass |
| 12 | Hit / starter / bust by pick, both tables | 36 | 0 | 0 | 0 | Pass |

On item 11 the page prints whole points; beside the file's decimals the gap is 0.025, for 928 rookies of every class since 2011.

**How much this proves.** Items 1 (the rule), 3, 4, 7, 8, 9, 10 and 12 are arithmetic, and the arithmetic is right. For the fitted numbers (1 my model, 2, 6, 11) my first version, built from the words alone, missed on 2, 6 and 11. They pass now because I read the
builder and used its definitions, in my own code. So those passes say the site's code does what it says. They don't say its choices are the best ones.

## What's off on the site's side

Ordered by what it does to a decision. The owner decides on each.

1. **Out tags left over from last week** (known before the start). 27 players carry a tag while Sleeper still projects them and expects them back by this week's game (`out/impact_outtags.txt`). The page shows 0 for all of them.
2. **Lineup check offers taxi and IR players.** 10 of 36 teams in Leagues A and B get a "best lineup" with someone who can't start. The filter is there (`muLineupCheck`) but is handed Sleeper's matchup row, which has no taxi or reserve list.
3. **The random tenth.** NUMBERS N5 says 300 rounds. The library stops early by itself above 10,000 rows, on a random tenth it holds out, so RB, WR and TE run 129 to 241. Two fits that differ only in that tenth are 0.28 / 0.26 / 0.44 apart on the ranges and 0.28 on our own number
   (highest against lowest of ten; up to 1.5). Not a bug; the words are wrong and the last half point of a ceiling isn't real. The Cheat Sheet's chance to play has a stronger version of it: NOTES J31.
4. **"Knocked out" and Title odds, until Sleeper fills its bracket** (it hadn't by 5:10 pm Central on Tuesday). Every team still alive reads "Knocked out", and Title odds plays last week's finished games again: beaten teams keep a share. With last week's scores filled in, the owner's
   three teams go 6% to 12%, 17% to 13% and 16% to 30% (`out/title_odds.txt`). `muIdleOf` never looks at who won, and `playoffNow` only reads a result once Sleeper has settled it.
5. **2,184 training games lost** in `build_proj.py`: the schedule says STL, SD and OAK, the stats say LA, LAC and LV (Rams 2013-15, Chargers 2013-16, Raiders 2013-19). It also skews "points allowed" for those seasons. Matched, our number moves 0.06 on average and the shown one 0.02
   (0.30 at most, `out/impact_teamcodes.txt`). A number change, so January: NOTES J30. Found Dec 23: `ros_model.py`, the Cheat Sheet's rest of season, loses 448 of 30,548 training rows the same way
   (`impact_ros.py`, `out/impact_ros.txt`).
6. **League F pays for fourth-down stops** (`def_4_and_stop`, 2 points) and the page doesn't know the setting. Every D/ST there reads 0.6 to 2.1 low (1.3 on average), with no note. (Corrected Dec 22: this said 1.0 to 2.1.)
7. **Small ones.**
   - Lost fumbles sit on the wrong teammate in two games (TB Week 8, WAS Week 9).
   - 72 listed players have no Sleeper line and show a share of our number (7.6 for Kyle McCord).
   - Travis Hunter counts as 0 in lineups.
   - Behren Morton shows as a number.
   - Five players' Proj sits a tenth of a point outside its own range, all under 1.5 points.
   - Six players worth 2,000+ and inside the dynasty count get no tag at all, because FantasyCalc gives them a redraft value of 0 and they aren't on IR (Drake Maye, Kenyon Sadiq, Tyler Shough, Bucky Irving, Eli Raridon, Eli Stowers).
8. **Words that don't match the rule.**
   - "Or a hit season already" backs a rebuilder BUY in NFL Years 1-3 only. Jordan Addison is in Year 4, hit in 2024 and reads SELL.
   - "On IR" also counts a fantasy team's IR slot: Drake Maye is SELL / BUY in League E and untagged in the other five.
   - The 6-point scale takes 4 points off an interception.
   - METHODS doesn't say that the Year 2-3 fit pools every team game, or name the Year 2 update's inputs.
   - NUMBERS says the TE split and RB tier inputs aren't on main. They are.

**Fixed (the owner said yes to 1, 2, 4 and 6 on Dec 22; live since Dec 23 after Gemini's pass):** NOTES, "Four fixes from a second build of the numbers". `after_fixes.py` runs items 1 to 4 and 7 of this build against that page, with my own version of the new tag rule: `out/after_fixes.txt`.
Projections (4,823 in ten scorings), kickers, League F's D/ST and all 82 lineup totals come out the same, and 41 win chances are within 0.6 of a point. What still differs differed before: ties and rounding edges in who goes in, D/ST a tenth apart where the box score and play-by-play disagree, and the
starters-one-by-one version of the win chance, which is only for the record. It shares my reading of the rules, so it shows the page does what I meant, not that the rules are right.

## Odds that don't fit the projected best season (item 11, the owner's question)

`out/tr11_mismatch.txt`. The projection is meant to be the middle outcome, so 50%+ should go with a projection at or over the mark.
- **5 of 127 rookies don't fit:** Jeremiyah Love (61%, projected 12.6 for a mark of 15), Cam Skattebo (58%, 11.5), Omarion Hampton (71%, 13.7), and two by a hair, Cam Ward (63%, 19.6 of 20) and Harold Fannin (77%, 11.8 of 12).
- **Three more 2025 rookies** don't fit because the live odds moved and the projection stayed where it was in January: Matthew Golden (99%, 8.5), Bhayshul Tuten (54%, 7.5), Emeka Egbuka (35%, 17.3).
- **Past rookies:** 30 of 739 had it, 29 the same way round as Love. Their odds said 57% and 55% hit. For backs, 8 of 10 hit and the median best season was 17.1 against 13.3 projected. So for backs the odds were nearer; the projection runs low. Ten players is thin.

## What I changed in my own code after the first comparison

- **Projections:** no Sleeper line = 0 from Sleeper; the "NA" status isn't zeroed; the 6-point scale at -4 an interception.
- **Our own number and the ranges** (`weekly.py`, second version): the builder's windows, its fill for missing expected points, who counts as a teammate out, its early stopping; ranges centered on the shown number.
- **Lineups and win chances:** each player rounded to one decimal before adding up; percents and words from the rounded numbers; kicker status from the raw feed.
- **Kickers and D/ST:** the league-average total is every team's last six posted lines, coming games included; lines from `data/lines.json`; a game without a kick counts.
- **Schedule Edge:** fullbacks out of the backs; all lost fumbles; 50+ yard touchdowns from play-by-play.
- **Blend:** players FantasyCalc prices the same share the middle of their ranks' KTC values.
- **Tags:** three misreadings (a gap beyond the starter count still counts; players on IR keep their dynasty place; the league's IR slot counts as IR).
- **Seasons:** a game is any line in the weekly stats file.
- **Year 2-3 odds** (`tr11_y2.py`, second version): one fit for all team games, and the builder's inputs for the Year 2 update.

## Where I'd look hardest for my own error

1. **Shared definitions.** After the alignment above, a wrong definition would pass on both sides. The first-run column is the independent evidence.
2. **`proj.json`'s correction points and the prospect odds are taken as given** in the "written rule" part of item 1 and in item 11.
3. **The pairings.** Sleeper hadn't posted Week 16. I worked out Leagues C, E and F from Week 15's scores; A, B and D use made-up pairs, which tests the arithmetic only. The Title odds "after" rests on the same brackets.
4. **My causes for the misses.** The 0.02 to 0.30 effect of the team codes comes from refitting my own copy, not the live builder. The noise in item 6 is my estimate from a handful of refits.
5. **The Out-tag rule is untested.** The feed isn't kept with its tags, so nobody can say how often Sleeper's return date was right.
6. **It's Claude checking Claude.** Same library and settings for the fitted parts.

## Run it

    export SB_RAW=... SB_PRIV=... SB_TWCSS=...          # see common.py; SB_PRIV holds league data and never goes in the repo
    bash fetch.sh && python3 fetch_sleeper.py           # raw files
    python3 read_page.py setup                          # then proj, edge, match, title, chart, sells, rookies (Chrome; a server on the repo)
    for f in ss1_proj ss3_lineups ss4_kdst ss5_edge ss6_ranges ss7_win tr8_blend tr9_tags tr10_sell tr11_y2 tr11_mismatch tr12_picks ss2_spread impact_teamcodes impact_outtags; do python3 $f.py > out/$f.txt; done; python3 summary.py > out/summary.txt
    python3 impact_ros.py > out/impact_ros.txt          # Dec 23: the site's own rest-of-season code, a few seconds a fit
