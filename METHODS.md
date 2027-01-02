# METHODS.md: how each model works and how it was checked

One section per model: what goes in, what it predicts, how it's fit, which seasons, how it was tested, what the tests
found, and where it is weakest. Every hand-set number is in [NUMBERS.md](NUMBERS.md) by its N / P number. Lab folders
are under `scripts/backtests/`. Results quoted here are the ones recorded in the repo; the source is named beside each.

**House rules behind every test** (CLAUDE.md):
- The plan and pass rule are written and committed before any run.
- Step 0 reproduces the shipped numbers exactly before anything new is tried.
- Each season or draft class is held out in turn, with a walk-forward view once enough seasons exist.
- Resampling is by season or class, never by row, since rows within a season overlap.
- Every season the data supports from 2011 on is used, or the plan says why not (the floor: CLAUDE.md rule 5, Dec 28 2026).
- Anything chosen after looking at results is labelled as such.

**Terms:**
- **Held out:** scored on a season or class the fit never saw.
- **Brier:** mean squared error of a probability.
- **Skill:** 1 − model Brier / baseline Brier.
- **AUC:** how often the model ranks a hit above a miss.
- **MAE:** mean absolute miss.

---

## 1. Trade values (calculator, chart, Trade Finder)

- **What it is:** not a predictive model of ours. Values are the market's: KeepTradeCut and FantasyCalc, refreshed
  daily. FantasyCalc is put on KTC's scale by rank-matching (N79). Its 12-team values are used for every league size
  (N75), and its own TE premium is applied (N80).
- **Our layers:**
  - **Consolidation adjustment:** KTC's formula, with constants fitted to KTC's own calculator; three reference trades
    match exactly (N78).
  - **Per-league auto adjustment:** starts at KTC ×1.00 / Blend ×0.50 / FC ×0.15 and moves toward the league's own fit
    (P15, the owner's setting).
  - **Pick curve:** interpolated between the published anchors (N81–N83).
  - **This year's first, while a season is on** (from September 2027; leagues of 10 or more teams that draft by the standings or by lowest Max PF): KTC's half is what the pick would bring at every slot, by the team's chance to land there when
    the rest of the season is played out 2,000 times (N343). On 1,127 finished league seasons of 2021-2025 that was 19.7% closer to its price at the end than today's slot after Weeks 4 to 12, and 6.9% after Weeks 1 to 3; with divisions (642) 17.7% and 6.7%, with 15 to 32 teams (583) 13.4% and 9.8% (J158). By lowest Max PF (J162, 1,474 league seasons of 10 to 14 teams, scored as if they drafted that way) 22.8% and 9.4%; with divisions or 15 to 32 teams (258) 18.2% and 9.0%: a team's Max PF at the end = so far + the played-out season's points + the bench part of the weeks left (N350).
- **Weak spots:**
  - the pick-curve caps (R40);
  - the 24-team multipliers, set from 5 trades (R41).

## 2. Weekly projections (Projections, Lineup, Streamers)

- **Our number ("Ours"):**
  - **Inputs:** recent and season usage and scoring, career form, recency weighting, betting lines, matchup, teammates out, injury status (N2–N4).
  - **Target:** next-week PPR points. **Fit:** a ridge regression and boosted trees, averaged 50/50 (N5). **Seasons:** 2013 on (N1).
  - A game under a retractable roof counts as indoors until it's played (N180; before Dec 22 it read as outdoors).
- **The shown number ("Proj"), since Dec 22 2026, with team context since Dec 24 and the expert consensus since Dec 28** (scripts/proj/mix.py, team_context.py; stack_lab, dec24_day, proj_dec28):
  1. Sleeper + w × (ours − Sleeper), w = QB 0.6, RB 0.25, WR 0.3, TE 0.45 (N6: the number shown before);
  2. plus a small correction learned from Sleeper's stat line and our inputs: half ridge, half boosted trees, fit on 2018–2025 to what step 1 missed (N176).
     **Since Dec 24 it also reads his team (N220).** Sleeper projects players one at a time, so the correction checks whether a team's numbers add up: its touchdowns against the betting line, its passing against
     its receivers, his share and how far that is from his real one; which teammates are out or coming back; who his QB is; rest days. All of it is known before kickoff and none of it depends on who ended up playing.
  3. **Since Dec 28, once the week's expert consensus ranks are out** (FantasyPros' weekly ranks, read from DynastyProcess's public copy; in 2026 the week's list was up by Wednesday morning in 13 of 15 weeks): between the two steps the number
     moves 35% of the way to the points his consensus rank has been worth (N177), and the correction reads the rank as well, with team context kept on (N237). Before the ranks are out, or if the
     feed is down, the number is steps 1 and 2 as before. The owner turned it on ("turn the consensus on with team context kept on"); from Dec 18 that feed had been comparison only.
     The publisher's terms (N177) call for permission, which is not on record.
  - The builder writes it as points to add to Sleeper's number, so late news in Sleeper's feed moves Proj in full. Other scoring keeps the same points;
    QBs in 6-point leagues scale them (N179). With no mix in the file the page shows step 1.
