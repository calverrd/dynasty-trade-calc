"""J82, step 1: what the Cheat Sheet's rest-of-season model (scripts/proj/ros_model.py) would have said in past seasons, each by fits on earlier seasons only. Predictions and inputs; no team is scored here.
  python pred.py RAW OUT SEASON       step 1 of the model for one season (they run side by side): OUT/step1_<season>.pkl
  python pred.py RAW OUT join         step 2 and the points line, each season's weights from the seasons before it: OUT/ros.pkl, one row a player, season and cutoff week
RAW: nflverse stats_<y>.csv and ep_<y>.csv, games.csv. Seasons 2018-2023: 2018 only gives 2019 its weights (as in scripts/backtests/ros_tags/lab.py, whose steps these are), and 2023 is the last one because the rosters
hold no rookie of 2024 or later (their results stay shut until January). No injury tags: the page has them, so this can only understate it."""
import hashlib, json, os, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "proj"))
import ros_model as M  # noqa: E402

LAST = 2023
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); MADE = dict(pred=sha(__file__), model=sha(M.__file__))      # whose work the files are: rank.py checks it


def main(raw, out, what):
    if what != "join":
        S = int(what); assert 2018 <= S <= LAST; df, tg = M.load(raw, range(2015, S + 1)); F = {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(2016, S + 1) for k in M.CUTOFFS}
        train = pd.concat([F[(s, k)] for s in range(2016, S) for k in M.CUTOFFS]); assert train.season.max() < S; models, o = M.fit_models(train), []
        for k in M.CUTOFFS: f = F[(S, k)]; f = f[f.games >= M.MEAN_GAMES].copy(); f["k0"] = k; o.append(M.predict(models, f))
        q = pd.concat(o); q.attrs = MADE; q.to_pickle(f"{out}/step1_{S}.pkl"); print(S, sum(map(len, o)), "rows"); return
    seen = None; R = []
    for S in range(2018, LAST + 1):
        b = pd.read_pickle(f"{out}/step1_{S}.pkl"); assert set(b.season) == {S} and b.attrs == MADE, f"step1_{S}.pkl was made by another version: run the seasons again"
        for p in M.POS:
            m = (b.position == p).values; av, st = (b.p_avail.values[m], {s: b[f"c_{s}"].values[m] for s in M.OUT_STATS}) if seen is None else M.apply_stack(M.fit_stack(seen[seen.position == p]), b[m]); b.loc[m, "av"], b.loc[m, "raw"] = av, M.score({s: st[s] for s in M.PPR})
            for s in M.OUT_STATS: b.loc[m, f"g_{s}"] = st[s]
            t = None if seen is None else seen[(seen.position == p) & (seen.ros_games > 0)]; b.loc[m, "k_"] = 1. if t is None else M.pg_scale(M.lstsq(t[["raw"]].values, t.ros_pts / t.ros_games, t.ros_games), b.raw.values[m])      # step 3's points line, from earlier seasons
        assert seen is None or not np.allclose(b.av, b.p_avail), "step 2 changed nothing"
        b.attrs = {}; seen = b if seen is None else pd.concat([seen, b])
        if S > 2018: R.append(b)
    R = pd.concat(R); keep = ["pid", "name", "position", "season", "k0", "team", "games", "std_pts", "av", "raw", "k_", "ros_team_games"] + [f"g_{s}" for s in M.OUT_STATS] + [f"std_{s}" for s in M.OUT_STATS]
    R[keep].to_pickle(f"{out}/ros.pkl"); json.dump(dict(MADE, ros=sha(f"{out}/ros.pkl")), open(f"{out}/ros.json", "w")); print(len(R), "rows, seasons", sorted(set(R.season)), "cutoffs", sorted(set(R.k0)))


if __name__ == "__main__": main(*sys.argv[1:4])
