#!/usr/bin/env python3
"""Short-lead WR rain grader (shadow; built Dec 18 2026, run after Week 18 on Weeks 15-18). Writes only OUT_FILE.

data/weatherlog/<season>-w<week>.json holds, per game, the last forecast pulled before kickoff (weather.merge_log keeps
it) and, per WR, `base` (the builder's number) and `with_rain` (base + the shadow rain terms, b_wr). Graded against
nflverse's PPR box score (stats_<season>.csv, regular season), only games whose forecast is status "ok" and was pulled
before kickoff (lead_hours > 0); a week is graded once every game has box scores.
Splits: rain class (heavy if rain_heavy > 0, light if rain_light > 0, else dry) x lead time at the pull (LEADS).
Measures: rows, MAE of base and with_rain, their paired difference (game-cluster bootstrap 3,000, 90%), and the mean
miss of base (actual - base): a real rain effect shows as a negative mean miss in rain games next to dry games'.
usage: python3 -I grade_rain.py REPO RAW_DIR SEASON WEEKS OUT_FILE    (WEEKS like 15-18; RAW_DIR has stats_<season>.csv)
"""
from __future__ import annotations

import json, os, sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

LEADS = [(0, 6, "< 6 h"), (6, 24, "6-24 h"), (24, 1e9, "24 h +")]   # hand-set for this grader: kickoff-day / day before / earlier
NB = 3000


def rain_class(g):
    return "heavy" if (g.get("rain_heavy") or 0) > 0 else "light" if (g.get("rain_light") or 0) > 0 else "dry"


def lead_class(h):
    return next(lab for lo, hi, lab in LEADS if lo < h <= hi) if h is not None and h > 0 else None


def week_rows(doc, act):
    """Rows for one week's log: one per WR in a usable game. act: {gsis id: PPR}. Also returns skip counts."""
    cols = doc.get("wr_cols") or ["player_id", "name", "team", "base", "with_rain"]
    by_team, skip = {}, dict(failed=0, after_kickoff=0, no_box_score=0)
    for key, g in (doc.get("games") or {}).items():
        if str(g.get("status", "")) != "ok":
            skip["failed"] += 1; continue
        if lead_class(g.get("lead_hours")) is None:
            skip["after_kickoff"] += 1; continue
        for t in (g.get("home"), g.get("away")):
            by_team[t] = (key, g)
    out = []
    for r in doc.get("wr") or []:
        d = dict(zip(cols, r)); gk = by_team.get(d["team"])
        if not gk:
            continue
        if d["player_id"] not in act:
            skip["no_box_score"] += 1; continue
        key, g = gk
        out.append(dict(week=doc.get("week"), game=key, pid=d["player_id"], base=float(d["base"]), with_rain=float(d["with_rain"]),
                        actual=act[d["player_id"]], rain=rain_class(g), lead=lead_class(g.get("lead_hours"))))
    return out, skip


def load_actuals(raw, season, week, teams=()):
    """{gsis id: PPR} for the week, or None until every team in `teams` has box scores."""
    f = os.path.join(raw, f"stats_{season}.csv")
    if not os.path.exists(f):
        return None
    st = pd.read_csv(f, low_memory=False)
    st = st[(st.week == week) & (st.season_type == "REG")] if "season_type" in st.columns else st[st.week == week]
    tcol = "team" if "team" in st.columns else "recent_team"
    if not len(st) or not set(teams) <= set(st[tcol].astype(str)):
        return None
    return dict(zip(st.player_id.astype(str), pd.to_numeric(st.fantasy_points_ppr, errors="coerce").fillna(0)))


def summarise(D, rng):
    L = []
    say = L.append
    say("rain   lead      rows  games   MAE base  MAE rain   diff (rain - base) [90%]       mean miss of base")
    for rain in ("heavy", "light", "dry"):
        for lead in [lab for _, _, lab in LEADS] + ["all"]:
            X = D[(D.rain == rain) & ((D.lead == lead) if lead != "all" else True)]
            if not len(X):
                continue
            d = (X.with_rain - X.actual).abs() - (X.base - X.actual).abs()
            W = d.groupby(X.game + X.week.astype(str)).agg(["sum", "count"]).values
            ix = rng.integers(0, len(W), (NB, len(W))); bs = W[ix, 0].sum(1) / W[ix, 1].sum(1)
            say(f"{rain:<6} {lead:<8} {len(X):>5}  {X.game.nunique() if lead != 'all' else (X.game + X.week.astype(str)).nunique():>5}   "
                f"{(X.base - X.actual).abs().mean():8.3f}  {(X.with_rain - X.actual).abs().mean():8.3f}   "
                f"{d.mean():+.3f} [{np.percentile(bs, 5):+.3f}, {np.percentile(bs, 95):+.3f}]   {(X.actual - X.base).mean():+.3f}")
    return L


def main(argv):
    repo, raw, season, wk, out = argv[1], argv[2], int(argv[3]), argv[4], argv[5]
    a, b = (int(x) for x in wk.split("-")) if "-" in wk else (int(wk), int(wk))
    rng = np.random.default_rng(71); rows, L = [], []
    L.append(f"# Short-lead WR rain grade, {season} Weeks {a}-{b}, run {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%MZ')} (shadow)")
    for w in range(a, b + 1):
        f = os.path.join(repo, "data", "weatherlog", f"{season}-w{w}.json")
        if not os.path.exists(f):
            L.append(f"Week {w}: no weather log"); continue
        doc = json.load(open(f))
        teams = {t for g in (doc.get("games") or {}).values() for t in (g.get("home"), g.get("away")) if t}
        act = load_actuals(raw, season, w, teams)
        if act is None:
            L.append(f"Week {w}: box scores incomplete"); continue
        r, skip = week_rows(doc, act); rows += r
        L.append(f"Week {w}: {len(r)} WR rows; b_wr {doc.get('b_wr')}; games skipped {skip}")
    D = pd.DataFrame(rows)
    if D.empty:
        L.append("\nNo graded rows yet.")
    else:
        L.append(f"\nrows {len(D)}: " + ", ".join(f"{k} {v}" for k, v in D.rain.value_counts().items()))
        L += [""] + summarise(D, rng)
        L.append("\n## Where I'd look hardest for my own error")
        L.append("- Each game keeps one forecast (the last before kickoff), so a lead-time split compares different games, not one game's forecasts.")
        L.append("- Rain games in four weeks are few; a range that crosses 0 is the expected outcome, not a verdict.")
    txt = "\n".join(L) + "\n"; open(out, "w").write(txt); print(txt)


if __name__ == "__main__":
    main(sys.argv)
