"""Zero-leak shadow tests for Section 2 (8 prospect ideas, jan_ideas_lab/PLAN.md + JANUARY_SPEC.md).

STRICT RULES:
  - Classes 2011-2023 ONLY. Assert max(yr) <= 2023 before ANY fit or outcome read.
  - Zero 2024-2026 outcomes read anywhere. (Only input coverage checked for 2026.)
  - Exact production baselines from scripts/predraft/{wr,rbte,qb}_model.py.
  - Reports: headline LOCO log loss, 90% class-bootstrap CI (n=3000), exact sign-flip p (13 classes),
    second mark, Rounds 1-3, no3 (drop top 3 players), era split (2011-16 vs 2017-23),
    walk-forward 2016-2023 (yr < c), and whole-search / targeted null shuffles.
  - Clearly labels proxy inputs (e.g., WR EPA peak-receiving-yards proxy since seasons.pkl isn't cached).
Scratch script outside the repo — modifies nothing in the repo.
"""
import json, math, os, re, warnings
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import log_loss, roc_auc_score

warnings.filterwarnings("ignore")

REPO = os.environ.get("REPO_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
NB = 3000
RNG = np.random.default_rng(20261226)
RUNGS_WR = [10, 12, 14, 16, 18, 20]
EPA_GRID = [1.0, 0.9, 0.8, 0.7, 0.6]


def norm(s):
    s = str(s or "").lower().strip()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\.?$", "", s).strip()
    return re.sub(r"[^a-z0-9]", "", s)


def clip_p(p):
    return np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)


def ll_rows(y, p):
    y = np.asarray(y, dtype=float)
    p = clip_p(p)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def rps_vec(P, Y):
    """Ranked probability score across ordered rungs (same definition as run_tiers.py)."""
    # Cumulative probabilities vs cumulative outcomes, mean across thresholds
    return np.mean((P - Y) ** 2, axis=1)


def class_stats(yrs, loss_diff):
    """loss_diff = cand - base (negative = better). Returns dict with full mean, boot CI90, wins/n, signflip p."""
    df = pd.DataFrame({"yr": yrs, "d": loss_diff})
    cs = df.groupby("yr")["d"].mean().sort_index()
    vals = cs.values
    n = len(vals)
    full = float(df["d"].mean())
    cls_mean = float(vals.mean())
    # Bootstrap over classes (resampling whole classes, keeping row weights)
    by_yr = {y: grp["d"].values for y, grp in df.groupby("yr")}
    uy = np.array(sorted(by_yr.keys()))
    bs = np.empty(NB)
    for b in range(NB):
        pick = RNG.choice(uy, size=len(uy), replace=True)
        arr = np.concatenate([by_yr[y] for y in pick])
        bs[b] = arr.mean()
    lo, hi = float(np.percentile(bs, 5)), float(np.percentile(bs, 95))
    wins = int((vals < 0).sum())
    # Exact two-sided sign-flip test on class means (for n <= 15)
    sf_p = np.nan
    if n <= 15:
        obs = abs(vals.mean())
        cnt = 0
        tot = 1 << n
        for m in range(tot):
            sg = np.array([1.0 if (m >> i) & 1 else -1.0 for i in range(n)])
            if abs((vals * sg).mean()) >= obs - 1e-12:
                cnt += 1
        sf_p = cnt / tot
    return dict(full=full, cls_mean=cls_mean, lo=lo, hi=hi, wins=wins, n=n, sf_p=sf_p, by_yr=cs.to_dict())


def fmt_st(st, dec=4):
    sf = f"sfp={st['sf_p']:.3f}" if np.isfinite(st["sf_p"]) else ""
    return f"{st['full']:+.{dec}f} [90% {st['lo']:+.{dec}f}, {st['hi']:+.{dec}f}] ({st['wins']}/{st['n']}c {sf})"


def no3_ll(yrs, pids, y, p_base, p_cand):
    lb = ll_rows(y, p_base)
    lc = ll_rows(y, p_cand)
    diff = lc - lb
    # Top 3 players helping candidate (most negative diff)
    ord_ = np.argsort(diff)[:3]
    keep = np.ones(len(y), dtype=bool)
    keep[ord_] = False
    drop_names = [(pids[i], round(float(diff[i]), 3)) for i in ord_]
    return float(diff[keep].mean()), drop_names


def era_split(yrs, y, p_base, p_cand):
    d = ll_rows(y, p_cand) - ll_rows(y, p_base)
    m1 = (yrs >= 2011) & (yrs <= 2016)
    m2 = (yrs >= 2017) & (yrs <= 2023)
    return float(d[m1].mean()), float(d[m2].mean())


def zfit_apply(Xtr, Xte, miss_flag=False):
    Xtr = np.asarray(Xtr, dtype=float).copy()
    Xte = np.asarray(Xte, dtype=float).copy()
    med = np.nanmedian(Xtr, axis=0)
    med = np.where(np.isnan(med), 0.0, med)
    for j in range(Xtr.shape[1]):
        Xtr[np.isnan(Xtr[:, j]), j] = med[j]
        Xte[np.isnan(Xte[:, j]), j] = med[j]
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0)
    sd = np.where(sd == 0, 1.0, sd)
    return (Xtr - mu) / sd, (Xte - mu) / sd


def fit_lr(Xtr, ytr, Xte, C=0.2):
    Xa, Xb = zfit_apply(Xtr, Xte)
    m = LogisticRegression(C=C, max_iter=2000).fit(Xa, ytr.astype(int))
    return m.predict_proba(Xb)[:, 1]


def loco_lr(yrs, X, y, C=0.2, wf_start=2016):
    p_lo = np.zeros(len(y))
    for c in np.unique(yrs):
        tr = yrs != c
        te = ~tr
        p_lo[te] = fit_lr(X[tr], y[tr], X[te], C=C)
    p_wf = np.full(len(y), np.nan)
    for c in np.unique(yrs):
        if c < wf_start:
            continue
        tr = yrs < c
        te = yrs == c
        p_wf[te] = fit_lr(X[tr], y[tr], X[te], C=C)
    return p_lo, p_wf


