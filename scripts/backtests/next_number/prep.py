#!/usr/bin/env python3
"""PLAN.md, the slow part: today's rest-of-season number for 2018-2025, each season by fits on the seasons before it, saved once. It knows nothing of the projections, so making it is no look.
usage: RAW_DIR= python3 prep.py     -> ~/proj_lab/ros/oos.pkl (rows) and ~/proj_lab/ros/games.pkl (each man's points by week, each team's weeks)
RAW_DIR= python3 prep.py --jan       (the exam, once 2026 is final: 2026's rows by fits on 2016-2025, put under the filed ones -> *_jan.pkl)      --practice: the same from a made-up folder (PRACTICE.txt) -> *_practice.pkl"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "proj")); import ros_model as M; sys.path.insert(1, os.path.join(HERE, "..")); import season_final as SF
RAW, OUT = os.environ["RAW_DIR"], os.path.expanduser("~/proj_lab/ros")


def frames(last=2025):
    df, tg = M.load(RAW, range(M.FIRST, last + 1)); return df, tg, {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(M.FIRST + 1, last + 1) for k in M.CUTOFFS}      # 2026 isn't loaded before its exam


def one(S, f="frames_j141.pkl"):
    """season S after each cutoff, by the live model on 2016 to S - 1"""
    F = pd.read_pickle(f"{OUT}/{f}"); m = M.fit_models(pd.concat([F[(s, k)] for s in range(M.FIRST + 1, S) for k in M.CUTOFFS])); f = pd.concat([F[(S, k)].assign(k0=k) for k in M.CUTOFFS]); p = M.predict(m, f[f.games >= 2]); print(S, len(p), flush=True); return p


def same(a, b):
    """the share of men whose row is the same in both frames"""
    c = [x for x in a.columns if x in b.columns and x not in ("pid", "name", "team", "position")]; m = a[["pid", *c]].merge(b[["pid", *c]], on="pid", how="outer", suffixes=("", "_n")); return float(np.all([(m[x] - m[x + "_n"]).abs().fillna(0).lt(1e-6) & (m[x].isna() == m[x + "_n"].isna()) for x in c if pd.api.types.is_numeric_dtype(m[x])], axis=0).mean())


def exam(how):
    made = SF.made(RAW); assert made == (how == "practice"), "--jan reads the real season, --practice a folder marked PRACTICE.txt"; t = f"_{how}.pkl"
    SF.require_final(f"{RAW}/games.csv", ("stats", "ep")); df, tg, F = frames(2026); old = pd.read_pickle(f"{OUT}/frames_j141.pkl"); off = {k: 1 - same(old[2025, k], F[2025, k]) for k in M.CUTOFFS}
    if max(off.values()) > .01: sys.exit(f"2025's rows aren't the ones J141 was scored on: the raw files or ros_model.py have changed since (share of men that differ, by week: {({k: round(v, 3) for k, v in off.items()})}). Look at what changed before the exam is spent.")
    pd.to_pickle(F, f"{OUT}/frames{t}"); df[["pid", "season", "week", "team", "pts"]].to_pickle(f"{OUT}/games{t}"); tg.to_pickle(f"{OUT}/team_weeks{t}")
    R = pd.concat([pd.read_pickle(f"{OUT}/oos.pkl"), one(2026, f"frames{t}")]); R.sort_values(["season", "k0", "position", "pid"]).reset_index(drop=True).to_pickle(f"{OUT}/oos{t}"); print("rows", len(R), "of them 2026:", int((R.season == 2026).sum()))


if __name__ == "__main__":
    if sys.argv[1:] in (["--jan"], ["--practice"]): sys.exit(exam(sys.argv[1][2:]))
    if sys.argv[1:]: sys.exit(__doc__)
    df, tg, F = frames(); pd.to_pickle(F, f"{OUT}/frames_j141.pkl"); df[["pid", "season", "week", "team", "pts"]].to_pickle(f"{OUT}/games.pkl"); tg.to_pickle(f"{OUT}/team_weeks.pkl")
    with ProcessPoolExecutor(2) as ex: R = pd.concat(ex.map(one, range(2025, 2017, -1)))
    R.sort_values(["season", "k0", "position", "pid"]).reset_index(drop=True).to_pickle(f"{OUT}/oos.pkl"); print("rows", len(R))
