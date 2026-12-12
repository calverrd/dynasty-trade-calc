# Lab 51: the QB 8-game cap alone, and where the RB N3 flag's edge comes from (Dec 12 2026; Gemini's spec)

Plan filed before the run (time and hash in the builder's lab log). Lab only.

**Part A (a filed test, chosen after lab 49, so a pass would only be a lead for F6).** y2_model.py's own code on the
Dec 8 cache (step 0: all 892 QB rows match data/rookie-y2.json). Shipped pre-draft odds and PPG; the games share
gp / k replaced by min(gp, 8) / min(k, 8).
- 20+ season end held out: 0.4742 -> 0.4650 (-0.0092; 90% -0.0388 to +0.0148), 8 of 13 classes.
- 16+ +0.0038 (worse); walk-forward 2016+ 20+ -0.0141 (6 of 8); Games 8 / 12 +0.0005. Rule: no.
- The gain is 2015 (-0.2157) and 2017 (-0.1734). It lifts late or hurt starters (Watson 28% -> 52%, Goff, Purdy,
  Foles, Tua, Burrow) and lowers rookies who started every game and hit (Wilson 45% -> 31%, Tannehill, Carr, Dalton,
  Prescott, Wentz, Lawrence): with the cap, 8 games count the same as 16.
- QBs with 6-10 rookie games: 20+ said 15% -> 24% (33% did); 16+ said 30% -> 35% (33% did).

**Part B (read-only, no rule).** Lab 44's replica of N3 (302 settled RBs, 2011-2024), 15+ held out -0.0025.
- By era: 2011-15 +0.0011, 2016-19 -0.0073, 2020-24 -0.0022. Without its best class (2017): -0.0019 (90% -0.0048
  to +0.0011).
- Helps most: Day 3 receiving backs, a few points each (Riddick 2013 9% -> 14%, Pollard, Kyren Williams, Achane,
  Hunt). Hurts most: Bernard 2013 (flagged, missed), Rachaad White, James White (22.2, just past the cutoff, hit),
  Edwards-Helaire (flagged, missed), DeMarco Murray.
- Boundary: 7 backs with a top-quarter best reception share drafted at 22.0-22.3; 2 hit 15+ (29%; flagged backs 43%).
- No flagged back is a fullback in nflverse's draft picks; 18 backs have no best reception share (never flagged).

Files: l51.py, l51_out.txt.
