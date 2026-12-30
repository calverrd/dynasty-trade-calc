#!/usr/bin/env python3
"""J73: real dynasty trades of 2020-2023 from Sleeper's public feed, old enough to see what each side got. Read-only calls. PLAN.md.
usage: python3 -I fetch_trades.py INDEX_HTML OUT.json [LEAGUES]        OUT belongs outside the repo.
Finds leagues as ../j33_rookie_order/fetch_drafts.py does (the page's own default leagues, their managers' other dynasty leagues, and so on), then follows each back to its 2020-2023 seasons.
Kept: season, teams, lineup spots, TE premium, points a catch; each trade's time, week and what each side got (Sleeper player ids; picks as season, round, slot and the man taken with it); each team's wins and points that season.
No league, manager, draft or transaction id is kept, and no name: leagues and teams are running numbers."""
import json, os, random, re, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

B = "https://api.sleeper.app/v1"; RATE = 10   # calls a second; Sleeper asks for under 1,000 a minute
FIRST, LAST = 2020, 2023
_lock, _next, calls, failed = threading.Lock(), [0.0], [0], [0]


def get(path, tries=3):
    for a in range(tries):
        with _lock:
            w = max(0.0, _next[0] - time.time()); _next[0] = max(_next[0], time.time()) + 1 / RATE; calls[0] += 1
        time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(B + path, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as r: return json.loads(r.read())
        except Exception: time.sleep(1.5 * (a + 1))   # noqa: BLE001
    failed[0] += 1
    return None


def num(x):
    try: return int(x)
    except (TypeError, ValueError): return 0      # Sleeper leaves some fields blank


def picks_of(chain):
    """(season, round, the team it first belonged to) -> (slot, the man taken with it), from each season's own rookie draft"""
    out = {}
    for g in chain:
        for d in get(f"/league/{g['league_id']}/drafts") or []:
            s = d.get("settings") or {}
            if d.get("status") != "complete" or not 2 <= (s.get("rounds") or 0) <= 6 or d.get("type") == "auction": continue
            full = get(f"/draft/{d['draft_id']}") or {}; sl = {num(k): v for k, v in (full.get("slot_to_roster_id") or {}).items()}
            for p in get(f"/draft/{d['draft_id']}/picks") or []:
                r0 = sl.get(p.get("draft_slot"))
                if r0 is not None and p.get("player_id") and not p.get("is_keeper"): out[(num(d["season"]), p["round"], r0)] = (p["draft_slot"], str(p["player_id"]))
    return out


def trades_of(no, g, got):
    s, rp, sc = g.get("settings") or {}, g.get("roster_positions") or [], g.get("scoring_settings") or {}; season = num(g["season"]); rows = []; bad = 0
    ro = get(f"/league/{g['league_id']}/rosters") or []
    for wk in range(1, 19):
        tx = get(f"/league/{g['league_id']}/transactions/{wk}")
        if tx is None: bad += 1; continue
        for t in tx:
            if t.get("type") != "trade" or t.get("status") != "complete" or len(t.get("roster_ids") or []) != 2: continue
            side = {r: dict(team=r, players=[], picks=[], faab=0) for r in t["roster_ids"]}; ok = True
            for pid, r in (t.get("adds") or {}).items():
                if r in side: side[r]["players"].append(str(pid))
                else: ok = False
            for p in t.get("draft_picks") or []:
                if p.get("owner_id") not in side: ok = False; continue
                y = num(p["season"]); side[p["owner_id"]]["picks"].append([y, p["round"], *(got.get((y, p["round"], p["roster_id"]), (None, None)))])
            for f in t.get("waiver_budget") or []:
                if f.get("receiver") in side: side[f["receiver"]]["faab"] += f.get("amount") or 0
            if ok: rows.append(dict(t=int((t.get("status_updated") or t.get("created") or 0) / 1000), wk=wk, sides=list(side.values())))
    return dict(lg=no, season=season, teams=s.get("num_teams"), spots=[x for x in rp if x not in ("BN", "IR", "TAXI")], roster=len(rp), taxi=s.get("taxi_slots") or 0, rec=sc.get("rec"), tep=sc.get("bonus_rec_te") or 0, ptd=sc.get("pass_td"), missing_weeks=bad,
                table=[[r.get("roster_id"), (r.get("settings") or {}).get("wins"), (r.get("settings") or {}).get("fpts")] for r in ro], trades=rows)


def main(page, out, want):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import my_leagues; front = sorted(my_leagues.need()); ex = ThreadPoolExecutor(8)
    season = (get("/state/nfl") or {}).get("league_season"); L, seen, rng = {}, set(), random.Random(73); hop = 0; big = want * 5     # most leagues are younger than 2023, so look at more than are kept
    while front and len(L) < big and hop < 5:
        users = sorted({u["user_id"] for r in ex.map(lambda l: get(f"/league/{l}/users"), front) for u in r or []} - seen); rng.shuffle(users); users = users[:500]; seen |= set(users); new = []
        for r in ex.map(lambda u: get(f"/user/{u}/leagues/nfl/{season}"), users):
            for g in r or []:
                if (g.get("settings") or {}).get("type") == 2 and g["league_id"] not in L: L[g["league_id"]] = g; new.append(g["league_id"])
        front = rng.sample(new, min(80, len(new))); hop += 1; print(f"hop {hop}: {len(L)} dynasty leagues, {calls[0]} calls", flush=True)
    keys = sorted(L); rng.shuffle(keys)

    def back(lid):
        g, c = L[lid], []
        while g and len(c) < 8:
            c.append(g); prev = g.get("previous_league_id"); g = get(f"/league/{prev}") if prev and str(prev) != "0" and num(g["season"]) > FIRST else None
        return c if any(FIRST <= num(x["season"]) <= LAST for x in c) else None
    chains = []
    for k in range(0, len(keys), 200):
        chains += [c for c in ex.map(back, keys[k:k + 200]) if c]; print(f"{min(k + 200, len(keys))} looked at, {len(chains)} reach back to 2023 or before, {calls[0]} calls", flush=True)
        if len(chains) >= want: break
    chains = chains[:want]; done = []; broken = []

    def one(a):
        no, c = a
        try: got = picks_of([g for g in c if num(g["season"]) <= LAST]); return [trades_of(no, g, got) for g in c if FIRST <= num(g["season"]) <= LAST]
        except Exception as e: broken.append(repr(e)[:80]); return []      # noqa: BLE001  one odd league doesn't stop the rest; counted and printed
    for k in range(0, len(chains), 40):
        for r in ex.map(one, enumerate(chains[k:k + 40], k)): done += r
        json.dump(dict(built=time.strftime("%Y-%m-%d"), leagues=len(chains), read=min(k + 40, len(chains)), calls=calls[0], failed=failed[0], seasons=done), open(out, "w"))
        print(f"{min(k + 40, len(chains))} of {len(chains)} leagues, {len(done)} seasons, {sum(len(x['trades']) for x in done)} trades, {calls[0]} calls, {failed[0]} failed, {len(broken)} leagues unreadable {sorted(set(broken))[:3]}", flush=True)
    if failed[0] > 0.02 * calls[0]: sys.exit("more than 2% of the calls failed: run it again before using this file")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 400)
