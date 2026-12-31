#!/usr/bin/env python3
"""Builds the college inputs the first lab couldn't: WR breakout from games played, WR expected points (the frozen input), QB sack rate. PLAN.md says how
each is defined. NO RESULT IS READ HERE: the frame's result columns are dropped on the first line that touches it, and nothing below fits or scores.

    python3 inputs.py [--work DIR]      # fetches the public college files (about 1 GB passes through, 150 MB stays), writes out/inputs_WR.csv, out/inputs_QB.csv, out/inputs.txt

The rules for matching a player and for each input are the Dec 26 run's (reviews/prospect_shadow_2/phase1_5_3_2.py and phase2_qb_sacks.py), with the
Dec 26 repair to breakout (scripts/backtests/shadow2_check/PLAN2.md). They are written again here because those two files score results as they go and
read this branch's data files; the players here are the Prospects 2.0 tab's (main at the first lab's commit). The printout holds the counts the Dec 26
run printed for the same thing, so a slip in the copy shows: breakout 377 of 414 with a 6+ game season, 26 newly early and 1 newly late before the
repair, 16 and 1 after; expected points 378 of 414; sack rate 129 of 150, the 2014 class 0 of 14, 2013's play-by-play with 29 sacks.
College seasons 2004-2022 (the first on file to the last before the 2023 draft).
"""
import os, re, sys, tempfile, urllib.request, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "p2_refine"))
import lab as B      # the first lab: main's files straight out of git, and the tab's own frame
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"      # public; the Dec 26 run's source
SEASONS = range(2004, 2023)      # the files start in 2004; 2022 is the last season before the last graded class
SACK_MIN = 2000                  # a season's play-by-play counts only with this many sacks marked (qb_model.py's number, as the Dec 26 run used it)
MIN_G, SHARE, EARLY, MIN_TG = 6, .20, 20.0, 30      # the live breakout rule (6 games, 20% of team yards, by age 20.0) and the frozen EPA gate (30 targets)
RESULTS = ("best_two", "best_any", "best_any_year", "best_one", "b2s", "up", "safe", "oof", "bsp", "p14", "p12", "ph", "p2", "now", "now_tier", "sc", "sc6")


def norm(s):      # the Dec 26 run's name key
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\.?$", "", str(s or "").lower().strip()).strip(); return re.sub(r"[^a-z0-9]", "", s)


def fetch(url, dst):
    if not (os.path.exists(dst) and os.path.getsize(dst) > 1000): urllib.request.urlretrieve(url, dst + ".tmp"); os.replace(dst + ".tmp", dst)
    return dst


def sacks(raw, y):
    """sacks with a named passer, by game, from the season's play-by-play (the big file is read once and removed)"""
    f = os.path.join(raw, f"sacks_{y}.csv")
    if not os.path.exists(f):
        big = fetch(f"{SDV}/espn_cfb_pbp/play_by_play_{y}.parquet", os.path.join(raw, f"pbp_{y}.parquet")); d = pd.read_parquet(big, columns=["game_id", "type.text", "passer_player_id"])
        d = d[(d["type.text"] == "Sack") & d.passer_player_id.notna()]; d.groupby(["game_id", "passer_player_id"]).size().rename("sk").reset_index().rename(columns={"passer_player_id": "athlete_id"}).to_csv(f, index=False); os.remove(big)
    return pd.read_csv(f).assign(season=y)


def choose(sub, yr, by):
    """one player among same-named ones: those seen in his last season (or the one before), then the most `by` (the Dec 26 run's rule, from qb_model.py)"""
    rec = sub
    for y in (yr - 1, yr - 2):
        if (sub.season == y).any(): rec = sub[sub.season == y]; break
    return sub[sub.athlete_id.isin(rec.athlete_id)].groupby("athlete_id")[by].sum().idxmax()


