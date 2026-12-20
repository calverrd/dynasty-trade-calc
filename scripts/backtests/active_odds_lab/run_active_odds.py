#!/usr/bin/env python3
"""Active-odds lab, Stage A (PLAN.md): the chance an injury-listed QB / RB / WR / TE is active on game day.
Walk-forward by season, scored 2020..LAST. usage:
  run_active_odds.py WORK_DIR FRAME_D_PKL LAST OUT_DIR          (WORK_DIR holds prep_inputs.py's two files)
  run_active_odds.py ... --smoke                                   (scores one season only, for a code check)"""
import os, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
WD, DPKL, LAST, OUTD = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; SMOKE = "--smoke" in sys.argv
os.makedirs(OUTD, exist_ok=True)
FIRST_TRAIN, FIRST_SCORE = 2019, 2020          # PLAN: 2019 is the first season with game-day INA statuses
K, NB, LEVEL = 3, 3000, 0.90                   # Bonferroni k (variants a-c), bootstrap draws, range level
N0 = 10.0                                      # PLAN variant c: player-history shrink (hand-set, no source, one value)
C_REG = 1.0                                    # logistic regularization, sklearn default, unchanged for every variant
CAL_TOL, CAL_MIN = 0.08, 50                    # PLAN pass rule: calibration miss per tenth with 50+ rows
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(20)

# ---------------------------------------------------------------- rows and label
I = pd.read_csv(os.path.join(WD, "inj_rows.csv.gz")); R = pd.read_csv(os.path.join(WD, "roster_rows.csv.gz"))
I = I.drop_duplicates(["season", "week", "gsis_id"])
I = I.merge(R[["season", "week", "gsis_id", "status"]], on=["season", "week", "gsis_id"], how="left")
say(f"injury-report rows {len(I)} ({I.season.min()}-{I.season.max()}); game-day roster status: " + ", ".join(f"{k} {v}" for k, v in I.status.fillna("missing").value_counts().items()))
miss_wk = sorted({(s, w) for (s, w), g in I.groupby(["season", "week"]) if g.status.isna().all()})
if miss_wk: say(f"weeks with no roster file rows, skipped (not scored as inactive): {miss_wk}")
I = I[I.status.isin(["ACT", "INA", "RES"])].copy(); I["y"] = (I.status == "ACT").astype(int)
I["st"] = I.report_status.fillna("None")
PR = {"Did Not Participate In Practice": "DNP", "Limited Participation in Practice": "LP", "Full Participation in Practice": "FP"}
I["pr"] = I.practice_status.map(PR).fillna("None")
BODY = ["knee", "ankle", "hamstring", "concussion", "shoulder", "foot", "groin", "illness", "hip", "calf", "back"]   # the 11 most common, plus other
def body(s):
    s = str(s).lower()
    return next((b for b in BODY if b in s), "other") if s not in ("nan", "") else "none"
I["inj"] = I.report_primary_injury.map(body)
# games missed earlier this season (INA / RES on game day, any reason), capped at 3
R = R.sort_values(["gsis_id", "season", "week"]); R["out"] = R.status.isin(["INA", "RES"]).astype(int)
R["prev"] = R.groupby(["gsis_id", "season"]).out.cumsum() - R.out
I = I.merge(R[["season", "week", "gsis_id", "prev"]], on=["season", "week", "gsis_id"], how="left"); I["prev"] = I.prev.fillna(0).clip(upper=3).astype(int).astype(str)
# role: snap share before his last played game, this season or last (frame rows are played games only)
D = pd.read_pickle(DPKL)[["player_id", "season", "week", "snap_ew"]].dropna().sort_values(["season", "week"])
D["t"] = D.season * 100 + D.week; I["t"] = I.season * 100 + I.week
I = I.sort_values("t"); D = D.sort_values("t")
I = pd.merge_asof(I, D[["player_id", "t", "snap_ew"]].rename(columns={"player_id": "gsis_id"}), on="t", by="gsis_id", allow_exact_matches=False)
I["role_missing"] = I.snap_ew.isna().astype(float)
say(f"role found for {1 - I.role_missing.mean():.0%} of rows; label rows {len(I)}, active rate {I.y.mean():.1%}; Questionable {(I.st == 'Questionable').sum()} rows, active {I[I.st == 'Questionable'].y.mean():.1%}")

