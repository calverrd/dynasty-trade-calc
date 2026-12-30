# J87: the draft guide, part 1: how good are the guides we're trying to beat?

Filed Dec 30 2026, before any run. The owner: "Particularly the pre-season draft guide? … We used these draft guides as inspiration but I bet we can do better." and "the goal is an evolving
draft guide over the summer as adp and things change with players."

This part picks nothing and changes no number. It puts the guides' own lists and the Pre-Season tab's lists on the same players' results, so "better" means something.

## What is graded

- **The guides' lists:** targets, avoids and dart throws, as each guide's last version in our hands had them (August of 2023, 2024 and 2025 for guide A; July and September 2026 for guides B and
  C). Two players guide A itself took off its dart list are left out. The guides are paid: the names stay on the owner's Mac (`~/guide_lab/private/lists.json`), and so do the results. This
  folder gets the plan and the code.
- **Our lists for the same seasons:** the Pre-Season tab's, each season called from earlier seasons only (2012 on), by the redraft site's own code (`scripts/preseason`: `history.build`,
  `fit_model.set_calls`, `past_odds`, `grade_lists`' rules). Nothing is refitted by hand.

## How

- **Price:** Sleeper's PPR draft position, frozen at kickoff. The guides were written weeks earlier; a player who rose after they named him counts at the later, dearer price, as long as he stays in
  the same grade: a dart who rose inside pick 120, or a target who fell past it, isn't graded at all (counted and printed). Both are a point against them, said with the result.
- **Result:** roster-spot points a week, Weeks 1-15, against the price (`vs_price_ppr`), as the tab grades itself.
- **Targets and avoids:** drafted in the first 10 rounds (pick 120). Share that beat (fell short of) the price, and the average against it.
- **Dart throws:** pick 121 on, 200 at the latest. Share that gave a weekly starter's points (`starter`), beside the same number of picks per position straight off draft position.
- **Big hits (report only):** 4 or more points a week over the price. Printed with how often any pick in those rounds did it.
- Players out before Week 1 are left out for everybody, as on the tab.
- **Ranges:** 90%, players drawn 5,000 times. Three seasons of one guide are too few to call a winner unless the range of the difference leaves out zero; otherwise the words are "can't tell".

## Window

Guide A: 2023-2025, three seasons, the ones we hold. Guides B and C: 2026, one season, about 20 names: a look, not a grade. Our own record next to them on the same seasons, and 2016-2026 for scale.
2026 is Weeks 1-15 only; Weeks 16-18 stay shut.

## The closed classes

Lists name first- to third-year players of the 2024 to 2026 draft classes. Only the lists' totals are printed, no player's or class's result, and nothing here goes to the Prospects or
Rookies 2.0 work, whose January exam those classes are.

## Self-tests (in the script, before the grade)

1. The five best results of each season as a list must beat the price every time; the five worst, never.
2. Lists drawn at random from the same rounds must land on "everyone" within 3 points over 400 draws.
3. A made-up name must be reported as not found, not dropped in silence.
4. Our own lists must come out with the counts and averages in the redraft site's saved record (`data/preseason_model.json`), season by season. If they don't, the training files aren't the ones
   that record was made from, and the run says by how much.

## Where I'd look hardest for my own error

- **The lists were pulled out of the PDFs by their headings.** A player named only inside a paragraph isn't in them.
- **Late targets.** A guide's target after pick 120 isn't in either grade. The count is printed.
- **The guides aim at something else.** Guide B wants the few players who win leagues, not the most who beat their price. That is what "big hits" is for.

- **Ours isn't blind for 2023-2025** (Fable, Dec 30): the tab's signals were picked on 2012-2025, and the guides wrote ahead of time. Only 2026 is clean for us. Say it with the result.
- **A large part of guide A's darts went after pick 200** and isn't graded: the dart line speaks for the part of that list inside our window.
- **The range of a difference draws players one by one.** Men on both lists and seasons that go one way together make it too narrow. Good enough for "can't tell"; not for naming a winner.

## Runs

- **First run, Dec 30.** Self-tests 16 of 16; our own record rebuilt entry for entry (66 of 66). Six headings of guide A name two players at once and were counted as not found. `find` splits
  them now, and the count of names drafted after pick 200 (no grade there) is printed. Run again the same day. Nothing else changed. Results: with the owner. Fable, the same day: sound, "can't tell" is the right reading on all five lines, with the three notes above.
  Small things left as they are: "named" counts headings and the other counts split names, so that line doesn't add up; a two-name heading gives both men the heading's position.

## Amendment 1 (Dec 30 2026, filed with its code before its run): guide A's 2026 lists

The owner added guide A's 2026 edition. 2026 is the one season our own signals never saw, so it is the fairest season to put the two side by side.

- **The lists:** its last version (Sep 4, 2026), read by headings. A man its own update log took off, and didn't put back, is out: 80 headings, 22 taken off, 58 left (20 targets, 16 avoids, 22 darts).
  This is kinder to the guide than J87's first run was: the 2023 to 2025 lists were its August versions as printed.
- **The grade:** the same as above, nothing changed. The verdict line is the same: a winner only if the range of the difference leaves out zero.
- **Beside it, report only: the guide's own way.** Points a game (8 games or more, missed games not counted) against what that draft spot gave in the seasons before (2012 on, a curve by position), with
  its two marks, 2 and 4 points either side. It counts a hurt player's good games as good; ours counts his missed weeks at waiver level. Printed for guide A's four seasons.
- **What was known before this run:** ours in 2026 (65% of 23 targets), and guides B and C. Guide A's 2026 result was not. The lists were matched to the player table first (one dart has no draft price).
- 2026 is Weeks 1-15. One season, 58 names: "can't tell" is the likely answer.
- **The run of amendment 1, Dec 30, 5 p.m.:** self-tests 23; our own record 66 of 66 again. One dart has no draft price, five went after pick 200. The reading is the same on targets and avoids; on darts straight draft position has to stand beside any difference. Results: with the owner.
- **Fable, Dec 30: sound,** with these: the darts' line leans one way on one season (one of eight lines at 90%, exact test p = 0.09), and straight draft position did as well, so no edge of ours is shown, as in J89. The curve is a quadratic in the log of the pick, by position, on 2012 to the season before; the guide's own starts in 2014 and counts all weeks but the last. A cubic moves these lines by 0.15 at most, a straight line by up to 0.4. A self-test now holds the graded season out of its curve (24).
