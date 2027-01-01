"""What a game is, by the owner's rule of Dec 21 (an offensive snap, with or without a stat line; so a game with only a tackle on a kick isn't one), against the rule the 2.0 models' results still use (a stat line). README.md, "The result itself".
  python label.py RAW [PAGE_ROOT]      RAW: stats_YEAR.csv, snaps_YEAR.csv (from 2013), players.csv. Classes 2011-2023 only (Years 2-4: 2011-2022); PAGE_ROOT: this season's rookies on the Rookies 2.0 page beside the Stats tab"""
import json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; ROOT = sys.argv[2] if len(sys.argv) > 2 else os.path.abspath(os.path.join(HERE, "..", "..", "..")); MARK = {"WR": 14, "RB": 14, "TE": 12}
pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False)[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
W = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "targets", "carries", "attempts"]) for y in range(2011, 2026)]); W = W[(W.season_type == "REG") & (W.week <= 17)]
S = pd.concat([pd.read_csv(f"{RAW}/snaps_{y}.csv", low_memory=False, usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"]) for y in range(2013, 2026)]); S = S[(S.game_type == "REG") & (S.offense_snaps > 0) & (S.week <= 17)].merge(pl, left_on="pfr_player_id", right_on="pfr_id").rename(columns={"gsis_id": "player_id"})[["player_id", "season", "week"]]
for pos, mark in MARK.items():
    I = pd.read_csv(f"{HERE}/../rookies_v2/{pos.lower()}_rookies.csv"); I = I[I.yr.between(2011, 2023) & I.gsis.notna()].copy(); w = W[W.player_id.isin(I.gsis)].copy(); w["p"] = w.fantasy_points_ppr + (.5 * w.receptions.fillna(0) if pos == "TE" else 0)
    a = w.groupby(["player_id", "season"]).agg(g=("week", "nunique"), p=("p", "sum")); a = a.join(pd.concat([w.loc[(w.season < 2013) | (w[["targets", "carries", "attempts"]].fillna(0).sum(axis=1) > 0), ["player_id", "season", "week"]], S[S.player_id.isin(I.gsis)]]).drop_duplicates().groupby(["player_id", "season"]).size().rename("G"), how="outer").fillna(0)
    ppg = [{k: v.p / v[g] if v[g] >= 7 else 0. for k, v in a.iterrows()} for g in ("g", "G")]; two = lambda d, r, first: sum(sorted((d.get((r.gsis, r.yr + j), 0.) for j in range(first, first + 3)), reverse=True)[:2]) / 2
    for name, first, last in (("Years 1-3", 0, 2023), ("Years 2-4", 1, 2022)):
        T = I[I.yr <= last]; o, n = [pd.Series([two(d, r, first) for r in T.itertuples()], index=T.index) for d in ppg]; assert first or (o - T.hit).abs().max() < .01
        print(f"{pos} {name}: {len(T)} drafted; best two seasons averaged moves by half a point or more for {int(((o - n).abs() >= .5).sum())}; at {mark}+ {int((o >= mark).sum())} hits by a stat line, {int((n >= mark).sum())} by a snap, {int(((o >= mark) != (n >= mark)).sum())} change; at 6 to 16: " + ", ".join(f"{k}+ {int(((o >= k) != (n >= k)).sum())}" for k in (6, 8, 10, 12, 14, 16)))
d, s = json.load(open(f"{ROOT}/data/rookies-beta.json")), json.load(open(f"{ROOT}/data/stats/{json.load(open(f'{ROOT}/data/rookies-beta.json'))['season']}.json")); c = {k: i for i, k in enumerate(s["cols"])}; P = {}
for p in s["players"].values(): P.setdefault((p["n"], p["pos"]), p)
for pos in MARK:
    both = []
    for r in d["pos"][pos]["rows"]:
        z = dict(zip(d["pos"][pos]["fields"], r)); p = P.get((z["n"], pos))
        if z["yr"] == d["season"] and p and z["pg"] is not None:
            R = [[x or 0 for x in t] for t in p["rows"] if t[0] <= 17]; v = lambda t, k: t[c[k]]
            both.append((z["n"], z["pg"], sum(.04 * v(t, "py") + 6 * v(t, "ptd") - 2 * v(t, "int") + .1 * (v(t, "ry") + v(t, "cy")) + 6 * (v(t, "rtd") + v(t, "ctd") + v(t, "sttd")) + (1.5 if pos == "TE" else 1) * v(t, "rec") - 2 * v(t, "fl") + 2 * (v(t, "p2") + v(t, "r2") + v(t, "c2")) for t in R) / len(R)))
    off = [(n, a, round(b, 1)) for n, a, b in both if abs(a - b) >= .3]; print(f"{pos}, rookies of {d['season']}: {len(both)}; points a game 0.3 or more from the Stats tab for {len(off)}: " + ", ".join(f"{n} {a} v {b}" for n, a, b in off))