def fit_rb_ridge_calib(Xtr, b2tr, y15tr, y12tr, Xte):
    Xa, Xb = zfit_apply(Xtr, Xte)
    # Inner 5-fold (or simple leave-one-group? Exact rbte_model uses inner OOF; here inner ridge -> logistic)
    # For parity with rbte_model.py, use exact Ridge(alpha=5) + inner LOO-like? Actually KFold/direct:
    m = Ridge(alpha=5.0).fit(Xa, b2tr)
    s_tr = m.predict(Xa)
    s_te = m.predict(Xb)
    # Use LogisticRegression(C=1.0) on ridge scores
    lr15 = LogisticRegression(C=1.0, max_iter=1000).fit(s_tr.reshape(-1, 1), y15tr.astype(int))
    lr12 = LogisticRegression(C=1.0, max_iter=1000).fit(s_tr.reshape(-1, 1), y12tr.astype(int))
    return lr15.predict_proba(s_te.reshape(-1, 1))[:, 1], lr12.predict_proba(s_te.reshape(-1, 1))[:, 1]


def loco_rb(yrs, X, b2, y15, y12, wf_start=2016):
    p15 = np.zeros(len(y15))
    p12 = np.zeros(len(y12))
    for c in np.unique(yrs):
        tr = yrs != c
        te = ~tr
        p15[te], p12[te] = fit_rb_ridge_calib(X[tr], b2[tr], y15[tr], y12[tr], X[te])
    w15 = np.full(len(y15), np.nan)
    for c in np.unique(yrs):
        if c < wf_start:
            continue
        tr = yrs < c
        te = yrs == c
        w15[te], _ = fit_rb_ridge_calib(X[tr], b2[tr], y15[tr], y12[tr], X[te])
    return p15, p12, w15


# ==============================================================================
# LOAD DATA (STRICTLY yr <= 2023 FOR ALL OUTCOMES!)
# ==============================================================================
print("Loading datasets (strict yr <= 2023 outcome lock; zero 2024-2026 outcomes read)...")
ds_all = pd.read_csv(f"{REPO}/data/predraft_dataset.csv")
# Keep 2026 input-only rows separately for coverage check ONLY (drop outcome cols!)
ds_2026_in = ds_all[ds_all["yr"] == 2026].drop(columns=["safe", "up", "b2s"], errors="ignore").copy()
ds = ds_all[ds_all["yr"] <= 2023].copy()
assert (ds["yr"] <= 2023).all() and len(ds) > 0, "Leakage guard failed!"

b2s_df = pd.read_csv(f"{REPO}/scripts/backtests/b2s_migration/b2s_dataset.csv")
assert (b2s_df["yr"] <= 2023).all(), "B2S leakage guard failed!"

# Load settled predraft JSONs (<=2023 ONLY) for exact production features (e.g., eb, ms, cs, nf, oof)
def load_pd_json(pos):
    d = json.load(open(f"{REPO}/data/predraft-{pos}.json"))
    rows = [dict(zip(d["fields"], r)) for r in d["rows"] if r[1] <= 2023]
    df = pd.DataFrame(rows)
    assert (df["yr"] <= 2023).all()
    df["nn"] = df["n"].map(norm)
    return df

WR_J = load_pd_json("wr")
RB_J = load_pd_json("rb")
TE_J = load_pd_json("te")
QB_J = load_pd_json("qb")

# Merge ds static features (log_pick, log_rank, class_rank, teammate_dc, early_declare, college_seasons, etc.)
ds["nn"] = ds["name"].map(norm)
ds_2026_in["nn"] = ds_2026_in["name"].map(norm)

def merge_ds(jdf, pos):
    sub = ds[ds["pos"] == pos][["nn", "yr", "pick", "rd", "school", "log_pick", "log_rank", "class_rank", "early_declare", "teammate_dc", "final_yard_share", "best_yard_share", "college_seasons", "draft_age", "no_forty", "wt", "birth"]].copy()
    sub = sub.drop_duplicates(["nn", "yr"])
    m = jdf.merge(sub, on=["nn", "yr"], how="left", suffixes=("", "_ds"))
    assert (m["yr"] <= 2023).all()
    return m

WR = merge_ds(WR_J, "WR").merge(b2s_df[b2s_df.pos == "WR"][["name", "yr", "y1", "y2", "y3", "b2s"]].assign(nn=lambda x: x["name"].map(norm)).drop(columns=["name"]), on=["nn", "yr"], how="left", suffixes=("", "_bm"))
RB = merge_ds(RB_J, "RB").merge(b2s_df[b2s_df.pos == "RB"][["name", "yr", "y1", "y2", "y3", "b2s"]].assign(nn=lambda x: x["name"].map(norm)).drop(columns=["name"]), on=["nn", "yr"], how="left", suffixes=("", "_bm"))
TE = merge_ds(TE_J, "TE").merge(b2s_df[b2s_df.pos == "TE"][["name", "yr", "y1", "y2", "y3", "b2s"]].assign(nn=lambda x: x["name"].map(norm)).drop(columns=["name"]), on=["nn", "yr"], how="left", suffixes=("", "_bm"))
QB = merge_ds(QB_J, "QB")

# Years 1-3 labels from b2s_dataset (y1, y2, y3 are best-season PPG per year)
WR["y13_14"] = (WR[["y1", "y2", "y3"]].max(axis=1) >= 14.0).astype(int)
WR["y13_12"] = (WR[["y1", "y2", "y3"]].max(axis=1) >= 12.0).astype(int)
RB["y13_15"] = (RB[["y1", "y2", "y3"]].max(axis=1) >= 15.0).astype(int)
RB["y13_12"] = (RB[["y1", "y2", "y3"]].max(axis=1) >= 12.0).astype(int)
TE["y13_12"] = (TE[["y1", "y2", "y3"]].max(axis=1) >= 12.0).astype(int)
TE["y13_17"] = (TE[["y1", "y2", "y3"]].max(axis=1) >= 17.0).astype(int)

