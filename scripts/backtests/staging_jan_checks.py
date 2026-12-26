"""Comprehensive zero-leak audit & backtest suite for staging/jan-preview.

Checks:
  1. Prospects 2.0 QB (cmp_z_p3 + log_starts) across ALL marks (14..24+), 2005-2010 clean z-score,
     walk-forward (yr >= 2016), exact sign-flip test, Rounds 1-3, drop-top-3, and live file parity.
  2. Rookies 2.0 QB & TE (lam=0.15 pulled) with strictly nested draft-day odds (no future leak):
     - isolates pure recency (lam=0.15 vs lam=0.00 pulled), QB prior alone, and stacked
     - grades vs lab base AND vs live page model (R), overall AND answer-open only
     - own-game-order shuffle test (200 trials; preserves exact total PPG, games, and boxes)
     - all 6 rungs, Games 4-15 combined, walk-forward (yr >= 2016), drop-top-3, sign-flip test
     - cross-era older-class check (2005-2010 where available in *_weeks.csv)
  3. Data integrity checks on prospects-beta.json, rookies-beta.json, and locked.sha256.

Strictly yr <= 2023 for all outcomes. No 2024-2026 outcome is read anywhere.
"""
import hashlib, itertools, json, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PV3 = os.path.join(ROOT, "scripts", "backtests", "prospects_v3")
RV2 = os.path.join(ROOT, "scripts", "backtests", "rookies_v2")
sys.path.insert(0, RV2)
import forms as F
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import rbte_model as RT

OUT_LINES = []
def say(s=""):
    print(s, flush=True)
    OUT_LINES.append(s)

def num(s): return pd.to_numeric(s, errors="coerce")
def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(y, p):
    a, b = p[y == 1], p[y == 0]
    return float((a[:, None] > b[None]).mean() + 0.5 * (a[:, None] == b[None]).mean()) if len(a) and len(b) else np.nan

def fit_logit(Xtr, ytr, Xte, C=0.3):
    s = RT.zfit(Xtr)
    if len(np.unique(ytr)) < 2:
        return np.full(len(Xte), float(np.mean(ytr)))
    return LogisticRegression(C=C, max_iter=3000).fit(RT.zapp(Xtr, s), ytr).predict_proba(RT.zapp(Xte, s))[:, 1]

def loco_logit(X, y, yr, C=0.3):
    p = np.zeros(len(y))
    for c in np.unique(yr):
        t = yr != c
        p[~t] = fit_logit(X[t], y[t], X[~t], C)
    return p

def wf_logit(X, y, yr, C=0.3, start=2016):
    p = np.full(len(y), np.nan)
    for c in np.unique(yr):
        if c < start: continue
        t = yr < c
        p[yr == c] = fit_logit(X[t], y[t], X[yr == c], C)
    return p

def ci90(d, yr, nboot=10000, seed=11):
    cs = np.unique(yr)
    S = np.array([[d[yr == c].sum(), (yr == c).sum()] for c in cs])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(cs), (nboot, len(cs)))
    z = S[idx, 0].sum(1) / S[idx, 1].sum(1)
    return f"[{np.quantile(z, 0.05):+.4f}, {np.quantile(z, 0.95):+.4f}]"

def exact_flip(d, yr):
    cs = np.unique(yr)
    m = np.array([d[yr == c].mean() for c in cs])
    n = len(m)
    if n > 14:
        rng = np.random.default_rng(42)
        fl = rng.choice([-1, 1], size=(20000, n))
        return float(((fl * m).mean(1) <= m.mean() + 1e-12).mean())
    fl = np.array(list(itertools.product((-1, 1), repeat=n)))
    return float(((fl * m).mean(1) <= m.mean() + 1e-12).mean())

def load_qb_inputs():
    q = pd.read_csv(os.path.join(PV3, "qb_inputs.csv"))
    q = q[q.yr.between(2005, 2023)].copy().sort_values(["yr", "pick"]).reset_index(drop=True)
    q["lp"] = np.log(q.pick.astype(float))
    q["rsh"] = num(q.rush_share)
    q["lst"] = num(q.log_starts)
    cf = num(q.cmp_final)
    z3 = pd.Series(np.nan, index=q.index)
    for y in sorted(q.yr.unique()):
        h = cf[(q.yr >= y - 3) & (q.yr < y)].dropna()
        if len(h) >= 15 and h.std() > 0:
            z3.loc[q.yr == y] = (cf.loc[q.yr == y] - h.mean()) / h.std()
    q["z3"] = z3
    return q

