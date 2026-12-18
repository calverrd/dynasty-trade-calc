#!/usr/bin/env python3
"""Stage 2.5 ablations (shadow; PLAN.md): one change at a time against the live recipe, walk-forward 2022-2026.
Run from a frame folder (build_proj.py's lab hook: train.pkl / F.pkl / games.pkl / out.pkl). pl_base.py is executed
from its own source for the frame, the fit and the base run, so every variant uses the live recipe's code.
usage: python3 ablations.py PL_BASE REPO PBP_DIR OUT_DIR [variant,variant,...]
"""
import os, re, ast, sys, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
PLB, REPO, PBPD, OUT = sys.argv[1:5]; ONLY = sys.argv[5].split(",") if len(sys.argv) > 5 else None
os.makedirs(OUT, exist_ok=True)
src = open(PLB).read().split("\nrun('base'); score('base')")[0]   # pl_base.py without its last two lines
NS = {"__name__": "pl_base"}; exec(compile(src, PLB, "exec"), NS)
D, F0, fit, POS, ISP, SEASONS = NS["D"], list(NS["F"]), NS["fit"], NS["POS"], NS["ISP"], NS["SEASONS"]
rng = np.random.default_rng(29); NB = 3000; WIN = 4
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
BP = open(os.path.join(REPO, "scripts/proj/build_proj.py")).read()
POS_PRIOR = ast.literal_eval(re.search(r"^POS_PRIOR = (\{[^}]*\})", BP, re.M).group(1))   # read from the live script

# ---------------------------------------------------------------- helpers (all lags use weeks before the game)
D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
gps = D.groupby(["player_id", "season"], sort=False); key = [D.player_id, D.season]
def lag(col, how, by_season=True):
    if how == "ew": return D.groupby("player_id")[col].transform(lambda x: x.shift(1).ewm(halflife=4, min_periods=1).mean())
    sh = gps[col].shift(1)
    if how == "std": return sh.groupby(key).transform(lambda x: x.expanding(min_periods=1).mean())
    return sh.groupby(key).transform(lambda x: x.rolling(int(how), min_periods=1).mean())

# A1: recency half-life (the live _ew inputs, half-life 4: build_proj.py L255)
EWC = ["ppr", "xfp", "snap", "target_share", "carry_share", "ay_share"]
def ew(c, h): return D.groupby("player_id")[c].transform(lambda x: x.shift(1).ewm(halflife=h, min_periods=1).mean())
chk = max(float(np.nanmax(np.abs(ew(c, 4) - D[c + "_ew"]))) for c in EWC)
say(f"check: half-life 4 rebuilt on the scored frame vs the live _ew inputs, max abs difference {chk:.4f} "
    "(the live inputs include rows the frame drops, e.g. future weeks; nonzero means the variants also need this control)")
# A2: baseline_ppr's shrink (n / (n + 4), NUMBERS P2)
anchor = D.prior_yr_ppr.fillna(D.position.map(POS_PRIOR)); n = D.games_played_std
def base_k(k): return (n / (n + k)) * D.ppr_std.fillna(anchor) + (1 - n / (n + k)) * anchor
say(f"check: k = 4 rebuilt vs live baseline_ppr, max abs difference {float(np.nanmax(np.abs(base_k(4) - D.baseline_ppr))):.6f}")

# A3: short vs long role
for c, s in (("target_share", "ts"), ("carry_share", "cs"), ("snap", "sn")):
    D[f"{s}_l2"] = lag(c, 2); D[f"{s}_delta"] = D[f"{s}_l2"] - D[f"{c}_std"]
# B: opponent-adjusted history. factor = 1 + the opponent's pregame points-allowed edge / that season's average
# team-game points to the position (sched_edge, build_proj.py L266-283)
lgpos = D.groupby(["season", "week", "opp", "position"]).ppr.sum().groupby(level=[0, 3]).mean().rename("lgpos").reset_index()
D = D.merge(lgpos, on=["season", "position"], how="left"); gps = D.groupby(["player_id", "season"], sort=False); key = [D.player_id, D.season]
fac = (1 + D.sched_edge / D.lgpos).clip(0.5, 1.5)   # the clip: this plan, keeps a tiny sample from blowing up (no source)
D["adj_ppr"] = D.ppr / fac
for h in ("4", "std", "ew"): D[f"adj_ppr_{h}"] = lag("adj_ppr", h)
# C: components (sum exactly to ppr)
D["c_rec"] = D.receptions.fillna(0) + 0.1 * D.receiving_yards.fillna(0) + 6 * D.receiving_tds.fillna(0)
D["c_rush"] = 0.1 * D.rushing_yards.fillna(0) + 6 * D.rushing_tds.fillna(0)
D["c_rest"] = D.ppr - D.c_rec - D.c_rush
for c in ("c_rec", "c_rush", "c_rest"):
    for h in ("4", "std"): D[f"{c}_{h}"] = lag(c, h)