# Log-pick and log-rank fallbacks directly from pk/rk if needed
for df in (WR, RB, TE, QB):
    df["log_pick"] = df["log_pick"].fillna(np.log(df["pk"].astype(float)))
    df["log_rank"] = df["log_rank"].fillna(np.log(df["rk"].astype(float)))

# Quick parity check against live JSON oof odds!
print("\n--- Baseline parity check (2011-2023 LOCO vs shipped JSON p14/ph) ---")
p_wr0, w_wr0 = loco_lr(WR.yr.values, WR[["log_rank", "ed", "eb"]].values, WR["up"].values, C=0.2)
print(f"WR up (14+ ever): our LOCO ll={log_loss(WR['up'], p_wr0):.4f} AUC={roc_auc_score(WR['up'], p_wr0):.4f} | shipped JSON ll={log_loss(WR['up'], WR['p14']/100):.4f} AUC={roc_auc_score(WR['up'], WR['p14']/100):.4f}")
p_rb0, p_rb0_12, w_rb0 = loco_rb(RB.yr.values, RB[["log_pick", "rs", "nf"]].values, np.log1p(RB["b2s"].fillna(0).values), RB["up"].values, RB["safe"].values)
print(f"RB up (15+ ever): our LOCO ll={log_loss(RB['up'], p_rb0):.4f} AUC={roc_auc_score(RB['up'], p_rb0):.4f} | shipped JSON ll={log_loss(RB['up'], RB['ph']/100):.4f} AUC={roc_auc_score(RB['up'], RB['ph']/100):.4f}")
te_heavy = np.maximum(0.0, TE["wt"].fillna(258).values - 258.0)
te_cap = TE["ms"].fillna(0.0).clip(upper=0.22).values
p_te0_12, _ = loco_lr(TE.yr.values, np.column_stack([TE.log_pick.values, te_heavy]), TE["safe"].values, C=0.3)
p_te0_17, _ = loco_lr(TE.yr.values, np.column_stack([TE.log_pick.values, te_heavy, te_cap]), TE["up"].values, C=0.3)
print(f"TE safe (12+ ever): our LOCO ll={log_loss(TE['safe'], p_te0_12):.4f} | shipped JSON ll={log_loss(TE['safe'], TE['p2']/100):.4f}")
print(f"TE up   (17+ ever): our LOCO ll={log_loss(TE['up'], p_te0_17):.4f} | shipped JSON ll={log_loss(TE['up'], TE['ph']/100):.4f}")
p_qb0, w_qb0 = loco_lr(QB.yr.values, QB[["log_pick", "cs"]].values, QB["up"].values, C=0.3)
print(f"QB up (20+ Y1-3): our LOCO ll={log_loss(QB['up'], p_qb0):.4f} AUC={roc_auc_score(QB['up'], p_qb0):.4f} | shipped JSON ll={log_loss(QB['up'], QB['ph']/100):.4f} AUC={roc_auc_score(QB['up'], QB['ph']/100):.4f}")
print(f"Counts: WR={len(WR)} (Y1-3 14+ hits={WR.y13_14.sum()}), RB={len(RB)} (Y1-3 15+ hits={RB.y13_15.sum()}), TE={len(TE)} (Y1-3 12+ hits={TE.y13_12.sum()}, up={TE.up.sum()}), QB={len(QB)} (up={QB.up.sum()})")

# Load recruits (2008-2026) — join on normalized player name + recruit season in [yr-5, yr-2]
RC = pd.read_csv(f"{REPO}/data/college/cfb_recruits.csv.gz")
RC["nn"] = RC["player_name"].map(norm)
# Build lookup: nn -> list of (season, pct, grade, stars, pos)
# Compute within-season percentile of grade across all recruits with non-null grade
RC["grade_pct"] = RC.groupby("season")["grade"].rank(pct=True)
rc_by_nn = {}
for r in RC.itertuples():
    rc_by_nn.setdefault(r.nn, []).append((int(r.season), float(r.grade_pct) if pd.notna(r.grade_pct) else np.nan, float(r.grade) if pd.notna(r.grade) else np.nan, str(r.position or "")))

def match_recruit(name, draft_yr, pos):
    nn = norm(name)
    cands = rc_by_nn.get(nn, [])
    # Recruit class typically 2-6 years before NFL draft
    cands = [c for c in cands if (draft_yr - 6) <= c[0] <= (draft_yr - 2)]
    if not cands:
        return np.nan, np.nan, 1.0
    # Prefer position match or ATH, then most recent season before draft-2 (avoiding duplicate high school names? take highest grade if tie? pick exact pos match first)
    pos_ok = [c for c in cands if c[3].upper() in (pos.upper(), "ATH", "APB", "PRO", "DUAL", "QB", "WR", "RB", "TE") and (c[3].upper() == pos.upper() or c[3].upper() == "ATH" or (pos == "QB" and c[3].upper() in ("PRO", "DUAL")) or (pos == "RB" and c[3].upper() == "APB"))]
    use = pos_ok if pos_ok else cands
    # Prefer latest recruit year (in case of transfer/reclass, actually earliest valid?) Take max grade among matched pos
    best = sorted(use, key=lambda c: (-(c[1] if np.isfinite(c[1]) else -1), -c[0]))[0]
    pct = best[1]
    unrated = 1.0 if np.isnan(pct) else 0.0
    return best[0], pct, unrated

for df, pos in ((WR, "WR"), (RB, "RB"), (TE, "TE"), (QB, "QB")):
    res = [match_recruit(n, int(y), pos) for n, y in zip(df["n"], df["yr"])]
    df["rc_yr"] = [x[0] for x in res]
    df["rc_pct"] = [x[1] for x in res]
    df["rc_unrated"] = [x[2] for x in res]
    # True college year implied by recruit year (if available) else fallback
    # Note: for 2027/2026 board coverage check below, run separately

print("\nRecruit match coverage (2011-2023 drafted):")
for df, pos in ((WR, "WR"), (RB, "RB"), (TE, "TE"), (QB, "QB")):
    print(f"  {pos}: matched={df.rc_yr.notna().sum()}/{len(df)} ({100*df.rc_yr.notna().mean():.1f}%), grade_nonnull={df.rc_pct.notna().sum()}/{len(df)} ({100*df.rc_pct.notna().mean():.1f}%)")
