# Rest-of-season numbers without the expert ranks: what to do with injury tags (Dec 22 2026)

Filed with its code before the first run (CLAUDE.md rule 10). Owner, Dec 22: the redraft site's Cheat Sheet on this site, with its Rest of season and
Weekly views, on our own numbers (the expert ranks stay comparison only, Dec 18).

## Question

The redraft site's model ends with a step that moves a player's chance of playing by his injury tag. It was fit three ways: with this week's expert ranks and
injury report, with last week's, and a fallback with no ranks, which saw **the coming week's report only**. This site always runs without ranks, and on a
Tuesday or Wednesday the only tags there are belong to the game just played. Two decisions:

1. **Late** (Thursday on, the coming game's report is out): do the tags still help once the step is refit on every season?
2. **Early** (Tuesday and Wednesday): what to do with an Out, Doubtful or Questionable left over from the last game?

## Data and window

- nflverse weekly stats, schedules, injury reports and weekly rosters, ffopportunity expected stats, 2015–2025. Players with 2+ games, after Weeks 4, 6, 8, 10, 12
  and 14 (the model's six cutoffs).
- Predictions for a season come from models trained on earlier seasons only. **2018 is the first** (2016 is the first year with a prior season, and a season needs
  two earlier training years). Step 2's weights and the tag weights for a season also come from earlier seasons' predictions only, so **2019–2025 is graded: 7
  seasons**. 2026 isn't finished: it is printed once, after the rules below have decided, and decides nothing.
- Graded players: the top 30 QB, 60 RB, 72 WR and 30 TE by PPR points a game so far at each cutoff (the redraft lab's pool).
- A tag: the league report's Out, Doubtful or Questionable for that week, and IR where the roster says reserve. New = the week after the cutoff. Old = the cutoff week, or the week before
  it when his team was on its bye.
- Target: actual PPR points per team game left through Week 17; a missed game counts 0. Miss = the average absolute gap, in points a team game.

## Variants (5)

- Late: **L0** no tags (step 2's chance of playing). **L1** the redraft's form refit here: chance of playing on [step 2's chance, IR, IR x games left, Out, Out x games
  left, Questionable], Out counting Doubtful too.
- Early: **A** L1's weights with old tags read as new ones (what the code would do untouched; for scale only, not a candidate). **B** L1's weights with old Out,
  Doubtful and Questionable tags left out, IR kept. **C** the same form fit on the old tags.
- Points a game get the same straight-line correction in every variant (the redraft's form, refit), so only the chance of playing differs.

## Rules

1. Late: L1 ships if its miss on all graded players is lower than L0's in at least 5 of 7 seasons and over the seven together. Otherwise no tags.
2. Early: C ships if its miss **on players with an old Out, Doubtful or Questionable tag** is lower than B's in at least 5 of 7 seasons and over the seven together, and its
   miss on all graded players is no more than 0.005 worse than B's. Otherwise B (simpler, one set of weights).

The final weights are then fit on all 2018–2025 out-of-sample rows and written to scripts/proj/ros_coef.json by this script.

## Checks built into the run

- Every variant must change at least one graded row against the one it is compared with (rule 4).
- Tagged-player counts are printed by season; a season with fewer than 30 old-tag rows is named.
- The model code is scripts/proj/ros_model.py, the file the site's build uses. Before this was filed it was checked against the redraft site's builder: same inputs and
  weights, 605 of 605 players the same to three decimals (that run used 2026 through Week 15 as input and graded nothing).

## Where I'd look hardest for my own error

- The league's report stands in for Sleeper's tags. Sleeper clears some old tags by Tuesday (33 of 44 were gone by Wednesday last week), so on the site fewer players carry
  an old tag than here, and the ones who still do may be hurt worse.
- One group of players counts at up to six cutoffs, so rows aren't independent; the rules count seasons, not rows.
- 2018's rows have no step 2 (nothing earlier to fit it on) and are used only to fit 2019's and later weights.
