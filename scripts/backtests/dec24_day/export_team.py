#!/usr/bin/env python3
"""Writes scripts/proj/mix_model_team.json (PLAN.md, part W: the frozen form on team_context.py's inputs, trained on 2018-2025, the fit 2026 was checked with) and tests/proj/fixtures/mix_team_parity.json,
then reads the model back through scripts/proj/mix.py and compares it with scikit-learn on every 2026 row. usage: SL=... REPO=... RAW_DIR=... LAB_DIR=... python3 export_team.py"""
from wk_lib import *
import hashlib, json
REPO = os.environ["REPO"]; sys.path.insert(0, os.path.join(REPO, "scripts/proj")); import mix, team_context as TC
G, F = rows(); A = pd.read_pickle(LAB + "/tc_rows.pkl"); G = G.drop(columns=NEW).merge(A, on=K3, how="left"); G = G[~((G.season == 2026) & (G.week > 15))].reset_index(drop=True); LAST = 2025
FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FH = FN + ["isQB", "isRB", "isWR"]; tr, te = G[G.season <= LAST], G[G.season == LAST + 1].copy(); fit = Fit(tr, FN); R = {}
for p in POS:
    ff, r = fit.R[p]; R[p] = dict(f=ff, med=[float(v) for v in r[0].statistics_], mu=[float(v) for v in r[1].mean_], sd=[float(v) for v in r[1].scale_], b=[float(v) for v in r[2].coef_], b0=float(r[2].intercept_))
T = []
for it in fit.h._predictors:
    n = it[0].nodes; leaf = n["is_leaf"].astype(bool)
    T.append([[int(-1 if l else f) for l, f in zip(leaf, n["feature_idx"])], [float(0 if l else v) for l, v in zip(leaf, n["num_threshold"])], [int(v) for v in n["missing_go_to_left"]], [int(v) for v in n["left"]], [int(v) for v in n["right"]], [float(v if l else 0) for l, v in zip(leaf, n["value"])]])
old = json.load(open(os.path.join(REPO, "scripts/proj/mix_model.json"))); r9 = lambda o: [r9(x) for x in o] if isinstance(o, list) else ({k: r9(v) for k, v in o.items()} if isinstance(o, dict) else (float(f"{o:.9g}") if isinstance(o, float) else o))
# the trees' cut points stay at full precision: rounding one flips a player who sits exactly on it
M = dict(what="scripts/proj/mix.py with team context (team_context.py): the shown projection since Dec 24 2026. Written by scripts/backtests/dec24_day/export_team.py; don't edit by hand.", form="team context (dec24_day PLAN.md part W, frozen Dec 24 2026)", trained=[2018, LAST], rows=len(tr),
         features=FH, ridge=r9(R), trees=[[*t[:5], r9(t[5])] for t in T], trees_base=float(np.ravel(fit.h._baseline_prediction)[0]), we=old["we"], curve=old["curve"])
f = os.path.join(REPO, "scripts/proj/mix_model_team.json"); json.dump(M, open(f, "w"), separators=(",", ":")); print(f, os.path.getsize(f) // 1024, "KB sha256", hashlib.sha256(open(f, "rb").read()).hexdigest()[:16], "| trained on", len(tr), "rows,", len(FH), "inputs")
m = mix.load_model(f); ref = fit(te).values; mine = mix.correction(m, te); print("module against scikit-learn on", len(te), "rows of 2026: largest gap", float(np.abs(ref - mine).max()))
s = pd.concat([g.sample(16, random_state=3) for _, g in te[te.has_ours > 0].groupby("position")]); b = s.assign(**{c: np.nan for c in TC.MATES}); cv = lambda v: None if pd.isna(v) else float(v)
rows_ = [dict(position=a.position, x={c: cv(a[c]) for c in FH}, correction=float(c1), correction_no_rosters=float(c2)) for (_, a), c1, c2 in zip(s.iterrows(), fit(s), fit(b))]
g = os.path.join(REPO, "tests/proj/fixtures/mix_team_parity.json"); json.dump(dict(what="64 player-games of 2026 (no names) with the correction scikit-learn's own fitted objects give, with the roster inputs and with them blank (export_team.py)", rows=rows_), open(g, "w"), separators=(",", ":")); print(g, len(rows_), "rows")
