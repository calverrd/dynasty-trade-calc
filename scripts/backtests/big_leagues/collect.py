#!/usr/bin/env python3
"""J158 (PLAN.md): finished seasons of public Sleeper dynasty leagues of the kinds J143 to J152 left out: 15 or more teams, and 10 to 14 teams split into divisions.
SEED_LEAGUES=<id,id,...> python3 collect.py OUT.json.gz [leagues a season in each kind, default 110]      OUT belongs outside the repo.
one_odds/collect.py's way in and its rules, with each team's division and the teams of the winners' bracket beside them. Leagues, teams and games get running numbers in a shuffled order; no league, manager or team id or name is kept.
12 calls a second; Sleeper asks for under 1,000 a minute. 2026 isn't read."""
import collections, gzip, importlib.util, json, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); argv, sys.argv = sys.argv, ["x", sys.argv[1] if len(sys.argv) > 1 else ""]
sp = importlib.util.spec_from_file_location("one", os.path.join(HERE, "..", "one_odds", "collect.py")); O = importlib.util.module_from_spec(sp); sp.loader.exec_module(O); sys.argv = argv; get, played, C, YEARS = O.get, O.played, O.C, O.YEARS
PEOPLE = 3500      # N346


def kind(g):
    """'big', 'div' or None: a league the first three sets left out, its other settings as they were"""
    s, r = g.get("settings") or {}, g.get("roster_positions") or []; n, p, w = s.get("num_teams") or 0, s.get("playoff_teams") or 0, s.get("playoff_week_start") or 0
    if not (int(g.get("season") or 0) in YEARS and s.get("type") == 2 and not s.get("best_ball") and g.get("status") == "complete" and 4 <= p < n and 14 <= w <= 16 and "QB" in r and sum(x in ("RB", "WR", "TE", "FLEX", "REC_FLEX", "WRRB_FLEX", "SUPER_FLEX") for x in r) >= 5): return None
    return "big" if 15 <= n <= 32 else "div" if 10 <= n <= 14 and (s.get("divisions") or 0) >= 2 else None


def read(a):
    lid, g, seed = a; s, sc, rng, W = g["settings"], g.get("scoring_settings") or {}, random.Random(seed), []
    for w in range(1, s["playoff_week_start"]):
        m = get(f"/league/{lid}/matchups/{w}") or []
        if len(m) != s["num_teams"] or any(t.get("matchup_id") is None for t in m): return None
        W.append(m)
    ids = sorted(t["roster_id"] for t in W[0]); new = list(range(len(ids))); rng.shuffle(new); ix = dict(zip(ids, new))
    if any(set(t["roster_id"] for t in m) != set(ids) for m in W): return None
    div, field = None, None
    if (s.get("divisions") or 0) >= 2:
        R = {r.get("roster_id"): (r.get("settings") or {}).get("division") for r in get(f"/league/{lid}/rosters") or []}; b = get(f"/league/{lid}/winners_bracket") or []
        div = [R.get(i) for i in sorted(ids, key=ix.get)]; field = sorted({ix[t] for m in b for t in (m.get("t1"), m.get("t2")) if t in ix})
        if any(d is None for d in div): div = None
    pts = lambda t: float(t["custom_points"] if t.get("custom_points") is not None else t.get("points") or 0)
    out = dict(season=int(g["season"]), kind=kind(g), n=s["num_teams"], p=s["playoff_teams"], median=int(s.get("league_average_match") or 0), divs=s.get("divisions") or 0, div=div, field=field, slots=g["roster_positions"], rec=sc.get("rec") or 0, tep=sc.get("bonus_rec_te") or 0, ptd=sc.get("pass_td") or 4,
               weeks=[[[ix[t["roster_id"]], t["matchup_id"], round(pts(t), 2), t.get("players") or []] for t in sorted(m, key=lambda t: ix[t["roster_id"]])] for m in W])
    return out if played(out) else None


def main(out, want):
    rng = random.Random(158); L, seen, t0 = {}, set(), time.time(); front = [x for x in os.environ["SEED_LEAGUES"].split(",") if x]; have = lambda: collections.Counter((k, int(g["season"])) for g, k in L.values())
    need = lambda h: [(k, y) for k in ("big", "div") for y in YEARS if h[k, y] < want * 1.4]; way = {}
    with ThreadPoolExecutor(12) as ex:
        while front and need(have()) and len(seen) < PEOPLE:
            users = sorted({u["user_id"] for r in ex.map(lambda l: get(f"/league/{l}/users"), front) for u in r or [] if u.get("user_id")} - seen); rng.shuffle(users); users = users[:200]; seen |= set(users); new = {}
            for r in ex.map(lambda a: get(f"/user/{a[0]}/leagues/nfl/{a[1]}"), [(u, y) for u in users for y in YEARS]):
                for g in r or []:
                    i, k = g["league_id"], kind(g)
                    if k and i not in L: L[i] = (g, k); new[i] = k
                    elif (g.get("settings") or {}).get("type") == 2 and i not in way: way[i] = 1; new.setdefault(i, "")
            big = sorted(i for i, k in new.items() if k == "big"); rest = sorted(i for i in new if new[i] != "big"); front = rng.sample(big, min(50, len(big))); front += rng.sample(rest, min(80 - len(front), len(rest)))      # bigger leagues first: their managers play in others
            h = have(); print(f"{len(seen)} people, big {[h['big', y] for y in YEARS]}, divisions {[h['div', y] for y in YEARS]}, {C.calls[0]} calls, {C.failed[0]} failed, {time.time() - t0:.0f} s", flush=True)
        jobs = []
        for k in ("big", "div"):
            for y in YEARS: q = sorted(i for i, (g, x) in L.items() if x == k and int(g["season"]) == y); jobs += [(i, L[i][0], rng.random()) for i in rng.sample(q, min(int(want * 1.3), len(q)))]
        rng.shuffle(jobs); print(f"reading {len(jobs)} league-seasons, about {len(jobs) * 15.5 / C.RATE / 60:.0f} minutes", flush=True); got, bad = [], 0
        for i, r in enumerate(ex.map(read, jobs)):
            if r is None: bad += 1
            else: got.append(r)
            if i % 100 == 99: print(i + 1, C.calls[0], "calls", C.failed[0], "failed", f"{time.time() - t0:.0f} s", flush=True)
    rng.shuffle(got); json.dump(got, gzip.open(out, "wt")); print(len(got), "kept,", bad, "left out;", {k: dict(sorted(collections.Counter(r["season"] for r in got if r["kind"] == k).items())) for k in ("big", "div")}, "teams", dict(sorted(collections.Counter(r["n"] for r in got if r["kind"] == "big").items())), C.calls[0], "calls,", C.failed[0], "failed: done")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 110)