# G: high-value usage from play-by-play (missing season -> missing, never 0)
def hv_inputs(PG, seasons_present):
    m = D[["season", "week", "team", "player_id"]].merge(PG, on=["season", "week", "team", "player_id"], how="left")
    TT = PG.groupby(["season", "week", "team"])[["rz_tgt_team", "i10_car_team"]].max().reset_index()
    m = m.drop(columns=["rz_tgt_team", "i10_car_team"]).merge(TT, on=["season", "week", "team"], how="left")
    have = m.season.isin(seasons_present).values
    for c in ("rz_tgt", "i10_car", "rz_tgt_team", "i10_car_team"): m[c] = np.where(have, m[c].fillna(0), np.nan)
    return np.where(m.rz_tgt_team > 0, m.rz_tgt / m.rz_tgt_team, np.where(have, 0.0, np.nan)), np.where(m.i10_car_team > 0, m.i10_car / m.i10_car_team, np.where(have, 0.0, np.nan))
PG = pd.read_csv(os.path.join(PBPD, "pbp_player_games.csv.gz"))
yrs = set(PG.season)
inj = PG[PG.season != 2023]; a, b = hv_inputs(inj, yrs - {2023})   # failure injection: drop a season
assert np.isnan(a[(D.season == 2023).values]).all() and not np.isnan(a[(D.season == 2022).values]).all(), "a missing play-by-play season became a value"
D["rz_share"], D["i10_share"] = hv_inputs(PG, yrs)
for c in ("rz_share", "i10_share"):
    for h in ("4", "std"): D[f"{c}_{h}"] = lag(c, h)
# D: run / pass funnel (season to date, shrunk n / (n + 4) like sched_edge, NUMBERS P3)
TG = pd.read_csv(os.path.join(PBPD, "pbp_team_games.csv.gz")).sort_values(["team", "season", "week"])
tg = TG.groupby(["team", "season"])
for c in ("proe", "def_epa_db", "def_epa_rush"):
    s = tg[c].shift(1); cnt = s.groupby([TG.team, TG.season]).transform(lambda x: x.notna().cumsum())
    TG[c + "_pre"] = s.groupby([TG.team, TG.season]).transform(lambda x: x.expanding(min_periods=1).mean()) * cnt / (cnt + 4)
TG["funnel_pre"] = TG.def_epa_db_pre - TG.def_epa_rush_pre
D = D.merge(TG[["season", "week", "team", "proe_pre"]], on=["season", "week", "team"], how="left")
D = D.merge(TG[["season", "week", "team", "funnel_pre"]].rename(columns={"team": "opp", "funnel_pre": "opp_funnel_pre"}), on=["season", "week", "opp"], how="left")
D["proe_x_funnel"] = D.proe_pre * D.opp_funnel_pre
# E: vacated usage by share and by depth tier
D["vts_x_share"] = D.vacated_target_share * D.target_share_std.fillna(0); D["vcs_x_share"] = D.vacated_carry_share * D.carry_share_std.fillna(0)
rk_t = D.groupby(["season", "week", "team"]).target_share_l4.rank(ascending=False, method="first"); rk_c = D.groupby(["season", "week", "team"]).carry_share_l4.rank(ascending=False, method="first")
D["tier_t"] = (rk_t <= 2).astype(float); D["tier_c"] = (rk_c <= 1).astype(float)   # top-2 target share / top carry share last 4 (this plan, no source)
D["vts_x_tier"] = D.vacated_target_share * D.tier_t; D["vcs_x_tier"] = D.vacated_carry_share * D.tier_c
# (Dec 18, Gemini) the tier cut's alternatives, scored on the shown number too (run_blend_check.py): top-N target share / top-M carry share
TIER_ALT = {(1, 1): "t1c1", (3, 1): "t3c1", (2, 2): "t2c2", (3, 2): "t3c2"}
for (a, b), nm in TIER_ALT.items():
    D[f"tt_{nm}"] = (rk_t <= a).astype(float); D[f"tc_{nm}"] = (rk_c <= b).astype(float)
    D[f"vts_{nm}"] = D.vacated_target_share * D[f"tt_{nm}"]; D[f"vcs_{nm}"] = D.vacated_carry_share * D[f"tc_{nm}"]
