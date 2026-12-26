import pandas as pd, numpy as np, warnings
warnings.filterwarnings("ignore")

RAW = "/home/antigravity/dec22_raw"
g = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
g = g[(g.game_type == "REG") & (g.season.between(2013, 2026))].copy()
g["indoor"] = g.roof.isin(["dome", "closed"])
g["out"] = ~g.indoor
g["temp_n"] = pd.to_numeric(g.temp, errors="coerce")
g["wind_n"] = pd.to_numeric(g.wind, errors="coerce")

print(f"=== Weather Tab Audit (nflverse games.csv + stats 2013-2026 REG, Dec 25 2026) ===")
print(f"Total REG games 2013-2026: {len(g)} | outdoor: {int(g.out.sum())} | indoor: {int(g.indoor.sum())}")
print(f"Outdoor with temp: {int((g.out & g.temp_n.notna()).sum())} | wind: {int((g.out & g.wind_n.notna()).sum())}")

# 1. Heat > 85F calendar distribution (Weeks 1-4 vs 5+)
hot = g[g.out & (g.temp_n > 85)]
print(f"\n1. HEAT > 85°F CALENDAR CONFOUND (2013-2026 outdoor, n={len(hot)} games):")
print(f"   Weeks 1-4: {int((hot.week <= 4).sum())} / {len(hot)} ({100*(hot.week<=4).mean():.1f}%)")
print(f"   Week breakdown: {hot.week.value_counts().sort_index().to_dict()}")

# 2. Load player stats 2013-2026 REG, compute % vs each player's own OTHER-game season avg
cols = ["player_id", "season", "week", "season_type", "position", "recent_team", "team", "fantasy_points_ppr"]
S = []
for y in range(2013, 2027):
    df = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False)
    tm_col = "team" if "team" in df.columns else "recent_team"
    use = ["player_id", "season", "week", "season_type", "position", tm_col, "fantasy_points_ppr"]
    df = df[[c for c in use if c in df.columns]].rename(columns={tm_col: "tm"})
    df = df[(df.season_type == "REG") & df.position.isin(["QB", "RB", "WR", "TE"])]
    S.append(df)
S = pd.concat(S, ignore_index=True)
S["ppr"] = pd.to_numeric(S.fantasy_points_ppr, errors="coerce").fillna(0.0)
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA"}
S["tm"] = S.tm.replace(FIX)
g["home_tm"] = g.home_team.replace(FIX)
g["away_tm"] = g.away_team.replace(FIX)

# Attach game_id & weather via home/away
gh = g[["game_id", "season", "week", "home_tm", "out", "indoor", "temp_n", "wind_n"]].rename(columns={"home_tm": "tm"})
ga = g[["game_id", "season", "week", "away_tm", "out", "indoor", "temp_n", "wind_n"]].rename(columns={"away_tm": "tm"})
gm = pd.concat([gh, ga], ignore_index=True).drop_duplicates(["season", "week", "tm"])
S = S.merge(gm, on=["season", "week", "tm"], how="inner")

# Eligibility matching Barrett/weather_report spirit: >=5 games, season avg >= 8 (QB) or 5 (RB/WR/TE)
ps = S.groupby(["player_id", "season", "position"]).agg(n=("ppr", "size"), tot=("ppr", "sum")).reset_index()
ps["avg"] = ps.tot / ps.n
min_avg = ps.position.map({"QB": 8.0, "RB": 5.0, "WR": 5.0, "TE": 5.0})
ps = ps[(ps.n >= 5) & (ps.avg >= min_avg)]
S = S.merge(ps[["player_id", "season", "position", "n", "tot"]], on=["player_id", "season", "position"], how="inner")
S["other_avg"] = (S.tot - S.ppr) / (S.n - 1)
S = S[S.other_avg > 0].copy()

# Aggregate per game-position: sum(ppr) / sum(other_avg) - 1
gp = S.groupby(["game_id", "season", "week", "position", "out", "indoor", "temp_n", "wind_n"], dropna=False).agg(
    act=("ppr", "sum"), exp=("other_avg", "sum")
).reset_index()
gp["pct"] = 100.0 * (gp.act / gp.exp - 1.0)
# Also pass composite (QB+WR+TE pooled)
g_pass = S[S.position.isin(["QB", "WR", "TE"])].groupby(["game_id", "season", "week", "out", "indoor", "temp_n", "wind_n"], dropna=False).agg(
    act=("ppr", "sum"), exp=("other_avg", "sum")
).reset_index()
g_pass["position"] = "PASS"
g_pass["pct"] = 100.0 * (g_pass.act / g_pass.exp - 1.0)
gp = pd.concat([gp, g_pass], ignore_index=True)

