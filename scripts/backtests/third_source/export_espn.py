#!/usr/bin/env python3
"""The fitted number with ESPN in it, as scripts/proj/mix.py reads it (held: build_proj.ESPN_ON is off). Lab code: lab.py's own `season` form (J24), fit once on every season up to LAST, written as numbers,
then the page's own code checked against the fit on every row.
usage: as lab.py; python3 export_espn.py OUT.json [--jan]     without --jan: 2018-2025, a rehearsal, OUT anywhere but the repo's own model file. With it: 2018-2026, after J24's exam and the owner's yes, OUT = scripts/proj/mix_model_espn.json
Writes the model and nothing else; prints no squared error and reads no result but the training rows'."""
import hashlib, importlib.util, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, JAN = sys.argv[1], "--jan" in sys.argv; LIVE = os.path.abspath(os.path.join(HERE, "..", "..", "proj", "mix_model_espn.json"))
assert JAN or os.path.abspath(OUT) != LIVE, "a rehearsal doesn't write the page's own file"; assert not JAN or os.path.exists(os.path.join(HERE, "out", "jan.txt")), "J24's exam first"
sys.argv = ["lab.py", "--none"] + (["--jan"] if JAN else []); s_ = importlib.util.spec_from_file_location("j24", os.path.join(HERE, "lab.py")); J = importlib.util.module_from_spec(s_); s_.loader.exec_module(J); C = J.C
import numpy as np, pandas as pd            # noqa: E402,E401
from mixlib import basis                    # noqa: E402
m_ = importlib.util.spec_from_file_location("page_mix", os.path.join(HERE, "..", "..", "proj", "mix.py")); mix = importlib.util.module_from_spec(m_); m_.loader.exec_module(mix)      # this checkout's, not the lab copy's
r9 = lambda o: [r9(x) for x in o] if isinstance(o, list) else ({k: r9(v) for k, v in o.items()} if isinstance(o, dict) else (float(f"{o:.9g}") if isinstance(o, float) else o))
BLEND = {"QB": .6, "RB": .25, "WR": .3, "TE": .45}; TOL = 1e-6


def check(ok, what): print(("ok   " if ok else "FAIL ") + what); assert ok, what


G, F = J.rows(); G = J.mended(G); last = J.LAST; FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS + J.NEW; FH = FE + ["isQB", "isRB", "isWR"]; tc = G[G.season >= 2020]
print(J.stamp(__file__, "PLAN.md")); print(f"2018-{last}: {len(G)} player-games, {int(G.ecr.notna().sum())} with a rank, {int(G.has_es.sum())} with an ESPN number"); check(G.season.max() == last, f"the last season read is {last}")
G["ep"] = C.curve(tc, G); G["E"] = (G.inc + C.WE * (G.ep - G.inc)).fillna(G.inc); G["epgap"] = G.ep - G.sl; fit = C.Fit(G, FE, base="E"); cur, R, T = {}, {}, []
for p in C.POS:
    t = tc[(tc.position == p) & tc.ecr.notna()]; A = basis(t.ecr); cur[p] = [float(v) for v in np.linalg.solve(A.T @ A + 1e-3 * len(t) * np.diag([0, 1e-3, 1e-3, 1e-3]), A.T @ t.ppr)]
    ff, r = fit.R[p]; R[p] = dict(f=ff, med=[float(v) for v in r[0].statistics_], mu=[float(v) for v in r[1].mean_], sd=[float(v) for v in r[1].scale_], b=[float(v) for v in r[2].coef_], b0=float(r[2].intercept_))
for it in fit.h._predictors:
    n = it[0].nodes; leaf = n["is_leaf"].astype(bool); T.append([[int(-1 if l else f) for l, f in zip(leaf, n["feature_idx"])], [float(0 if l else v) for l, v in zip(leaf, n["num_threshold"])], [int(v) for v in n["missing_go_to_left"]], [int(v) for v in n["left"]], [int(v) for v in n["right"]], r9([float(v if l else 0) for l, v in zip(leaf, n["value"])])])
M = dict(what="scripts/proj/mix.py with team context, the expert consensus ranks and ESPN's weekly points. Written by scripts/backtests/third_source/export_espn.py; don't edit by hand.", form="consensus + team context + ESPN (third_source PLAN.md, J24)", trained=[2018, last], rows=len(G), consensus_from=2020,
         we=C.WE, features=FH, curve=cur, ridge=r9(R), trees=T, trees_base=float(np.ravel(fit.h._baseline_prediction)[0]))
json.dump(M, open(OUT, "w"), separators=(",", ":")); print(f"wrote {os.path.basename(OUT)}: {os.path.getsize(OUT) // 1024} KB, sha256 {hashlib.sha256(open(OUT, 'rb').read()).hexdigest()[:16]}, {len(FH)} inputs, {len(T)} trees")
m = mix.load_model(OUT); check(m is not None, "the page's loader takes the file"); ref = fit(G).values; g = np.abs(ref - mix.correction(m, G)).max(); check(g < TOL, f"the correction, page's code against the fit, {len(G)} rows: largest gap {g:.1e}")
want = (G.E + np.where(G.has_ours > 0, ref, 0)).clip(lower=0); got = pd.Series(np.nan, index=G.index); none = got.copy()
for _, q in G[G.season == last].groupby("week"):      # a week at a time, from what the morning build hands it: Sleeper's lines, our inputs, the ranks, ESPN's points
    q = q.assign(sleeper_id=q.sid.astype(str)); lines = q.set_index("sleeper_id")[["position", "sl"] + C.LINE].rename(columns={"position": "pos"}).assign(team="").to_dict("index"); test = q[q.has_ours > 0].assign(proj=lambda d: d.oursf)[["sleeper_id", "position", "proj"] + [c for c in FH if c not in mix.OWN]]
    ranks = {s: (float(e), float(d) if pd.notna(d) else np.nan) for s, e, d in zip(q.sleeper_id, q.ecr, q.ecr_sd) if pd.notna(e)}; es = {s: float(v) for s, v in zip(q.sleeper_id, q.es_raw) if pd.notna(v)}
    for to, e in ((got, es), (none, {})): to[q.index] = mix.shown(test, lines, ranks, m, BLEND, e).set_index("sid").shown.reindex(q.sleeper_id).values
k = G.season == last; g = np.abs(got - want)[k]; check(got[k].notna().all() and g.max() < TOL, f"the shown number a week at a time, {last}, {int(k.sum())} rows: largest gap {g.max():.1e}"); d = np.abs(got - none)[k]; check(d.max() > .1, f"ESPN's points are read: without them a number moves {d.mean():.2f} on average, {d.max():.1f} at most")
