# Contracts lab (Dec 20 2026, lab only)

Plan and pass rule are in `run_contracts.py`'s docstring, written before the run, using the QB-change lab's rows and scoring.
The data is nflverse's free `contracts` release (Over The Cap); `rds.py` reads its .rds copy, since this machine has
no parquet reader. Run: `python3 -I run_contracts.py <repo> <stats dir> <players.csv> <historical_contracts.rds> out/contracts_out.txt`.

**Result: nothing passes. Contract money doesn't improve the WR or TE next-year odds.**
- **WR** (588 base seasons, 2007–2024; coverage reaches 50% in 2007):
  - his own cap share comes closest: −0.0024 [−0.0102, +0.0052], better in 10 of 18 seasons;
  - new paid competition at his position: −0.0001;
  - a new deal: +0.0021 (slightly worse).
- **TE** (236 base seasons, 2002–2024): every variant's range crosses 0; a new deal is slightly worse (+0.0024).
- **Directions are sensible but add nothing:** more of the cap → better odds; more new money at his position → worse
  odds. These rows are players who already scored 12+, so their own production already says what the team thinks of
  them.

Where I'd look hardest: the obvious place contracts could still help is players without a track record (backups,
Year 2–3 players behind a newly paid veteran). That's a different test: the role model and the Year 2–3 odds, not
this next-year line.
