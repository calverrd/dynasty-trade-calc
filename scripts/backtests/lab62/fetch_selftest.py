#!/usr/bin/env python3
"""Lab 62 Part B: a self-test of fetch_leagues.py against a made-up Sleeper on localhost (no real league; no network).
Three made-up leagues, two of them in the current season, with one trade, one waiver move and one failed trade a week.
Checks: only current-season leagues are sampled, only completed trades are kept (parsed by the crawler's trade_row), the
output holds no league id, and a missing week marks the league as not read in full.
usage: python scripts/backtests/lab62/fetch_selftest.py <repo root>
"""
import json, os, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
LEAGUES = {"900000000000000101": {"f": [2, 0.5, 12, 1, 0], "s": "2026"}, "900000000000000102": {"f": [1, 0, 10, 1, 0], "s": "2026"},
           "900000000000000103": {"f": [1, 0, 12, 1, 0], "s": "2025"}}

def tx(lid, r):
    base = int(lid[-3:]) * 1000 + r
    trade = {"type": "trade", "status": "complete", "transaction_id": f"{base}1", "roster_ids": [1, 2], "status_updated": (1765000000 + r * 86400) * 1000,
             "adds": {"9221": 1, "9488": 2, "8150": 2}, "draft_picks": [{"season": "2027", "round": 2, "owner_id": 1}], "waiver_budget": []}
    failed = dict(trade, status="failed", transaction_id=f"{base}2")
    waiver = {"type": "waiver", "status": "complete", "transaction_id": f"{base}3", "roster_ids": [3], "adds": {"1": 3}}
    return [trade, failed, waiver]

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/state/nfl": body = {"league_season": "2026", "week": 3, "season_type": "regular"}
        elif p.startswith("/league/") and "/transactions/" in p:
            lid, r = p.split("/")[2], int(p.split("/")[-1])
            if lid == "900000000000000102" and r == 2: self.send_response(500); self.end_headers(); return   # a week that fails
            body = tx(lid, r)
        else: self.send_response(404); self.end_headers(); return
        b = json.dumps(body).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)

srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as d:
    st = os.path.join(d, "leagues.json"); json.dump(LEAGUES, open(st, "w")); out = os.path.join(d, "out.json")
    env = dict(os.environ, SLEEPER_BASE=f"http://127.0.0.1:{srv.server_port}", TRADE_STATE=st, TRADE_RATE="50", LAB62_LEAGUES="600")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/backtests/lab62/fetch_leagues.py"), ROOT, out], env=env, capture_output=True, text=True)
    print(r.stdout.strip()); print(r.stderr.strip()[-500:]) if r.returncode else None
    doc = json.load(open(out)); txt = open(out).read()
    # over the time budget: must stop before reading any league, and write nothing
    out2 = os.path.join(d, "out2.json"); env2 = dict(env, LAB62_BUDGET_MINUTES="0.0001")
    r2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/backtests/lab62/fetch_leagues.py"), ROOT, out2], env=env2, capture_output=True, text=True)
    over_ok = r2.returncode != 0 and not os.path.exists(out2) and "Over the time budget" in r2.stderr
srv.shutdown()
checks = [
    ("two current-season leagues sampled", len(doc["leagues"]) == 2),
    ("weeks 1-3 read", doc["rounds"] == 3),
    ("completed trades only (3 a league, one per week; the failed week drops one)", sorted(len(l["rows"]) for l in doc["leagues"]) == [2, 3]),
    ("a failed week marks the league as not read in full", sorted(l["ok"] for l in doc["leagues"]) == [False, True]),
    ("rows in trade_row's layout (one-way code, time, 5 format fields, 2 sides)", all(len(x) == 8 and x[0].startswith("h") and len(x[7]) == 2 for l in doc["leagues"] for x in l["rows"])),
    ("no league id in the output", not any(lid in txt for lid in LEAGUES)),
    ("over the time budget: stops before reading any league and writes nothing", over_ok),
]
for name, ok in checks: print(("ok   " if ok else "FAIL ") + name)
sys.exit(0 if all(ok for _, ok in checks) else 1)
