#!/usr/bin/env python3
"""J14: the Jan 11 signal-log audit (rules filed Dec 12 in NOTES J14, before any outcome was looked at; built Dec 18).
Report only: nothing is retired or promoted on it, and the SELL rules are the owner's.

Reads data/signal-log/<date>.json (scripts/log_signals.py). END = the last log on or before --end (Jan 11 2027 for
the real run; any earlier date is a dry run that checks the plumbing, and says so).
  Unit     one row per player and flag, on the first day the flag is logged; player-days in a second table.
  Groups   live: SELL NOW, SELL WINDOW. Shadow: WR BUY, Y2 JUMPED, CHEAP, PRICEY, MISSED TIME. Graded apart.
  Value    log(value at END / value on the first day), KTC superflex (FantasyCalc superflex the second read), minus the
           median of that day's unflagged players at the same position within 35% of his value (3+ peers with a value
           at END; no age match; rookie flags match rookies only, veterans veterans); 5,000 player resamples for a 90%
           range of the mean.
  Fallback (owner, Dec 18): SELL NOW and SELL WINDOW also graded with peers within 50% (FALLBACK), reported beside the
           primary 35% grade, never in place of it.
  Field    only the sell rows built on last season (sell.last; schema 3 logs, Dec 12 on, first day per player) settle in
           January: posted 12+ PPG (8+ games, regular season, PPR; TE + 0.5 a catch, as the sell table) in the signals
           season, against the 21% that past players coming off a missed season repeated, and against their own odds.
           Schema 2 logs (before Dec 12) lack sell.last and used today's age: their `last` is derived from
           sell.season < signals season and they're counted, not graded.
  Checks   every log parses; one row per player a day; flag names known; values numeric and positive; schema by day;
           days missing between the first and END.
usage: python3 -I audit.py REPO OUT_FILE [--end YYYY-MM-DD] [--stats STATS_CSV --ids DB_PLAYERIDS_CSV]
"""
from __future__ import annotations

import argparse, glob, json, math, os, sys
from datetime import date, timedelta

import numpy as np
import pandas as pd

LIVE = ("SELL NOW", "SELL WINDOW")
SHADOW = ("WR BUY", "Y2 JUMPED", "CHEAP", "PRICEY", "MISSED TIME")
FALLBACK = 0.50   # owner, Dec 18 (filed before Jan 11): live flags also graded with peers within 50%, reported beside the
                  # primary 35% grade, because the 35% rule leaves most SELL NOW players without 3 peers (picked on peer
                  # counts only, before any value is read: 3 -> 8 of 11 SELL NOW on KTC, the smallest round step past half)
WINDOW = 0.35; MIN_PEERS = 3; NB = 5000; BASE_LAST = 0.21; REAL_END = "2027-01-11"   # NOTES J14 (filed Dec 12)


def pkey(p):
    """A player's key across days: his Sleeper id, else his name (unvalued rookies are logged without an id)."""
    return p["sid"] if p.get("sid") else "name:" + str(p.get("name"))


def load_logs(folder, end):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, "*.json"))):
        d = json.load(open(f))
        if d.get("date") and d["date"] <= end:
            out.append(d)
    return out


def integrity(logs):
    notes, bad = [], 0
    days = [date.fromisoformat(d["date"]) for d in logs]
    gaps = [str(days[0] + timedelta(n)) for n in range((days[-1] - days[0]).days + 1) if days[0] + timedelta(n) not in set(days)]
    notes.append(f"logs {len(logs)}, {days[0]} to {days[-1]}; missing days: {', '.join(gaps) or 'none'}")
    notes.append("schema by day: " + ", ".join(f"{s} from {min(d['date'] for d in logs if d.get('log_schema') == s)}" for s in sorted({d.get("log_schema") for d in logs})))
    noid = 0
    for d in logs:
        sids = [p["sid"] for p in d["players"] if p.get("sid")]
        noid += sum(1 for p in d["players"] if not p.get("sid"))
        if len(sids) != len(set(sids)):
            bad += 1; notes.append(f"{d['date']}: a Sleeper id logged twice")
        for p in d["players"]:
            unk = set(p.get("flags") or []) - set(LIVE) - set(SHADOW)
            if unk:
                bad += 1; notes.append(f"{d['date']}: unknown flag {sorted(unk)} ({p['name']})")
            for k in ("ktc_sf", "fc_sf"):
                v = p.get(k)
                if v is not None and not (isinstance(v, (int, float)) and v > 0):
                    bad += 1; notes.append(f"{d['date']}: {p['name']} {k} = {v!r}")
    notes.append(f"player-days without a Sleeper id (unvalued rookies, keyed by name): {noid}")
    notes.append("integrity: " + ("clean" if not bad else f"{bad} problem(s) above"))
    return notes, bad