# lookahead self-test: within-season lags are empty in a player's first game of the season
fg = (D.groupby(["player_id", "season"]).cumcount() == 0).values
for c in ("ts_l2", "adj_ppr_4", "c_rec_std", "rz_share_4", "proe_pre"):
    assert D.loc[fg, c].isna().all() if c != "proe_pre" else True, f"{c} sees its own game"
assert TG.groupby(["team", "season"]).head(1).proe_pre.isna().all(), "a team's first game sees itself"
assert len(D) == len(NS["D"]), "a merge changed the row count"
say("checks passed: lookahead (first game of a season has no within-season lag), failure injection (a dropped play-by-play season stays missing)")
for c in ("rz_share_4", "i10_share_4", "proe_pre", "opp_funnel_pre", "adj_ppr_4", "ts_delta"):
    say(f"coverage {c}: " + ", ".join(f"{s} {v:.0%}" for s, v in D.groupby("season")[c].apply(lambda x: x.notna().mean()).items() if s >= SEASONS[0] - 1))

# ---------------------------------------------------------------- variants
L34 = ["ppr_l4", "ppr_l3", "xfp_l4", "xfp_l3", "snap_l3", "snap_l4", "target_share_l4", "carry_share_l4", "ay_share_l4"]
V = {   # name: (feature list, column overrides, component split?)
    "base": (F0, {}, False),
    "A1_hl6": (F0, {c + "_ew": ew(c, 6) for c in EWC}, False),
    "A1_hl8": (F0, {c + "_ew": ew(c, 8) for c in EWC}, False),
    "A1_ew_only": ([f for f in F0 if f not in L34], {}, False),
    "A2_k2": (F0, {"baseline_ppr": base_k(2)}, False),
    "A2_k6": (F0, {"baseline_ppr": base_k(6)}, False),
    "A3_role_delta": (F0 + ["ts_l2", "cs_l2", "sn_l2", "ts_delta", "cs_delta", "sn_delta"], {}, False),
    "B_opp_adj": (F0 + ["adj_ppr_4", "adj_ppr_std", "adj_ppr_ew"], {}, False),
    "C_comp_inputs": (F0 + [f"{c}_{h}" for c in ("c_rec", "c_rush", "c_rest") for h in ("4", "std")], {}, False),
    "C_comp_split": (F0 + [f"{c}_{h}" for c in ("c_rec", "c_rush", "c_rest") for h in ("4", "std")], {}, True),
    "G_redzone": (F0 + ["rz_share_4", "rz_share_std", "i10_share_4", "i10_share_std"], {}, False),
    "D_funnel": (F0 + ["proe_pre", "opp_funnel_pre", "proe_x_funnel"], {}, False),
    "E1_vacated_x_share": (F0 + ["vts_x_share", "vcs_x_share"], {}, False),
    "E2_vacated_x_tier": (F0 + ["vts_x_tier", "vcs_x_tier", "tier_t", "tier_c"], {}, False),
}
for nm in TIER_ALT.values(): V[f"E2_{nm}"] = (F0 + [f"vts_{nm}", f"vcs_{nm}", f"tt_{nm}", f"tc_{nm}"], {}, False)
if chk > 1e-6: V["A1_hl4_control"] = (F0, {c + "_ew": ew(c, 4) for c in EWC}, False)
SPLIT = {"QB": ("c_rest", "c_rushrec"), "RB": ("c_rush", "c_recrest"), "WR": ("c_rec", "c_rushrest"), "TE": ("c_rec", "c_rushrest")}
D["c_rushrec"] = D.c_rush + D.c_rec; D["c_recrest"] = D.c_rec + D.c_rest; D["c_rushrest"] = D.c_rush + D.c_rest

def run(feats, over, split):
    X = D.copy()
    for c, v in over.items(): X[c] = v.values if hasattr(v, "values") else v
    pred = pd.Series(np.nan, X.index)
    for S in SEASONS:
        tr_all = X[X.season < S]
        for p in POS:
            te = X[(X.season == S) & (X.position == p)]
            if p == "TE": tr, fe = tr_all, feats + ISP
            else: tr, fe = tr_all[tr_all.position == p], feats
            if not split:
                a, b = fit(tr, te, fe); pred[te.index] = 0.5 * a + 0.5 * b
            else:
                tot = 0
                for yc in SPLIT[p]:
                    a, b = fit(tr, te, fe, y=yc); tot = tot + 0.5 * a + 0.5 * b
                pred[te.index] = tot
    return pred.clip(lower=0)

