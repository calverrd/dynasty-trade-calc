"""Phase 1: Download public SportsDataverse CFB box & usage files (2006-2022 ONLY)
and run zero-leak shadow tests for:
  - #5 QB career starts (15+ pass attempts) [jan_ideas_lab #4]
  - #3 WR breakout from games-played receiving shares [jan_ideas_lab #3]
  - #2 WR EPA/target EXACT peak=max(yard_share) rerun [JANUARY_SPEC.md]

STRICT RULES:
  - Draft classes 2011-2023 ONLY. Assert max(yr) <= 2023. Zero 2024-2026 outcomes read.
  - Downloads ONLY college seasons 2006-2022 into scratch/cfb_raw/.
  - Outcome-free screens printed BEFORE any model scoring.
"""
import json, os, re, sys, urllib.request, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score

warnings.filterwarnings("ignore")

REPO = os.environ.get("REPO_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
RAW = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CFB_RAW_DIR", "")
if not RAW:
    raise SystemExit("Usage: python3 " + sys.argv[0] + " <CFB_RAW_DIR>")
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
os.makedirs(RAW, exist_ok=True)
NB = 3000
RNG = np.random.default_rng(20261227)
RUNGS_WR = [10, 12, 14, 16, 18, 20]
EPA_GRID = [1.0, 0.9, 0.8, 0.7, 0.6]


def norm(s):
    s = str(s or "").lower().strip()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\.?$", "", s).strip()
    return re.sub(r"[^a-z0-9]", "", s)


def fetch(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        return True
    try:
        urllib.request.urlretrieve(url, dst + ".tmp")
        os.replace(dst + ".tmp", dst)
        return True
    except Exception as e:
        print(f"  WARN fetch failed {os.path.basename(dst)}: {e}", flush=True)
        if os.path.exists(dst + ".tmp"):
            os.remove(dst + ".tmp")
        return False


def clip_p(p):
    return np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)


def ll_rows(y, p):
    y = np.asarray(y, dtype=float)
    p = clip_p(p)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def rps_vec(P, Y):
    return np.mean((P - Y) ** 2, axis=1)


def class_stats(yrs, diff):
    df = pd.DataFrame({"yr": yrs, "d": diff})
    vals = df.groupby("yr")["d"].mean().sort_index().values
    n = len(vals)
    full = float(df["d"].mean())
    by_yr = {y: grp["d"].values for y, grp in df.groupby("yr")}
    uy = np.array(sorted(by_yr.keys()))
    bs = [np.concatenate([by_yr[y] for y in RNG.choice(uy, len(uy), True)]).mean() for _ in range(NB)]
    lo, hi = float(np.percentile(bs, 5)), float(np.percentile(bs, 95))
    wins = int((vals < 0).sum())
    obs = abs(vals.mean())
    cnt = sum(abs((vals * np.array([1.0 if (m >> i) & 1 else -1.0 for i in range(n)])).mean()) >= obs - 1e-12 for m in range(1 << n))
    return dict(full=full, lo=lo, hi=hi, wins=wins, n=n, sfp=cnt / (1 << n))


def fmt_st(st, dec=4):
    return f"{st['full']:+.{dec}f} [90% {st['lo']:+.{dec}f}, {st['hi']:+.{dec}f}] ({st['wins']}/{st['n']}c sfp={st['sfp']:.3f})"


def zfit(Xtr, Xte):
    Xtr = np.asarray(Xtr, float).copy()
    Xte = np.asarray(Xte, float).copy()
    for j in range(Xtr.shape[1]):
        m = np.nanmedian(Xtr[:, j])
        m = 0.0 if np.isnan(m) else m
        Xtr[np.isnan(Xtr[:, j]), j] = m
        Xte[np.isnan(Xte[:, j]), j] = m
    mu = Xtr.mean(0)
    sd = np.where(Xtr.std(0) == 0, 1.0, Xtr.std(0))
    return (Xtr - mu) / sd, (Xte - mu) / sd


def irls_prob(Xa, ya, Xb, l2=5.0):
    n, p = Xa.shape
    w = np.zeros(p + 1)
    X1 = np.column_stack([np.ones(n), Xa])
    Xb1 = np.column_stack([np.ones(len(Xb)), Xb])
    reg = np.eye(p + 1) * l2
    reg[0, 0] = 0.0
    for _ in range(10):
        pr = 1.0 / (1.0 + np.exp(-np.clip(X1 @ w, -25, 25)))
        wt = np.maximum(pr * (1.0 - pr), 1e-6)
        step = np.linalg.solve((X1 * wt[:, None]).T @ X1 + reg, X1.T @ (pr - ya) + reg @ w)
        w -= step
        if np.max(np.abs(step)) < 1e-5:
            break
    return 1.0 / (1.0 + np.exp(-np.clip(Xb1 @ w, -25, 25)))


def loco_lr(yrs, X, y, C=0.3, wf_start=2016):
    p = np.zeros(len(y))
    w = np.full(len(y), np.nan)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c
        Xa, Xb = zfit(X[tr], X[te])
        m = LogisticRegression(C=C, max_iter=2000).fit(Xa, y[tr].astype(int))
        p[te] = m.predict_proba(Xb)[:, 1]
        if c >= wf_start:
            trw = yrs < c
            Xa, Xb = zfit(X[trw], X[te])
            mw = LogisticRegression(C=C, max_iter=2000).fit(Xa, y[trw].astype(int))
            w[te] = mw.predict_proba(Xb)[:, 1]
    return p, w


def loco_b2s_irls(yrs, X, Y, l2=5.0):
    P = np.zeros_like(Y)
    for c in np.unique(yrs):
        tr, te = yrs != c, yrs == c
        Xa, Xb = zfit(X[tr], X[te])
        Pj = np.zeros((te.sum(), Y.shape[1]))
        for j in range(Y.shape[1]):
            Pj[:, j] = irls_prob(Xa, Y[tr, j], Xb, l2=l2)
        P[te] = np.minimum.accumulate(Pj, axis=1)
    return P


def no3(names, y, p0, p1):
    d = ll_rows(y, p1) - ll_rows(y, p0)
    ord_ = np.argsort(d)[:3]
    keep = np.ones(len(y), dtype=bool)
    keep[ord_] = False
    return float(d[keep].mean()), [(names[i], round(float(d[i]), 3)) for i in ord_]


# 1. Download college data 2006..2022
print("Downloading SportsDataverse CFB box & usage files (2006-2022)...", flush=True)
for y in range(2006, 2023):
    fetch(f"{SDV}/espn_cfb_player_box/player_box_{y}.csv", f"{RAW}/player_box_{y}.csv")
    fetch(f"{SDV}/espn_cfb_team_box/team_box_{y}.csv", f"{RAW}/team_box_{y}.csv")
    fetch(f"{SDV}/espn_cfb_usage_players/usage_players_{y}.parquet", f"{RAW}/usage_players_{y}.parquet")
    fetch(f"{SDV}/espn_cfb_usage_teams/usage_teams_{y}.parquet", f"{RAW}/usage_teams_{y}.parquet")
print("Downloads complete.", flush=True)

# 2. Load QB & WR settled rows (strictly <= 2023!)
qb_d = json.load(open(f"{REPO}/data/predraft-qb.json"))
QB = pd.DataFrame([dict(zip(qb_d["fields"], r)) for r in qb_d["rows"] if r[1] <= 2023])
assert (QB["yr"] <= 2023).all()
QB["nk"] = QB["n"].map(norm)
QB["log_pick"] = np.log(QB["pk"].astype(float))

wr_d = json.load(open(f"{REPO}/data/predraft-wr.json"))
WR = pd.DataFrame([dict(zip(wr_d["fields"], r)) for r in wr_d["rows"] if r[1] <= 2023])
assert (WR["yr"] <= 2023).all()
WR["nk"] = WR["n"].map(norm)
WR["log_rank"] = np.log(WR["rk"].astype(float))
b2_wr = pd.read_csv(f"{REPO}/scripts/backtests/b2s_migration/b2s_dataset.csv")
b2_wr = b2_wr[b2_wr.pos == "WR"].assign(nk=lambda x: x["name"].map(norm))
WR = WR.merge(b2_wr[["nk", "yr", "b2s", "y1", "y2", "y3"]], on=["nk", "yr"], how="left", suffixes=("", "_bm"))
WR["y13_14"] = (WR[["y1", "y2", "y3"]].max(axis=1) >= 14.0).astype(int)

ds_all = pd.read_csv(f"{REPO}/data/predraft_dataset.csv")
ds_all = ds_all[ds_all["yr"] <= 2023].copy()
ds_all["nk"] = ds_all["name"].map(norm)
WR = WR.merge(ds_all[ds_all.pos == "WR"][["nk", "yr", "birth", "breakout_age"]].drop_duplicates(["nk", "yr"]), on=["nk", "yr"], how="left")

# 3. Extract QB per-game pass attempts & WR per-game receiving yards across 2006..2022
print("\nParsing player_box & team_box (2006-2022)...", flush=True)
qb_rows = []
wr_g_rows = []
tb_rec_rows = []
for y in range(2006, 2023):
    fp = f"{RAW}/player_box_{y}.csv"
    ft = f"{RAW}/team_box_{y}.csv"
    if not (os.path.exists(fp) and os.path.exists(ft)):
        continue
    p = pd.read_csv(fp, low_memory=False)
    # Inspect passing rows for QB starts
    pm = p[p["category"] == "passing"][["athlete_id", "athlete_name", "team_id", "game_id", "season", "completions/passingAttempts"]].copy()
    pm["att"] = pd.to_numeric(pm["completions/passingAttempts"].astype(str).str.split("/").str[1], errors="coerce").fillna(0)
    pm["nk"] = pm["athlete_name"].map(norm)
    qb_rows.append(pm[["season", "athlete_id", "nk", "team_id", "game_id", "att"]])
    # Receiving rows for WR games-played share
    rm = p[p["category"] == "receiving"][["athlete_id", "athlete_name", "team_id", "game_id", "season", "receivingYards", "receptions"]].copy()
    rm["ry"] = pd.to_numeric(rm["receivingYards"], errors="coerce").fillna(0)
    rm["nk"] = rm["athlete_name"].map(norm)
    wr_g_rows.append(rm[["season", "athlete_id", "nk", "team_id", "game_id", "ry"]])
    # Team receiving yards per game = sum of team players' receivingYards (exact game-level denominator)
    t_ry = rm.groupby(["season", "game_id", "team_id"], as_index=False)["ry"].sum().rename(columns={"ry": "tm_ry"})
    tb_rec_rows.append(t_ry)

QBG = pd.concat(qb_rows, ignore_index=True)
QBG["athlete_id"] = pd.to_numeric(QBG["athlete_id"], errors="coerce")
QBG = QBG.dropna(subset=["athlete_id"]).copy()
QBG["athlete_id"] = QBG["athlete_id"].astype(int)
# Save compact QB game table for Phase 2 (#1 sack rate)!
QBG.to_pickle(f"{RAW}/qb_games_2006_2022.pkl")

WRG = pd.concat(wr_g_rows, ignore_index=True)
TRG = pd.concat(tb_rec_rows, ignore_index=True)
WRG = WRG.merge(TRG, on=["season", "game_id", "team_id"], how="left")

# ==============================================================================
# TEST #5 — QB CAREER STARTS (games with 15+ pass attempts) [jan_ideas_lab #4]
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #5 — QB CAREER STARTS (games with 15+ pass attempts, ESPN player_box, 2011-2023)")
print("=" * 92)

qb_starts = []
qb_aids = []
for nm, s in zip(QB["n"], QB["yr"]):
    nk = norm(nm)
    s = int(s)
    sub = QBG[(QBG["nk"] == nk) & (QBG["season"] >= s - 6) & (QBG["season"] < s)]
    if sub.empty:
        qb_starts.append(np.nan)
        qb_aids.append(np.nan)
        continue
    # Match exact qb_model.py disambiguation (lines 188-191)
    rec = sub
    for y in (s - 1, s - 2):
        if (sub["season"] == y).any():
            rec = sub[sub["season"] == y]
            break
    aid = sub[sub["athlete_id"].isin(rec["athlete_id"])].groupby("athlete_id")["att"].sum().idxmax()
    ps = sub[sub["athlete_id"] == aid]
    pg = ps.groupby("game_id")["att"].sum()
    qb_starts.append(float((pg >= 15).sum()))
    qb_aids.append(int(aid))

QB["starts15"] = qb_starts
QB["aid"] = qb_aids
QB.to_pickle(f"{RAW}/qb_matched_2011_2023.pkl")  # saved for Phase 2!
print(f"OUTCOME-FREE SCREEN: QB matched={QB.starts15.notna().sum()}/{len(QB)} ({100*QB.starts15.notna().mean():.1f}%), "
      f"starts15 median={QB.starts15.median():.1f}, min={QB.starts15.min():.0f}, max={QB.starts15.max():.0f}, "
      f"corr(log_pick)={QB.starts15.corr(QB.log_pick):+.3f}, corr(cs)={QB.starts15.corr(QB.cs):+.3f}")
# Print any missing QBs
miss_qb = QB[QB.starts15.isna()][["n", "yr", "pk"]].values.tolist()
if miss_qb:
    print(f"  Missing ({len(miss_qb)}): {miss_qb[:12]}")

yrs_qb = QB["yr"].values
X_qb0 = QB[["log_pick", "cs"]].values
X_qb1 = np.column_stack([X_qb0, QB["starts15"].values])
X_qb1_log = np.column_stack([X_qb0, np.log1p(QB["starts15"].values)])

for lbl, y in [("20+ Y1-3 (headline, 30 hits)", QB["up"].values), ("16+ Y1-3 (second, 38 hits)", QB["safe"].values)]:
    p0, w0 = loco_lr(yrs_qb, X_qb0, y, C=0.3)
    p1, w1 = loco_lr(yrs_qb, X_qb1, y, C=0.3)
    p1l, w1l = loco_lr(yrs_qb, X_qb1_log, y, C=0.3)
    mw = np.isfinite(w0)
    r13 = QB["rd"].values <= 3
    n3_d, n3_nm = no3(QB["n"].values, y, p0, p1)
    print(f"  [{lbl}] base={log_loss(y,p0):.4f} (AUC {roc_auc_score(y,p0):.4f})")
    print(f"    +starts15 (raw): {log_loss(y,p1):.4f} (AUC {roc_auc_score(y,p1):.4f}) | {fmt_st(class_stats(yrs_qb, ll_rows(y,p1)-ll_rows(y,p0)))} | WF {(ll_rows(y[mw],w1[mw])-ll_rows(y[mw],w0[mw])).mean():+.4f} | R1-3 {(ll_rows(y[r13],p1[r13])-ll_rows(y[r13],p0[r13])).mean():+.4f} | no3 {n3_d:+.4f} ({n3_nm})")
    print(f"    +log1p(starts):  {log_loss(y,p1l):.4f} | {fmt_st(class_stats(yrs_qb, ll_rows(y,p1l)-ll_rows(y,p0)))}")

# Targeted shuffle (200 trials, shuffle starts15 within yr x rd_band) on 20+
rband_q = np.where(QB["rd"].values <= 1, 1, np.where(QB["rd"].values <= 3, 2, 3))
strata_q = pd.DataFrame({"yr": yrs_qb, "rb": rband_q}).groupby(["yr", "rb"]).indices
ll0_q = log_loss(QB["up"].values, loco_lr(yrs_qb, X_qb0, QB["up"].values, C=0.3)[0])
real_q = log_loss(QB["up"].values, loco_lr(yrs_qb, X_qb1, QB["up"].values, C=0.3)[0]) - ll0_q
st_arr = QB["starts15"].values
rng_q = np.random.default_rng(5001)
sh_q = []
for _ in range(200):
    ss = st_arr.copy()
    for idx in strata_q.values():
        v = ss[idx].copy(); rng_q.shuffle(v); ss[idx] = v
    sh_q.append(log_loss(QB["up"].values, loco_lr(yrs_qb, np.column_stack([X_qb0, ss]), QB["up"].values, C=0.3)[0]) - ll0_q)
sh_q = np.array(sh_q)
print(f"  200-trial shuffle (yr x rd_band, raw starts15): real={real_q:+.4f}, shuf mean={sh_q.mean():+.4f}, min={sh_q.min():+.4f}, p={((sh_q<=real_q).sum()+1)/201:.4f}")

# ==============================================================================
# TEST #3 — WR BREAKOUT FROM GAMES-PLAYED SHARES [jan_ideas_lab #3]
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #3 — WR BREAKOUT FROM GAMES-PLAYED SHARES (rec_yds / tm_rec_yds in games played, 20% / 6g)")
print("=" * 92)

# Per (season, athlete_id, nk): sum rec yds, sum team rec yds ONLY in games he appeared, n_games
wgs = WRG.groupby(["season", "athlete_id", "nk"], as_index=False).agg(
    games=("game_id", "nunique"), ry=("ry", "sum"), tm_ry=("tm_ry", "sum")
)
wgs["gp_ys"] = np.where(wgs["tm_ry"] > 0, wgs["ry"] / wgs["tm_ry"], np.nan)
# Outcome-free screen: year-to-year repeatability for WR seasons with 6+ games and tm_ry > 0
w6 = wgs[(wgs["games"] >= 6) & wgs["gp_ys"].notna()].copy()
w6_next = w6[["season", "athlete_id", "gp_ys"]].copy()
w6_next["season"] = w6_next["season"] - 1
pairs_w = w6.merge(w6_next, on=["season", "athlete_id"], suffixes=("_t", "_t1"))
print(f"OUTCOME-FREE SCREEN: WR 6+g seasons={len(w6)}, consecutive-year pairs={len(pairs_w)}, YoY r={pairs_w.gp_ys_t.corr(pairs_w.gp_ys_t1):+.3f}")

# Compute exact breakout age (first 6+g season with gp_ys >= 0.20, age as of Sept 1 of that season)
wr_bo_gp = []
wr_bo_gp_cov = 0
for nm, y, bd in zip(WR["n"], WR["yr"], WR["birth"]):
    nk = norm(nm); y = int(y)
    sub = wgs[(wgs["nk"] == nk) & (wgs["season"] >= y - 6) & (wgs["season"] < y)]
    if sub.empty:
        wr_bo_gp.append(np.nan)
        continue
    # Pick athlete_id with most recent season then highest total ry
    rec = sub
    for yy in (y - 1, y - 2):
        if (sub["season"] == yy).any():
            rec = sub[sub["season"] == yy]
            break
    aid = sub[sub["athlete_id"].isin(rec["athlete_id"])].groupby("athlete_id")["ry"].sum().idxmax()
    ps = sub[(sub["athlete_id"] == aid) & (sub["games"] >= 6)].sort_values("season")
    if ps.empty:
        wr_bo_gp.append(np.nan)
        continue
    wr_bo_gp_cov += 1
    hit = ps[ps["gp_ys"] >= 0.20]
    if hit.empty:
        wr_bo_gp.append(25.0)  # never broke out (same convention: not <= 20.0)
        continue
    s0 = int(hit.iloc[0]["season"])
    if pd.notna(bd):
        dt = pd.to_datetime(bd, errors="coerce")
        if pd.notna(dt):
            age = (pd.Timestamp(s0, 9, 1) - dt).days / 365.25
            wr_bo_gp.append(round(age, 2))
            continue
    wr_bo_gp.append(np.nan)

WR["bo_gp"] = wr_bo_gp
WR["eb_gp"] = np.where(WR["bo_gp"].notna(), (WR["bo_gp"] <= 20.0).astype(float), (WR["bo"].fillna(21.5) <= 20.0).astype(float))
# Also pure 21.5 fallback matching wr_model.py
WR["eb_gp_215"] = (WR["bo_gp"].fillna(21.5) <= 20.0).astype(float)
flips = int((WR["eb_gp_215"] != WR["eb"]).sum())
print(f"WR 6+g game-level coverage={wr_bo_gp_cov}/{len(WR)} ({100*wr_bo_gp_cov/len(WR):.1f}%), bo_gp non-null={WR.bo_gp.notna().sum()}/{len(WR)}, "
      f"flips vs live eb (<=20.0): {flips} (gp=1,live=0: {int(((WR.eb_gp_215==1)&(WR.eb==0)).sum())}; gp=0,live=1: {int(((WR.eb_gp_215==0)&(WR.eb==1)).sum())})")

yrs_wr = WR["yr"].values
Y_WR_B2S = np.column_stack([(WR["b2s_bm"].fillna(0).values >= r).astype(float) for r in RUNGS_WR])
X_wr0 = WR[["log_rank", "ed", "eb"]].values
X_wrgp = WR[["log_rank", "ed", "eb_gp_215"]].values
X_wrgp_fb = WR[["log_rank", "ed", "eb_gp"]].values
X_wr_noeb = WR[["log_rank", "ed"]].values

for lbl, Xc in [("eb_gp (21.5 fallback, exact wr_model)", X_wrgp), ("eb_gp (live fallback when unmk)", X_wrgp_fb), ("NO eb at all (ablation)", X_wr_noeb)]:
    p0, w0 = loco_lr(yrs_wr, X_wr0, WR["y13_14"].values, C=0.2)
    p1, w1 = loco_lr(yrs_wr, Xc, WR["y13_14"].values, C=0.2)
    mw = np.isfinite(w0)
    r_0 = rps_vec(loco_b2s_irls(yrs_wr, X_wr0, Y_WR_B2S), Y_WR_B2S)
    r_1 = rps_vec(loco_b2s_irls(yrs_wr, Xc, Y_WR_B2S), Y_WR_B2S)
    print(f"  {lbl:38s}:")
    print(f"    Y1-3 14+ LL: {fmt_st(class_stats(yrs_wr, ll_rows(WR.y13_14, p1)-ll_rows(WR.y13_14, p0)))} | WF {(ll_rows(WR.y13_14.values[mw], w1[mw])-ll_rows(WR.y13_14.values[mw], w0[mw])).mean():+.4f}")
    print(f"    B2S RPS:     {fmt_st(class_stats(yrs_wr, r_1 - r_0))}")

# ==============================================================================
# TEST #2 — EXACT WR EPA/TARGET (usage_players + usage_teams -> max yard_share!)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #2 — WR EPA/TARGET EXACT RERUN (usage_players/teams -> peak=max yard_share, 6+g & 30+tgt)")
print("=" * 92)

up_list = []
for y in range(2006, 2023):
    fup = f"{RAW}/usage_players_{y}.parquet"
    fut = f"{RAW}/usage_teams_{y}.parquet"
    if not (os.path.exists(fup) and os.path.exists(fut)):
        continue
    u = pd.read_parquet(fup)
    t = pd.read_parquet(fut)[["season", "pos_team_id", "plays"]]
    # Compute receiving yard share (match build.py exact definition if available!)
    if "passing_yards" in u.columns:
        pass
    cols_need = [c for c in ["season", "player_id", "player_name", "pos_team_id", "games", "targets", "receiving_yards", "receiving_yds", "yds_receiving", "position_group", "position", "team_receiving_yards", "epa_per_target", "usage_overall", "usage_pass"] if c in u.columns]
    up_list.append(u[cols_need].copy())

UP = pd.concat(up_list, ignore_index=True)
UP = UP[UP["player_id"].notna()].copy()
print("usage_players cols:", UP.columns.tolist(), "shape:", UP.shape)
ry_col = next((c for c in ("receiving_yards", "receiving_yds", "yds_receiving") if c in UP.columns), None)
if ry_col:
    UP["ry"] = pd.to_numeric(UP[ry_col], errors="coerce").fillna(0)
    # Team receiving yards from usage_players itself (exact same denominator definition when team_receiving_yards absent)
    if "team_receiving_yards" in UP.columns:
        UP["tm_ry"] = pd.to_numeric(UP["team_receiving_yards"], errors="coerce")
    else:
        tm_s = UP.groupby(["season", "pos_team_id"], as_index=False)["ry"].sum().rename(columns={"ry": "tm_ry"})
        UP = UP.merge(tm_s, on=["season", "pos_team_id"], how="left")
    UP["ys"] = np.where(UP["tm_ry"] > 0, UP["ry"] / UP["tm_ry"], np.nan)
    UP["nk"] = UP["player_name"].map(norm)
    UP["games"] = pd.to_numeric(UP["games"], errors="coerce").fillna(0)
    UP["targets"] = pd.to_numeric(UP["targets"], errors="coerce").fillna(0)
    # Exact cy ranking per (player_id) across seasons with games >= 1 (matching freeze_epa_form.py S.groupby(...).season.rank(method='dense'))
    UP = UP.sort_values(["player_id", "season"])
    EPA = pd.read_csv(f"{REPO}/scripts/backtests/prospect_ideas_lab/out/epa_input_fbs.csv.gz")
    EPA["nk"] = EPA["player_name"].map(norm)
    pct_by_id = EPA.groupby(["player_id", "season"])["pct"].max().to_dict()
    pct_by_nm = EPA.groupby(["nk", "season"])["pct"].max().to_dict()

    ep_ex, cy_ex = [], []
    for nm, y in zip(WR["n"], WR["yr"]):
        nk = norm(nm); y = int(y)
        sub = UP[(UP["nk"] == nk) & (UP["season"] >= y - 6) & (UP["season"] < y)].copy()
        if "position_group" in sub.columns:
            wsub = sub[sub["position_group"].isin(["WR", None, np.nan]) | sub["position_group"].isna()]
            if not wsub.empty:
                sub = wsub
        if sub.empty:
            ep_ex.append(np.nan); cy_ex.append(np.nan); continue
        # Pick player_id with most recent season then most targets
        rec = sub
        for yy in (y - 1, y - 2):
            if (sub["season"] == yy).any():
                rec = sub[sub["season"] == yy]; break
        gs_ = sub[sub["player_id"].isin(rec["player_id"])].groupby("player_id")["targets"].sum()
        if gs_.empty:
            ep_ex.append(np.nan); cy_ex.append(np.nan); continue
        pid_ = gs_.idxmax()
        ps = sub[sub["player_id"] == pid_].sort_values("season").copy()
        ps["cy"] = ps["season"].rank(method="dense").astype(int)
        g6 = ps[(ps["games"] >= 6) & (ps["targets"] >= 30) & ps["ys"].notna()]
        if g6.empty:
            ep_ex.append(np.nan); cy_ex.append(np.nan); continue
        pk = g6.sort_values("ys").iloc[-1]
        pct = pct_by_id.get((pk["player_id"], int(pk["season"])), pct_by_nm.get((nk, int(pk["season"])), np.nan))
        ep_ex.append(pct); cy_ex.append(float(pk["cy"]))

    ep_ex = np.array(ep_ex, float)
    cy_ex = np.array(cy_ex, float)
    ms_ex = np.isnan(ep_ex).astype(float)
    print(f"EXACT WR EPA coverage (peak=max yard_share, 6+g & 30+tgt): {np.isfinite(ep_ex).sum()}/{len(WR)} ({100*np.isfinite(ep_ex).mean():.1f}%)")
    r_b = rps_vec(loco_b2s_irls(yrs_wr, X_wr0, Y_WR_B2S), Y_WR_B2S)
    by_d = {}
    for d_ in EPA_GRID:
        ft = np.where(np.isfinite(ep_ex), ep_ex * (d_ ** (cy_ex - 1.0)), np.nan)
        r_d = rps_vec(loco_b2s_irls(yrs_wr, np.column_stack([X_wr0, ft, ms_ex]), Y_WR_B2S), Y_WR_B2S)
        by_d[d_] = float((r_d - r_b).mean())
    print(f"  B2S RPS base={r_b.mean():.4f} | exact peak=ys by d: " + ", ".join(f"{k}: {v:+.4f}" for k, v in by_d.items()))
    d_best = min(by_d, key=by_d.get)
    ft_best = np.where(np.isfinite(ep_ex), ep_ex * (d_best ** (cy_ex - 1.0)), np.nan)
    r_best = rps_vec(loco_b2s_irls(yrs_wr, np.column_stack([X_wr0, ft_best, ms_ex]), Y_WR_B2S), Y_WR_B2S)
    print(f"  Best d={d_best}: {fmt_st(class_stats(yrs_wr, r_best - r_b))}")
    r13 = WR["rd"].values <= 3
    print(f"  Rounds 1-3 (n={r13.sum()}): {(r_best[r13] - r_b[r13]).mean():+.4f}")
    # Step 6 ablation: cy-only (no EPA!)
    cy_only = np.where(np.isfinite(cy_ex), d_best ** (cy_ex - 1.0), np.nan)
    r_cy = rps_vec(loco_b2s_irls(yrs_wr, np.column_stack([X_wr0, cy_only, ms_ex]), Y_WR_B2S), Y_WR_B2S)
    print(f"  Step 6 ablation ({d_best}^(cy-1) alone, NO EPA): {fmt_st(class_stats(yrs_wr, r_cy - r_b))}")
    print(f"  EPA*{d_best}^(cy-1) vs cy-only:                   {fmt_st(class_stats(yrs_wr, r_best - r_cy))}")
    # 200-trial whole-search shuffle across EPA_GRID
    rband_w = np.where(WR["rd"].values <= 1, 1, np.where(WR["rd"].values <= 3, 2, 3))
    strata_w = pd.DataFrame({"yr": yrs_wr, "rb": rband_w}).groupby(["yr", "rb"]).indices
    real_best = by_d[d_best]
    rng_w = np.random.default_rng(202603)
    sh_w = []
    for _ in range(200):
        sp = ep_ex.copy()
        for idx in strata_w.values():
            v = sp[idx].copy(); rng_w.shuffle(v); sp[idx] = v
        sm = np.isnan(sp).astype(float)
        sh_w.append(min(float((rps_vec(loco_b2s_irls(yrs_wr, np.column_stack([X_wr0, np.where(np.isfinite(sp), sp * (d_ ** (cy_ex - 1.0)), np.nan), sm]), Y_WR_B2S), Y_WR_B2S) - r_b).mean()) for d_ in EPA_GRID))
    sh_w = np.array(sh_w)
    print(f"  200-trial whole-search shuffle (yr x rd_band, best of 5 d): real={real_best:+.4f}, shuf mean={sh_w.mean():+.4f}, min={sh_w.min():+.4f}, p={((sh_w<=real_best).sum()+1)/201:.4f} ({(sh_w<=real_best).sum()+1}/201)")
    # Y1-3 14+ LL
    p0_y, w0_y = loco_lr(yrs_wr, X_wr0, WR["y13_14"].values, C=0.2)
    p1_y, w1_y = loco_lr(yrs_wr, np.column_stack([X_wr0, ft_best, ms_ex]), WR["y13_14"].values, C=0.2)
    mw = np.isfinite(w0_y)
    print(f"  Y1-3 14+ LL: {fmt_st(class_stats(yrs_wr, ll_rows(WR.y13_14, p1_y)-ll_rows(WR.y13_14, p0_y)))} | WF {(ll_rows(WR.y13_14.values[mw], w1_y[mw])-ll_rows(WR.y13_14.values[mw], w0_y[mw])).mean():+.4f}")

print("\nPHASE 1 DONE.", flush=True)
