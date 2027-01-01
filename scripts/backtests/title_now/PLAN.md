# J163: title odds once the playoffs are on

Filed Jan 1 2027 with its code, before any number here was worked out.

**Why.** When the regular season is over both sites show each team's chance to win the title. The dynasty page says "title odds can't be tested on this few champions, so read them loosely": that was the owner's ten league seasons. Finished public leagues have thousands.
The two pages also work it out differently, and they are about to become one site:
- **D, the dynasty page**: this week's games by the win chance tested on 1,225 games; the rounds after by the older blend of points so far and lineup value.
- **E, the redraft page**: this week's games by its own win chance (34,378 games); the rounds after by each team's projected lineup.
- **X**: the strengths both pages use for the playoff odds from Week 4 on (J143, J149), which neither uses here.
- **C**: a coin for every game, byes counted.

J159 and J161 found the title chances before the playoffs too sure of the favorites. The later rounds here may have the same fault.

## Part 1: a look, nothing decided (this commit)
**Leagues:** the ones J159 and J161 read already (981, 1,484 and 1,225 finished seasons, 2021 to 2025, public Sleeper dynasty leagues). Their champions are known, so this can only point at a form, never pass one.
Kept: one-week rounds, playoffs from Week 15 (the rest-of-season points exist at Week 14's end), and the rule's field and byes the real ones.
**Moment:** the eve of the playoffs, rosters as they were in Week 14. This week's points: Sleeper's own projections for Week 15. Later rounds: our rest-of-season points as of Week 14. Kickers and defenses are left out.
**Read:** Brier score and log loss against the champion for D, E, X, C and for X and E with the later rounds' edge cut (x 0.8 to 0); bands; each season left out in turn.

## Part 1, read (`out/look.txt`, Jan 1 2027)
3,381 league seasons, 21,151 teams in the playoffs. Brier score: a coin 0.12854, D 0.12376, E 0.12473, X 0.12354.
- Both pages beat a coin, by 0.0048 and 0.0038.
- **Their big favorites ran high.** D said 44, 37 won; said 56, 46 won. E said 44, 36 won; said 55, 42 won. Under about 35% both ran true. It is all in the 10 to 14-team leagues without divisions (D: 44 / 36 and 56 / 44); in big leagues and leagues with divisions D said 44 and 41 won, 56 and 52.
- **E is behind D**: +0.00097 [95% +0.00040, +0.00154], in four seasons of five. X and D are level (-0.00022).
- The later rounds' edge in X does best at x 0.8 over all leagues (0.6 to 0.8 leaving a season out), x 0.6 in the plain ones, x 1 in the others.
Nothing is settled by this: the leagues were read before, and the 0.8 was picked on them.

## Part 2: the test (filed Jan 1 2027, before any league of it was collected)
**The form, one:** each page keeps its own chance for this week's games. The rounds after, on both, go by X with 0.8 of the edge (N351): N on the dynasty page, Y on the redraft page. One number for every league: 0.8 is between what the two kinds picked.
**Leagues:** new finished seasons, 2021 to 2025, 10 to 14 teams, no divisions, found with another seed (163), up to 325 a season; one that is in J159's or J161's set is left out by its scores. The other kinds aren't collected again: nearly all there are were read in J158.
**Passes, for each page apart, if**
- (a) the new chances are closer than the page's own: the 90% range of the difference in the Brier score, redrawing leagues, is under 0;
- (b) they beat a coin for every game in 4 of 5 seasons;
- (c) no band of 200 or more teams is surely wrong: 4 points off or more, and the 99% range of the gap leaves 0 out.
**What follows.** A page that passes gets the form, and its words say how title odds did. A page that doesn't stays, and its words say that big favorites ran high. In leagues of the other kinds the form was behind D by 0.0003 in part 1, so they get it only as part of one formula for all; that is said where it's written down.
**Chance of a pass** (`out/power.txt`, made-up champions on the leagues of part 1, 1,100 a set, 40 sets): when the new chances are the true ones N passes 26 and Y 34; when the page's own are, or a coin, none. `--trial` on the new leagues comes first; under 24 of 40 for a page, that page's run waits.
**Looks:** two, one a page. Nothing else is read on these leagues' titles.

**Hand-set (N351).** 0.8: as above. 800 leagues at least, 4 points, 200 teams, 90%: judgement, before any league was collected.

## Where I'd look hardest for my own error
1. Week 15's projections are Sleeper's last ones, made with the week's injuries known; on the page on a Tuesday they aren't. That flatters this week's games for every form alike, not the rounds after.
2. Rosters are Week 14's: a pickup before Week 15 isn't there.
3. The bracket is the standard one from the table; leagues where the field or the byes differ are left out, but a league whose first-round pairs were set by hand isn't seen.
4. One moment a league: about six rows, one champion. Small differences between forms will not show.

## Amendment 1 (Jan 1 2027, 4:32 pm, while the first leagues were being collected; none read)
The redraft page's title odds are for redraft and keeper leagues, and those were graded once: 612 leagues of 2025 (`redraft/scripts/backtests/playoff_odds/README.md`), where they held up (teams given 45% won 48%). Dynasty leagues can't speak for that page. So:
- **N against D is graded on the dynasty leagues**, as filed.
- **Y against E is graded on redraft and keeper leagues** of the same shape (10 to 14 teams, no divisions, one-week rounds from Week 15), new, 2021 to 2025, up to 325 a season, collected after the dynasty ones with the same seed (`TYPES=0,1`). Some of 2025's may be among the 612; no list of those was kept.
- Each page's rules, its trial first and what follows are as filed. On the dynasty leagues Y isn't read, on the redraft ones N isn't.

## Result, the dynasty page (Jan 1 2027, 5:21 pm, one run; `out/run_dynasty.txt`): passes
1,725 new league seasons of 10 to 14 teams without divisions, 2021 to 2025, 10,443 teams in the playoffs. The trial came first (`out/trial_dynasty.txt`): the new chances pass 33 of 40 when they are the true ones; the page's own and a coin, none.
- **(a)** Brier score 0.12649 to 0.12590, -0.00059 [95% -0.00110, -0.00009]. **(b)** better than a coin in 5 of 5 seasons. **(c)** no band surely off.
- The page said 44 and 39 won, said 56 and 47 won (207 teams, surely off). The new chances said 44 and 43 won; they give nobody much more than that on the eve of the playoffs.
- By season against the page: closer in 2021, 2022, 2023 and 2025, behind in 2024. The gain is small, 14% more than the page already had over a coin; what changes is that a big favorite's number can be believed.

**Built** on `league-odds` (`titleStrength`, `TITLE_KEPT` in index.html): the rounds after this week's go by points so far and the lineup each team can field in the weeks left, with 0.8 of the difference. Without the engine or the files the older strength stands in, and the words say that one. `check_matchups.mjs` part E works it out a second time.
**What the build does that the lab didn't:** the lab had one rest-of-season number a man, so each later week was the same; the page takes his own weeks (byes are over by then). The lab stood on the eve of the playoffs; the page also uses it before the semifinal, which nobody has graded, and says so.

## The redraft page: not run
Its leagues were never collected. The owner, Jan 1, on the day's hours: "It seems like we've spent all day working on these title chances". The page stays as it is: its title odds held up on the 612 redraft leagues of 2025. Y stays filed here with its rules for anyone who takes it up.