# ==============================================================================
# PART 1: PROSPECTS 2.0 — QB cmp_z_p3 + log_starts (clean z3, no raw % mixing)
# ==============================================================================
say("==========================================================================")
say("PART 1: PROSPECTS 2.0 — QB cmp_z_p3 + log_starts (yr <= 2023 only)")
say("==========================================================================")
q = load_qb_inputs()
A = q[q.yr >= 2011].reset_index(drop=True)
O = q[q.yr < 2011].reset_index(drop=True)
yr = A.yr.values
X = lambda d, cols: d[cols].values.astype(float)
b = ["lp", "rsh"]
z_only = ["lp", "rsh", "z3"]
l_only = ["lp", "rsh", "lst"]
full = ["lp", "rsh", "z3", "lst"]

say(f"\nQB 2011-2023, n={len(A)}; class held out (LOCO), C=0.3, vs [lp, rush_share]:")
marks_page = [16, 18, 20, 22, 24, 26]
page_diffs = []
for t in (14, 16, 17, 18, 19, 20, 21, 22, 24, 26):
    y = (A.best_two.values >= t - 1e-9).astype(int)
    p0 = loco_logit(X(A, b), y, yr, 0.3)
    p1 = loco_logit(X(A, full), y, yr, 0.3)
    d = ll(y, p1) - ll(y, p0)
    if t in marks_page: page_diffs.append(d)
    w = yr >= 2016
    dw = (ll(y, wf_logit(X(A, full), y, yr, 0.3)) - ll(y, wf_logit(X(A, b), y, yr, 0.3)))[w]
    rd13 = A.pick.values <= 105
    no3 = np.sort(d)[3:].mean()
    pf = exact_flip(d, yr)
    say(f"  {t:2d}+ hits {y.sum():2d} | base {ll(y,p0).mean():.4f} | chg {d.mean():+.4f} {ci90(d,yr)} | flip p={pf:.3f} | WF {dw.mean():+.4f} | no3 {no3:+.4f} | AUC {auc(y,p0):.3f}->{auc(y,p1):.3f} | Rd1-3 {d[rd13].mean():+.4f}")

d_avg = np.mean(page_diffs, axis=0)
say(f"\n  ALL 6 PAGE MARKS AVG (16,18,20,22,24,26+): chg {d_avg.mean():+.4f} {ci90(d_avg, yr)} | flip p={exact_flip(d_avg, yr):.3f} | no3 {np.sort(d_avg)[3:].mean():+.4f}")

say("\n  Component breakdown at 20+ (n=150, hits=30):")
y20 = (A.best_two.values >= 20 - 1e-9).astype(int)
p_base = loco_logit(X(A, b), y20, yr, 0.3)
for lbl, cols in [("z3 only", z_only), ("log_starts only", l_only), ("z3 + log_starts", full)]:
    p = loco_logit(X(A, cols), y20, yr, 0.3)
    d = ll(y20, p) - ll(y20, p_base)
    say(f"    {lbl:18s}: {ll(y20,p).mean():.4f} (chg {d.mean():+.4f} {ci90(d,yr)}, flip p={exact_flip(d,yr):.3f}, no3 {np.sort(d)[3:].mean():+.4f}, AUC {auc(y20,p):.3f})")

say("\n  2005-2010 out-of-era check (clean z3 only; NO raw % mixing):")
for t in (16, 20):
    ya = (A.best_two.values >= t - 1e-9).astype(int)
    yo = (O.best_two.values >= t - 1e-9).astype(int)
    has_z = O.z3.notna().values | O.cmp_final.isna().values
    pb = fit_logit(X(A, b), ya, X(O, b), 0.3)
    for lbl, cols in [("z3 only", z_only), ("log_starts only", l_only), ("z3 + log_starts", full)]:
        po = fit_logit(X(A, cols), ya, X(O, cols), 0.3)
        do = ll(yo, po) - ll(yo, pb)
        say(f"    {t}+ (hits {yo.sum():2d}) {lbl:16s}: all {do.mean():+.4f} (n={len(yo)}) | real-z classes {do[has_z].mean():+.4f} (n={has_z.sum()})")

