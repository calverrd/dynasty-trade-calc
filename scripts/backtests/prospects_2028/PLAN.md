# 2028 prospect watch list: plan (filed Dec 21 2026; revisions 1–5 the same day, before any scored run)

Owner (Dec 21): add future prospects (the 2028 class) to the site. That means pulling their names, how likely
they are to hit, and how likely they are to enter the draft. Owner: "Let's push this one ahead of January. It
wouldn't effect any of our current models." Owner, same day: "You might want to look into high school recruit
grade for it." The owner also told Fable what it's for: knowing early whether a class is weak or strong.

**Revision 1** follows Fable's review 8 (Dec 21). Fable ran outcome-free checks only, so no look has been scored.
What changed:
- The class read is added, with its own test (section 1).
- The model predicts draft slot, and hits come from the hit rates already on record (section 5).
- Recruit grade uses a new form (log of national rank), with two flags in place of one.
- The joins get an id-based answer key and carry one id back through every season.
- Windows: recruit files from 2008.
- Eligibility becomes a rule, and the COVID year is separated from the NIL / portal era.
- The holdout in section 6 is fixed, and a forward test on the 2027 draft is added.

**Revision 2** follows Fable's review 8b (Dec 21). Changes:
- The class test leaves out the held-back 2026 draft.
- The class test's bar is set for the number of tests, and one target decides.
- The bar is judged on buffered held-out seasons (revision 3: neighbouring seasons out whole).
- Players too young for draft D are out of training and the board.
- The WR bucket hit rates are split by early declare.
- The bootstrap runs by snapshot season as well as by cohort.
- The veto is set at 97.5% per position.
- Each look has a pass rule.
- The recruit join gets a year window.
- A k = 1 first question comes before any class number.

**Revision 3** follows Fable's review 8c (Dec 21; owner: adopt all of it before any run). Changes:
- Held-out seasons drop their neighbouring seasons whole, rather than dropping players by outcome.
- Look 6's rule is turned the right way round.
- Looks 1–3 get Bonferroni over 12 tests.
- A player with no recruit row takes the roster class year first.
- The run prints the grade ties.

**Revision 5** (Fable reviews 8e and 9) brings the plan up to what `checks.py` does:
- All-star game rows are out of the usage table.
- Position and class year come from the NCAA rosters (2013+) for everyone.
- Years since high school is the oldest of three readings.
- A 2009 first usage season is censored.
- Junior-college recruit rows are unrated.
- The too-young check names each player rather than requiring 0.
- Rows with a blank position are out for drafted and undrafted players alike.

**Revision 4** follows Fable's review 8d (Dec 21). Changes:
- The `s + 2` buffer is removed.
- The walk-forward read trains through `s − 2` only.
- **The owner's decision (Dec 21):** Looks 1–3 are judged across the four positions together, 3 tests at a 96.7%
  range, with 20,000 draws.
- The class year takes the older of the roster and first-usage readings.

This is a lab. It doesn't touch any live model, value, tier, pick price or the Hold card. Nothing reaches the
page until the lab passes its bar (section 6), Fable has reviewed it, and Gemini has confirmed the display
(CLAUDE.md rule 7).

## 1. What the board shows

