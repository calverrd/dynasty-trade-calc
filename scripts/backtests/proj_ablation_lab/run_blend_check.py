#!/usr/bin/env python3
"""Stage 2.5 winners on the number the page shows (Gemini, Dec 17-18): each variant's walk-forward prediction from
run_ablations.py (its ablation_preds.pkl, with row keys) put into the page's blend, Sleeper's archived projection +
BLEND[pos] x (ours - Sleeper), ours alone where Sleeper has none (build_proj.py BLEND, read from the live script;
blend_groups.py L18-41). Scored 2022-2025, the archive's seasons. Same scoring as run_ablations.py (PLAN "Scoring"),
seasons won 3 of 4 (Stage 1's two-thirds, rounded up, as the range lab's blend rerun).
usage: python3 -I run_blend_check.py REPO PREDS_PKL IDS_CSV OUT_TXT [variant,...]
"""
import ast, glob, os, re, sys
import numpy as np, pandas as pd
REPO, PK, IDS, OUT = sys.argv[1:5]; ONLY = sys.argv[5].split(",") if len(sys.argv) > 5 else None
rng = np.random.default_rng(41); NB = 3000; WIN = 3; POS = ["QB", "RB", "WR", "TE"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
X = pd.read_pickle(PK)
ids = pd.read_csv(IDS, low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
g2s = dict(zip(ids.gsis_id.astype(str), ids.sleeper_id.astype(int).astype(str)))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(POS)].drop_duplicates(["season", "week", "sleeper_id"])
X["sid"] = X.player_id.astype(str).map(g2s)
X = X.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
X = X[X.season.isin(SA.season.unique())].reset_index(drop=True)
VARS = [c for c in X.columns if c not in ("player_id", "season", "week", "position", "ppr", "sid", "sl") and (ONLY is None or c in ONLY or c == "base")]
w = X.position.map(BLEND).values; sl = X.sl.values; y = X.ppr.values; wk = (X.season * 100 + X.week).values
def shown(v): return np.where(np.isnan(sl), X[v].values, sl + w * (X[v].values - sl))
B = {v: shown(v) for v in VARS}
K = len(VARS) - 1; alpha = 0.10 / K
def spear(p, m):
    d = pd.DataFrame(dict(w=wk[m], p=p[m], y=y[m])); return d.groupby("w").apply(lambda g: g.p.rank().corr(g.y.rank())).mean()
say(f"# Stage 2.5 winners on the shown (blended) number. Scored {X.season.min()}-{X.season.max()}, {len(X)} player-weeks "
    f"({np.isfinite(sl).mean():.1%} with a Sleeper projection), {len(set(wk))} season-weeks; train from {PK.split('/')[-2]}. "
    f"BLEND {BLEND}. Bonferroni k = {K} (range at {100 * (1 - alpha):.2f}%); seasons won {WIN} of 4.")
eb = np.abs(y - B["base"])
say(f"archive check: base blend MAE on rows Sleeper projected {np.abs(y - B['base'])[np.isfinite(sl)].mean():.3f} (the 2013-start frame; "
    "blend_groups.py printed 4.586 from its own 2020-start frame)")
for p in POS + ["ALL"]:
    m = np.ones(len(X), bool) if p == "ALL" else (X.position == p).values
    say(f"\n## {p}  (base, shown number: MAE {eb[m].mean():.3f}, rank {spear(B['base'], m):.3f})")
    rows = []
    for v in VARS:
        if v == "base": continue
        e = np.abs(y - B[v]); d = (e - eb)[m]
        W_ = pd.DataFrame(dict(w=wk[m], d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
        ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1)
        lo, hi = np.percentile(bs, 50 * alpha), np.percentile(bs, 100 - 50 * alpha)
        won = int((pd.Series(d).groupby(X.season.values[m]).mean() < 0).sum()); rk = spear(B[v], m) - spear(B["base"], m)
        ours_d = (np.abs(y - X[v].values) - np.abs(y - X["base"].values))[m].mean()
        verdict = "PASS" if hi < 0 and won >= WIN and rk >= 0 else "hurts" if lo > 0 else "noise"
        rows.append((d.mean(), f"  {v:20} Δ{d.mean():+.4f} (boot {bs.mean():+.4f} [{lo:+.4f},{hi:+.4f}]) {won}/4 rank {rk:+.4f} | ours alone Δ{ours_d:+.4f} | {verdict}"))
    for _, r in sorted(rows): say(r)
open(OUT, "w").write("\n".join(lines) + "\n")
