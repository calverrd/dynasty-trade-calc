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
| 5 | DynastyProcess as a third value source in the calculator | `dp_compare.py` on Dec 18–19 KTC, FantasyCalc and DynastyProcess files | Superflex rank agreement: KTC–FC 0.965, KTC–DP 0.944. DP sits between KTC and FC for only 30% of players. DP leans +10% on WRs 28+ and −7% on players 23.5 or under. A three-way blend moves the median player 2.4%, and 13 players by 10%+. | Partial lead: a real, consistent disagreement (experts like older WRs more than the markets do), but no past KTC / FC values exist to test who's right. Test path: log DP beside KTC and FC weekly from now, and grade it in a year, the way R43's card log works. |

Where I'd look hardest:
- ESPN's numbers are in its default PPR scoring, and it's unknown whether they are the final pregame projection or a
  later rewrite. Check that before trusting a backtest: compare 2026 archived weeks with what ESPN showed live, if any
  copy exists.
- The Year 2–3 test uses every checkpoint row (the model's own setup), so rows within a player are correlated; the
  class bootstrap covers that.
- The expected-pick test can only use drafted players, so it overstates how well a fill would order undrafted ones.
