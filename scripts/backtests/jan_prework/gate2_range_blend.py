#!/usr/bin/env python3
"""Gate 2 (shadow, Dec 18 2026): calibration of the staged weekly ranges (scripts/proj/ranges.py, the production code)
around the number the page shows, on the live recipe's own history.

Rows: lab_variants.py's "base" dump (the builder unchanged: each season's projection out of sample, with the range
inputs), QB / RB / WR / TE, regular season. Centre: the page's blend, Sleeper's archived projection (data/archive,
2022-2025) + BLEND x (ours - Sleeper), ours alone where Sleeper has none (as build_ranges does). Walk-forward: each
test season's range models fit on 2021 to the season before (the ranges' RANGE_FIRST), exactly as build_ranges fits
them live. Scored 2022-2025: share below P20 / inside / above P80 (target 20 / 60 / 20; the lab's bar: each tail within
17-23%), by position, by season, and for QB by thirds of the shown number; mean pinball loss vs the flat band.
usage: python3 -I gate2_range_blend.py REPO BASE_PKL IDS_CSV OUT_FILE
"""
import ast, glob, os, re, sys
import numpy as np, pandas as pd

REPO, BASE, IDS, OUT = sys.argv[1:5]
sys.path.insert(0, os.path.join(REPO, "scripts", "proj"))
import ranges as RG  # noqa: E402
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

D = pd.read_pickle(BASE); D = D[D.proj.notna() & D.ppr.notna()].copy()
ids = pd.read_csv(IDS, low_memory=False)
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])
D["sid"] = D.player_id.map(g2s)
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
D["c"] = np.where(D.sl.notna(), D.sl + D.position.map(BLEND) * (D.proj - D.sl), D.proj)
TEST = [2022, 2023, 2024, 2025]
out = []
for S in TEST:
    tr = D[D.season.between(RG.RANGE_FIRST, S - 1)]; te = D[D.season == S].copy()
    P = RG.player_ranges(tr, te, te.c.values)
    flat = np.column_stack([te.c.values] * 3).astype(float)
    for pos in ["QB", "RB", "WR", "TE"]:
        m = (te.position == pos).values
        flat[m] = np.maximum(np.sort(te.c.values[m, None] * RG.flat_ratios(tr, pos)[None, :], axis=1), 0)
    out.append(te.assign(p20=P[:, 0], p50=P[:, 1], p80=P[:, 2], f20=flat[:, 0], f50=flat[:, 1], f80=flat[:, 2]))
T = pd.concat(out)
say(f"# Gate 2: range calibration around the shown number (blend), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"rows: {len(T)} player-weeks 2022-2025 (live recipe, out of sample); centred on the blend for {T.sl.notna().mean():.1%} "
    f"(ours alone where Sleeper has no projection); methods: {', '.join(f'{p} ' + ('flat' if p in RG.FLAT_POS else 'qgbm_swap') for p in ['QB', 'RB', 'WR', 'TE'])}")
def pin(y, P):
    return np.mean([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(RG.QS)], axis=0)
ok = lambda x: 0.17 <= x <= 0.23
say("\n## Coverage by position (target 20 / 60 / 20; pass = each tail 17-23%)")
say("pos     rows   below P20  inside  above P80   tails ok   pinball  flat pinball  diff")
for pos in ["QB", "RB", "WR", "TE", "ALL"]:
    X = T if pos == "ALL" else T[T.position == pos]
    y = X.ppr.values; b = (y < X.p20.values).mean(); a = (y > X.p80.values).mean()
    pr = pin(y, X[["p20", "p50", "p80"]].values).mean(); pf = pin(y, X[["f20", "f50", "f80"]].values).mean()
    say(f"{pos:<5} {len(X):>6}   {b:9.1%}  {1 - a - b:6.1%}  {a:9.1%}   {'yes' if ok(a) and ok(b) else 'NO':>8}   {pr:7.3f}  {pf:12.3f}  {pr - pf:+.3f}")
say("\n## By season, below P20 / above P80")
for pos in ["QB", "RB", "WR", "TE"]:
    X = T[T.position == pos]
    say(f"{pos}: " + " · ".join(f"{S} {(g.ppr < g.p20).mean():.0%}/{(g.ppr > g.p80).mean():.0%}" for S, g in X.groupby("season")))
say("\n## QB by thirds of the shown number (below P20 / above P80)")
Q = T[T.position == "QB"].copy(); Q["third"] = Q.groupby("season").c.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=["low", "mid", "high"]))
say("  " + " · ".join(f"{t} {(g.ppr < g.p20).mean():.0%}/{(g.ppr > g.p80).mean():.0%} ({len(g)})" for t, g in Q.groupby("third", observed=True)))
say("\n## Median P80 - P20 and median P50 - shown number")
for pos in ["QB", "RB", "WR", "TE"]:
    X = T[T.position == pos]; say(f"  {pos}: width {(X.p80 - X.p20).median():.1f}, P50 - shown {(X.p50 - X.c).median():+.1f}")
say("\nNotes: the Stage 3 lab scored these methods on its own frame (a 2020 start, no TE split or RB tier); this is the "
    "recipe that would ship. The page shows ranges only in full-PPR leagues.")
open(OUT, "w").write("\n".join(lines) + "\n")
