#!/usr/bin/env python3
"""Stage 2 lab (shadow; PLAN.md): drive-outcome kicker curves and D/ST sub-models vs kdst_log.ours(), walk-forward.
Read-only on data/ and scripts/proj/; writes only OUT_DIR (and a temporary stats copy it deletes).
usage: python3 -I run_stage2_lab.py REPO PROJ_RAW GAMES_CSV OUT_DIR [FIT_FROM]   (FIT_FROM 2018; 2011 = the sensitivity run)
"""
import importlib.util, json, os, shutil, sys, tempfile, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, PoissonRegressor, Ridge
from scipy.stats import norm
warnings.filterwarnings("ignore")
REPO, RAW, GAMES, OUT = sys.argv[1:5]; FIT_FROM = int(sys.argv[5]) if len(sys.argv) > 5 else 2018
os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(23)
TEST = [2022, 2023, 2024, 2025, 2026]; NB = 3000; LAST = 17   # LAST: rolling window, the previous 17 team-games (one season's worth; amendment, see PLAN)
ZONES = ["Punt", "FG50", "FG40", "FG30", "FG20", "TD"]
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; tf = lambda t: TF.get(t, t)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

T = pd.read_csv(os.path.join(RAW, "team_games.csv.gz")); T = T[T.season >= min(FIT_FROM, 2011)].copy()
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
gk = G.set_index("game_id")
T["home"] = [tf(t) == tf(gk.home_team.get(g, "")) for g, t in zip(T.game_id, T.team)]
sp = np.array([gk.spread_line.get(g, np.nan) for g in T.game_id], dtype=float); tot = np.array([gk.total_line.get(g, np.nan) for g in T.game_id], dtype=float)
T["spread_for"] = np.where(T.home, sp, -sp)          # expected margin for this team (nflverse spread_line = home margin)
T["implied"] = (tot + T.spread_for) / 2; T["opp_implied"] = (tot - T.spread_for) / 2
T["takeaways"] = T["int"].fillna(0) + T["fr"].fillna(0)
T = T.sort_values(["team", "season", "week"]).reset_index(drop=True)
# opponent's row in the same game (its offense = this defense's opponent)
O = T[["game_id", "team"] + ZONES + ["drives", "sack", "takeaways", "pa"]].rename(columns={"team": "opp", **{z: "o_" + z for z in ZONES}, "drives": "o_drives",
                                                                                            "sack": "o_sack", "takeaways": "o_take", "pa": "o_pa"})
T = T.merge(O, on=["game_id", "opp"], how="left")
# sacks allowed by an offense = the opponent defense's sacks; giveaways = the opponent's takeaways; points scored = opponent's PA
T["sacks_allowed"] = T.o_sack; T["giveaways"] = T.o_take; T["pts_scored"] = T.o_pa
def roll(col, by="team"):
    """Mean of the previous LAST team-games (this game left out), across season lines."""
    return T.groupby(by)[col].transform(lambda s: s.shift(1).rolling(LAST, min_periods=1).sum()), T.groupby(by)[col].transform(lambda s: s.shift(1).rolling(LAST, min_periods=1).count())
for z in ZONES:
    T[f"r_{z}"], _ = roll(z); T[f"ra_{z}"], _ = roll("o_" + z)
T["r_drives"], T["n_games"] = roll("drives"); T["ra_drives"], _ = roll("o_drives")
T["r_go4"], _ = roll("go4")
for c in ["sack", "takeaways", "pa", "sacks_allowed", "giveaways", "pts_scored"]: T[f"r_{c}"], _ = roll(c)
T["n_games"] = T.n_games.fillna(0)
# the opponent's own rolling offense numbers (for this defense's matchup): merge its row's r_ columns
OR = T[["game_id", "team", "r_sacks_allowed", "r_giveaways", "r_pts_scored", "r_drives", "n_games"]].rename(columns={"team": "opp", "r_sacks_allowed": "opp_r_sa",
       "r_giveaways": "opp_r_give", "r_pts_scored": "opp_r_pts", "r_drives": "opp_r_drives", "n_games": "opp_n"})
T = T.merge(OR, on=["game_id", "opp"], how="left")

