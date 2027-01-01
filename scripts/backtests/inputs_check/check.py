"""Every input of the 2.0 prospect odds held against a second source. README.md has what it found on Dec 31 2026.
  python check.py birth   IDS.csv SLEEPER.json ROSTERS_FOLDER PLAYERS.csv     birthdays: ours (nflverse players) against the player-id table, Sleeper and each year's NFL rosters
  python check.py combine COMBINE.csv PRODAY.csv MENU.csv                     picks, weights and forties, 2011-2019, against the Combine and pro-day sheets kept in the player-id project's archive
  python check.py shares  FOLDER                                              running backs' share of catches and tight ends' share of yards: ours again from the college box scores (player_box_YEAR.csv), and those against the play-by-play (usage_players_YEAR.parquet)
Reads no result of any player. Nothing is written."""
import collections, glob, json, os, re, sys, unicodedata
import pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")); FAR = 30      # days: nearer than a month is a slip that changes no age rule
nk = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()))
def drafted(): d = pd.read_csv(f"{ROOT}/data/predraft_dataset.csv"); return d[d.pick.notna()]
def live(p): d = json.load(open(f"{ROOT}/data/predraft-{p}.json")); return pd.DataFrame(d["rows"], columns=d["fields"])


def birth(ids, sleeper, rosters, players):
    S = json.load(open(sleeper)); I = pd.read_csv(ids, dtype=str).drop_duplicates("gsis_id").set_index("gsis_id"); R = collections.defaultdict(collections.Counter)
    for f in glob.glob(f"{rosters}/roster_weekly_*.csv"):
        for g, b in pd.read_csv(f, usecols=["birth_date", "gsis_id"], dtype=str).dropna().drop_duplicates().itertuples(index=False): R[g][b[:10]] += 1
    byg = {v["gsis_id"].strip(): v for v in S.values() if v.get("gsis_id")}; pl = pd.read_csv(players, dtype=str).drop_duplicates("gsis_id").set_index("gsis_id").birth_date
    q = pd.read_csv(f"{ROOT}/scripts/backtests/prospects_v3/qb_inputs.csv").query("yr >= 2011").assign(pos="QB", birth=None); D = pd.concat([drafted()[["name", "pos", "yr", "pick", "gsis", "birth"]], q[["name", "pos", "yr", "pick", "gsis", "birth"]]]); D = D[D.gsis.notna()]; n = 0; bad = []
    far = lambda a, b: abs((pd.Timestamp(a) - pd.Timestamp(b)).days) >= FAR
    for r in D.itertuples():
        ours = r.birth if isinstance(r.birth, str) else pl.get(r.gsis)
        if not isinstance(ours, str): continue
        n += 1; a = I.birthdate.get(r.gsis); s = (S.get(str(I.sleeper_id.get(r.gsis))) or byg.get(r.gsis) or {}).get("birth_date"); two = isinstance(a, str) and isinstance(s, str)
        if two and far(a, ours) and far(s, ours) and not far(a, s): bad.append((r.name, r.pos, r.yr, int(r.pick), ours, a, s, " / ".join(f"{b} x{c}" for b, c in R[r.gsis].most_common())))
    print(f"birthdays: {n} drafted men of 2011 on; {len(bad)} where the other two agree with each other and not with ours"); print(pd.DataFrame(bad, columns="name pos yr pick ours id_table sleeper nfl_rosters".split()).sort_values("pick").to_string(index=False))


def combine(cb, pro, menu):
    r = lambda f: pd.read_csv(f, encoding="utf-8-sig", low_memory=False); C, P, M = r(cb)[["PLAYERID", "WEIGHT", "40"]], r(pro)[["PLAYERID", "40"]].rename(columns={"40": "pro"}), r(menu)[["PLAYERID", "NAME", "DRAFTYEAR", "PICK"]]
    m = M.merge(C, on="PLAYERID").merge(P, on="PLAYERID"); m["k"] = m.NAME.map(nk); d = drafted(); d = d[d.yr.between(2011, 2019)].assign(k=lambda x: x.name.map(nk)); j = d.merge(m.drop_duplicates(["k", "DRAFTYEAR"]), left_on=["k", "yr"], right_on=["k", "DRAFTYEAR"])
    for c in ("WEIGHT", "40", "pro", "PICK"): j[c] = pd.to_numeric(j[c], errors="coerce")
    w = j[j.wt.notna() & j.WEIGHT.notna()]; f = j[j.forty.notna() & j["40"].notna()]; print(f"combine: {len(d)} drafted backs, receivers and tight ends of 2011-2019, {len(j)} found; weights 8+ lb apart {((w.wt - w.WEIGHT).abs() >= 8).sum()} of {len(w)}; forties .05+ apart {((f.forty - f['40']).abs() > .0499).sum()} of {len(f)}, by class {f[(f.forty - f['40']).abs() > .0499].yr.value_counts().sort_index().to_dict()}")
    b = j[(j.pos == "RB") & (j.pick > 105)]; print("\nDay 3 backs with a Combine time there and none here:"); print(b[b.forty.isna() & b["40"].notna()][["name", "yr", "pick", "40", "pro"]].to_string(index=False)); print("\nDay 3 backs with a time here and no Combine time there:"); print(b[b.forty.notna() & b["40"].isna()][["name", "yr", "pick", "forty", "pro"]].to_string(index=False))


