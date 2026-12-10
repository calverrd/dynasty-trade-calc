#!/usr/bin/env python3
"""Streamers: players to start in a pinch this week -> data/streamers.json, plus a frozen copy of every run's list in
data/streamlog/<season>-w<WW>.json (graded later by scripts/proj/stream_grade.py). Weekly Report -> Streamers tab.

Built on the newest projection snapshot (data/projlog/<season>-w<week>.json, written by build_proj.py the same run),
so the list, its projections and the grade all come from the same frozen numbers.

Who is listed (the pick rule; graded every week, not backtested yet):
  - this week's projection = the blend the site shows, in PPR (Sleeper + w x (ours - Sleeper), w per position from
    the snapshot; QBs ranked on 4-pt passing TDs, the 6-pt number is kept for display)
  - healthy at the run (Sleeper status not Out / Doubtful / IR / PUP / Suspended / NA / COV / NFI), team still to play
  - his rank at the position this week (healthy projected players only) inside the "pinch" band:
    QB 13-28, RB 25-45, WR 30-55, TE 10-20 (BAND below)
  - tiers by Sleeper's owned % for the week (api.sleeper.app/players/nfl/research): 80+, 50-80, 20-50, under 20
"If he sits" plays (CONT): a depth-chart starter (QB / RB / TE / each WR spot, order 1) listed Questionable,
  Doubtful or Out at the run, and the healthy player behind him at the same spot, if the backup projects CONT_FLOOR+
  or averaged 1.5x it in xFP in 2+ games the starter missed. Shown with what the backup did this season in games the
  starter missed and in games they both played. Kept apart from the main list (and out of it) and graded apart.
Reasons (keys, frozen with each run so they can be graded):
  riser    on this week's Weekly Report role-riser list
  usage    xFP per game over his last 3 games at or above USE_LINE (QB 17, RB 12, WR 11, TE 8)
  usage_up last-3 xFP per game 3+ over his season's (5+ games)
  matchup  the opponent allows a top-8 PPR points a game to his position (season, all players at the position)
  total    his team's implied total is top 8 on the week's slate (betting line)
  legs     QB with 4+ rushing points a game this season
  i10      RB with 3+ carries inside the 10 over the last 3 weeks (Weekly Report)
D/ST: our Schedule Edge D/ST projection (data/projlog/*-kdst.json, standard scoring), owned under 80%.

Usage: python scripts/proj/build_streamers.py RAW_DIR DATA_DIR
  RAW_DIR: build_proj.py's download folder (games.csv for kickoff days; optional)
  STREAM_RESEARCH=<file>: read Sleeper's owned % from a file instead of the web (tests)
  STREAM_WEEK / STREAM_RUN: build an earlier week / snapshot (tests only: the depth chart and owned % are today's)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

RAW, DATA = sys.argv[1], sys.argv[2]
BAND = {"QB": (13, 28), "RB": (25, 45), "WR": (30, 55), "TE": (10, 20)}
USE_LINE = {"QB": 17.0, "RB": 12.0, "WR": 11.0, "TE": 8.0}
CONT_FLOOR = {"QB": 10.0, "RB": 6.0, "WR": 5.0, "TE": 5.0}   # a backup is listed if he projects this much, or averaged 1.5x it in xFP in 2+ games without the starter
HURT = ("Out", "Doubtful", "IR", "PUP", "Sus", "NA", "COV", "NFI")
CONT_ST = ("Questionable", "Doubtful", "Out")
RESEARCH = "https://api.sleeper.app/players/nfl/research/regular/{s}/{w}"
COLS = ["sid", "n", "pos", "tm", "opp", "home", "day", "proj", "proj6", "rk", "st", "own", "start", "tier", "imp", "imp_rk",
        "mu", "mu_rk", "xfp3", "xfps", "ppg3", "snp3", "tsh3", "rsh3", "qrush", "g", "keys"]
CCOLS = ["sid", "n", "pos", "tm", "opp", "home", "day", "proj", "rk", "own", "tier", "starter", "starter_sid", "starter_st",
         "n_wo", "xfp_wo", "ppg_wo", "n_w", "xfp_w", "ppg_w"]
DCOLS = ["tm", "opp", "home", "day", "proj", "own"]


def load(p, default=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def r1(x):
    return None if x is None else round(float(x), 1)


def tier_of(own):
    if own is None:
        return "na"
    return "hi" if own >= 80 else "a" if own >= 50 else "b" if own >= 20 else "c"


def ppr(r, ci):
    g = lambda k: float(r[ci[k]] or 0) if k in ci else 0.0
    return (g("py") * 0.04 + g("ptd") * 4 - g("int") * 2 + g("p2") * 2 + g("ry") * 0.1 + g("rtd") * 6 + g("r2") * 2
            + g("rec") + g("cy") * 0.1 + g("ctd") * 6 + g("c2") * 2 - g("fl") * 2 + g("sttd") * 6)


def save(path, obj):
    """Write JSON whole or not at all (a failed run never leaves a half-written file for the commit step)."""
    txt = json.dumps(obj, separators=(",", ":"), allow_nan=False)
    with open(path + ".tmp", "w") as f:
        f.write(txt)
    os.replace(path + ".tmp", path)


def snap_file(season, week, suffix=""):
    """build_proj.py / kdst_log.py write zero-padded weeks (2026-w05.json); read an unpadded name too."""
    for name in (f"{season}-w{week:02d}{suffix}.json", f"{season}-w{week}{suffix}.json"):
        p = os.path.join(DATA, "projlog", name)
        if os.path.exists(p):
            return p
    return os.path.join(DATA, "projlog", f"{season}-w{week:02d}{suffix}.json")


SL_TEAM = {"LAR": "LA"}   # Sleeper team codes -> nflverse (depth-chart.json is Sleeper's; snapshots and lines are nflverse)
NV_TEAM = {"LA": "LAR"}   # nflverse -> Sleeper (D/ST ids and owned % keys are Sleeper's)


def research(season, week):
    f = os.environ.get("STREAM_RESEARCH")
    try:
        if f:
            return load(f, {}) or {}
        req = urllib.request.Request(RESEARCH.format(s=season, w=week), headers={"User-Agent": "dynasty-trade-calc"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        return d if isinstance(d, dict) else {}
    except Exception as e:   # the list still builds, without tiers
        print(f"streamers: no owned % ({e})")
        return {}


def kick_days(season, week):
    """team -> 'Thu' / 'Fri' / 'Sat' / 'Sun' / 'Mon' from games.csv (optional)."""
    p = os.path.join(RAW, "games.csv")
    if not os.path.exists(p):
        return {}
    import pandas as pd
    g = pd.read_csv(p, low_memory=False)
    g = g[(g.season == season) & (g.week == week)]
    out = {}
    for r in g.itertuples():
        try:
            d = datetime.strptime(str(r.gameday), "%Y-%m-%d").strftime("%a")
        except ValueError:
            continue
        out[r.home_team] = out[r.away_team] = d
    return out


def main():
    pj = load(os.path.join(DATA, "proj.json"))
    if not pj:
        print("streamers: no data/proj.json"); return
    season, week = int(pj["season"]), int(os.environ.get("STREAM_WEEK") or pj["week"])   # STREAM_WEEK / STREAM_RUN: tests only
    log = load(snap_file(season, week))
    if not log or not log.get("snaps"):
        print(f"streamers: no projection snapshot for {season} week {week}"); return
    snaps = sorted(log["snaps"], key=lambda s: s["run"])
    snap = next((s for s in snaps if s["run"] == os.environ.get("STREAM_RUN")), snaps[-1])
    blend, run, teams = log["blend"], snap["run"], set(snap["teams"])

    # games: opponent, home, implied totals (posted lines only)
    lines = load(os.path.join(DATA, "lines.json"), {}) or {}
    lc = {c: i for i, c in enumerate(lines.get("cols", []))}
    opp, home, imp = {}, {}, {}
    for g in lines.get("g", []):
        if g[lc["w"]] != week:
            continue
        h, a, sp, tot = g[lc["home"]], g[lc["away"]], g[lc["spread"]], g[lc["total"]]
        opp[h], opp[a], home[h], home[a] = a, h, True, False
        if sp is not None and tot is not None:
            imp[h], imp[a] = (tot + sp) / 2, (tot - sp) / 2
    imp_rk = {t: i + 1 for i, (t, _) in enumerate(sorted(imp.items(), key=lambda kv: -kv[1]))}
    days = kick_days(season, week)

    # season stats before this week: usage, PPR allowed by each defense to each position
    st = load(os.path.join(DATA, "stats", f"{season}.json"), {}) or {}
    ci = {c: i for i, c in enumerate(st.get("cols", []))}
    by_sid, by_gid = {}, {}
    team_car = {}
    allow = {}   # (pos, defense) -> {week: points}
    for gid, pl in (st.get("players") or {}).items():
        rows = [r for r in pl["rows"] if r[ci["w"]] < week]
        if not rows:
            continue
        pos = pl.get("pos")
        rec = {"n": pl["n"], "pos": pos, "rows": rows}
        by_gid[gid] = rec
        if pl.get("sl"):
            by_sid[str(pl["sl"])] = rec
        for r in rows:
            k = (r[ci["tm"]], r[ci["w"]])
            team_car[k] = team_car.get(k, 0) + float(r[ci["car"]] or 0)
            if pos in BAND:
                a = allow.setdefault((pos, r[ci["opp"]]), {})
                a[r[ci["w"]]] = a.get(r[ci["w"]], 0.0) + ppr(r, ci)
    mu, mu_rk = {}, {}
    for pos in BAND:
        per = {d: sum(v.values()) / len(v) for (p, d), v in allow.items() if p == pos and v}
        mu[pos] = per
        mu_rk[pos] = {d: i + 1 for i, (d, _) in enumerate(sorted(per.items(), key=lambda kv: -kv[1]))}

    def usage(rec):
        rows = sorted(rec["rows"], key=lambda r: r[ci["w"]])
        l3 = rows[-3:]
        mean = lambda xs: sum(xs) / len(xs) if xs else None
        xf = lambda rs: [float(r[ci["xfp"]]) for r in rs if r[ci["xfp"]] is not None]
        rsh = [float(r[ci["car"]] or 0) / team_car[(r[ci["tm"]], r[ci["w"]])] for r in l3 if team_car.get((r[ci["tm"]], r[ci["w"]]))]
        qr = [float(r[ci["ry"]] or 0) * 0.1 + float(r[ci["rtd"]] or 0) * 6 for r in rows]
        return {"xfp3": mean(xf(l3)), "xfps": mean(xf(rows)), "ppg3": mean([ppr(r, ci) for r in l3]),
                "snp3": mean([float(r[ci["snpp"]] or 0) for r in l3]), "tsh3": mean([100 * float(r[ci["tsh"]] or 0) for r in l3]),
                "rsh3": None if not rsh else 100 * mean(rsh), "qrush": mean(qr) if rec["pos"] == "QB" else None, "g": len(rows),
                "weeks": {r[ci["w"]]: r for r in rows}}

    # this week's Weekly Report (role risers, carries inside the 10)
    rep = load(os.path.join(DATA, "reports", f"{season}-w{week:02d}.json")) or load(os.path.join(DATA, "reports", f"{season}-w{week}.json")) or {}
    import re
    norm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(s).lower()))   # suffixes dropped (Gemini)
    risers = {(norm(m["n"]), m["tm"]) for m in rep.get("up", []) if rep.get("week") == week}
    i10 = {(norm(x[0]), x[2]) for x in rep.get("i10", []) if rep.get("week") == week and x[1] == "RB" and x[3] >= 3}

    names = (load(os.path.join(DATA, "sleeper-names.json"), {}) or {}).get("p", {})
    res = research(season, week)
    own = lambda sid: (res.get(str(sid)) or {}).get("owned")
    started = lambda sid: (res.get(str(sid)) or {}).get("started")

    # projections at the run: blend in PPR (QB 4-pt), healthy only, ranked within position
    P = {}
    for sid, r in snap["p"].items():
        pos, tm, stat = r[6], r[5], str(r[4] or "")
        if pos not in BAND or not tm or tm not in teams or stat.startswith(HURT):
            continue
        w = float(blend.get(pos, 0))
        pr = r[2] + w * (r[0] - r[2]) if r[0] is not None and r[2] is not None else r[2] if r[2] is not None else r[0]
        p6 = r[3] + w * (r[1] - r[3]) if pos == "QB" and r[1] is not None and r[3] is not None else None
        if pr is None:
            continue
        P[sid] = {"pos": pos, "tm": tm, "st": stat, "proj": pr, "proj6": p6}
    for pos in BAND:
        ids = sorted((s for s in P if P[s]["pos"] == pos), key=lambda s: -P[s]["proj"])
        for i, s in enumerate(ids):
            P[s]["rk"] = i + 1

    # "if he sits": depth-chart starters listed Q / D / Out at this run, and who's behind them
    dc = load(os.path.join(DATA, "depth-chart.json"), {}) or {}
    dci = {c: i for i, c in enumerate(dc.get("cols", []))}
    cont = []
    for tm0, L in (dc.get("teams") or {}).items():
        tm = SL_TEAM.get(tm0, tm0)   # Sleeper's LAR = nflverse LA
        if tm not in teams:
            continue
        slots = {}
        for e in L:
            slots.setdefault(e[dci["slot"]], []).append(e)
        for slot, es in slots.items():
            es.sort(key=lambda e: e[dci["o"]])
            s0 = es[0]
            s0sid = str(s0[dci["sid"]])
            # (Gemini) the run's own Sleeper status when the snapshot has him (a cleared tag is "", not stale); else the depth chart's
            s0st = str(snap["p"][s0sid][4] or "") if s0sid in snap["p"] else str(s0[dci["inj"]] or "")
            if not s0st.startswith(CONT_ST):
                continue
            bk = next((e for e in es[1:] if str(e[dci["sid"]]) in P), None)
            if not bk:
                continue
            bsid = str(bk[dci["sid"]])
            q = P[bsid]
            bu = by_sid.get(bsid) or by_gid.get(str(bk[dci["gid"]]))
            su = by_sid.get(s0sid) or by_gid.get(str(s0[dci["gid"]]))
            swk = {r[ci["w"]] for r in su["rows"]} if su else set()
            wo, wi = [], []
            if bu:
                for r in bu["rows"]:
                    (wi if r[ci["w"]] in swk else wo).append(r)
            def mx(rs):   # xFP per game over the games that have one; None when none do
                xs = [float(r[ci["xfp"]]) for r in rs if r[ci["xfp"]] is not None]
                return sum(xs) / len(xs) if xs else None
            mp = lambda rs: (sum(ppr(r, ci) for r in rs) / len(rs)) if rs else None
            xwo = mx(wo)
            if q["proj"] < CONT_FLOOR[q["pos"]] and not (len(wo) >= 2 and xwo is not None and xwo >= 1.5 * CONT_FLOOR[q["pos"]]):
                continue
            cont.append([bsid, names.get(bsid, [bk[dci["n"]]])[0], q["pos"], tm, opp.get(tm), home.get(tm), days.get(tm),
                         r1(q["proj"]), q.get("rk"), own(bsid), tier_of(own(bsid)), s0[dci["n"]], s0sid, s0st,
                         len(wo), r1(xwo), r1(mp(wo)), len(wi), r1(mx(wi)), r1(mp(wi))])
    cont.sort(key=lambda c: -(c[7] or 0))
    cont_ids = {c[0] for c in cont}

    rows = []
    for sid, q in P.items():
        lo, hi = BAND[q["pos"]]
        if not (lo <= q["rk"] <= hi) or sid in cont_ids:
            continue
        nm = names.get(sid, [None])[0] or (by_sid.get(sid) or {}).get("n") or sid
        u = usage(by_sid[sid]) if sid in by_sid else {}
        tm, pos, o = q["tm"], q["pos"], opp.get(q["tm"])
        keys = []
        if (norm(nm), tm) in risers: keys.append("riser")
        if u.get("xfp3") is not None and u["xfp3"] >= USE_LINE[pos]: keys.append("usage")
        if u.get("xfp3") is not None and u.get("xfps") is not None and u.get("g", 0) >= 5 and u["xfp3"] - u["xfps"] >= 3: keys.append("usage_up")
        mrk = mu_rk[pos].get(o)
        if mrk is not None and mrk <= 8: keys.append("matchup")
        if imp_rk.get(tm) is not None and imp_rk[tm] <= 8: keys.append("total")
        if pos == "QB" and (u.get("qrush") or 0) >= 4: keys.append("legs")
        if pos == "RB" and (norm(nm), tm) in i10: keys.append("i10")
        rows.append([sid, nm, pos, tm, o, home.get(tm), days.get(tm), r1(q["proj"]), r1(q["proj6"]), q["rk"],
                     q["st"] or None, own(sid), started(sid), tier_of(own(sid)), r1(imp.get(tm)), imp_rk.get(tm),
                     r1(mu[pos].get(o)), mrk, r1(u.get("xfp3")), r1(u.get("xfps")), r1(u.get("ppg3")), r1(u.get("snp3")),
                     r1(u.get("tsh3")), r1(u.get("rsh3")), r1(u.get("qrush")), u.get("g", 0), keys])
    rows.sort(key=lambda r: (["QB", "RB", "WR", "TE"].index(r[2]), -r[7]))

    # D/ST: our Schedule Edge projection (standard scoring) from the same run's K / D/ST snapshot when there is one
    dst = []
    kd = load(snap_file(season, week, "-kdst"))
    if kd and kd.get("snaps"):
        ks = sorted(kd["snaps"], key=lambda s: s["run"])
        k = next((s for s in reversed(ks) if s["run"] <= run), ks[-1])
        for tm, v in k["t"].items():
            o_ = own(NV_TEAM.get(tm, tm))   # owned % is keyed by Sleeper's code (LAR)
            if tm in teams and v[2] is not None and (o_ is None or o_ < 80):
                dst.append([tm, opp.get(tm), home.get(tm), days.get(tm), r1(v[2]), o_])
        dst.sort(key=lambda d: -d[4])
        dst = dst[:10]

    out = {"season": season, "week": week, "run": run, "built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "owned": bool(res), "rule": {"band": BAND, "use_line": USE_LINE, "blend": blend, "cont_floor": CONT_FLOOR},
           "note": __doc__.split("\n\n")[0], "cols": COLS, "rows": rows, "ccols": CCOLS, "cont": cont, "dcols": DCOLS, "dst": dst}
    save(os.path.join(DATA, "streamers.json"), out)

    # freeze this run for grading (one entry per projection run; a re-run of the same snapshot replaces it)
    os.makedirs(os.path.join(DATA, "streamlog"), exist_ok=True)
    lp = os.path.join(DATA, "streamlog", f"{season}-w{week:02d}.json")
    lg = load(lp) or {"season": season, "week": week, "fields": ["sid", "pos", "tm", "tier", "rk", "proj", "keys"],
                       "cfields": ["sid", "pos", "tm", "tier", "rk", "proj", "starter_sid", "starter_st"], "snaps": []}
    lg["snaps"] = [s for s in lg["snaps"] if s["run"] != run] + [{
        "run": run, "teams": sorted(teams),
        "rows": [[r[0], r[2], r[3], r[13], r[9], r[7], r[26]] for r in rows],
        "cont": [[c[0], c[2], c[3], c[10], c[8], c[7], c[12], c[13]] for c in cont]}]
    lg["snaps"].sort(key=lambda s: s["run"])
    save(lp, lg)
    by = {}
    for r in rows:
        by[r[13]] = by.get(r[13], 0) + 1
    print(f"streamers: {season} week {week}, run {run}: {len(rows)} listed {by}, {len(cont)} if-he-sits, {len(dst)} D/ST, owned % {'yes' if res else 'no'}")


if __name__ == "__main__":
    main()
