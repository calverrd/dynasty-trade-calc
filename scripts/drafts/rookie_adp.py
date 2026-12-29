#!/usr/bin/env python3
"""Average picks in real rookie drafts of public Sleeper dynasty leagues -> data/rookie-adp.json (the Draft Board's order and odds).

Standard library only; Sleeper's public read API, no key. Published: for each class and format (sf = superflex or 2 QB, oneqb), the
number of drafts (and how many are still under way), their usual length, and each player's geometric mean pick, share of drafts he was taken in
and the number of drafts that say something about him. No league, team or user names or ids.

Which drafts count (the same rules as scripts/backtests/draft_avail, where the odds were tested): not an auction, 8+ teams, 3-6 rounds, at
least 90% of the picks rookies, started after the NFL draft ended. A finished draft he wasn't taken in counts as 1.25 x its length.
Drafts still under way count too (test 5 there: on the Sunday after the NFL draft next to none are finished, and reading the live ones beat
the list alone in all five classes). With c picks in, one says something about a player if he's been taken, or if c is past 1.25 x where
he usually goes; then it counts as 1.25 x c. Players taken in under 5% of the drafts (or fewer than 2) are left out.

usage: rookie_adp.py <repo root> <season>            read the trade log's league list ($TRADE_STATE): drafts under way, and those finished in the last 21 days
       rookie_adp.py <repo root> --from <drafts.jsonl> <players.json> <season>...     whole past classes, from the lab's crawl
Drafts already read are kept in $ADP_STATE (default .trade-state/rookie-drafts.json: a one-way code, end time, format, picks), not in the published folder.
The file is only written when a class has at least 3 drafts in a format; a class already there is replaced only by one with at least as many drafts or a newer date.
env: SLEEPER_BASE (tests), ADP_RATE (5 calls a second), ADP_MINUTES (25), SCHEDULE (the workflow's cron line that started it: the half-hourly ones read only on the draft's last evening)
"""
import collections, hashlib, json, math, os, statistics, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

BASE = os.environ.get("SLEEPER_BASE", "https://api.sleeper.app/v1")
RATE = float(os.environ.get("ADP_RATE", 5)); MINUTES = float(os.environ.get("ADP_MINUTES", 25)); T0 = time.time()
# last day of each NFL draft, noon Central (the lab's rule); a new class needs a line here (NUMBERS.md N215)
DRAFT_END = {2021: "2021-05-01", 2022: "2022-04-30", 2023: "2023-04-29", 2024: "2024-04-27", 2025: "2025-04-26", 2026: "2026-04-25", 2027: "2027-05-01"}
UNPICKED, WINDOW_DAYS, LEAST, SHARE, FEW = 1.25, 21, 3, 0.05, 6   # N215. FEW: a live draft needs this many picks in before it's read
_next = [0.0]


def get(path):
    for k in range(3):
        w = _next[0] - time.time(); _next[0] = max(time.time(), _next[0]) + 1 / RATE
        if w > 0: time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "dynasty-trade-calc rookie drafts"}), timeout=20) as r: return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code == 429: time.sleep(20 * (k + 1))
        except Exception: pass
        time.sleep(1.5 * (k + 1))
    return None


def code(x): return "d" + hashlib.sha256(("dtc-rookie-draft:" + str(x)).encode()).hexdigest()[:15]
def after(season, ms): return ms / 1000 >= datetime.fromisoformat(DRAFT_END[season] + "T17:00:00+00:00").timestamp()


def usable(season, teams, rounds, kind, start, picks, is_rookie):
    """The lab's rules. picks: [(pick no, player id, name, pos)]"""
    return bool(picks) and kind != "auction" and (teams or 0) >= 8 and 3 <= (rounds or 0) <= 6 and bool(start) and after(season, start) \
        and sum(1 for p in picks if is_rookie(p)) >= 0.9 * len(picks)


def average(ds):
    """ds: [{T (length), c (picks in; T when finished), picks: {id: (no, name, pos)}}] -> {n, live, len, p: [[name, pos, geometric mean pick, share taken, drafts that count for him]]}."""
    took, who = collections.defaultdict(list), {}
    for d in ds:
        for i, (no, name, pos) in d["picks"].items(): took[i].append(math.log(no)); who[i] = (name, pos)
    rows = []
    for i, v in took.items():
        if who[i][1] not in ("QB", "RB", "WR", "TE") or len(v) < 2: continue
        usual = math.exp(sum(v) / len(v)); out = [math.log(UNPICKED * d["c"]) for d in ds if i not in d["picks"] and (d["c"] >= d["T"] or d["c"] > UNPICKED * usual)]; n = len(v) + len(out)
        if len(v) < SHARE * n: continue   # of the drafts that say something about him: on the evening 70 drafts still in their first round would have hidden a man all three finished ones took at 18, and the board reads a man who isn't here as passed over
        rows.append([*who[i], round(math.exp((sum(v) + sum(out)) / n), 2), round(len(v) / len(ds), 3), n])
    return {"n": len(ds), "live": sum(d["c"] < d["T"] for d in ds), "len": round(statistics.median(d["T"] for d in ds)), "p": sorted(rows, key=lambda r: r[2])}


