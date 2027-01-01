"""Phase 2: Stream public SportsDataverse play_by_play_2009..2022.csv one season at a time,
extract QB sacks to tiny CSVs (deleting each ~550 MB raw CSV immediately),
then run outcome-free screen + zero-leak shadow test for #1 QB sack rate [jan_ideas_lab #1].

Exact spec (jan_ideas_lab/PLAN.md #1):
  - Form: sacks / (pass attempts + sacks) in the season the rushing share uses (last 6+g season);
    within-season percentile (across FBS QBs with 200+ att, or all QBs with sacks? Check both/all QBs 200+ att,
    and also check raw sack rate); flag when the play-by-play has no sacks (SACK_MIN = 2000 from qb_model.py).
  - Outcome-free screen: coverage by season + year-to-year repeatability for QBs with 200+ attempts.
  - Draft classes 2011-2023 ONLY. Zero 2024-2026 outcomes touched.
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
PBP = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_pbp/play_by_play_{y}.csv"
SACK_MIN = 2000  # exact qb_model.py line 82
NB = 3000
RNG = np.random.default_rng(20261228)
os.makedirs(RAW, exist_ok=True)


def extract_sacks(y):
    f = f"{RAW}/sacks_{y}.csv"
    if os.path.exists(f) and os.path.getsize(f) > 50:
        d = pd.read_csv(f)
        return d
    big = f"{RAW}/pbp_{y}.csv"
    try:
        print(f"  Streaming play_by_play_{y}.csv...", flush=True)
        urllib.request.urlretrieve(PBP.format(y=y), big)
        parts = []
        for ch in pd.read_csv(big, low_memory=False, usecols=["game_id", "type.text", "passer_player_id", "yds_sacked"], chunksize=500000):
            k = ch[(ch["type.text"] == "Sack") & ch["passer_player_id"].notna()]
            if len(k):
                parts.append(k.groupby(["game_id", "passer_player_id"]).agg(sk=("yds_sacked", "size"), sky=("yds_sacked", "sum")).reset_index())
        if parts:
            d = pd.concat(parts).groupby(["game_id", "passer_player_id"], as_index=False)[["sk", "sky"]].sum().rename(columns={"passer_player_id": "athlete_id"})
        else:
            d = pd.DataFrame(columns=["game_id", "athlete_id", "sk", "sky"])
        d.to_csv(f, index=False)
        return d
    except Exception as e:
        print(f"  ERROR {y}: {e}", flush=True)
        return pd.DataFrame(columns=["game_id", "athlete_id", "sk", "sky"])
    finally:
        if os.path.exists(big):
            os.remove(big)


def clip_p(p):
    return np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)


def ll_rows(y, p):
    y = np.asarray(y, float)
    p = clip_p(p)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def class_stats(yrs, diff):
    df = pd.DataFrame({"yr": yrs, "d": diff})
    vals = df.groupby("yr")["d"].mean().sort_index().values
    n = len(vals)
    full = float(df["d"].mean())
    by_yr = {y: grp["d"].values for y, grp in df.groupby("yr")}
    uy = np.array(sorted(by_yr.keys()))
    bs = [np.concatenate([by_yr[y] for y in RNG.choice(uy, len(uy), True)]).mean() for _ in range(NB)]
    wins = int((vals < 0).sum())
    obs = abs(vals.mean())
    cnt = sum(abs((vals * np.array([1.0 if (m >> i) & 1 else -1.0 for i in range(n)])).mean()) >= obs - 1e-12 for m in range(1 << n))
    return f"{full:+.4f} [90% {np.percentile(bs,5):+.4f}, {np.percentile(bs,95):+.4f}] ({wins}/{n}c sfp={cnt/(1<<n):.3f})"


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


# Wait for/load qb_games_2006_2022.pkl & qb_matched_2011_2023.pkl (created by Phase 1)
QBG = pd.read_pickle(f"{RAW}/qb_games_2006_2022.pkl")
QB = pd.read_pickle(f"{RAW}/qb_matched_2011_2023.pkl")
assert (QB["yr"] <= 2023).all()

# Extract sacks for 2009..2022
print("Extracting sacks from play_by_play_2009..2022.csv (deleting raw CSV after each)...", flush=True)
sk_list = []
ok_yrs = set()
print(f"  {'Season':6s} | {'Rows':>6s} | {'Sacks':>6s} | Status")
for y in range(2009, 2023):
    d = extract_sacks(y)
    tot = int(d["sk"].sum()) if len(d) else 0
    ok = tot >= SACK_MIN
    if ok:
        ok_yrs.add(y)
        d = d.copy()
        d["season"] = y
        d["athlete_id"] = pd.to_numeric(d["athlete_id"], errors="coerce")
        d = d.dropna(subset=["athlete_id"])
        d["athlete_id"] = d["athlete_id"].astype(int)
        sk_list.append(d[["season", "game_id", "athlete_id", "sk", "sky"]])
    print(f"  {y:6d} | {len(d):6d} | {tot:6d} | {'OK' if ok else 'NO SACKS (<2000)'}", flush=True)

SK = pd.concat(sk_list, ignore_index=True) if sk_list else pd.DataFrame(columns=["season", "game_id", "athlete_id", "sk", "sky"])

# Merge sacks onto QB game table (2009-2022)
qb_s = QBG[QBG["season"] >= 2009].groupby(["season", "athlete_id", "game_id"], as_index=False)["att"].sum()
qb_s = qb_s.merge(SK, on=["season", "game_id", "athlete_id"], how="left").fillna({"sk": 0.0, "sky": 0.0})
qb_yr = qb_s.groupby(["season", "athlete_id"], as_index=False).agg(games=("game_id", "nunique"), att=("att", "sum"), sk=("sk", "sum"))
qb_yr["ok_pbp"] = qb_yr["season"].isin(ok_yrs)
qb_yr["sk_rate"] = np.where(qb_yr["ok_pbp"] & ((qb_yr["att"] + qb_yr["sk"]) > 0), qb_yr["sk"] / (qb_yr["att"] + qb_yr["sk"]), np.nan)

# Within-season percentile among FBS QBs with 200+ attempts (valid PBP seasons only)
qb200 = qb_yr[qb_yr["ok_pbp"] & (qb_yr["att"] >= 200)].copy()
qb200["sk_pct"] = qb200.groupby("season")["sk_rate"].rank(pct=True)
# Outcome-free screen: year-to-year repeatability for QBs with 200+ attempts
nxt = qb200[["season", "athlete_id", "sk_rate", "sk_pct"]].copy()
nxt["season"] = nxt["season"] - 1
pairs = qb200.merge(nxt, on=["season", "athlete_id"], suffixes=("_t", "_t1"))
print("\n" + "=" * 92)
print("TEST #1 — QB SACK RATE [jan_ideas_lab #1]: OUTCOME-FREE SCREEN")
print("=" * 92)
print(f"  Valid PBP seasons (>= {SACK_MIN} sacks): {sorted(ok_yrs)}")
print(f"  QB seasons with 200+ att (valid PBP): {len(qb200)} | consecutive-year pairs: {len(pairs)}")
print(f"  YoY repeatability (200+ att): raw sk_rate r={pairs.sk_rate_t.corr(pairs.sk_rate_t1):+.3f} | sk_pct r={pairs.sk_pct_t.corr(pairs.sk_pct_t1):+.3f}")

# Match each drafted QB's final 6+g season (exact season qb_model.py's rushing share uses)
pct_map = qb200.set_index(["season", "athlete_id"])["sk_pct"].to_dict()
rate_map = qb_yr.set_index(["season", "athlete_id"])["sk_rate"].to_dict()
all_yr_pct = qb_yr[qb_yr["ok_pbp"] & (qb_yr["att"] >= 50)].copy()
all_yr_pct["sk_pct_50"] = all_yr_pct.groupby("season")["sk_rate"].rank(pct=True)
pct50_map = all_yr_pct.set_index(["season", "athlete_id"])["sk_pct_50"].to_dict()

sk_pct_l, sk_rate_l, sk_miss_l, sk_season_l = [], [], [], []
for aid, y in zip(QB["aid"], QB["yr"]):
    if pd.isna(aid):
        sk_pct_l.append(np.nan); sk_rate_l.append(np.nan); sk_miss_l.append(1.0); sk_season_l.append(np.nan); continue
    aid = int(aid); y = int(y)
    sub = qb_yr[(qb_yr["athlete_id"] == aid) & (qb_yr["season"] >= y - 6) & (qb_yr["season"] < y) & (qb_yr["games"] >= 6)].sort_values("season")
    if sub.empty:
        sk_pct_l.append(np.nan); sk_rate_l.append(np.nan); sk_miss_l.append(1.0); sk_season_l.append(np.nan); continue
    f = sub.iloc[-1]
    sy = int(f["season"])
    sk_season_l.append(sy)
    if sy not in ok_yrs:
        sk_pct_l.append(np.nan); sk_rate_l.append(np.nan); sk_miss_l.append(1.0); continue
    r = rate_map.get((sy, aid), np.nan)
    p = pct_map.get((sy, aid), pct50_map.get((sy, aid), np.nan))
    sk_rate_l.append(r); sk_pct_l.append(p); sk_miss_l.append(0.0 if np.isfinite(p) else 1.0)

QB["sk_pct"] = sk_pct_l
QB["sk_rate"] = sk_rate_l
QB["sk_miss"] = sk_miss_l
QB["sk_season"] = sk_season_l
print(f"  Drafted QB coverage (2011-2023, n={len(QB)}): valid sk_pct={QB.sk_pct.notna().sum()}/{len(QB)} ({100*QB.sk_pct.notna().mean():.1f}%), "
      f"flagged missing={int(QB.sk_miss.sum())} (e.g. missing 2013 PBP sacks)")
print(f"  corr(sk_pct, log_pick)={QB.sk_pct.corr(QB.log_pick):+.3f}, corr(sk_pct, cs)={QB.sk_pct.corr(QB.cs):+.3f}")
by_c = QB.groupby("yr").agg(n=("n", "count"), ok=("sk_pct", lambda x: x.notna().sum()))
print("  Coverage by draft class: " + ", ".join(f"{y}:{r.ok}/{r.n}" for y, r in by_c.iterrows()))

# ==============================================================================
# SHADOW TEST vs EXACT qb_model.py BASELINE (log_pick + cs, C=0.3)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #1 — QB SACK RATE: SHADOW TEST (2011-2023, exact qb_model.py baseline)")
print("=" * 92)
yrs_qb = QB["yr"].values
X0 = QB[["log_pick", "cs"]].values
X1_pct = np.column_stack([X0, QB["sk_pct"].values, QB["sk_miss"].values])
X1_raw = np.column_stack([X0, QB["sk_rate"].values, QB["sk_miss"].values])

for lbl, y in [("20+ Y1-3 (headline, 30 hits)", QB["up"].values), ("16+ Y1-3 (second, 38 hits)", QB["safe"].values)]:
    p0, w0 = loco_lr(yrs_qb, X0, y, C=0.3)
    p1, w1 = loco_lr(yrs_qb, X1_pct, y, C=0.3)
    pr, wr = loco_lr(yrs_qb, X1_raw, y, C=0.3)
    mw = np.isfinite(w0)
    r13 = QB["rd"].values <= 3
    d_pct = ll_rows(y, p1) - ll_rows(y, p0)
    ord_ = np.argsort(d_pct)[:3]
    keep = np.ones(len(y), bool); keep[ord_] = False
    top3 = [(QB["n"].iloc[i], round(float(d_pct[i]), 3)) for i in ord_]
    print(f"  [{lbl}] base={log_loss(y,p0):.4f} (AUC {roc_auc_score(y,p0):.4f})")
    print(f"    +sk_pct +flag: {log_loss(y,p1):.4f} (AUC {roc_auc_score(y,p1):.4f}) | {class_stats(yrs_qb, d_pct)}")
    print(f"      WF16-23: {(ll_rows(y[mw],w1[mw])-ll_rows(y[mw],w0[mw])).mean():+.4f} | R1-3: {d_pct[r13].mean():+.4f} | no3: {d_pct[keep].mean():+.4f} ({top3})")
    print(f"    +sk_rate+flag: {log_loss(y,pr):.4f} | {class_stats(yrs_qb, ll_rows(y,pr)-ll_rows(y,p0))}")
    # Also valid-PBP QBs only (excl missing/2013 flag)
    mv = QB["sk_pct"].notna().values
    print(f"      valid-only (n={mv.sum()}): {class_stats(yrs_qb[mv], d_pct[mv])}")

# 200-trial targeted shuffle (shuffle sk_pct within yr x rd_band, keeping flag aligned)
rband = np.where(QB["rd"].values <= 1, 1, np.where(QB["rd"].values <= 3, 2, 3))
strata = pd.DataFrame({"yr": yrs_qb, "rb": rband}).groupby(["yr", "rb"]).indices
y_h = QB["up"].values
ll0_h = log_loss(y_h, loco_lr(yrs_qb, X0, y_h, C=0.3)[0])
real_h = log_loss(y_h, loco_lr(yrs_qb, X1_pct, y_h, C=0.3)[0]) - ll0_h
pct_a = QB["sk_pct"].values
ms_a = QB["sk_miss"].values
rng_s = np.random.default_rng(1001)
sh = []
for _ in range(200):
    sp = pct_a.copy(); sm = ms_a.copy()
    for idx in strata.values():
        perm = rng_s.permutation(len(idx))
        sp[idx] = sp[idx][perm]; sm[idx] = sm[idx][perm]
    sh.append(log_loss(y_h, loco_lr(yrs_qb, np.column_stack([X0, sp, sm]), y_h, C=0.3)[0]) - ll0_h)
sh = np.array(sh)
print(f"\n  200-trial shuffle (yr x rd_band, sk_pct+flag on 20+): real={real_h:+.4f}, shuf mean={sh.mean():+.4f}, min={sh.min():+.4f}, p={((sh<=real_h).sum()+1)/201:.4f} ({(sh<=real_h).sum()+1}/201)")

# Season-by-season for 20+ headline
p0, _ = loco_lr(yrs_qb, X0, y_h, C=0.3)
p1, _ = loco_lr(yrs_qb, X1_pct, y_h, C=0.3)
d_h = ll_rows(y_h, p1) - ll_rows(y_h, p0)
print("  20+ by class (cand - base): " + ", ".join(f"{y}:{d_h[yrs_qb==y].mean():+.3f}" for y in sorted(np.unique(yrs_qb))))

print("\nPHASE 2 DONE.", flush=True)