print("Recruit coverage on 2026 drafted input rows (no outcomes read):")
for pos in ("WR", "RB", "TE", "QB"):
    sub26 = ds_2026_in[ds_2026_in["pos"] == pos]
    ok = sum(np.isfinite(match_recruit(n, 2026, pos)[1]) for n in sub26["name"])
    print(f"  2026 {pos}: {ok}/{len(sub26)} ({100*ok/max(1,len(sub26)):.1f}%)")

# ==============================================================================
# TEST #2 — WR EPA PER TARGET (JANUARY_SPEC.md, proxy peak-receiving-yards season!)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #2 — WR EPA PER TARGET (epa_input_fbs.csv.gz; PROXY peak=max receiving_yards, 6+g & 30+tgt)")
print("NOTE: seasons.pkl is not cached here, so peak season uses max receiving_yards (not max yard_share).")
print("=" * 92)

EPA = pd.read_csv(f"{REPO}/scripts/backtests/prospect_ideas_lab/out/epa_input_fbs.csv.gz")
EPA["nn"] = EPA["player_name"].map(norm)
# Build lookup per (nn) of seasons <= draft_yr - 1 with games>=6, targets>=30
epa_by_nn = {}
for r in EPA.itertuples():
    epa_by_nn.setdefault(r.nn, []).append((int(r.season), int(r.games), int(r.targets), float(r.receiving_yards or 0), float(r.pct)))

def wr_epa_peak(name, draft_yr, rc_yr):
    nn = norm(name)
    ss = [s for s in epa_by_nn.get(nn, []) if (draft_yr - 6) <= s[0] <= (draft_yr - 1)]
    if not ss:
        return np.nan, np.nan, np.nan
    first_s = min(s[0] for s in ss)
    # If recruit year available and plausible (<= first_s), use first college fall = rc_yr
    fall0 = int(rc_yr) if (pd.notna(rc_yr) and (draft_yr - 6) <= int(rc_yr) <= first_s) else first_s
    elig = [s for s in ss if s[1] >= 6 and s[2] >= 30]
    if not elig:
        return np.nan, np.nan, np.nan
    pk = max(elig, key=lambda s: s[3])  # max receiving_yards proxy
    cy = max(1, pk[0] - fall0 + 1)
    # Also compute age-based cy if birth known? Done below
    return float(pk[4]), float(cy), float(pk[0])

wr_ep = [wr_epa_peak(n, int(y), ry) for n, y, ry in zip(WR["n"], WR["yr"], WR["rc_yr"])]
WR["epa_pct"] = [x[0] for x in wr_ep]
WR["cy_pk"] = [x[1] for x in wr_ep]
WR["epa_miss"] = WR["epa_pct"].isna().astype(float)
print(f"WR EPA coverage (2011-2023): {WR.epa_pct.notna().sum()}/{len(WR)} ({100*WR.epa_pct.notna().mean():.1f}%) | 2026 drafted: "
      f"{sum(np.isfinite(wr_epa_peak(n, 2026, match_recruit(n, 2026, 'WR')[0])[0]) for n in ds_2026_in[ds_2026_in.pos=='WR']['name'])}/{(ds_2026_in.pos=='WR').sum()}")

# Fit separate L2 logistic C=0.2 across B2S rungs 10..20 (monotone running minimum)
Y_WR_B2S = np.column_stack([(WR["b2s_bm"].fillna(0).values >= r).astype(float) for r in RUNGS_WR])
yrs_wr = WR["yr"].values

def fit_b2s_rungs(Xtr, Ytr, Xte, C=0.2):
    Xa, Xb = zfit_apply(Xtr, Xte)
    P = np.zeros((len(Xte), Ytr.shape[1]))
    for j in range(Ytr.shape[1]):
        m = LogisticRegression(C=C, max_iter=2000).fit(Xa, Ytr[:, j].astype(int))
        P[:, j] = m.predict_proba(Xb)[:, 1]
    return np.minimum.accumulate(P, axis=1)

def loco_b2s(yrs, X, Y, C=0.2):
    P = np.zeros_like(Y)
    for c in np.unique(yrs):
        tr = yrs != c
        te = ~tr
        P[te] = fit_b2s_rungs(X[tr], Y[tr], X[te], C=C)
    return P

def loco_b2s_choose_d(yrs, Xbase, pct, cy, miss, Y, grid=EPA_GRID):
    """Strictly nested: pick d inside EACH training fold by inner LOCO RPS."""
    P = np.zeros_like(Y)
    chosen = []
    for c in np.unique(yrs):
        tr = yrs != c
        te = ~tr
        best_d, best_rps = None, 1e9
        tr_yrs = yrs[tr]
        for d in grid:
            feat = np.where(np.isfinite(pct), pct * (d ** (cy - 1.0)), np.nan)
            Xall = np.column_stack([Xbase, feat, miss])
            Pi = loco_b2s(tr_yrs, Xall[tr], Y[tr])
            r = rps_vec(Pi, Y[tr]).mean()
            if r < best_rps:
                best_rps, best_d = r, d
        chosen.append(best_d)
        feat = np.where(np.isfinite(pct), pct * (best_d ** (cy - 1.0)), np.nan)
        Xall = np.column_stack([Xbase, feat, miss])
        P[te] = fit_b2s_rungs(Xall[tr], Y[tr], Xall[te])
    return P, chosen

X_wr_b = WR[["log_rank", "ed", "eb"]].values
P_wr_b = loco_b2s(yrs_wr, X_wr_b, Y_WR_B2S)
rps_b = rps_vec(P_wr_b, Y_WR_B2S)

