#!/usr/bin/env python3
"""Brief 22 3a: backtest of the League tab's playoff odds (index.html playoffModel / runPlayoffSim) on finished seasons.

NOT RUN ON REAL LEAGUES: this sandbox cannot reach api.sleeper.app. Run it on a machine that can:

    python3 playoff_odds_backtest.py LEAGUE_ID [LEAGUE_ID ...]      # each id's previous_league_id chain is followed
    python3 playoff_odds_backtest.py --selftest                      # synthetic leagues, checks the script end to end

Nothing is written to disk and no league id, league name or team name is printed: only pooled numbers.

What it does, per finished season and per "as of" week G (after 3 games up to the last regular-season week - 1):
  - each team's expected weekly score = G / (G + 8) x its points per game + 8 / (G + 8) x the league average
    (the site's formula with the Win Now lineup term left out: past rosters' values aren't available, so before
    about Week 8 the live page leans on something this test cannot see; say so when reading early weeks)
  - weekly spread = pooled within-team standard deviation of scores so far (22 until there are enough games)
  - the rest of the schedule is simulated N times from the real remaining matchups; seeds by wins then points for;
    top `playoff_teams` make it, the top (bracket size - playoff teams) get byes, single-game rounds, standard bracket
    (median games, divisions, two-week rounds and re-seeding are read from the league settings where Sleeper has them:
    league_average_match, playoff_round_type, playoff_seed_type; division quotas are not modelled)
  - graded against what happened: made the playoffs (in the winners bracket), had a bye, won the title
Baseline ("records only"): the same simulation with every team's expected score set to the league average, so only
the current record and the schedule count. Brier scores, pooled and by weeks left; skill = 1 - model / baseline.
Calibration table for the playoff odds in ten bins.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

import numpy as np

API = "https://api.sleeper.app/v1"
N_SIM = 4000


def get(path):
    req = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": "playoff-odds-backtest"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:   # (Opus, Dec 10) Sleeper answers 404 for a missing league or week
        if e.code == 404:
            return None
        raise


def load_league(lid):
    lg = get(f"league/{lid}")
    if not lg:
        return None
    st = lg.get("settings") or {}
    reg_end = int(st.get("playoff_week_start") or 15) - 1
    weeks = [get(f"league/{lid}/matchups/{w}") or [] for w in range(1, reg_end + 1)]
    wb = get(f"league/{lid}/winners_bracket") or []
    rosters = get(f"league/{lid}/rosters") or []
    return dict(prev=lg.get("previous_league_id"), status=lg.get("status"), n=len(rosters), reg_end=reg_end, weeks=weeks, wb=wb,
                pt=int(st.get("playoff_teams") or 6), median=bool(st.get("league_average_match")),
                ptype=int(st.get("playoff_round_type") or 0), reseed=bool(st.get("playoff_seed_type")),
                rids=sorted(int(r["roster_id"]) for r in rosters))


def outcome(L):
    """(made playoffs, had a bye, champion) roster-id sets from the winners bracket."""
    wb = L["wb"]
    if not wb:
        return None
    r1 = [m for m in wb if m.get("r") == 1]
    in_r1 = {m.get(k) for m in r1 for k in ("t1", "t2") if isinstance(m.get(k), int)}
    r2 = [m for m in wb if m.get("r") == 2]
    byes = {m.get(k) for m in r2 for k in ("t1", "t2") if isinstance(m.get(k), int)} - in_r1
    made = in_r1 | byes
    last = max(m["r"] for m in wb)
    fin = [m for m in wb if m["r"] == last and (m.get("p") in (1, None))]
    champ = {fin[0].get("w")} if fin and fin[0].get("w") else set()
    return made, byes, champ


def simulate(L, G, flat, rng):
    """Odds (playoffs, bye, title) per roster as of G finished weeks. flat=True: every team scores like the league average."""
    rids = L["rids"]; ix = {r: i for i, r in enumerate(rids)}; n = len(rids)
    scores = [[] for _ in range(n)]; w0 = np.zeros(n); pf0 = np.zeros(n)
    for wk in L["weeks"][:G]:
        by = {}
        for m in wk:
            if m.get("roster_id") in ix and m.get("points") is not None:
                i = ix[m["roster_id"]]; p = float(m.get("custom_points") if m.get("custom_points") is not None else m["points"])
                scores[i].append(p); pf0[i] += p
                if m.get("matchup_id"):
                    by.setdefault(m["matchup_id"], []).append((i, p))
        for pr in by.values():
            if len(pr) == 2:
                (a, pa), (b, pb) = pr
                if pa > pb: w0[a] += 1
                elif pb > pa: w0[b] += 1
                else: w0[a] += .5; w0[b] += .5
        if L["median"]:
            pts = sorted(p for pr in by.values() for _, p in pr)
            if pts:
                mid = pts[(len(pts) - 1) // 2] if len(pts) % 2 else (pts[len(pts) // 2 - 1] + pts[len(pts) // 2]) / 2
                for pr in by.values():
                    for i, p in pr:
                        if p > mid: w0[i] += 1
    allp = [x for s in scores for x in s]
    mean = float(np.mean(allp)) if allp else 110.0
    ss = sum(sum((x - np.mean(s)) ** 2 for x in s) for s in scores if s); cnt = len(allp)
    sd = float(np.sqrt(ss / (cnt - n))) if cnt > n + 10 else 22.0
    wp = G / (G + 8)
    mu = np.array([mean if flat or not s else wp * np.mean(s) + (1 - wp) * mean for s in scores])
    remaining = []
    for wk in L["weeks"][G:L["reg_end"]]:
        by = {}
        for m in wk:
            if m.get("matchup_id") and m.get("roster_id") in ix:
                by.setdefault(m["matchup_id"], []).append(ix[m["roster_id"]])
        remaining.append([p for p in by.values() if len(p) == 2])
    pt = min(n, L["pt"]); S = 1
    while S < pt: S *= 2
    byes = S - pt; R = int(round(np.log2(S)))
    wpr = [2 if (L["ptype"] == 2 or (L["ptype"] == 1 and r == R - 1)) else 1 for r in range(R)]
    order = [1]
    while len(order) < S:
        m2 = len(order) * 2 + 1; order = [y for x in order for y in (x, m2 - x)]
    po = np.zeros(n); bye = np.zeros(n); title = np.zeros(n)
    for _ in range(N_SIM):
        w = w0.copy(); pf = pf0.copy()
        for games in remaining:
            sc = mu + sd * rng.standard_normal(n); played = []
            for a, b in games:
                pf[a] += sc[a]; pf[b] += sc[b]; played += [a, b]
                w[a if sc[a] > sc[b] else b] += 1
            if L["median"] and played:
                mid = np.median(sc[played])
                for t in played:
                    if sc[t] > mid: w[t] += 1
        idx = sorted(range(n), key=lambda t: (-w[t], -pf[t])); seeds = idx[:pt]
        seed_of = {t: s + 1 for s, t in enumerate(seeds)}
        po[seeds] += 1; bye[seeds[:byes]] += 1
        def play(a, b, r):
            x = sum(mu[a] + sd * rng.standard_normal() for _ in range(wpr[r])); y = sum(mu[b] + sd * rng.standard_normal() for _ in range(wpr[r]))
            return a if x > y or (x == y and seed_of[a] < seed_of[b]) else b
        if L["reseed"]:
            alive = seeds[:]
            for r in range(R):
                free = alive[:byes] if r == 0 else []; pool = alive[byes:] if r == 0 else alive; nxt = free[:]
                a, b = 0, len(pool) - 1
                while a < b: nxt.append(play(pool[a], pool[b], r)); a += 1; b -= 1
                alive = sorted(nxt, key=lambda t: seed_of[t])
            title[alive[0]] += 1
        else:
            slots = [seeds[s - 1] if s <= pt else -1 for s in order]
            for r in range(R):
                slots = [b if a < 0 else a if b < 0 else play(a, b, r) for a, b in zip(slots[0::2], slots[1::2])]
            title[slots[0]] += 1
    return po / N_SIM, bye / N_SIM, title / N_SIM


def grade(leagues):
    rng = np.random.default_rng(20261210); rows = []
    for L in leagues:
        out = outcome(L)
        if not out or L["n"] < 4:
            continue
        made, byes, champ = out
        for G in range(3, L["reg_end"]):
            for flat in (False, True):
                po, by, ti = simulate(L, G, flat, rng)
                for i, r in enumerate(L["rids"]):
                    rows.append((L["reg_end"] - G, flat, po[i], by[i], ti[i], int(r in made), int(r in byes), int(r in champ)))
    if not rows:
        print("no finished seasons with a bracket"); return
    A = np.array(rows, dtype=float); mod, base = A[A[:, 1] == 0], A[A[:, 1] == 1]
    print(f"{len(leagues)} league-seasons, {len(mod)} team-weeks graded")
    for nm, p, y in (("playoffs", 2, 5), ("bye", 3, 6), ("title", 4, 7)):
        bm, bb = np.mean((mod[:, p] - mod[:, y]) ** 2), np.mean((base[:, p] - base[:, y]) ** 2)
        print(f"{nm:9s} Brier: model {bm:.4f} | records only {bb:.4f} | skill over records only {100 * (1 - bm / bb):+.1f}%")
    print("playoff odds by weeks left (model Brier / records-only Brier / team-weeks):")
    for left in sorted(set(mod[:, 0])):
        m, b = mod[mod[:, 0] == left], base[base[:, 0] == left]
        print(f"   {int(left):2d} left: {np.mean((m[:, 2] - m[:, 5]) ** 2):.4f} / {np.mean((b[:, 2] - b[:, 5]) ** 2):.4f} / {len(m)}")
    print("calibration of the playoff odds (said -> happened, team-weeks):")
    for lo in np.arange(0, 1, .1):
        m = mod[(mod[:, 2] >= lo) & (mod[:, 2] < lo + .1 + (1e-9 if lo > .85 else 0))]
        if len(m): print(f"   {int(100 * lo):3d}-{int(100 * lo) + 10}%: said {100 * m[:, 2].mean():5.1f}% -> {100 * m[:, 5].mean():5.1f}%  ({len(m)})")


def fake_league(rng, n=12, reg_end=14, pt=6):
    skill = rng.normal(110, 9, n); weeks = []
    for _ in range(reg_end):
        order = rng.permutation(n); wk = []
        for g in range(n // 2):
            for t in (order[2 * g], order[2 * g + 1]):
                wk.append({"roster_id": int(t) + 1, "matchup_id": g + 1, "points": float(skill[t] + rng.normal(0, 22))})
        weeks.append(wk)
    L = dict(prev=None, status="complete", n=n, reg_end=reg_end, weeks=weeks, wb=[], pt=pt, median=False, ptype=0, reseed=False, rids=list(range(1, n + 1)))
    w = np.zeros(n); pf = np.zeros(n)
    for wk in weeks:
        by = {}
        for m in wk: by.setdefault(m["matchup_id"], []).append(m)
        for a, b in by.values():
            pf[a["roster_id"] - 1] += a["points"]; pf[b["roster_id"] - 1] += b["points"]
            w[(a if a["points"] > b["points"] else b)["roster_id"] - 1] += 1
    seeds = [t + 1 for t in sorted(range(n), key=lambda t: (-w[t], -pf[t]))[:pt]]
    g = lambda a, b: a if skill[a - 1] + rng.normal(0, 22) > skill[b - 1] + rng.normal(0, 22) else b
    r1 = [(seeds[2], seeds[5]), (seeds[3], seeds[4])]; w1 = [g(*m) for m in r1]
    r2 = [(seeds[0], w1[1]), (seeds[1], w1[0])]; w2 = [g(*m) for m in r2]
    L["wb"] = ([{"r": 1, "m": i + 1, "t1": a, "t2": b, "w": w1[i]} for i, (a, b) in enumerate(r1)]
               + [{"r": 2, "m": i + 3, "t1": a, "t2": b, "w": w2[i]} for i, (a, b) in enumerate(r2)]
               + [{"r": 3, "m": 5, "t1": w2[0], "t2": w2[1], "w": g(w2[0], w2[1]), "p": 1}])
    return L


def main():
    global N_SIM
    if "--selftest" in sys.argv:
        N_SIM = 400; rng = np.random.default_rng(1)
        grade([fake_league(rng) for _ in range(12)]); return
    ids = [a for a in sys.argv[1:] if a.isdigit()]
    if not ids:
        print(__doc__); return
    leagues, seen = [], set()
    for lid in ids:
        # (Opus, Dec 10) Sleeper marks "no previous season" with "0" (the browser version already stopped there; this
        # one asked for league/0 and got a 404 on its first real run)
        while lid and str(lid) != "0" and lid not in seen and len(seen) < 60:
            seen.add(lid); L = load_league(lid)
            if L is None:
                break
            if L["status"] == "complete": leagues.append(L)
            lid = L["prev"]
    grade(leagues)


if __name__ == "__main__":
    main()
