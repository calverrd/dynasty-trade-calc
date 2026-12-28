# Game-day active odds (January lab, pre-registered Dec 20 2026)

PLAN.md is the plan, filed before any real run. The Dec 20 smoke runs shuffled the labels / odds, so no result exists yet.

## January run (after Week 18 is final, on swarm/dec-updates)
1. `python3 prep_inputs.py <work> 2019 2026` downloads nflverse injury reports and weekly rosters (about 400 KB kept).
2. `python3 run_active_odds.py <work> <frame>/D.pkl 2026 out` runs Stage A, scored 2020–2026. Writes `out/p_active.csv.gz`
   and `out/active_odds_out.txt`. The frame is the weekly lab frame from 2013 (`pl_base.py`'s D).
3. Run from the frame folder:
   `python3 run_proj_effect.py <pl_base.py> out/p_active.csv.gz "<Stage A's winner>" <sleeper pkl> 2026 out`.
   This is Stage B. The Sleeper pkl is (player_id, season, week, position, sl) from the ESPN lab's rows
   (te_own_fit_lab README).
4. If Stage A has no winner, Stage B doesn't run.
5. Either way, log the results in SWARM_BOARD and the NOTES January list. A pass goes to the owner before any live change.

`--smoke` on either script checks the code without producing results: Stage A shuffles the labels and scores LAST
only, and Stage B shuffles the odds and scores 2024 only.

## Dec 28: Stage A runs now (PLAN.md, Amendment 3)
The owner asked for the worth-the-time items now. Stage A is scored on 2020-2025 and 2026 Weeks 1-15; Weeks 16-18 are cut from the inputs and kept as the fresh check.
1. `python3 prep_inputs.py <work> 2019 2026`, then cut 2026 past Week 15 from `inj_rows.csv.gz`, `roster_rows.csv.gz` and `snap_rows.csv.gz` (the run stops if any is left).
2. `python3 run_active_odds.py <work> <lab>/xframe.pkl 2026 out` (the role input is stack_lab's `xframe.pkl`).
Stage B waits for an amendment of its own (it was written against the fixed blend).

## Result, Dec 28: Stage A passes (out/active_odds_out.txt, out/p_active.csv.gz)

**Population.** Final-report Questionable QB / RB / WR / TE, regular season. Fit on Questionable rows from 2019; each season scored by a fit on earlier ones:
2020-2025 and 2026 Weeks 1-15, 2,882 player-weeks, 62.4% played. **Target:** played an offensive snap that week. 2026 Weeks 16-18 were cut from the inputs unseen.
Ranges are by week-block bootstrap, 3,000 draws, 90% with Bonferroni k = 2 (so each is a 95% range). Differences are full-sample log loss.

| Variant | Against | Log loss | Difference | Seasons better | Questionable-DNP cell miss |
|---|---|---|---|---|---|
| a) status x practice + position | the Questionable rate alone | 0.6392 | -0.0237 [-0.0339, -0.0136] | 7 of 7 | 0.032 (462 rows) |
| b) a + role + games missed + body part | a | 0.5961 | -0.0431 [-0.0554, -0.0305] | 6 of 7 | 0.032 (462 rows) |

Both pass the filed rule (range below 0, 5 of 7 seasons, the DNP cell within 0.05 with 200+ rows). The winner is b. Most of b's gain is his role.

**What it says, in a manager's terms (the scored rows; shown by b / actually played).** Report only; the role bands were added after the scores were read.

| Recent role | Full practice | Limited | Did not practice |
|---|---|---|---|
| Starter (60%+ of snaps) | 86% / 85% (210) | 74% / 71% (887) | 50% / 49% (222) |
| Part-time (30-60%) | 76% / 78% (171) | 61% / 66% (556) | 36% / 42% (126) |
| Backup (under 30%) | 61% / 55% (152) | 45% / 47% (290) | 23% / 34% (98) |

- Starters by position, actually played: WR 85% full (123), 77% limited (481), 54% no practice (139). RB 95% (20), 74% (112), 45% (31). TE 87% (38), 75% (155),
  48% (27). QB 79% (29), 42% (139), 28% (25).
- **The QB row is not what it looks like.** "Played" means an offensive snap. A backup QB who started lately has a starter's snap share, is listed, dresses and
  never takes the field once the starter is back. For fantasy the answer is the same (he scores nothing), but it is his role, not his injury. Small samples too.
- **Late in the season** (Weeks 16-18 of 2020-2025, every role): 39% played after no practice (99), 61% limited (301), 71% full (83); over the whole season 43%,
  64% and 71%. A little lower late, inside the noise. 2026's late weeks are not in the test.

**What it does not show.** Whether multiplying a projection by these odds makes the page's number better (Stage B). That can't be graded on the past: Sleeper's
archive keeps a number for 93-99% of the Questionable players who played and for 5-12% of those who sat (PLAN.md), so "what the page would have shown" is missing
for the weeks that decide it. It waits for a season of the site's own run logs.

**Limits.** nflverse keeps the week's last practice status only. The odds describe the Friday report. A player with no link from the snap file's id reads as
inactive (0.3% of Questionable rows). The fresh check is 2026 Weeks 16-18, report only.

**Where I'd look hardest for my own error:** the label. "No offensive snap" mixes hurt players with healthy ones who had no role that week; b's role input soaks
most of that up, which is why its gain is large, and why the starter rows are the ones a manager should read.