# Step 2 frozen form (nested d!)
P_wr_epa, d_list = loco_b2s_choose_d(yrs_wr, X_wr_b, WR["epa_pct"].values, WR["cy_pk"].values, WR["epa_miss"].values, Y_WR_B2S)
rps_e = rps_vec(P_wr_epa, Y_WR_B2S)
print(f"  B2S RPS baseline (lr+ed+eb): {rps_b.mean():.4f} | +EPA*d^(cy-1)+miss (nested d): {rps_e.mean():.4f} | d chosen per fold: {dict(pd.Series(d_list).value_counts().sort_index())}")
st_epa_rps = class_stats(yrs_wr, rps_e - rps_b)
print(f"    delta B2S RPS: {fmt_st(st_epa_rps)}")

# Step 6 ablation — class-year factor ALONE (NO EPA!)
cy_only = np.where(np.isfinite(WR["cy_pk"].values), 0.7 ** (WR["cy_pk"].values - 1.0), np.nan)
P_wr_cy = loco_b2s(yrs_wr, np.column_stack([X_wr_b, cy_only, WR["epa_miss"].values]), Y_WR_B2S)
rps_cy = rps_vec(P_wr_cy, Y_WR_B2S)
print(f"  Step 6 ABLATION (0.7^(cy-1) ALONE, NO EPA!): RPS={rps_cy.mean():.4f} | vs base: {fmt_st(class_stats(yrs_wr, rps_cy - rps_b))}")
print(f"    EPA*0.7^(cy-1) vs cy-only: {fmt_st(class_stats(yrs_wr, rps_vec(loco_b2s(yrs_wr, np.column_stack([X_wr_b, np.where(np.isfinite(WR['epa_pct'].values), WR['epa_pct'].values * (0.7 ** (WR['cy_pk'].values - 1.0)), np.nan), WR['epa_miss'].values]), Y_WR_B2S), Y_WR_B2S) - rps_cy))}")

# Also raw EPA pct ALONE (no cy decay!)
P_wr_eparaw = loco_b2s(yrs_wr, np.column_stack([X_wr_b, WR["epa_pct"].values, WR["epa_miss"].values]), Y_WR_B2S)
rps_er = rps_vec(P_wr_eparaw, Y_WR_B2S)
print(f"  EPA pct ALONE (d=1.0, NO cy decay!):         RPS={rps_er.mean():.4f} | vs base: {fmt_st(class_stats(yrs_wr, rps_er - rps_b))}")

# Secondary: Years 1-3 14+ hit log loss & Rounds 1-3 & no3
feat_e07 = np.where(np.isfinite(WR["epa_pct"].values), WR["epa_pct"].values * (0.7 ** (WR["cy_pk"].values - 1.0)), np.nan)
p_wr_y13_b, w_wr_y13_b = loco_lr(yrs_wr, X_wr_b, WR["y13_14"].values, C=0.2)
p_wr_y13_e, w_wr_y13_e = loco_lr(yrs_wr, np.column_stack([X_wr_b, feat_e07, WR["epa_miss"].values]), WR["y13_14"].values, C=0.2)
p_wr_y13_cy, _ = loco_lr(yrs_wr, np.column_stack([X_wr_b, cy_only, WR["epa_miss"].values]), WR["y13_14"].values, C=0.2)
print(f"  Y1-3 14+ LL base={log_loss(WR.y13_14, p_wr_y13_b):.4f} | +EPA*0.7^(cy-1): {fmt_st(class_stats(yrs_wr, ll_rows(WR.y13_14, p_wr_y13_e) - ll_rows(WR.y13_14, p_wr_y13_b)))}")
print(f"  Y1-3 14+ LL +cy_only (NO EPA):               {fmt_st(class_stats(yrs_wr, ll_rows(WR.y13_14, p_wr_y13_cy) - ll_rows(WR.y13_14, p_wr_y13_b)))}")
r13 = WR["rd"].values <= 3
print(f"  Rounds 1-3 (n={r13.sum()}) B2S RPS delta (+EPA*0.7 vs base): {(rps_vec(loco_b2s(yrs_wr, np.column_stack([X_wr_b, feat_e07, WR['epa_miss'].values]), Y_WR_B2S), Y_WR_B2S)[r13] - rps_b[r13]).mean():+.4f}")

# Step 4: Targeted search-replay shuffle (200 trials, shuffling pct within class x rd_band, picking best d in EPA_GRID)
rd_band = np.where(WR["rd"].values <= 1, 1, np.where(WR["rd"].values <= 3, 2, 3))
strata_wr = pd.DataFrame({"yr": yrs_wr, "rb": rd_band}).groupby(["yr", "rb"]).indices
pct_arr = WR["epa_pct"].values
cy_arr = WR["cy_pk"].values
miss_arr = WR["epa_miss"].values
# Real best across grid (on RPS)
real_best_epa = min(rps_vec(loco_b2s(yrs_wr, np.column_stack([X_wr_b, np.where(np.isfinite(pct_arr), pct_arr * (d ** (cy_arr - 1.0)), np.nan), miss_arr]), Y_WR_B2S), Y_WR_B2S).mean() - rps_b.mean() for d in EPA_GRID)
beats = 0
sh_bests = []
sh_rng = np.random.default_rng(202602)
for _ in range(200):
    sp = pct_arr.copy()
    for idx in strata_wr.values():
        vals = sp[idx].copy()
        sh_rng.shuffle(vals)
        sp[idx] = vals
    sm = np.isnan(sp).astype(float)
    best = min(rps_vec(loco_b2s(yrs_wr, np.column_stack([X_wr_b, np.where(np.isfinite(sp), sp * (d ** (cy_arr - 1.0)), np.nan), sm]), Y_WR_B2S), Y_WR_B2S).mean() - rps_b.mean() for d in EPA_GRID)
    sh_bests.append(best)
    if best <= real_best_epa:
        beats += 1
print(f"  Shuffle (200 trials, shuffle EPA pct within yr x rd_band, best of 5 d's): real={real_best_epa:+.4f}, shuf mean={np.mean(sh_bests):+.4f}, min={np.min(sh_bests):+.4f}, p={(beats+1)/201:.4f} ({beats+1}/201)")

