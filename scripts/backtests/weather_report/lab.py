"""How players did in each kind of weather against their own other games that season. PLAN.md. python3 lab.py RAW_DIR"""
import json, os, sys
import numpy as np
import pandas as pd
from games import load
RAW, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); N, SEED = 3000, 20261223
TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; FLOOR = {"QB": 8, "RB": 5, "WR": 5, "TE": 5, "K": 5, "DST": 3}; POS = list(FLOOR)
g, known, C, X = load(RAW); lines = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)


col = lambda d, c: pd.to_numeric(d[c], errors="coerce").fillna(0) if c in d else 0.0
P = []
for y in range(2000, 2027):
    w = pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", low_memory=False); w = w[w.season_type == "REG"]
    a = w[w.position.isin(["QB", "RB", "WR", "TE"])]; P.append(pd.DataFrame({"season": y, "week": a.week, "team": a.team.replace(TEAM), "id": a.player_id, "pos": a.position, "pts": col(a, "fantasy_points_ppr")}))
    k = w[(w.position == "K") & (col(w, "fg_att") + col(w, "pat_att") > 0)]
    kp = 3 * (col(k, "fg_made_0_19") + col(k, "fg_made_20_29") + col(k, "fg_made_30_39")) + 4 * col(k, "fg_made_40_49") + 5 * (col(k, "fg_made_50_59") + col(k, "fg_made_60_")) + col(k, "pat_made") \
        - col(k, "fg_missed") - col(k, "fg_blocked") - col(k, "pat_missed") - col(k, "pat_blocked")
    P.append(pd.DataFrame({"season": y, "week": k.week, "team": k.team.replace(TEAM), "id": k.player_id, "pos": "K", "pts": kp}))
    t = pd.read_csv(f"{RAW}/stats_team_week_{y}.csv", low_memory=False); t = t[t.season_type == "REG"] if "season_type" in t else t
    P.append(pd.DataFrame({"season": y, "week": t.week, "team": t.team.replace(TEAM), "id": "DST-" + t.team.replace(TEAM), "pos": "DST",
                           "pts": col(t, "def_sacks") + 2 * (col(t, "def_interceptions") + col(t, "fumble_recovery_opp") + col(t, "def_safeties") + col(t, "def_punt_blocks") + col(t, "def_pat_blocks") + col(t, "def_fg_blocks"))
                           + 6 * (col(t, "def_tds") + col(t, "special_teams_tds"))}))
P = pd.concat(P, ignore_index=True)
gm = pd.concat([pd.DataFrame({"game": g.index, "season": g.season, "week": g.week, "team": g[s + "_team"].replace(TEAM), "pa": g[o + "_score"]}) for s, o in (("home", "away"), ("away", "home"))])
P = P.merge(gm, on=["season", "week", "team"], how="left"); lost = P.game.isna(); say("player-games with no game in the schedule:", int(lost.sum()), "of", len(P)); P = P[~lost]
pa = P.pa.astype(float); P.loc[P.pos == "DST", "pts"] += np.select([pa == 0, pa <= 6, pa <= 13, pa <= 20, pa <= 27, pa <= 34], [10, 7, 4, 1, 0, -1], -4)[P.pos == "DST"]
q = P.groupby(["season", "id"]).pts; n, tot = q.transform("size"), q.transform("sum"); P["base"] = (tot - P.pts) / (n - 1).where(n > 1); P = P[(n >= 5) & (P.base >= P.pos.map(FLOOR))].copy(); P["game"] = P.game.astype(int)
S = P.groupby(["game", "pos"])[["pts", "base"]].sum().unstack("pos").reindex(g.index).fillna(0.0)   # each game's points and expected points by position
rng = np.random.default_rng(SEED)


