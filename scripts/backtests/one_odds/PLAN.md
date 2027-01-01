# J143: one set of playoff odds for both sites

Filed Jan 1 2027 with its code, before any league here is scored. Builder: Opus 5.6. The owner, Dec 29: "Ideally, they'd both get run off of the same engine just optimized for league settings"; Dec 31: "If we left other things around it untested, test those things.", "Are there other edges in our website we need to research more".

**The gap.** The League tab's playoff odds (`playoffModel`, index.html) were graded on 10 league seasons without their lineup term, and ran too sure at the top (said 95%, got 92%; after a win said 92%, got 87%). Their weights are hand-set and on record as untested: the lineup counts like 8 games (P6), the slope's bounds 0.3 to 0.5 (P10). The redraft site's odds (`playoffOdds`, `withStrength`, leagueMath.js) were fit on 890 public leagues and graded on 1,278 others, and allow for not knowing how good a team really is, which the League tab's don't. Nobody has put the two on the same leagues.

**The leagues.** Public Sleeper dynasty leagues, 10 to 14 teams, no divisions, 4 to 8 playoff spots, finished seasons 2021-2025 (`collect.py`; the file stays outside the repo and holds no id or name). 2021 is the first season because J142's ranks-free rest-of-season rows by the page's own injury rule are at hand from there; dynasty leagues on Sleeper are few before it.

**Each site's own code, not a copy** (`odds.mjs`): the League tab's through `playoff_odds/po_core.mjs`, the redraft site's imported from its repo. After Weeks 4, 6, 8, 10 and 12; scores after that week are blanked before either sees them. Made the playoffs: the final regular-season table, wins then points.
- **D**, the League tab today, its lineup term in. Market values for past seasons aren't on file, so the lineup's worth is the rest-of-season points (past stats and the page's injury rule) above the waiver line. **D0**: the same without that term, the form graded on Dec 10.
- **N**, the redraft site's: past scores and the best lineup by the same rest-of-season points. **P**: that without the lineup.
- **R**: records alone (the League tab's code, every team equal).

**One look: N against D**, squared error of the chance to make the playoffs (Brier). **Passes when all four hold:** (a) lower by 1% or more and the 95% range, drawing leagues, under 0; (b) lower in 4 or more of 5 seasons; (c) no band of 500 or more team-weeks further than 4 points from what happened; (d) lower than D0 as well, its range under 0.

**Trial first:** outcomes drawn from N's own chances must pass 32 of 40 or more, drawn from D's 2 of 40 or fewer. If not, the real ones aren't scored.

**What ships.** Nothing now. A pass: the League tab takes the redraft formula when the two sites share one copy (ONE_SITE_PLAN step 4), or before September 2027. P6 and P10 go.

**Hand-set numbers (N331).** 1%, 4 of 5, 500, 4 points, 150 leagues a season, 2,000 played-out seasons (the page's own). The waiver line = the third-best man at the position on no team.

**Where I'd look hardest for my own error.** (1) D's lineup term is fed points, not market prices: it may do better or worse with prices. (2) A week's list of a team's players on Sleeper is as of the next Tuesday or later, so it can hold a pickup or two too many, for D and N alike. (3) Leagues of one season share the same NFL games: the five seasons count for more than the league range. (4) Public leagues aren't the owner's. (5) N's weights were fit on redraft leagues of 2025 and 2026; 2025 is one of the five here.

**Read in** (Jan 1 2027): 960 league seasons (2021: 190, 2022: 195, 2023: 191, 2024: 189, 2025: 195), 15 of 975 left out for a week without a full slate; all that were read are used, so more than the 150 a season asked for. 55,870 team-weeks. `selftest.py`: all passed (made-up leagues: no later score gets in). `odds.mjs` got a switch to run a third of the leagues at a time; nothing else changed.

**The trial** (3:16 am): outcomes drawn from N's own chances pass 40 of 40, from D's 0 of 40.

**Result (one run, Jan 1 2027, 3:16 am; out/run.txt): N passes all four.** Brier score of making the playoffs, after Weeks 4 to 12 of 2021-2025, lower is better:

| Records alone | League tab, no lineup (D0) | League tab (D) | Redraft, no lineup (P) | Redraft (N) |
|---|---|---|---|---|
| 0.1099 | 0.1037 | 0.1029 | 0.1030 | **0.1012** |

N against D: -0.0017 [95% -0.0034, -0.0003], lower in 5 of 5 seasons. The size is small, 1.7% of the score, and the five seasons alone reach 0 [-0.0038, +0.0005]: most of it is 2022. What is plain is how sure each is, said / did:

| | | | | | | | | |
|---|---|---|---|---|---|---|---|---|
| League tab | 0 / 1 | 5 / 10 | 17 / 22 | 37 / 40 | 63 / 62 | 83 / 79 | 95 / 91 | 100 / 98 |
| Redraft | 0 / 1 | 6 / 5 | 17 / 17 | 37 / 38 | 63 / 64 | 83 / 83 | 95 / 94 | 100 / 99 |

The League tab takes each team's strength as known; the redraft formula draws it anew for each played-out season. That is the fix. **Nothing ships now:** the League tab takes the redraft formula with the shared copy (ONE_SITE_PLAN step 4) or before September 2027, and P6 and P10 go with it. The same model feeds the bye, title and last-place odds, the playoff swing and the what-ifs; each is looked at when it is built.

**Corrected after Fable's read (check 30, Jan 1 2027; `played.py`, out/played.txt).** The pass stands; three things above don't:
1. **12 of the 960 leagues never played**: weeks of zeros, empty player lists. Two of them made half of the gap. On the 912 leagues played right through (37 more are out for scores over 400, another kind of scoring) N against D is **-0.0010 [-0.0015, -0.0006], 1.0%**, in every season between -0.0008 and -0.0016, the five seasons alone [-0.0014, -0.0007]. "Most of it is 2022" was those leagues. 1.7% was 1.6% even on the filed rows.
2. **"Said 95, got 91" is the League tab fed a lineup made of points.** Without its lineup term it says 95 and gets 93. Live it is fed market prices, which aren't on file for past seasons: whether the live odds are too sure is not tested. Here the slope sat at its 0.5 cap in 84% of league-weeks.
3. **"That is the fix" is wrong.** Drawing each team's strength anew is worth 0.3%; the rest is how the redraft formula weighs the lineup. Most of the gain is early: 2% after Week 4, nothing by Week 12.

The collector now leaves such leagues out and the self-test plants four. J149 (`fresh_leagues/`) asks again on new leagues.

**Asked again on 1,179 new leagues (J149, `fresh_leagues/`): holds**, -0.0011 [-0.0015, -0.0007], 1.2% better, 5 of 5 seasons.
