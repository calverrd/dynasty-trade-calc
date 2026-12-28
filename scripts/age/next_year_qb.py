#!/usr/bin/env python3
"""QB next-year odds (J11; staged Dec 18 2026, not live): the WR formula's form for QBs.

Odds that a QB with 16+ PPG this season (8+ games; 6-point passing TDs) posts 16+ PPG (8+ games) next season, from
this season's PPG, his age on Sep 1 of this season, last season's PPG (8+ games) and a flag for no such season (last
season's PPG then the training mean). Plain logistic regression, L2, C = 1, inputs standardised with pandas' std
(ddof 1, as next_year_wr.py; lab 50 used numpy's ddof 0, Gemini's Dec 12 audit), written back in raw units (nextyear_lib).

On record: lab 50 (scripts/backtests/lab50/, Dec 12, base seasons 2011-2024 each held out) C1: log loss -0.0597 vs
the base rate (Bonferroni percentile -0.0229), 12 of 14 seasons, walk-forward -0.0596, top band said 89 did 86: PASS.
Gemini's workshop (2000-2024): the formula beats PPG alone -0.0228 (90% -0.0351 to -0.0105, 20 of 25), mostly from
2000-10. QB gets no display cap while its 2011+ 90%+ band stays within 5 points (settled Dec 12).

January (after Week 18, J11 / J12 in NOTES), in this order; nothing here is run before then:
    python3 scripts/age/next_year_qb.py RAW_DIR --check          # the age check and the base-season-2025 confirmation
    python3 scripts/age/next_year_qb.py RAW_DIR                  # print the fit (base seasons 2011 to the last done)
    python3 scripts/age/next_year_qb.py RAW_DIR --write          # only after the owner's go: data/age-curves.json nextYear.QB
--check (reported, no rule, Gemini's Dec 12 step): held out by season on base seasons --first .. last - 1, the formula
against PPG alone and PPG + last season; then the confirmation (PLAN: scripts/backtests/jan_age/PLAN.md, J11): a fit
on base seasons --first .. last - 1 scores base season `last` (its next season just finished) once, against the base
rate and PPG alone, with the top band.
Window (CLAUDE.md rule 5): base seasons from 2011, the floor (owner, Dec 28 2026; NUMBERS N235). J12 had 2000; 2010 is read only as
2011's last season.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nextyear_lib as NL  # noqa: E402
from next_year_wr import get  # noqa: E402  (the same fetch, cached in RAW_DIR)

ROOT = os.path.dirname(os.path.dirname(HERE))
MARK = 16.0     # NUMBERS N145: 16+ PPG with 6-point passing TDs (lab 50's QB mark)
C = 1.0         # NUMBERS N145: L2 strength, the WR formula's
FIRST_FINAL = 2026   # the confirmation season's outcome (base season 2025 -> 2026): --check waits for it


def load(raw, first, last):
    gm = pd.read_csv(get(raw, f"{NL.REL}/schedules/games.csv", "games.csv"), low_memory=False)
    done = NL.last_complete(gm)
    last = last if last is not None else done - 1
    fr = [pd.read_csv(get(raw, f"{NL.REL}/stats_player/stats_player_week_{y}.csv", f"stats_{y}.csv"), low_memory=False,
                      usecols=lambda c: c in NL.WEEK_COLS) for y in range(first - 1, last + 2)]
    pl = pd.read_csv(get(raw, f"{NL.REL}/players/players.csv", "players.csv"), low_memory=False)
    return NL.season_table(pd.concat(fr), pl, "QB"), last


def build(ss, first, last):
    return NL.base_rows(ss, MARK, first, last)


def fmt(M):
    return {"intercept": round(M["intercept"], 4), "ppg": round(M["x_ppg"], 4), "age": round(M["age"], 4), "prev": round(M["prev"], 4),
            "noprev": round(M["noprev"], 4), "prevMean": round(M["prevMean"], 2), "n": M["n"], "hits": M["hits"]}


def check(B, last, out=print):
    """The age check (held out, reported) and the one-season confirmation on base season `last`."""
    H = B[B.season < last]; T = B[B.season == last]
    specs = {"formula": NL.COLS, "PPG alone": ["x_ppg"], "PPG + last season": ["x_ppg", "prev", "noprev"]}
    mk = lambda cols: (lambda tr: (lambda te, M=NL.fit(tr, cols, C): NL.predict(M, te)))
    P = {k: NL.held_out(H, mk(c)) for k, c in specs.items()}
    out(f"## Age check (reported, no rule): base seasons {int(H.season.min())}-{int(H.season.max())}, each held out, {len(H)} QB seasons at {MARK:g}+, {int(H.y.sum())} repeated")
    for k in specs:
        out(f"  {k:<18} log loss {NL.logloss(P[k], H.y):.4f}")
    for k in ("PPG alone", "PPG + last season"):
        d, lo, hi, won, n = NL.season_diff_range(H, P["formula"], P[k])
        out(f"  formula - {k}: {d:+.4f} (90% {lo:+.4f} to {hi:+.4f}), better in {won} of {n} seasons")
    if not len(T):
        out(f"## Confirmation: no QB at {MARK:g}+ in base season {last}"); return None
    M = NL.fit(H, NL.COLS, C); p = NL.predict(M, T)
    base = float(H.y.mean()); pa = NL.predict(NL.fit(H, ["x_ppg"], C), T)
    r = dict(n=len(T), hits=int(T.y.sum()), formula=NL.logloss(p, T.y), base_rate=NL.logloss(np.full(len(T), base), T.y), ppg_alone=NL.logloss(pa, T.y))
    r["confirmed"] = r["formula"] < r["base_rate"]
    # owner's tiebreak (Dec 18, jan_age/PLAN.md): the formula if it beats the base rate and PPG alone, else PPG alone if
    # it beats the base rate, else nothing
    r["ship"] = "formula" if r["formula"] < min(r["base_rate"], r["ppg_alone"]) else "PPG alone" if r["ppg_alone"] < r["base_rate"] else "nothing"
    out(f"## Confirmation, base season {last} (outcome {last + 1}), scored once by a fit on {int(H.season.min())}-{int(H.season.max())}: "
        f"{r['n']} QBs, {r['hits']} repeated")
    out(f"  log loss: formula {r['formula']:.4f}, base rate ({base:.0%}) {r['base_rate']:.4f}, PPG alone {r['ppg_alone']:.4f}"
        f" -> ships: {r['ship']} (the formula if it beats the base rate and PPG alone)")
    n, said, did = NL.band(p, T.y.values, 0.85)
    out(f"  85%+ said {said:.0f}% did {did:.0f}% (n {n}); every QB: said {100 * p.mean():.0f}% did {100 * T.y.mean():.0f}%")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--first", type=int, default=2011)      # the floor (rule 5, NUMBERS N235; was 2000)
    ap.add_argument("--last", type=int, default=None, help="last base season (default: the last one whose next season is complete)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--allow-early", action="store_true", help="run --check before the confirmation season is final")
    a = ap.parse_args()
    os.makedirs(a.raw, exist_ok=True)
    ss, last = load(a.raw, a.first, a.last)
    B = build(ss, a.first, last)
    if a.check and last + 1 < FIRST_FINAL and not a.allow_early:
        sys.exit(f"--check scores base season {last} (outcome {last + 1}); J11 confirms on base season {FIRST_FINAL - 1}, "
                 f"so it waits for the {FIRST_FINAL} season to be final (--allow-early to override)")
    if a.check:
        check(B, last)
        return
    M = fmt(NL.fit(B, NL.COLS, C)); M["seasons"] = f"{a.first}–{last}"
    print(f"QB next-year fit, base seasons {a.first}-{last}: {M['n']} seasons of {MARK:g}+ PPG (6-pt TDs), {M['hits']} repeated")
    print("  " + " ".join(f"{k} {M[k]:+.4f}" for k in ("intercept", "ppg", "age", "prev", "noprev")) + f" | last-season PPG when missing: {M['prevMean']}")
    z = lambda ppg, age, prev: M["intercept"] + M["ppg"] * ppg + M["age"] * age + M["prev"] * prev
    for age in (24, 27, 30, 33, 36):
        print(f"    age {age}: " + " / ".join(f"{100 / (1 + np.exp(-z(p, age, p))):.0f}%" for p in (16, 18, 20, 22, 24)))
    if a.write:
        path = os.path.join(ROOT, "data/age-curves.json")
        d = json.load(open(path))
        d.setdefault("nextYear", {})["QB"] = dict(M, mark=MARK, scoring="PPR with 6-point passing TDs")
        open(path, "w").write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        print("wrote", path, "(nextYear.QB; the page reads it only once index.html's nextYearInfo has a QB branch)")


if __name__ == "__main__":
    main()