# ---------------------------------------------------------------- features
def design(df, cols_cat, cols_num, levels=None):
    X = pd.get_dummies(df[cols_cat].astype(str), prefix=cols_cat, dtype=float)
    if levels is not None: X = X.reindex(columns=levels, fill_value=0.0)
    for c in cols_num: X[c] = df[c].values
    return X
I["st_pr"] = I.st + "|" + I.pr
if SMOKE:   # a code check before January: labels shuffled, so nothing printed is a result (the run is pre-registered)
    I["y"] = rng.permutation(I.y.values); say("SMOKE RUN: labels shuffled; no number below is a result")
VAR = {"a) status x practice + position": (["st_pr", "position"], []),
       "b) a + role + games missed + body part": (["st_pr", "position", "prev", "inj"], ["role", "role_missing"]),
       "c) b + player history": (["st_pr", "position", "prev", "inj"], ["role", "role_missing", "hist"])}
def fit_pred(tr, te, cats, nums):
    Xtr = design(tr, cats, nums); Xte = design(te, cats, nums, list(Xtr.columns))
    mu, sd = Xtr[nums].mean(), Xtr[nums].std().replace(0, 1)
    Xtr[nums] = (Xtr[nums] - mu) / sd; Xte[nums] = (Xte[nums] - mu) / sd
    m = LogisticRegression(C=C_REG, max_iter=3000).fit(Xtr.values, tr.y.values)
    return m.predict_proba(Xte.values)[:, 1], m
def history(tr_all, te, cats, nums):
    """player history: his shrunk mean of (y - p) over earlier report rows, p out of fold by season inside training"""
    oof = pd.Series(np.nan, tr_all.index)
    for s in tr_all.season.unique():
        a, b = tr_all[tr_all.season != s], tr_all[tr_all.season == s]
        if len(a) and len(b): oof[b.index] = fit_pred(a, b, cats, nums)[0]
    r = (tr_all.y - oof).groupby(tr_all.gsis_id).agg(["sum", "count"])
    h = (r["sum"] / (r["count"] + N0)).to_dict()
    return tr_all.gsis_id.map(h).fillna(0.0), te.gsis_id.map(h).fillna(0.0)

# ---------------------------------------------------------------- walk-forward
med = I.snap_ew.median(); I["role"] = I.snap_ew.fillna(med)
seasons = [s for s in range(FIRST_SCORE, LAST + 1) if s in set(I.season)]
if SMOKE: seasons = seasons[-1:]   # the last season asked for (LAST), labels shuffled
P = pd.DataFrame(index=I.index)
for S in seasons:
    tr, te = I[I.season < S].copy(), I[I.season == S].copy()
    assert not set(tr.index) & set(te.index) and (tr.season < S).all(), "walk-forward"
    base = tr.groupby("st").y.mean(); P.loc[te.index, "base"] = te.st.map(base).fillna(tr.y.mean()).values
    for nm, (cats, nums) in VAR.items():
        if "hist" in nums:
            h_tr, h_te = history(tr, te, cats, [n for n in nums if n != "hist"]); tr["hist"] = h_tr.values; te["hist"] = h_te.values
        P.loc[te.index, nm] = fit_pred(tr, te, cats, nums)[0]
    say(f"scored {S}: {len(te)} rows (trained on {tr.season.min()}-{S - 1}, {len(tr)} rows)")