def cell(mask, pos):
    ids = np.flatnonzero(mask.to_numpy()); a, b = sum(S["pts"][p].to_numpy()[ids] for p in pos), sum(S["base"][p].to_numpy()[ids] for p in pos); use = b > 0; a, b = a[use], b[use]
    if len(a) < 5: return None
    d = rng.integers(0, len(a), (N, len(a))); r = a[d].sum(1) / b[d].sum(1) - 1; lo, hi = np.percentile(r, [5, 95])
    return {"v": round(100 * (a.sum() / b.sum() - 1), 1), "lo": round(100 * lo, 1), "hi": round(100 * hi, 1), "g": int(len(a))}


say(f"population: regular season 2000-2026 through Week {int(g[g.season == 2026].week.max())}, {len(g)} games, {int(known.sum())} outdoor with measured rain, wind and temperature; players with 4+ other games that season averaging", FLOOR)
say("full-sample point differences against each player's own other games that season; [90% range, whole games redrawn 3,000 times]; * = the range includes 0")
fmt = lambda c: "-" if c is None else f"{c['v']:+.1f}{'*' if c['lo'] <= 0 <= c['hi'] else ''} [{c['lo']:+.1f}, {c['hi']:+.1f}]"
OUT = {}; PASS = ["QB", "WR", "TE"]
for title, D in (("classes", C), ("also printed", X)):
    say("\n" + title); say("class | games | passing game (QB, WR, TE) | " + " | ".join(POS))
    for nm, m in D.items():
        row = {p: cell(m, [p]) for p in POS}; row["pass"] = cell(m, PASS); row["games"] = int(m.sum()); OUT[nm] = row; say(nm, "|", row["games"], "|", fmt(row["pass"]), "|", " | ".join(fmt(row[p]) for p in POS))
say("\nby source: the passing game, stations 2000-2020 / reanalysis 2021-2026")
for nm, m in C.items():
    a, b = cell(m & (g.season <= 2020), PASS), cell(m & (g.season >= 2021), PASS); say(nm, "|", int((m & (g.season <= 2020)).sum()), fmt(a), "|", int((m & (g.season >= 2021)).sum()), fmt(b))
# PLAN: a heavier class that isn't at least as bad as the lighter one of its kind is pooled with it
KINDS = [("rain", [("A little rain", "little"), ("Rain", "rain"), ("Heavy rain", "heavy")]), ("snow", [("Snow", "snow"), ("Heavy snow", "deep")]),
         ("wind", [("Wind 10-14", "w10"), ("Wind 15-19", "w15"), ("Wind 20+", "w20")]), ("temp", [("21-32F", "cold"), ("20F or colder", "bitter")]), ("temp", [("Above 85F", "hot")]),
         ("base", [("Fair", "fair")]), ("base", [("Indoors", "indoors")])]
def union(q):
    m = C[q[0][0]].copy()
    for n, _ in q[1:]: m |= C[n]
    return m


rows = []
for kind, L in KINDS:
    groups = [[x] for x in L]; j = 1
    while j < len(groups):
        va, vb = (cell(union(q), PASS)["v"] for q in (groups[j - 1], groups[j]))
        if vb > va: groups[j - 1] += groups.pop(j); j = max(1, j - 1); continue
        j += 1
    for q in groups:
        m = union(q)
        r = {"k": q[0][1], "kind": kind, "of": [n for n, _ in q], "g": int(m.sum()), "pass": cell(m, PASS), **{p: cell(m, [p]) for p in POS}}; rows.append(r)
        if len(q) > 1: say("pooled (the heavier one wasn't as bad):", " + ".join(n for n, _ in q), "|", r["g"], "|", fmt(r["pass"]), "|", " | ".join(fmt(r[p]) for p in POS))
json.dump({"built": "2026-12-23", "seasons": [2000, 2026], "through": int(g[g.season == 2026].week.max()), "rows": OUT}, open(f"{HERE}/out/effects.json", "w"), indent=1)
open(f"{HERE}/out/results.txt", "w").write("\n".join(lines) + "\n")
