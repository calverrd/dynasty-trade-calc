"""Extra weekly usage counts from play-by-play for PLAN3 (one season per call). python3 -W ignore feats.py PBP_DIR OUT_DIR YEAR
Writes f_YEAR.pkl: player rows (id, w, tm, counts) and team rows (tm, w, totals). 2-point tries, kneels and spikes are left out; scrambles aren't carries here."""
import os, sys
import pandas as pd
PBP, OUT, Y = sys.argv[1], sys.argv[2], int(sys.argv[3])
U = ["season_type", "week", "posteam", "play_type", "yardline_100", "half_seconds_remaining", "qtr", "down", "wp", "air_yards", "two_point_attempt", "receiver_player_id", "rusher_player_id", "qb_scramble", "qb_kneel", "qb_dropback"]
q = pd.read_csv(f"{PBP}/pbp_{Y}.csv.gz", usecols=U, low_memory=False); q = q[(q.season_type == "REG") & q.posteam.notna() & (q.two_point_attempt != 1) & q.play_type.isin(["run", "pass"])]
q["car"] = ((q.play_type == "run") & q.rusher_player_id.notna() & (q.qb_kneel != 1) & (q.qb_scramble != 1)).astype(int); q["tgt"] = ((q.play_type == "pass") & q.receiver_player_id.notna()).astype(int)
clean = ~((q.qtr >= 3) & ((q.wp < .05) | (q.wp > .95))); late = (q.down >= 3) | (q.half_seconds_remaining <= 120); h2 = q.qtr >= 3
for n, m in (("i10c", (q.car == 1) & (q.yardline_100 <= 10)), ("ezt", (q.tgt == 1) & (q.air_yards >= q.yardline_100)), ("cc", (q.car == 1) & clean), ("ct", (q.tgt == 1) & clean), ("lt", (q.tgt == 1) & late), ("h2o", ((q.car == 1) | (q.tgt == 1)) & h2), ("h1o", ((q.car == 1) | (q.tgt == 1)) & ~h2)): q[n] = m.astype(int)
C = ["car", "tgt", "i10c", "ezt", "cc", "ct", "lt", "h2o", "h1o"]; q["id"] = q.rusher_player_id.where(q.car == 1, q.receiver_player_id.where(q.tgt == 1))
P = q[q.id.notna()].groupby(["id", "week", "posteam"])[C].sum().reset_index().rename(columns={"week": "w", "posteam": "tm"})
q["plays"] = 1; q["db"] = q.qb_dropback.fillna(0); T = q.groupby(["posteam", "week"])[C + ["plays", "db"]].sum().reset_index().rename(columns={"week": "w", "posteam": "tm"})
pd.to_pickle((P, T), f"{OUT}/f_{Y}.pkl"); print(Y, len(P), len(T), sorted(T.tm.unique())[:3], T.w.max())
