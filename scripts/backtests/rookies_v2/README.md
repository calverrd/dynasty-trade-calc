# Rookies 2.0 (lab, Dec 22 2026)

What the Rookies 2.0 Beta tab shows (rookies-beta.html, data/rookies-beta.json). A side project: not on the January list, and nothing live reads it.

**The hit is B2S** (WR, RB 14+; TE 12+ at 1.5 a catch) or, at QB, his best single season of Years 1–3 (20+). His rookie year is one of those three years.

| Classes 2011–2023, held out, rookies with 2+ games | New model | Live rookie model, converted | New minus live, error | Verdict (PLAN.md) | The tab shows |
|---|---|---|---|---|---|
| WR, 327 players, 39 hits | AUC .959, top tier 21 of 28 | .938, 17 of 28 | −0.036 [−0.065, −0.009], 10 of 13 classes | better | new |
| RB, 228 players, 35 hits | .872, 19 of 25 | .865, 19 of 24 | +0.003 [−0.027, +0.039], 10 of 13 | level | live, converted |
| TE, 118 players, 13 hits | .905, 3 of 6 | .863, 3 of 6 | −0.021 [−0.076, +0.030], 7 of 11 | leaning better | new |
| QB, 84 players, 29 hits | .892, 14 of 17 | .890, 22 of 31 | −0.012 [−0.061, +0.029], 9 of 13 | leaning better | new |

## Read these first
- **Only the receivers' lead is shown.** TE rests on 13 hits. At QB the two are level over the season (−0.001 a week) and the live model is ahead on the next two years alone (+0.015).
- **"Better" is against the live model's inputs.** Against a plain logistic told the same things (draft-day odds, points a game, Year 1), WR is −0.005 [−0.011, +0.002], RB +0.005, TE −0.005, QB −0.009: none clears zero. On the next two years alone the receivers' form does
  beat that logistic (−0.010 [−0.015, −0.006], 12 of 13 classes).
- **At WR the live model has been ahead on the next two years alone in each of the last four classes** (2020–2023; ../wr_rookie_b2s/after_review.txt, Fable's point).
- **It finds the same names as rookie points a game.** AUC of points a game alone: WR .955, RB .881, TE .853, QB .855.
- **RB lost on two players.** It gave Trent Richardson and Doug Martin (2012) 98% or more; they finished at 13.0 and 13.4. It was closer in 10 of 13 classes and still lost overall.
- **The career number** (a hit season at any point) is context: an ordinary logistic fit on classes 2011–2020. On those classes it said 58, 50, 26 and 33 players (WR, RB, TE, QB) and 58, 50, 26 and 33 did. The first version ran low and was replaced (PLAN.md, Amendment 1).
  **Early in a season it can run high:** of the 24 rookies (2011–2020) who ever stood at 50–75% after one to three games, 9 got there. After four games it holds (4–6 games: said 61%, 54% did; 7+: said 62%, 65% did). Look at that before the tab updates each week.

## The tab's rules
- Tiers are the live rookie page's: A 50%+, B 25–50, C 10–25, D under 10. Odds and points are rounded down.
- Past classes stand as they did at the end of the rookie year. 2025 doesn't include its second season. 2024 is left out until January's own tests are done.
- A back with 0–1 games has no odds, because the live model gives none.
- **It doesn't refresh itself.** To update: `build.py RAW`, `current.py`, `make_beta_json.py`.

## Files
`PLAN.md` (hashes in `PLAN.sha256`), `build.py`, `forms.py` (the models), `dev.py` (1999–2010, one question), `grade.py` (`scorecard.txt`, `summary.json`, `<pos>_odds.csv`), `recheck.py` (all four rebuilt with separate code: typical gap 0.1 points), `current.py` (2025 and 2026),
`make_beta_json.py`. `locked_2024_2026.csv` (sha256 in `locked.sha256`) is for the record only: whatever it shows, no model changes because of it.
The receivers' own test, plan and red team are in ../wr_rookie_b2s. Hand-set numbers: NUMBERS.md N169–N172.
