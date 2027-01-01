#!/usr/bin/env python3
"""WR EPA input on the all-FBS pool (JANUARY_SPEC.md step 1; label-free: no NFL outcome is read).
- Pool: every FBS player-season with 30+ targets, any position. The usage files have no positions before 2014;
  from 2014 the pool is about 78% WR, 10-15% TE and 8-12% RB in every season.
- n0: EPA per target's year-to-year repeatability, same player (ESPN id), consecutive seasons, 30+ targets both
  years. Method of moments: r = corr(t, t+1) at the pair's harmonic-mean targets T; n0 = T (1 - r) / r.
- Shrunk value: mean_s + (ept - mean_s) * tg / (tg + n0), toward that season's pool mean.
- Percentile of the shrunk value within the season's pool.
usage: build_epa_input.py FBS_USAGE_CSV OUT_DIR   -> OUT_DIR/epa_input_fbs.csv.gz, OUT_DIR/epa_input_fbs.txt"""
import os, sys, hashlib, numpy as np, pandas as pd
SRC, OUTD = sys.argv[1:3]; os.makedirs(OUTD, exist_ok=True)
MIN_TG = 30   # the test 4 gate, unchanged
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
say(f"source {os.path.basename(SRC)} sha256 {hashlib.sha256(open(SRC, 'rb').read()).hexdigest()}")
d = pd.read_csv(SRC); d = d[d.targets >= MIN_TG].copy(); d["ept"] = d.target_epa / d.targets
assert d.ept.notna().all(), "missing EPA in the pool"
say(f"rows with no ESPN id (kept in the pool, left out of the repeatability pairs): {int(d.player_id.isna().sum())}")
say(f"pool: {len(d)} player-seasons with {MIN_TG}+ targets, {d.season.min()}-{d.season.max()}; by season: " + ", ".join(f"{s}:{n}" for s, n in d.groupby('season').size().items()))
say("pool mean / sd of EPA per target by season: " + ", ".join(f"{s}: {g.ept.mean():.2f}/{g.ept.std():.2f}" for s, g in d.groupby("season")))
# repeatability -> n0 (centered within season first, so the source's season-level shifts don't count as repeatability)
d["c"] = d.ept - d.groupby("season").ept.transform("mean")
a = d[d.player_id.notna()][["player_id", "season", "c", "targets"]]; b = a.assign(season=a.season - 1)
p = a.merge(b, on=["player_id", "season"], suffixes=("", "_next"))
r = np.corrcoef(p.c, p.c_next)[0, 1]; T = (2 * p.targets * p.targets_next / (p.targets + p.targets_next)).mean()
n0 = T * (1 - r) / r
say(f"repeatability: {len(p)} consecutive-season pairs, r = {r:.3f} at harmonic-mean targets {T:.0f} -> n0 = {n0:.0f} (frozen here; Fable expected 50-100)")
# by era, as a check that one n0 fits
for lo, hi in [(2006, 2013), (2014, 2020), (2021, 2026)]:
    q = p[(p.season >= lo) & (p.season <= hi)]; rr = np.corrcoef(q.c, q.c_next)[0, 1]; TT = (2 * q.targets * q.targets_next / (q.targets + q.targets_next)).mean()
    say(f"  {lo}-{hi}: {len(q)} pairs, r = {rr:.3f}, n0 = {TT * (1 - rr) / rr:.0f}")
mu = d.groupby("season").ept.transform("mean")
d["ept_shrunk"] = mu + (d.ept - mu) * d.targets / (d.targets + n0)
d["pct"] = d.groupby("season").ept_shrunk.rank(pct=True)
# the gates the spec asks for
assert d.pct.between(0, 1).all() and d.groupby("season").pct.max().round(6).eq(1).all()
moved = (d.groupby("season").ept.rank(pct=True) - d.pct).abs()
say(f"shrinkage moved the percentile by a median {moved.median():.3f} (90th percentile {moved.quantile(0.9):.3f}); largest moves are low-target seasons")
d[["season", "player_id", "player_name", "position_group", "pos_team_id", "games", "targets", "receiving_yards", "ept", "ept_shrunk", "pct"]].to_csv(os.path.join(OUTD, "epa_input_fbs.csv.gz"), index=False)
open(os.path.join(OUTD, "epa_input_fbs.txt"), "w").write("\n".join(lines + [f"n0 = {n0:.1f}"]) + "\n")
