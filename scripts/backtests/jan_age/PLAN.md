# January next-year odds: J2 (WR), J4 (TE), J11 (QB) — plan and pass rules

Filed Dec 18 2026, before any run (owner: "scripts, tests and docs only, no scoring early"). Nothing here runs until
the 2026 regular season is final. `jan_age_lab.py` and `j3_missed_season.py` always refuse before then; `next_year_qb.py` refuses only
with `--check` (and `--allow-early` turns that off), and `build_sell_table.py` guards only `--write` (corrected Dec 28: this said both scripts refuse). The bars below can't move after a look.

**Amended Dec 28 2026, before any run (owner: "make 2011 the floor"; CLAUDE.md rule 5, JANUARY_PROCESS section 13).** Base
seasons start in 2011, not 2000: 2011-2024 graded (14 seasons; the plan as filed had 25), walk-forward from 2016 (was
2005), base season 2025 confirmed once by fits on 2011-2024. The forms, marks, bars and the 2025 rule are unchanged. The
scripts' defaults changed in the same commit (`--first 2011`, `--walk 2016`; J3's `--first 2011`). What it costs is under
"Where I'd look hardest".

## Window (CLAUDE.md rule 5 and its 2011 floor; NOTES J12 as amended Dec 28)

Base seasons 2011-2024 graded (the floor; 2010 is read only as 2011's last season), each held out by season, plus
walk-forward from 2016. Base season 2025 (outcome 2026) is the one new piece of evidence: scored **once**, by fits on
2011-2024, after everything else is written down. The floor is the only limit; no season from 2011 on is dropped.

## J11 — QB next-year odds (ship candidate)

- Script: `scripts/age/next_year_qb.py` (the WR formula's form via `scripts/age/nextyear_lib.py`: PPG, age on
  Sep 1, last season's PPG, no-prev flag; L2, C 1; pandas std, ddof 1). Target: 16+ PPG with 6-point passing TDs,
  8+ games, next season.
- Step 1, reported, no rule (Gemini's Dec 12 step): `--check` prints the formula against PPG alone and PPG + last
  season, held out on 2011-2024. The owner chooses the formula or PPG alone (NOTES J11: "the WR-style formula (age
  and last season help a little, not clearly) or PPG alone").
- Step 2, the confirmation and the choice (owner, Dec 18 tiebreak): base season 2025 scored once by fits on 2011-2024.
  **Ship the formula** if its 2025 log loss beats both the base rate (the 2011-2024 repeat share) and PPG alone;
  otherwise **ship PPG alone** if PPG alone beats the base rate; if neither beats the base rate, nothing ships.
  `--check` prints the pick. Reported beside it: 85%+ said / did.
- Display: no cap while the 2011+ 90%+ band stays within 5 points (settled Dec 12).
- Before it ships: Fable's outside rebuild of the veteran season table from raw nflverse files (NOTES J11), then
  `--write` (nextYear.QB) and an index.html `nextYearInfo` QB branch, which is a page change with its own Gemini audit.

## J2 — WR formula tests (the formula ships today; these are challengers)

`scripts/backtests/jan_age/jan_age_lab.py --part j2`. Bonferroni k = 2 (two candidates).
- **A. C 0.25** against the shipped C 1, both refit in each fold on the same rows. Pass: the 90% season-bootstrap
  range of the log-loss difference (k = 2) is below 0, walk-forward better, and the pooled 85%+ band within 5 points.
- **B. Games-left shrink** for a season in progress: his PPG over his first g games (g = 8-15, 12+ so far) pulled
  toward last season's PPG (the training mean if none) with w = 4 × (16 − g) / 16 games of weight, then the shipped
  formula; against the same formula on the raw g-game PPG; same outcome. Pass: the range (k = 2) below 0 and
  walk-forward better. Reported per g. (NOTES J2's "w = 4 x (16 - games) / 16"; the target, last season's PPG
  else the training mean, confirmed by the owner and Gemini, Dec 18.)
- The 90%+ display cap comes off only if A passes and the 2011+ 85%+ band is within 5 points; otherwise it stays.
- Base season 2025: shipped and A reported, once.

## J4 — TE formula against the sell table

`--part j4`. Bonferroni k = 1. B2: the formula on PPG without touchdowns (TE premium: 0.1 a yard, 1.5 a catch, 0.1
a rushing yard), last season's the same way, age, no-prev flag, C 0.25; outcome 12+ TE-premium PPG next season.
Baseline: the sell table's TE cells (data/age-curves.json layout), recounted in each fold without the scored season.
Pass: range below 0, walk-forward better, pooled 80%+ band within 5 points. If it passes, the display cap sits where
the 2011+ band says (TE: 80%+, settled Dec 12). RB stays on the table (no RB test). Base season 2025 reported once.

## Hand-set numbers in this plan (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| Windows | base 2011-2024 graded, 2025 confirmed; walk-forward from 2016 | rule 5's floor (owner, Dec 28; NUMBERS N236; were 2000 and 2005 under J12); 2016 = five training seasons (no source) |
| QB mark | 16+ PPG, 6-point passing TDs | lab 50 (NUMBERS N145) |
| C values | 1 (shipped), 0.25 (A, B2) | next_year_wr.py; Gemini's Dec 12 workshop picks |
| Shrink | w = 4 × (16 − g) / 16, g = 8-15 | NOTES J2 (workshop); range of g: the card's partial seasons |
| Bands | WR 85%+, TE 80%+, within 5 points; 2011+ sets the cap | NOTES J2 / Dec 12 settlement |
| Bootstrap | season clusters, 3,000, 90% two-sided, Bonferroni | the lab convention |

## Where I'd look hardest for my own error

- One confirmation season: 2025 can only fail a candidate loudly, not prove it. The verdicts rest on 2011-2024.
- The partial seasons are cut from full seasons, so the shrink test assumes a player's first g games look like a
  season in progress (it can't see in-season injuries that end a season early).
- The TE table's cell layout is today's; J1 recounts the sell table from 2011 in January, and J4 should be rerun on
  J1's table if J1 changes the layout.
- **Fewer seasons (Dec 28).** 14 graded seasons and 9 walk-forward seasons, where the plan as filed had 25 and 20 (J3: 24
  and 19). Ranges will be wider. Lab 50 counted the base rows on 2011-2024: WR 471 seasons (288 repeated), TE 166 (92),
  QB 331 (239) (lab50/README.md, l50_out.txt).
- **What results already on file say about 2011-2024 (found by the checker, Dec 28; the bars are not loosened):**
  - **J3 can't pass as filed.** Its rule rests on these seasons, the script reproduces lab 50's rows and model, and lab 50
    failed there: Brier -0.0144, 90% -0.0540 to +0.0231 (lab50/l50_out.txt). Base season 2025 is only reported.
  - **J4 will probably fail its band.** It needs the 80%+ band within 5 points. On 2011-24 that band said 88 and did 80
    (n 35); it read 87 / 84 only with 2000-10 pooled in (NOTES, the Dec 12 workshop).
  - **J2's candidate A will probably fail its band** the same way: 85%+ said 91.3 and did 83.1 on 2011-24.
  - **The Dec 12 settlement no longer does what it did.** It kept the pass bar pooled on 2000-2025 and let the 2011+ band
    set the display cap. Those are now nearly the same rows.
  - J11 is the least affected: its rule rests on base season 2025 alone.
  - **The owner's call:** drop J3, J4 and J2's A, or run them knowing the likely answer. The checker would drop J3.
- **The QB formula's edge over PPG alone came mostly from 2000-10** (Gemini's Dec 12 workshop; NUMBERS N145). On
  2011-2024 lab 50 has the formula beating the base rate (-0.0597, 12 of 14 seasons) and PPG alone by -0.0086 (90%
  -0.0203 to +0.0027, 9 of 14 seasons; walk-forward -0.0154); the workshop has -0.0104 on 2011-24 (NOTES). So on these
  seasons the edge over PPG alone isn't clear of 0. (My first note said no such comparison was on record. Wrong.)
- **2011-2024 has been seen.** Lab 50 (QB) and Fable's Dec 11 lab (WR; NUMBERS N72) were scored on these seasons, and
  the C 0.25 and shrink candidates came from a workshop on 2000-2024. Base season 2025 is still the only new evidence.
