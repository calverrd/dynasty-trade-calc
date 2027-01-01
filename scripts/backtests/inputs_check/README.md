# Is what goes into the 2.0 prospect odds true?

Dec 31 2026. The owner, Dec 30: "Those are the kinds of things we need to be catching. There are a lot of things that I don't know of they are actually accurate." So every input was held against a second source. `check.py` does it again (its first lines say what it needs). No player's result is read.

| Input | Used by | Against | What it found |
|---|---|---|---|
| Pick | all four | the player-id table, 1,081 backs, receivers and tight ends and 182 quarterbacks | all the same |
| Running backs' share of catches | RB | worked out again from the college box scores (245 men of 2011-2022), and those against the play-by-play | true. 208 the same, two three points or more apart (Chris Evans, Demetric Felton). The two college sources agree (correlation .998) |
| Tight ends' share of yards | TE | the same, 150 men | true. One three or more apart (Ladarius Green, 22.5 against 19.4) |
| Weight | TE | the Combine archive, 519 men of 2011-2019 | three 8 or more pounds apart |
| Early breakout | WR | the lab's own count from the box scores, 518 men | 508 the same |
| **Short college career** | WR | the lab's own count of seasons, 550 men | **93 wrong. Mended in January: the odds get better (J107, `short_career/`)** |
| **No Combine forty** | RB | the Combine archive, 189 Day 3 backs | **13 wrong. Mended in January: it changes next to nothing (J108, `forty_flag/`)** |
| Birthday | WR (under 21 and a half; breakout age) | the player-id table and Sleeper, 1,267 men | 11 wrong. **None of them changes an input**; the age shown is off by one month to a year |
| Quarterbacks' rushing share (added later on Dec 31) | QB | worked out again from the play-by-play's own player totals (141 of the 150 of 2011-2023), which leave sacks out themselves | true. The two go together .987; 107 within two points, 20 three or more apart, nearly all of them non-runners whose games without a carry the second source doesn't count. One is far off: Tom Savage, -2.2 against 8.7 (2014, pick 135). No other is 7 or more apart |

**Blank where there is a number:** five backs have no share of catches in our file though the college data has one: LaMichael James 8.4%, Kenneth Gainwell 18.1%, Dan Herron 11.9%, Brandon Wilson 2.0%, Matthew Dayes 12.2%. The model fills a blank with the middle back's. Worth filling in January; Gainwell sat out his last year, which is why his is blank.

**Eight quarterbacks have no rushing share,** all from schools below the top level, which the college files don't cover: Jimmy Garoppolo, Carson Wentz, Kyle Lauletta, Easton Stick, Trey Lance, Chris Oladokun, B.J. Coleman, Brad Sorensen (and Tommy Mellott of 2025). The model gives each the middle passer's. Stick and Lance ran a great deal, so for them that is wrong and not just blank. Their schools' season totals would fill it: **Found and read on Jan 1 2027 (J155, `small_school_qbs/`): filled the same day on the owner's word (`mended.RUSH_SHARE`).** The real shares make the odds worse by 0.0027 (the rule allows 0.0010), nearly all of it one man, Lance (55% to 71% at 20+).

**Birthdays to override in January** (the player-id table and Sleeper agree with each other and not with ours). Austin Pettis is the least sure.

| | Ours | Right |
|---|---|---|
| Austin Pettis | 1988-02-08 | 1988-05-07 |
| Bhayshul Tuten | 2002-02-14 | 2003-02-14 |
| Malcolm Mitchell | 1992-07-20 | 1993-07-20 |
| Gabe Davis | 1999-03-01 | 1999-04-01 |
| Clayton Thorson | 1995-06-15 | 1995-12-25 |
| Kendrick Law | 2004-06-13 | 2003-06-13 |
| Josh Cuevas | 2002-09-25 | 2003-09-15 |
| Malik Washington | 2000-10-20 | 2001-01-04 |
| Tyler Badie | 1999-02-07 | 2000-02-07 |
| CJ Williams | 2002-10-23 | 2003-10-23 |
| Austin Proehl | 1995-10-11 | 1996-06-17 |

**Forties of 2011 and 2012 are another time than the archive's** for 70 men (ours are about a tenth faster: hand times, by the look of it). No live odds read the time itself, only whether there is one; a lab that does should leave those two classes out or say so.

## The class of 2027
Its shares were held against this season's play-by-play: backs and tight ends agree once the games a man missed are allowed for. Two things to mend in January:
- **Nicknames.** `rec_share_current` and `te_yard_share` (scripts/predraft/rbte_model.py) look a man up under our spelling only, so one listed by another name in the college files gets no share and is filled with the middle back's. Four backs: Daylan "Hollywood" Smothers (181st on the board; 9.1% by the model's own rule, his six games at Texas), and three not on it, Tre (Quintrevion) Wisner, Matt (Matthew) Fuller and Cam (Camryn) Edwards. Try `sync_boards.ALIAS` both ways, and add these.
- **Receivers' short career** is still the site's count for this class (`short_career/PLAN.md`, last section).

