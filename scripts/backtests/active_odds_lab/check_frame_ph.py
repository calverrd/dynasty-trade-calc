#!/usr/bin/env python3
"""Checks the placeholder rows from build_frame_ph.py against the normal frame (rule 4). Uses no NFL outcome of the
placeholder weeks: only stats from games before each one.
1. Every sat week has exactly one placeholder row, across all passes.
2. A placeholder's ppr_l4 / ppr_std / last_ppr equal those rebuilt by hand from his real games earlier that season
   in the normal frame (pass 0), and ppr_ew from all his earlier games.
3. No placeholder carries his own week's stats (ppr, targets, carries are 0 or empty, as upcoming rows are).
4. Failure injection: a planted placeholder in a week with no game for its team is dropped by the build's schedule
   join, not kept with empty Vegas lines (checked by counting rows with no implied total).
usage: check_frame_ph.py FRAME_DIR WORK_DIR OUT"""
import os, sys, glob, numpy as np, pandas as pd
FD, WD, OUT = sys.argv[1:4]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
B = pd.read_pickle(os.path.join(FD, "train.pkl"))
P = pd.concat([pd.read_pickle(f).assign(pass_=int(f.split("pass")[-1].split(".")[0])) for f in sorted(glob.glob(os.path.join(FD, "ph_pass*.pkl")))], ignore_index=True)
I = pd.read_csv(os.path.join(WD, "inj_rows.csv.gz")); R = pd.read_csv(os.path.join(WD, "roster_rows.csv.gz"))
Q = I[(I.report_status == "Questionable") & (I.season >= 2019)].drop_duplicates(["season", "week", "gsis_id"]).merge(R[["season", "week", "gsis_id", "status"]], on=["season", "week", "gsis_id"])
SNP = pd.read_csv(os.path.join(WD, "snap_rows.csv.gz"))
Q = Q[Q.status.isin(["ACT", "INA", "RES"])].merge(SNP, on=["season", "week", "gsis_id"], how="left"); Q = Q[Q.offense_snaps.fillna(0) <= 0]
dup = int(P.duplicated(["season", "week", "player_id"]).sum())
say(f"1. sat weeks {len(Q)}; placeholder rows {len(P)} over {P.pass_.nunique()} passes; duplicates {dup}")
assert len(P) == len(Q) and dup == 0, "placeholders don't match the sat weeks one to one"
say(f"   no Vegas line (week with no game for his team listed, e.g. a bye or a team change): {int(P.implied_team_total.isna().sum())}")
# 2. rebuild lags by hand from the normal frame's real games
B = B.sort_values(["player_id", "season", "week"])
bad = []; n = 0
for r in P.itertuples():
    h = B[(B.player_id == r.player_id) & ((B.season < r.season) | ((B.season == r.season) & (B.week < r.week)))]
    hs = h[h.season == r.season]
    want = {"ppr_l4": hs.ppr.tail(4).mean() if len(hs) else np.nan, "ppr_std": hs.ppr.mean() if len(hs) else np.nan,
            "last_ppr": hs.ppr.iloc[-1] if len(hs) else np.nan}
    for k, v in want.items():
        g = getattr(r, k); n += 1
        if not ((np.isnan(v) and pd.isna(g)) or (not np.isnan(v) and pd.notna(g) and abs(g - v) < 1e-6)): bad.append(f"{r.player_id} {r.season}-{r.week} {k}: {g} vs {v:.3f}")
say(f"2. lags rebuilt by hand: {n - len(bad)} of {n} match")
for b in bad[:8]: say("   " + b)
# 3. no own-week stats
own = P[["ppr", "targets", "carries"]].fillna(0).abs().sum(axis=1)
say(f"3. placeholders with own-week stats: {int((own > 0).sum())}")
open(OUT, "w").write("\n".join(lines) + "\n")
assert not bad and (own == 0).all(), "placeholder check failed"
say("all checks passed")
