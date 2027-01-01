#!/usr/bin/env python3
"""J162 (PLAN.md): what every quarterback, back, receiver and tight end really scored each week of 2021 to 2025, for the Max PF of a saved league: {"2021-1": {sleeper id: [pos, PPR points, catches, passing touchdowns]}}.
usage: RAW_DIR=~/dec22_raw python3 act.py OUT.json      OUT belongs outside the repo"""
import json, os, sys
import pandas as pd
RAW = os.path.expanduser(os.environ.get("RAW_DIR", "~/dec22_raw")); YEARS = range(2021, 2026)


def main(out):
    p = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False)[["gsis_id", "sleeper_id", "position"]].dropna(subset=["gsis_id", "sleeper_id"]); sid = dict(zip(p.gsis_id, p.sleeper_id.astype(float).astype(int).astype(str))); A, lost = {}, 0
    for y in YEARS:
        d = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False); d = d[(d.season_type == "REG") & d.position.isin(["QB", "RB", "FB", "HB", "WR", "TE"])]
        for r in d.itertuples():
            if r.player_id not in sid: lost += abs(r.fantasy_points_ppr) > 0; continue
            A.setdefault(f"{y}-{r.week}", {})[sid[r.player_id]] = ["RB" if r.position in ("FB", "HB") else r.position, round(float(r.fantasy_points_ppr), 2), int(r.receptions or 0), int(r.passing_tds or 0)]
    json.dump(A, open(out, "w")); print(len(A), "weeks,", sum(map(len, A.values())), "player-weeks;", lost, "with points but no Sleeper id left out")


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
