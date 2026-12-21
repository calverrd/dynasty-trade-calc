#!/usr/bin/env python3
"""2028 prospect lab: the outcome-free checks (PLAN.md revision 4, section 4 and the recruit-rank printout).

No model is fit and no draft-slot or hit outcome is scored. It builds the joins and prints:
  1. the answer key: on drafts 2019-2026, does the name join pick the same ESPN player as nflverse's espn_id link?
     (bar 98%+), and every Round 1-3 skill pick with no ESPN match, named, for every draft 2011-2026
  2. match rates by draft year, Rounds 1-3 and 4-7, and the usage row at D - 2 for Round 1-3 picks
  3. the recruit join: coverage of drafted skill players by draft year, the age screen (age at Sept 1 of the recruit
     class year outside 17.5-19.6, from the nflverse birth date), and the recruit-id duplicates rule (earliest class)
  4. recruit rank from grade: distinct grades and the largest tie in each class
  5. the drafted-too-young check on the oldest of three readings (recruit class, roster class year, first usage
     season; Fable review 8e): every remaining player named with his readings
  6. the college crosswalk (nflverse college -> ESPN team), built from the id-linked pairs, written for review, with
     the mappings that rest on one pick listed
Review 8e changes: all-star game rows are dropped before anything else; position and class year come from the NCAA
rosters (2013+) for everyone; a player's last team is the one with the most yards in his last season; a recruit row
two or more years younger than another reading is a junior-college row and is treated as unrated.

Usage: python3 -I scripts/backtests/prospects_2028/checks.py <repo root> <cache dir with usage_players_<y>.csv and
       ncaa_mfb_rosters_<y>.csv.gz> <nflverse dir with draft_picks.csv and players.csv>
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
# all-star games (Fable 8e): an all-star row marks a senior headed for the draft and won't exist when a board is frozen
ALLSTAR = re.compile(r"all.?stars?$|^(?:american|national|team gaither|team robinson)$", re.I)
star = U.pos_team.fillna("").str.contains(ALLSTAR)
print(f"all-star rows dropped: {star.sum():,} ({sorted(U[star].pos_team.unique())})")
U = U[~star].copy()
# the 2009-2013 files have no position_group (checked Dec 21): a player's position there is his position in his other
# seasons; rows with none anywhere stay in the join (the draft pick gives the position) but are counted
U["nk"] = U.player_name.map(norm)
# --- the NCAA rosters (2013+): position and class year for everyone (Fable 8e), joined by name + team + season,
# else name + season when that's unique on both sides ---
RO = []
for y in range(2013, 2027):
    f = os.path.join(CACHE, f"ncaa_mfb_rosters_{y}.csv.gz")
    if os.path.exists(f):
        r = pd.read_csv(f, low_memory=False, usecols=["player_name", "team_name", "player_class", "position", "season"])
        RO.append(r)
RO = pd.concat(RO, ignore_index=True)
RO["nk"] = RO.player_name.map(norm)
CLS = {"Fr.": 1, "So.": 2, "Jr.": 3, "Sr.": 4}
RO["cn"] = RO.player_class.map(CLS)
# team-name crosswalk, ESPN -> roster (Fable 9b): among players matched by a name + season unique on both sides, an
# ESPN team whose roster team is the same one in 80%+ of them (10+ players) is mapped, so most name-only matches become
# team matches; the map is written for review
_u = U[~U.duplicated(["nk", "season"], keep=False)][["nk", "season", "pos_team"]]
_r = RO[~RO.duplicated(["nk", "season"], keep=False)][["nk", "season", "team_name"]]
_p = _u.merge(_r, on=["nk", "season"]).groupby(["pos_team", "team_name"]).size().rename("n").reset_index()
_t = _p.groupby("pos_team").n.transform("sum")
TXW = _p[(_p.n / _t >= 0.8) & (_p.n >= 10)].set_index("pos_team").team_name   # NUMBERS: 80% and 10, no source
TXW.rename("roster_team").reset_index().to_csv(os.path.join(OUT, "roster_team_crosswalk.csv"), index=False)
U["pos_team_r"] = U.pos_team.map(TXW).fillna(U.pos_team)
print(f"   team crosswalk ESPN -> roster: {len(TXW)} teams, {(TXW.index != TXW.values).sum()} with a different name")
k1 = U.merge(RO.drop_duplicates(["nk", "team_name", "season"], keep=False), left_on=["nk", "pos_team_r", "season"],
             right_on=["nk", "team_name", "season"], how="left", suffixes=("", "_r"))
uniq_r = RO[~RO.duplicated(["nk", "season"], keep=False)][["nk", "season", "position", "cn", "team_name"]]
uniq_u = U[~U.duplicated(["nk", "season"], keep=False)][["nk", "season"]]
k2 = uniq_u.merge(uniq_r, on=["nk", "season"])
k1 = k1.merge(k2.rename(columns={"position": "pos2", "cn": "cn2", "team_name": "team2"}), on=["nk", "season"], how="left")
U["r_pos"] = k1.position.fillna(k1.pos2).values
U["r_cn"] = k1.cn.fillna(k1.cn2).values
U["r_how"] = np.where(k1.cn.notna(), "team", np.where(k1.cn2.notna(), "name only", "")).astype(object)
# Fable 9b: a third of matches falling to name-only points to team names that differ between the two files; list the
# ESPN / roster team pairs behind name-only matches, most common first, so a team crosswalk can turn them into team matches
nm = pd.DataFrame({"espn": U.pos_team.values, "roster": k1.team2.values, "how": U.r_how.values})
nm = nm[(nm.how == "name only") & (nm.espn != nm.roster)].groupby(["espn", "roster"]).size().sort_values(ascending=False)
nm.rename("rows").reset_index().to_csv(os.path.join(OUT, "roster_team_pairs.csv"), index=False)
print(f"   name-only matches with different team names: {int(nm.sum()):,} rows over {len(nm):,} team pairs; "
      f"top 10: " + "; ".join(f"{a} = {b} ({n})" for (a, b), n in nm.head(10).items()) + " (all: out/roster_team_pairs.csv)")
on_r = U.season >= 2013
print(f"roster join, usage rows 2013+: {U.loc[on_r, 'r_pos'].notna().mean():.1%} matched "
      f"(by team {k1.loc[on_r.values, 'position'].notna().mean():.1%}, by unique name {(k1.position.isna() & k1.pos2.notna())[on_r.values].mean():.1%})")
blank0 = U.position_group.isna()
U["pos_src"] = np.where(U.r_pos.isin(SKILL), "roster", np.where(U.position_group.notna(), "usage", ""))
U["position_group"] = np.where(U.r_pos.isin(SKILL), U.r_pos, U.position_group)
# 2009-2012 (no roster) and roster misses: the player's position in his other seasons
pos = U.dropna(subset=["position_group"]).groupby("player_id").position_group.agg(lambda s: s.mode().iat[0])
blank = U.position_group.isna()
U.loc[blank, "position_group"] = U.loc[blank, "player_id"].map(pos)
U.loc[blank & U.position_group.notna(), "pos_src"] = "other seasons"
print(f"position_group missing in the file: {blank0.sum():,} rows; still blank after roster and other seasons: "
      f"{U.position_group.isna().sum():,}")
print("   still blank by season:", U[U.position_group.isna()].groupby("season").size().to_dict())
print("   position source, rows:", U.pos_src.replace("", "none").value_counts().to_dict())
U = U[U.position_group.isin(SKILL) | U.position_group.isna()].copy()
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

# college crosswalk from id-linked pairs: his last season's team, the one with the most yards there (Fable 8e)
lastS = U.groupby("player_id").season.max().rename("ls")
last = (U.merge(lastS, on="player_id").query("season == ls").sort_values("yds", ascending=False)
        .groupby("player_id").head(1)[["player_id", "pos_team", "pos_team_id", "season"]])
L = D.dropna(subset=["id_link"]).merge(last.rename(columns={"player_id": "id_link"}), on="id_link")
XW = (L.groupby(["college", "pos_team_id", "pos_team"]).size().rename("n").reset_index()
      .sort_values(["college", "n"], ascending=[True, False]).groupby("college").head(1))
XW.to_csv(os.path.join(OUT, "college_crosswalk.csv"), index=False)
xw = dict(zip(XW.college, XW.pos_team_id))
stamp(f"college crosswalk: {len(XW)} nflverse colleges mapped from {len(L)} id-linked picks; "
      f"written to out/college_crosswalk.csv for review")
one = XW[XW.n == 1]
print(f"   {len(one)} mappings rest on one pick (read by eye):")
for r in one.itertuples():
    print(f"     {r.college} -> {r.pos_team}")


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

bl = set(U[U.position_group.isna()].player_id)
print(f"\n   picks linked to a player whose position is blank in some season: {D.link.isin(bl).sum()} "
      f"(the join still finds them; a season row with a blank position is out of training for drafted and "
      f"undrafted players alike, so the pick never fills it)")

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

# the three readings of the high-school class, and the oldest (Fable 8e); birth date is a check only, never the rule
RR = U.dropna(subset=["r_cn"]).assign(hs=lambda d: d.season - d.r_cn + 1)
# Fable 9b: name-only roster matches err old about twice as often as team matches, and the oldest rule takes the most
# extreme reading, so only team matches feed the rule; name-only matches still give position (flagged pos_src)
rc_roster = RR[RR.r_how == "team"].groupby("player_id").hs.min()
rc_any = RR.groupby("player_id").hs.min()
# which kind of roster match produced each player's oldest roster reading (Fable 9: a wrong name-only match errs old)
rc_how = RR.sort_values("hs").groupby("player_id").r_how.first()
D["hs_recruit"] = D.rclass
D["hs_roster"] = D.link.map(rc_roster)
D["hs_first"] = D.link.map(P1.set_index("player_id").first_season)
# left-censored: the usage files jump from 2004 to 2009, so a first usage season of 2009 may be later in truth and
# isn't a reading (it made 2011-2012 picks look too young in the first run of this check)
D.loc[D.hs_first <= 2009, "hs_first"] = np.nan
# the rule (Fable 9b-2, Dec 21): roster class labels can run early too (some schools list academic standing), so with a
# recruit row the roster overrides only when it's 2+ years older (the JUCO signal); with no recruit row the roster is
# used as before, flagged
base_rc = D[["hs_recruit", "hs_first"]].min(axis=1)
D["hs_oldest"] = np.where(
    D.hs_recruit.notna(),
    np.where(D.hs_roster.notna() & (D.hs_roster <= base_rc - 2), D.hs_roster, base_rc),
    D[["hs_roster", "hs_first"]].min(axis=1))
D["hs_rule"] = np.where(D.hs_recruit.notna(),
                        np.where(D.hs_roster.notna() & (D.hs_roster <= base_rc - 2), "recruit, roster 2+ older (JUCO)", "recruit"),
                        np.where(D.hs_roster.notna(), "no recruit row: roster (flagged)", "no recruit row: first usage"))
other = D[["hs_roster", "hs_first"]].min(axis=1)
D["juco_unrated"] = D.hs_recruit.notna() & (D.hs_recruit - other >= 2)   # a JUCO row: unrated for Look 1
D["roster_how"] = D.link.map(rc_how)
D["hs_roster_any"] = D.link.map(rc_any)
both = D.hs_roster_any.notna() & D[["hs_recruit", "hs_first"]].notna().any(axis=1)
older2 = D.hs_roster_any <= D[["hs_recruit", "hs_first"]].min(axis=1) - 2
bd0 = pd.to_datetime(D.birth_date, errors="coerce")
age_r = [(pd.Timestamp(int(h), 9, 1) - b).days / 365.25 if pd.notna(h) and pd.notna(b) else np.nan for h, b in zip(D.hs_roster_any, bd0)]
D["age_roster"] = age_r
# the roster readings the birth date calls too old, by gap size and recruit row (Fable 9b-2)
ra = D.age_roster
bad = D[older2 & both & ra.notna() & (ra > AGE_HI)].copy()
bad["gap"] = (D[["hs_recruit", "hs_first"]].min(axis=1) - D.hs_roster_any)[bad.index]
print(f"   roster readings the birth date calls too old: {len(bad)}; by gap: {bad.gap.value_counts().sort_index().to_dict()}; "
      f"with a recruit row: {bad.hs_recruit.notna().sum()}")
for r in bad.sort_values("gap").itertuples():
    print(f"     {r.season} {r.position} {r.pfr_player_name}: roster {int(r.hs_roster_any)}, recruit "
          f"{'-' if pd.isna(r.hs_recruit) else int(r.hs_recruit)}, first usage {'-' if pd.isna(r.hs_first) else int(r.hs_first)}, "
          f"age on the roster reading {r.age_roster:.1f}, rule uses {'-' if pd.isna(r.hs_oldest) else int(r.hs_oldest)} ({r.hs_rule})")
print("   the rule used, drafted picks:", D[D.link.notna()].hs_rule.value_counts().to_dict())
for h in ("team", "name only"):
    m = both & (D.roster_how == h)
    f = D[m & older2]
    ok_ = f.age_roster.between(AGE_LO, AGE_HI)
    print(f"   roster reading 2+ years older than both other readings, {h} matches: {len(f)} of {m.sum()}; "
          f"birth date says the roster is right for {ok_.sum()}, wrong for {(f.age_roster.notna() & ~ok_).sum()}, "
          f"no birth date {f.age_roster.isna().sum()} (a check only, never the rule)")
print(f"   readings present among matched picks: recruit {D.hs_recruit.notna().sum()}, roster {D.hs_roster.notna().sum()}, "
      f"first usage {D.hs_first.notna().sum()}; recruit rows treated as JUCO (unrated): {D.juco_unrated.sum()}")
bd = pd.to_datetime(D.birth_date, errors="coerce")
D["age_rc"] = [(pd.Timestamp(int(c), 9, 1) - b).days / 365.25 if pd.notna(c) and pd.notna(b) else np.nan for c, b in zip(D.rclass, bd)]
a = D.age_rc.dropna()
print(f"   age at Sept 1 of the recruit class: n {len(a)}, median {a.median():.2f}, "
      f"outside {AGE_LO}-{AGE_HI}: {((a < AGE_LO) | (a > AGE_HI)).sum()} ({100 * ((a < AGE_LO) | (a > AGE_HI)).mean():.1f}%)")
yg = D[D.age_rc < AGE_LO]
print(f"   under {AGE_LO} at the recruit class (truly young or a wrong row?): {len(yg)}; recruit class agrees with the roster for "
      f"{(yg.hs_recruit == yg.hs_roster_any).sum()}, roster missing for {yg.hs_roster_any.isna().sum()}")
for r in yg.itertuples():
    print(f"     {r.season} {r.position} {r.pfr_player_name}: recruit {int(r.hs_recruit)}, roster "
          f"{'-' if pd.isna(r.hs_roster_any) else int(r.hs_roster_any)}, age {r.age_rc:.1f}")
odd = D[(D.age_rc < AGE_LO) | (D.age_rc > AGE_HI)].sort_values("age_rc")
odd[["season", "round", "pick", "position", "pfr_player_name", "college", "rclass", "rhow", "age_rc"]].round(2).to_csv(
    os.path.join(OUT, "age_screen.csv"), index=False)
print(f"   the {len(odd)} rows to read: out/age_screen.csv")

stamp("4. recruit rank from grade: distinct grades and the largest tie per class")
g = R.groupby("season").grade.agg(rows="size", rated=lambda s: s.notna().sum(), distinct="nunique",
                                  largest_tie=lambda s: s.value_counts().max() if s.notna().any() else 0)
print(g.to_string())
for y in (2017, 2018, 2019):
    t = R[R.season == y].sort_values("grade", ascending=False).head(10)
    print(f"   {y} top 10 by grade: " + "; ".join(f"{n} {gr:.4f} ({st:.0f}*)" for n, gr, st in zip(t.player_name, t.grade, t.stars)))

stamp("5. drafted-too-young check, on the rule (Fable 9b-2): drafted in D with D - HS class < 3 (each named)")
fmt = lambda v: "-" if pd.isna(v) else str(int(v))
for lab, col in (("recruit class alone", "hs_recruit"), ("the rule (recruit; roster only if 2+ older)", "hs_oldest")):
    n = (D[col].notna() & (D.season - D[col] < 3)).sum()
    print(f"   {lab}: {n}")
young = D[D.hs_oldest.notna() & (D.season - D.hs_oldest < 3)]
print(f"   of these, in the draft-slot model's window (drafts 2015-2026): {(young.season >= 2015).sum()}")
for r in young.itertuples():
    print(f"   {r.season} R{r.round} {r.position} {r.pfr_player_name} ({r.college}): recruit {fmt(r.hs_recruit)}, "
          f"roster {fmt(r.hs_roster)}, first usage {fmt(r.hs_first)}")

D.drop(columns=["nk"]).to_csv(os.path.join(OUT, "draft_links.csv"), index=False)
print("\nwritten: out/draft_links.csv (every skill pick 2011-2026 with its id / name link, recruit class and age)")