# 2a. Wind 10-14 vs 15-19 vs 20+ (outdoor only, ref = wind < 10)
print("\n2. WIND BUCKETS — 10-14 vs 15-19 vs 20+ mph (2013-2026 outdoor, games.csv wind, % vs player other-game avg):")
print(f"   {'Bucket':<18s} {'Games':>6s} | {'PASS':>7s} {'QB':>7s} {'RB':>7s} {'WR':>7s} {'TE':>7s}")
out = gp[gp.out & gp.wind_n.notna()].copy()
for lab, m in [
    ("0-9 mph (ref)", out.wind_n < 10),
    ("10-14 mph", out.wind_n.between(10, 14)),
    ("15-19 mph", out.wind_n.between(15, 19)),
    ("20+ mph", out.wind_n >= 20),
    ("10-19 combined", out.wind_n.between(10, 19)),
]:
    sub = out[m]
    ng = sub[sub.position == "QB"].game_id.nunique()
    vals = []
    for p in ["PASS", "QB", "RB", "WR", "TE"]:
        sp = sub[sub.position == p]
        v = 100.0 * (sp.act.sum() / sp.exp.sum() - 1.0) if len(sp) else np.nan
        vals.append(f"{v:+6.1f}%")
    print(f"   {lab:<18s} {ng:>6d} | " + " ".join(vals))

# 2b. Heat > 85F controlling for Weeks 1-4
print("\n3. HEAT > 85°F vs 40-85°F (2013-2026 outdoor, wind < 15, ALL weeks vs WEEKS 1-4 vs WEEKS 5+):")
print(f"   {'Bucket':<28s} {'Games':>6s} | {'PASS':>7s} {'QB':>7s} {'RB':>7s} {'WR':>7s} {'TE':>7s}")
clean_t = gp[gp.out & gp.temp_n.notna() & (gp.wind_n.fillna(0) < 15)].copy()
for lab, m in [
    ("All wks: 40-85°F", clean_t.temp_n.between(40, 85)),
    ("All wks: >85°F", clean_t.temp_n > 85),
    ("Wks 1-4: 40-85°F", (clean_t.week <= 4) & clean_t.temp_n.between(40, 85)),
    ("Wks 1-4: >85°F", (clean_t.week <= 4) & (clean_t.temp_n > 85)),
    ("Wks 5+:  40-85°F", (clean_t.week >= 5) & clean_t.temp_n.between(40, 85)),
    ("Wks 5+:  >85°F", (clean_t.week >= 5) & (clean_t.temp_n > 85)),
]:
    sub = clean_t[m]
    ng = sub[sub.position == "QB"].game_id.nunique()
    vals = []
    for p in ["PASS", "QB", "RB", "WR", "TE"]:
        sp = sub[sub.position == p]
        v = 100.0 * (sp.act.sum() / sp.exp.sum() - 1.0) if len(sp) else np.nan
        vals.append(f"{v:+6.1f}%")
    print(f"   {lab:<28s} {ng:>6d} | " + " ".join(vals))

# 3. Era check on team scoring & rain notes in games.csv
g["tot_pts"] = g.home_score + g.away_score
g["has_rain"] = g.roof.isin(["outdoors", "open"]) & g.get("weather", pd.Series("", index=g.index)).astype(str).str.lower().str.contains("rain|shower", na=False)
g["has_snow"] = g.roof.isin(["outdoors", "open"]) & g.get("weather", pd.Series("", index=g.index)).astype(str).str.lower().str.contains("snow|flurr", na=False)
if "total_line" in g.columns:
    g["over_diff"] = g.tot_pts - g.total_line
    print("\n4. GAMES.CSV CHECK (2013-2017 vs 2018-2026) — columns available:", [c for c in ["temp", "wind", "roof", "total_line", "weather"] if c in g.columns])
    for era, em in [("2013-2017", g.season <= 2017), ("2018-2026", g.season >= 2018)]:
        sub = g[em & g.out & g.temp_n.notna()]
        hi_w = sub[sub.wind_n.between(15, 19)]
        w20 = sub[sub.wind_n >= 20]
        cold = sub[sub.temp_n <= 20]
        print(f"   {era}: outdoor={len(sub)} | w15-19={len(hi_w)} (pts={hi_w.tot_pts.mean():.1f}, vs_line={hi_w.over_diff.mean():+.1f}) | w20+={len(w20)} (pts={w20.tot_pts.mean():.1f}, vs_line={w20.over_diff.mean():+.1f}) | <=20F={len(cold)} (pts={cold.tot_pts.mean():.1f}, vs_line={cold.over_diff.mean():+.1f})")
    # Check 2013-2026 indoor vs outdoor
    o1 = g[g.out & g.total_line.notna()]
    i1 = g[g.indoor & g.total_line.notna()]
    print(f"   2013-2026 totals: outdoor avg={o1.tot_pts.mean():.2f} (vs line {o1.over_diff.mean():+.2f}, n={len(o1)}) | indoor avg={i1.tot_pts.mean():.2f} (vs line {i1.over_diff.mean():+.2f}, n={len(i1)})")
