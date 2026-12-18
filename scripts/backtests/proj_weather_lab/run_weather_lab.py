#!/usr/bin/env python3
"""Stage 1 weather lab (shadow mode; PLAN.md). Read-only on data/ and scripts/proj/; writes only OUT_DIR.

Inputs
  PANEL_DIR  a folder with pl_base.py's preds.pkl and D.pkl (PL_SEASONS=2021..2026; see PLAN Step 0)
  WX_DIR     fetch_weather.py's weather_hist / weather_hforecast / weather_prevrun .csv.gz
  GAMES_CSV  nflverse games.csv (K / D/ST lines and kickoffs for past seasons)
usage: python3 -I run_weather_lab.py REPO PANEL_DIR WX_DIR GAMES_CSV OUT_DIR

Players: baseline = the live recipe's walk-forward projection (ridge + boosting 50/50, clipped at 0). Each family's
terms multiply it: pred = base x (1 + sum b_j x_j), b fit by least squares on the residual (actual - base) of earlier
test seasons only (walk-forward). K / D/ST: baseline = kdst_log.ours() (the Schedule Edge model) with that season's
closing lines from games.csv; the same multiplicative terms. Scored on the seasons each source can fit and test.
"""
import importlib.util, json, os, sys, tempfile, shutil
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')

REPO, PANEL, WX, GAMES, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(17); NB = 3000; MIN_CELL = 20   # PLAN: 3,000 season-week resamples; 20 player-weeks a cell
TEAMFIX = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
tf = lambda t: TEAMFIX.get(t, t)

# ---------------------------------------------------------------- weather, per game, per source
def wx(name):
    f = os.path.join(WX, name + ".csv.gz")
    return pd.read_csv(f) if os.path.exists(f) else None
SRC = {}
for src, name, suf in (("realized", "weather_hist", ""), ("hforecast", "weather_hforecast", ""), ("prevrun_d1", "weather_prevrun", "_d1"), ("prevrun_d2", "weather_prevrun", "_d2")):
    W = wx(name)
    if W is None: continue
    W = W.rename(columns={f"{c}{suf}": c for c in ("rain_mm", "snow_cm", "wind_mph", "temp_f")} if suf else {})
    indoor = (W.roof_lookup == "dome") | ((W.roof_lookup == "retractable") & W.roof_nflverse.isin(["dome", "closed"]))
    W["indoor"] = indoor.astype(int)
    for c in ("rain_mm", "snow_cm", "wind_mph", "temp_f"): W.loc[indoor, c] = 0.0 if c != "temp_f" else 70.0
    if "pop_max" not in W: W["pop_max"] = np.nan
    W = W.dropna(subset=["rain_mm", "wind_mph", "temp_f"])
    # fixed-roof games aren't fetched (fetch_weather.py skips them): add them back as indoor, no weather, so the dome
    # terms see them; only seasons this source covers
    S_ = json.load(open(os.path.join(REPO, "scripts/backtests/proj_weather_lab/stadiums.json")))
    Gd = pd.read_csv(GAMES, low_memory=False); Gd = Gd[(Gd.game_type == "REG") & Gd.home_score.notna() & Gd.season.isin(W.season.unique())]
    sid = [S_["by_name"].get(n, i) for i, n in zip(Gd.stadium_id, Gd.stadium)]
    Gd = Gd[np.array([S_["ids"].get(x, [0, 0, "open"])[2] == "dome" for x in sid]) & ~Gd.game_id.isin(W.game_id).values]
    W = pd.concat([W, pd.DataFrame(dict(game_id=Gd.game_id, season=Gd.season, roof_lookup="dome", roof_nflverse=Gd.roof, rain_mm=0.0, snow_cm=0.0,
                                        wind_mph=0.0, temp_f=70.0, pop_max=np.nan, indoor=1))], ignore_index=True)
    SRC[src] = W.set_index("game_id")[["rain_mm", "snow_cm", "wind_mph", "temp_f", "pop_max", "indoor", "roof_lookup", "roof_nflverse"]]
S0 = json.load(open(os.path.join(REPO, "scripts/backtests/proj_weather_lab/stadiums.json")))
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
HOME_OPEN = {}   # team -> its home stadium is open-air (for road_in_dome): its most common home stadium
for t, grp in G[G.season >= 2021].groupby("home_team"):
    sid = grp.stadium_id.mode().iloc[0]; HOME_OPEN[tf(t)] = S0["ids"].get(sid, [0, 0, "open"])[2] == "open"

