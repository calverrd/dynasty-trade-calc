"""J97 step 1: what the page would have had after each week. Reads no later result.
python prep.py REPO RAW PRICES WORK
RAW: nflverse's snap counts and players table (snaps_YYYY.csv, players.csv). PRICES: every saved version of dynastyprocess/data's values-players.csv, one csv each, <date>_<sha>.csv.
Writes WORK/stats_YYYY.json (the Stats tab's own files, with the games a man played without a touch put back in 2016-2025, as scripts/build_stats.py has done for every season built since) and WORK/prices.json."""
import csv, datetime as dt, glob, json, os, re, sys, unicodedata
import numpy as np, pandas as pd

POS = ("QB", "RB", "WR", "TE"); TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}      # build_stats.py
A, B = 9.26091069, -0.02351263      # DynastyProcess's log value on its 2QB rank: one line in every year (rookie_prices/lab.py, J81)
YEARS = range(2011, 2026); CHECK = (4, 6, 8, 10, 12)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))


def tuesday(y, week):      # J81's: the Tuesday after week `week` of season y
    d = dt.date(y, 9, 1)
    while d.weekday(): d += dt.timedelta(days=1)
    return d + dt.timedelta(days=3 + 7 * (week - 1) + 5)


def stats(repo, raw, y, pl):
    d = json.load(open(f"{repo}/data/stats/{y}.json")); c = d["cols"]; i = {k: n for n, k in enumerate(c)}; f = f"{raw}/snaps_{y}.csv"; added = 0
    for g, p in d["players"].items(): p["sl"] = g; p.pop("rf", None)      # the ownership stand-in goes by this id
    if os.path.exists(f):
        have = {(g, r[i["w"]]) for g, p in d["players"].items() for r in p["rows"]}
        for r in csv.DictReader(open(f)):
            if r["game_type"] != "REG" or float(r["offense_snaps"] or 0) <= 0 or r["pfr_player_id"] not in pl: continue
            q = pl[r["pfr_player_id"]]; g, w = q["gsis_id"], int(r["week"]); p = q["position"] if q["position"] in POS else r["position"]
            if p not in POS or (g, w) in have: continue
            row = [0] * len(c); s = float(r["offense_pct"] or 0)
            for k, v in (("w", w), ("tm", TEAM.get(r["team"], r["team"])), ("opp", TEAM.get(r["opponent"], r["opponent"])), ("snp", int(float(r["offense_snaps"]))), ("snpp", round(100 * s if s <= 1.5 else s, 1))): row[i[k]] = v
            d["players"].setdefault(g, {"n": q["display_name"], "pos": p, "sl": g, "rows": []})["rows"].append(row); have.add((g, w)); added += 1
    for p in d["players"].values(): p["rows"].sort(key=lambda r: r[i["w"]])
    n = sum(len(p["rows"]) for p in d["players"].values()); print(f"{y}: {n} player-games, {added} of them put back, {len(d['players'])} men, {d['weeks']} weeks")
    return {"season": y, "final": False, "weeks": d["weeks"], "cols": c, "players": d["players"]}


def priors(raw, y, d, pl):
    """build_stats.py's role_priors: [PPR points a game last season (4+ games), NFL season, draft pick (262 = none)]. Last season's games: a snap, a touch or a point"""
    w = pd.read_csv(f"{raw}/stats_{y - 1}.csv", low_memory=False); w = w[w.season_type == "REG"].drop_duplicates(["player_id", "week"]); z = lambda k: pd.to_numeric(w[k], errors="coerce").fillna(0)
    w = pd.DataFrame({"id": w.player_id, "w": w.week.astype(int), "pts": z("fantasy_points_ppr"), "touch": z("carries") + z("targets") + z("attempts")})
    s = pd.read_csv(f"{raw}/snaps_{y - 1}.csv", low_memory=False); s = s[s.game_type == "REG"]; s = pd.DataFrame({"id": [pl[i]["gsis_id"] if i in pl else None for i in s.pfr_player_id], "w": s.week.astype(int), "snp": pd.to_numeric(s.offense_snaps, errors="coerce").fillna(0)}).dropna().drop_duplicates(["id", "w"])
    g = w.merge(s, on=["id", "w"], how="outer").fillna({"pts": 0, "touch": 0, "snp": 0}); g = g[(g.snp > 0) | (g.touch > 0) | (g.pts != 0)].groupby("id").pts.agg(["mean", "size"]); ppg = g[g["size"] >= 4]["mean"].round(2).to_dict()
    for i, p in d["players"].items():
        q = MEN.get(i, {}); r, k = q.get("rookie_season"), q.get("draft_pick"); p["rf"] = [ppg.get(i), max(1, y - int(float(r)) + 1) if r else None, int(float(k)) if k else 262]


