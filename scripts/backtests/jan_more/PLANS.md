# Seven more January items (J32 to J38): plans, drafted Dec 23 2026

Owner, Dec 23: "yes. write the plans for january." They come from a read of about 50 public fantasy projects against this site.

**Status: drafts, nothing registered.** Rule 10 wants a plan and its scoring code in one commit before the first run. The code isn't written, so each section
moves into its own folder with its script, and is frozen there, after Fable's review of the plans (JANUARY_PROCESS §3, "before the first run") and Gemini's.
No number, model or page changes from this file.

**Every item was looked at once already, with no plan filed.** Those looks are listed under "Seen" and count as peeks: the data they used can support a
result, but can't be the only thing that decides it. Each plan names data the peek didn't touch.

## Order, budget and odds

| Item | What it would fix | Dataset (REGISTER cap: 8 a year) | Looks | Chance to pass | When |
|---|---|---|---|---|---|
| J38 Neutral-site games | a bug: a "home" edge and the wrong roof abroad | weekly projections, bug fix | 0 | not a test | January, same rebuild as J30 |
| J33 Tuesday lines, part A | what our backtests overstate by grading on closing lines | weekly projections, audit | 0 | report only | January, **before J7 is read** |
| J32 Real rookie draft order | the pick odds' stand-in for rookie draft position | rookie drafts (new) | 2 | 85% / 70% | January |
| J35 FantasyCalc's own adjustment | uneven trades graded on FantasyCalc values | trade log | 1 | 45% | January, owner decides (P15 is his) |
| J37 "Will he last to my next pick" | the Draft Board's yes / no answer | rookie drafts (new) | 1 | 85% | decided on 2027 drafts, May |
| J33 part B, Tuesday lines in the fit | the projection itself | weekly projections, **full** | 1 | 20% | 2028, unless a slot opens |
| J34 Questionable teammates | targets and carries a doubtful teammate leaves | weekly projections, **full** | 1 | 25% | 2028, unless a slot opens |
| J36 Wind gusts | windy games | weekly projections, **full** | 1 | 20% | log from now, decide after the 2027 season |

The weekly set has its 8 looks for 2027, the lowest at 35%, so under the owner's rule (highest chance first) J33 B, J34 and J36 wait. If active odds Stage A
fails, Stage B and the role / body-part look can't run and two slots open; J34 can't use one, since it needs Stage A too, so J33 B is next in line. If the owner
would rather have J34 in 2027, it has to replace one of the eight. That is his call and is written in REGISTER before anything is scored.

**The same for every plan below**
- Ranges: 3,000 bootstrap draws, 90%, by season-week (weekly), by draft (rookie drafts) or by trade; divided over the looks named (Bonferroni).
- Beat **today's version**, not a weaker one. Weekly items: squared error on bias-matched numbers, and bias not moved away from 0 by more than 0.05 PPR.
- Step 0: the script reproduces today's number from the live files before it scores anything. No match, no test.
- Print every block's window, seasons and rows; show that the change moves at least one number; inject one bad input and show that it is caught.
- No league, manager or draft IDs in any file here. A verdict starts with stamp.py's line.

---

## J32. The real order of rookie drafts

