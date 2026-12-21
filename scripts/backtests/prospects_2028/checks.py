#!/usr/bin/env python3
"""2028 prospect lab: the outcome-free checks (PLAN.md revision 4, section 4 and the recruit-rank printout).

No model is fit and no draft-slot or hit outcome is scored. It builds the joins and prints:
  1. the answer key: on drafts 2019-2026, does the name join pick the same ESPN player as nflverse's espn_id link?
     (bar 98%+), and every Round 1-3 skill pick with no ESPN match, named, for every draft 2011-2026
  2. match rates by draft year, Rounds 1-3 and 4-7, and the usage row at D - 2 for Round 1-3 picks
  3. the recruit join: coverage of drafted skill players by draft year, the age screen (age at Sept 1 of the recruit
     class year outside 17.5-19.6, from the nflverse birth date), and the recruit-id duplicates rule (earliest class)
  4. recruit rank from grade: distinct grades and the largest tie in each class
  5. the drafted-too-young check on the recruit-class reading (must be 0); the roster reading (the older of two,
     PLAN section 5) needs the NCAA roster join, which isn't built yet, so it's reported as pending
  6. the college crosswalk (nflverse college -> ESPN team), built from the id-linked pairs, written for review

Usage: python3 -I scripts/backtests/prospects_2028/checks.py <repo root> <cache dir with usage_players_<y>.csv>
       <nflverse dir with draft_picks.csv and players.csv>
"""
import os
import re
import sys
import unicodedata
from collections import Counter

import numpy as np
import pandas as pd

ROOT, CACHE, NFLV = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = os.path.join(ROOT, "scripts", "backtests", "prospects_2028", "out")
SKILL = ["QB", "RB", "WR", "TE"]
USAGE_YEARS = [y for y in [2004] + list(range(2009, 2027)) if os.path.exists(os.path.join(CACHE, f"usage_players_{y}.csv"))]
DRAFT_WINDOW = 5          # NUMBERS: the five-year window in the pick join (no source; PLAN section 8)
AGE_LO, AGE_HI = 17.5, 19.6   # the age screen (Fable review 8; PLAN section 4)


def norm(x):   # production helper, wr_model.py L37 (copied verbatim: wr_model.py imports sklearn at module level)
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"['’.]", "", x)
    x = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()


def stamp(s):
    print(f"\n== {s}")


os.makedirs(OUT, exist_ok=True)
# --- the spine: ESPN usage rows ---
U = pd.concat([pd.read_csv(os.path.join(CACHE, f"usage_players_{y}.csv"), low_memory=False) for y in USAGE_YEARS], ignore_index=True)
U = U[U.player_id.notna()].copy()
U["player_id"] = U.player_id.astype("int64")
# the 2009-2013 files have no position_group (checked Dec 21): a player's position there is his position in his other
# seasons; rows with none anywhere stay in the join (the draft pick gives the position) but are counted
pos = U.dropna(subset=["position_group"]).groupby("player_id").position_group.agg(lambda s: s.mode().iat[0])
blank = U.position_group.isna()
U.loc[blank, "position_group"] = U.loc[blank, "player_id"].map(pos)
print(f"position_group missing in {blank.sum():,} rows (seasons {sorted(U[blank].season.unique().tolist())}); "
      f"filled from other seasons for {U.loc[blank, 'position_group'].notna().sum():,}")
U = U[U.position_group.isin(SKILL) | U.position_group.isna()].copy()
U["nk"] = U.player_name.map(norm)
U["yds"] = U.rush_yards.fillna(0) + U.receiving_yards.fillna(0)
first = U.groupby("player_id").season.min().rename("first_season")
U = U.merge(first, on="player_id")
print(f"STAMP: ESPN usage, seasons {USAGE_YEARS[0]}-{USAGE_YEARS[-1]} ({len(USAGE_YEARS)} files); "
      f"QB/RB/WR/TE (or unknown) rows {len(U):,}; players {U.player_id.nunique():,}")

