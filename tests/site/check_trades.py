#!/usr/bin/env python3
"""Trade log crawler (scripts/trades/crawl_trades.py) against a made-up Sleeper API on localhost (swarm Pass 2, Dec 17).

No real league, manager or trade is used. The mock answers the crawler's own seed ids with an old-season league (the
lost-cache-after-a-rollover case), and everything else from made-up ids. Three runs share one state file:

  run 1  empty state (a lost Actions cache), seeds from an old season: this season's leagues are found anyway through the
         seeds' managers; next season's league (renewed from one of them) is found and read at week 1 only; a 3-team
         trade, a pick-only trade and next season's offseason trade are logged; a trade that didn't complete is not
  run 2  the renewed league's old copy is archived and not read; a league last read at week 9 is read 9..15 (a gap);
         week 12 of it fails (500, injected): its other weeks' trades are kept, its read marker is not moved
  run 3  that league is read from week 9 again, and the trade in the failed week is logged

usage: python3 tests/site/check_trades.py <repo root> [--script <crawler path>]   (--script: run an older crawler; the
negative control: the crawler before Dec 17 fails 7 of the 9 run-1 checks and stops)
"""
import base64, json, os, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "."
SCRIPT = sys.argv[sys.argv.index("--script") + 1] if "--script" in sys.argv else os.path.join(ROOT, "scripts", "trades", "crawl_trades.py")

# the crawler's seeds: made-up leagues of an old season, in the link that the secret MY_LEAGUES holds (scripts/my_leagues.py; Dec 30 2026: the real ones left the source)
SEEDS = ["900000000000000011", "900000000000000012", "900000000000000013"]
MY = "https://example.com/?my=" + base64.urlsafe_b64encode(json.dumps([[s, "Someone", 0, 0, "auto"] for s in SEEDS]).encode()).decode().rstrip("=")

def lg(lid, season, prev=None, status="in_season"):
    return {"league_id": lid, "season": season, "sport": "nfl", "status": status, "total_rosters": 12, "previous_league_id": prev,
            "settings": {"type": 2, "best_ball": 0}, "roster_positions": ["QB", "RB", "WR", "TE", "FLEX", "SUPER_FLEX"],
            "scoring_settings": {"rec": 1, "bonus_rec_te": 0.5}}
def trade(txid, ms, rids, adds=None, picks=None, status="complete"):
    return {"type": "trade", "status": status, "transaction_id": txid, "status_updated": ms, "created": ms, "roster_ids": rids,
            "adds": adds, "draft_picks": picks or [], "waiver_budget": []}

T = 1765000000000   # Dec 2025-ish; the month file name doesn't matter here
LEAGUES = {s: lg(s, "2025") for s in SEEDS}
LEAGUES.update({"900001": lg("900001", "2026"), "900002": lg("900002", "2026"), "900003": lg("900003", "2027", prev="900001", status="pre_draft")})
USERS = {"u1": {"2026": ["900001", "900002"], "2027": ["900003"]}, "u2": {"2026": ["900002"], "2027": []}}
TX = {
    ("900001", 15): [trade("tx-three", T, [1, 2, 3], adds={"p1": 1, "p2": 2, "p3": 3})],                          # 3 teams
    ("900001", 14): [trade("tx-picks", T + 1, [4, 5], picks=[{"season": "2027", "round": 1, "owner_id": 4}, {"season": "2027", "round": 2, "owner_id": 5}])],
    ("900001", 13): [trade("tx-failed", T + 2, [1, 2], adds={"p4": 1, "p5": 2}, status="failed")],
    ("900002", 15): [trade("tx-b15", T + 3, [1, 2], adds={"p6": 1, "p7": 2})],
    ("900003", 1): [trade("tx-next", T + 6, [1, 2], adds={"p12": 1, "p13": 2})],
}
LOG = []; FAIL = set()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0].strip("/").split("/")[1:]   # drop "v1"
        LOG.append("/".join(p)); body = None
        if p == ["state", "nfl"]: body = {"week": 15, "season_type": "regular", "league_season": "2026", "league_create_season": "2027"}
        elif p[:1] == ["league"] and len(p) == 2: body = LEAGUES.get(p[1])
        elif p[:1] == ["league"] and p[2:3] == ["users"]: body = [{"user_id": "u1"}, {"user_id": "u2"}] if p[1] in LEAGUES else None
        elif p[:1] == ["league"] and p[2:3] == ["transactions"]:
            key = (p[1], int(p[3]))
            if key in FAIL: self.send_response(500); self.end_headers(); return
            body = TX.get(key, [])
        elif p[:1] == ["user"] and p[2:4] == ["leagues", "nfl"]: body = [LEAGUES[l] for l in USERS.get(p[1], {}).get(p[4], [])]
        elif p == ["players", "nfl"]: body = {}
        if body is None: self.send_response(404); self.end_headers(); return
        b = json.dumps(body).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)

srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = tempfile.mkdtemp(prefix="trades-"); state = os.path.join(tmp, "state", "leagues.json")
env = dict(os.environ, SLEEPER_BASE=f"http://127.0.0.1:{srv.server_address[1]}/v1", TRADE_STATE=state, TRADE_RATE="500", TRADE_SAMPLE="30", MY_LEAGUES=MY)
ok_n = bad_n = 0
def check(name, cond, detail=""):
    global ok_n, bad_n
    if cond: ok_n += 1; print("  ok  ", name)
    else: bad_n += 1; print("  FAIL", name, detail)
def run():
    LOG.clear()
    r = subprocess.run([sys.executable, SCRIPT, tmp], env=env, capture_output=True, text=True, timeout=300)
    print("   ", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1])
    return r.returncode
def logged():
    ids = set()
    d = os.path.join(tmp, "data", "trades")
    for fn in os.listdir(d) if os.path.isdir(d) else []:
        if len(fn) == 12 and fn[4] == "-": ids |= {r[0] for r in json.load(open(os.path.join(d, fn)))["rows"]}
    return ids
def code(x):   # the crawler's own one-way code for a transaction id (production helper, imported from the real script)
    import importlib.util
    spec = importlib.util.spec_from_file_location("ct", os.path.join(ROOT, "scripts", "trades", "crawl_trades.py")); m = importlib.util.module_from_spec(spec)
    sys_argv = sys.argv; sys.argv = ["x", tmp]; spec.loader.exec_module(m); sys.argv = sys_argv
    return m.tid(x)
def reads(lid): return sorted({int(x.split("/")[-1]) for x in LOG if x.startswith(f"league/{lid}/transactions/")})   # weeks asked (retries once)
st = lambda: json.load(open(state)) if os.path.exists(state) else {}

print(f"crawler: {SCRIPT}\nseeds answered as 2025 leagues: {len(SEEDS)}")
print("run 1 (empty state, old-season seeds)")
check("run 1 exits 0", run() == 0)
S = st(); L = logged()
check("this season's leagues found through the seeds' managers", "900001" in S and "900002" in S, sorted(S))
check("next season's league found", S.get("900003", {}).get("s") == "2027", S.get("900003"))
check("next season's league read at week 1 only", reads("900003") == [1], reads("900003"))
check("3-team trade logged", code("tx-three") in L)
check("pick-only trade logged", code("tx-picks") in L)
check("next season's offseason trade logged", code("tx-next") in L)
check("a trade that didn't complete is not logged", code("tx-failed") not in L)
check("renewed league back-filled before it is archived", reads("900001") == list(range(1, 16)) and not S.get("900001", {}).get("arch"), reads("900001"))

if "900002" not in S:
    print(f"{ok_n} passed, {bad_n} failed (stopped: run 1 found no leagues, so runs 2 and 3 can't be checked)"); srv.shutdown(); sys.exit(1)
print("run 2 (900002 last read at week 9; its week 12 fails)")
S["900002"]["w"] = 9; json.dump(S, open(state, "w")); FAIL.add(("900002", 12))
# trades that landed in weeks 10 and 12 after the league's last read (the old crawler only reads 14 and 15 here)
TX[("900002", 10)] = [trade("tx-b10", T + 4, [1, 2], adds={"p8": 1, "p9": 2})]
TX[("900002", 12)] = [trade("tx-b12", T + 5, [1, 2], adds={"p10": 1, "p11": 2})]
check("run 2 exits 0", run() == 0)
S = st(); L = logged()
check("renewed league archived", S.get("900001", {}).get("arch") == 1, S.get("900001"))
check("archived league not read", reads("900001") == [], reads("900001"))
check("gap read from week 9 through 15", reads("900002") == list(range(9, 16)), reads("900002"))
check("trade in a gap week logged", code("tx-b10") in L)
check("failed week: read marker not moved", S["900002"].get("w") == 9, S["900002"].get("w"))
check("failed week: its trade not logged yet", code("tx-b12") not in L)

print("run 3 (week 12 answers again)")
FAIL.clear()
check("run 3 exits 0", run() == 0)
S = st(); L = logged()
check("re-read from week 9 after the failure", reads("900002") == list(range(9, 16)), reads("900002"))
check("the failed week's trade logged", code("tx-b12") in L)
check("read marker moved to this week", S["900002"].get("w") == 15, S["900002"].get("w"))
idx = json.load(open(os.path.join(tmp, "data", "trades", "index.json")))
check("index counts next season's leagues", idx.get("next_season") == "2027" and idx.get("next_leagues") == 1, idx)
n = sum(len(json.load(open(os.path.join(tmp, "data", "trades", f)))["rows"]) for f in os.listdir(os.path.join(tmp, "data", "trades")) if len(f) == 12 and f[4] == "-")
check("no trade logged twice", n == len(L), (n, len(L)))
srv.shutdown()
print(f"{ok_n} passed, {bad_n} failed")
sys.exit(1 if bad_n else 0)
