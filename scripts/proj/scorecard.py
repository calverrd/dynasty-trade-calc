#!/usr/bin/env python3
"""Live weekly projection scorecard -> data/proj-scorecard.json

Grades the frozen pre-kickoff snapshots in data/projlog/<season>-w<week>.json (written by build_proj.py on every
Tue / Thu / Sat / Sun run) against the week's real box scores, for our model, Sleeper, and the blend the site shows.

Leak-free rules:
  - Each team is graded from its LAST snapshot taken before its own kickoff (games.csv gameday + gametime, ET).
    Teams with no pre-kickoff snapshot that week are skipped (e.g. Week 13's Thursday game, played before the first
    snapshot existed).
  - "first" = the week's earliest snapshot (usually Tuesday) for the same players, to measure weekday vs closing
    lines on an identical pool.
  - Players marked Out / IR / Suspended / PUP in that snapshot are dropped; everyone else who recorded a stat line
    counts, including players hurt during the game.
  - A week is graded only once every scheduled game has a final score AND box-score rows for both teams.
  - Every run re-grades every completed week from scratch and overwrites the file, so late Monday-night stats and
    Mon-Wed stat corrections are picked up on the next run.
Metrics per position: MAE, RMSE, mean bias (projection - actual; positive = projected too high), start/sit (pairs
inside the weekly decision tiers, ranked by Sleeper: QB 8-16, RB 15-36, WR 20-48, TE 6-16), for PPR and, for QBs,
6-pt passing TDs. The blend matches the page: Sleeper + w x (ours - Sleeper), w per position from proj.json.

Usage: python scripts/proj/scorecard.py RAW_DIR DATA_DIR   (RAW_DIR = build_proj.py's download folder)
"""
from __future__ import annotations

import glob
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

RAW, DATA = sys.argv[1], sys.argv[2]
TIERS = {"QB": (8, 16), "RB": (15, 36), "WR": (20, 48), "TE": (6, 16)}
OUT_ST = ("Out", "IR", "Sus", "PUP", "Suspended")
ET = ZoneInfo("America/New_York")


def kickoffs(games, season, week):
    g = games[(games.season == season) & (games.week == week) & (games.game_type == "REG")]
    ko = {}
    done = len(g) > 0 and g.home_score.notna().all()
    for r in g.itertuples():
        try:   # (Dec 2026 audit) a TBD / missing kickoff (Week 18 flex) skips that game instead of failing the run
            t = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue   # its teams have no kickoff, so they land in teams_skipped (same as kdst_log.py)
        ko[r.home_team] = ko[r.away_team] = t
    return ko, done, set(g.home_team) | set(g.away_team)


def grade(df, cols):
    """df: rows with pos, actual, and projection columns; returns metrics per position + ALL."""
    out = {}
    for pos in ["QB", "RB", "WR", "TE", "ALL"]:
        g = df if pos == "ALL" else df[df.pos == pos]
        if g.empty:
            continue
        m = {"n": int(len(g))}
        for c in cols:
            e = g[c] - g.actual
            m[c] = {"mae": round(float(e.abs().mean()), 3), "rmse": round(float(np.sqrt((e ** 2).mean())), 3), "bias": round(float(e.mean()), 3)}
        if pos != "ALL":
            lo, hi = TIERS[pos]
            t = g.sort_values("sleeper", ascending=False).iloc[lo - 1:hi]
            y = t.actual.to_numpy(); iu = np.triu_indices(len(t), 1); dy = (y[:, None] - y[None, :])[iu]
            for c in cols:
                q = t[c].to_numpy(); dq = (q[:, None] - q[None, :])[iu]; ok = (dy != 0) & (dq != 0)
                m[c]["ss"] = round(float(((dy > 0) == (dq > 0))[ok].mean()), 3) if ok.any() else None
                m[c]["ss_n"] = int(ok.sum())
        out[pos] = m
    return out