def live(season):
    sp = os.environ.get("ADP_STATE", os.path.join(ROOT, ".trade-state", "rookie-drafts.json")); state = json.load(open(sp)) if os.path.exists(sp) else {}
    lp = os.environ.get("TRADE_STATE", os.path.join(ROOT, ".trade-state", "leagues.json"))
    leagues = json.load(open(lp)); leagues = leagues.get("leagues", leagues); ids = [i for i, v in leagues.items() if str(v.get("s")) == str(season)]
    ids.sort(key=lambda i: state.get(code("L" + i), {}).get("t", 0)); read = 0   # least recently looked at first
    for lid in ids:
        if time.time() - T0 > MINUTES * 60: break
        lk = code("L" + lid)
        if state.get(lk, {}).get("done"): continue
        done = False
        for d in get(f"/league/{lid}/drafts") or []:
            dk, st = code(d["draft_id"]), d.get("settings") or {}
            if str(d.get("season")) != str(season) or d.get("status") not in ("complete", "drafting", "paused") or state.get(dk, {}).get("fin"): continue
            if d.get("type") == "auction" or not 3 <= (st.get("rounds") or 0) <= 6: continue   # a startup draft, or one without an order of picks
            pk = [(x["pick_no"], x["player_id"], " ".join(filter(None, [(x.get("metadata") or {}).get("first_name"), (x.get("metadata") or {}).get("last_name")])), (x.get("metadata") or {}).get("position"), (x.get("metadata") or {}).get("years_exp")) for x in get(f"/draft/{d['draft_id']}/picks") or [] if x.get("player_id")]
            read += 1
            fin = d["status"] == "complete"; c = max((p[0] for p in pk), default=0)
            if (fin or c >= FEW) and usable(season, st.get("teams"), st.get("rounds"), d.get("type"), d.get("start_time"), pk, lambda p: str(p[4]) == "0"):
                sf = (st.get("slots_super_flex") or 0) > 0 or (st.get("slots_qb") or 0) > 1
                # a live draft is read again next time; one that stops moving ages out by its last pick, like a finished one
                state[dk] = {"s": season, "e": d.get("last_picked") or d["start_time"], "sf": sf, "fin": fin, "c": c, "T": c if fin else st["teams"] * st["rounds"], "p": {p[1]: [p[0], p[2], p[3]] for p in pk}}; done = fin
        state[lk] = {"t": int(time.time()), "done": done}
    os.makedirs(os.path.dirname(sp) or ".", exist_ok=True); json.dump(state, open(sp + ".tmp", "w")); os.replace(sp + ".tmp", sp)
    new = [v for v in state.values() if v.get("s") == season and v["e"] / 1000 >= time.time() - WINDOW_DAYS * 86400]
    print(f"{len(ids)} leagues known for {season}, {read} drafts read now, {len(new)} in hand with a pick in the last {WINDOW_DAYS} days ({sum(not v['fin'] for v in new)} under way)")
    return {season: {k: average([{"T": d["T"], "c": d["c"], "picks": d["p"]} for d in new if d["sf"] == s]) for k, s in (("sf", True), ("oneqb", False)) if sum(d["sf"] == s for d in new) >= LEAST}}


def past(path, players, seasons):
    P = json.load(open(players)); out = {y: {True: [], False: []} for y in seasons}; seen = set()
    for l in open(path):
        try: d = json.loads(l)
        except ValueError: continue
        y = d["season"]
        if d["kind"] != "dyn" or y not in out or d["id"] in seen: continue
        seen.add(d["id"]); pk = [(p[0], p[1], P.get(p[1], {}).get("full_name") or "", p[2], p[4]) for p in d["picks"] if p[1]]
        rk = lambda p: str(p[4]) == "0" or str((P.get(p[1], {}).get("metadata") or {}).get("rookie_year")) == str(y)
        if usable(y, d["teams"], d["rounds"], d["type"], d["start"], pk, rk) and d["start"] / 1000 <= datetime.fromisoformat(f"{y}-09-15T00:00:00+00:00").timestamp():
            out[y][d["f"]["sf"] > 0 or d["f"]["qb"] > 1].append({"T": max(p[0] for p in pk), "c": max(p[0] for p in pk), "picks": {p[1]: (p[0], p[2], p[3]) for p in pk}})
    return {y: {k: average(v[s]) for k, s in (("sf", True), ("oneqb", False)) if len(v[s]) >= LEAST} for y, v in out.items()}


def evening(season, t):
    """the draft's last day from 3 pm Central to 3 am, when the half-hourly lines may read (N215; a job can start an hour or more after its time)"""
    s = datetime.fromisoformat(DRAFT_END[season] + "T20:00:00+00:00").timestamp(); return s <= t < s + 12 * 3600


def main():
    global ROOT
    if os.environ.get("SCHEDULE", "").startswith("20,50 ") and sys.argv[2] != "--from" and int(sys.argv[2]) in DRAFT_END and not evening(int(sys.argv[2]), time.time()):
        print("not the draft's last evening: the two-hourly reads are enough"); return
    ROOT = sys.argv[1]; dst = os.path.join(ROOT, "data", "rookie-adp.json"); old = json.load(open(dst)) if os.path.exists(dst) else {"classes": {}}
    if sys.argv[2] != "--from" and (int(sys.argv[2]) not in DRAFT_END or not after(int(sys.argv[2]), time.time() * 1000)):
        print(f"the {sys.argv[2]} NFL draft isn't over yet, or has no date in DRAFT_END: nothing to read"); return
    new = past(sys.argv[3], sys.argv[4], [int(y) for y in sys.argv[5:]]) if sys.argv[2] == "--from" else live(int(sys.argv[2]))
    for y, f in new.items():
        for k, v in f.items(): old["classes"].setdefault(str(y), {})[k] = v; print(y, k, v["n"], f"drafts ({v['live']} under way); first six:", ", ".join(f"{r[0]} {r[2]}" for r in v["p"][:6]))
    if not any(new.values()): print("no class has enough drafts yet: file unchanged"); return
    old["built"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"); tmp = dst + ".tmp"
    json.dump(old, open(tmp, "w"), separators=(",", ":"), ensure_ascii=False); json.load(open(tmp)); os.replace(tmp, dst)


if __name__ == "__main__": main()
