#!/usr/bin/env python3
"""Start / sit margin gate (shadow, Dec 18 2026): how often the higher-projected of two players at a position, in the
same week, outscores the other, by the size of the projected margin. Is a 1.0-point "too close to call" band right?
Rows: lab_variants.py's base dump (the live recipe, out of sample). Pairs: players inside the weekly decision tiers
on record (scripts/proj/README.md: by that week's rank of the number, QB 8-16, RB 15-36, WR 20-48, TE 6-16), every
pair within a position-week; ties in points left out. Ours 2022-2026, the blend (Sleeper's archive) 2022-2025.
usage: python3 -I startsit_gate.py REPO BASE_PKL IDS_CSV OUT_FILE
"""
import ast, glob, os, re, sys
import numpy as np, pandas as pd

REPO, BASE, IDS, OUT = sys.argv[1:5]
TIER = {"QB": (8, 16), "RB": (15, 36), "WR": (20, 48), "TE": (6, 16)}
BINS = [0, 0.5, 1.0, 2.0, 3.0, 99]; LAB = ["<0.5", "0.5-1.0", "1.0-2.0", "2.0-3.0", "3.0+"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
D = pd.read_pickle(BASE); D = D[D.season.between(2022, 2026) & D.ppr.notna() & D.proj.notna()].copy()
ids = pd.read_csv(IDS, low_memory=False)
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(list(TIER))].drop_duplicates(["season", "week", "sleeper_id"])
D["sid"] = D.player_id.map(g2s)
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
D["blend"] = np.where(D.sl.notna(), D.sl + D.position.map(BLEND) * (D.proj - D.sl), np.nan)

def pairs(df, col):
    out = []
    for (y, w, pos), g in df.groupby(["season", "week", "position"]):
        g = g.dropna(subset=[col]).sort_values(col, ascending=False).reset_index(drop=True)
        lo, hi = TIER[pos]; g = g.iloc[lo - 1:hi]
        v, a = g[col].values, g.ppr.values
        i, j = np.triu_indices(len(g), 1)
        m = a[i] != a[j]
        out.append(pd.DataFrame({"pos": pos, "season": y, "margin": np.abs(v[i] - v[j])[m], "right": ((v[i] - v[j]) * (a[i] - a[j]) > 0)[m]}))
    return pd.concat(out)

say(f"# Start / sit margin gate, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
for col, lab, yrs in (("proj", "ours", (2022, 2026)), ("blend", "the blend (page)", (2022, 2025))):
    X = pairs(D[D.season.between(*yrs)], col); X["bin"] = pd.cut(X.margin, BINS, labels=LAB, right=False)
    say(f"\n## {lab}, {yrs[0]}-{yrs[1]}: share of pairs the higher number won, by projected margin (pairs)")
    say("pos    " + "  ".join(f"{b:>15}" for b in LAB) + "        < 1.0        >= 1.0")
    for pos in list(TIER) + ["ALL"]:
        Y = X if pos == "ALL" else X[X.pos == pos]
        cells = [f"{Y[Y.bin == b].right.mean():6.1%} ({(Y.bin == b).sum():>6})" for b in LAB]
        lt, ge = Y[Y.margin < 1.0].right, Y[Y.margin >= 1.0].right
        say(f"{pos:<5}  " + "  ".join(cells) + f"   {lt.mean():6.1%} ({len(lt)})   {ge.mean():6.1%} ({len(ge)})")
say("\nRead: a pick near 50% is a coin flip. The gate is earned if pairs under 1.0 point sit near 50% while pairs over it "
    "clear it clearly; where the < 0.5 and 0.5-1.0 buckets already beat 50%, a 1.0-point gate hides real signal.")
open(OUT, "w").write("\n".join(lines) + "\n")
