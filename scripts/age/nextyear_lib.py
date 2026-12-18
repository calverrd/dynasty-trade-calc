"""Shared code for the veteran next-year odds formulas (scripts/age/next_year_*.py) and their January labs.

One season table from nflverse weekly stats (regular season): games, PPR points, the scoring variants each position
uses, and age on Sep 1 of the season (players.csv birth dates; a repeated gsis id counted once, as next_year_wr.py).
The formula is next_year_wr.py's: plain logistic regression, L2, inputs standardised with pandas' std (ddof 1), the
coefficients written back in raw units:
    z = intercept + sum(coef_c * x_c),   odds = 1 / (1 + exp(-z))
with last-season PPG set to the training mean when there's no 8-game season last year (the noprev flag carries it).
Built Dec 18 2026 for J11 (QB) and the J2 / J4 January tests; next_year_wr.py itself is unchanged (it ships).
"""
from __future__ import annotations

import math
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

REL = "https://github.com/nflverse/nflverse-data/releases/download"
WEEK_COLS = ["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr",
             "receptions", "receiving_yards", "rushing_yards", "passing_tds"]
MIN_GAMES = 8          # an 8-game season (NUMBERS N72; next_year_wr.py)
CLIP = 1e-4            # log loss clip (lab 50's)


def last_complete(games):
    """The last season whose regular season is all final (games.csv)."""
    g = games[games.game_type == "REG"]
    done = g.groupby("season").home_score.apply(lambda s: s.notna().all())
    return int(max(s for s, ok in done.items() if ok))


def season_table(weeks, players, pos):
    """Per player-season for one position: gp, pts (PPR), ppg in the position's scoring, ppg_notd (TE only: PPG
    without touchdowns, TE premium), name, age on Sep 1.
    QB: 6-point passing TDs (PPR + 2 per passing TD), as lab 50 and the QB card. TE: + 0.5 a catch (the TE premium the
    sell table uses). RB / WR: PPR."""
    wk = weeks[(weeks.season_type == "REG") & (weeks.position == pos)].copy()
    for c in WEEK_COLS[6:]:
        if c in wk:
            wk[c] = pd.to_numeric(wk[c], errors="coerce").fillna(0)
    ss = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("fantasy_points_ppr", "sum"), rec=("receptions", "sum"),
                                                 ryd=("receiving_yards", "sum"), rush=("rushing_yards", "sum"), ptd=("passing_tds", "sum"),
                                                 name=("player_display_name", "first")).reset_index()
    pl = players[["gsis_id", "birth_date"]].dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")
    ss = ss.merge(pl, left_on="player_id", right_on="gsis_id", how="left")
    ss["age"] = [(pd.Timestamp(year=int(s), month=9, day=1) - pd.Timestamp(b)).days / 365.25 if isinstance(b, str) else np.nan
                 for s, b in zip(ss.season, ss.birth_date)]
    extra = 2 * ss.ptd if pos == "QB" else 0.5 * ss.rec if pos == "TE" else 0
    ss["ppg"] = (ss.pts + extra) / ss.gp
    ss["ppg_notd"] = (0.1 * ss.ryd + 1.5 * ss.rec + 0.1 * ss.rush) / ss.gp
    return ss


