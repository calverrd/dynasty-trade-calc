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
