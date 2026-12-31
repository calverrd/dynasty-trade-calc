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
K, NB, LEVEL = 2, 3000, 0.90                   # Bonferroni k (a vs status-only, b vs a; amended after Fable), draws, level
N0 = 10.0                                      # PLAN variant c: player-history shrink (hand-set, no source, one value)
C_REG = 1.0                                    # logistic regularization, sklearn default, unchanged for every variant
CAL_TOL, CAL_MIN = 0.05, 200                   # PLAN amendment: the Questionable-DNP cell within ±0.05 with 200+ rows (hand-set, no source)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(20)

# ---------------------------------------------------------------- rows and label
I = pd.read_csv(os.path.join(WD, "inj_rows.csv.gz")); R = pd.read_csv(os.path.join(WD, "roster_rows.csv.gz"))
I = I.drop_duplicates(["season", "week", "gsis_id"])
# (Amendment 3, Dec 28 2026) run before Week 18: 2026 Weeks 16-18 are cut from the inputs by hand and stay unseen. Stop if any is here.
CUT = int(os.environ.get("ACTIVE_LAST_WEEK_2026", "15"))
last26 = max([int(x[x.season == 2026].week.max()) for x in (I, R) if (x.season == 2026).any()], default=0)
say(f"2026 rows end at Week {last26} (Amendment 3: nothing past Week {CUT} may be read)"); assert last26 <= CUT, "2026 rows past the cut are in the inputs"
I = I.merge(R[["season", "week", "gsis_id", "status"]], on=["season", "week", "gsis_id"], how="left")
say(f"injury-report rows {len(I)} ({I.season.min()}-{I.season.max()}); game-day roster status: " + ", ".join(f"{k} {v}" for k, v in I.status.fillna("missing").value_counts().items()))
miss_wk = sorted({(s, w) for (s, w), g in I.groupby(["season", "week"]) if g.status.isna().all()})
if miss_wk: say(f"weeks with no roster file rows, skipped (not scored as inactive): {miss_wk}")
# (Dec 20, amended) label = played an offensive snap. The roster's ACT was wrong for 77 of 79 Out players it marked
# active; snap counts agree with INA / RES every time. Rows need a roster status for the week (the team's file exists).
SNP = pd.read_csv(os.path.join(WD, "snap_rows.csv.gz"))
I = I[I.status.isin(["ACT", "INA", "RES"])].merge(SNP, on=["season", "week", "gsis_id"], how="left")
I["y"] = (I.offense_snaps.fillna(0) > 0).astype(int)
assert not ((SNP.season == 2026) & (SNP.week > CUT)).any(), "2026 snap rows past the cut are in the inputs"
_ids = set(SNP.gsis_id); _q = I[I.report_status == "Questionable"]
say(f"Questionable rows whose player never appears in the snap file (no id link, read as inactive): {(~_q.gsis_id.isin(_ids)).mean():.1%} of {len(_q)}; of those, roster ACT {(_q[~_q.gsis_id.isin(_ids)].status == 'ACT').mean():.0%}")
say(f"label: played an offensive snap; roster ACT with no snap {int(((I.status == 'ACT') & (I.y == 0)).sum())}, INA / RES with a snap {int(((I.status != 'ACT') & (I.y == 1)).sum())}")
out_act = I[I.report_status == "Out"].y.mean(); say(f"label check: Out rows that played a snap {out_act:.2%} (must be under 1%)")
assert out_act < 0.01, "label check failed: Out players show as active"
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
I["gsis_id"] = I.gsis_id.astype(object); D["player_id"] = D.player_id.astype(object)   # (Dec 28) the csv reads ids as strings and the frame holds objects: merge_asof wants one type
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
       "b) a + role + games missed + body part": (["st_pr", "position", "prev", "inj"], ["role", "role_missing"])}   # c (history) dropped: Fable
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
    tr, te = I[(I.season < S) & (I.st == "Questionable")].copy(), I[(I.season == S) & (I.st == "Questionable")].copy()   # amendment: Questionable rows only
    assert not set(tr.index) & set(te.index) and (tr.season < S).all(), "walk-forward"
    P.loc[te.index, "base"] = tr.y.mean()   # status-only: every Questionable row gets the training rate
    for nm, (cats, nums) in VAR.items():
        P.loc[te.index, nm] = fit_pred(tr, te, cats, nums)[0]
    say(f"scored {S}: {len(te)} rows (trained on {tr.season.min()}-{S - 1}, {len(tr)} rows)")

# ---------------------------------------------------------------- self-tests (rule 4)
T = I.loc[P.dropna().index].copy(); T[P.columns] = P.loc[T.index]
inj = I.iloc[:1].copy(); inj["pr"] = "None"; inj["inj"] = "unknown-part"; inj["st_pr"] = inj.st + "|None"
cats, nums = VAR["b) a + role + games missed + body part"]
p_inj = fit_pred(I[(I.season < seasons[0]) & (I.st == "Questionable")], inj, cats, nums)[0]
assert np.isfinite(p_inj).all(), "injected row with no practice status / unknown body part"
q = T[T.st == "Questionable"]
for nm in VAR:
    moved = (np.abs(q[nm] - q.base) >= 0.02).mean(); assert moved >= 0.05, f"degenerate: {nm} moved {moved:.1%} of Questionable rows"
say(f"self-tests: walk-forward, injected row ({p_inj[0]:.2f}), every variant moves Questionable rows — passed")

# ---------------------------------------------------------------- scoring
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-6, 1 - 1e-6)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1 - 1e-6)))
def boot(d, wk):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = (1 - LEVEL) / K
    return np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2])
