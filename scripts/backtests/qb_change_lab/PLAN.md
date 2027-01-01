# QB-change lab: does a WR's or TE's quarterback improve the next-year odds? (pre-registered Dec 19 2026, before any run)

The owner asked on Dec 19, after a public decomposition put about 65% of expected passing value on the QB, 26% on
receivers and 6% on the playcaller. Lab only, on `swarm/dec-updates`: no `data/` file, model script or page changes.

## Question

The WR next-year line (data/age-curves.json nextYear.WR, J2) and the TE candidate (J4 B2) read his own PPG, last season
and age, but nothing about who throws to him. Do these help: the quality of his QB this season, or the change to next
season's QB?

## Rows and window (rule 5)

- **Rows:** `scripts/age/nextyear_lib.py` `season_table` and `base_rows`, unchanged.
  - WR: 12+ PPG base seasons, target 12+ next season, the shipped inputs.
  - TE: 12+ in TE scoring, inputs on no-TD PPG (J4's B2), C 0.25.
- **Seasons:** every base season the data supports. Weekly stats and play-by-play start in 1999, so base seasons run
  from 2000, with 1999 as the first "last season". The last base season is 2024 (2025 is the last complete next
  season). The printout states each position's count.

## QB inputs (play-by-play, regular season; all knowable before the next season starts)

- **His team in a season:** the team he logged the most games for, from the weekly stats.
- **QB quality:** a passer's EPA per dropback (`qb_epa` on `qb_dropback` plays), shrunk:
  sum / (dropbacks + 150). The 150 is hand-set, no source: it pulls a part-time passer toward 0 (average).
- **`qb_now`:** the quality, this base season, of the passer with the most dropbacks for his team.
- **`qb_next`:** the quality, measured in this base season, of the passer with the most dropbacks in Weeks 1–4 of
  next season for his next-season team. That's the preseason starter, known before the year. A rookie or other passer
  with no dropbacks this season gets the league mean, flagged by `qb_next_new`.
- **`qb_delta`** = `qb_next` − `qb_now`; **`moved`** = his team changes.

## Variants (each against the shipped inputs; Bonferroni k = 4)

1. `+qb_now`
2. `+qb_delta, qb_next_new`
3. `+moved` (control: a team change alone)
4. `+qb_now, qb_delta, qb_next_new`

## Scoring and pass rule

- **Score:** held-out log loss, each base season left out (`held_out`), with a season-cluster bootstrap
  (`season_diff_range`, 3,000, 90% at k = 4). Walk-forward from 2011 printed beside it.
- **Pass:** all three of these hold:
  1. the range is below 0;
  2. it's better in more than half the seasons;
  3. the top band (80%+) isn't further from what happened than the shipped inputs'.
- **Non-degenerate (rule 4):** `qb_delta` must be nonzero on at least 20% of rows. Each input's coverage is printed.

## Caveat filed before the run

`qb_next` uses who actually started Weeks 1–4, not a preseason depth chart. A camp injury or a benching is therefore
"known" here, which is a little more than the offseason knows.

## Result (Dec 19, out/qb_change_out.txt): nothing passes

- **WR** (789 base seasons, 2000–2024):
  - His QB's quality this season, `+qb_now`, comes closest: −0.0023 [−0.0101, +0.0058], better in 18 of 25 seasons,
    walk-forward −0.0030. The direction is right (a better QB helps), but the range crosses 0.
  - The change to next year's QB: +0.0011, 13 of 25 seasons.
  - A team change alone: −0.0012, range crosses 0.
- **TE** (245 base seasons):
  - The QB change hurts: +0.011 [+0.005, +0.019], better in 1 of 25 seasons.
  - `+qb_now`: +0.005, range crosses 0.
- **Reading:** the receiver's own PPG and last season already carry his QB's effect. A WR with a good QB scored more,
  and that's in his PPG. The change to next year's QB doesn't add to that, even measured from the new QB's track record.