# --- draft picks and the id link ---
D = pd.read_csv(os.path.join(NFLV, "draft_picks.csv"), low_memory=False)
D = D[D.position.isin(SKILL) & (D.season >= 2011)].copy()
PL = pd.read_csv(os.path.join(NFLV, "players.csv"), low_memory=False)
D = D.merge(PL[["gsis_id", "espn_id", "birth_date"]].dropna(subset=["gsis_id"]), on="gsis_id", how="left")
D["nk"] = D.pfr_player_name.map(norm)
D["rgrp"] = np.where(D["round"] <= 3, "R1-3", "R4-7")
ids = set(U.player_id)
D["id_link"] = pd.to_numeric(D.espn_id, errors="coerce").where(lambda s: s.isin(ids))
print(f"STAMP: nflverse draft picks QB/RB/WR/TE, drafts {D.season.min()}-{D.season.max()} ({D.season.nunique()}), "
      f"{len(D):,} picks; players.csv espn_id")

# college crosswalk from id-linked pairs (the D - 1 season's team)
last = U.sort_values("season").groupby("player_id").tail(1)[["player_id", "pos_team", "pos_team_id", "season"]]
L = D.dropna(subset=["id_link"]).merge(last.rename(columns={"player_id": "id_link"}), on="id_link")
XW = (L.groupby(["college", "pos_team_id", "pos_team"]).size().rename("n").reset_index()
      .sort_values(["college", "n"], ascending=[True, False]).groupby("college").head(1))
XW.to_csv(os.path.join(OUT, "college_crosswalk.csv"), index=False)
xw = dict(zip(XW.college, XW.pos_team_id))
stamp(f"college crosswalk: {len(XW)} nflverse colleges mapped from {len(L)} id-linked picks; "
      f"written to out/college_crosswalk.csv for review")


# --- the name join: one match per player, at his last college season before the draft, then carried back by id ---
def name_match(r):
    c = U[(U.nk == r.nk) & (U.season < r.season) & (U.season >= r.season - DRAFT_WINDOW)]
    if c.empty:
        return np.nan, "no name"
    tid = xw.get(r.college)
    if tid is not None:
        cc = c[c.pos_team_id == tid]
        if not cc.empty:
            c = cc
    tot = c.groupby("player_id").yds.sum()
    return int(tot.idxmax()), ("college" if tid is not None and (c.pos_team_id == tid).all() else "name only")


res = D.apply(name_match, axis=1, result_type="expand")
D["name_link"], D["how"] = res[0], res[1]
D["link"] = D.id_link.fillna(D.name_link)

stamp("1. answer key: drafts 2019-2026 with an id link; does the name join pick the same player? (bar 98%+)")
K = D[(D.season >= 2019) & D.id_link.notna()]
same = (K.name_link == K.id_link)
print(f"   {same.sum()} of {len(K)} ({100 * same.mean():.1f}%); wrong player {((K.name_link != K.id_link) & K.name_link.notna()).sum()}; "
      f"no name match {K.name_link.isna().sum()}")
for r in K[~same].itertuples():
    print(f"   miss: {r.season} R{r.round} #{r.pick} {r.position} {r.pfr_player_name} ({r.college}): "
          f"{'no name match' if pd.isna(r.name_link) else 'picked ' + str(int(r.name_link))}")

stamp("1b. every Round 1-3 skill pick with no ESPN match (id or name), drafts 2011-2026")
M = D[(D["round"] <= 3) & D.link.isna()]
for r in M.sort_values(["season", "pick"]).itertuples():
    print(f"   {r.season} R{r.round} #{r.pick} {r.position} {r.pfr_player_name} ({r.college})")
print(f"   total {len(M)} of {(D['round'] <= 3).sum()}")

stamp("2. match rate by draft year (id or name), and a usage row at D - 2 for Round 1-3 picks")
D["d2"] = [((U.player_id == l) & (U.season == s - 2)).any() if pd.notna(l) else False for l, s in zip(D.link, D.season)]
t = D.groupby(["season", "rgrp"]).link.apply(lambda s: round(100 * s.notna().mean(), 1)).unstack()
t["R1-3 at D-2"] = D[D["round"] <= 3].groupby("season").d2.apply(lambda s: round(100 * s.mean(), 1))
t["n R1-3"] = D[D["round"] <= 3].groupby("season").size()
print(t.to_string())

