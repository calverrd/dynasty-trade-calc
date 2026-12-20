# Near-miss retests (pre-registered Dec 20 2026, before any run)

The owner asked (Dec 20) to retest every lab result that narrowly missed, "from all angles", to see which can be
reworked to fit our models. Lab only, on `swarm/dec-updates`: no `data/` file, model script or page change. The
playoffs pause holds, so anything that passes becomes a January challenger.

## Rules for every item

- **Same rows, labels and scoring as the original test.** Each item's original script is reused (exec'd or imported),
  never rewritten.
- **One look per variant.** Each item lists its variants here before the run; the item's range is Bonferroni-widened
  by its variant count k.
- **A pass gets the follow-up checks test 4 got, before it's called real:**
  - both eras;
  - walk-forward;
  - who it moves most;
  - one stress variant.

  Those checks are labelled as written after the result.
- **Hand-set numbers** in a variant (cuts, windows, gates) are named here; any that ships gets a NUMBERS row.

## Items (original result → variants; k)

1. **ESPN in the QB weekly blend** (J24; was −0.020 held out, crossed 0 walking forward). Rows: Sleeper-projected rows,
   2022–2025, `espn_proj_lab/j24_step1.py`'s frame. Score: page MAE, walk-forward (weights fit on earlier seasons only),
   week-cluster bootstrap.
   - a) a fixed one-third weight each (no fitting);
   - b) ESPN weight capped at 0.5;
   - c) ESPN replaces only our model's half;
   - d) the median of the three.

   k = 4. The pregame check (Dec 19 snapshot vs a post-game fetch) still gates any ship.
2. **WR garbage-time shares** (was −0.0035 [−0.0069, −0.0001], 4 / 5 seasons, a lead). Rows and scoring as
   `leads_lab/garbage_time.py` (WR only).
   - a) the 0.10–0.90 shares replace the raw shares instead of joining them;
   - b) window 0.05–0.95;
   - c) window 0.20–0.80;
   - d) score within 16 points in the 4th quarter, all of the first three quarters.

   k = 4. Hand-set: the windows and the 16 points (one-score-plus-2 games).
3. **TE EPA per target** (was −0.0010 [−0.0019, −0.0001], 9 / 13). Rows as prospect_ideas test 4.
   - a) gate 15+ targets;
   - b) 30+ targets;
   - c) raw, no class-year factor;
   - d) in place of yard share instead of added;
   - e) career EPA per target.

   k = 5.
4. **RB tiered model** (was −0.0005; walk-forward −0.0026). Rows as test 1, RB.
   - a) tiered with EPA per target (peak, class-year) added;
   - b) tiered with early declare added;
   - c) tiered with both;
   - d) the separate fits with the same added inputs, as the fair comparison.

   Each tiered variant is scored against d) with the same inputs. k = 3.
5. **WR catch rate above expected**,
6. **WR yards per team target**,
7. **WR draft-capital delta**: all on top of EPA per target, now the WR bar.
   - a) +catch rate above expected;
   - b) +catch composite;
   - c) +yards per team target;
   - d) +EPA × draft rank (does efficiency matter more for early picks?);
   - e) EPA per target with yards per catch as a depth adjustment (EPA residual after yards per catch).
   - Plus item 7's question on the new bar: the profile-only fit (now with EPA) vs the pick-only fit. Does "profile
     above pick" now beat its pick's hit rate (dcd_lab's own groups)?

   k = 5 for a–e; item 7 reports dcd_lab's table.
8. **Contracts for players without a track record** (was WR own cap −0.0024, crossing 0). New rows, from nextyear_lib
   season tables:
   - WRs in Years 1–3 with an 8+ game season under 12 PPG; target 12+ the next season.
   - Base: PPG, age, last season (nextyear_lib COLS).
   - Variants: a) +own cap share; b) +new paid competition at WR on his next team; c) both. k = 3.
   - Hand-set: Years 1–3, under 12 PPG.
9. **QB quality for the same young WRs** (was −0.0023 for established WRs). Same rows as 8.
   - Variants: a) +QB quality this season; b) +next season's QB change; c) both. k = 3.
   - The QB inputs are qb_change_lab's, unchanged.