- **The weather in it, since Dec 23 2026** (scripts/proj/wx.py; weather_proj; N203, N205, N206). From 36 hours before kickoff, in a game outdoors, that number × (1 + a percent for the position).
  - **The percent** adds up the game's kinds of weather (what falls, wind, cold or heat): each kind's own change in points since 2000 (section 13) × a share. The share is what the shown number still
    misses × how much of a forecast's change comes true: within 12 hours 68% of what falls, 93% of wind, 54% of temperature; from 12 to 36 hours 57, 73 and 53. Kickers 35, 90, 57, then 30, 72, 53. D/ST none.
  - So with a game-day forecast rain takes 5.7% off a QB, 5.6 WR, 3.6 TE, 2.6 RB; heavy rain 15.5, 12.0, 9.1, 3.3; wind of 20+ mph 13.3, 12.0, 7.6, 2.7.
  - **Tested on game-day forecasts of 2022–2026** (27,878 player-games, each season by changes and shares fit on earlier ones, how much of a forecast comes true on the other seasons): squared error
    −0.062 [−0.119, −0.006] on step 1, 5 of 5 seasons; **on the shown number −0.036 [−0.089, +0.022], 4 of 5.** With the weather that fell, 2020–2026: −0.118 [−0.186, −0.050], 6 of 7. A day ahead,
    2024–2026: −0.061 [−0.130, +0.008], 2 of 3. Of 200 shuffled skies none did as well.
  - The shown number ran 0.24 points too high in the games it moves; after, 0.05 too low, about what it runs in every other game (0.07). It settles few lineups: pairs in the right order 66.77% to 66.81%.
  - **Kickers** (2,280 team-games): −0.080 [−0.136, −0.024], 4 of 5 seasons. **D/ST** didn't pass (+0.013 [−0.014, +0.041], 7 of 17): its projection reads the other team's implied total, and the weather is in that.
  - **Weak spots:** heavy rain is 17 forecast games and 20+ mph wind 3; games above 85 °F went the wrong way (+0.42 on their rows; January, J45); the live service counts showers, which the lab's forecast
    file left out, so live games will read as wet a little more often; the number is as of the last projections run, not the forecast on the Weather tab.
