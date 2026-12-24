# J39. Neutral-site games, with J30 (old team codes)

Filed Dec 23 2026 with its code, in one commit, before any run on real results (rule 10). Owner: "yes" to writing the code; nothing runs until Week 18 is over. Reviewed by Gemini and Fable the same day; their points and what came of them are in
../jan_more/PLANS.md. The script refuses to score before the 2026 regular season is final (season_final.py) and prints stamp.py's line first.

**What's wrong.** The schedule file names a home team in games abroad, and build_proj.py gives it the home edge. It also trusts that file's roof: for 2025's games abroad it holds the listed home team's own US stadium, and for 2026 it calls Melbourne, Paris and Munich domes, which are open-air.

**Size.** 65 regular-season games since 2013, 7 in 2025 and 9 in 2026, every one already played. So **no projection on the site is wrong because of it today**, and nothing needs to go out before January. The home flag moves a QB 0.52 points, others 0.02–0.07; the indoor flag QB 0.44, WR 0.47.

**Do.** `is_home` = 0 for both teams when `location` is "Neutral"; the roof from stadiums.json by stadium. That file already has 2026's nine right: Melbourne, Paris and Munich open, Madrid's Bernabéu retractable. For a retractable roof the schedule file's open / closed is kept (it says closed for Week 9), as at the five US ones. So no neutral game is made outdoors just for being abroad. And the 2025 games' real stadiums are given by hand from the league's schedule (`REAL_2025`, neutral.py). Two of 2025's roofs are wrong for it: Week 1 (São Paulo, listed as a dome) and Week 10 (Berlin, listed closed) were open-air. Week 11 (Madrid) is listed as the home team's outdoor stadium, and the league's game book for that day says "Retractable Roof - Closed", so it goes in as closed. Rio 2026 is marked `open`, which the builder already reads as
outdoors (`is_dome` counts only dome and closed). With J30 (the old team codes), in one rebuild, each reported alone.

**Test.** Walk-forward error by season, before and after, reported. It stops only if error is worse with its range clear of 0: "not worse in every season" would fail by noise. With 130 team-games it can't be shown to help, and doesn't need to be.

**Where I'd look hardest for my own error.** Some "Neutral" games are moved home games (weather, a stadium in use), where the listed home team may have had the crowd. Read Dec 23, with Fable's list: six of the 65 are moved US home games, Buffalo at Ford Field (2014, 2022), San Francisco's three in Arizona (2020) and New Orleans in Jacksonville (2021). They lose the home edge too: the team wasn't at home, and the crowd was thin or absent.

## The code
- `neutral.py`: the fix itself, `fix(games)`. It moves to scripts/proj/ if it goes live.
- `lab.py --prep`: the games it touches. Dec 23: 65 neutral games, six roofs change (2025: Los Angeles in Week 1, Indianapolis in 10, Miami in 11; 2026: Melbourne, Paris, Munich). Two old stadiums, Toronto and Twickenham, aren't in stadiums.json and keep the file's roof, which is right for both.
- `lab.py --check`: the real training rows of each build, no projection. **Run Dec 23:** the home flag changes on 591 rows and the roof on 120, all in neutral games; no line changes. The old codes give back 2,184 rows (Rams 486, Chargers 576, Raiders 1,122), the number J30 was filed with; none are lost.
- `lab.py --score`: today's builder, each fix alone, and both, 2014 on, each season from the seasons before it. It says STOP only if error is worse with its range above 0.

**After a pass, in the same change** (each reads the schedule file's home team or roof): scripts/proj/build_lines.py (data/lines.json, which Schedule Edge and the kicker projection read), scripts/proj/kdst_log.py, and the redraft site's copies. ros_model.py takes the team codes only. Each with its own before and after, and Gemini's pass.