# ---------------------------------------------------------------- self-tests (rule 4)
T = I.loc[P.dropna().index].copy(); T[P.columns] = P.loc[T.index]
inj = I.iloc[:1].copy(); inj["pr"] = "None"; inj["inj"] = "unknown-part"; inj["st_pr"] = inj.st + "|None"
cats, nums = VAR["b) a + role + games missed + body part"]
p_inj = fit_pred(I[I.season < (seasons[0])], inj, cats, nums)[0]
assert np.isfinite(p_inj).all(), "injected row with no practice status / unknown body part"
q = T[T.st == "Questionable"]
for nm in VAR:
    moved = (np.abs(q[nm] - q.base) >= 0.02).mean(); assert moved >= 0.05, f"degenerate: {nm} moved {moved:.1%} of Questionable rows"
if I[I.season < seasons[-1]].season.nunique() >= 2:   # history needs two training seasons to build out of fold
    hb = (np.abs(q["c) b + player history"] - q["b) a + role + games missed + body part"]) >= 0.02).mean(); assert hb >= 0.01, f"degenerate: history moved {hb:.1%}"
say(f"self-tests: walk-forward, injected row ({p_inj[0]:.2f}), every variant moves Questionable rows — passed")

# ---------------------------------------------------------------- scoring
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-6, 1 - 1e-6)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1 - 1e-6)))
def boot(d, wk):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = (1 - LEVEL) / K
    return np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2])
def calib(p, y):
    df = pd.DataFrame(dict(p=p, y=y)); df["b"] = pd.qcut(df.p.rank(method="first"), 10, labels=False)
    g = df.groupby("b").agg(p=("p", "mean"), y=("y", "mean"), n=("y", "size")); g = g[g.n >= CAL_MIN]
    return (g.y - g.p).abs().max() if len(g) else np.nan, g
res = {}
for lab, M in [("Questionable (primary)", T.st == "Questionable"), ("Doubtful", T.st == "Doubtful"), ("all report rows", T.st.notna())]:
    X = T[M]; y = X.y.values; wk = (X.season * 100 + X.week).values; e0 = ll(X.base.values, y)
    say(f"\n## {lab}: {len(X)} rows, {X.season.min()}-{X.season.max()} ({X.season.nunique()} seasons), active {y.mean():.1%}; baseline log loss {e0.mean():.4f}, Brier {((X.base - y) ** 2).mean():.4f}")
    for nm in VAR:
        e = ll(X[nm].values, y); d = e - e0; lo, hi = boot(d, wk); by = pd.Series(d).groupby(X.season.values).mean(); won = int((by < 0).sum())
        cm, _ = calib(X[nm].values, y)
        say(f"  {nm:42} log loss {e.mean():.4f} Δ{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(by)}; Brier {((X[nm] - y) ** 2).mean():.4f}; worst tenth miss {cm:.3f}")
        if lab.startswith("Questionable"): res[nm] = dict(hi=hi, won=won, n=len(by), cal=cm)
say("\n## pass rule (PLAN.md): Questionable log loss range below 0, better in 5+ of 7 seasons, calibration within ±0.08")
need = 5 if not SMOKE else 1
for nm, r in res.items():
    ok = r["hi"] < 0 and r["won"] >= min(need, r["n"]) and (r["cal"] <= CAL_TOL if r["cal"] == r["cal"] else False)
    say(f"  {nm:42} -> {'PASS' if ok else 'no'}")
q = T[T.st == "Questionable"]
say("\nQuestionable, by final practice status (shown with variant b / actual active rate): " + "; ".join(
    f"{k} n {len(g)} {g['b) a + role + games missed + body part'].mean():.0%} / {g.y.mean():.0%}" for k, g in q.groupby("pr")))
T[["season", "week", "gsis_id", "full_name", "position", "st", "pr", "y", "base"] + list(VAR)].to_csv(os.path.join(OUTD, "p_active.csv.gz" if not SMOKE else "p_active_smoke.csv.gz"), index=False)
open(os.path.join(OUTD, "active_odds_out.txt" if not SMOKE else "active_odds_smoke.txt"), "w").write("\n".join(lines) + "\n")