def first_flags(logs):
    """{(sid, flag): (day, player row)} at the first day logged, and player-days per flag."""
    first, days = {}, {}
    for d in logs:
        for p in d["players"]:
            for f in p.get("flags") or []:
                first.setdefault((pkey(p), f), (d["date"], p))
                days[f] = days.get(f, 0) + 1
    return first, days


def value_rows(logs, first, key, window=None):
    """One row per (player, flag): his log change to END minus his peers' median, on value `key`."""
    by_day = {d["date"]: d for d in logs}; endp = {pkey(p): p for p in logs[-1]["players"]}
    rows = []
    for (sid, flag), (day, p) in first.items():
        v0, v1 = p.get(key), (endp.get(sid) or {}).get(key)
        rec = dict(sid=sid, name=p["name"], pos=p["pos"], flag=flag, day=day, cohort=p.get("cohort"), v0=v0, v1=v1)
        if not v0 or not v1:
            rows.append(dict(rec, status="no value at END" if v0 else "no first value")); continue
        peers = []
        for q in by_day[day]["players"]:
            if pkey(q) == sid or q.get("flags") or q["pos"] != p["pos"] or q.get("cohort") != p.get("cohort"):
                continue
            w0, w1 = q.get(key), (endp.get(pkey(q)) or {}).get(key)
            if w0 and w1 and abs(w0 / v0 - 1) <= (WINDOW if window is None else window):
                peers.append(math.log(w1 / w0))
        if len(peers) < MIN_PEERS:
            rows.append(dict(rec, status=f"{len(peers)} peers")); continue
        rows.append(dict(rec, status="ok", peers=len(peers), own=math.log(v1 / v0), rel=math.log(v1 / v0) - float(np.median(peers))))
    return pd.DataFrame(rows)


def summarise(R, rng, dry=False):
    """dry: counts and statuses only, no values (a dry run checks the plumbing; the results wait for END)."""
    out = []
    for grp, flags in (("live", LIVE), ("shadow", SHADOW)):
        for f in flags:
            X = R[(R.flag == f)]
            ok = X[X.status == "ok"]
            if not len(X):
                continue
            if dry:
                out.append(f"{grp:<6} {f:<12} rows {len(X):>3}, would be graded {len(ok):>3} (values withheld in a dry run)")
            elif len(ok):
                bs = rng.choice(ok.rel.values, (NB, len(ok))).mean(1)
                out.append(f"{grp:<6} {f:<12} rows {len(X):>3}, graded {len(ok):>3}: relative change {ok.rel.mean():+.3f} "
                           f"(90% {np.percentile(bs, 5):+.3f} to {np.percentile(bs, 95):+.3f}), own {ok.own.mean():+.3f}, median peers {int(ok.peers.median())}")
            else:
                out.append(f"{grp:<6} {f:<12} rows {len(X):>3}, graded 0")
            miss = X[X.status != "ok"].status.value_counts().to_dict()
            if miss:
                out.append(f"       not graded: {miss}")
    return out


