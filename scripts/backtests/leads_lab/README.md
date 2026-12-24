# Leads lab (Dec 19 2026): first looks at five ideas from public projection repos

The owner asked on Dec 19 for a dig into each idea worth checking. These are first looks to decide what earns a filed
plan, not pass / fail labs. A "lead" needs a held-out gain whose range clears 0, or a data source that makes a real test
possible. Nothing here touched `data/`, a live script or a page. Every run is on the live recipe's own frame or code.

| # | Idea | Run | Result | Verdict |
|---|---|---|---|---|
| 1 | A third weekly projection source (ESPN), averaged in like Sleeper | Probe of ESPN's public API by web fetch: `seasons/<year>/segments/0/leaguedefaults/3?view=kona_player_info` | Weekly projections (statSourceId 1, statSplitTypeId 1, one per week) are still served for 2018, 2019 and 2024, so past seasons are archived. 2017 errors. | **Lead.** A real backtest is possible now: fetch 2018–2025 in GitHub Actions (the workspace can't reach ESPN), then score ours + Sleeper + ESPN on 2022–2025 (Sleeper's archive) and ours + ESPN on 2018–2025. |
| 2 | QB Next Gen Stats inputs (time to throw, CPOE, aggressiveness, air-yard differential) | `qb_ngs.py` on the 2013-start frame, QBs only, 2022–2026, Bonferroni k = 2 | Season to date: +0.011 MAE [−0.006, +0.026], 2 of 5 seasons. Plus last season: +0.013, 2 of 5. | No lead (slightly worse). NGS has no pressure data; only qualifying QB-weeks are listed. |
| 3 | Rookie-season xFP in the Year 2–3 model | `dump_y2.py` (the model's own frame) + `y2_xfp.py` (its recipe, each class held out) | Added: WR −0.0007, RB −0.0031, TE +0.024, QB +0.008, no range clear of 0. In place of points / usage: worse at WR (+0.010) and RB (+0.027). The WR usage score already tracks xFP (r 0.99). | No lead. It agrees with lab 52: actual points beat xFP at RB. |
| 4 | An expected-pick fill for board players with no consensus rank | `expected_pick.py`, profile + combine → log pick, each class held out, drafted players | Within-class rank agreement 0.44–0.51, and only 0.09–0.19 among picks 151+, where the unranked players sit. | No lead: no better than file order where it would be used. Today 53 of 85 WR, 47 of 66 RB, 34 of 48 TE and 34 of 50 QB board rows are unranked; most get ranked before the draft. |
| 5 | DynastyProcess as a third value source in the calculator | `dp_compare.py` on Dec 18–19 KTC, FantasyCalc and DynastyProcess files | Superflex rank agreement: KTC–FC 0.965, KTC–DP 0.944. DP sits between KTC and FC for only 30% of players. DP leans +10% on WRs 28+ and −7% on players 23.5 or under. A three-way blend moves the median player 2.4%, and 13 players by 10%+. | Partial lead: a real, consistent disagreement (experts like older WRs more than the markets do), but no past KTC / FC values exist to test who's right. Test path: log DP beside KTC and FC weekly from now, and grade it in a year, the way R43's card log works. **Closed Dec 23:** past KTC values turned up, and KTC leads the experts, not the reverse (hold_read/README.md, H3). |

Where I'd look hardest:
- ESPN's numbers are in its default PPR scoring, and it's unknown whether they are the final pregame projection or a
  later rewrite. Check that before trusting a backtest: compare 2026 archived weeks with what ESPN showed live, if any
  copy exists.
- The Year 2–3 test uses every checkpoint row (the model's own setup), so rows within a player are correlated; the
  class bootstrap covers that.
- The expected-pick test can only use drafted players, so it overstates how well a fill would order undrafted ones.

## Second round (Dec 19, later; from a public game model, a public athleticism score and a public open-source engine)

| # | Idea | Run | Result | Verdict |
|---|---|---|---|---|
| 6 | Garbage-time-free usage: target and carry shares only on plays with win probability 0.10–0.90 | `garbage_time.py`, live recipe + 4 lagged shares, 2022–2026, k = 4 | WR −0.0035 [−0.0069, −0.0001], 4 of 5; QB / RB / TE and all players flat (+0.0002) | **Weak lead (WR only)**, at the edge of the bar. On the shown number WR is 30% ours, so about −0.001 there. Worth one blend-centred check, not more. |
| 7 | An athletic composite like the public score (drill percentiles, size included, 0–10) | `athletic_score.py` on each builder's frame, each class held out | The tweet's pattern holds here too: hits are more often 8+ (WR 32% vs 21% of all drafted; RB 30 / 18; TE 36 / 17; QB 33 / 19). But it adds nothing once the pick is known: every position within ±0.011, no range below 0. | No lead. Athletic players get drafted earlier, and the pick already carries it. |
| 8 | A bias shift on Sleeper's feed before it enters the blend (a public open-source engine's "QB bias shift") | `sleeper_bias.py`, walk-forward 2023–2025 | Sleeper's QBs do run high (actual − Sleeper −0.15 to −2.14 by season), but shifting by the past mean miss makes MAE worse at every position (+0.03 to +0.06) | No lead: a mean shift on skewed weekly scores hurts MAE, and the season-to-season bias isn't stable. |

Also checked: that engine's "missing −2 per interception" vendor bug. On 2,103 QB-weeks of Sleeper's archive, the misses
barely track projected interceptions (slope −0.44, not −1 or −2), so it doesn't apply to our feed. Its correlated
simulation (QB–WR +0.33, QB vs the opposing D/ST −0.37) is for player-level sims; our playoff odds simulate team scores,
whose spread already includes teammates moving together. Its zero-clamped normals: our simulator doesn't clamp.
The college QB metrics article (TANY/A, EPA, QBR, rushing share, pressure-to-sack) is graded on draft slot, not NFL
results; QB lab (Dec 14) already tried rushing share, passing efficiency and sack rate, and none passed.

## Third round (Dec 23): receiver separation. Reported by another chat; not re-run here and no code on file

Tested Dec 23, not pursued: receiver separation (NFL Next Gen Stats, via nflverse) for next-season PPG. A quick look on a simple stand-in, not the live models.

- **Setup:** 2016–2024 stats predicting 2017–2025 PPG, 6+ games both years, NGS-listed players only (729 WR and 250 TE player-seasons), each season held out. Base: PPG, targets a game, target share, age,
  log pick. PPR, TE 1.5 a catch.
- **Change in average miss when added** (minus = better; 97.5% range):

| Input | WR | TE |
|---|---|---|
| Separation | +0.005 [−0.001, +0.010] | +0.011 [−0.013, +0.034] |
| Separation adjusted for depth and cushion | +0.008 [−0.002, +0.019] | +0.003 [−0.006, +0.012] |
| Yards after the catch over expected | +0.007 [−0.014, +0.028] | −0.093 [−0.232, +0.048], better in 5 of 9 seasons |

- **Only weak lead:** TE yards after the catch over expected. A possible January retest, with its own plan first.
- **Untested:** ESPN's Open Score. Its page blocks automated tools, so it needs a hand copy of 2017–2025.
- **Checked, nothing to use:** nfl-tracks, espn-scores, espn_scraper, sportsdataverse-py.

## Fourth round (Dec 24): three prospect ideas. Reported by another chat; not re-run here and no code on file
Tested Dec 24 at the owner's request, each scored once, with the plan and pass rule locked first and the 2024–2026 classes left out. From that chat's summary (its own write-up is `three-idea-test-results.md`, with the owner). Error = against today's model for the position. **None goes in the model.**

| Idea | Error | Verdict there |
|---|---|---|
| QB pressure-to-sack rate (college, a published list) | 5.7% lower, could be luck | Not proven |
| Injury-shortened seasons | 0.3% lower | Too small to matter |
| School track record (WR, RB) | 0.7% higher | Drop |

- **Pressure-to-sack rate, 88 QBs:** worse in Round 1, where first-round hits had a slightly worse rate than the misses. The gain is in later rounds, where four of them hit, and most of it goes without Gardner Minshew. With 88 QBs a stat as useful as rushing share would pass that test about 9% of the time, so it isn't ruled out.
- **Injury-shortened seasons:** four players crossed the hit line (Doug Martin, Tank Dell, Julius Thomas, Hunter Henry). The order of players didn't change.
- **School track record:** how a school's earlier players did against their draft slot says almost nothing about the next one.
- **What it touches here:** QB sack rate, first on the 2027 list, is a close relative, and qb_lab scored it once already (Dec 14: +0.0006 [−0.0050, +0.0069], 129 QBs). See REGISTER.md.
