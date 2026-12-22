# K and D/ST projections, second version: plan (filed Dec 22 2026, before any score from 2018 on)

Owner, Dec 22: include D/ST and kickers in the projections pass, check they're accurate, make them better if there is a way; and look again at what's published
about good kicker and defense models. Shadow until the forms below pass; then the page (`kProjector`, `dstProjector`) and `scripts/proj/kdst_log.py` change together.

## Rows

Kicker and D/ST points in standard scoring from the site's own builder with the Dec 22 scoring fixes (`rows.py`, `audit_scores.py`): 14,344 kicker and 14,376 D/ST
team-games, 1999-2026. Scored rows: Weeks 3+, teams the live formula covers. Lines: closing (nflverse); the site has the posted line, or an estimate, at the time.
Roof as known before kickoff: a fixed dome is a dome, a retractable roof is unknown and gets nothing (NUMBERS N144).

## What was looked at before this was written (seasons through 2017 only)

- Opponent-adjusted ratings for 28 stats, last season carried in (`ratings.py`). Alone, past field goals predict nothing (r2 .001; attempts .001; made from 50+ .003);
  extra points .079; points-allowed part of a D/ST .082, sacks .043, interceptions .011, fumbles 0, touchdowns .002.
- Ridge and boosted trees on up to 60 inputs: line, spread, total, home, roof, rest, day, division, cold, wind of the place, surface, win rate, margin and its spread,
  pace, drives, red zone, fourth-down habits, sacks / hits / interceptions both sides, efficiency, the kicker's makes over expected, a new kicker. More inputs were no
  better than few; trees were worse than ridge.
- One thing stands out in both: with the implied total known, **the spread** (t +6.3 for kickers, +6.2 for D/ST). The live formulas don't have it. Late-season
  outdoor games cost kickers (t -3.7).
- A leak was found and closed on the way: a team-game with no kick has no kicker in the play-by-play, so "new kicker" was reading the result.

## The two forms (one each, frozen)

Same own pace and opponent effect as the live formula (K: own points a game with 8 games of pull; D/ST: 16 and 8), same league average, same league implied average.

- **K2** = league avg + ridge on [implied total - league implied, spread, fixed dome, own pace - league avg, cold]. cold = Week 13 or later at an outdoor stadium.
- **D2** = league avg + ridge on [opponent implied - league implied, spread, own pace - league avg, opponent effect].

spread = points his team is favored by (implied total minus the opponent's). Ridge 400 on standardized inputs, an intercept; for season S fit on every season from 2000 to
S-1, all weighted the same. On 2004-2017, against the live formula (`out/forms_dev.txt`): K2 pairs +0.84, 12 of 14 seasons; D2 +0.31, 11 of 14.

## Pass rule (k = 2, one form per position)

House measure for K and D/ST: of two teams in the same week, how often the one projected higher scores more ("pairs"). Ranges: week clusters, 3,000 draws, 95% (90% / 2).
All three:

1. 2004-2025 pooled, each season by fits on earlier ones: pairs gain over the live formula with a range above 0, better in at least 15 of 22 seasons, squared error and
   mean-matched miss not worse.
2. 2018-2025 alone (not opened for this question): pairs gain above 0 and better in at least 5 of 8 seasons, squared error not worse. The live formulas' weights were fit
   on 2016-2025, so they have the edge here.
3. 2026 Weeks 3-15, once, by the fit through 2025: vetoed if pairs and squared error are both worse.

Also printed, no verdict: average actual points of the week's top 5 and top 12, estimated lines (no posted line) 1-3 weeks ahead, kickers and defenses against Sleeper.

## Then: Sleeper's number in the mix

Sleeper's archive has K and DEF from 2018. Develop on 2018-2021 with K2 / D2 (or the live formula if one fails) as the base, freeze one weight per position, score
2022-2025 once with the same rule (3 of 4 seasons), 2026 as the veto. An earlier lab found a plain 50/50 of the live formula and Sleeper no better at either (2022-2025).
The expert consensus (weekly K and D/ST ranks, October 2020 on) is scored beside it and stays off unless the owner turns it on (his Dec 18 call).

## Files

`rows.py`, `audit_scores.py`, `fetch_sleeper.py`, `panel.py`, `ratings.py`, `base.py` (live formulas on past weeks), `forms.py` (K2 / D2 and the verdict).