# ---------------------------------------------------------------- baselines: kdst_log.ours() (K and D/ST), walk-forward weeks 3+
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py")); KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
DEF_COLS = ["w", "tm", "opp", "pa", "ya", "sack", "int", "fr", "ff", "dtd", "sfty", "blk", "d2pt", "sttd", "stfr", "stff"]
for y in sorted(set(TEST)):
    src = json.load(open(os.path.join(REPO, f"data/stats/{y}.json")))
    if not (isinstance(src.get("def"), dict) and src["def"].get("rows")):   # 2021-2025: the extracted rows (build_def's own counting)
        t = T[T.season == y]; src["def"] = {"cols": DEF_COLS, "rows": [[int(r.week), r.team, r.opp] + [int(getattr(r, c)) for c in DEF_COLS[3:]] for r in t.itertuples() if pd.notna(r.pa)]}
    json.dump(src, open(os.path.join(tmp, "stats", f"{y}.json"), "w"))
KL.DATA = tmp
base = []
for y in TEST:
    g = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    rows = [[int(r.week), tf(r.home_team), tf(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line), None if pd.isna(r.total_line) else float(r.total_line),
             r.roof if isinstance(r.roof, str) else None, None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in g.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": rows}, open(os.path.join(tmp, "lines.json"), "w"))
    K, D = KL.load_stats(y)
    ak = {}
    for r in K: ak[(r["w"], KL.tk(r["tm"]))] = ak.get((r["w"], KL.tk(r["tm"])), 0.0) + KL.k_points(r)
    ad = {(r["w"], KL.tk(r["tm"])): KL.def_points(r) for r in D}
    for wk in sorted({r[0] for r in rows if r[6] is not None}):
        if wk < 3: continue
        Ow = KL.ours(y, wk)
        for t, o in Ow.items():
            if (wk, t) not in ad: continue
            base.append(dict(season=y, week=wk, team=t, k_base=o[0], dst_base=o[1], k_y=ak.get((wk, t), 0.0), dst_y=ad[(wk, t)]))
B = pd.DataFrame(base)
# parity: 2026 D/ST from the real file equals the copy (the copy is the real file for 2026) -> checked by construction; 2021-25 rows: build_def
shutil.rmtree(tmp, ignore_errors=True)
T = T.merge(B, on=["season", "week", "team"], how="left")

say(f"# Stage 2 lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md) · fit from {FIT_FROM} · scored {TEST[0]}-{TEST[-1]} walk-forward")
say(f"population: team-games from extract_drives.py (nflverse play-by-play, regular season); baseline = kdst_log.ours() weeks 3+; K target kdst_log k_points on data/stats K rows, "
    f"D/ST target def_points on build_def rows; standard scoring. Rolling inputs: previous {LAST} team-games, shrunk. Team-games scored: K {int(T.k_base.notna().sum())}, D/ST {int(T.dst_base.notna().sum())}")

# ---------------------------------------------------------------- kicker curve
def zone_X(df, N, fav=False):
    lg = {z: 1 / 6 for z in ZONES}
    X = []
    for z in ZONES:
        n = df.r_drives.fillna(0); na = df.ra_drives.fillna(0)
        X.append((df[f"r_{z}"].fillna(0) + N * df[f"lg_{z}"]) / (n + N)); X.append((df[f"ra_{z}"].fillna(0) + N * df[f"lg_{z}"]) / (na + N))
    X += [df.r_go4.fillna(df.r_go4.mean()) / np.maximum(df.n_games, 1), df.implied.fillna(df.implied.mean()), df.spread_for.fillna(0)]
    X = np.column_stack(X)
    if fav: fv = (df.spread_for.fillna(0) > 0).astype(float).values[:, None]; X = np.hstack([X, X * fv, fv])
    return X
def lg_shares(df, tr):
    for z in ZONES: df[f"lg_{z}"] = tr[z].sum() / tr.drives.sum()
def fit_zone(tr, N, fav):
    Xs, ys, ws = [], [], []
    Xtr = zone_X(tr, N, fav)
    for i, z in enumerate(ZONES):
        m = tr[z].values > 0; Xs.append(Xtr[m]); ys.append(np.full(m.sum(), i)); ws.append(tr[z].values[m])
    clf = LogisticRegression(max_iter=2000, C=1.0)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    clf.fit((np.vstack(Xs) - mu) / sd, np.concatenate(ys), sample_weight=np.concatenate(ws)); return clf, mu, sd
def k_expect(df, clf, mu, sd, N, fav, tr, recent=None):
    P = clf.predict_proba((zone_X(df, N, fav) - mu) / sd)
    pz = {z: P[:, i] for i, z in enumerate(ZONES)}
    if recent is not None:
        # (Dec 17 diagnostic) kicking trends up (long attempts, make rates): rescale each zone so the model's mean share on
        # last season's games equals last season's actual share, and take make / PAT rates from last season only
        Pr = clf.predict_proba((zone_X(recent, N, fav) - mu) / sd)
        for i, z in enumerate(ZONES): pz[z] = pz[z] * (recent[z].sum() / recent.drives.sum()) / max(1e-9, Pr[:, i].mean())
        tot = sum(pz.values()); pz = {z: v / tot for z, v in pz.items()}
        tr = recent
    ndr = 0.5 * ((df.r_drives / np.maximum(df.n_games, 1)).fillna(tr.drives.mean()) + (df.opp_r_drives / np.maximum(df.opp_n, 1)).fillna(tr.drives.mean()))
    m0 = tr.fgm_0.sum() / max(1, tr.fga_0.sum()); m40 = tr.fgm_40.sum() / max(1, tr.fga_40.sum()); m50 = tr.fgm_50.sum() / max(1, tr.fga_50.sum())
    xr = tr.xpm.sum() / max(1, tr.xpa.sum()); xpa_per_td = tr.xpa.sum() / max(1, tr.TD.sum())
    e = ndr * ((pz["FG20"] + pz["FG30"]) * (3 * m0 - (1 - m0)) + pz["FG40"] * (4 * m40 - (1 - m40)) + pz["FG50"] * (5 * m50 - (1 - m50))
               + pz["TD"] * xpa_per_td * (xr - (1 - xr)))
    DIAG.append(pd.DataFrame({"idx": df.index, "p_drives": np.asarray(ndr), "p_fga0": np.asarray(ndr * (pz["FG20"] + pz["FG30"])), "p_fga40": np.asarray(ndr * pz["FG40"]),
                              "p_fga50": np.asarray(ndr * pz["FG50"]), "p_td": np.asarray(ndr * pz["TD"]), "p_xpa": np.asarray(ndr * pz["TD"] * xpa_per_td),
                              "m0": m0, "m40": m40, "m50": m50, "xr": xr, "e": np.asarray(e)}))
    return np.asarray(e)
DIAG = []
# N_PRIOR: chosen once on 2018-2021 by drive log loss (fit 2018-2020, score 2021), from {10, 20, 40}, then frozen (PLAN)
sel = {}
tr0 = T[T.season.between(FIT_FROM, 2020) & T.drives.notna()].copy(); te0 = T[(T.season == 2021) & T.drives.notna()].copy()
for N in (10, 20, 40):
    lg_shares(tr0, tr0); lg_shares(te0, tr0); clf, mu, sd = fit_zone(tr0, N, False)
    P = clf.predict_proba((zone_X(te0, N) - mu) / sd); ll = -sum((te0[z].values * np.log(np.clip(P[:, i], 1e-9, 1))).sum() for i, z in enumerate(ZONES)) / te0.drives.sum()
    sel[N] = ll
N_PRIOR = min(sel, key=sel.get)
say(f"N_PRIOR selection (fit {FIT_FROM}-2020, drive log loss on 2021): " + ", ".join(f"{k}: {v:.4f}" for k, v in sel.items()) + f" -> {N_PRIOR}")
for fam, fav, rec in (("kcurve", False, False), ("kcurve_favdog", True, False), ("kcurve_recent", False, True)):
    T[fam] = np.nan
    for S in TEST:
        tr = T[T.season.between(FIT_FROM, S - 1) & T.drives.notna()].copy(); te_idx = T.index[(T.season == S) & T.k_base.notna()]
        lg_shares(tr, tr); te = T.loc[te_idx].copy(); lg_shares(te, tr)
        clf, mu, sd = fit_zone(tr, N_PRIOR, fav)
        rc = None
        if rec: rc = tr[tr.season == S - 1].copy()
        T.loc[te_idx, fam] = k_expect(te, clf, mu, sd, N_PRIOR, fav, tr, recent=rc)

# ---------------------------------------------------------------- D/ST components
RARE = {"dtd": 6, "sttd": 6, "sfty": 2, "blk": 2, "ff": 1, "stfr": 1, "stff": 1, "d2pt": 2}   # DEF_STD_SC weights (kdst_log)
PA_STEPS = [(0, 0, 10), (1, 6, 7), (7, 13, 4), (14, 20, 1), (21, 27, 0), (28, 34, -1), (35, 99, -4)]   # DEF_STD_SC points-allowed buckets
def dX(df, cols):
    return np.column_stack([df[c].fillna(df[c].mean() if df[c].notna().any() else 0) for c in cols])
T["dst_comp"] = np.nan; T["dst_layer"] = np.nan
for S in TEST:
    tr = T[T.season.between(FIT_FROM, S - 1) & T.dst_y.notna() | (T.season.between(FIT_FROM, S - 1) & T.pa.notna())].copy(); te_idx = T.index[(T.season == S) & T.dst_base.notna()]; te = T.loc[te_idx]
    for c in ["r_sack", "r_takeaways", "r_pa", "opp_r_sa", "opp_r_give", "opp_r_pts"]:
        n = np.maximum(tr.n_games if not c.startswith("opp") else tr.opp_n, 1); tr[c + "_g"] = tr[c] / n
        n2 = np.maximum(te.n_games if not c.startswith("opp") else te.opp_n, 1); te[c + "_g"] = te[c] / n2
    fs = ["r_sack_g", "opp_r_sa_g", "spread_for", "opp_implied"]; ft = ["r_takeaways_g", "opp_r_give_g", "spread_for", "opp_implied"]; fp = ["opp_implied", "r_pa_g", "opp_r_pts_g"]
    trs = tr[tr.sack.notna()]
    ms = PoissonRegressor(alpha=1e-3, max_iter=500).fit(dX(trs, fs), trs.sack); mt = PoissonRegressor(alpha=1e-3, max_iter=500).fit(dX(trs, ft), trs.takeaways)
    mp = Ridge(alpha=1.0).fit(dX(trs, fp), trs.pa); sdp = float(np.std(trs.pa - mp.predict(dX(trs, fp))))
    rare = sum(w * trs[c].mean() for c, w in RARE.items())
    mu_pa = mp.predict(dX(te, fp))
    epa = sum(pts * (norm.cdf((hi + 0.5 - mu_pa) / sdp) - norm.cdf((lo - 0.5 - mu_pa) / sdp)) for lo, hi, pts in PA_STEPS)
    T.loc[te_idx, "dst_comp"] = ms.predict(dX(te, fs)) * 1 + mt.predict(dX(te, ft)) * 2 + epa + rare
    # (Dec 17, Gemini's calibration pass) (a) a ridge layer from the predicted parts to total D/ST points, fit on the training
    # seasons' own parts and their build_def points (dst_pts); (b) below: a 50/50 blend with the current model
    def parts(df):
        mu_ = mp.predict(dX(df, fp))
        ep = sum(pts * (norm.cdf((hi + 0.5 - mu_) / sdp) - norm.cdf((lo - 0.5 - mu_) / sdp)) for lo, hi, pts in PA_STEPS)
        return np.column_stack([ms.predict(dX(df, fs)), mt.predict(dX(df, ft)), ep, mu_])
    trl = trs[trs.dst_pts.notna()]
    lay = Ridge(alpha=1.0).fit(parts(trl), trl.dst_pts)
    T.loc[te_idx, "dst_layer"] = lay.predict(parts(te))

# ---------------------------------------------------------------- scoring
def spear(df, col, y):
    return np.nanmean([g[col].rank().corr(g[y].rank()) for _, g in df.groupby(["season", "week"]) if len(g) >= 5])
def report(pos, ycol, bcol, fams):
    Q = T[T[bcol].notna() & T.season.isin(TEST)].copy()
    for f in fams: Q = Q[Q[f].notna()]
    k = len(fams); alpha = 0.10 / k
    wk = Q.season * 100 + Q.week
    say(f"\n## {pos} · {len(Q)} team-games, {Q.season.nunique()} seasons, {wk.nunique()} weeks · Bonferroni {k}")
    say("model | MAE (full-sample diff vs base) | 90% adj. range (bootstrap mean) | RMSE | bias | rank | top-10 picks: actual pts/team-game | seasons better | pass")
    def top10(col): return Q.sort_values(col, ascending=False).groupby(["season", "week"]).head(10)[ycol].mean()
    eb = (Q[ycol] - Q[bcol]).abs()
    say(f"baseline (ours) | {eb.mean():.3f} | - | {np.sqrt(((Q[ycol]-Q[bcol])**2).mean()):.3f} | {(Q[bcol]-Q[ycol]).mean():+.3f} | {spear(Q, bcol, ycol):.3f} | {top10(bcol):.2f} | - | -")
    for f in fams:
        e = (Q[ycol] - Q[f]).abs(); d = e - eb
        by = d.groupby(wk).agg(["sum", "count"]); s_, c_ = by["sum"].values, by["count"].values; idx = rng.integers(0, len(s_), size=(NB, len(s_))); m = s_[idx].sum(1) / c_[idx].sum(1)
        lo, hi = np.quantile(m, alpha / 2), np.quantile(m, 1 - alpha / 2); seas = d.groupby(Q.season).mean(); won = int((seas < 0).sum())
        rk = spear(Q, f, ycol); ok = hi < 0 and won >= 4 and rk >= spear(Q, bcol, ycol) - 1e-9 and (Q[f] - Q[bcol]).abs().max() > 1e-9
        say(f"{f} | {e.mean():.3f} ({d.mean():+.4f}) | [{lo:+.4f}, {hi:+.4f}] ({m.mean():+.4f}) | {np.sqrt(((Q[ycol]-Q[f])**2).mean()):.3f} | {(Q[f]-Q[ycol]).mean():+.3f} | {rk:.3f} | {top10(f):.2f} | {won}/{len(seas)} | {'PASS' if ok else 'no'}")
        say(f"   by season (MAE diff): " + ", ".join(f"{int(a)} {b:+.3f}" for a, b in seas.items()))
    if pos == "K":
        for lo_, hi_, lab in ((3, 4, "W3-4"), (5, 8, "W5-8"), (9, 12, "W9-12"), (13, 18, "W13-18")):
            q = Q[Q.week.between(lo_, hi_)]
            say(f"   {lab}: n {len(q)} · MAE base {(q[ycol]-q[bcol]).abs().mean():.3f} · " + " · ".join(f"{f} {(q[ycol]-q[f]).abs().mean():.3f}" for f in fams))
# (Dec 17, Gemini's diagnostic) where the kicker curve's points go: league means, predicted vs actual, test rows of the
# plain curve (the first len(TEST) DIAG frames are kcurve; the rest are the favorite / underdog fit)
Dg = pd.concat(DIAG[:len(TEST)]).set_index("idx").join(T[["k_y", "k_pts", "drives", "fga_0", "fga_40", "fga_50", "fgm_0", "fgm_40", "fgm_50", "xpa", "xpm", "TD", "k_base"]])
Dg = Dg[Dg.k_base.notna()]
say(f"\n## kicker curve diagnostic · {len(Dg)} test team-games (2022-2026, weeks 3+), league means per team-game, predicted vs actual")
for lab, pcol, acol in (("drives", "p_drives", "drives"), ("FG attempts 0-39", "p_fga0", "fga_0"), ("FG attempts 40-49", "p_fga40", "fga_40"),
                        ("FG attempts 50+", "p_fga50", "fga_50"), ("TD drives", "p_td", "TD"), ("PAT attempts", "p_xpa", "xpa")):
    say(f"{lab}: predicted {Dg[pcol].mean():.3f} · actual {Dg[acol].mean():.3f} · diff {Dg[pcol].mean() - Dg[acol].mean():+.3f}")
for b_, m_ in (("0", "m0"), ("40", "m40"), ("50", "m50")):
    say(f"make rate {b_}: used {Dg[m_].mean():.3f} · actual on these games {Dg['fgm_' + b_].sum() / max(1, Dg['fga_' + b_].sum()):.3f}")
say(f"PAT rate: used {Dg.xr.mean():.3f} · actual {Dg.xpm.sum() / max(1, Dg.xpa.sum()):.3f}")
say(f"K points: curve {Dg.e.mean():.3f} · play-by-play actual {Dg.k_pts.mean():.3f} · scored target (stats K rows) {Dg.k_y.mean():.3f} · baseline {Dg.k_base.mean():.3f}")
report("K", "k_y", "k_base", ["kcurve", "kcurve_favdog", "kcurve_recent"])
T["dst_blend"] = 0.5 * T.dst_comp + 0.5 * T.dst_base
report("DST", "dst_y", "dst_base", ["dst_comp", "dst_layer", "dst_blend"])
open(os.path.join(OUT, f"stage2_out_fit{FIT_FROM}.txt"), "w").write("\n".join(lines) + "\n")
print(f"\nwrote {OUT}/stage2_out_fit{FIT_FROM}.txt")