**Question.** The pick odds (data/pick-odds) have no past rookie draft position to rest on, so N71 stands in for it: NFL pick order with RBs moved up 18 (R39: "against
the few seasons of real rookie ADP that can be found"). Sleeper has the real drafts. How far off is the stand-in, and what do the odds look like with it fixed?

**Rows.** Finished rookie drafts in dynasty leagues the trade log already knows, and the same leagues in earlier years (`previous_league_id`). A rookie draft: at
least 75% of its picks from that year's class, 12+ picks, 8–14 teams for the main test, no keepers. Superflex and 1QB apart. Classes 2021–2026: Sleeper has almost none before
(2 superflex drafts each in 2019 and 2020), which is the reason for the window (rule 5).
**Not used to decide:** the 335 drafts of the first look. Its file kept no IDs, so a draft is dropped if its pick list matches one of them exactly.

**Forms (k = 2, superflex decides).** S1: one RB shift, refit. S2: a shift each for RB, TE and QB. Shifts chosen on the other classes, scored on the class left out.
1QB is fit and reported the same way; it decides nothing below 100 drafts.

**Measure.** Average gap between a player's real average slot and his slot in the stand-in, over players drafted in at least half the drafts; and rank agreement.

**Pass.** Smaller gap than RB 18 with its range below 0, better in at least 5 of 6 classes. S2 has to beat S1 the same way, else S1. Then `build_pick_odds.py` is rebuilt with it,
every changed cell is listed, and the owner decides. The hit rates themselves aren't tested here: only which players sit in which group.

**Seen (Dec 23).** 335 rookie drafts from 110 leagues. Superflex gap by RB shift: 0 → 5.91, 18 → 5.35, 24 → 5.26, 30 → 5.18, **36 → 5.12**, 42 → 5.16. With TEs down 20 as well, 4.93.
1QB (139 players, 2024–26): 6.68 at 18, 6.20 at 42 or more. Best shift by class 60 / 39 / 42 / 21 / 36 / 48, so the exact number is soft. Odds rebuilt at 36: superflex picks 9–12, 54% → 50%;
5–8, 54% → 56%; 1QB 5–8, 61% → 53%; most others within 4 points.

**Checks.** At RB 18 the rebuild equals the live file cell for cell (it did). A draft with a third of its picks veterans has to be thrown out by the filter. Sleeper calls: about 1,250 for 110
leagues, 8 a second; 600 leagues is under 20 minutes on GitHub Actions.

**Hand-set.** 75%, 12 picks, 8–14 teams, half the drafts, 100 drafts for 1QB.

**Where I'd look hardest for my own error.** The leagues aren't random: they are reached from a few seed leagues, so their managers may draft alike. Split them by seed and by size and see whether the best
shift moves. And 2022–2026 classes drive it: if RBs went earlier only lately, one shift for 2011–2023 classes is wrong in the other direction.

---

## J33. Lines as they stood on Tuesday

**Question.** The projection is trained and graded on closing lines, but the page shows a Tuesday number built on Tuesday's lines. METHODS lists this as a weak spot. How much of what the backtests credit
to the lines is there on a Tuesday?

**Rows.** The git history of nflverse's schedule file holds the lines as posted, many commits a day. The last commit before Tuesday 3 p.m. Eastern of each week. Seasons 2021–2025, Weeks 2–18, walk-forward;
2020 has only 85% of the lines and is reported apart; nothing exists before (rule 5). 2026 Weeks 2–18 are a check, not a decider (already a veto season).

**Part A, an audit (no look, no pass rule).** The shipped model, trained as today, scored three times: closing lines (what we report), Tuesday's lines (what the page had), and no lines (each team's season average).
Report squared error, bias and start / sit pairs by position, and the share of the lines' gain that is left on a Tuesday. METHODS and How it works take that number.
**J7 depends on it:** J7 is judged on `tdgm`, so its January read is done on Tuesday lines as well as closing ones, and if the two disagree the Tuesday one is what the page can use.

**Part B, one look (waits for a slot).** One extra shrink on the line inputs: distance from the team's average so far, times s, with s fit on earlier seasons only. Pass: squared error lower on Tuesday-built numbers with its range
below 0, at least 4 of 5 seasons, bias rule kept.

**Seen (Dec 23).** Even weeks 2–16: every line present 2021–2026; the commit used was 0.2 hours old in the middle case, 15.7 at most. From Tuesday to kickoff a team's implied points move 0.73 on average, and 2 or more in 7% of
cases. No projection has been scored on them. Lines for later weeks are in the history only for some seasons (next week: 38% in 2021, 93% in 2023, 90% in 2026, about none otherwise), so Schedule Edge's look-ahead can't be tested this way.

