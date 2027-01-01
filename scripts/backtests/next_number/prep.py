#!/usr/bin/env python3
"""PLAN.md, the slow part: today's rest-of-season number for 2018-2025, each season by fits on the seasons before it, saved once. It knows nothing of the projections, so making it is no look.
usage: RAW_DIR= python3 prep.py     -> ~/proj_lab/ros/oos.pkl (rows) and ~/proj_lab/ros/games.pkl (each man's points by week, each team's weeks)"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "proj")); import ros_model as M
RAW, OUT = os.environ["RAW_DIR"], os.path.expanduser("~/proj_lab/ros")


def frames():
    df, tg = M.load(RAW, range(M.FIRST, 2026)); return df, tg, {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(M.FIRST + 1, 2026) for k in M.CUTOFFS}      # 2026 isn't loaded


def one(S):
    """season S after each cutoff, by the live model on 2016 to S - 1"""
    F = pd.read_pickle(f"{OUT}/frames_j141.pkl"); m = M.fit_models(pd.concat([F[(s, k)] for s in range(M.FIRST + 1, S) for k in M.CUTOFFS])); f = pd.concat([F[(S, k)].assign(k0=k) for k in M.CUTOFFS]); p = M.predict(m, f[f.games >= 2]); print(S, len(p), flush=True); return p


if __name__ == "__main__":
    df, tg, F = frames(); pd.to_pickle(F, f"{OUT}/frames_j141.pkl"); df[["pid", "season", "week", "team", "pts"]].to_pickle(f"{OUT}/games.pkl"); tg.to_pickle(f"{OUT}/team_weeks.pkl")
    with ProcessPoolExecutor(2) as ex: R = pd.concat(ex.map(one, range(2025, 2017, -1)))
    R.sort_values(["season", "k0", "position", "pid"]).reset_index(drop=True).to_pickle(f"{OUT}/oos.pkl"); print("rows", len(R))
