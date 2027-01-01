#!/usr/bin/env python3
"""Targets for 2003-2008, which nflverse's weekly stats don't have (the feed named no receiver on a pass that wasn't caught). The play's text names him:
"pass incomplete short right to 83-L.Evans", "pass deep left intended for 11-R.Williams INTERCEPTED". Jersey + team + week on the weekly rosters, last name checked.
Checked on 2002, 2009 and 2010, where the feed has them. Writes LAB_DIR/targets.pkl (player_id, season, week, tgt_x)."""
import os, re
import numpy as np, pandas as pd
RAW = os.environ["RAW_DIR"]; LAB = os.environ["LAB_DIR"]
TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA"}
P = re.compile(r"(?:pass incomplete[^.\[]*? to|intended for) (\d{1,2})-([A-Z][a-z]{0,2}\. ?(?:St\. )?[A-Z][\w\'\-]+)")
norm = lambda s: re.sub(r"[^a-z]", "", str(s).lower())
out = []
for y in (2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010):
    d = pd.read_parquet(f"{RAW}/pbp/pbp_{y}.parquet", columns=["week", "season_type", "desc", "posteam", "pass_attempt", "sack", "complete_pass", "receiver_player_id", "two_point_attempt"])
    d = d[(d.season_type == "REG") & (d.pass_attempt == 1) & (d.sack != 1) & (d.two_point_attempt != 1) & ~d.desc.fillna("").str.contains("No Play", regex=False)]
    c = d[d.complete_pass == 1].groupby(["receiver_player_id", "week"]).size()
    m = d[d.complete_pass != 1]; r = []
    for t, w, s in zip(m.posteam, m.week, m.desc):
        h = P.search(s)
        if h: r.append((TEAM.get(t, t), int(w), int(h[1]), h[2]))
    M = pd.DataFrame(r, columns=["team", "week", "jersey", "nm"])
    ro = pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False, usecols=["team", "jersey_number", "full_name", "gsis_id", "week"]).dropna()
    ro["team"] = ro.team.replace(TEAM); ro["jersey"] = pd.to_numeric(ro.jersey_number, errors="coerce").fillna(-1).astype(int)
    k = M.reset_index().merge(ro, on=["team", "week", "jersey"], how="left")
    k = k[[isinstance(f, str) and norm(n.split(".")[-1])[:5] in norm(f) for n, f in zip(k.nm, k.full_name)]].drop_duplicates("index")
    # not on that week's roster file under that number: the same team's other weeks
    z = M.loc[~M.index.isin(k["index"])].reset_index().merge(ro.drop(columns="week").drop_duplicates(["team", "jersey", "gsis_id"]), on=["team", "jersey"], how="left")
    z = z[[isinstance(f, str) and norm(n.split(".")[-1])[:5] in norm(f) for n, f in zip(z.nm, z.full_name)]].drop_duplicates("index")
    # nor under that number at all that season: the only player on the team with that first letter and last name
    ru = ro.drop(columns="week").drop_duplicates(["team", "gsis_id"]); u = M.loc[~M.index.isin(pd.concat([k, z])["index"])].reset_index().merge(ru.drop(columns="jersey"), on="team", how="left")
    if len(u): u = u[[isinstance(f, str) and n[0].lower() == f[0].lower() and norm(n.split(".")[-1]) == norm(re.sub(r" (Jr|Sr|II|III|IV|V)\.?$", "", f).split(" ")[-1]) for n, f in zip(u.nm, u.full_name)]]
    u = u[~u["index"].duplicated(keep=False)] if len(u) else k.iloc[:0]
    z = pd.concat([z, u]); a = pd.concat([k, z]).groupby(["gsis_id", "week"]).size()
    T = pd.concat([c.rename_axis(["player_id", "week"]), a.rename_axis(["player_id", "week"])], axis=1).fillna(0).sum(axis=1).rename("tgt_x").reset_index(); T["season"] = y
    out.append(T); print(y, "not caught", len(m), "| text names a receiver", len(M), "| matched", len(k) + len(z), end="")
    if y in (2002, 2009, 2010):
        st = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False); st = st[st.season_type == "REG"][["player_id", "week", "position", "targets"]]
        q = st.merge(T, on=["player_id", "week"], how="left").fillna({"tgt_x": 0}); q = q[(q.targets > 0) | (q.tgt_x > 0)]; s = q.groupby("player_id")[["targets", "tgt_x"]].sum(); s = s[s.targets >= 20]
        print(f" | against the feed: player-games equal {(q.targets == q.tgt_x).mean():.1%}, totals {q.tgt_x.sum():.0f} vs {q.targets.sum():.0f}, players 20+ targets off by 3+ : {(abs(s.targets - s.tgt_x) >= 3).sum()} of {len(s)}", end="")
    print()
pd.concat(out).to_pickle(f"{LAB}/targets.pkl")