def main():
    games = pd.read_csv(os.path.join(RAW, "games.csv"), low_memory=False)
    ids = pd.read_csv(os.path.join(RAW, "db_playerids.csv"), low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
    ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce")
    ids = ids[ids.sleeper_id.notna()]   # (Dec 2026 audit) non-numeric ids dropped before mapping (they mapped to NaN)
    g2s = dict(zip(ids.gsis_id.astype(str), ids.sleeper_id.astype(int).astype(str)))
    weeks = {}
    for f in sorted(glob.glob(os.path.join(DATA, "projlog", "*.json"))):
        if f.endswith("-kdst.json"):   # (Dec 2026 audit) K / D/ST snapshots share the folder; kdst_log.py grades those
            continue
        log = json.load(open(f))
        if "blend" not in log:
            continue
        season, week, w = int(log["season"]), int(log["week"]), log["blend"]
        ko, done, teams = kickoffs(games, season, week)
        sf = os.path.join(RAW, f"stats_{season}.csv")
        if not done or not os.path.exists(sf):
            weeks[f"{season}-{week}"] = {"season": season, "week": week, "status": "waiting for final scores"}
            continue
        st = pd.read_csv(sf, low_memory=False)
        st = st[(st.week == week) & (st.season_type == "REG")] if "season_type" in st.columns else st[st.week == week]
        tcol = "team" if "team" in st.columns else "recent_team"
        if not teams <= set(st[tcol].astype(str)):
            weeks[f"{season}-{week}"] = {"season": season, "week": week, "status": "box scores incomplete"}
            continue
        num = lambda c: pd.to_numeric(st[c], errors="coerce").fillna(0) if c in st.columns else 0
        st = st.assign(ppr=num("fantasy_points_ppr"),
                       qb6=num("passing_yards") * 0.04 + num("passing_tds") * 6 - num("passing_interceptions") * 4 + num("rushing_yards") * 0.1
                       + num("rushing_tds") * 6 - 2 * (num("rushing_fumbles_lost") + num("receiving_fumbles_lost") + num("sack_fumbles_lost")))
        act = {g2s[str(p)]: (a, b) for p, a, b in zip(st.player_id, st.ppr, st.qb6) if str(p) in g2s}
        snaps = sorted(log["snaps"], key=lambda s: s["run"])
        runs = [datetime.strptime(s["run"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc) for s in snaps]
        rows = []
        for sid, (a_ppr, a_qb6) in act.items():
            # final = last snapshot before this player's team kicked off; first = the week's earliest snapshot
            row = None
            for s, t in zip(snaps, runs):
                r = s["p"].get(sid)
                if r is None:
                    continue
                tm = r[5]
                if tm and tm in ko and t < ko[tm]:
                    row = (r, s["run"])
            first = next((s["p"][sid] for s, t in zip(snaps, runs) if sid in s["p"] and s["p"][sid][5] in ko and t < ko[s["p"][sid][5]]), None)
            if row is None or first is None:
                continue
            r, run = row
            if r[0] is None or r[2] is None or str(r[4]).startswith(OUT_ST) or r[6] not in TIERS:
                continue
            pos, wt = r[6], float(w.get(r[6], 0))
            rec = dict(sid=sid, pos=pos, tm=r[5], actual=a_ppr, ours=r[0], sleeper=r[2], blend=r[2] + wt * (r[0] - r[2]), run=run)
            f0 = first
            if f0[0] is not None and f0[2] is not None:
                rec.update(ours_first=f0[0], sleeper_first=f0[2], blend_first=f0[2] + wt * (f0[0] - f0[2]))
            if pos == "QB" and r[1] is not None and r[3] is not None:
                rec.update(actual6=a_qb6, ours6=r[1], sleeper6=r[3], blend6=r[3] + wt * (r[1] - r[3]))
            rows.append(rec)
        df = pd.DataFrame(rows)
        if df.empty:
            weeks[f"{season}-{week}"] = {"season": season, "week": week, "status": "no graded players"}
            continue
        wk = {"season": season, "week": week, "status": "graded", "players": int(len(df)),
              "teams_skipped": sorted(teams - set(df.tm)),
              "final": grade(df, ["ours", "sleeper", "blend"])}
        fd = df.dropna(subset=["ours_first"])
        if len(fd) and len(snaps) > 1:
            wk["first_vs_final"] = {"first_run": snaps[0]["run"], "n": int(len(fd)),
                                    "first": grade(fd.assign(ours=fd.ours_first, sleeper=fd.sleeper_first, blend=fd.blend_first), ["ours", "sleeper", "blend"]),
                                    "final": grade(fd, ["ours", "sleeper", "blend"])}
        q = df.dropna(subset=["ours6"]) if "ours6" in df.columns else pd.DataFrame()
        if len(q):
            wk["qb_6pt"] = grade(q.assign(actual=q.actual6, ours=q.ours6, sleeper=q.sleeper6, blend=q.blend6), ["ours", "sleeper", "blend"])["QB"]
        weeks[f"{season}-{week}"] = wk
    out = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "note": __doc__.split("\n\n")[1], "weeks": weeks}
    with open(os.path.join(DATA, "proj-scorecard.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"), allow_nan=False)
    print(f"scorecard: {sum(1 for v in weeks.values() if v.get('status') == 'graded')} graded week(s), {len(weeks)} logged")


if __name__ == "__main__":
    main()