- **Tested on seasons it never saw** (players on the field, projected above 0 by Sleeper; no stat line = 0 points; full-sample differences, 95% ranges):
  - 2022–2025, 23,144 player-games: squared error −0.136 [−0.194, −0.076] against step 1 alone, −0.499 [−0.628, −0.376] against Sleeper; 4 of 4 seasons each.
  - 2026 Weeks 1–15, 4,987: −0.162 [−0.321, −0.004] and −0.398 [−0.637, −0.158]. By position against step 1: QB −0.95, RB −0.16, TE −0.16, WR +0.01.
  - Close start / sit pairs in the right order, 2022–2026: 57.3% against Sleeper's 56.5% (+0.8 points [+0.3, +1.3]); at RB the two are level. Against step 1, the number
    shown before: 57.3% to 57.0% (+0.33 [+0.01, +0.64], 5 of 5 seasons; 2022–2025 alone +0.30 [−0.04, +0.67]). The step up from the old page is small.
  - On early-week numbers (Sleeper's and ours moved back by real Tuesday-to-kickoff moves), 2022–2025: −0.132 [−0.190, −0.072] against step 1, 4 of 4 seasons.
  - The Dec 22 version with the consensus in (no team context): −0.276 [−0.382, −0.174] and −0.322 [−0.510, −0.115] against step 1.
  - The lines above are for the Dec 22 version. **With team context, as the site builds it** (dec24_day/out/wk_page.txt, the same games): against the Dec 22 version −0.150 [−0.200, −0.099] on 2022–2025, 4 of 4
    seasons, and −0.040 [−0.142, +0.051] in 2026 Weeks 1–15, too small to tell from chance; against Sleeper −0.612 [−0.735, −0.486] over 2022–2026, 5 of 5. Close start / sit pairs 57.5% against
    Sleeper's 56.4% (+1.06 points [+0.50, +1.59], 5 of 5), and 57.4% against 57.1% for the Dec 22 version (+0.29 [+0.01, +0.57], better in 2 of 5): it settles about 3 more pairs in 1,000.
  - **With the consensus and team context, as the site builds it since Dec 28** (proj_dec28/out/export_cons.txt and page_rates.txt on the notes branch; the same games, on today's copy of the rows, where the Dec 24
    version reads 57.4% against Sleeper's 56.3%): against the Dec 24 version −0.144 [−0.222, −0.065] on 2022–2025, 4 of 4 seasons, and −0.177 [−0.341, −0.020] in 2026 Weeks 1–15; against Sleeper
    −0.773 [−0.916, −0.632] over 2022–2026, 5 of 5. Close start / sit pairs 57.3% against Sleeper's 55.9% (+1.37 points [+0.71, +1.99], 5 of 5), and 57.35% against 56.93% for the Dec 24 version
    (+0.42 [+0.10, +0.76], 5 of 5): about 4 more pairs in 1,000. By position against the Dec 24 version, 2022–2025: WR −0.270 [−0.405, −0.146], TE −0.099 [−0.194, −0.007],
    QB −0.228 [−0.588, +0.155], RB +0.055 [−0.078, +0.191]: the gain is the receivers', and no gain shows at RB.
    **Its limits:** 2022–2025 had already been used to pick both of its parts, and 2026 Weeks 1–15 to veto each, so this is the result to expect and not a fresh test; that is 2026 Weeks 16–18
    and 2027. The ranks it was scored on are Friday's. **By day** (the checker's test, Dec 28: the ranks as they stood each morning in DynastyProcess's file history, our fits unchanged, Sleeper's numbers still the kickoff
    ones; report only, on these same used seasons; proj_dec28/weekday on the notes branch), against the Dec 24 version, 2022–2025 · 2026 Weeks 1–15: Wednesday −0.065 [−0.147, +0.020] · −0.078 [−0.262, +0.149]; Thursday −0.128 [−0.215, −0.046] · −0.110 [−0.283, +0.104]; Friday −0.173 [−0.258, −0.093] · −0.180 [−0.340, −0.022]; Sunday −0.207 [−0.292, −0.118] · −0.251 [−0.398, −0.109].
    The gain grows as the ranks get newer; Wednesday's is not clear of zero, and RB leans worse that day (+0.118 [−0.032, +0.273]). No rule for the day of the week was built from it. The archive has no ranks for Weeks 1 and 18 of 2022–2025 or Weeks 2–3 of 2024, and
    almost none for Thursday games (Thursday-game players on Thursday morning's ranks: −0.05 [−0.42, +0.33], 1,867 games, 2022–2026). The ranges hold around it about as well as around the Dec 24 number (players with a stat line, under the floor / over the ceiling: 19.8% / 23.1% before and 20.2% / 22.4% now on 2022–2025; 23.1 / 23.3 and 23.1 / 23.1 in 2026 Weeks 1–15; report only), and the weather step below was fit to what the Dec 22 number missed: Friday's ranks may already carry the forecast (January, J45).
  - Team context held with the week's injury report not in yet (−0.149, 4 of 4) and with Sleeper's numbers moved back to early in the week (a simulation that makes team sums disagree by itself: it holds, but don't read a size from it). On team-weeks without a late scratch, the nearest thing to a weekday page: −0.130.
- **Injury tags:** a player Sleeper has as Out, Doubtful, IR, PUP or suspended projects 0. Since Dec 22, not while the tag is left over from last week: Sleeper's return date is on or before the
  game and it still projects him (an Out or Doubtful tag counts again once the final injury report is due; N197). He then shows the usual number and "was Out". Not tested; of 31 players with an old
  tag on two Tuesdays 22 played, so the number probably runs high. The Cheat Sheet gives the same player half (N196).
- **Floor / median / ceiling** (scripts/proj/ranges.py) centre on the shown number. Players with a stat line, 2022–2025: 17 / 23% below / above at QB, 17 / 22 RB, 23 / 23 WR,
  20 / 24.5 TE (target 20 / 20).
- **Weak spots:**
  - the backtest uses Sleeper's last number before kickoff; a Tuesday number is earlier and a little worse, for Sleeper and for us;
  - step 1's shares were set in early December on 2025, with part of 2026 in view, so the comparison with Sleeper isn't fully unseen (the one with step 1 is);
  - the correction learns one vendor's habits: if Sleeper's projections change, it goes stale (live scorecard, "mix"; refit each January);
  - TE ceilings are beaten 24–25% of the time, not 20%;
  - the priors and input windows of our own number (P1–P5, N2).
- **Kickers and D/ST** (`kProjector`, `dstProjector` in index.html; the same formulas in scripts/proj/kdst_log.py; kdst_v2): every game left, in any league's scoring.
  - **Kickers** (second version, Dec 22 2026; N187): the league average, his team's kicking pace, its implied total, **the spread**, a fixed dome, and outdoor games from
    Week 13 on. Fit on 2000–2025. Tested with each season fit on earlier ones: the better of two kickers 56.8% against 56.3% for the first version over 2004–2025
    (+0.58 points [+0.23, +0.95], 18 of 22 seasons); on 2018–2025 alone +0.14 [−0.37, +0.64], 6 of 8, so most of the gain is on older seasons; 2026 squared error
    −0.262 [−0.535, −0.036].
  - **D/ST** (Dec 2026, unchanged): the league average, the defense's own pace, the opponent's effect and the opponent's implied total.
  - **Against others,** 2018–2025: kickers 56.0% vs Sleeper 53.9%, D/ST 60.3% vs 59.6%, 7 of 8 seasons each; against the weekly expert consensus since October 2020, 55.8% vs
    55.4% and 59.9% vs 59.4%, 5 of 6 each, ranges still reaching 0 (ours has closing lines, their lists are from Friday). 2026 Weeks 3–15 against Sleeper: D/ST 61.7% vs 60.8%
    (+0.9 [−1.8, +2.9]), kickers 53.2% vs 54.6% (−1.3 [−4.5, +1.7]): behind so far.
  - **Scoring:** each past game is scored as Sleeper scores it (Dec 22: blocked kicks are misses; points allowed leaves out safeties and fumbled-kick TDs): points allowed the same in
    all 3,166 D/ST games since 2021, kicker points in 99.8%. Fourth-down stops count in leagues that pay for them: the same count in 3,156 of the 3,166.
  - **Weak spots:** about 3% of a week's differences between kickers and 8% between defenses is predictable by anything tried. Tested and no help: Sleeper or the experts in the mix,
    the spread for D/ST, ratings by stat (sacks, interceptions, points allowed) in place of total points, opponent-adjusted ratings, pace, drives, red zone, fourth-down habits,
    the kicker's accuracy.
- **Streamers** (`scripts/proj/build_streamers.py`): a rank band on the week's slate, on the shown number (N8, backtested 2022–2025 on step 1: 33% of
  listed players usable), with backup floors and reason thresholds (N10–N12). D/ST and K pace pulls: P11–P13.

- **Rest of season** (Scout & Waivers → Waivers → Cheat sheet; redraft/scripts/proj/build_ros.py, redraft/data/projections_ros.json: one file for both sites since they are one; N194–N196; since Dec 22 2026). This week is
  Proj. A later week is his stats a game in the league's scoring × his chance of playing that game, 0 on a bye; kickers and D/ST keep their own model for each week's
  game. Rest of season adds up the fantasy weeks left.
  - **The model** is the redraft site's: a ridge fit per stat and boosted trees for the share of games he plays, from season-to-date, last-4 and
    last-season rates, expected stats, team volume and shares; each stat capped, then combined with his season rate; then where FantasyPros' experts rank him for the rest of the season, and his injury tag (the owner's yes, Jan 1 2027; the ranks are read each morning and never saved or shown).
    The build as it stands, on 2021–2025, top 30 QB, 60 RB, 72 WR, 30 TE after Weeks 4–14, each season by earlier ones (5,760 rows, 496 men; the redraft lab's J157), points a team game left through
    Week 17, a missed game 0: average miss 3.743 PPR points on a Tuesday against 3.899 for the rule the page used before, the site's own model without the ranks (−0.156, 95% −0.226 to −0.090), 3.538 against 3.760 by the weekend
    (−0.221, −0.304 to −0.142); closer in all five seasons both times, least in 2021 and at tight end. About a point of the 4% and the 6% can be a head start: the way the ranks are mixed in was picked on these seasons. After Weeks 1 to 3: its own weights, with his August draft place until the week's list is out (J124).
  - **Injury tags.** The morning's file has one average chance over the games he has left, with that day's tag in it; the page shares it out over the weeks by how many such players were back by then, so the weeks
    add up to the file's total, also once this week's game has kicked off. A tag that came or
    went since the file was built: the share of such players who were back by then alone, one game at a time (2012–2025; IR from 2022, when four games became the
    minimum). Ruled out, Doubtful or suspended: 0 this week, then 35, 56, 67, 72, 73, 75, 75 and 71% (eight games on, and after), never above his chance with no tag. On IR, PUP or NFI: 0
    until he has missed four games, then 11, 20, 28, 35, 42, 45, 42%. Questionable: a small fitted cut for every game.
  - **Old tags.** An Out, Doubtful or Questionable left over from the last game is old until the new week's reports (Wednesday evening, or the evening before a game that comes
    sooner). An old Out or Doubtful gives half his projection this week and the line above one game further along, marked DNP or, if he played in that game, HURT; an old Questionable
    does nothing. A player on IR whom Sleeper projects this week gets the same half.
  - **No team.** A man no NFL team has: 0 this week, and 31% of his number over the games his old team has left (the redraft lab's J125, N344); his row says "no team".
  - **Before the ranks were in** (the model that is now the labs' copy), tested on 2019–2025, each season by models, weights and counts from earlier ones (top 30 QB, 60 RB, 72 WR, 30 TE at Weeks 5–16; 14,795 player-weeks; points per team game left
    through Week 17, a missed game 0), full-sample average miss: 3.88 PPR points with this week's tags, 4.05 on a Tuesday or Wednesday, 4.72 for the season average. QB 5.05, RB 3.80, WR
    3.78, TE 3.13. On tagged players' own later games the counted rates beat one shift over all games left: Brier 0.2175 against 0.2489 (Out and Doubtful, 6 of 7 seasons), 0.1626 against
    0.2051 (IR, 3 of 3). 2026 through Week 15, looked at once, with the first version's tags: 3.87 and, on Tuesdays, 4.00 against 4.73.
  - **Weak spots:** Weeks 1 to 3 have their own, weaker weights; the sharing over the weeks was graded as one average, not week by week with the ranks in; no matchups in later weeks at the four positions (the redraft lab found almost no gain from them); the league's report stood in for
    Sleeper's tags in the test; the half rests on two Tuesdays of the site's logs (73 players, who scored 56% of Sleeper's number); a healthy player's chance is one number for every game left, a
    little low for the next one.

## 3. Role Forecast ("Role Fcst" and "≈ PPG" on the Stats tab)

- **Two numbers since Dec 22 2026** (v3, scripts/backtests/role_v3; N181–N182):
  - **the 0–100 score:** his role this season. Snap share, rush share, target share, air-yard share and PPR points a game, over his last 4 games and his season,
    each also × 4 ÷ (games + 4) so a short season counts for less, plus his last 1 and 2 games against his season (27 inputs);
  - **the ≈ number:** the PPR PPG expected over his next 4 games. The same 27 inputs plus last season's PPG, draft pick and NFL Years 1–3 (37).
  - **Since Dec 24 the ≈ number also leans toward Sleeper's projection for his next game** (N225; dec24_day, part U; data/next-game.json, from every projections run): part of the gap between the two, more while his season is young.
    It is the one input that knows a starter ahead of him went down or is coming back. Used only for the forecast as it stands today; a bye, an old row, a past season or a missing file keeps the number without it.
    The 0–100 score never reads it. **Tested** on 2022–2025, each season by a fit on earlier ones, with Sleeper's numbers moved back to early in the week (21,188 forecasts): average miss RB 3.124 → 3.054
    [change −0.098, −0.042], WR 2.874 → 2.804 [−0.092, −0.050], TE 1.959 → 1.916 [−0.063, −0.025], 4 of 4 seasons each. 2026 through Week 15: −0.079, −0.080 and, at TE, −0.004 (nothing).
    Those seasons had been read by earlier Role Forecast labs, and a close relative of this form had passed on them the day before.
- **One definition of a game:** 1+ offensive snap, or something in the box score. The version before (v2, N59–N60) was fit on season files that leave
  out most games without a touch and shown on one that has them, so it ran high.
- **Fit:** one ridge per position, 2013–2025. **Data needed:** "rf" on each player in the season file (scripts/build_stats.py). Past seasons don't have it until
  they're rebuilt, so they still show v2.
- **Tested,** 2020–2025, each season by a fit on the seasons before it, every forecast from a player's first game (31,385):
  - **Average miss:** RB 3.33 → 3.21, WR 3.06 → 2.92, TE 2.09 → 1.97 PPG; 6 of 6 seasons at each; also closer on the earlier labs' windows (4th game on, 4 left).
  - **2026 Weeks 1–15:** 3.28 → 3.13, 2.93 → 2.74, 2.02 → 1.87.
  - **The score alone,** three positions pooled: 2.855 → 2.801.
- **Weak spots:**
  - WRs run 0.18 PPG high on 2020–2025 (the plan allowed 0.15; shipped as a stated exception), nearly all of it on forecasts of 4–10 PPG: said 4.96 / 6.97 / 8.99, did
    4.50 / 6.53 / 8.44. Above 10 they're on the mark. TEs run 0.39 high in 2026;
  - a player who leaves a game early drops for a week (his last game is an input);
  - a player traded mid-season keeps shares from both teams;
  - the Weekly Report's role score and the card's rest-of-season finish odds still use the older forecast, the one they were graded on (N183); how often the odds say a player
    "missed half" waits for the January rebuild of the 2016–2025 files.

## 4. Rookie tabs: usage, tags and hit odds

- **Inputs:** usage per game (WR 2.2 × targets + catches + 0.12 × yards + 0.5 × TDs; RB carries + 2.5 × targets; TE
  targets + 10 × snap share; N61) and log draft pick (undrafted = 262, P16).
- **Target:**
  - WR / RB: a 12+ PPG season in Years 1–3;
  - TE: a 12+ season in any year (TEs at 1.5 a catch);
  - elite odds are a rescale of the 12+ score.
- **Fit:** logistic per position and window (Weeks 1–4, 1–8, season), trained on settled classes (N66).
- **Classes:** 2015 on (N68).
- **Tested:**
  - **Leave-one-class-out** for the usage scores. Refitting the WR weights did worse; TE's ×10 was flat from 5 to 30.
  - **Walk-forward 2019–23** for the odds model's target choice (N66).
  - **Tags:**
    - BUY: 13 of 21 hit, against about 7 expected.
    - MISSED: Round 1–3 WRs 5 of 35.
    - JUMPED: RB 11 of 14 (N63–N65).
  - **Scout tests 1–5 (Dec 8):** no rookie tag beat the odds the site already shows, so the tags were retired from
    Buys & sells. They still show on the tabs.
- **Weak spots:**
  - RB's 2.5 weight (R34);
  - the tag cut points (R35);
  - the comps weighting (R36);
  - the 2013–2014 classes not used (R37).

## 5. Year 2–3 odds (player card, Rookies tab)

- **Inputs:**
  - WR / RB / QB: our prospect odds (`pdl`); TE: log draft pick;
  - plus rookie usage or PPG and games share (N23–N24).
- **Target:** best PPG of Years 2–3 at the hit mark: WR 14, RB 15, TE 12 (1.5 a catch), QB 20 (6-point TDs) (N28).
- **Fit:**
  - L2 logistic, C 0.3 (QB 0.03; N22);
  - a stage 2 in-season update from his team's game 4 (N25, N31–N34);
  - a median regression for projected PPG (N30).
- **Classes:** 2011–2023 (TE 2013–2023: snap data; N21).
- **Tested:** leave-one-class-out. The canonical scorecard is NOTES 6a (pinned Dec 7; do not re-derive): AUC at season
  end (one row per player) WR 0.914, TE 0.893, RB 0.795, QB 0.805.
- **Weak spots:**
  - RB is the weakest; Day 3 backs with productive rookie years are over-rated, with no fix clearing zero (Fable
    brief 34, NOTES);
  - QB odds were over-spread (brief 35), fixed with C 0.03 (N22); rookie QBs with 6–10 games are still under-read, and
    lab 54's recency input passed and is queued (NOTES F6);
  - seven settings have no source (R13–R19).

## 6. Prospect models (Prospects tab, Draft Board)

- **Inputs:**
  - WR: rank among the class's WRs, early declare, early breakout (N50–N51);
  - RB: log pick, college reception share, a Day-3 no-forty flag (N54);
  - TE: log pick, pounds over 258, capped receiving-yard share for 17+ (N55);
  - QB: log pick, college rushing-yard share (N56).
- **Target:**
  - WR / RB / TE: a hit season (WR 14+, RB 15+, TE 12+, with a second mark) at any point once a class has 2 NFL
    seasons;
  - QB: Years 1–3 (N47–N48).
- **Fit:** L2 logistic (RB: ridge then a one-input logistic); fit strengths in N49.
- **Classes:** settled classes from 2011.
- **Tested:**
  - leave-one-class-out for every settled class's odds;
  - **TE v2:** 12+ AUC 0.857 against 0.840 for pick alone (N55);
  - **RB no-forty flag:** 15+ AUC 0.796 → 0.817 (N54);
  - **audit:** about 50 changes were tested leave-one-class-out against the live odds, and none helps WR, TE or QB
    (NOTES, prospect models). The limit is the number of hits, not the choice of stat.
- **Best-two-seasons projection (`b2s_proj.py`):** ridge, graded each class held out (N57). Prospects 2.0 reads its points off its odds instead: the middle outcome, and for quarterbacks a chance to play with points if he does (N321, J130).
- **Weak spots:**
  - the hit-season rule (R26);
  - fit strengths recorded without their tested values (R27);
  - the WR input forms (R28; NOTES F2 decides the breakout form in February);
  - the Breakout Score terms (R29);
  - the tier cut points (R30).

## 7. WR next-year odds and the sell table (player card)

- **WR next-year odds** (`scripts/age/next_year_wr.py`, N72): logistic on this season's PPG, age on Sep 1, last
  season's PPG and a no-last-season flag. Picked in advance and tested three ways (each season held out, walk-forward,
  and older seasons). Log loss 0.627 → 0.593, AUC 0.63 → 0.73 against the age table. RB and TE keep the table.
- **Sell table and flags** (N93): next-year 12+ rates by age and PPG band from data/age-curves.json; SELL NOW / SELL
  WINDOW ages are the owner's rules. The table is refit each January (NOTES J1).

## 8. Rookie pick odds (Trade Chart, Draft Board, pick cards)

- **What:** Hit / Starter only / Bust rates by rookie-draft slot, superflex and 1QB (N69–N71).
- **Method:**
  - NFL draft classes in rookie-draft order (RBs moved up 18 picks; the 1QB QB shift chosen from the data);
  - grouped by slot;
  - pooled so a later group never shows better odds.
- **Classes:** 2015–2023 until the January rebuild, when the first class becomes 2011 (the owner's 2011 floor, Dec 28 2026; NUMBERS N69, R75); the last class is still open (NOTES F7).
- **Weak spots:**
  - the outcome is a career best, so older classes had more seasons (F7);
  - the TE Starter mark and the RB shift have no source (R38–R39).

## 9. Playoff odds (League tab)

- **Method:**
  - 2,000 seeded season simulations from today's records;
  - once four weeks are played, each team's scoring mean is the redraft pages' own: points so far and the lineup it can field for the weeks left, with a draw for how unsure that still is (N345; held for September 2027);
  - through Week 3, or when a file doesn't come, it blends its points per game with a Win Now lineup term (P6, P10); spread and stand-ins are
    P7–P9;
  - a trade moves its two teams by the points a week their best lineups gain or lose, counted in full (N345); through Week 3 by their Win Now change;
  - league division rules apply (N87).
- **Tested with the lineups in** (J149, 1,179 finished seasons of public leagues, 2021–2025, after Weeks 4 to 12, no divisions): making the playoffs +7.8% over records alone, the older formula +6.7%; closer in all five seasons;
  said 95%, 95% happened (the older formula 91%). Byes and titles on 981 other finished seasons (J159): byes +6.2% over records alone, and they ran true; titles +2.6%, closer in all five seasons, but a chance over about 30% ran about 5 points high in four of them (said 34%, 29% won; 2024 ran 7 low), and again on 1,484 more (said 34%, 28% won; J161). A change that mended that was no better than records alone in two of five seasons, so the pages show no title chance until the playoffs start.
  Leagues with divisions (J158, 642 seasons) +5.4%, leagues of 15 to 32 teams (583) +7.5%, where the lineups add too little to show. With divisions and no rules of its own saved, each division's winner is in and seeded first, Sleeper's rule: it named the real field in 92 of 100 league seasons, the overall table in 80.
  The older formula got the same projected lineups there;
  the League tab fed it market values, which no lab has tried, so the gain over the live tab itself isn't known.
- **The older formula, tested** (Dec 10 backtest, then lab 59 with the page's own code; skill over a records-only baseline, Week 3 to the
  second-to-last regular-season week):
  - **No divisions (6 league-seasons):** playoffs +15.4%.
  - **All 10:** +8.5% equal-season, +6.9% pooled.
  - **Seasons where a league's division rules match Sleeper (2):** about even (−1.7%).
- **In the playoffs, Title odds** add up every way Sleeper's bracket can still go: this week's games at Matchups' chance, later rounds by points so far and the lineup each team can field in the weeks left, with 0.8 of the difference (J163: on 1,725 finished league seasons of 10 to 14 teams without divisions, seen on the eve of the playoffs, teams given 44% won 43%; the older season strength said 56 and they won 47; in bigger leagues and ones with divisions the 0.8 was a hair behind the older form, 0.1150 against 0.1147 squared, so a favorite there may read a few points low). Since Dec 22, a finished round Sleeper hasn't
  settled goes by its scores (the same as Sleeper in 249 of 249 of the owner's leagues' finished games).
- **Weak spots:**
  - the lineups add too little to show in leagues with divisions or 15 to 32 teams (J158); leagues under 10 teams aren't tested with them in;
  - one empty roster, or one team without a lineup to go by, sends the whole league back to the formula without lineups;
  - P6–P10 untested (through Week 3 only, from September 2027);
  - the Win Now term can't be backtested (no stored past lineup values).

## 10. Weekly Report (risers / fallers, hot / cold, starter odds, finish ranges)

- **Role risers / fallers:** a change in the role score between his last 3 games and earlier games (N36–N38). Expect
  next uses keep shares fit on 2016–2022 and tested on 2023–2025: miss 3.59 / 3.54 against 3.96 / 4.03 for season PPG
  (N39).
- **Starter odds:** a logistic of finishing at starter level over the next 5 weeks, fit 2016–2021 and tested 2022–2025.
  Brier skill RB 28%, WR 26%, TE 26% (N43).
- **Finish ranges:** the 100 nearest past player-weeks. Brier skill 10.0% / 10.3%, positive every season (N45).
- **Weak spots:** the list cut points were never compared (R20–R25).

## 11. Schedule Edge (matchup rating)

- **Edge, the default since Dec 22 2026** (`seEdges` in index.html; scripts/backtests/sched_edge_v2; N184–N186): points a game a team's whole position group should score
  above or below its own average. Each game weighs:
  - the points the defense allows there above average (× games ÷ (games + 4)) and what it allowed last season (× 4 ÷ (games + 4));
  - the betting market's view of that defense (its opponents' implied totals, last 6 lines), home or away, playing indoors, and the spread both teams' recent lines point to;
  - where the game's own line is posted: the implied total against the team's usual, and the posted spread, in place of the two market estimates.
- **Two rules in how it's built:** a defense's ratings leave out its games against the team being rated; market, home, roof and spread count only as far as they differ from the
  games the team has already played.
- **A single week with posted lines** keeps the older formula (N89): the new one was better by 0.010, in 7 of 12 seasons, short of its bar.
- **Raw FPA and PAE** are still there, unchanged. D/ST and K are separate models.
- **Fit:** one ridge per position, 2002–2025. **Tested** on 2014–2025, each season by a fit on the seasons before it (rank correlation with real points):
  - next 4 weeks 0.092 → 0.131, 12 of 12 seasons; 1–3 weeks ahead, no line, 0.087 → 0.121, 11 of 12; 2026 next 4 weeks 0.103 → 0.186;
  - the 8 easiest next-4-week schedules beat the 8 hardest by QB 2.1, RB 2.8, WR 3.5, TE 1.2 real points a game (raw points allowed: 1.2, 2.1, 2.4, 0.9).
- **Weak spots:** this was the second look at 2014–2025 (the first form's next-4 view didn't pass); the size it shows runs cautious (real gaps are about 1.2 to 1.6 times it);
  closing lines stand in for a Tuesday's.

## 12. Strategy tags (C: / R: BUY / SELL on the chart and card)

- **Method:** redraft rank against dynasty rank, starter ranges, value floors, injury and age rules (N85).
- **Tested:**
  - the rules were trimmed after a 2020–2025 backtest;
  - the rebuilder's young BUY passed a pre-registered test (62% right, edge +6.6);
  - each tag shows its own record on the page.
- **Weak spots:** the individual cut points (R42); the team-type labels the tags use (N94, R44).

## 13. Weather tab (Weekly → Weather)

- **What it shows** (Dec 23 2026; `renderWeather` in index.html; N202–N204): this week's games with a live forecast from the hour of kickoff on, and what that kind of weather has done to fantasy points.
  The tab only shows; Proj takes a share of the same numbers by itself (section 2).
- **The change in points** (scripts/backtests/weather_report, data/weather-effect.json): every regular-season game 2000 to 2026 Week 15, 5,080 outdoors with the weather measured during the game and 1,745
  indoors. Each game and position: points (full PPR; the site's standard for K and D/ST) ÷ the same players' averages in their other games that season, minus 1. Least squares on yes / no terms, all at
  once: a little rain, rain, heavy rain, snow, heavy snow, wind 10–19, wind 20+, 21–32 °F, 20 °F or colder, above 85 °F, indoors. The reference is an ordinary day outdoors.
- **A game adds up its parts.** Its level is the passing game's sum (QB, WR and TE pooled): −10% or worse Big, −5% Some, −2% Slight.
- **Tested:** each season 2010–2026 by parts fit on the seasons before it (3,129 outdoor games): Big games came in −13.8% [−16.4, −11.0] where −14.6% was expected, Some −6.7 / −7.7, Slight −3.0 / −2.8,
  None −0.5 / −0.1. For one game it says little: the correlation of the sum with what happened is 0.15.
- **The forecast:** Open-Meteo's, asked for by the visitor's own browser. How good it has been on 2022–2026 games: of those called wet on game day (a 50% chance or 1+ mm) 64% were; a day ahead 1+ mm came
  true in 63%, 6+ mm in 27% (11 games).
- **Weak spots:** two sources of measured weather meet at 2021; the older one is an hourly station reading, the newer a weather model's average over a few miles, which finds small rain in more games. Heavy snow
  is 32 games and 20+ mph wind 103. A roof that can open counts as closed (N180's reason; those stayed shut in about 8 games of 10 since 2021).

---

**Not models:** the trade card's "Would you take it?" weights are stated on the card as judgment calls (N86). Scout's
lists filter on injury reports and depth charts (N97). Display choices are listed as such in NUMBERS.md.

**Where to start an audit:**
1. NUMBERS.md's rework list. Every hand-set number with no comparison on record is there, with the test it needs.
2. NOTES.md section 8 and the January / February lists, for what is queued.
3. The lab folders. Each has its plan (filed before the run), its script, its printout and a README with a "Where I'd
   look hardest" section.
