#!/usr/bin/env python3
"""J33: real rookie drafts from Sleeper, for the classes the pick odds use. Public, read-only calls. PLAN.md.
usage: python3 -I fetch_drafts.py INDEX_HTML OUT.json [LEAGUES]        OUT belongs outside the repo.
Starts from the page's own default leagues, goes to their managers' other dynasty leagues, and so on until LEAGUES (600) are found; each league is followed back through its earlier seasons.
What is written: season, teams, format, days after the NFL draft ended, and the picks (number, Sleeper player id, position, keeper). `lg` is a running number, so a league's drafts can be told
apart from another's; no league, draft or manager id, and no name, is kept."""
import json, os, random, re, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

B = "https://api.sleeper.app/v1"; RATE = 8   # calls a second; Sleeper asks for under 1,000 a minute
# the last day of each NFL draft: a rookie draft counts only if it started after it
NFL_DRAFT_END = {2021: "2021-05-01", 2022: "2022-04-30", 2023: "2023-04-29", 2024: "2024-04-27", 2025: "2025-04-26", 2026: "2026-04-25"}
_lock, _next, calls, failed = threading.Lock(), [0.0], [0], [0]


def get(path, tries=3):
    for a in range(tries):
        with _lock:
            w = max(0.0, _next[0] - time.time()); _next[0] = max(_next[0], time.time()) + 1 / RATE; calls[0] += 1
        time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(B + path, headers={"User-Agent": "dynasty-trade-calc-labs"}), timeout=25) as r: return json.loads(r.read())
        except Exception: time.sleep(1.5 * (a + 1))   # noqa: BLE001
    failed[0] += 1
    return None


def days_after(start_ms, season):
    end = NFL_DRAFT_END.get(season)
    return None if not start_ms or not end else round((start_ms / 1000 - datetime.strptime(end, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()) / 86400 - 1, 2)   # 0 = the day after it ended


def row(lg_no, lg, draft, picks):
    """One draft as it is saved: nothing in it can name a league, a manager or a draft."""
    s, rp, st = lg.get("settings") or {}, lg.get("roster_positions") or [], draft.get("settings") or {}
    return dict(lg=lg_no, season=int(draft["season"]), teams=s.get("num_teams") or st.get("teams"), sf=rp.count("SUPER_FLEX") > 0 or rp.count("QB") > 1, tep=float((lg.get("scoring_settings") or {}).get("bonus_rec_te") or 0),
                day=days_after(draft.get("start_time"), int(draft["season"])), picks=[[p["pick_no"], str(p["player_id"]), (p.get("metadata") or {}).get("position"), bool(p.get("is_keeper"))] for p in picks if p.get("player_id")])


def wanted(draft):
    s = draft.get("settings") or {}
    return draft.get("status") == "complete" and 2 <= (s.get("rounds") or 0) <= 6 and draft.get("type") != "auction" and int(draft.get("season") or 0) in NFL_DRAFT_END


def main(page, out, want):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import my_leagues; front = sorted(my_leagues.need()); ex = ThreadPoolExecutor(8)
    season = (get("/state/nfl") or {}).get("league_season"); L, seen, rng = {}, set(), random.Random(7); hop = 0
    while front and len(L) < want and hop < 4:
        users = sorted({u["user_id"] for r in ex.map(lambda l: get(f"/league/{l}/users"), front) for u in r or []} - seen); rng.shuffle(users); users = users[:400]; seen |= set(users); new = []
        for r in ex.map(lambda u: get(f"/user/{u}/leagues/nfl/{season}"), users):
            for g in r or []:
                if (g.get("settings") or {}).get("type") == 2 and g["league_id"] not in L: L[g["league_id"]] = g; new.append(g["league_id"])
        front = rng.sample(new, min(60, len(new))); hop += 1; print(f"hop {hop}: {len(L)} dynasty leagues, {calls[0]} calls", flush=True)
    keep = sorted(L); rng.shuffle(keep); keep = keep[:want]

    def chain(a):
        no, lid = a; g, rows, n = L[lid], [], 0
        while g and n < 7:
            for d in get(f"/league/{g['league_id']}/drafts") or []:
                if wanted(d): rows.append(row(no, g, d, get(f"/draft/{d['draft_id']}/picks") or []))
            prev = g.get("previous_league_id"); g = get(f"/league/{prev}") if prev and str(prev) != "0" else None; n += 1
        return rows
    D = [r for c in ex.map(chain, enumerate(keep)) for r in c]; json.dump(dict(built=datetime.now(timezone.utc).strftime("%Y-%m-%d"), leagues=len(keep), drafts=D), open(out, "w"))
    print(f"{len(keep)} leagues, {len(D)} short drafts, {calls[0]} calls, {failed[0]} failed -> {out}")
    if failed[0] > 0.02 * calls[0]: sys.exit("more than 2% of the calls failed: run it again before using this file")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 600)