**The class read (the owner's use):**
- **Output:** for each position, the 2028 class's expected Round 1–3 picks and expected Years 1–3 hits, each with
  a 90% range. Each past class's number at the same stage (D − 2) is shown beside it.
- The range covers both fit uncertainty and outcome chance: each draw refits the model on resampled cohorts,
  then simulates each player's outcome.
- **First question (Look 6, k = 1, run before any class number):** once each player's draft slot is known, do
  class hit totals vary more than chance?
  - It's measured on settled classes 2011–2023: the spread of actual hits per class against the spread simulated
    from each player's slot-bucket rate.
  - **If there's no extra spread**, class strength is the pick count, so the Round 1–3 count test below is the one
    that decides. It runs.
  - **If there's extra spread**, that part of class strength is invisible to the slot route, whose bucket rates are
    fixed. The count test still runs (it's about picks), and Look 5, the WR cohort breakout count, becomes the
    candidate for the extra part. It's reported, not shipped, until a later pre-registered test.
  - **A "no" is weak.** If WR classes truly differ by ±30%, Look 6 sees it about 33% of the time; for RB or TE about
    19% (Fable 8c). The page reads a "no" as "can't tell", never as "classes are all alike".
- **Test, filed now:**
  - **The deciding target:** held-out (buffered, section 3) D − 2 class totals of expected Round 1–3 picks
    against each class's actual count, drafts 2015–2025. That's 11 classes; the 2026 draft is the holdout (section 3).
  - **Reported, not deciding:** expected hits against actual Years 1–3 hits, settled classes 2015–2023 (9 classes).
    Expected hits are expected picks times fixed rates, so this test reuses nearly the same predictor (Fable 8b).
  - **Pass** = a Spearman rank correlation above the cut for 5% family-wise over the four position tests. The run
    computes the cut by permutation and prints it before scoring. For scale:
    - one test at 11 classes needs about 0.52;
    - Fable's figure for eight tests (positions × both targets) is about 0.74 at 11 classes and 0.80 at 9;
    - four tests at 11 classes need about 0.68 (Fable 8c).
  - **WR's class test uses the model's class total.** Look 5 (the cohort breakout count) is reported beside it and
    can't decide the WR class read on its own, so there's still one form per test.
- **What to expect: it probably fails.** Even on draft day the site's odds barely track class totals (Fable's
  counts, classes 2011–2020: correlation WR 0.38, RB 0.20, TE 0.42, QB 0.53; none clears zero over 10 classes).
  Early-pick counts per class vary no more than chance (top-64 picks, sd WR 2.3 vs 3.0 from chance alone).
  - If it fails, the page says plainly "too early to tell this class's strength" and shows no class number.
  - It runs after JANUARY_PROCESS §5's WR rank-in-class check, which asks the same question at draft time.

**The player list (the part most likely to be usable).** For each college WR, RB, TE and QB who could be in the
2028 draft:
- **P(Round 1 in 2028), P(Rounds 2–3 in 2028), P(Day 3 in 2028).** "Drafted in 2027" and "later or never" fill
  out the rest.
- **P(Years 1–3 hit).** Each bucket's chance times that bucket's settled hit rate for the position, summed, with
  a range (section 5).
- A 90% range on each number and a plain "early read" label. Ranges will be wide; the page says so.

The board covers drafted players only. Among 2011–2024 WRs, no undrafted player ever had a 14+ season (wr_model.py).

## 2. The stage

The board is read **two seasons before the draft**. The 2028 draft follows the 2027 season, so the 2028 board uses
the 2026 season, which is just finishing. Every training row is built the same way: the snapshot season `s`, with
target draft `D = s + 2`, and only data from season `s` and earlier.
- The 2026 snapshot waits for the last 2026 game (the title game, January 2027). Until then, any draft board is
  stamped with the date of the last game it includes.
- **Hand-set:** the D − 2 stage, which is the owner's question (2028, asked in the 2026 season). NUMBERS.md gets
  its row with the code commit.

## 3. Sources and windows (rule 5: every season the data supports)

| Data | Source (free) | Seasons | Use |
|---|---|---|---|
| Player usage | sportsdataverse `espn_cfb_usage_players` (csv) | 2004, 2009+ | **the spine** (section 4); production shares |
| Player box scores | `espn_cfb_player_box` (csv) | 2004+ | games played |
| Rosters | `ncaa_mfb_rosters` (csv.gz): `player_class`, height, weight | 2013+ (heights empty before 2015) | class year, size |
| Recruiting | `cfb_recruits` (parquet → csv, section 3a) | classes **2008**–2026 | recruit rank, years since high school |
| Team talent | `cfb_team_talent` (parquet → csv) | 2004+ | Look 2 only |
| Draft | nflverse `draft_picks.csv` | 2011+ | the draft-slot label |
| Player ids | nflverse `players.csv` (`espn_id`, birth date) | all | the join answer key, the age screen |
| NFL outcomes | nflverse stats_player_week, as P-04 | settled classes | bucket hit rates; the class test |

**Windows.**
- **Draft-slot model:** snapshot seasons **2014–2023** (target drafts 2016–2025), 10 seasons.
  - **2013 is dropped (Dec 21, Fable review 10b; a data limit, not a look).** It's the first roster season, and its
    blank-position rows drop out by outcome: 268 of 269 have no later season. Blanks in 2014–2023 run 40–160 a
    season, with 15–61% having no later season. Those are printed in every run.
  - **Walk-forward** test seasons are 2020–2023: five seasons behind, plus the one-season lag.
  - **Holdout:** the 2024 snapshot (2026 draft) is held back as the unseen confirmation season, scored once with
    the model frozen.
- **Bucket hit rates:** settled classes 2011–2023 now. 2024 settles after Week 18 (the January runs set
  `lcs = 2026`, p04 step 2) and is held back as the hit confirmation class.
- **Recruit looks:** coverage by name is 90% of drafted skill players from the 2013 draft on (with the 2008–2009
  files), 56% in 2012 and below that earlier. So recruit looks use drafts 2013+, a data limit. The draft-slot
  model's window (2015+) is inside it.
- **Plain leave-one-season-out leaks** (Fable 8b). A held-out season's player often appears in the next season's
  training rows, and that row's label ("drafted a year early", or still in college) gives away the held-out
  outcome.
- **Dropping only the held-out season's players doesn't work either** (Fable 8c): it deletes rows by outcome. Anyone
  drafted in the prior season's target year played in the held-out season, so the season before would keep no
  drafted players at all.
- **Every bar in sections 1, 5 and 6 is judged on buffered folds:** for held-out snapshot season `s`, seasons
  `s − 1` and `s + 1` are left out of training whole.
  - `s − 1`'s labels reach the `s + 1` draft.
  - A player's row in `s + 1` shows he wasn't drafted in the `s + 1` draft.
  - `s − 2`'s labels end at the `s` draft, before the held-out outcomes.
  - `s + 2`'s labels are the `s + 3` and `s + 4` drafts, which share no draft with the held-out labels, and the model
    sees a row's inputs and label, not who the player is. Revision 3 left it out too; Fable 8d: over-cautious, at
    about 10% of the training data.
  - All 11 seasons (drafts 2015–2025) stay test points. Each fold prints its training seasons and their outcome mix
    (rows per bucket).
- **Walk-forward** is the second read. It trains **through `s − 2` only**: when the board for season `s` is made,
  season `s − 1`'s labels need the `s + 1` draft, which hasn't happened (Fable 8d). That's how the real board works:
  the 2028 board (the 2026 snapshot) learns from snapshots through 2024.
  - With five seasons behind it, the first walk-forward test is the 2019 snapshot, leaving five test drafts
    (2021–2025). A look or class read that passes on buffered folds but goes the wrong way walk-forward doesn't
  pass.
- Every printout stamps its window, its count of seasons, and its players per position (rule 2).

**3a. Parquet.** `cfb_recruits` and `cfb_team_talent` come only as parquet, which this workspace can't read.
`.github/workflows/college-csv.yml` converts them:
- It runs **on push to `swarm/dec-updates`**, touching only its own path. `workflow_dispatch` and `schedule` only
  run from the default branch, and main is paused.
- It converts recruit classes 2008–2026 and team talent 2004–2026, writes only under `data/college/`, and prints
  rows per class and the column list.
- It's the same step January's test 5 needs. The owner approves it with a typed push.

## 4. Joins (rule 3)

**The spine is the ESPN usage table.** Every player in training and on the board hangs from an ESPN `player_id`
with a usage row in season `s`.
- Players with no usage row at D − 2 are out of both training and the board. That's a known gap: 253 of 260
  Round 1–3 skill picks in 2019–2026 had a usage row at D − 2 (QB 95%, RB 100%, TE 94%, WR 98%; Fable's count).
  The run reprints it.
- This replaces revision 0's "production 0 with a flag" fix, which put players with no ESPN id on the board.

**ESPN ↔ draft pick:**
1. **The id link where it exists.** nflverse `players.csv` `espn_id` equals the usage `player_id` for recent
   classes: 257 of 260 Round 1–3 picks link in drafts 2019–2026, 97.6% of Rounds 4–7. It covers 30% of 2017
   picks, 72% of 2018, and 0–4% for 2016 and earlier (an older ESPN id family).
2. **Elsewhere, the name join:** production `norm()` (wr_model.py L37) + college + a draft within five years of
   his first usage season, settling same-name collisions on the most yards.
   - The college needs a crosswalk between nflverse's names and ESPN's. It's kept as a reviewed csv.
3. **Match once per player, then carry the id back.** The pick is matched to his last college season, D − 1. His
   ESPN id then labels every earlier season, including at another school. 16% of 2024 and 32% of 2026 drafted
   skill players changed schools between D − 2 and D − 1. A season-by-season name + college match would label
   them "not drafted".

**ESPN ↔ recruit:** the recruit file's `team_id` is ESPN's team id, the same key as usage `pos_team_id`. The join
is `norm()` name + `team_id` of his first usage season + a recruit class from two seasons before his first usage
season up to that season. The year window keeps two same-name players at one school, years apart, from colliding.
Transfers and JUCO players fall back to name + the same class window at any team, through a printed list.
- **Duplicates:** 2,625 recruit ids appear in two class files (JUCO, re-signed). **The earliest class sets years
  since high school.**

**ESPN ↔ roster:** name + team + season, for class year and size only.

**Outcome-free checks before any scoring:**
- **The answer key:** on drafts 2019–2026, the name join must reproduce the id link for 98%+ of players. Fable
  measured 617 of 623 (99.0%). All 6 misses were nicknames, and none matched the wrong player. The run
  reprints this with our code.
- **Every** Round 1–3 skill pick with no match is named, with the reason.
- The match rate per join, per season, per position, with Rounds 4–7 printed separately.
- **The age screen:** age at Sept 1 of the recruit class year, from the nflverse birth date (Fable: median 18.68,
  n = 991; 5.5% outside 17.5–19.6). Rows outside 17.5–19.6 are printed and read: wrong matches, reclassified
  players or JUCOs.
- 50 random recruit matches read by hand.

## 5. Models and looks

All fits are L2 logistic or multinomial, **C = 0.3**. That's reused from y2_model.py: NUMBERS.md N22 has no
comparison on record, so C goes on the rework list for this lab. It's fixed before scoring and not tuned.

**Grading** is buffered leave-one-season-out, with walk-forward as the second read (section 3). **Bootstrap
draws run two ways, and each range uses the wider:**
- by recruit-class cohort, since the timing data has several rows per player;
- by snapshot season, since how many receivers go early in one draft is a shock shared by the whole season
  (Fable 8b).

**The draft-slot model (the core).** One multinomial per position for each player-season at D − 2. The outcomes:
- drafted in D − 1;
- Round 1 in D;
- Rounds 2–3 in D;
- Day 3 in D;
- not drafted in D.

TE pools Round 1 into Rounds 2–3 (12 TE Round 1 picks in drafts 2015–2026). Positives, drafts 2015–2026: Round 1
WR 54, QB 39, RB 18, TE 12; Rounds 2–3 WR 115, RB 57, TE 55, QB 25 (Fable's counts; the run reprints them).

- **Base inputs:**
  - the position's production share in season `s`: WR/TE receiving-yard share; RB scrimmage yards per team play;
    QB the qb_model.py rushing share and YPA. The rushing share uses qb_model.py's own form on its path without
    play-by-play sacks (0.795 × his rushing yards per game ÷ his team's + 0.079), in every season, so the scale
    is the same throughout; the sack files are about 0.5 GB a season. qb_model.py itself fits on rushing share only,
    so YPA is this plan's filed input, not a copy of the live model's. All-star games are dropped from the box
    scores first;
  - college years used (below);
  - a transfer flag (he played for another team in an earlier season).
- **Eligibility is a rule, not a fit:**
  - A player under three years out of high school at D (`D − recruit class < 3`, a true freshman in the snapshot
    season) can't be drafted in D either. He's out of training and off this board; he belongs on the next one.
  - A player three years out at D but not at D − 1 gets 0 for "drafted in D − 1", and the other buckets are
    renormalized.
  - **Years since high school, for every player, is the oldest of three readings** (revision 5, Fable 8e):
    - the recruit class;
    - the roster's class year (Fr. = 1, So. = 2, Jr. = 3, Sr. = 4, in that season);
    - his first usage season, as recruit class = first usage season. A first usage season of 2009 is left-censored
      (the usage files jump from 2004 to 2009) and isn't a reading.
    - Each reading can only run late: a JUCO signee's recruit row is his transfer class, the roster lists a redshirt
      sophomore as "So.", and the first usage season is late for anyone who sat. So the oldest is the tightest, and
      only a wrong name match can push it too old.
    - **Birth date is a check only, never the rule:** it exists only for drafted players, so using it would leak the
      outcome.
    - **The too-young check:** players drafted in D whom the rule calls too young are **each named with the reason**.
      It can't be 0: Dion Lewis did a prep-school year.
      - Dec 21 run: 20 in all, 4 in drafts 2015–2026 (two JUCO players with no roster match, Marquise Brown, and
        Andrew Ogletree from Division II). The rest are 2011–2013 drafts with no roster file.
    - **Roster matches (Fable 9b):** a team-name crosswalk (ESPN → roster, out/roster_team_crosswalk.csv) turns most
      name-only matches into team matches: 95.0% of 2013+ rows now match by team, 0.2% by name only.
      - **Only team matches feed the oldest rule;** name-only matches give position only, flagged. Name-only matches
        had erred old about twice as often.
      - The run prints how often the roster reading is 2+ years older than both other readings, and what the birth
        date says about those (a check only).
      - Dec 21: 42 of 987 team-matched picks. For 15 of them the birth date puts the age above the screen, which
        means the implied high-school class is too recent: those readings are **late**, not early.
        - Example: Carson Wentz redshirted, and with no recruit row to correct it, the roster reads him one year late.
        - So there's no evidence that roster labels run early. "Each reading can only run late" still stands (Fable
          9b-3, correcting 9b-2).
      - **The rule (Fable 9b-2; kept as a harmless guard, with no observed case behind it):**
        - **With a recruit row:** the oldest of recruit class and first usage season. The roster overrides only when
          it's 2+ years older, the JUCO signal. A one-year gap is almost never real: in the prep-year cases the roster
          reads young too.
        - **With no recruit row:** the oldest of roster and first usage season, flagged.
      - **Dec 21 run:** of the 15, 13 have no recruit row and 2 are JUCO cases (Cameron Artis-Payne, John Hightower).
        Their gaps are 2 years for 12 and 3 years for 3. 11 of the 15 sit within 0.4 years above the 19.6 screen,
        where a redshirt read one year late would land. Birth date stays a check only.
      - **Under 17.5 at the recruit class:** 2, Jamaal Williams and Parris Campbell, both real.
      - The rule leaves 4 drafted too young in drafts 2015–2026, each named.
      - **Rows the rule makes impossible (Fable 9b-3).** For these 4, the rule sets the bucket that actually happened
        to 0, for example "drafted a year early" for Jaelen Strong in 2015, so log loss on that row is undefined.
        - Such rows are **dropped from training and scoring, counted and named** in every run.
        - The run fails if any row it scores has a probability of 0 on its own outcome.
      - **Page guard:** a 1.5% label error won't move a scored look, but it could put a 2029-eligible freshman on the
        2028 list. Before anything is shown, the class year of the top 30 names is read by hand.
  - **Junior-college recruit rows are unrated for Look 1.** Where another reading is 2+ years older than the recruit
    class, the grade is on a JUCO scale, not the high-school one (18 drafted players, Dec 21).
- ~~**The COVID year is a rule too:** players enrolled by 2020 got 2020 free; college years used = years since high
  school − 1.~~ **Removed Dec 21 (Fable review 10; Look 7, a correction).** The draft clock runs on years since high
  school, which COVID didn't change, and few Round 1–3 players took the extra year. The subtraction put 2020–2021
  sophomores below any value in training and inflated the 2022–2023 draft counts. Years used = years since high
  school at `s`, with no adjustment.
- **The RB production measure, filed:** scrimmage yards ÷ the team's rush + receiving yards. It matches the WR and TE
  form, and it isn't swapped for "per team play" later; that would be a second form (Fable review 10).
- **The 2020 season:** a production season needs half the team's games, not 6 games, since only 112 teams had a
  player with 6+ games against 130 in 2019. Other seasons keep wr_model.py's 6 games (N52).

**Hit odds from slot:** P(hit) = the sum over buckets of P(bucket in D) × that bucket's settled Years 1–3 hit rate
for the position, from classes 2011–2023 (TE: Rounds 1–3 pooled). The bucket rates carry their own bootstrap range.
- **WR bucket rates are split by early declare** (three years out at D). The live WR model uses early declare on
  top of pick, and its effect was +1.33 in 2011–19 (JANUARY_PROCESS §10). A 2028 Round 1 WR who's three years out
  is an early declare by definition, so a pooled rate would understate him and overstate older players.
  - RB, TE and QB keep one rate per bucket: their early-declare term isn't shipped (it's jan_ideas_lab test 2). Look
    4 checks the rest.
- **The assumption, printed with the board:** once the slot is known, the college inputs add nothing to hit
  odds. January's test 5 checks this for recruit grade at draft time; Look 4 below checks it for everything here.

**Recruit grade, one form (the owner's idea):**
- The log of national rank within the recruit class, across all positions. It doesn't depend on how many
  low-rated rows a class lists, and it sidesteps the 4,692 ATH rows.
- The raw scale drifts: four- and five-stars per class ran 326–404 for 2008–2018, 248–325 for 2019–2022 and
  377–489 for 2023–2026; the unrated share ran 4–7% in 2008–2013 and 20–33% in 2018–2022. `grade` is a 0–100
  blend, not a 247 integer. The log rank is used, not grade or stars.
- **Two flags:**
  - **no file** (his class is before 2008, so the data doesn't reach back);
  - **unrated** (his class is in the file but he isn't: walk-ons, JUCOs, small schools).
- Rank is a player-sorting input. It can't show class strength, because every class has a rank 1 to N. Class
  strength can only show in absolute counts (Look 5).

**Looks** (this is its own dataset, cap 8 for 2027; each goes in REGISTER.md before it's scored):

| # | Look | Model | When |
|---|---|---|---|
| 1 | Recruit log national rank + the two flags | draft slot | now: no label shared with test 5 |
| 2 | Team talent percentile. It's the only term that addresses a share earned at a lower level before a transfer | draft slot | now |
| 3 | NIL / portal term: one indicator for snapshots 2021+, with COVID already handled by rule | draft slot | now |
| 4 | Direct hit model, college inputs (recruit rank included) → Years 1–3 hit, as the challenger to the slot route | hit | after jan_ideas_lab test 5, and only with a free slot on that dataset's cap too (below) |
| 5 | WR cohort breakout count: second-year WRs with 20%+ of team receiving yards in 6+ games (half the team's games in 2020), reported beside the WR class test | class test | now |
| 6 | Do class hit totals vary more than chance once slots are known? (section 1) | class question | now, first |

6 looks used, 2 unused.

- **Recruit rank** is computed from `grade`: there's no rank column in the file (Dec 21). Within each recruit
  class, across all positions, by grade from highest; ties share their average rank. A missing grade means
  unrated.
  - The run prints each class's count of distinct grades and its largest tie. If thousands share one grade, the rank
    carries little below the top, and the printout says so before Look 1 is scored.
- **Pass rule for Looks 1–3 (the owner's choice, Dec 21):** each look is judged **once across the four positions
  together**, on the buffered held-out multinomial log loss of the draft-slot model with the look against without
  it, summed over positions.
  - **The range:** the wider of the two bootstraps, Bonferroni over 3 tests (5% one-sided ÷ 3 = 1.67% each), so a
    96.7% two-sided range must clear zero.
  - **Why not per position:** 12 tests would need a 99.2% range (90% is a 5% one-sided test; Fable 8d), and with 11
    seasons only 11 of 11 could pass.
  - **The catch:** a look can't pass at one position alone. Results still print by position.
  - **Draws:** 20,000, so the tail bound is placed by enough draws; 3,000 put a 99% bound on about a dozen.
  - Looks are added in order (1, then 2, then 3), each against the model with the earlier passes.
- **Section 6's bar applies to the final draft-slot model:** the base plus the looks that passed.
- **Look 4 uses the prospect hit labels**, so it counts on that dataset's cap as well. jan_ideas_lab's eight 2027
  looks already fill it. Look 4 runs in 2027 only if one of those conditional tests (8a, 8b) doesn't run;
  otherwise it waits for 2028.

**Baselines every model must beat (not looks):**
- the position base rate;
- production only;
- stars only, by log national rank alone: the draft-slot version can run now, while the hit version shares
  test 5's label and waits for it.

## 6. The bar to reach the page

1. **Held-out log loss:** the draft-slot model beats all three baselines at that position. The 3,000-draw 90%
   cohort bootstrap range of the difference must clear zero.
2. **Calibration:** held-out bucket rates by decile agree within the bootstrap range, with the top decile checked
   on its own.
3. **Confirmation, scored once with the model frozen:**
   - the 2024 snapshot against the 2026 draft;
   - after Week 18, the bucket hit rates on the 2024 class.
   - **A miss**, defined now: that season's log loss is worse than the base rate's at that position, or a
     position's actual Round 1–3 count falls outside the class total's **97.5%** range. At 90%, a perfect model
     would veto at least one of four positions 34% of the time (Fable 8b); at 97.5%, about 10%. A miss keeps that
     position off the page until a fix is pre-registered. One class can only veto: it never tunes or promotes
     anything.
4. **Forward test (January):** freeze a board from the 2025 season (target: the 2027 draft) before the April 2027
   draft. The draft grades its slot calls on players no fit has seen. This is reported on the page's method note
   when the board ships.
5. **The class read** shows only if its section 1 test passes. The player list can ship without it.
6. Fable reviews the join checks, the scored results and the confirmation; Gemini audits the page (rule 7).

If a position fails, the board leaves it out and says why, rather than showing a weak number.

## 7. Display (only after section 6)

- A "2028 watch list" section on the prospects page, apart from the 2027 board (built Dec 21, prospects.html; data
  data/prospects-2028.json from `lab.py --export-page`). It sorts by the chance of going in Rounds 1–3 of the 2028
  draft and shows:
  - that chance and the chance of being drafted in 2027;
  - school, year in college and recruit stars;
  - the tier.
  Draft odds only. P(hit) is added after January's Years 1–3 labels, as a derived number. WR / RB / TE only: QB stays
  off until after the April forward test (Fable review 10f).
- **The look-back** (Fable 10f): each past draft's top 12 WR / RB / TE two seasons out, with what happened:
  - 2016–2025 are the lab's held-out odds, labelled "replayed";
  - 2026 is the frozen holdout;
  - 2027 is the frozen forward board, with results after April.
- The class read sits at the top if it passed; otherwise the "too early to tell" line goes there.
- Coarse tiers only (watch / maybe / longshot), on P(Rounds 1–3 in 2028): 25%+ / 10–25% / under 10%. They were set
  Dec 21 from the odds scale alone, before the 2028 board was built (section 8).
- **What the page says (Fable review 10e):**
  - **The number:** his chance of going in Rounds 1–3 of the 2028 draft. Not a hit chance, and not a talent ranking.
  - **How good it is, from the tested rates** (Fable review 10e-2; out/top_end.txt, every past player held out
    2014–2023 plus the frozen 2024 holdout):
    - WR / RB / TE at 50%+: 21 of 30 went in Rounds 1–3 (70%, against 64% predicted);
    - WR / RB / TE at 25–50%: 33 of 85 (39%, against 33% predicted);
    - QB at 50%+: 2 of 4 (predicted 71%);
    - QB at 25–50%: 4 of 19 (21%, against 35% predicted).
    The page states the watch tier's tested rate by position group, not a single figure. QB's top end runs high on
    few players, and the page says so.
  - **"Drafted in 2027"** is shown beside it, so juniors expected to leave early don't look weak.
  - **The receiver caveat:** it has under-counted early receivers in each of the last five drafts.
  - **Class strength:** "too early to tell". **No position totals** (expected Round 1–3 picks by position) appear on
    the page: they're a class-strength read, and that test failed (Fable review 10e-2).
  - **The data stamp:** the date of the last game included.
- **The page shows the frozen model** (out/frozen_model.json), never a refit with 2024 added, because the forward test
  grades that model.
- Feeds no other part of the site: no trade values, pick values, Hold card or team grades. Draft-day odds can't
  yet tell class totals apart, so nothing two years out moves a pick's price.
- Refreshed yearly after the title game. In-season refreshes only move production, and the page says which week
  it includes.

## 8. Hand-set numbers to document (NUMBERS.md rows go with the code commit, rule 6)

| Number | Source on record |
|---|---|
| the D − 2 stage | the owner's question |
| C = 0.3 | reused, N22, no comparison: rework list |
| walk-forward from the sixth season (the second read) | P-04's five classes behind it |
| the five-year window in the pick join | no source |
| the two-year fallback in the recruit join | no source |
| the 98% answer-key bar | Fable review 8 |
| the 17.5–19.6 age screen | Fable review 8 |
| eligibility at three years out | NFL rule (outside fact) |
| the COVID year, enrolled by 2020 | NCAA rule (outside fact) |
| half the team's games in 2020 | Fable review 8; 6 of 12 games elsewhere |
| 6 games elsewhere | N52, reused |
| the 2021 NIL / portal line | NCAA rule changes (outside fact) |
| the TE bucket pooling | 12 positives |
| the 20%+ share in Look 5 | wr_model.py's breakout rule, reused |
| watch / maybe / longshot lines: P(Rounds 1–3 in 2028) of 25%+ / 10–25% / under 10% | set Dec 21 from the odds scale alone, before any 2028 board was built or any name seen (they weren't set before the scored run, as this plan said they would be: Fable review 10e). No source beyond round numbers under the model's top odds (about 30%) |
| 5% family-wise over 4 class tests | Fable review 8b (the multiplicity point) |
| 97.5% veto range per position | Fable review 8b |
| the recruit-class window (first usage season − 2 to first usage season) | no source |
| no recruit row: roster class year, else first usage season | Fable review 8c; the fallback has no source (no redshirt assumed) |
| buffered folds (s − 1 and s + 1 out) | Fable reviews 8c and 8d; the label reach of each neighbour |
| walk-forward trains through s − 2 | Fable review 8d (real-use timing) |
| Looks 1–3 judged across positions, 3 tests, 96.7% range | the owner's choice, Dec 21 (Fable review 8d's option) |
| 20,000 bootstrap draws for the look bars | Fable review 8d |
| 3,000 draws and 90% | p04, reused |

## 8b. Before the freeze (Dec 21, Fable review 10c): the 11 unrated receivers
The 11 unrated Round 1–3 receivers in the 2022–2023 snapshots (3.7 expected against 11 actual) are **not a join
bug**. Each has a recruit row at his first school, but the source file has no grade and no stars for it:
- Ricky Pearsall, Arizona State 2019;
- Keon Coleman, Michigan State 2021;
- Ja'Lynn Polk, Texas Tech 2020;
- Adonai Mitchell, Georgia 2021;
- Jermaine Burton, Georgia 2020;
- Matthew Golden, Houston 2022;
- Jayden Higgins, Eastern Kentucky 2021;
- Tre Harris, Louisiana Tech 2020;
- Jack Bech, LSU 2021;
- Travis Hunter, Jackson State 2022.

Isaac TeSlaa has no row at all (he came from Division II). No source row has stars without a grade, and the blank
share is 20–33% for the 2018–2022 classes. So "unrated" in those classes partly means "the source dropped the
grade", and real recruits sit in it. Nothing changes before the freeze: no free source here fills the gap. The flag
stays as filed, and the drift stays a watch item. The holdout (the 2024 snapshot) has the same exposure.

## 9. Where I'd look hardest for my own error

- **The name join before 2019.** The id answer key only exists for drafts 2019–2026, which are newer and have more
  transfers. Older classes have fewer transfers but ESPN ids from an older family, so a name join that was 99%
  right on 2019–2026 could be worse there with no way to see it. Guard: the Round 1–3 list for every draft, read
  by name, and the Rounds 4–7 match rate by draft year. A drop in the older years is the warning.
- **The carry-back depends on ESPN keeping one id per player.** It does across transfers in the samples. But the
  2014–2016 negative ids (1–4% of usage rows, Fable's range check) might be placeholder rows for the same player.
  If they are, a player's D − 2 season could sit under a different id than his D − 1 season. Guard: count drafted
  players whose D − 2 row is missing while a same-name negative-id row exists.
- **Bucket hit rates assume the slot carries everything.** For a player whose slot is uncertain, that's fine. For
  the board's top names, a recruit-and-production profile might hit more often than his slot's average. Look 4 is
  the test. Until it runs, the board labels P(hit) as "from draft-slot odds".
- **The class test has 11 points.** A pass at that size can be luck, even past the family-wise cut. The filed rule
  is one deciding test per position (Round 1–3 count), with no second form tried after a fail, and the result is
  reported either way. Look 6 decides what happens alongside it, not whether it runs.
- **"No recruit row" and no roster row.** Then the class comes from the first usage season. A redshirt looks a year
  younger than he is, so he's eligible a year earlier than the rule thinks. The flag and the drafted-too-young
  check are the guard.
- **The transfer era sits inside the holdout.** The 2024 snapshot (2026 draft, 32% movers) looks least like
  training (2015–2021 drafts: 1–6% movers). A miss there may be the era, not the model. The rule above still
  vetoes it. The forward test on 2027 is the second read.
- **Survivorship.** Training and the board use the same rule (a usage row at D − 2), so the populations match. A
  rarely used freshman with a high recruit rank isn't on the board, and the page says so.
- **Team talent leakage.** A later recomputed `talent_composite` that adds transfers would leak. The workflow's
  row counts are compared with a second pull.
- **Small counts.** TE Round 1 (12) is pooled. QB Rounds 2–3 (25) is thin. QB is shown only if its draft-slot fit
  passes section 6 on its own.
