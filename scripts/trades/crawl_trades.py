#!/usr/bin/env python3
"""Trade log: completed trades from public Sleeper dynasty leagues -> data/trades/ (searchable on trades.html).

No values are built from this; it is a log to search. Standard library only. Sleeper's public read API, no key.
What is stored per trade: a one-way code made from Sleeper's transaction id ("h" + 15 hex characters of sha-256; it
can't be looked up), time, the league's format (QB slots, TE premium, teams, PPR, best ball) and what each side received (player
ids, picks as season.round, FAAB). No usernames, team names, user ids, league names or league ids.

How leagues are found (no user list is kept): each run takes a random sample of leagues it already knows (plus the seeds),
lists their managers, and looks up those managers' other dynasty leagues this season. New leagues get the whole season
back-filled once; after that every run reads from the week it last read through the current week (normally the current
and previous week; more after a gap, so an outage doesn't skip a week).

Next season (Dec 17, swarm Pass 2): dynasty leagues renew for next season as soon as their own season ends, and their
offseason trades are filed in the NEW league while Sleeper's league_season is still this year. When Sleeper's
league_create_season is ahead of league_season, discovery also looks up next-season leagues, reads them at week 1 (where
Sleeper files offseason moves), and marks the league each one renewed from (its previous_league_id) archived, so it stops
being read. Without this the log missed every trade made in a renewed league until Sleeper rolled the season over.

Files: the league list (league id -> format, season, added, last read) is crawler state, kept OUT of the published folder:
$TRADE_STATE (default .trade-state/leagues.json, gitignored; the workflow keeps it in the Actions cache). (Dec 9, Trades
audit T-02: the list of Sleeper league ids was public in data/trades/leagues.json; a league id returns that league's name,
managers and rosters from Sleeper's public API. A first run after the change moves that file into the state and deletes it;
if the state is ever lost, the crawler finds leagues again from the seeds, and the month files' codes keep it from adding a
trade twice.) data/trades/YYYY-MM.json (one month of trades),
data/trades/names.json (id -> name, position, team for players that appear), data/trades/index.json (counts, built time),
data/trades/counts.json (player id -> [trades with him, trades with him in the last 30 days]; the hub's player card).
Month files only grow: a trade already saved is never rewritten or dropped. Every write is temp file -> re-read -> replace.

usage: python scripts/trades/crawl_trades.py <repo root> [--counts]   (--counts: rebuild counts.json only, no API calls)
env: SLEEPER_BASE (tests), TRADE_MAX_LEAGUES (3000), TRADE_NEW_PER_RUN (300), TRADE_SAMPLE (30), TRADE_RATE (5 calls / second),
     TRADE_MINUTES (25: stop starting new work after this long)
"""
import hashlib, json, os, random, sys, time, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
BASE = os.environ.get("SLEEPER_BASE", "https://api.sleeper.app/v1")
MAX_LEAGUES = int(os.environ.get("TRADE_MAX_LEAGUES", 3000))   # 3,000 x 2 weeks = 6,000 calls, about 20 of the 25 minutes
NEW_PER_RUN = int(os.environ.get("TRADE_NEW_PER_RUN", 300))
SAMPLE = int(os.environ.get("TRADE_SAMPLE", 30))
RATE = float(os.environ.get("TRADE_RATE", 5))          # Sleeper asks for under 1,000 calls a minute; this is 300
MINUTES = float(os.environ.get("TRADE_MINUTES", 25))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import my_leagues
SEEDS = my_leagues.ids()   # (Dec 30 2026) from the secret MY_LEAGUES, not in this file. The league list in the Actions cache is enough by itself; they matter when that is lost
OUT = os.path.join(ROOT, "data", "trades")
STATE = os.environ.get("TRADE_STATE") or os.path.join(ROOT, ".trade-state", "leagues.json")
OLD_LEAGUES = os.path.join(OUT, "leagues.json")   # where the league list used to be published (moved, then deleted)