def flags(w, team, home):
    """The PLAN's terms for one team-game (w: a weather row). Thresholds: PLAN 'Terms tested' (weather research)."""
    r, s, wd, tp, ind = w.rain_mm, w.snow_cm, w.wind_mph, w.temp_f, w.indoor
    return dict(rain_light=float(0 < r < 6 and not ind), rain_heavy=float(r >= 6 and not ind),
                pop50=float((w.pop_max or 0) >= 50 and s == 0 and tp > 34 and not ind) if pd.notna(w.pop_max) else 0.0,
                snow_light=float(0 < s < 1.27 and not ind), snow_heavy=float(s >= 1.27 and not ind),
                wind_15_19=float(15 <= wd < 20 and not ind), wind_20p=float(wd >= 20 and not ind),
                cold_le20=float(tp <= 20 and r == 0 and s == 0 and not ind),
                dome=float(ind), road_in_dome=float(ind and not home and HOME_OPEN.get(team, False)))
# families -> (terms, positions). RB rain: receiving part only (x scaled by his receiving share). D/ST: boosts.
FAM = {"rain": (["rain_light", "rain_heavy"], {"QB", "WR", "TE", "K", "RB_rec"}), "rain_dst": (["rain_heavy"], {"DST"}),
       "pop50": (["pop50"], {"QB", "WR", "TE", "K"}),
       "snow": (["snow_light", "snow_heavy"], {"RB", "K"}), "snow_pass": (["snow_heavy"], {"QB", "WR", "TE"}),
       "wind": (["wind_15_19", "wind_20p"], {"QB", "WR", "TE", "K"}), "wind_dst": (["wind_15_19", "wind_20p"], {"DST"}),
       "cold": (["cold_le20"], {"QB", "WR", "K"}), "dome": (["dome", "road_in_dome"], {"QB", "RB", "WR", "TE", "K", "DST"})}