def load_prices(folder):
    """{date: rows}: id (one man under every name), player, pos, age, rank, lv (log value)"""
    raw = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        if os.path.getsize(f) < 5000: sys.exit(f"{os.path.basename(f)} came down short")
        q = pd.read_csv(f, encoding="utf-8-sig").rename(columns={"mergename": "player", "dyno2QBECR": "ecr_2qb"})
        if "ecr_2qb" not in q: continue
        q = q[q.pos.isin(POS)].copy()
        for k in ("ecr_2qb", "age"): q[k] = pd.to_numeric(q[k], errors="coerce")
        q = q[q.ecr_2qb.notna()]; q["key"] = q.player.map(norm); q["fp"] = pd.to_numeric(q["fp_id"], errors="coerce") if "fp_id" in q else np.nan
        raw[dt.date.fromisoformat(os.path.basename(f)[:10])] = q
    ids = {}
    for q in raw.values():
        for k, p, i in q.loc[q.fp.notna(), ["key", "pos", "fp"]].itertuples(index=False): ids.setdefault((k, p), int(i))
    out = {}
    for d, q in raw.items():
        q["id"] = [str(int(i)) if i == i else str(ids.get((k, p), f"{k}-{p}")) for k, p, i in zip(q.key, q.pos, q.fp)]
        q = q.sort_values("ecr_2qb").drop_duplicates("id").reset_index(drop=True); q["rank"] = q.ecr_2qb.rank(method="first"); q["lv"] = A + B * q.ecr_2qb; out[d] = q[["id", "player", "pos", "age", "rank", "lv"]]
    return out


if __name__ == "__main__":
    repo, raw, folder, work = sys.argv[1:5]; os.makedirs(work, exist_ok=True)
    pl = {r["pfr_id"]: r for r in csv.DictReader(open(f"{raw}/players.csv")) if r["pfr_id"] and r["gsis_id"]}
    MEN = {r["gsis_id"]: r for r in csv.DictReader(open(f"{raw}/players.csv")) if r["gsis_id"]}
    with open(f"{work}/men.csv", "w") as f: f.write("gid,rookie\n" + "\n".join(f"{g},{r['rookie_season']}" for g, r in MEN.items() if r["rookie_season"]) + "\n")
    for y in YEARS:
        d = stats(repo, raw, y, pl)
        if y >= 2013: priors(raw, y, d, pl)
        json.dump(d, open(f"{work}/stats_{y}.json", "w"), separators=(",", ":"))
    ktc = sorted([(p.get("superflexValues") or {}).get("value") or 0 for p in json.load(open(f"{repo}/ktc.json"))["players"] if p.get("position") in POS], reverse=True)
    days = load_prices(folder); O = {}
    for y in range(2020, 2026):
        for W in CHECK:
            t = tuesday(y, W); d = next((x for x in sorted(days) if t <= x <= t + dt.timedelta(days=13)), None)
            if d is None: print(f"{y} Week {W}: no price file within 13 days"); continue
            q = days[d]; O[f"{y}|{W}"] = {"date": d.isoformat(), "p": [[i, n, p, None if a != a else a, int(r), round(l, 4), ktc[min(int(r) - 1, len(ktc) - 1)]] for i, n, p, a, r, l in q.itertuples(index=False)]}
    json.dump(O, open(f"{work}/prices.json", "w")); print("price files used:", ", ".join(f"{k} {v['date']} ({len(v['p'])})" for k, v in O.items()))