T = D[D.season.isin(SEASONS)]; ti = T.index; y = T.ppr.values; wk = (T.season * 100 + T.week).values
def spear(p, m):
    df = pd.DataFrame(dict(w=wk[m], p=p[m], y=y[m])); return df.groupby("w").apply(lambda g: g.p.rank().corr(g.y.rank())).mean()
P = {}
todo = [v for v in V if ONLY is None or v in ONLY or v == "base"]
for name in todo:
    t0 = time.time(); P[name] = run(*V[name])[ti].values; say(f"ran {name} ({time.time() - t0:.0f}s)")
    pd.concat([T[["player_id", "season", "week", "position", "ppr"]].reset_index(drop=True), pd.DataFrame(P)], axis=1).to_pickle(os.path.join(OUT, "ablation_preds.pkl"))   # keys for run_blend_check.py
K = len([v for v in P if v != "base"]); alpha = 0.10 / max(K, 1)
say(f"\n# Stage 2.5 ablations (shadow; PLAN.md). Scored {SEASONS[0]}-{SEASONS[-1]} walk-forward, train from {int(D.season.min())}; "
    f"{len(T)} player-weeks, {len(set(wk))} season-weeks; target PPR. Bonferroni k = {K} (range at {100*(1-alpha):.2f}%).")
say("Δ = full-sample MAE difference vs base; [lo, hi] = bootstrap range (3,000 season-week resamples); rank = within-week Spearman difference; moved = rows changed > 0.1.")
slices = {"W1-4": (1, 4), "W5-8": (5, 8), "W9-12": (9, 12), "W13-18": (13, 18)}
eb = np.abs(y - P["base"]); rows = []
for name in P:
    e = np.abs(y - P[name])
    for p in POS + ["ALL"]:
        m = np.ones(len(T), bool) if p == "ALL" else (T.position == p).values
        r = dict(var=name, pos=p, mae=e[m].mean(), rmse=np.sqrt(((y - P[name]) ** 2)[m].mean()), bias=(P[name] - y)[m].mean(), rank=spear(P[name], m))
        if name != "base":
            d = (e - eb)[m]; W_ = pd.DataFrame(dict(w=wk[m], d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
            ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1)
            won = int((pd.Series(d).groupby(T.season.values[m]).mean() < 0).sum()); rk = r["rank"] - spear(P["base"], m)
            r.update(d=d.mean(), bmean=bs.mean(), lo=np.percentile(bs, 50 * alpha), hi=np.percentile(bs, 100 - 50 * alpha), won=won, drank=rk,
                     moved=int((np.abs(P[name] - P["base"])[m] > 0.1).sum()),
                     sl=" ".join(f"{k} {((e - eb)[m & (T.week.values >= a) & (T.week.values <= b)]).mean():+.3f}" for k, (a, b) in slices.items()))
            r["verdict"] = ("PASS" if r["hi"] < 0 and won >= WIN and rk >= 0 else "hurts" if r["lo"] > 0 else "noise") if r["moved"] else "DEGENERATE"
        rows.append(r)
R = pd.DataFrame(rows)
for p in POS + ["ALL"]:
    say(f"\n## {p}  (base MAE {R[(R["var"] == 'base') & (R.pos == p)].mae.iloc[0]:.3f}, rank {R[(R["var"] == 'base') & (R.pos == p)]['rank'].iloc[0]:.3f})")
    for r in R[(R.pos == p) & (R["var"] != "base")].sort_values("d").itertuples():
        say(f"  {r.var:20} {r.mae:.3f} Δ{r.d:+.4f} (boot {r.bmean:+.4f} [{r.lo:+.4f},{r.hi:+.4f}]) {int(r.won)}/{len(SEASONS)} rank {r.drank:+.4f} rmse {r.rmse:.3f} bias {r.bias:+.2f} "
            f"moved {int(r.moved)} | {r.sl} | {r.verdict}")
R.to_csv(os.path.join(OUT, "ablation_table.csv"), index=False)
open(os.path.join(OUT, "ablation_out.txt"), "w").write("\n".join(lines) + "\n")
