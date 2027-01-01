#!/usr/bin/env python3
"""J143, PLAN.md: finished seasons of public Sleeper dynasty leagues, for the playoff odds. SEED_LEAGUES=<id,id,...> python3 collect.py OUT.json.gz [leagues a season, default 150]      OUT belongs outside the repo.
From the managers of a few seed leagues to their leagues, and so on (crowd_starts/collect.py's way in). Kept: a league's settings that the odds read, and for each week each team's points, its game and its players. Leagues, teams and games get running numbers in shuffled order;
no league, manager or team id or name is kept. Leagues split into divisions are left out: they have seeding rules of their own. 12 calls a second; Sleeper asks for under 1,000 a minute. 2026 isn't read."""
import collections, gzip, importlib.util, json, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor
OUT, WANT = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150; YEARS = range(2021, 2026); HERE = os.path.dirname(os.path.abspath(__file__))
argv, sys.argv = sys.argv, ["x", OUT]; sp = importlib.util.spec_from_file_location("crowd", os.path.join(HERE, "..", "crowd_starts", "collect.py")); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); sys.argv = argv; get = C.get      # one paced reader for both


sys.path.insert(0, HERE); from played import played


def fits(g):
    s, r = g.get("settings") or {}, g.get("roster_positions") or []; n, p, w = s.get("num_teams") or 0, s.get("playoff_teams") or 0, s.get("playoff_week_start") or 0
    return int(g.get("season") or 0) in YEARS and s.get("type") == 2 and 10 <= n <= 14 and not s.get("best_ball") and g.get("status") == "complete" and (s.get("divisions") or 0) < 2 and 4 <= p <= 8 and p < n and 14 <= w <= 16 and "QB" in r and sum(x in ("RB", "WR", "TE", "FLEX", "REC_FLEX", "WRRB_FLEX", "SUPER_FLEX") for x in r) >= 5


def read(a):
    lid, g, seed = a; s, sc, rng, W = g["settings"], g.get("scoring_settings") or {}, random.Random(seed), []
    for w in range(1, s["playoff_week_start"]):
        m = get(f"/league/{lid}/matchups/{w}") or []
        if len(m) != s["num_teams"] or any(t.get("matchup_id") is None for t in m): return None      # a week without a full slate: not a league the odds are for
        W.append(m)
    ids = sorted(t["roster_id"] for t in W[0]); new = list(range(len(ids))); rng.shuffle(new); ix = dict(zip(ids, new))
    if any(set(t["roster_id"] for t in m) != set(ids) for m in W): return None
    pts = lambda t: float(t["custom_points"] if t.get("custom_points") is not None else t.get("points") or 0)
    out = dict(season=int(g["season"]), n=s["num_teams"], p=s["playoff_teams"], median=int(s.get("league_average_match") or 0), slots=g["roster_positions"], rec=sc.get("rec") or 0, tep=sc.get("bonus_rec_te") or 0, ptd=sc.get("pass_td") or 4, weeks=[[[ix[t["roster_id"]], t["matchup_id"], round(pts(t), 2), t.get("players") or []] for t in sorted(m, key=lambda t: ix[t["roster_id"]])] for m in W])
    return out if played(out) else None      # (Jan 1 2027, Fable) 12 of the first 960 leagues had weeks of nothing but zeros and made over half of the gap


def main():
    rng = random.Random(int(os.environ.get("SEED", 143))); L, seen, t0 = {}, set(), time.time(); front = [x for x in os.environ["SEED_LEAGUES"].split(",") if x]; have = lambda: collections.Counter(int(g["season"]) for g in L.values())
    with ThreadPoolExecutor(12) as ex:
        while front and min(have()[y] for y in YEARS) < WANT * 1.5 and len(seen) < 3000:
            users = sorted({u["user_id"] for r in ex.map(lambda l: get(f"/league/{l}/users"), front) for u in r or [] if u.get("user_id")} - seen); rng.shuffle(users); users = users[:200]; seen |= set(users); new = []
            for r in ex.map(lambda a: get(f"/user/{a[0]}/leagues/nfl/{a[1]}"), [(u, y) for u in users for y in YEARS]):
                for g in r or []:
                    if fits(g) and g["league_id"] not in L: L[g["league_id"]] = g; new.append(g["league_id"])
            front = rng.sample(sorted(new), min(80, len(new))); print(f"{len(seen)} people, leagues a season {[have()[y] for y in YEARS]}, {C.calls[0]} calls, {C.failed[0]} failed, {time.time() - t0:.0f} s", flush=True)
        jobs = []
        for y in YEARS: q = sorted(i for i, g in L.items() if int(g["season"]) == y); q = rng.sample(q, min(int(WANT * 1.3), len(q))); jobs += [(i, L[i], rng.random()) for i in q]
        rng.shuffle(jobs); print(f"reading {len(jobs)} league-seasons, about {len(jobs) * 14.5 / C.RATE / 60:.0f} minutes", flush=True); out, bad = [], 0
        for i, r in enumerate(ex.map(read, jobs)):
            if r is None: bad += 1
            else: out.append(r)
            if i % 100 == 99: print(i + 1, C.calls[0], "calls", C.failed[0], "failed", f"{time.time() - t0:.0f} s", flush=True)
    rng.shuffle(out); json.dump(out, gzip.open(OUT, "wt")); print(len(out), "kept,", bad, "left out;", dict(collections.Counter(r["season"] for r in out)), C.calls[0], "calls,", C.failed[0], "failed: done")


if __name__ == "__main__": main()