def base_rows(ss, mark, first, last, ppg="ppg"):
    """Base seasons first..last at `mark`+ (8+ games, age known): y = next season at mark+ (8+ games), prev = last
    season's PPG (8+ games, else NaN), noprev flag. `ppg` names the column the formula reads (the target always uses
    the position's scoring, `ppg`)."""
    ok = ss[ss.gp >= MIN_GAMES]
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    Q = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok[ppg])}
    B = ok[(ok.ppg >= mark) & ok.season.between(first, last) & ok.age.notna()].copy().reset_index(drop=True)
    B["nxt"] = [P.get((p, s + 1), 0.0) for p, s in zip(B.player_id, B.season)]
    B["y"] = (B.nxt >= mark).astype(int)
    B["x_ppg"] = B[ppg].astype(float)
    B["prev"] = [Q.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
    B["noprev"] = B.prev.isna().astype(float)
    return B


COLS = ["x_ppg", "age", "prev", "noprev"]


def fit(B, cols=COLS, C=1.0):
    """{intercept, coef by column, prevMean, n, hits} in raw units (next_year_wr.py's recipe)."""
    pm = float(B.prev.mean()) if "prev" in cols else None
    X = B[cols].astype(float)
    if "prev" in cols:
        X = X.fillna({"prev": pm})
    mu, sd = X.mean(), X.std() + 1e-9
    m = LogisticRegression(C=C, max_iter=4000).fit((X - mu) / sd, B.y)
    b = m.coef_[0] / sd.values
    return {"intercept": float(m.intercept_[0] - (b * mu.values).sum()), **{c: float(v) for c, v in zip(cols, b)},
            "prevMean": pm, "n": int(len(B)), "hits": int(B.y.sum()), "cols": list(cols)}


def predict(M, B):
    X = B[M["cols"]].astype(float)
    if "prev" in M["cols"]:
        X = X.fillna({"prev": M["prevMean"]})
    z = M["intercept"] + sum(M[c] * X[c].values for c in M["cols"])
    return 1 / (1 + np.exp(-z))


def logloss(p, y):
    p = np.clip(np.asarray(p, float), CLIP, 1 - CLIP); y = np.asarray(y, float)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def held_out(B, make):
    """Each base season scored by a fit that never saw it. make(train rows) -> predict(rows). Returns an array."""
    p = np.full(len(B), np.nan)
    for s in sorted(B.season.unique()):
        te = (B.season == s).values
        p[te] = make(B[~te])(B[te])
    return p


def walk_forward(B, make, start):
    p = np.full(len(B), np.nan)
    for s in sorted(B.season.unique()):
        if s < start:
            continue
        te = (B.season == s).values
        p[te] = make(B[(B.season < s).values])(B[te])
    return p


def season_diff_range(B, pa, pb, k=1, n=3000, seed=11):
    """Log loss of a minus b: full sample, and a season-cluster bootstrap's (lo, hi) at 90% Bonferroni k (two-sided)."""
    y = B.y.values; keep = ~np.isnan(pa) & ~np.isnan(pb)
    la = -(y * np.log(np.clip(pa, CLIP, 1 - CLIP)) + (1 - y) * np.log(1 - np.clip(pa, CLIP, 1 - CLIP)))
    lb = -(y * np.log(np.clip(pb, CLIP, 1 - CLIP)) + (1 - y) * np.log(1 - np.clip(pb, CLIP, 1 - CLIP)))
    d = pd.Series((la - lb)[keep]).groupby(B.season.values[keep]).agg(["sum", "count"])
    rng = np.random.default_rng(seed); ix = rng.integers(0, len(d), (n, len(d)))
    bs = d["sum"].values[ix].sum(1) / d["count"].values[ix].sum(1); a = 0.10 / k
    won = int((d["sum"] / d["count"] < 0).sum())
    return float((la - lb)[keep].mean()), float(np.percentile(bs, 100 * a / 2)), float(np.percentile(bs, 100 * (1 - a / 2))), won, len(d)


def band(p, y, lo, hi=1.01):
    """Said / did in a probability band: (n, mean predicted %, actual %)."""
    m = (p >= lo) & (p < hi)
    return int(m.sum()), (float(100 * p[m].mean()) if m.any() else math.nan), (float(100 * y[m].mean()) if m.any() else math.nan)


def games_left_shrink(ppg, games, prev, prev_mean, k=4.0, full=16):
    """J2's in-season shrink (NOTES J2, Gemini's Dec 12 workshop): pull a partial season's PPG toward last season's
    PPG (the training mean if none) with w = k x (full - games) / full games of weight; 0 at a full season."""
    w = np.maximum(k * (full - np.asarray(games, float)) / full, 0.0)
    tgt = np.where(np.isnan(prev), prev_mean, prev)
    return (np.asarray(games, float) * ppg + w * tgt) / (np.asarray(games, float) + w)
