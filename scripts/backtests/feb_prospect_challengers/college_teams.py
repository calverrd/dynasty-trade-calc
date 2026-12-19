"""Each drafted WR / RB / TE's college team-seasons, from the shipped builder (PLAN.md amendment, CLAUDE.md rule 3).

Runs scripts/predraft/build.py unchanged inside a scratch git worktree (it writes data/ there, never in the repo),
then calls its own college_rows() for every drafted player and keeps the 6+ game seasons, the same seasons build.py's
college_seasons and final-season features use. Also checks that the worktree's rebuilt dataset matches the committed
one, so the team-seasons belong to the same rows the fits use.

Usage: python3 -I college_teams.py <scratch worktree> <out.csv> [<repo root for the committed dataset>]
"""
import os
import runpy
import sys

import pandas as pd

WT, OUT = sys.argv[1], sys.argv[2]
REPO = sys.argv[3] if len(sys.argv) > 3 else "."
committed = pd.read_csv(os.path.join(REPO, "data", "predraft_dataset.csv"))

here = os.getcwd()
os.chdir(WT)
try:
    G = runpy.run_path(os.path.join(WT, "scripts", "predraft", "build.py"), run_name="__main__")
finally:
    os.chdir(here)

df = G["df"]
rebuilt = pd.read_csv(os.path.join(WT, "data", "predraft_dataset.csv"))
key = ["name", "pos", "yr"]
cmp = ["pick", "college_seasons", "draft_age", "final_yard_share", "safe", "up"]
m = committed[key + cmp].merge(rebuilt[key + cmp], on=key, how="outer", suffixes=("_c", "_r"), indicator=True)
only = (m._merge != "both").sum()
diff = sum(int(((m[c + "_c"] != m[c + "_r"]) & ~(m[c + "_c"].isna() & m[c + "_r"].isna()) & (m._merge == "both")).sum()) for c in cmp)
print(f"check: rebuilt dataset vs committed: {len(committed)} vs {len(rebuilt)} rows, {only} rows on one side only, "
      f"{diff} differing values in {cmp}")

rows = []
for o in df.to_dict("records"):
    if o.get("pick") is None or o["pick"] != o["pick"]:
        continue
    cr, how = G["college_rows"](o)
    for r in cr:
        if (r.games or 0) >= 6:
            rows.append(dict(name=o["name"], pos=o["pos"], yr=int(o["yr"]), how=how, season=int(r.season),
                             team_id=r.pos_team_id, team=r.pos_team, games=int(r.games)))
out = pd.DataFrame(rows).drop_duplicates(["name", "pos", "yr", "season", "team_id"])
out.to_csv(OUT, index=False)
print(f"wrote {OUT}: {len(out)} team-seasons for {out.groupby(['name', 'yr']).ngroups} drafted players "
      f"(classes {out.yr.min()}-{out.yr.max()})")
