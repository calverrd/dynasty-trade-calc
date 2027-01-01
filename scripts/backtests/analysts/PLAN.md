# The four analysts' recipes on the Prospects 2.0 model (filed Dec 28 2026 with its code, before any recipe is scored)

Owner, Dec 28, with write-ups of how Analyst 4, Analyst 3, Analyst 2 and Analyst 1 build their models, after: "There has to be something that we are missing." Builder: Opus 5.6. Checker: Fable 5.2.

**Question.** Added to today's 2.0 model, does any analyst's recipe, or the average of all of them, make the odds or the order better?

## Already tried here (nothing below is run again)
| Theirs | Here |
|---|---|
| Analyst 4's catch composite, 67 / 33 | prospect_ideas_lab test 4: leaned right, didn't pass. EPA a target beside it did, then didn't against the live and 2.0 models (Dec 26, p2_more). January still runs its frozen form |
| Six ordered tiers in one model | test 1: no |
| Size, speed, drills; small-and-fast; big-conference flag; school strength | Dec 25 sweep: no at any position. (The TE and RB composites below are in as parts of a recipe) |
| Film grades (ESPN, NFL.com); the draft value curve | prospect_scouts A; p2_refine `ds`: no |
| Best single season of yards a team pass; true early declare; teammates | p2_refine, wr_fix, Fable's check of it: no |

## What free files can't build
Yards or first downs **a route**, contested catches, broken tackles, yards after contact, open-target rate: paid charting. A team's pass attempts stand in for routes. If the owner has a subscription with college stats, those are the untested part.

## The recipes, each added to the tab's own fit (same form, same strengths)
| | WR | RB | TE |
|---|---|---|---|
| Analyst 1 | career yards a team pass, early years counting more, for age and schedule (`early`); passer rating on throws to him (`rating`) | career yards a team play, receiving double (`wyd_car`); best receiving yards a team pass (`best1`); speed score | `early`; `rating`; speed score |
| Analyst 2 | average of his **two** best seasons of adjusted yards a team pass (`best2`); career first downs a team pass (`fd`) | yards from scrimmage a game (`scrim`, for yards after contact and catch); last season's share of targets (`tshare`) | best season's share of catches, for age and schedule (`rshare`); athletic score |
| Analyst 3 | each season against drafted receivers in the same college year, averaged (`xp`), and whether it's above 0 (`xpos`); success rate (`ok`) | the same on yards a team play; success rate; athletic score | best adjusted season (`best1`); `xp`, `xpos`; athletic score |
| Analyst 4 | peak season's EPA a target (for yards a route) and catch composite, by his class-year factors; half the tab's fit, half small boosted trees at his settings | none published | none published |
| `average` | the tab and the four, log-odds averaged | the tab and the three | the tab and the three |

QB: no run. Analyst 1 has found nothing that adds to draft pick at QB; the others publish none.
Athletic score: average of speed score, broad jump and vertical, each against that position's Combine. Rates are against the same season's regulars, because how often a miss names its target swings from 20% to 94% by season. Passer rating leaves out interceptions (not on file by target).

**Looks:** WR 5, RB 4, TE 4: 13. In REGISTER.md in this commit, outside 2027's eight, on the owner's request.

## The rule, for each (new minus the tab's, each class held out)
1. Error over all marks lower: 90% range, divided by the position's looks, below 0. 2. No worse at the hit mark. 3. Better in 8 of 13 classes. 4. No worse forward in time (2016-2023, trained on earlier classes). 5. No worse without its best three players. 6. Beats 95% of 60 deals of the college numbers among players of one class and round band. 7. Pairs in the right order, by expected points, no lower than the tab's sorted the same way.

**A pass buys one fair test:** its odds for the 2024 class are locked before Week 18 ends and graded in January beside the tab's. No change to the site. Fail: closed on these classes.
Also printed, no verdict: pairs against draft order.

**Rows.** Drafted players, classes 2011-2023 (13, all finished): WR 414, RB 283, TE 183. College seasons 2004-2022. The 2011 floor holds: older classes aren't used even as a check.

**Seen before filing.** out/inputs.txt (inputs against draft pick, no result). out/check_*.txt: results scrambled within class. Fable's four looks at like inputs in the tab's fit (error +0.0007 to +0.0035, none better).
**My odds:** any of the 13 passes 12%; an `average` is the likeliest.

## Where I'd look hardest for my own error
1. These are stand-ins. A fail says the free version adds nothing, not that their models don't work.
2. 7-9% of players have no college line and get the middle value.
3. 14 hits at TE: only a large effect can show.
4. These classes have had several hundred looks; a pass is a lead, not proof.
5. Analyst 4's class-year factors and tree settings were tuned by him on some of these same players.