Everyone ranked on the board (81) is in the college files and played this season but one: Brendan Sorsby (101st), last seen at Cincinnati in 2025. Nobody ranked is too young for the draft.
**"Short career" isn't "left early".** Counted right, 216 of 414 receivers of 2011-2023 have one, and 49 of those were five or more years out of high school: men who came up from a lower division, sat out, or were hurt. On this year's board Cooper Barkate, Chris Marshall and Braden Pegan are three. The model was taught on such men too, so its odds aren't fooled, but the words have to say seasons, not "early": "three seasons or fewer at the top level with a catch or a carry, or under 21 and a half".

## The result itself: what is a game? (`label.py`)
The owner settled this on Dec 21: a back, receiver or tight end has played when he had an offensive snap, with or without a stat line. JANUARY_PROCESS section 1 has it, for the labels of the old models. **It never reached the 2.0 plan:** both 2.0 models still count a game when he has a stat line, so a game on the field without a touch is left out of his average, and a tackle on a kick counts as one.
- **No hit changes at the marks the pages lead with**, for either model: receivers and backs at 14+, tight ends at 12+ (classes 2011-2023, Years 1-3; 2011-2022, Years 2-4). The average itself moves by half a point or more for 64 of 411 receivers, 26 of 283 backs and 59 of 183 tight ends, nearly all of them far below the marks. At the low marks (6 to 10) up to 7 change at a position.
- The Rookies 2.0 model's own strength-of-evidence count already takes in every game he was fit for, so its inputs aren't fooled.
- **What a reader sees is off, though.** The Rookies 2.0 page prints points a game by the stat-line rule, the Stats tab and the player card by the snap rule. Of this season's rookies, 8 of 26 receivers, 12 of 16 tight ends and 1 of 11 backs differ by 0.3 or more (Reggie Virgil 9.5 against 5.2, Eli Raridon 8.7 against 7.5).
- **January:** one rule for both, the owner's, in the same rebuild (JANUARY_PLAN step 5). 2011 and 2012 have no snap counts here and keep the stat line.

## Where I'd look hardest for my own error
1. Two sources can share a parent. The id table and Sleeper may take birthdays from the same place; the college box scores and the play-by-play are both ESPN's. So "true" here means the counting is right, not that ESPN is.
2. Matching is by name and class. 20 backs and 18 tight ends weren't found in the college files (small schools, other spellings) and weren't checked.
3. Early breakout and short career were held against this repo's own second count, by the same hands. Fable reads J107.

## Ages and names on the site (Dec 31)

The page reads a man's age from KeepTradeCut and joins `ppg.json` to him by name. Both checked for all 464 players KeepTradeCut priced on
Dec 30 (`ages.py`, `who.mjs`).

- **Ages hold.** 449 agree with nflverse and Sleeper to about six weeks. For the other 15 the sources disagree with each other, and
  KeepTradeCut's age matches at least one of them every time. None of the 15 crosses a line that sets a flag (the backs' 27 and 28, the
  receivers' 29 and 31, the tight ends' 31 and 32) with 12+ points a game. Nothing to mend.
- **Names hold.** No two players in the 2025 and 2026 files share a name once it is cleaned the page's way, and nobody is joined to
  another man's points.
- **`ppg.json` counts a game by its stat line, the player card by the snap** (the owner's rule of Dec 21). 98 of the 464 have another
  number of games there. Among the 85 men at 12+ points this season, where the number is used, one moves by more than 0.2: Ollie Gordon
  II, 12.0 against 11.0. The next-year table and formula were counted the same way as `ppg.json`, so they fit it. To bring in line when those are
  rebuilt in the spring; no change before.

## Kickers, defenses, points allowed and the schedule (Dec 31)

Against Sleeper's own weekly lines for kickers and defenses, 2018-2026 (2026 to Week 15): 4,703 kicker games and 4,704 defense games.

| What | Different | Why |
|---|---|---|
| Kickers: made field goals by length, yards, extra points | 21 of 4,703 | Mostly a yard, or a man who kicked for one play |
| Kickers: misses | 205 (67 of them extra points) | Sleeper books some blocked kicks another way; ours follow the play-by-play |
| Defenses: sacks, interceptions, yards, blocks, safeties, touchdowns | 35 of 4,704 | A play scored one way by one source and the other way by the other |
| Defenses: fumbles forced and recovered | 209, 127 of them in 2018 and 2019 | Fumbles on special teams, which Sleeper counted with the defense in those years |
| Defenses: points allowed | 203; none in 2026 | 2018-2020: Sleeper charged the points the other defense scored, ours don't. 2024-2025: ours still charge a safety (2 points, 26 games). `build_stats.py` has had that right since `kdst_v2/audit_scores.py`; the past files get it in January's rebuild (JANUARY_PLAN step 4.5) |
| Points allowed by position (Schedule Edge), PPR, 2024-2026 | 94 to 100% of 1,536 games within 0.2 points at each position, no average gap over 0.1 | The big ones are men whose position differs: a two-way player Sleeper books as a cornerback, a few fullbacks |

The 2026 schedule against nflverse's: 272 games, the same teams and kickoffs, no score different; stadiums, cities and roofs right for all 38, with the overseas games in the open air as they are (the lines file says "dome" for three of them; the weather goes by the stadium).
**Nothing to mend.** Sleeper's file is another company's, but both start from the league's own book, so a mistake in the book itself wouldn't show.
