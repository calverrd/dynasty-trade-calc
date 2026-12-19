#!/usr/bin/env python3
"""J6 (report only; the owner decides): the blend weight w (page number = Sleeper + w x (ours - Sleeper); NUMBERS N6)
on the clean 2022-2025 Sleeper archive, QB first, the other positions beside it.

Ours: lab_variants.py's base dump, the live recipe walk-forward (trained from 2013, N1). Sleeper: data/archive/
sleeper-proj-<season>.csv.gz, re-scored at our PPR: a QB's archived pts_ppr counts an interception -1, ours -2, so
the QB side is pts_ppr - pass_int (NOTES R30-02; the archive carries pass_int since the Dec 11 rerun). Rows: every
player-week with both numbers and a box score. For each w on a 0.05 grid: MAE and squared error, pooled and by season;
the best w; a season-cluster bootstrap of the best w (3,000); and the shipped w's MAE gap to the best.
usage: python3 -I j6_blend_weight.py REPO BASE_PKL IDS_CSV OUT_FILE
"""
import ast, glob, os, re, sys
import numpy as np, pandas as pd

REPO, BASE, IDS, OUT = sys.argv[1:5]
GRID = np.round(np.arange(0, 1.0001, 0.05), 2); NB = 3000; rng = np.random.default_rng(6)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
D = pd.read_pickle(BASE); D = D[D.season.between(2022, 2025) & D.ppr.notna() & D.proj.notna()].copy()
ids = pd.read_csv(IDS, low_memory=False)
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
A = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
               for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
A = A[A.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])
A["sl"] = np.where(A.pos == "QB", A.pts_ppr - A.pass_int.fillna(0), A.pts_ppr)
D["sid"] = D.player_id.map(g2s)
D = D.merge(A[["season", "week", "sleeper_id", "sl"]].rename(columns={"sleeper_id": "sid"}), on=["season", "week", "sid"], how="inner")
say(f"# J6 blend weight, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (report only)")
say(f"rows: {len(D)} player-weeks 2022-2025 with ours (walk-forward, trained from 2013) and Sleeper's archived number: {D.position.value_counts().to_dict()}")
say(f"shipped BLEND: {BLEND}")

def curve(X):
    return np.array([np.abs(X.sl + w * (X.proj - X.sl) - X.ppr).mean() for w in GRID]), np.array([((X.sl + w * (X.proj - X.sl) - X.ppr) ** 2).mean() for w in GRID])
for pos in ["QB", "RB", "WR", "TE"]:
    X = D[D.position == pos]; mae, mse = curve(X); w0 = BLEND[pos]; i0 = int(np.argmin(np.abs(GRID - w0)))
    say(f"\n## {pos}: {len(X)} rows; shipped w {w0}")
    say(f"  best w by MAE {GRID[mae.argmin()]:.2f} (MAE {mae.min():.4f}; shipped {mae[i0]:.4f}, gap {mae[i0] - mae.min():+.4f}); by squared error {GRID[mse.argmin()]:.2f}")
    say(f"  ours alone (w 1) MAE {mae[-1]:.4f}; Sleeper alone (w 0) {mae[0]:.4f}")
    per = {int(s): float(GRID[curve(X[X.season == s])[0].argmin()]) for s in sorted(X.season.unique())}
    say(f"  best w by season (MAE): {per}")
    S = sorted(X.season.unique()); G = {s: X[X.season == s] for s in S}
    sums = {s: np.array([np.abs(g.sl + w * (g.proj - g.sl) - g.ppr).sum() for w in GRID]) for s, g in G.items()}; cnt = {s: len(g) for s, g in G.items()}
    bw = []
    for _ in range(NB):
        pick = rng.choice(S, len(S)); tot = sum(sums[s] for s in pick) / sum(cnt[s] for s in pick); bw.append(GRID[tot.argmin()])
    lo, hi = np.percentile(bw, [5, 95])
    say(f"  best w, season bootstrap 90%: {lo:.2f} to {hi:.2f}; shipped {'inside' if lo - 1e-9 <= w0 <= hi + 1e-9 else 'OUTSIDE'} the range")
say("\n## Where I'd look hardest for my own error")
say("- Four seasons: the bootstrap resamples whole seasons, so its range is rough; the by-season best w is the plainer read.")
say("- Ours here is the lab's walk-forward copy of the live recipe; the 2026 live numbers (projlog) aren't in it.")
say("- The QB re-scoring assumes Sleeper's archived pts_ppr used -1 an interception for every QB row; pass_int is stored per row.")
open(OUT, "w").write("\n".join(lines) + "\n")
