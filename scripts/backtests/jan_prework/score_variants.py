#!/usr/bin/env python3
"""January pre-work, step 2 (shadow): score lab_variants.py's dumps against "base" (the builder unchanged).

Rows: every QB / RB / WR / TE player-week both dumps projected (same rows: the patches don't change who is projected).
Ours: the variant's own projection, scored 2022-2026 (2026 through Week 14). The shown number: the blend, Sleeper's
archived projection + BLEND x (ours - Sleeper), 2022-2025, on rows Sleeper projected.
Bar (PLAN.md, Stage 2.5's): pass only if all hold: the paired week-cluster bootstrap range of the MAE difference
(variant - base; 3,000 resamples, 90%, Bonferroni k = the variants scored) is below 0 on ours; better in 4 of 5 seasons;
Spearman within week not worse on the full sample; the blend's MAE on 2022-2025 not worse (full-sample difference
<= 0). A variant that moves no prediction by more than 0.1 is degenerate, not a pass.
usage: python3 -I score_variants.py REPO DUMP_DIR IDS_CSV OUT_FILE
"""
import ast, glob, os, re, sys
import numpy as np, pandas as pd

REPO, DUMP, IDS, OUT = sys.argv[1:5]
PREFIX = sys.argv[5].split(",") if len(sys.argv) > 5 else None   # score one family (name prefixes); k = that family's count
rng = np.random.default_rng(47); NB = 3000; SCORE = [2022, 2023, 2024, 2025, 2026]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
key = ["player_id", "season", "week"]
B = pd.read_pickle(os.path.join(DUMP, "base.pkl"))[key + ["position", "ppr", "proj"]]
B = B[B.season.isin(SCORE) & B.ppr.notna()]
ids = pd.read_csv(IDS, low_memory=False)
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])
B["sid"] = B.player_id.map(g2s)
B = B.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
names = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DUMP, "*.pkl")) if not f.endswith("base.pkl"))
if PREFIX: names = [n for n in names if any(n.startswith(x) for x in PREFIX)]
K = len(names); a = 0.10 / K
say(f"# January pre-work variants vs base, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"rows: {len(B)} player-weeks 2022-2026 (2026 through Week 14), out of sample, training from 2013; blend rows 2022-2025 "
    f"with Sleeper: {int((B.sl.notna() & (B.season <= 2025)).sum())}; Bonferroni k = {K} (range at {100 * (1 - a):.1f}%)")
base_mae = np.abs(B.proj - B.ppr).mean()
bm = B[B.sl.notna() & (B.season <= 2025)]
base_blend = np.abs(bm.sl + bm.position.map(BLEND) * (bm.proj - bm.sl) - bm.ppr).mean()
say(f"base: ours MAE {base_mae:.4f}; blend MAE {base_blend:.4f}")
def spear(df, col):
    return df.groupby(["season", "week"]).apply(lambda g: g[col].corr(g.ppr, method="spearman"), include_groups=False).mean()
rows = []
for nm in names:
    V = pd.read_pickle(os.path.join(DUMP, f"{nm}.pkl"))[key + ["proj"]].rename(columns={"proj": "v"})
    X = B.merge(V, on=key, how="inner")
    moved = int((np.abs(X.v - X.proj) > 0.1).sum())
    d = np.abs(X.v - X.ppr) - np.abs(X.proj - X.ppr)
    wk = X.season * 100 + X.week
    W = pd.DataFrame({"w": wk, "d": d}).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1)
    lo, hi = np.percentile(bs, 100 * a / 2), np.percentile(bs, 100 * (1 - a / 2))
    won = sum(d[X.season == S].mean() < 0 for S in SCORE)
    rho = spear(X, "v") - spear(X, "proj")
    xb = X[X.sl.notna() & (X.season <= 2025)]
    bl = (np.abs(xb.sl + xb.position.map(BLEND) * (xb.v - xb.sl) - xb.ppr) - np.abs(xb.sl + xb.position.map(BLEND) * (xb.proj - xb.sl) - xb.ppr)).mean()
    per = {p: d[X.position == p].mean() for p in ["QB", "RB", "WR", "TE"]}
    ok = moved > 0 and hi < 0 and won >= 4 and rho >= 0 and bl <= 0
    verdict = "PASS" if ok else ("degenerate" if moved == 0 else ("hurts" if lo > 0 else "no"))
    rows.append((nm, d.mean(), bs.mean(), lo, hi, won, rho, bl, per, moved, verdict))
say("\nvariant        MAE diff  (boot mean)  range                 seasons  Spearman  blend MAE   QB      RB      WR      TE     moved  verdict")
for nm, dm, bmn, lo, hi, won, rho, bl, per, moved, v in sorted(rows, key=lambda r: r[1]):
    say(f"{nm:<13} {dm:+.4f}   ({bmn:+.4f})   [{lo:+.4f}, {hi:+.4f}]   {won}/5    {rho:+.4f}  {bl:+.4f}   " +
        "  ".join(f"{per[p]:+.3f}" for p in ["QB", "RB", "WR", "TE"]) + f"  {moved:>6}  {v}")
say("\nMAE diff: variant minus base, full-sample point difference (bootstrap mean apart, rule 2); negative = better.")
open(OUT, "w").write("\n".join(lines) + "\n")
