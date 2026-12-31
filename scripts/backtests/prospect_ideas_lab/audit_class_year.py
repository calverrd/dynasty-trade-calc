#!/usr/bin/env python3
"""Class-year audit (JANUARY_SPEC.md step 1; label-free). Today's class year counts a WR's seasons in the dataset's
dump (seasons2: drafted WRs, ESPN files), so a JUCO / FCS start, an unmatched season or a short 2020 season undercounts
it and inflates the class-year factor. This compares that count with the college year implied by age (a player is in
college year 1 in the fall after he turns 18 or 19) and with the all-FBS files' own first season for his ESPN id.
usage: audit_class_year.py FRAME_DIR SEASONS_PKL EPA_INPUT_CSV OUT"""
import sys, pickle, numpy as np, pandas as pd
FD, SP, EI, OUT = sys.argv[1:5]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
F = pd.read_pickle(f"{FD}/frame_WR.pkl")[["name", "yr", "birth", "class_rank", "pick"]]
S = pd.DataFrame(pickle.load(open(SP, "rb"))); S = S[S.pos == "WR"]
E = pd.read_csv(EI)
# dump class year of each season (as the tests count it: dense rank of his seasons in the dump)
S["cy"] = S.groupby(["name", "yr"]).season.rank(method="dense").astype(int)
first_dump = S.groupby(["name", "yr"]).season.min()
# his ESPN id: the all-FBS row with his name and the most targets in any season before his draft year
E2 = E.merge(F[["name", "yr"]], left_on="player_name", right_on="name")
E2 = E2[E2.season < E2.yr]
ids = E2.sort_values("targets").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"]).player_id
full = pd.read_csv(EI.replace("epa_input_fbs.csv.gz", "epa_input_fbs.csv.gz"))
first_fbs = {}
for (n, y), pid in ids.items():
    s = full[(full.player_id == pid) & (full.season < y)].season
    if len(s): first_fbs[(n, y)] = s.min()
F["bth"] = pd.to_datetime(F.birth, errors="coerce")
rows = []
for r in F.itertuples():
    k = (r.name, r.yr); fd = first_dump.get(k)
    if fd is None or pd.isna(r.bth): continue
    age_first = (pd.Timestamp(f"{int(fd)}-09-01") - r.bth).days / 365.25
    exp_first = r.bth.year + (19 if r.bth.month >= 9 else 18)   # the fall after he turns 18 (Sept+ birthdays a year later)
    rows.append(dict(name=r.name, yr=r.yr, first_dump=int(fd), first_fbs30=first_fbs.get(k), exp_first=exp_first, gap=int(fd) - exp_first, age_first=round(age_first, 1), rank=r.class_rank, pick=r.pick))
A = pd.DataFrame(rows)
say(f"WRs with a birth date and dump seasons: {len(A)} of {len(F)}; ESPN id found for {len(ids)}")
say("gap = first dump season - the age-implied first college season: " + ", ".join(f"{g:+d}: {n}" for g, n in A.gap.value_counts().sort_index().items()))
B = A[A.gap >= 2].sort_values(["yr", "rank"])
say(f"\nWRs whose dump starts 2+ years after the age-implied first season ({len(B)}): their class year is likely undercounted (JUCO, FCS, missing seasons)")
for r in B.itertuples(): say(f"  {r.name:24} {r.yr}  WR{int(r.rank) if r.rank == r.rank else '-':<3} first dump season {r.first_dump}, age-implied {r.exp_first}, age then {r.age_first}")
say(f"\n2020 seasons (short) in the dump: {int((S.season == 2020).sum())} WR seasons; WRs whose dump has 2020 with under 6 games: {int(((S.season == 2020) & (S.games < 6)).sum())}")
A.to_csv(OUT.replace(".txt", ".csv"), index=False); open(OUT, "w").write("\n".join(lines) + "\n")