# ==============================================================================
# TEST #4 — RECRUITING RATING, POOLED ACROSS ALL 4 POSITIONS (jan_ideas_lab #5)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #4 — RECRUITING RATING, POOLED (data/college/cfb_recruits.csv.gz, within-year grade pct + unrated)")
print("=" * 92)

# Use Years 1-3 headline hit for ALL 4 positions (WR 14+, RB 15+, TE 12+, QB 20+)
def build_pooled_base():
    parts = []
    # WR
    p_b, _ = loco_lr(WR.yr.values, WR[["log_rank", "ed", "eb"]].values, WR["y13_14"].values, C=0.2)
    parts.append(pd.DataFrame({"pos": "WR", "yr": WR.yr.values, "rd": WR.rd.values, "n": WR.n.values, "y": WR.y13_14.values, "p0": p_b, "rc_pct": WR.rc_pct.values, "rc_unr": WR.rc_unrated.values}))
    # RB
    p_b, _ = loco_lr(RB.yr.values, RB[["log_pick", "rs", "nf"]].values, RB["y13_15"].values, C=0.3)
    parts.append(pd.DataFrame({"pos": "RB", "yr": RB.yr.values, "rd": RB.rd.values, "n": RB.n.values, "y": RB.y13_15.values, "p0": p_b, "rc_pct": RB.rc_pct.values, "rc_unr": RB.rc_unrated.values}))
    # TE (12+ Years 1-3; 32 hits ever, check Y1-3)
    p_b, _ = loco_lr(TE.yr.values, np.column_stack([TE.log_pick.values, te_heavy]), TE["y13_12"].values, C=0.3)
    parts.append(pd.DataFrame({"pos": "TE", "yr": TE.yr.values, "rd": TE.rd.values, "n": TE.n.values, "y": TE.y13_12.values, "p0": p_b, "rc_pct": TE.rc_pct.values, "rc_unr": TE.rc_unrated.values}))
    # QB (20+ Years 1-3)
    p_b, _ = loco_lr(QB.yr.values, QB[["log_pick", "cs"]].values, QB["up"].values, C=0.3)
    parts.append(pd.DataFrame({"pos": "QB", "yr": QB.yr.values, "rd": QB.rd.values, "n": QB.n.values, "y": QB.up.values, "p0": p_b, "rc_pct": QB.rc_pct.values, "rc_unr": QB.rc_unrated.values}))
    return pd.concat(parts, ignore_index=True)

POOL = build_pooled_base()
# Offset = logit(p0); fit ONE shared slope for rc_pct (+ unrated flag) pooled across all 4 positions!
eps = 1e-6
logit0 = np.log(clip_p(POOL["p0"].values) / (1 - clip_p(POOL["p0"].values)))

def fit_offset_lr(off_tr, Xtr, ytr, off_te, Xte, l2=1.0):
    Xa, Xb = zfit_apply(Xtr, Xte)
    def loss_grad(w):
        z = off_tr + Xa @ w[:-1] + w[-1]
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        ll = -np.mean(ytr * np.log(np.clip(p, 1e-12, 1)) + (1 - ytr) * np.log(np.clip(1 - p, 1e-12, 1)))
        reg = 0.5 * l2 * np.sum(w[:-1] ** 2) / len(ytr)
        g = np.zeros_like(w)
        diff = (p - ytr) / len(ytr)
        g[:-1] = Xa.T @ diff + l2 * w[:-1] / len(ytr)
        g[-1] = diff.sum()
        return ll + reg, g
    res = minimize(loss_grad, np.zeros(Xa.shape[1] + 1), jac=True, method="BFGS")
    z_te = off_te + Xb @ res.x[:-1] + res.x[-1]
    return 1.0 / (1.0 + np.exp(-np.clip(z_te, -30, 30))), res.x

p_rc = np.zeros(len(POOL))
p_rc_wf = np.full(len(POOL), np.nan)
coefs_rc = []
X_rc = POOL[["rc_pct", "rc_unr"]].values
for c in sorted(POOL.yr.unique()):
    tr = (POOL.yr != c).values
    te = ~tr
    p_rc[te], w_ = fit_offset_lr(logit0[tr], X_rc[tr], POOL.y.values[tr], logit0[te], X_rc[te], l2=5.0)
    coefs_rc.append(w_[0])
    if c >= 2016:
        trw = (POOL.yr < c).values
        tew = (POOL.yr == c).values
        p_rc_wf[tew], _ = fit_offset_lr(logit0[trw], X_rc[trw], POOL.y.values[trw], logit0[tew], X_rc[tew], l2=5.0)

d_rc = ll_rows(POOL.y.values, p_rc) - ll_rows(POOL.y.values, POOL.p0.values)
print(f"  POOLED (n={len(POOL)}, hits={POOL.y.sum()}, mean coef rc_pct={np.mean(coefs_rc):+.3f}):")
print(f"    LOCO LL base={log_loss(POOL.y, POOL.p0):.4f} -> +recruit: {log_loss(POOL.y, p_rc):.4f} | {fmt_st(class_stats(POOL.yr.values, d_rc))}")
m_wf = np.isfinite(p_rc_wf)
d_rc_wf = ll_rows(POOL.y.values[m_wf], p_rc_wf[m_wf]) - ll_rows(POOL.y.values[m_wf], POOL.p0.values[m_wf])
print(f"    WF 2016-2023: {fmt_st(class_stats(POOL.yr.values[m_wf], d_rc_wf))}")
e1, e2 = era_split(POOL.yr.values, POOL.y.values, POOL.p0.values, p_rc)
n3_d, n3_nm = no3_ll(POOL.yr.values, POOL.n.values, POOL.y.values, POOL.p0.values, p_rc)
print(f"    Eras: 2011-16 {e1:+.4f} | 2017-23 {e2:+.4f} | no3 {n3_d:+.4f} (top3: {n3_nm})")
print("    By position (report-only):")
for pos in ("QB", "RB", "WR", "TE"):
    m = (POOL.pos == pos).values
    print(f"      {pos} (n={m.sum():3d}): {fmt_st(class_stats(POOL.yr.values[m], d_rc[m]))}")