**Checks.** The commit's time, not the file's date, sets "as of"; a test plants a line posted at 3:01 p.m. and it must not be used. On Sunday's last commit the lines equal today's file.

**Hand-set.** Tuesday 3 p.m. Eastern (near when the refresh runs).

**Where I'd look hardest for my own error.** A commit can carry an old line: check that lines do move within the week. Injury tags have the same fault (the backtest knows Sunday's), and this doesn't touch it, so don't call the result
"what a Tuesday number is worth".

---

## J34. Questionable teammates

**Question.** When a teammate is out, the model gives his share of targets and carries to the others (`vacated_target_share`, `vacated_carry_share`), but only for players ruled Out or Doubtful. A Questionable player counts as fully
there. Does counting part of him help?

**Runs only if active odds Stage A passes.** Its winner gives each player's chance to play from his tag and his practice week.

**Rows.** The live builder's own training frame, 2013–2025, walk-forward from 2018, on the offensive-snap grading set. Weekly injury reports with practice status cover all of it. 2026 is a veto only.

**Form (k = 1).** Vacated share = the sum over teammates of share × (1 − chance to play). Out stays 1, no tag stays 0. The rest of the model is unchanged.

**Pass.** Squared error lower on teammates of a Questionable player who has a real role (15%+ of targets or 30%+ of carries), range below 0, at least 6 of 8 seasons; not worse on everybody.

**Seen (Dec 23).** 2016–2026: 1,606 Questionable players with a real role, 9 a week; 23% sat (no practice 48%, limited 21%, full 6%). No projection was scored.

**Checks.** Only reports published before the as-of time. The player himself is left alone: that is Stage B, and the same information must not be charged twice (Sleeper's half of the blend may already have it: run the double-discount check on
teammates too). A made-up 0% chance must give exactly the Out number.

**Hand-set.** 15% and 30%.

**Where I'd look hardest for my own error.** Power. The average effect is a quarter of an Out, on 9 players a week, so "no difference found" is the likely result even if it's real. Work out the smallest gain the test can see before running it; if that is larger
than a quarter of the Out effect, don't spend the look.

---

## J35. FantasyCalc's own adjustment for uneven trades

**Question.** On FantasyCalc values the page grades a 2-for-1 with KTC's curve at 0.15 strength (P15; lab 62 found 0.15–0.25 about right). FantasyCalc's own calculator uses a different rule. Does that rule make real uneven trades look fairer?

**The rule, as its public page computes it:** only when the piece counts differ. The side with fewer pieces is credited, over the k smallest pieces of the other side (k = the difference, smallest first, i = 0, 1, …): floor(min(0.6982 × value, 753 + 0.23 × i)).

**Rows.** The trade log, lab 62's filters and trade-date values. Decided on trades made **after Dec 23 2026**, two-team, player-only, piece counts different; at least 300. The market on Jan–Feb trades may differ from the season's, so
the result is also shown by month.

**Form (k = 1).** FantasyCalc's rule in place of the 0.15 curve, FantasyCalc mode only. KTC mode and Blend's KTC half stay.

**Measure and pass.** Lab 62's: the median gap between the sides, in %. Lower than the shipped rule's by trade bootstrap, 95% range below 0, and the average signed gap closer to 0. A pass is a recommendation: P15 is the owner's setting.

**Seen (Dec 23).** On 65 uneven Nov–Dec trades the two rules differ by 8.1 points in the middle case, 23.7 at the 90th percentile, and name a different winner in 8%. Which one is fairer wasn't scored.

**Step 0.** The formula against the live calculator: 10 trades typed in by hand, equal to the point. If the site has changed it, use what it does now and say so here.

**Hand-set.** 300 trades, Dec 23.

**Where I'd look hardest for my own error.** "Real trades are fair" is the assumption under both rules, and people who trade with FantasyCalc open will make trades that look fair on it. A pass shows agreement with how people trade, not that the credit is right.

---

## J36. Wind gusts

**Question.** Sustained wind was tested in the Dec 17 weather lab and adds almost nothing once the line is in. Gusts were left out on purpose then. Do they say something the line doesn't?