def main():
    work = sys.argv[sys.argv.index("--work") + 1] if "--work" in sys.argv else os.path.join(tempfile.gettempdir(), "p2_refine"); raw = os.path.join(work, "cfb_raw"); os.makedirs(raw, exist_ok=True)
    lines = []; say = lambda x="": (print(x, flush=True), lines.append(x)); L, root, _, _ = B.load(work)
    say(f"p2_more/inputs.py: college inputs for the Prospects 2.0 tab's players, classes {B.OLD[0]}-{B.LAST}. No result is read. College seasons {SEASONS[0]}-{SEASONS[-1]}; main read at {B.MAIN[:10]}")
    def players(pos, keep):
        D, _ = L.frame(pos); D = D.drop(columns=[c for c in D if c in RESULTS]); D = D[D.yr.between(B.OLD[0], B.LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); return D[["yr", "pick", "name", "rd"] + keep].assign(nk=D.name.map(norm), yr=D.yr.astype(int))
    W, Q = players("WR", ["eb"]), players("QB", ["aid"]); W["eb"] = np.stack(L.frame("WR")[0].pipe(lambda D: D[D.yr.between(B.OLD[0], B.LAST)].sort_values(["yr", "pick"], kind="stable")).X.values)[:, 2]      # the flag the tab's model uses
    birth = pd.read_csv(os.path.join(root, "data", "predraft_dataset.csv"), usecols=["pos", "yr", "pick", "birth"]); birth = birth[(birth.pos == "WR") & birth.pick.notna()].drop_duplicates(["yr", "pick"])
    W = W.merge(birth[["yr", "pick", "birth"]], on=["yr", "pick"], how="left", validate="1:1"); newW, newQ = W.yr >= B.FIRST, Q.yr >= B.FIRST

    # ---- the public files
    qb, wr, use = [], [], []
    for y in SEASONS:
        p = pd.read_csv(fetch(f"{SDV}/espn_cfb_player_box/player_box_{y}.csv", os.path.join(raw, f"player_box_{y}.csv")), low_memory=False, usecols=["category", "athlete_id", "athlete_name", "team_id", "game_id", "season", "completions/passingAttempts", "receivingYards"])
        p["athlete_id"] = pd.to_numeric(p.athlete_id, errors="coerce"); p = p[p.athlete_id.notna()].astype({"athlete_id": "int64"}); p["nk"] = p.athlete_name.map(norm)
        a = p[p.category == "passing"].copy(); a["att"] = pd.to_numeric(a["completions/passingAttempts"].astype(str).str.split("/").str[1], errors="coerce").fillna(0); qb.append(a[["season", "athlete_id", "nk", "game_id", "att"]])
        r = p[p.category == "receiving"].copy(); r["ry"] = pd.to_numeric(r.receivingYards, errors="coerce").fillna(0); wr.append(r[["season", "athlete_id", "nk", "team_id", "game_id", "ry"]])
        u = pd.read_parquet(fetch(f"{SDV}/espn_cfb_usage_players/usage_players_{y}.parquet", os.path.join(raw, f"usage_players_{y}.parquet")), columns=["season", "pos_team_id", "player_id", "player_name", "position_group", "games", "targets", "receiving_yards"]); use.append(u[u.player_id.notna()])
    QBG, WRG, UP = pd.concat(qb, ignore_index=True), pd.concat(wr, ignore_index=True), pd.concat(use, ignore_index=True)
    UP["athlete_id"] = pd.to_numeric(UP.player_id, errors="coerce"); UP = UP[UP.athlete_id.notna()].astype({"athlete_id": "int64"})
    for c in ("games", "targets", "receiving_yards"): UP[c] = pd.to_numeric(UP[c], errors="coerce").fillna(0)
    UP["nk"] = UP.player_name.map(norm); UP["tm"] = UP.groupby(["season", "pos_team_id"]).receiving_yards.transform("sum"); UP["ys"] = np.where(UP.tm > 0, UP.receiving_yards / UP.tm, np.nan)
    SK = pd.concat([sacks(raw, y) for y in SEASONS], ignore_index=True); tot = SK.groupby("season").sk.sum().reindex(list(SEASONS)).fillna(0).astype(int); ok = set(tot.index[tot >= SACK_MIN])
    say("sacks with a named passer, by season: " + ", ".join(f"{y} {n}" for y, n in tot.items()) + f". Seasons that count ({SACK_MIN}+): {len(ok)} of {len(tot)}; left out: {sorted(set(tot.index) - ok)}")

    # ---- QB: sack rate in his last 6+ game season, as a share of FBS passers that season (200+ attempts; 50+ for a passer below that); a flag where there is none
    g = QBG.groupby(["season", "athlete_id", "game_id"], as_index=False).att.sum().merge(SK, on=["season", "game_id", "athlete_id"], how="left").fillna({"sk": 0})
    S = g.groupby(["season", "athlete_id"], as_index=False).agg(games=("game_id", "nunique"), att=("att", "sum"), sk=("sk", "sum")); S["rate"] = np.where(S.season.isin(ok) & (S.att + S.sk > 0), S.sk / (S.att + S.sk), np.nan)
    hi, lo = S[S.season.isin(ok) & (S.att >= 200)].copy(), S[S.season.isin(ok) & (S.att >= 50)].copy(); hi["pct"], lo["pct"] = hi.groupby("season").rate.rank(pct=True), lo.groupby("season").rate.rank(pct=True)
    nx = hi.assign(season=hi.season - 1); pr = hi.merge(nx, on=["season", "athlete_id"], suffixes=("", "_next")); P200, P50 = hi.set_index(["season", "athlete_id"]).pct.to_dict(), lo.set_index(["season", "athlete_id"]).pct.to_dict()
    out = []
    for nk, yr in zip(Q.nk, Q.yr):
        sub = QBG[(QBG.nk == nk) & (QBG.season >= yr - 6) & (QBG.season < yr)]
        if sub.empty: out.append((np.nan, np.nan, np.nan)); continue
        aid = choose(sub, yr, "att"); s = S[(S.athlete_id == aid) & (S.season >= yr - 6) & (S.season < yr) & (S.games >= MIN_G)].sort_values("season")
        if s.empty: out.append((aid, np.nan, np.nan)); continue
        sy = int(s.season.iloc[-1]); out.append((aid, sy, P200.get((sy, aid), P50.get((sy, aid), np.nan)) if sy in ok else np.nan))
    Q["box_id"], Q["sk_season"], Q["sk_pct"] = zip(*out); Q["sk_miss"] = Q.sk_pct.isna() * 1.0; same = (Q.box_id == Q.aid)[Q.aid.notna() & Q.box_id.notna()]
    say(f"QB sack rate: same passer in consecutive seasons (200+ attempts), {len(pr)} pairs, r = {pr.rate.corr(pr.rate_next):+.3f}  [Dec 26, seasons 2009-2022: 540 pairs, +0.466]")
    say(f"  on file for {int(Q.sk_pct[newQ].notna().sum())} of {int(newQ.sum())} of {B.FIRST}-{B.LAST} [Dec 26: 129 of 150] and {int(Q.sk_pct[~newQ].notna().sum())} of {int((~newQ).sum())} of {B.OLD[0]}-{B.OLD[1]}; by class: " + ", ".join(f"{y} {int(d.sk_pct.notna().sum())}/{len(d)}" for y, d in Q.groupby("yr")))
    say(f"  the box-score player is v3's own id for {int(same.sum())} of {len(same)} quarterbacks who have both; no box-score match: {', '.join(Q.name[Q.box_id.isna() & newQ]) or 'none'} ({B.FIRST}-{B.LAST})")

    # ---- WR: breakout from the games he played (his yards / his team's in those games); the repair counts games with a target and no catch
    WRG = WRG.merge(WRG.groupby(["season", "game_id", "team_id"], as_index=False).ry.sum().rename(columns={"ry": "tm"}), on=["season", "game_id", "team_id"])
    G = WRG.groupby(["season", "athlete_id", "nk"], as_index=False).agg(games=("game_id", "nunique"), ry=("ry", "sum"), tm=("tm", "sum")); tg = UP.groupby(["season", "athlete_id"]).games.max().rename("tgt_games").reset_index()
    G = G.merge(tg, on=["season", "athlete_id"], how="left"); G["as_run"] = np.where(G.tm > 0, G.ry / G.tm, np.nan); k = np.maximum(G.tgt_games.fillna(0), G.games) / G.games; G["share"] = np.where(G.tm > 0, G.ry / (G.tm * k), np.nan); G["played"] = np.maximum(G.tgt_games.fillna(0), G.games)
    def breakout(col, games):
        age, seen = [], 0
        for nk, yr, bd in zip(W.nk, W.yr, W.birth):
            sub = G[(G.nk == nk) & (G.season >= yr - 6) & (G.season < yr)]
            if sub.empty: age.append(np.nan); continue
            ps = sub[(sub.athlete_id == choose(sub, yr, "ry")) & (sub[games] >= MIN_G)].sort_values("season")
            if ps.empty: age.append(np.nan); continue
            seen += yr >= B.FIRST; hit = ps[ps[col] >= SHARE]; dt = pd.to_datetime(bd, errors="coerce")
            age.append(25.0 if hit.empty else round((pd.Timestamp(int(hit.season.iloc[0]), 9, 1) - dt).days / 365.25, 2) if pd.notna(dt) else np.nan)
        return np.array(age), seen
    for tag, col, games in (("as the Dec 26 run had it (games with a catch)", "as_run", "games"), ("repaired (games with a target)", "share", "played")):
        age, seen = breakout(col, games); e = np.where(np.isnan(age), 21.5, age) <= EARLY; n = newW.values
        say(f"WR breakout, {tag}: a 6+ game season for {seen} of {int(n.sum())} of {B.FIRST}-{B.LAST}; against the tab's flag, newly early {int((e & (W.eb == 0))[n].sum())}, newly late {int((~e & (W.eb == 1))[n].sum())}" + ("  [Dec 26: 377 of 414; 26 and 1]" if col == "as_run" else "  [Dec 26: 16 and 1]"))
    W["bo_gp"] = age; W["eb_gp"] = np.where(np.isnan(age), W.eb, (age <= EARLY) * 1.0); W.loc[~newW, ["bo_gp"]] = np.nan; W.loc[~newW, "eb_gp"] = W.eb[~newW]      # no birth dates on file before 2011: the older classes keep the tab's flag
    say(f"  the form scored: repaired, and where no age can be worked out the tab's own flag stays. It differs from the tab's flag for {int((W.eb_gp != W.eb)[newW].sum())} of {int(newW.sum())} receivers of {B.FIRST}-{B.LAST} ({int(((W.eb_gp == 1) & (W.eb == 0)).sum())} newly early, {int(((W.eb_gp == 0) & (W.eb == 1)).sum())} newly late) and for none of {B.OLD[0]}-{B.OLD[1]}")

    # ---- WR: the frozen expected-points input: the all-FBS percentile (build_epa_input.py's file) of his peak season, and that season's college year
    E = pd.read_csv(os.path.join(HERE, "..", "prospect_ideas_lab", "out", "epa_input_fbs.csv.gz")); E["nk"] = E.player_name.map(norm); by_id, by_nm = E.groupby(["player_id", "season"]).pct.max().to_dict(), E.groupby(["nk", "season"]).pct.max().to_dict(); out = []
    for nk, yr in zip(W.nk, W.yr):
        sub = UP[(UP.nk == nk) & (UP.season >= yr - 6) & (UP.season < yr)]; w = sub[sub.position_group.isna() | (sub.position_group == "WR")]; sub = sub if w.empty else w
        if sub.empty: out.append((np.nan, np.nan, np.nan)); continue
        ps = sub[sub.athlete_id == choose(sub, yr, "targets")].sort_values("season").copy(); ps["cy"] = ps.season.rank(method="dense").astype(int); g6 = ps[(ps.games >= MIN_G) & (ps.targets >= MIN_TG) & ps.ys.notna()]
        if g6.empty: out.append((np.nan, np.nan, np.nan)); continue
        pk = g6.sort_values("ys").iloc[-1]; out.append((by_id.get((pk.player_id, int(pk.season)), by_nm.get((nk, int(pk.season)), np.nan)), float(pk.cy), int(pk.season)))
    W["epa_pct"], W["epa_cy"], W["epa_season"] = zip(*out); W.loc[W.epa_pct.isna(), "epa_cy"] = np.nan
    say(f"WR expected points: the percentile is on file for {int(W.epa_pct[newW].notna().sum())} of {int(newW.sum())} of {B.FIRST}-{B.LAST} [Dec 26: 378 of 414] and {int(W.epa_pct[~newW].notna().sum())} of {int((~newW).sum())} of {B.OLD[0]}-{B.OLD[1]}; by class: " + ", ".join(f"{y} {int(d.epa_pct.notna().sum())}/{len(d)}" for y, d in W.groupby("yr")))
    say(f"  college year of the peak season, {B.FIRST}-{B.LAST}: " + ", ".join(f"year {int(c)}: {n}" for c, n in W.epa_cy[newW].value_counts().sort_index().items()) + f"; the percentile file's sha256 {B.sha(os.path.join(HERE, '..', 'prospect_ideas_lab', 'out', 'epa_input_fbs.csv.gz'))[:16]}")

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    W[["yr", "pick", "name", "eb", "bo_gp", "eb_gp", "epa_pct", "epa_cy", "epa_season"]].to_csv(os.path.join(HERE, "out", "inputs_WR.csv"), index=False); Q[["yr", "pick", "name", "box_id", "sk_season", "sk_pct", "sk_miss"]].to_csv(os.path.join(HERE, "out", "inputs_QB.csv"), index=False)
    say(f"wrote out/inputs_WR.csv ({len(W)} receivers, sha256 {B.sha(os.path.join(HERE, 'out', 'inputs_WR.csv'))[:16]}) and out/inputs_QB.csv ({len(Q)} quarterbacks, sha256 {B.sha(os.path.join(HERE, 'out', 'inputs_QB.csv'))[:16]})")
    open(os.path.join(HERE, "out", "inputs.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__": main()