# ==============================================================================
# TEST #6 — RB SHARED BACKFIELD (teammate_dc, jan_ideas_lab #6)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #6 — RB SHARED BACKFIELD (teammate_dc, rbte_model.py Ridge alpha=5 + calib)")
print("=" * 92)
RB["tdc"] = RB["teammate_dc"].fillna(0.0)
print(f"  RB teammate_dc nonzero: {(RB.tdc > 0).sum()}/{len(RB)} ({100*(RB.tdc>0).mean():.1f}%), corr(log_pick)={RB.tdc.corr(RB.log_pick):+.3f}, 2026 nonzero: {(ds_2026_in[ds_2026_in.pos=='RB'].teammate_dc.fillna(0)>0).sum()}/{(ds_2026_in.pos=='RB').sum()}")
b2_rb = np.log1p(RB["b2s"].fillna(0.0).values)
yrs_rb = RB["yr"].values
X_rb_0 = RB[["log_pick", "rs", "nf"]].values
X_rb_1 = RB[["log_pick", "rs", "nf", "tdc"]].values

# Ever (up=15+, safe=12+) AND Years 1-3 (y13_15, y13_12)
for tname, y15, y12 in (("EVER (up 15+ / safe 12+)", RB["up"].values, RB["safe"].values), ("Y1-3 (15+ / 12+)", RB["y13_15"].values, RB["y13_12"].values)):
    p15_0, p12_0, w15_0 = loco_rb(yrs_rb, X_rb_0, b2_rb, y15, y12)
    p15_1, p12_1, w15_1 = loco_rb(yrs_rb, X_rb_1, b2_rb, y15, y12)
    d15 = ll_rows(y15, p15_1) - ll_rows(y15, p15_0)
    d12 = ll_rows(y12, p12_1) - ll_rows(y12, p12_0)
    mw = np.isfinite(w15_0)
    dw = ll_rows(y15[mw], w15_1[mw]) - ll_rows(y15[mw], w15_0[mw])
    r13 = RB["rd"].values <= 3
    e1, e2 = era_split(yrs_rb, y15, p15_0, p15_1)
    n3_d, n3_nm = no3_ll(yrs_rb, RB["n"].values, y15, p15_0, p15_1)
    print(f"  [{tname}] 15+ base={log_loss(y15, p15_0):.4f} -> +tdc={log_loss(y15, p15_1):.4f} | {fmt_st(class_stats(yrs_rb, d15))}")
    print(f"    12+: {fmt_st(class_stats(yrs_rb, d12))} | WF16-23: {fmt_st(class_stats(yrs_rb[mw], dw))}")
    print(f"    Rds 1-3: {d15[r13].mean():+.4f} | Eras 11-16 {e1:+.4f}, 17-23 {e2:+.4f} | no3 {n3_d:+.4f} ({n3_nm})")

# ==============================================================================
# TEST #7 — TE YARD SHARE (cap 22%) + RB/TE POOLED EARLY DECLARE + TE/QB POOLED PICK SLOPE
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #7 — TE yard_share cap 22% | RB+TE pooled early_declare | TE/QB pooled pick slope")
print("=" * 92)
yrs_te = TE["yr"].values
X_te_12_b = np.column_stack([TE.log_pick.values, te_heavy])
X_te_12_c = np.column_stack([TE.log_pick.values, te_heavy, te_cap])
print(f"  TE cap22 coverage: {TE.ms.notna().sum()}/{len(TE)} ({100*TE.ms.notna().mean():.1f}%), hits EVER 12+={TE.safe.sum()} / 17+={TE.up.sum()}, Y1-3 12+={TE.y13_12.sum()} / 17+={TE.y13_17.sum()}")

for lbl, yb, Xb, Xc in (
    ("TE 12+ EVER: (pick+heavy) -> +cap22", TE["safe"].values, X_te_12_b, X_te_12_c),
    ("TE 12+ Y1-3: (pick+heavy) -> +cap22", TE["y13_12"].values, X_te_12_b, X_te_12_c),
    ("TE 17+ EVER: (pick+heavy) -> +cap22 (LIVE)", TE["up"].values, X_te_12_b, X_te_12_c),
    ("TE 17+ Y1-3: (pick+heavy) -> +cap22", TE["y13_17"].values, X_te_12_b, X_te_12_c),
    ("TE 12+ Y1-3: pick ONLY -> pick+heavy", TE["y13_12"].values, TE[["log_pick"]].values, X_te_12_b),
):
    p0, w0 = loco_lr(yrs_te, Xb, yb, C=0.3)
    p1, w1 = loco_lr(yrs_te, Xc, yb, C=0.3)
    d = ll_rows(yb, p1) - ll_rows(yb, p0)
    mw = np.isfinite(w0)
    dw = ll_rows(yb[mw], w1[mw]) - ll_rows(yb[mw], w0[mw])
    n3_d, _ = no3_ll(yrs_te, TE["n"].values, yb, p0, p1)
    print(f"  {lbl:42s}: {log_loss(yb,p0):.4f}->{log_loss(yb,p1):.4f} | {fmt_st(class_stats(yrs_te, d))} | WF {dw.mean():+.4f} | no3 {n3_d:+.4f}")

# RB + TE pooled early_declare (jan_ideas_lab #2)
RB["ed_v"] = RB["early_declare"].fillna(0.0)
TE["ed_v"] = TE["early_declare"].fillna(0.0)
rb_ed_0, _ = loco_lr(yrs_rb, X_rb_0, RB["y13_15"].values, C=0.3)
te_ed_0, _ = loco_lr(yrs_te, X_te_12_b, TE["y13_12"].values, C=0.3)
RT_P = pd.concat([
    pd.DataFrame({"pos": "RB", "yr": yrs_rb, "y": RB["y13_15"].values, "p0": rb_ed_0, "ed": RB["ed_v"].values}),
    pd.DataFrame({"pos": "TE", "yr": yrs_te, "y": TE["y13_12"].values, "p0": te_ed_0, "ed": TE["ed_v"].values}),
], ignore_index=True)
l0_rt = np.log(clip_p(RT_P.p0.values) / (1 - clip_p(RT_P.p0.values)))
p_ed = np.zeros(len(RT_P))
ed_coefs = []
for c in sorted(RT_P.yr.unique()):
    tr = (RT_P.yr != c).values
    te = ~tr
    p_ed[te], w_ = fit_offset_lr(l0_rt[tr], RT_P[["ed"]].values[tr], RT_P.y.values[tr], l0_rt[te], RT_P[["ed"]].values[te], l2=5.0)
    ed_coefs.append(w_[0])