10. **QB ranks from simulated weeks** (was +0.17 top-12 hits a week, crossing 0). Rows as `qb_sim_rank_lab`.
    - a) rushing QBs (5+ rushing attempts a game over the last four) get their upper spread fit from rushing QBs'
      own past weeks;
    - b) rank by the chance of a top-12 week only for QBs ranked 8–16 by Proj (the start / sit calls), Proj
      elsewhere;
    - c) both.

    k = 3. Hand-set: 5 carries a game, ranks 8–16.
11. **Team ranges** (round 2 failed on season swings). Rows and pass rule as round 2.
    - a) a 4-week recency lean instead of season to date;
    - b) the lean at half strength;
    - c) a) at half strength.

    k = 3 (seasons must all be within 5 points). The live qgbm ranges need player ids, which the range panel doesn't
    keep, so this stays on round 2's proxy band. Round 3 on the live ranges needs the panel rebuilt with ids:
    January.

## Where I'd look hardest
- **Retesting near misses is a search for passes.** That's why each item is capped at its listed variants with
  Bonferroni, and every pass gets the follow-up checks.
- **The more items pass here, the more suspicious I am.** By chance alone, at 90% with Bonferroni inside each item,
  about one of the 11 items could pass with nothing real behind it.

## Round 2: new angles on the close calls (filed Dec 20, before these runs)

Owner, Dec 20: "Test all of those too. Approach them at different angles." These are the round 1 results that came
close without passing: TE EPA per target, TE garbage-free target shares, QB ESPN weight, QB simulated ranks, young-WR
cap share, young-TE paid competition and RB tiered fits. Each gets new angles that are fixed here before any run. The
same data, scoring and pass rules as round 1 apply. Bonferroni k counts this round's variants for that item only.

**Forking-paths warning.** These are second looks at near misses. Whatever passes here goes to January as a
challenger with a stricter bar: it has to hold on 2026, the unseen season. It is not adopted on this round's result.

- **R2-A, TE EPA per target (prospects).** Bar: log pick and yard share. k = 3.
  - a) z-scored within season among TEs with 20+ targets;
  - b) EPA × yard share (efficiency counted only with volume);
  - c) last two seasons pooled (summed EPA over summed targets, 20+ total).
- **R2-B, TE garbage-free target shares (weekly).** k = 3. Pass rule: 4/5 seasons, as round 1.
  - a) window 0.20–0.80;
  - b) 0.10–0.90 in place of raw target shares;
  - c) 0.10–0.90 added, with the TE fit trained on TEs only.
- **R2-C, QB ESPN.** Scored 2022–2025, need 3 of 4 seasons. k = 3.
  - a) ours and ESPN half each, with Sleeper out;
  - b) a fixed 0.25 shift toward ESPN;
  - c) a third each, scored only on QBs with a page projection of 15+.
- **R2-D, QB simulated ranks.** k = 3.
  - a) rushing flag at 4+ carries a game;
  - b) rank by the average of the Proj rank and the top-12-chance rank, for all QBs;
  - c) round 1's ranks 8–16 rerank (no fitted scale needed), scored on 2022–2025, need 3 of 4 seasons.
- **R2-E, young WR cap share** (Years 1–3, under 12 PPG). Years 1–3 cap share is mostly the rookie deal, so it may only
  be standing in for draft slot. k = 3.
  - a) log draft pick in place of cap share;
  - b) cap share with log pick also in;
  - c) cap share over Years 1–4.
- **R2-F, young TE paid competition.** k = 2, plus one report-only line.
  - a) room_new over Years 1–4;
  - b) room_new with log draft pick;
  - report-only: a 10+ PPG target (more breakouts; a changed target, so it can't pass).
- **R2-G, RB tiered.** k = 2.
  - a) tiered with C = 0.5 (less shrinkage);
  - b) tiered with a log pick × rush share term.
- **Team ranges (item 11)** failed again. The 2025 miss is a whole-season drift that no in-season lean fixes. It is
  not reworked again before round 3 on the live ranges in January.