def cell_cal(X, col):
    """(amended) calibration by status x practice cell: shown vs actual active rate; the gate is the Questionable-DNP cell"""
    g = X.groupby("pr").agg(p=(col, "mean"), y=("y", "mean"), n=("y", "size"))
    dnp = g.loc["DNP"] if "DNP" in g.index else None
    return g, (abs(dnp.y - dnp.p) if dnp is not None and dnp.n >= CAL_MIN else np.nan), (int(dnp.n) if dnp is not None else 0)
X = T[T.st == "Questionable"]; y = X.y.values; wk = (X.season * 100 + X.week).values
say(f"\n## Questionable (fit and scored on Questionable rows only): {len(X)} rows, {X.season.min()}-{X.season.max()} ({X.season.nunique()} seasons), active {y.mean():.1%}")
names = list(VAR); ref = {names[0]: "base", names[1]: names[0]}   # amended: a vs status-only, then b vs a
res = {}
for nm in names:
    e = ll(X[nm].values, y); e0 = ll(X[ref[nm]].values, y); d = e - e0; lo, hi = boot(d, wk)
    by = pd.Series(d).groupby(X.season.values).mean(); won = int((by < 0).sum())
    g, cm, nd = cell_cal(X, nm)
    say(f"  {nm:42} vs {ref[nm] if ref[nm] != 'base' else 'status-only'}: log loss {e.mean():.4f} Δ{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(by)}; "
        f"Brier {((X[nm] - y) ** 2).mean():.4f}; Questionable-DNP cell miss {cm:.3f} (n {nd})")
    say("     by practice status (shown / actual, n): " + ", ".join(f"{k} {r.p:.0%}/{r.y:.0%} ({int(r.n)})" for k, r in g.iterrows()))
    res[nm] = dict(hi=hi, won=won, n=len(by), cal=cm)
say(f"\n## pass rule (PLAN.md amendments): log loss range below 0 vs its reference, better in 5+ of 7 seasons, Questionable-DNP cell within ±{CAL_TOL} with {CAL_MIN}+ rows")
need = 5 if not SMOKE else 1; winner = None
for nm, r in res.items():
    ok = r["hi"] < 0 and r["won"] >= min(need, r["n"]) and (r["cal"] <= CAL_TOL if r["cal"] == r["cal"] else False)
    say(f"  {nm:42} -> {'PASS' if ok else 'no'}")
    if ok and (nm == names[0] or winner == names[0]): winner = nm
say(f"  Stage A winner: {winner or 'none (Stage B does not run)'}")
q = T[T.st == "Questionable"]
say("\nQuestionable, by final practice status (shown with variant b / actual active rate): " + "; ".join(
    f"{k} n {len(g)} {g['b) a + role + games missed + body part'].mean():.0%} / {g.y.mean():.0%}" for k, g in q.groupby("pr")))
# (Amendment 3) report only: by part of the season. The owner's use is Weeks 17-18; 2026 here stops at Week 15
q = q.assign(band=pd.cut(q.week, [0, 6, 12, 18], labels=["Weeks 1-6", "Weeks 7-12", "Weeks 13-18"]))
say("\nQuestionable, by part of the season (report only; shown a / shown b / actual, n):")
for (bd, pr), g in q.groupby(["band", "pr"], observed=True):
    say(f"  {bd:12} {pr:5} {g[names[0]].mean():.0%} / {g[names[1]].mean():.0%} / {g.y.mean():.0%}  (n {len(g)})")
say("  late weeks only, 16-18, 2020-2025: " + "; ".join(f"{pr} n {len(g)} shown a {g[names[0]].mean():.0%} actual {g.y.mean():.0%}" for pr, g in q[q.week >= 16].groupby("pr")))
# (Dec 28, added AFTER the first scored run was read: a breakdown of the same scored rows, report only, nothing fit or chosen) by his role.
# The label is "played an offensive snap", so a deep backup who dressed and never got on the field counts as inactive; a manager asks about starters.
# Bands of his recent snap share (snap_ew): 60%+ a starter, 30-60% a part-timer, under 30% a backup. Report bands only: no number on the site reads them.
q = q.assign(roleband=np.where(q.role_missing > 0, "no recent game", np.where(q.snap_ew >= .6, "starter (60%+ of snaps)", np.where(q.snap_ew >= .3, "part-time (30-60%)", "backup (under 30%)"))))
say("\nQuestionable, by role and last practice status (report only, added after the run; shown b / actual, n):")
for (rb, pr), g in q[q.pr != "None"].groupby(["roleband", "pr"]):
    say(f"  {rb:24} {pr:4} {g[names[1]].mean():.0%} / {g.y.mean():.0%}  (n {len(g)})")
say("  starters by position (actual, n): " + "; ".join(f"{po} {pr} {g.y.mean():.0%} ({len(g)})" for (po, pr), g in q[(q.roleband.str.startswith("starter")) & (q.pr != "None")].groupby(["position", "pr"])))
T = T.assign(snap_ew=I.loc[T.index, "snap_ew"])
T[["season", "week", "gsis_id", "full_name", "position", "st", "pr", "snap_ew", "y", "base"] + list(VAR)].to_csv(os.path.join(OUTD, "p_active.csv.gz" if not SMOKE else "p_active_smoke.csv.gz"), index=False)
open(os.path.join(OUTD, "active_odds_out.txt" if not SMOKE else "active_odds_smoke.txt"), "w").write("\n".join(lines) + "\n")