# ---------------------------------------------------------------- panels: players
import pickle
P = pickle.load(open(os.path.join(PANEL, "preds.pkl"), "rb")); D = pd.read_pickle(os.path.join(PANEL, "D.pkl"))
pr, ph = P["base"]; D["base"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
D = D[D.base.notna() & D.season.between(2021, 2026)].copy()
D["rec_pts"] = D.receptions.fillna(0) + 0.1 * D.receiving_yards.fillna(0) + 6 * D.receiving_tds.fillna(0)
gk = G.set_index("game_id")
D["home"] = [tf(t) == tf(gk.home_team.get(g, "")) for g, t in zip(D.game_id, D.team)]
pan = [D[["season", "week", "game_id", "team", "home", "position", "base", "ppr", "player_id", "rec_pts"]].rename(columns={"position": "pos", "ppr": "y"})]

# ---------------------------------------------------------------- panels: K and D/ST (kdst_log's own model and scoring)
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py")); KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
for f in os.listdir(os.path.join(REPO, "data/stats")): os.symlink(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
KL.DATA = tmp
kd = []
for season in range(2021, 2027):
    g = G[G.season == season].sort_values(["week", "gameday", "gametime"])
    rows = [[int(r.week), tf(r.home_team), tf(r.away_team), None if pd.isna(r.spread_line) else round(float(r.spread_line), 1),
             None if pd.isna(r.total_line) else round(float(r.total_line), 1), r.roof if isinstance(r.roof, str) else None,
             None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in g.itertuples()]
    json.dump({"season": season, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": rows}, open(os.path.join(tmp, "lines.json"), "w"))
    K, Dd = KL.load_stats(season)
    ak = {}
    for r in K: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.0) + KL.k_points(r)
    ad = {(r["w"], r["tm"]): KL.def_points(r) for r in Dd}
    for wk in sorted({r[0] for r in rows if r[6] is not None}):
        if wk < 3: continue   # the model needs games before the week (the kdst backtest's own start)
        O = KL.ours(season, wk)
        for r in g[g.week == wk].itertuples():
            for t, home in ((tf(r.home_team), True), (tf(r.away_team), False)):
                o = O.get(t)
                if not o: continue
                if o[0] is not None and ((wk, t) in ak or (wk, t) in ad):   # no K row but the team played: 0 K points (kdst_log's grade rule)
                    kd.append(dict(season=season, week=wk, game_id=r.game_id, team=t, home=home, pos="K", base=o[0], y=ak.get((wk, t), 0.0), player_id=t + "K", rec_pts=0.0))
                if o[1] is not None and (wk, t) in ad:
                    kd.append(dict(season=season, week=wk, game_id=r.game_id, team=t, home=home, pos="DST", base=o[1], y=ad[(wk, t)], player_id=t + "D", rec_pts=0.0))
pan.append(pd.DataFrame(kd)); X = pd.concat(pan, ignore_index=True)
shutil.rmtree(tmp, ignore_errors=True)

# RB receiving share of his points, from earlier seasons only (walk-forward), else the RB average of earlier seasons
X = X.sort_values(["player_id", "season", "week"])
rs = X[X.pos == "RB"].groupby(["player_id", "season"]).agg(rp=("rec_pts", "sum"), yy=("y", "sum")).reset_index()
rs["cum_rp"] = rs.groupby("player_id").rp.cumsum() - rs.rp; rs["cum_y"] = rs.groupby("player_id").yy.cumsum() - rs.yy
rs["rec_share"] = np.where(rs.cum_y > 20, (rs.cum_rp / rs.cum_y.where(rs.cum_y > 0)).clip(0, 1), np.nan)
X = X.merge(rs[["player_id", "season", "rec_share"]], on=["player_id", "season"], how="left")
X["rec_share"] = X.rec_share.fillna(0.30)   # no earlier RB seasons: 0.30 (PLAN: printed with its count)
n_rs_default = int(((X.pos == "RB") & (X.rec_share == 0.30)).sum())

# ---------------------------------------------------------------- scoring
def spear(a, b):
    if len(a) < 3: return np.nan
    return pd.Series(a).rank().corr(pd.Series(b).rank())
def metrics(df, col):
    e = df.y - df[col]
    sp = np.nanmean([spear(g[col].values, g.y.values) for _, g in df.groupby(["season", "week"]) if len(g) >= 3])
    return dict(mae=e.abs().mean(), rmse=float(np.sqrt((e ** 2).mean())), bias=float((df[col] - df.y).mean()), rank=sp)
def boot(df, col, alpha):
    d = (df.y - df[col]).abs() - (df.y - df.base).abs(); wk = df.season * 100 + df.week
    by = d.groupby(wk).agg(["sum", "count"]); s, c = by["sum"].values, by["count"].values; n = len(s)
    idx = rng.integers(0, n, size=(NB, n)); m = s[idx].sum(1) / c[idx].sum(1)
    return float(np.quantile(m, alpha / 2)), float(np.quantile(m, 1 - alpha / 2)), float(m.mean())

lines = []; res = []
say = lambda t="": (print(t), lines.append(t))
say(f"# Stage 1 weather lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md)")
say(f"population: QB/RB/WR/TE = the live recipe's walk-forward panel (fut 0, played, implied total), 2021-2026 regular season; "
    f"K / D/ST = every team-game from Week 3 with a kdst_log ours() projection and an actual; target PPR (K / D/ST standard scoring)")
say("D/ST: data/stats has D/ST rows for 2026 only (2021-2025 files carry none), so D/ST can't be fit walk-forward here: reported, not tested")
say(f"panel: {len(X)} rows; by position {X.pos.value_counts().to_dict()}; RB receiving share defaulted to 0.30 on {n_rs_default} RB rows (no earlier seasons)")
for src, W in SRC.items():
    J = X.merge(W, left_on="game_id", right_index=True, how="inner")
    if J.empty: say(f"\n## {src}: no games"); continue
    F = pd.DataFrame([flags(w, t, h) for w, t, h in zip(J.itertuples(), J.team, J.home)], index=J.index); J = pd.concat([J, F], axis=1)
    seasons = sorted(J.season.unique()); test_seasons = seasons[1:]
    say(f"\n## source: {src} · seasons with weather {seasons[0]}-{seasons[-1]} · scored {test_seasons[0] if test_seasons else '-'}-{seasons[-1]} "
        f"({len(test_seasons)} seasons) · {J.game_id.nunique()} games, {len(J)} rows")
    say("term counts (rows): " + ", ".join(f"{t} {int(J[t].sum())}" for t in sorted({t for f in FAM.values() for t in f[0]})))
    for pos in ["QB", "RB", "WR", "TE", "K", "DST"]:
        Q = J[(J.pos == pos) & J.season.isin(test_seasons)].copy()
        if Q.empty: continue
        fams = [f for f, (_, who) in FAM.items() if pos in who or (pos == "RB" and "RB_rec" in who)]
        k = len(fams); alpha = 0.10 / max(1, k)
        base_m = metrics(Q, "base"); wxrow = pd.Series(False, Q.index)
        for f in fams:
            terms, who = FAM[f]; rb_rec = pos == "RB" and "RB_rec" in who and pos not in who
            pred = pd.Series(np.nan, Q.index); moved = 0; bs = {}
            for S in test_seasons:
                tr = J[(J.pos == pos) & (J.season < S)]; te = Q[Q.season == S]
                Xtr = np.column_stack([tr.base * tr[t] * (tr.rec_share if rb_rec else 1) for t in terms]); ytr = (tr.y - tr.base).values
                ok = [j for j, t in enumerate(terms) if tr[t].sum() >= MIN_CELL]
                b = np.zeros(len(terms))
                if ok: b[ok] = np.linalg.lstsq(Xtr[:, ok], ytr, rcond=None)[0]
                bs[S] = dict(zip(terms, np.round(b, 3)))
                Xte = np.column_stack([te.base * te[t] * (te.rec_share if rb_rec else 1) for t in terms])
                pred[te.index] = (te.base + Xte @ b).clip(lower=0)
                moved += int((np.abs(Xte @ b) > 1e-9).sum())
            pc = "pred_" + f; Q[pc] = pred; act = Q[terms].sum(1) > 0   # pred_: a family can share a term's name (pop50, dome)
            if f != "dome": wxrow |= act   # weather-affected = any weather term (a dome is not weather)
            m = metrics(Q, pc); mw = metrics(Q[act], pc) if act.any() else None; bw = metrics(Q[act], "base") if act.any() else None
            lo, hi, bmean = boot(Q, pc, alpha)
            seas = Q.assign(d=(Q.y - Q[pc]).abs() - (Q.y - Q.base).abs()).groupby("season").d.mean()
            won = int((seas < 0).sum()); need = int(np.ceil(len(seas) * 2 / 3))
            ok = moved > 0 and hi < 0 and (mw is None or mw["mae"] <= bw["mae"]) and won >= need
            res.append(dict(src=src, pos=pos, fam=f, n=len(Q), n_wx=int(act.sum()), moved=moved, mae_base=base_m["mae"], mae=m["mae"], d=m["mae"] - base_m["mae"],
                            lo=lo, hi=hi, boot_mean=bmean, rmse=m["rmse"], bias=m["bias"], rank=m["rank"], rank_base=base_m["rank"],
                            mae_wx=mw["mae"] if mw else None, mae_wx_base=bw["mae"] if bw else None, won=won, of=len(seas), passed=bool(ok), b=bs))
        say(f"\n### {src} · {pos} · {len(Q)} rows ({int(wxrow.sum())} with any term) · baseline MAE {base_m['mae']:.3f} RMSE {base_m['rmse']:.3f} bias {base_m['bias']:+.3f} rank {base_m['rank']:.3f} · Bonferroni {k} families")
        say("family | rows moved | MAE (full-sample diff) | 90% adj. range (bootstrap mean) | RMSE | bias | rank | weather-games MAE vs base | seasons better | pass")
        for r in [x for x in res if x["src"] == src and x["pos"] == pos]:
            wtxt = f"{r['mae_wx']:.3f} vs {r['mae_wx_base']:.3f} ({r['n_wx']})" if r["mae_wx"] is not None else "-"
            say(f"{r['fam']} | {r['moved']} | {r['mae']:.3f} ({r['d']:+.4f}) | [{r['lo']:+.4f}, {r['hi']:+.4f}] ({r['boot_mean']:+.4f}) | {r['rmse']:.3f} | {r['bias']:+.3f} | {r['rank']:.3f} | {wtxt} | {r['won']}/{r['of']} | {'PASS' if r['passed'] else 'no' + (' (moved nothing)' if not r['moved'] else '')}")
            say(f"   b by test season: {r['b']}")
say("\nNo combination run: the PLAN combines only families that pass, after Gemini's audit.")
pd.DataFrame(res).to_json(os.path.join(OUT, "weather_lab_results.json"), orient="records", indent=1, default_handler=str)
open(os.path.join(OUT, "weather_lab_out.txt"), "w").write("\n".join(lines) + "\n")
print(f"\nwrote {OUT}/weather_lab_results.json and weather_lab_out.txt")
