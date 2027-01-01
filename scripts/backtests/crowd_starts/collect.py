#!/usr/bin/env python3
"""J139, PLAN.md: in how many public Sleeper leagues each player was started, by week. SEED_LEAGUES=<id,id,...> python3 collect.py OUT.json [leagues a season, default 350]        OUT belongs outside the repo.
From the managers of a few seed leagues to their leagues, to those leagues' managers, and so on. Written: for each season, week and kind of league (one QB, superflex; two random halves) how many leagues were read and in how many somebody started each player.
No league, manager or team is kept, not even a running number. Starters only: a lineup locks at kickoff, while the list of a team's players is as of the next Tuesday or later and already holds who was picked up for what he did.
12 calls a second; Sleeper asks for under 1,000 a minute. 2026 isn't read."""
import collections, json, os, random, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT, WANT = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 350; YEARS = range(2019, 2026)
B, RATE, lock, nxt, calls, failed = 'https://api.sleeper.app/v1', 12.0, threading.Lock(), [0.0], [0], [0]
def get(path):
    for a in range(4):
        with lock: t = max(nxt[0], time.time()); nxt[0] = t + 1 / RATE; calls[0] += 1
        time.sleep(max(0, t - time.time()))
        try:
            with urllib.request.urlopen(urllib.request.Request(B + path, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 3 * (a + 1))
        except Exception: time.sleep(3 * (a + 1))
    failed[0] += 1; return None
def fits(g):
    s, r = g.get('settings') or {}, g.get('roster_positions') or []
    return int(g.get('season') or 0) in YEARS and 10 <= (s.get('num_teams') or 0) <= 14 and not s.get('best_ball') and g.get('status') == 'complete' and 'QB' in r and sum(x in ('RB', 'WR', 'TE', 'FLEX', 'REC_FLEX', 'WRRB_FLEX', 'SUPER_FLEX') for x in r) >= 5
kind = lambda g: 'sf' if 'SUPER_FLEX' in g['roster_positions'] or g['roster_positions'].count('QB') > 1 else 'one'
def read(a):
    lid, k, half, y = a; out = []
    for w in range(1, 18 if y < 2021 else 19):
        m = get(f'/league/{lid}/matchups/{w}') or []; on = {p for t in m for p in t.get('starters') or [] if p and p != '0'}; full = sum(sum(bool(p and p != '0') for p in t.get('starters') or []) >= 6 for t in m)
        if full >= 8: out.append((y, w, k, half, on))      # a week somebody played: after the league's final most lineups are empty
    return out
def main():
    rng = random.Random(139); L, seen = {}, set(); front = [x for x in os.environ['SEED_LEAGUES'].split(',') if x]; t0 = time.time(); have = lambda: collections.Counter((int(g['season']), kind(g)) for g in L.values())
    with ThreadPoolExecutor(12) as ex:
        while front and min(have()[y, 'one'] for y in YEARS) < WANT * 1.1 and len(seen) < 4000:
            users = sorted({u['user_id'] for r in ex.map(lambda l: get(f'/league/{l}/users'), front) for u in r or [] if u.get('user_id')} - seen); rng.shuffle(users); users = users[:200]; seen |= set(users); new = []
            for r in ex.map(lambda a: get(f'/user/{a[0]}/leagues/nfl/{a[1]}'), [(u, y) for u in users for y in YEARS]):
                for g in r or []:
                    if fits(g) and g['league_id'] not in L: L[g['league_id']] = g; new.append(g['league_id'])
            front = rng.sample(sorted(new), min(80, len(new))); print(f'{len(seen)} people, {len(L)} league-seasons, one-QB a season: {[have()[y, "one"] for y in YEARS]}, {calls[0]} calls, {failed[0]} failed, {time.time() - t0:.0f} s', flush=True)
        jobs = []
        for y in YEARS:
            for k, n in (('one', WANT), ('sf', WANT // 3)): q = sorted(i for i, g in L.items() if int(g['season']) == y and kind(g) == k); q = rng.sample(q, min(n, len(q))); jobs += [(i, k, j % 2, y) for j, i in enumerate(q)]
        rng.shuffle(jobs); print(f'reading {len(jobs)} league-seasons, about {len(jobs) * 17.6 / RATE / 60:.0f} minutes', flush=True); n, c = collections.Counter(), collections.Counter()
        def put(): json.dump([[*key, n[key], {p: v for p, v in sorted(c[key].items())}] for key in sorted(n)], open(OUT, 'w'))
        c = collections.defaultdict(collections.Counter)
        for i, r in enumerate(ex.map(read, jobs)):
            for y, w, k, h, on in r: n[y, w, k, h] += 1; c[y, w, k, h].update(on)
            if i % 200 == 199: print(i + 1, calls[0], 'calls', failed[0], 'failed', f'{time.time() - t0:.0f} s', flush=True); put()
    put(); print(len(jobs), 'league-seasons;', calls[0], 'calls,', failed[0], 'failed: done')
if __name__ == '__main__': main()