# Check predraft-qb.json parity
pqb = json.load(open(os.path.join(ROOT, "data", "predraft-qb.json")))
df_pqb = pd.DataFrame([dict(zip(pqb["fields"], r)) for r in pqb["rows"]])
df_pqb = df_pqb[(df_pqb.yr.between(2011, 2023)) & (df_pqb.oof == 1)].sort_values(["yr", "pk"]).reset_index(drop=True)
assert len(df_pqb) == len(A), (len(df_pqb), len(A))
gap_live = np.abs(100 * p_base - df_pqb.ph.values).max()
say(f"\n  Parity check: [lp, rsh] base vs data/predraft-qb.json held-out ph: max diff {gap_live:.2f} pts (mean {np.abs(100*p_base-df_pqb.ph.values).mean():.2f} pts)")

# ==============================================================================
# PART 2: ROOKIES 2.0 — QB & TE lam=0.15 pulled (strictly nested draft-day odds)
# ==============================================================================
say("\n==========================================================================")
say("PART 2: ROOKIES 2.0 — QB & TE lam=0.15 pulled (strictly nested, no leak)")
say("==========================================================================")

def load_rookies(pos, min_yr=2011):
    R = pd.read_csv(os.path.join(RV2, f"{pos.lower()}_rookies.csv"))
    W = pd.read_csv(os.path.join(RV2, f"{pos.lower()}_weeks.csv"))
    R = R[R.yr.between(min_yr, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
    W = W[W.yr.between(min_yr, 2023)].copy()
    d = pd.read_csv(os.path.join(PV3, f"{pos.lower()}_inputs.csv"))
    d = d[d.yr.between(2005, 2023)].copy()
    d["lp_"] = np.log(d.pick.astype(float))
    if pos == "QB":
        d["rsh"] = num(d.rush_share)
        d["lst"] = num(d.log_starts)
        cf = num(d.cmp_final)
        z3 = pd.Series(np.nan, index=d.index)
        for y in sorted(d.yr.unique()):
            h = cf[(d.yr >= y - 3) & (d.yr < y)].dropna()
            if len(h) >= 15 and h.std() > 0:
                z3.loc[d.yr == y] = (cf.loc[d.yr == y] - h.mean()) / h.std()
        d["z3"] = z3
        cols = {"live": ["lp_", "rsh"], "cmp": ["lp_", "rsh", "z3", "lst"]}
    else:
        d["hv"] = (num(d.wt) - 258).clip(lower=0)
        cols = {"live": ["lp_", "hv"]}
    keep = ["yr", "pick", "best_two"] + sorted({c for v in cols.values() for c in v})
    R = R.merge(d[keep], on=["yr", "pick"], how="left", suffixes=("", "_d"))
    return R, W, cols

def nested_prior(R, cols, head, pool):
    y = (R.best_two.fillna(0).values >= head - 1e-9).astype(int)
    Xmat = R[cols].values.astype(float)
    yr = R.yr.values
    o = np.zeros(len(R))
    for c in np.unique(yr):
        t = np.isin(yr, [k for k in pool if k != c])
        o[yr == c] = F.lgt(fit_logit(Xmat[t], y[t], Xmat[yr == c], 0.3))
    return o

def eval_rookies_final(R, W, S, cols, lam, mode="loco"):
    allc = np.unique(R.yr.values)
    S_run = {**S, "lam": lam}
    E = F.after(R, W, F.FINAL, S_run)
    P = np.full((len(R), len(S["rungs"])), np.nan)
    pf = F.paths(S_run, ("main",))
    for c in allc:
        if mode == "wf" and c < 2016: continue
        pool = [k for k in allc if (k != c if mode == "loco" else k < c)]
        B = E.assign(prior=nested_prior(R, cols, S["head"], pool))
        tr = B.yr.values != c if mode == "loco" else B.yr.values < c
        P[B.yr.values == c] = pf(B[tr], B[B.yr.values == c])["main"]
    return P, E

def eval_live_R(R, W, S, cols, mode="loco"):
    """Live rookie model converted (forms.pooled) at season end, strictly nested prior."""
    allc = np.unique(R.yr.values)
    S0 = {**S, "lam": 0}
    E = F.after(R, W, F.FINAL, S0)
    P = np.full((len(R), len(S["rungs"])), np.nan)
    for c in allc:
        if mode == "wf" and c < 2016: continue
        pool = [k for k in allc if (k != c if mode == "loco" else k < c)]
        B = E.assign(prior=nested_prior(R, cols, S["head"], pool))
        tr = (B.yr.values != c if mode == "loco" else B.yr.values < c) & (B.gP.values >= 2) & (B.yr.values >= S["first"])
        te = (B.yr.values == c)
        Xtr, Xte = B[S["live"]].values.astype(float)[tr], B[S["live"]].values.astype(float)[te]
        row_p = []
        for g in S["rungs"]:
            yy = (B.hit.values >= g - 1e-9).astype(int)[tr]
            row_p.append(fit_logit(Xtr, yy, Xte, S["C"]))
        P[te] = np.minimum.accumulate(np.column_stack(row_p), 1)
    return P

def shuffle_game_order_test(R, W, S, cols, lam=0.15, n_shuf=200, seed=7):
    """Shuffle each player's OWN weekly pts order (keeps exact games, boxes, and total season PPG)."""
    allc = np.unique(R.yr.values)
    S_run = {**S, "lam": lam}
    E_obs = F.after(R, W, F.FINAL, S_run)
    mask = (E_obs.gP >= 2).values
    y = (R.hit.values >= S["head"] - 1e-9).astype(int)
    j = S["rungs"].index(S["head"])
    # Precompute fixed priors for speed (exact LOCO)
    priors = {c: nested_prior(R, cols, S["head"], [k for k in allc if k != c]) for c in allc}
    pf = F.paths(S_run, ("main",))
    def score_E(E):
        P = np.full(len(R), np.nan)
        for c in allc:
            B = E.assign(prior=priors[c])
            tr = B.yr.values != c
            P[~tr] = pf(B[tr], B[~tr])["main"][:, j]
        return float(ll(y[mask], P[mask]).mean())
    obs_ll = score_E(E_obs)
    E_0 = F.after(R, W, F.FINAL, {**S, "lam": 0})
    base_ll = score_E(E_0)
    # Precompute per-player arrays of weekly pts in box mask
    box_ok = ["P"] if S["how"] == "played" else list("PSB")
    wm = W[W.box.isin(box_ok)].copy()
    wm["pts_"] = num(wm.pts).fillna(0)
    wm["lag_"] = wm.groupby(["yr", "pick"]).k.transform("max") - wm.k
    ew = np.exp(-lam * wm["lag_"].values)
    groups = []
    for (yr_, pk_), gidx in wm.groupby(["yr", "pick"]).indices.items():
        groups.append(((yr_, pk_), wm["pts_"].values[gidx].copy(), ew[gidx].copy()))
    key = pd.MultiIndex.from_frame(E_0[["yr", "pick"]])
    ga = (E_0.gP if S["how"] == "played" else E_0.gP + E_0.gS + E_0.gB).values.astype(float)
    rng = np.random.default_rng(seed)
    beats = 0
    for _ in range(n_shuf):
        rec_map = {}
        for k_, pts_arr, w_arr in groups:
            perm = rng.permutation(pts_arr)
            rec_map[k_] = float((perm * w_arr).sum() / w_arr.sum())
        rec = pd.Series(rec_map).reindex(key).values
        E_s = E_0.copy()
        E_s["pts_rec"] = np.where(np.isnan(rec), E_0.ppg.values, rec) * ga
        if score_E(E_s) <= obs_ll + 1e-12:
            beats += 1
    return base_ll, obs_ll, beats

for pos in ("QB", "TE"):
    S = F.SPEC[pos]
    j = S["rungs"].index(S["head"])
    R, W, cols = load_rookies(pos, min_yr=2011)
    y = (R.hit.values >= S["head"] - 1e-9).astype(int)
    yr = R.yr.values
    done = (R.y1.values >= S["head"] - 1e-9) if S["kind"] == "one" else np.zeros(len(R), bool)

    P_base, E0 = eval_rookies_final(R, W, S, cols["live"], 0.0, "loco")
    P_rec, _ = eval_rookies_final(R, W, S, cols["live"], 0.15, "loco")
    P_base_wf, _ = eval_rookies_final(R, W, S, cols["live"], 0.0, "wf")
    P_rec_wf, _ = eval_rookies_final(R, W, S, cols["live"], 0.15, "wf")
    P_R = eval_live_R(R, W, S, cols["live"], "loco")

    m = (E0.gP >= 2).values
    mR = m & ~np.isnan(P_R[:, j]) & (R.yr >= S["first"]).values
    open_m = m & ~done
    say(f"\n--- {pos} (2011-2023, n={m.sum()}, hits={y[m].sum()}, answer open n={open_m.sum()}, hits={y[open_m].sum()}) ---")
    def report(label, P, P_wf, ref=P_base, ref_wf=P_base_wf, mask=m):
        d = ll(y, P[:, j]) - ll(y, ref[:, j])
        w = mask & (yr >= 2016)
        dw = (ll(y, P_wf[:, j]) - ll(y, ref_wf[:, j]))[w]
        say(f"  {label:30s}: LL {ll(y,P[:,j])[mask].mean():.4f} | chg {d[mask].mean():+.4f} {ci90(d[mask],yr[mask])} | flip p={exact_flip(d[mask],yr[mask]):.3f} | WF {dw.mean():+.4f} | no3 {np.sort(d[mask])[3:].mean():+.4f} | open {d[mask&~done].mean():+.4f} | AUC {auc(y[mask],P[mask,j]):.3f}")

    say(f"  {'Base (live odds, lam=0)':30s}: LL {ll(y,P_base[:,j])[m].mean():.4f} | AUC {auc(y[m],P_base[m,j]):.3f}")
    say(f"  {'Live page R (yr>={})'.format(S['first']):30s}: LL {ll(y,P_R[:,j])[mR].mean():.4f} | AUC {auc(y[mR],P_R[mR,j]):.3f}")
    report("lam=0.15 vs lab base (lam=0)", P_rec, P_rec_wf)
    report("lam=0.15 vs live R", P_rec, P_rec_wf, ref=P_R, ref_wf=P_base_wf, mask=mR)

    if pos == "QB":
        P_cmp, _ = eval_rookies_final(R, W, S, cols["cmp"], 0.0, "loco")
        P_cmp_wf, _ = eval_rookies_final(R, W, S, cols["cmp"], 0.0, "wf")
        P_stk, _ = eval_rookies_final(R, W, S, cols["cmp"], 0.15, "loco")
        P_stk_wf, _ = eval_rookies_final(R, W, S, cols["cmp"], 0.15, "wf")
        report("cmp+lst prior only (lam=0)", P_cmp, P_cmp_wf)
        report("stacked (cmp+lst + lam=0.15)", P_stk, P_stk_wf)
        report("stacked vs live R", P_stk, P_stk_wf, ref=P_R, ref_wf=P_base_wf, mask=mR)

    # All 6 rungs diff (lam=0.15 vs lam=0)
    rungs_str = " ".join(f"{g}:{(ll((R.hit.values>=g-1e-9).astype(int),P_rec[:,i])-ll((R.hit.values>=g-1e-9).astype(int),P_base[:,i]))[m].mean():+.4f}" for i, g in enumerate(S["rungs"]))
    say(f"  All 6 rungs (lam=0.15 vs 0): {rungs_str}")

    # Own-game-order shuffle (200 trials)
    bl, ol, beats = shuffle_game_order_test(R, W, S, cols["live"], lam=0.15, n_shuf=200, seed=7)
    say(f"  OWN-GAME-ORDER SHUFFLE (200 trials, live prior): base {bl:.4f}, obs {ol:.4f} ({ol-bl:+.4f}) | random order beat obs: {beats}/200 (p={beats/200:.3f})")

    # Older classes check (2005-2010)
    R_old, W_old, cols_old = load_rookies(pos, min_yr=2005)
    R_o = R_old[R_old.yr < 2011].copy()
    R_a = R_old[R_old.yr >= 2011].copy()
    if len(R_o) > 0:
        E0_all = F.after(R_old, W_old, F.FINAL, {**S, "lam": 0.0})
        E15_all = F.after(R_old, W_old, F.FINAL, {**S, "lam": 0.15})
        yo = (R_o.hit.values >= S["head"] - 1e-9).astype(int)
        mo = (E0_all[E0_all.yr < 2011].gP >= 2).values
        if mo.sum() > 0 and yo[mo].sum() > 0:
            def ood_score(E_all, cset, lam):
                ya = (R_a.hit.values >= S["head"] - 1e-9).astype(int)
                pa = nested_prior(R_a, cset, S["head"], np.unique(R_a.yr.values))
                po = F.lgt(fit_logit(R_a[cset].values.astype(float), ya, R_o[cset].values.astype(float), 0.3))
                T = E_all[E_all.yr >= 2011].assign(prior=pa)
                Q = E_all[E_all.yr < 2011].assign(prior=po)
                return F.paths({**S, "lam": lam}, ("main",))(T, Q)["main"][:, j]
            p0o = ood_score(E0_all, cols_old["live"], 0.0)
            p15o = ood_score(E15_all, cols_old["live"], 0.15)
            say(f"  2005-2010 out-of-era (n={mo.sum()}, hits={yo[mo].sum()}): lam=0 {ll(yo,p0o)[mo].mean():.4f} | lam=0.15 {ll(yo,p15o)[mo].mean():.4f} (chg {(ll(yo,p15o)-ll(yo,p0o))[mo].mean():+.4f})")
            if pos == "QB":
                pc0o = ood_score(E0_all, cols_old["cmp"], 0.0)
                pc15o = ood_score(E15_all, cols_old["cmp"], 0.15)
                say(f"  2005-2010 QB cmp+lst (n={mo.sum()}, hits={yo[mo].sum()}): prior only chg {(ll(yo,pc0o)-ll(yo,p0o))[mo].mean():+.4f} | stacked chg {(ll(yo,pc15o)-ll(yo,p0o))[mo].mean():+.4f}")
        else:
            say(f"  2005-2010 out-of-era: skipped (n={mo.sum()}, hits={yo[mo].sum()})")

# ==============================================================================
# PART 3: DATA INTEGRITY & LOCK CHECK
# ==============================================================================
say("\n==========================================================================")
say("PART 3: DATA INTEGRITY & LOCK CHECK")
say("==========================================================================")
lock_path = os.path.join(RV2, "locked_2024_2026.csv")
sha_path = os.path.join(RV2, "locked.sha256")
exp_sha = open(sha_path).read().split()[0]
got_sha = hashlib.sha256(open(lock_path, "rb").read()).hexdigest()
assert exp_sha == got_sha, f"LOCK MISMATCH: {exp_sha} vs {got_sha}"
say(f"  locked_2024_2026.csv SHA-256 matches: {got_sha[:12]}")

pb = json.load(open(os.path.join(ROOT, "data", "prospects-beta.json")))
assert 2024 in pb["held"], pb["held"]
for pos, v in pb["pos"].items():
    yrs = {r[v["fields"].index("yr")] for r in v["rows"]}
    assert 2024 not in yrs, (pos, "2024 leaked into prospects-beta.json")
say(f"  prospects-beta.json: 2024 excluded on all 4 positions ({pb['board']})")

rb = json.load(open(os.path.join(ROOT, "data", "rookies-beta.json")))
assert 2024 in rb["held"], rb["held"]
for pos, v in rb["pos"].items():
    yrs = {r[v["fields"].index("yr")] for r in v["rows"]}
    assert 2024 not in yrs, (pos, "2024 leaked into rookies-beta.json")
    say(f"  rookies-beta.json {pos}: shows={v['shows']}, rows={len(v['rows'])}, auc={v['grade']['auc']}")

out_txt = os.path.join(ROOT, "scripts", "backtests", "staging_jan_checks.txt")
open(out_txt, "w").write("\n".join(OUT_LINES) + "\n")
say(f"\nSaved full output to {out_txt}")