def tid(x):
    """A trade's stored code: one-way, so the log can't be traced back to a Sleeper transaction (and so its league)."""
    x = str(x)
    return x if len(x) == 16 and x[0] == "h" else "h" + hashlib.sha256(("dtc-trade-log:" + x).encode()).hexdigest()[:15]
T0 = time.time(); CALLS = [0, 0]; _lock = threading.Lock(); _next = [0.0]


def get(path, tries=3, timeout=20):
    """GET with a shared rate limit. Returns parsed JSON, or None after the retries (404 = None at once)."""
    for k in range(tries):
        with _lock:
            wait = _next[0] - time.time(); _next[0] = max(time.time(), _next[0]) + 1.0 / RATE
        if wait > 0: time.sleep(wait)
        try:
            CALLS[0] += 1
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "dynasty-trade-calc trade log"}), timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code == 429: time.sleep(20 * (k + 1))
        except Exception:
            pass
        time.sleep(1.5 * (k + 1))
    CALLS[1] += 1
    return None


def load(name, default):
    """A file that is not there yet gives the default. A file that is there but unreadable stops the run (it is never replaced)."""
    try:
        with open(os.path.join(OUT, name), encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError:
        return default


def save(name, doc):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name); tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(doc, f, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    with open(tmp, encoding="utf-8") as f: json.load(f)
    os.replace(tmp, path)


def fmt(lg):
    """League format from a Sleeper league object: [qb slots (2 = superflex or 2 QB), TE premium, teams, PPR, best ball]."""
    rp = lg.get("roster_positions") or []; sc = lg.get("scoring_settings") or {}; st = lg.get("settings") or {}
    qb = 2 if ("SUPER_FLEX" in rp or rp.count("QB") >= 2) else 1
    return [qb, round(float(sc.get("bonus_rec_te") or 0), 2), int(lg.get("total_rosters") or 0), round(float(sc.get("rec") or 0), 2), int(st.get("best_ball") or 0)]


def is_dynasty(lg, season):
    st = lg.get("settings") or {}
    return (str(lg.get("season")) == str(season) and int(st.get("type") or 0) == 2 and lg.get("sport", "nfl") == "nfl"
            and lg.get("status") in ("in_season", "post_season", "complete", "drafting", "pre_draft") and 8 <= int(lg.get("total_rosters") or 0) <= 32)


def trade_row(t, f):
    """One completed trade -> [id, unix seconds, qb, tep, teams, ppr, best ball, sides]; side = [player ids, picks, FAAB received]."""
    if t.get("type") != "trade" or t.get("status") != "complete": return None
    rids = [r for r in (t.get("roster_ids") or [])]
    if len(rids) < 2: return None
    side = {r: [[], [], 0] for r in rids}
    for pid, r in (t.get("adds") or {}).items():
        if r in side: side[r][0].append(str(pid))
    for p in (t.get("draft_picks") or []):
        if p.get("owner_id") in side: side[p["owner_id"]][1].append(f"{p.get('season')}.{p.get('round')}")
    for w in (t.get("waiver_budget") or []):
        if w.get("receiver") in side: side[w["receiver"]][2] += int(w.get("amount") or 0)
    sides = [[sorted(s[0]), sorted(s[1]), s[2]] for s in (side[r] for r in rids)]
    if sum(1 for s in sides if s[0] or s[1] or s[2]) < 2: return None      # one-sided or empty: not a real swap
    ts = int((t.get("status_updated") or t.get("created") or 0) / 1000)
    return [tid(t.get("transaction_id")), ts] + f + [sides]


def write_counts(now=None):
    """counts.json: for every player id in the saved months, how many logged trades include him, all months and the last 30
    days (by trade time). One count per trade, whichever side he is on. Picks are left out (the log keeps season.round only)."""
    now = now or time.time()
    c, total, first = {}, 0, None
    for fn in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []:
        if not (len(fn) == 12 and fn[4] == "-" and fn.endswith(".json")): continue
        for r in load(fn, {"rows": []})["rows"]:
            total += 1; first = r[1] if first is None else min(first, r[1])
            recent = 1 if now - r[1] <= 30 * 86400 else 0
            for pid in {x for s in r[7] for x in s[0]}:
                e = c.setdefault(pid, [0, 0]); e[0] += 1; e[1] += recent
    save("counts.json", {"built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "trades": total,
                         "from": datetime.fromtimestamp(first, timezone.utc).strftime("%Y-%m-%d") if first else None, "c": c})
    return total, len(c)


def main():
    state = get("/state/nfl")
    if not state or not state.get("league_season"):
        sys.exit("Sleeper state not readable; nothing written")
    season = str(state["league_season"]); week = int(state.get("week") or 0)
    stype = state.get("season_type")
    # next season's leagues exist once Sleeper lets them be created (league_create_season ahead of league_season)
    nxt = str(state.get("league_create_season") or season)
    nxt = nxt if nxt.isdigit() and int(nxt) > int(season) else None
    # regular season: this week and last. NFL playoffs (same league season, Sleeper's week restarts): week 1 and the last weeks,
    # and a new league is back-filled over all 18. Off / pre season: week 1, where Sleeper files offseason moves.
    rounds = sorted({max(1, week), max(1, week - 1)}) if stype == "regular" else [1, 17, 18] if stype == "post" else [1]
    last_round = max(rounds) if stype != "post" else 18
    # id -> {f: format, s: season, a: date added, b: 1 once back-filled}; private state, the published copy only as a one-time move
    leagues = {}
    for path in (STATE, OLD_LEAGUES):
        try:
            with open(path, encoding="utf-8") as f: leagues = json.load(f); break
        except FileNotFoundError:
            continue
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    budget_ok = lambda: time.time() - T0 < MINUTES * 60

    if not leagues and not SEEDS: sys.exit(f"No league list and no seeds to find one from. {my_leagues.MISSING}")
    # 1. seeds
    for lid in SEEDS:
        if lid not in leagues:
            lg = get(f"/league/{lid}")
            if lg and is_dynasty(lg, season): leagues[lid] = {"f": fmt(lg), "s": season, "a": today}
    # 2. discovery: managers of a random sample of known leagues -> their other dynasty leagues this season (and next season's,
    #    when those exist). The seeds are always in the pool: after a lost cache in a new season they fail is_dynasty() above,
    #    but their managers still lead to this season's leagues (before Dec 17 a lost cache after a rollover found nothing).
    targets = [season] + ([nxt] if nxt else [])
    room = {s: min(NEW_PER_RUN, MAX_LEAGUES - sum(1 for v in leagues.values() if v.get("s") == s)) for s in targets}
    found = {s: {} for s in targets}; archived = 0
    want = [s for s in targets if room[s] > 0]
    if want:
        pool = sorted(set(leagues) | set(SEEDS))
        src = random.sample(pool, min(SAMPLE, len(pool)))
        with ThreadPoolExecutor(4) as ex: ulists = list(ex.map(lambda l: get(f"/league/{l}/users") or [], src))
        uids = sorted({str(u.get("user_id")) for ul in ulists for u in ul if u.get("user_id")}); random.shuffle(uids)
        jobs_d = [(u, s) for u in uids for s in want]
        for i in range(0, len(jobs_d), 8):
            if all(len(found[s]) >= room[s] for s in want) or not budget_ok(): break
            with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda us: (us[1], get(f"/user/{us[0]}/leagues/nfl/{us[1]}") or []), jobs_d[i:i + 8]))
            for s, lgs in res:
                for lg in lgs:
                    lid = str(lg.get("league_id"))
                    if lid not in leagues and lid not in found[s] and is_dynasty(lg, s):
                        found[s][lid] = {"f": fmt(lg), "s": s, "a": today}
                        if lg.get("previous_league_id"): found[s][lid]["p"] = str(lg["previous_league_id"])
        for s in want:
            for lid in list(found[s])[:room[s]]: leagues[lid] = found[s][lid]
    # a next-season league replaces the league it renewed from: stop reading the old one (its trades so far stay logged).
    # Only once the old one is back-filled, so a league first found after it renewed still gets its season read once.
    if nxt:
        for v in leagues.values():
            p = v.get("p")
            if v.get("s") == nxt and p in leagues and leagues[p].get("b") and not leagues[p].get("arch"): leagues[p]["arch"] = 1; archived += 1
    # 3. transactions: whole season for leagues not back-filled yet, else the current and previous week
    # Least recently read first (never-read first, ties shuffled), each league's weeks together, so a run that hits the time
    # limit leaves the freshest leagues for next time instead of the same ones every day.
    # Archived leagues (renewed into next season) are not read; next-season leagues are read at week 1 only.
    order = [l for l, v in leagues.items() if (v.get("s") == season and not v.get("arch")) or (nxt and v.get("s") == nxt)]
    random.shuffle(order); order.sort(key=lambda l: leagues[l].get("r", 0))
    def weeks_of(v):
        if v.get("s") != season: return [1]
        if not v.get("b"): return range(1, last_round + 1)
        # regular season: from the week last read (a trade can still land in it after the read) through this week, so a gap
        # of several days (an outage, or a run that hit its time limit) doesn't skip a week. "w" is stored from Dec 17 on.
        if stype == "regular" and v.get("w") and int(v["w"]) < week - 1: return range(max(1, int(v["w"])), week + 1)
        return rounds
    jobs = []
    for lid in order:
        for r in weeks_of(leagues[lid]): jobs.append((lid, r))
    rows = {}; done = {}; failed = 0; skipped_n = 0; now = int(time.time()); by_season = {}
    def work(job):
        lid, r = job
        if not budget_ok(): return lid, r, None, True
        return lid, r, get(f"/league/{lid}/transactions/{r}"), False
    with ThreadPoolExecutor(4) as ex:
        for lid, r, tx, skipped in ex.map(work, jobs):
            if skipped: skipped_n += 1; done.setdefault(lid, []).append(False); continue
            if tx is None: failed += 1; done.setdefault(lid, []).append(False); continue
            done.setdefault(lid, []).append(True)
            for t in tx:
                row = trade_row(t, leagues[lid]["f"])
                if row and row[1] > 0 and row[0] not in rows:
                    rows[row[0]] = row; by_season[leagues[lid]["s"]] = by_season.get(leagues[lid]["s"], 0) + 1
    for lid, oks in done.items():
        if all(oks):
            leagues[lid]["b"] = 1; leagues[lid]["r"] = now
            if leagues[lid]["s"] == season: leagues[lid]["w"] = week   # the week of this league's own season it was read through
    tried = len(jobs) - skipped_n
    if tried and failed > tried * 0.5:
        sys.exit(f"{failed} of {tried} transaction calls failed; nothing written")
    # 4. merge into month files (only ever adds)
    by_month = {}
    for row in rows.values(): by_month.setdefault(datetime.fromtimestamp(row[1], timezone.utc).strftime("%Y-%m"), []).append(row)
    added = 0
    for m, new in sorted(by_month.items()):
        doc = load(f"{m}.json", {"fields": ["id", "t", "qb", "tep", "teams", "ppr", "bb", "sides"], "rows": []})
        have = {r[0] for r in doc["rows"]}; fresh = [r for r in new if r[0] not in have]
        if fresh:
            doc["rows"] = sorted(doc["rows"] + fresh, key=lambda r: (r[1], r[0])); save(f"{m}.json", doc); added += len(fresh)
    # (Dec 9, T-02) months saved before the change still hold Sleeper's transaction ids: replace them with the codes once
    for fn in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []:
        if not (len(fn) == 12 and fn[4] == "-" and fn.endswith(".json")): continue
        doc = load(fn, {"rows": []})
        if any(tid(r[0]) != r[0] for r in doc["rows"]):
            seen, rows2 = set(), []
            for r in doc["rows"]:
                r[0] = tid(r[0])
                if r[0] not in seen: seen.add(r[0]); rows2.append(r)
            doc["rows"] = sorted(rows2, key=lambda r: (r[1], r[0])); save(fn, doc)
    # 5. names: every player id in every saved month that has no name yet (so a failed lookup is retried next run).
    #    The repo's own data/sleeper-names.json first; Sleeper's big player list (about 15 MB, 60 s allowed) only for the rest.
    os.makedirs(OUT, exist_ok=True)   # a first run that finds no trades has not made the folder yet
    names = load("names.json", {}); ids = set()
    for fn in os.listdir(OUT):
        if len(fn) == 12 and fn[4] == "-" and fn.endswith(".json"):
            for r in load(fn, {"rows": []})["rows"]:
                for s in r[7]: ids.update(s[0])
    missing = ids - set(names)
    if missing:
        try:
            with open(os.path.join(ROOT, "data", "sleeper-names.json"), encoding="utf-8") as f: local = (json.load(f) or {}).get("p") or {}
        except (OSError, ValueError):
            local = {}
        for pid in list(missing):
            x = local.get(pid)
            if x and x[0]: names[pid] = [x[0], x[1] or "", x[2] or ""]; missing.discard(pid)
        allp = get("/players/nfl", timeout=60) if missing else None
        for pid in list(missing):
            p = (allp or {}).get(pid)
            if p: names[pid] = [((p.get("first_name") or "") + " " + (p.get("last_name") or "")).strip() or pid, p.get("position") or "", p.get("team") or ""]; missing.discard(pid)
        save("names.json", names)
    # (Dec 11, Fable R28-08) Sleeper's placeholder for a deleted player id: store it as an unknown player, no position
    bad = [k for k, v in names.items() if v and str(v[0]).strip().lower() == "player invalid"]
    if bad:
        for k in bad: names[k] = ["Unknown player", "", ""]
        save("names.json", names)
    os.makedirs(os.path.dirname(STATE) or ".", exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(leagues, f, separators=(",", ":"))
    with open(tmp, encoding="utf-8") as f: json.load(f)
    os.replace(tmp, STATE)
    if os.path.exists(OLD_LEAGUES): os.remove(OLD_LEAGUES)   # the one-time move: the published copy goes
    months = {}
    for fn in sorted(os.listdir(OUT)):   # month files only
        if len(fn) == 12 and fn[4] == "-" and fn.endswith(".json"): months[fn[:7]] = len(load(fn, {"rows": []})["rows"])
    n_next = sum(1 for v in leagues.values() if nxt and v.get("s") == nxt)
    save("index.json", {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "season": season, "week": week,
                        "leagues": sum(1 for v in leagues.values() if v.get("s") == season), "next_season": nxt, "next_leagues": n_next,
                        "trades": sum(months.values()), "months": months})
    write_counts()
    per = "; ".join(f"{s}: {sum(1 for v in leagues.values() if v.get('s') == s and not v.get('arch'))} read, {len(found[s])} found, "
                    f"{min(len(found[s]), max(room[s], 0))} added, {by_season.get(s, 0)} trades seen" for s in targets)
    print(f"season {season} week {week}: {len(leagues)} leagues [{per}; {archived} renewed and archived], {len(jobs)} transaction calls "
          f"({failed} failed, {skipped_n} left for next run), {added} new trades, {len(missing)} names missing, {sum(months.values())} total; {CALLS[0]} API calls in {time.time() - T0:.0f}s")


if __name__ == "__main__":
    if "--counts" in sys.argv[2:]:
        print("counts.json: %d trades, %d players" % write_counts())
    else:
        main()