**Now, no test:** the shadow weather log keeps the strongest forecast gust in each game's window (`gust_mph`; weather.py, its test, this branch). No page or projection reads it. It has to be on `main` to run there.

**Form (k = 1), after the 2027 season.** Passing games lose b points per mph of gust above 20, fit on earlier seasons, QB / WR / TE together. Rows: the forecast provider's archived day-ahead runs, 2021–2026, plus our own log. Graded on the **day-ahead** forecast, never the
observed weather or a near-kickoff one: the rain term passed on the second and failed on the first (N133).
**Pass:** squared error lower in games with gusts of 20+, range below 0, better in 5 of 7 seasons, bias rule kept.

**Seen (Dec 23).** In another public model's own results (549 open-air games, 2023–2025), games with gusts of 24–30 mph finished about 3.7 points under the betting total (50 games). Those were not day-ahead forecasts, and nobody chose the cut in advance.

**Hand-set.** 20 mph.

**Where I'd look hardest for my own error.** 50 games. And gusts come with cold and rain: put both in the base before crediting the gust.

---

## J37. "Will he last to my next pick"

**Question.** The Draft Board answers this with a yes or a no, by running the market order forward exactly. Real drafts spread out. Can it give a percent that holds?

**Form, frozen here (k = 1).** For a player still there at pick a, the chance he is there at pick b: from the real rookie drafts of his class and format, count how often a player at his market slot (± 2) who was there at a was still there at b, and pull that toward a normal curve with
weight 4 (the curve's spread by slot: 0.8 for slots 1–3, 1.5, 2.1, 2.9, 4.3, 5.0 for 25–36). The draft being scored is never in its own counts.

**Rows that decide.** Superflex rookie drafts of the **2027** class, 10–14 teams, May 2027, at least 60, with the 2022–2026 drafts as the counts. Nothing that decides has been seen.

**Measure and pass.** Brier score for "still there 8 picks later" and "at your next pick", against the normal curve alone and against today's yes / no: better than both, range below 0; and every 10-point group with 200+ cases within 5 points of what happened. If it passes, the board shows the
percent, superflex 10–14 teams only. 1QB and bigger leagues keep yes / no until they have 60 drafts.

**Seen (Dec 23).** 266 drafts, each left out in turn, 17,897 cases, 46% lasted. Brier: base rate .248, normal curve .162, this form .150. Said 5 / 16 / 38 / 64 / 82 / 95%, happened 7 / 15 / 38 / 65 / 80 / 95%. Weight 4 was picked on these drafts.

**Where I'd look hardest for my own error.** Real slots come from finished drafts of the same class; on the first day of draft season there are none, so the live version has only market order. Score that version too, by date: it's the one people will use in the first week.

---

## J38. Neutral-site games (bug fix)

**What's wrong.** The schedule file names a home team in games abroad, and build_proj.py gives it the home edge. It also trusts that file's roof: for 2025's games abroad it holds the listed home team's own US stadium, and for 2026 it calls Melbourne, Paris and Munich domes, which are open-air.

**Size.** 65 regular-season games since 2013, 7 in 2025 and 9 in 2026, every one already played. So **no projection on the site is wrong because of it today**, and nothing needs to go out before January. The home flag moves a QB 0.52 points, others 0.02–0.07; the indoor flag QB 0.44, WR 0.47.

**Do.** `is_home` = 0 for both teams when `location` is "Neutral"; the roof from stadiums.json by stadium, with the 2025 games' real stadiums added by hand from the league's schedule. Same rule in Schedule Edge and wherever else both files are joined. With J30, in one rebuild, each reported alone.

**Test.** Not worse in walk-forward error on every season it trains on. With 130 team-games it can't be shown to help, and doesn't need to be.

**Where I'd look hardest for my own error.** Some "Neutral" games are moved home games (weather, a stadium in use), where the listed home team may have had the crowd. List all 65 and read them.
