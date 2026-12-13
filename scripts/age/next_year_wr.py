#!/usr/bin/env python3
"""WR next-year odds: the formula behind the card's "Next-year odds" line for WRs without a SELL badge.

Odds that a WR with 12+ PPG this season (8+ games) posts 12+ PPG (8+ games) next season, from four inputs:
this season's PPG, his age on Sep 1 of this season, last season's PPG (8+ games), and a flag for no such season
(his last-season PPG then set to the training mean, so the flag carries it). Plain logistic regression, L2, C = 1,
inputs standardised, then written back in raw units:

    z = intercept + ppg * PPG + age * age + prev * last-season PPG + noprev * (1 if no 8-game season last year)
    odds = 1 / (1 + exp(-z))

Fable's lab (Dec 11 2026, "next-year odds (age table)") picked this form in advance and tested it three ways against
the age table in data/age-curves.json (each season 2015-2024 held out; walk-forward 2018-2024; fit on 2015-2024 and
tested on 2011-2014). It was the only WR form to beat the table in all three with a range clearing zero (log loss
0.627 -> 0.593, AUC 0.63 -> 0.73). RB keeps the table (nothing beat it); TE keeps it (one form passed narrowly on
114 seasons; held). Players with a SELL badge keep the table's percent: the badge and its cell go together.

PPR scoring, regular season, nflverse weekly stats. Rerun each January once the last season is complete:

    python scripts/age/next_year_wr.py RAW_DIR              # print the fit (downloads missing nflverse files to RAW_DIR)
    python scripts/age/next_year_wr.py RAW_DIR --write       # also write data/age-curves.json "nextYear.WR"
    python scripts/age/next_year_wr.py RAW_DIR --first 2015  # base seasons from 2015 (the check against the lab)

Base seasons run from --first (default 2011) to the last season whose following season is complete; last-season PPG
needs the season before --first too (2010 for the default)."""
import argparse
import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

REL = "https://github.com/nflverse/nflverse-data/releases/download"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get(raw, url, name, optional=False):
    path = os.path.join(raw, name)
    if os.path.exists(path) and os.path.getsize(path) > 200:
        return path
    for a in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-nextyear"})
            with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
                f.write(r.read())
            return path
        except Exception as e:   # noqa: BLE001
            if a == 3:
                if optional:
                    return None
                sys.exit(f"could not fetch {url}: {e}")
            time.sleep(5 * (a + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--first", type=int, default=2011)
    ap.add_argument("--last", type=int, default=None, help="last base season (default: the last one whose next season is complete)")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.raw, exist_ok=True)
    gm = pd.read_csv(get(a.raw, f"{REL}/schedules/games.csv", "games.csv"), low_memory=False)
    gm = gm[gm.game_type == "REG"]
    done = gm.groupby("season").home_score.apply(lambda s: s.notna().all())
    last_done = int(max(s for s, ok in done.items() if ok))
    last = a.last if a.last is not None else last_done - 1
    years = range(a.first - 1, last + 2)
    fr = []
    for y in years:
        p = get(a.raw, f"{REL}/stats_player/stats_player_week_{y}.csv", f"stats_{y}.csv")
        fr.append(pd.read_csv(p, low_memory=False, usecols=["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr"]))
    wk = pd.concat(fr)
    wk = wk[(wk.season_type == "REG") & (wk.position == "WR")]
    wk["fantasy_points_ppr"] = wk.fantasy_points_ppr.fillna(0)
    ss = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("fantasy_points_ppr", "sum"), name=("player_display_name", "first")).reset_index()
    pl = pd.read_csv(get(a.raw, f"{REL}/players/players.csv", "players.csv"), low_memory=False)[["gsis_id", "birth_date"]]
    pl = pl.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")   # a repeated id must not count a season twice
    ss = ss.merge(pl, left_on="player_id", right_on="gsis_id", how="left")
    ss["age"] = [(pd.Timestamp(year=int(s), month=9, day=1) - pd.Timestamp(b)).days / 365.25 if isinstance(b, str) else np.nan
                 for s, b in zip(ss.season, ss.birth_date)]
    ss["ppg"] = ss.pts / ss.gp
    ok = ss[ss.gp >= 8]
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    B = ok[(ok.ppg >= 12) & (ok.season >= a.first) & (ok.season <= last) & ok.age.notna()].copy()
    B["nxt"] = [P.get((p, s + 1)) for p, s in zip(B.player_id, B.season)]
    B["y"] = (B.nxt.fillna(0) >= 12).astype(int)
    B["prev"] = [P.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
    B["noprev"] = B.prev.isna().astype(float)
    cols = ["ppg", "age", "prev", "noprev"]
    pm = float(B.prev.mean())
    X = B[cols].astype(float).fillna({"prev": pm})
    mu, sd = X.mean(), X.std() + 1e-9
# the formula and its test: NUMBERS.md N72
    m = LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, B.y)
    b = m.coef_[0] / sd.values
    M = {"intercept": round(float(m.intercept_[0] - (b * mu.values).sum()), 4), **{c: round(float(v), 4) for c, v in zip(cols, b)},
         "prevMean": round(pm, 2), "n": int(len(B)), "hits": int(B.y.sum()), "seasons": f"{a.first}–{last}"}
    print(f"WR next-year fit, base seasons {a.first}-{last}: {M['n']} seasons of 12+ PPG, {M['hits']} repeated")
    print("  " + " ".join(f"{k} {M[k]:+.4f}" for k in ("intercept", *cols)) + f" | last-season PPG when missing: {M['prevMean']}")
    z = lambda ppg, age, prev: M["intercept"] + M["ppg"] * ppg + M["age"] * age + M["prev"] * prev
    print("  last season the same as this season, by PPG 12 / 14 / 16 / 18 / 20:")
    for age in (24, 26, 28, 30, 32):
        print(f"    age {age}: " + " / ".join(f"{100 / (1 + np.exp(-z(p, age, p))):.0f}%" for p in (12, 14, 16, 18, 20)))
    if a.write:
        path = os.path.join(ROOT, "data/age-curves.json")
        d = json.load(open(path))
        d.setdefault("nextYear", {})["about"] = ("Next-year odds for WRs without a SELL badge: chance of 12+ PPG (8+ games) next season from this "
                                                 "season's PPG, age on Sep 1 of this season, last season's PPG (8+ games) and a flag for no such season "
                                                 "(last-season PPG then prevMean). odds = 1 / (1 + exp(-z)), z = intercept + ppg*PPG + age*age + "
                                                 "prev*prevPPG + noprev*flag. Built by scripts/age/next_year_wr.py; RB and TE keep the sell table.")
        d["nextYear"]["WR"] = M
        open(path, "w").write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