def shares(box):
    """ours, worked out again from the box scores (the team's total only in the games he has a line in, as the site has it); then the same season's box scores against the play-by-play, whole season over whole season"""
    B, U = [], []; v = ["receptions", "receivingYards"]
    for f in sorted(glob.glob(f"{box}/player_box_*.csv")): b = pd.read_csv(f, usecols=["athlete_name", "team_id", *v, "rushingAttempts", "game_id", "season"], low_memory=False); B.append(b[b.receptions.notna() | b.rushingAttempts.notna()])
    for f in sorted(glob.glob(f"{box}/usage_players_*.parquet")): U.append(pd.read_parquet(f, columns=["season", "pos_team_id", "player_name", "receptions", "receiving_yards"]))
    B = pd.concat(B).groupby(["athlete_name", "team_id", "season", "game_id"])[v].sum().reset_index(); T = B.groupby(["team_id", "game_id"])[v].sum().add_prefix("t_"); S = B.groupby(["team_id", "season"])[v].sum().add_prefix("s_"); B = B.join(T, on=["team_id", "game_id"])      # one line a game: rushing and receiving come as two
    B = B.groupby(["athlete_name", "team_id", "season"]).agg(**{c: (c, "sum") for c in [*v, *T]}, g=("game_id", "nunique")).reset_index().join(S, on=["team_id", "season"]); B["k"] = B.athlete_name.map(nk)
    U = pd.concat(U).rename(columns=dict(pos_team_id="team_id", receiving_yards="receivingYards")); U["k"] = U.player_name.map(nk); U = U.groupby(["k", "team_id", "season"])[v].sum().reset_index(); U = U.join(U.groupby(["team_id", "season"])[v].sum().add_prefix("s_"), on=["team_id", "season"]).set_index(["k", "team_id", "season"])
    for pos, col, a, x in (("rb", "rs", v[0], 1), ("te", "ms", v[1], 100)):
        L = live(pos); L = L[L.yr.between(2011, 2022) & (L.st != "proj")]; got = []
        for r in L.itertuples():
            c = B[(B.k == nk(r.n)) & B.season.between(r.yr - 6, r.yr - 1) & (B.g >= 6)]; c = c[c.season == c.season.max()]
            if len(c) != 1: continue
            c = c.iloc[0]; u = (c.k, c.team_id, c.season); u = U.loc[u] if u in U.index else None; o = getattr(r, col); got.append((r.n, r.yr, float("nan") if o is None else o * x, 100 * c[a] / c["t_" + a], 100 * c[a] / c["s_" + a], float("nan") if u is None else 100 * u[a] / u["s_" + a]))
        g = pd.DataFrame(got, columns="name yr ours again box_season plays_season".split()); h = g[g.ours.notna()]; e = (h.ours - h.again).abs(); w = g[g.plays_season.notna()]; d = (w.box_season - w.plays_season).abs()
        print(f"\n{pos.upper()} {col}: {len(L)} drafted 2011-2022, {len(h)} worked out again from the box scores: {int((e < .6).sum())} the same, {int((e >= 3).sum())} three or more points apart: " + ", ".join(f"{n} {o:.1f} v {z:.1f}" for n, o, z in h[e >= 3][["name", "ours", "again"]].itertuples(index=False)))
        print(f"  box scores against play-by-play, {len(w)} men: correlation {w.box_season.corr(w.plays_season):.3f}, median gap {d.median():.2f} points, {int((d >= 3).sum())} three or more apart"); print(w[d >= 3].round(1).to_string(index=False)); print("  ours is blank, the box scores have one:", ", ".join(f"{n} {y} {z:.1f}" for n, y, z in g[g.ours.isna()][["name", "yr", "again"]].itertuples(index=False)) or "nobody")


if __name__ == "__main__": dict(birth=birth, combine=combine, shares=shares)[sys.argv[1]](*sys.argv[2:])
