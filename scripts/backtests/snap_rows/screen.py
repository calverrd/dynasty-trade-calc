"""Outcome-free screen for PLAN.md: which games the weekly builder sees, by season and position. Counts only; no projection or model is scored.
usage: python3 screen.py RAW_DIR IDS_CSV"""
import sys, numpy as np, pandas as pd
RAW, IDS = sys.argv[1:3]; POS = ["QB", "RB", "WR", "TE"]
st = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", usecols=["player_id", "position", "season", "week", "season_type", "team", "attempts", "carries", "targets", "fantasy_points_ppr"], low_memory=False) for y in range(2012, 2026)])
st = st[(st.season_type == "REG") & st.position.isin(POS)].fillna({"attempts": 0, "carries": 0, "targets": 0, "fantasy_points_ppr": 0}).drop_duplicates(["player_id", "season", "week"])
PS = st.groupby(["player_id", "season"]).position.last().to_dict(); PA = st.sort_values(["season", "week"]).groupby("player_id").position.last().to_dict()   # the builder's own position source (stats file; no fullbacks)
st["kept"] = (st.attempts + st.carries + st.targets > 0) | (st.fantasy_points_ppr != 0)   # build_proj.py's `played`
ids = pd.read_csv(IDS, low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id")
pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id")
m1 = dict(zip(ids.pfr_id, ids.gsis_id)); m2 = {**dict(zip(pl.pfr_id, pl.gsis_id)), **m1}
sn = pd.concat([pd.read_csv(f"{RAW}/snaps_{y}.csv", usecols=["season", "week", "game_type", "pfr_player_id", "position", "offense_snaps", "offense_pct"], low_memory=False) for y in range(2012, 2026)])
sn = sn[(sn.game_type == "REG") & (sn.offense_snaps > 0) & sn.position.isin(POS + ["FB", "HB"])].copy()
print("snap rows matched to a player id, 2012-25: builder's map", round(sn.pfr_player_id.isin(m1).mean(), 4), "| with nflverse players added", round(sn.pfr_player_id.isin(m2).mean(), 4))
sn["player_id"] = sn.pfr_player_id.map(m2)
# (Fable review 12) position from the stats file, not the snap file: a snap-file fullback has no row in the builder at all, so he isn't a game it left out
sn["pos"] = [PS.get((g, y)) or PA.get(g) for g, y in zip(sn.player_id, sn.season)]; no = sn[sn.pos.isna()]
print("snap rows of players the builder never carries (skipped):", len(no), "| snap-file position:", no.position.value_counts().to_dict(), "| most:", no.pfr_player_id.value_counts().head(6).to_dict())
sn = sn.dropna(subset=["pos"]); A = sn.dropna(subset=["player_id"]).drop_duplicates(["player_id", "season", "week"]).merge(st[["player_id", "season", "week", "kept"]], on=["player_id", "season", "week"], how="left")
A["kind"] = np.where(A.kept.isna(), "no stat row", np.where(A.kept.astype(float) > 0, "trained on", "stat row, no touch or points")); t = A.pivot_table(index=["pos"], columns="kind", values="week", aggfunc="count", fill_value=0); t["share left out"] = (1 - t["trained on"] / t.sum(axis=1)).round(3); print("\ngames with an offensive snap, 2013-25 + 2012:\n" + t.to_string())
w = A[A.season.between(2022, 2025)]; print("\nshare left out, 2022-25:", w.assign(o=w.kind != "trained on").groupby("pos").o.mean().round(3).to_dict())
z = A.assign(out=A.kind != "trained on").groupby(["season", "pos"]).out.mean().unstack().round(3); print("\nshare left out by season:\n" + z.to_string())
q = A[A.kind != "trained on"]; b = pd.cut(q.offense_pct, [0, .1, .25, .5, 1.01], labels=["under 10%", "10-25%", "25-50%", "over 50%"]); print("\nleft-out games by snap share:\n" + pd.crosstab(q.pos, b).to_string())
k = st.merge(A[["player_id", "season", "week"]].assign(on=1), on=["player_id", "season", "week"], how="left"); n = k[k.on.isna() & (k.season >= 2013)]; print("\nstat rows with no offensive snap, 2013-25 (special teams, or a snap gap):", n.groupby("position").agg(rows=("kept", "size"), with_touch_or_points=("kept", "sum")).to_dict("index"))