def field(logs, stats_csv, ids_csv):
    """sell.last rows, schema 3, first day per player: did he post 12+ (8+ games) in the signals season?"""
    rows, seen, s2 = [], set(), 0
    for d in logs:
        season = (d.get("sources") or {}).get("signals_season")
        for p in d["players"]:
            s = p.get("sell") or {}
            if d.get("log_schema", 2) < 3:
                s2 += int(bool(s) and season is not None and s.get("season", season) < season); continue
            if s.get("last") and pkey(p) not in seen:
                seen.add(pkey(p)); rows.append(dict(sid=p.get("sid"), name=p["name"], pos=p["pos"], odds=s.get("repeat12_odds"), season=season, day=d["date"]))
    R = pd.DataFrame(rows)
    out = [f"sell rows built on last season, schema 3 (first day per player): {len(R)}; schema 2 player-days derived as last-season (counted, not graded): {s2}"]
    if R.empty or not stats_csv:
        out.append("no outcome file given (--stats / --ids): field grade waits for the final season's box scores"); return out, R
    st = pd.read_csv(stats_csv, low_memory=False); st = st[st.season_type == "REG"] if "season_type" in st else st
    ids = pd.read_csv(ids_csv, low_memory=False)
    s2g = {str(int(s)): g for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
    f = pd.to_numeric(st.fantasy_points_ppr, errors="coerce").fillna(0) + np.where(st.position == "TE", 0.5 * pd.to_numeric(st.receptions, errors="coerce").fillna(0), 0)
    agg = st.assign(f=f).groupby("player_id").agg(gp=("week", "count"), pts=("f", "sum"))
    def hit(sid):
        g = s2g.get(sid)
        if g is None or g not in agg.index:
            return 0
        r = agg.loc[g]; return int(r.gp >= 8 and r.pts / r.gp >= 12)
    R["hit"] = [hit(s) for s in R.sid]
    out.append(f"posted 12+ (8+ games): {int(R.hit.sum())} of {len(R)} ({R.hit.mean():.0%}); the base for players off a missed season {BASE_LAST:.0%}; "
               f"their own odds averaged {R.odds.mean():.0f}%")
    return out, R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo"); ap.add_argument("out")
    ap.add_argument("--end", default=REAL_END); ap.add_argument("--stats"); ap.add_argument("--ids")
    a = ap.parse_args()
    logs = load_logs(os.path.join(a.repo, "data", "signal-log"), a.end)
    dry = logs[-1]["date"] < REAL_END
    L = [f"# J14 signal-log audit (rules: NOTES J14, filed Dec 12), END {logs[-1]['date']}"
         + ("" if logs[-1]["date"] >= REAL_END else f"  ** DRY RUN: END is before {REAL_END}; plumbing check only, no reading of results **")]
    notes, bad = integrity(logs); L += notes
    first, days = first_flags(logs)
    L.append("player-days by flag: " + ", ".join(f"{k} {v}" for k, v in sorted(days.items())))
    L.append("players by flag (first day): " + ", ".join(f"{k} {sum(1 for (s, f) in first if f == k)}" for k in LIVE + SHADOW if any(f == k for (s, f) in first)))
    rng = np.random.default_rng(14)
    for key, lab in (("ktc_sf", "KTC superflex"), ("fc_sf", "FantasyCalc superflex (second read)")):
        L.append(f"\n## Value, {lab}: log change to END minus same-day unflagged peers' median (same position and cohort, within {WINDOW:.0%}, {MIN_PEERS}+ peers)")
        L += summarise(value_rows(logs, first, key), rng, dry)
        L.append(f"  fallback (live flags only, peers within {FALLBACK:.0%}; reported beside the primary grade, not instead of it):")
        R2 = value_rows(logs, {k: v for k, v in first.items() if k[1] in LIVE}, key, FALLBACK)
        L += ["  " + x for x in summarise(R2, rng, dry)]
    L.append("\n## Field")
    L += field(logs, None if dry else a.stats, a.ids)[0]
    L.append("\n## Where I'd look hardest for my own error")
    L.append("- Small counts (the rules say direction and integrity only); one bad week of values moves a flag's mean.")
    L.append("- Peers are matched on the first day's value only; a peer that later gets flagged still counts as a peer from that day.")
    L.append("- A player missing from the END log isn't graded (status 'no value at END'); that count is printed, not hidden.")
    open(a.out, "w").write("\n".join(L) + "\n"); print("\n".join(L))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