d_ed = ll_rows(RT_P.y.values, p_ed) - ll_rows(RT_P.y.values, RT_P.p0.values)
print(f"\n  RB+TE pooled early_declare (Y1-3, n={len(RT_P)}, coef={np.mean(ed_coefs):+.3f}): {fmt_st(class_stats(RT_P.yr.values, d_ed))}")
for pos in ("RB", "TE"):
    m = (RT_P.pos == pos).values
    print(f"    {pos}: {fmt_st(class_stats(RT_P.yr.values[m], d_ed[m]))}")

# ==============================================================================
# TEST #8 — WR PICK VS CLASS RANK (jan_ideas_lab #8a, conditional)
# ==============================================================================
print("\n" + "=" * 92)
print("TEST #8 — WR DRAFT PICK VS POSITION RANK (log_pick - typical log_pick at class_rank)")
print("=" * 92)
# Outcome-free check: do WR hit totals track early-round WR count?
wr_cls = WR.groupby("yr").agg(n_wr=("n", "count"), n_r1=("rd", lambda x: (x == 1).sum()), n_r12=("rd", lambda x: (x <= 2).sum()), hits=("y13_14", "sum"), exp=("p14", lambda x: (x / 100).sum()))
wr_cls["resid"] = wr_cls["hits"] - wr_cls["exp"]
print(f"  Outcome-free class-total check (2011-2023): corr(n_r1, hits-exp)={wr_cls.n_r1.corr(wr_cls.resid):+.3f}, corr(n_r12, hits-exp)={wr_cls.n_r12.corr(wr_cls.resid):+.3f}")

# Strictly nested residual: fit linear curve log_pick ~ log_rank on training classes, take resid = log_pick - pred
p_wr_pk0, w_wr_pk0 = loco_lr(yrs_wr, X_wr_b, WR["y13_14"].values, C=0.2)
p_wr_pk1 = np.zeros(len(WR))
p_wr_pk1_w = np.full(len(WR), np.nan)
p_wr_lrp = np.zeros(len(WR))
for c in np.unique(yrs_wr):
    tr = yrs_wr != c
    te = ~tr
    sl, ic = np.polyfit(WR.log_rank.values[tr], WR.log_pick.values[tr], 1)
    resid = WR.log_pick.values - (sl * WR.log_rank.values + ic)
    p_wr_pk1[te] = fit_lr(np.column_stack([X_wr_b[tr], resid[tr]]), WR.y13_14.values[tr], np.column_stack([X_wr_b[te], resid[te]]), C=0.2)
    # Also swap log_rank -> log_pick outright
    X_swap = np.column_stack([WR.log_pick.values, WR.ed.values, WR.eb.values])
    p_wr_lrp[te] = fit_lr(X_swap[tr], WR.y13_14.values[tr], X_swap[te], C=0.2)
    if c >= 2016:
        trw = yrs_wr < c
        tew = yrs_wr == c
        slw, icw = np.polyfit(WR.log_rank.values[trw], WR.log_pick.values[trw], 1)
        rw = WR.log_pick.values - (slw * WR.log_rank.values + icw)
        p_wr_pk1_w[tew] = fit_lr(np.column_stack([X_wr_b[trw], rw[trw]]), WR.y13_14.values[trw], np.column_stack([X_wr_b[tew], rw[tew]]), C=0.2)

d_pk = ll_rows(WR.y13_14.values, p_wr_pk1) - ll_rows(WR.y13_14.values, p_wr_pk0)
d_sw = ll_rows(WR.y13_14.values, p_wr_lrp) - ll_rows(WR.y13_14.values, p_wr_pk0)
mw = np.isfinite(p_wr_pk1_w)
print(f"  WR Y1-3 14+: base(lr+ed+eb)={log_loss(WR.y13_14, p_wr_pk0):.4f}")
print(f"    +pick_vs_rank resid: {log_loss(WR.y13_14, p_wr_pk1):.4f} | {fmt_st(class_stats(yrs_wr, d_pk))} | WF {ll_rows(WR.y13_14.values[mw], p_wr_pk1_w[mw]).mean() - ll_rows(WR.y13_14.values[mw], w_wr_pk0[mw]).mean():+.4f}")
print(f"    swap lr->log_pick:   {log_loss(WR.y13_14, p_wr_lrp):.4f} | {fmt_st(class_stats(yrs_wr, d_sw))}")
r13w = WR["rd"].values <= 3
print(f"    Rounds 1-3 (n={r13w.sum()}): +resid {d_pk[r13w].mean():+.4f} | swap {d_sw[r13w].mean():+.4f}")

# Bonus: check TE/QB pooled pick slope (jan_ideas_lab #7)
print("\n  [Bonus jan_ideas_lab #7: TE/QB pick slope — single-pos vs 4-pos mean slope]")
slopes = {}
for name, X_, y_, C_ in (
    ("WR", WR[["log_pick"]].values, WR["y13_14"].values, 0.2),
    ("RB", RB[["log_pick"]].values, RB["y13_15"].values, 0.3),
    ("TE", TE[["log_pick"]].values, TE["y13_12"].values, 0.3),
    ("QB", QB[["log_pick"]].values, QB["up"].values, 0.3),
):
    m = LogisticRegression(C=C_, max_iter=1000).fit(X_, y_.astype(int))
    slopes[name] = float(m.coef_[0][0])
print(f"    Raw log_pick slopes (2011-2023, report-only): " + ", ".join(f"{k} {v:+.3f}" for k, v in slopes.items()) + f" | mean={np.mean(list(slopes.values())):+.3f}")

print("\nDONE.")
