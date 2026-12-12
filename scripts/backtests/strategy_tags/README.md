# Strategy tags: where each rule is weak (Dec 11 2026, patch 113)

Reads the saved rows of the 2020-2025 strategy-tag backtest (the trimmed rules behind STRAT_TRACK in index.html:
DynastyProcess value history mapped onto KTC's scale, FantasyPros rest-of-season ranks, Weeks 5 / 9 / 12, superflex).
That backtest is here since Dec 11 (patch 124, Fable R41-05): `ctags_backtest.py` (Dec 2) builds the rows, `ctags_report.py`
and `ctags_winrates.py` print the tables, `prb_split.py` splits the rebuilder rows. Its input archives and its rows
(`ctags_trim.pkl`) are not committed, and its paths are the builder's sandbox.

- `cuts.py` -> `cuts_out.txt`: every rule at its own horizon and the other one, each player also counted once, and the
  weak rules cut by position, age, value, gap and Years in the league.
- `gapvar.py` -> `gapvar_out.txt`: versions of the rebuilder "older, win-now gap" SELL. Shipped: WR / TE 28+, no QBs
  (61% right, 57% once each, n 345). The 28 cut was read off these same seasons, so the tag's track line says
  "partly in-sample".