# --- the recruit join ---
R = pd.read_csv(os.path.join(ROOT, "data", "college", "cfb_recruits.csv.gz"), low_memory=False)
R["nk"] = R.player_name.map(norm)
dup = R.recruit_id.duplicated(keep=False).sum()
R = R.sort_values("season").drop_duplicates("recruit_id", keep="first")   # the earliest class sets years since HS
stamp(f"3. recruit join (recruit classes {R.season.min()}-{R.season.max()}, {len(R):,} recruits after the "
      f"earliest-class rule; {dup:,} rows were duplicate ids)")
P1 = U.sort_values("season").groupby("player_id").head(1)[["player_id", "nk", "pos_team_id", "season"]].rename(columns={"season": "first_season"})


def recruit_match(pid):
    p = P1[P1.player_id == pid]
    if p.empty:
        return np.nan, ""
    p = p.iloc[0]
    c = R[(R.nk == p.nk) & (R.season >= p.first_season - 2) & (R.season <= p.first_season)]
    cc = c[c.team_id == p.pos_team_id]
    if not cc.empty:
        return int(cc.season.min()), "team"
    if not c.empty:
        return int(c.season.min()), "fallback" if len(c.recruit_id.unique()) == 1 else "fallback, several"
    return np.nan, "none"


rm = [recruit_match(l) if pd.notna(l) else (np.nan, "") for l in D.link]
D["rclass"], D["rhow"] = [a for a, b in rm], [b for a, b in rm]
cov = D[D.link.notna()].groupby("season").rclass.apply(lambda s: round(100 * s.notna().mean(), 1))
print("   recruit-row coverage of matched drafted skill players, by draft:", cov.to_dict())
print("   how matched:", Counter(D.rhow).most_common())

bd = pd.to_datetime(D.birth_date, errors="coerce")
D["age_rc"] = [(pd.Timestamp(int(c), 9, 1) - b).days / 365.25 if pd.notna(c) and pd.notna(b) else np.nan for c, b in zip(D.rclass, bd)]
a = D.age_rc.dropna()
print(f"   age at Sept 1 of the recruit class: n {len(a)}, median {a.median():.2f}, "
      f"outside {AGE_LO}-{AGE_HI}: {((a < AGE_LO) | (a > AGE_HI)).sum()} ({100 * ((a < AGE_LO) | (a > AGE_HI)).mean():.1f}%)")
odd = D[(D.age_rc < AGE_LO) | (D.age_rc > AGE_HI)].sort_values("age_rc")
odd[["season", "round", "pick", "position", "pfr_player_name", "college", "rclass", "rhow", "age_rc"]].round(2).to_csv(
    os.path.join(OUT, "age_screen.csv"), index=False)
print(f"   the {len(odd)} rows to read: out/age_screen.csv")

stamp("4. recruit rank from grade: distinct grades and the largest tie per class")
g = R.groupby("season").grade.agg(rows="size", rated=lambda s: s.notna().sum(), distinct="nunique",
                                  largest_tie=lambda s: s.value_counts().max() if s.notna().any() else 0)
print(g.to_string())

stamp("5. drafted-too-young check (recruit-class reading): drafted in D with D - recruit class < 3 (must be 0)")
young = D[D.rclass.notna() & (D.season - D.rclass < 3)]
print(f"   {len(young)}")
for r in young.itertuples():
    print(f"   {r.season} R{r.round} {r.position} {r.pfr_player_name} ({r.college}): recruit class {int(r.rclass)} ({r.rhow})")
nr = D[D.link.notna() & D.rclass.isna()]
fy = nr.merge(P1[["player_id", "first_season"]], left_on="link", right_on="player_id", how="left")
young2 = fy[fy.season - fy.first_season < 3]
print(f"   no recruit row, first-usage reading: {len(young2)} of {len(nr)} drafted players read as too young "
      f"(the roster reading, the older of the two, is pending the NCAA roster join)")

D.drop(columns=["nk"]).to_csv(os.path.join(OUT, "draft_links.csv"), index=False)
print("\nwritten: out/draft_links.csv (every skill pick 2011-2026 with its id / name link, recruit class and age)")
