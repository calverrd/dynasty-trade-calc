"""Self-test of scripts/drafts/rookie_adp.py against a made-up Sleeper (no network): which drafts count, drafts under way, the averages by hand, a second
run that reads only what can have changed, and nothing identifying in the file. usage: python3 tests/site/check_rookie_adp.py [repo root]"""
import http.server, json, math, os, re, shutil, subprocess, sys, tempfile, threading, time
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); NOW = int(time.time() * 1000); DAY = 86400000; Y = 2026
res = []; ok = lambda c, n, x="": (res.append(bool(c)), print(("ok   " if c else "FAIL ") + n + ("" if c else f" :: {x}"[:500])))
def picks(ids, exp="0"): return [{"pick_no": i + 1, "player_id": p, "metadata": {"first_name": "F" + p, "last_name": "L" + p, "position": "WR" if int(p[1:]) % 2 else "RB", "years_exp": exp}, "picked_by": "user-secret"} for i, p in enumerate(ids)]
base = [f"r{i}" for i in range(1, 60)]; swap = lambda a: [a[1], a[0], *a[2:]]
def dr(i, ids, status="complete", rounds=4, kind="linear", start=NOW - 3 * DAY, last=NOW - DAY, sf=1, exp="0", teams=12):
    return {"draft_id": f"D{i}", "season": str(Y), "status": status, "type": kind, "start_time": start, "last_picked": last, "metadata": {"name": "Secret League"}, "settings": {"teams": teams, "rounds": rounds, "slots_super_flex": sf, "slots_qb": 1}}, picks(ids, exp)
D = {"L1": dr(1, base[:48]), "L2": dr(2, swap(base[:48])), "L3": dr(3, base[:10], "drafting"), "L4": dr(4, base[:3], "drafting"),   # 4: too few picks in
     "L5": dr(5, base[:48], rounds=20), "L6": dr(6, base[:48], kind="auction"), "L7": dr(7, base[:48], exp="3"), "L8": dr(8, base[:48], start=NOW - 400 * DAY),
     "L9": dr(9, base[:48], last=NOW - 40 * DAY), "L10": dr(10, base[:48], sf=0), "L11": dr(11, base[:36], teams=6), "L12": dr(12, base[:48], "pre_draft")}
hits = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        hits.append(self.path); m = re.match(r"/league/(L\d+)/drafts$", self.path); q = re.match(r"/draft/D(\d+)/picks$", self.path)
        b = [D[m[1]][0]] if m and m[1] in D else D[f"L{q[1]}"][1] if q else None
        self.send_response(200 if b is not None else 404); self.end_headers(); self.wfile.write(json.dumps(b).encode())
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
T = tempfile.mkdtemp(); os.makedirs(f"{T}/data"); json.dump({**{k: {"s": str(Y)} for k in D}, "L99": {"s": "2025"}}, open(f"{T}/leagues.json", "w"))
env = {**os.environ, "SLEEPER_BASE": f"http://127.0.0.1:{srv.server_port}", "ADP_RATE": "500", "TRADE_STATE": f"{T}/leagues.json", "ADP_STATE": f"{T}/adp.json"}
go = lambda y=Y: subprocess.run([sys.executable, f"{ROOT}/scripts/drafts/rookie_adp.py", T, str(y)], env=env, capture_output=True, text=True)
r = go(); F = f"{T}/data/rookie-adp.json"; doc = json.load(open(F)) if os.path.exists(F) else {"classes": {}}; sf = doc["classes"].get(str(Y), {}).get("sf", {}); P = {p[0]: p for p in sf.get("p", [])}
ok(r.returncode == 0 and sf.get("n") == 3 and sf.get("live") == 1, f"three drafts count (two finished, one under way with 10 picks); startup, auction, veteran, last year's, 40 days old, 6-team, 3 picks in and not started don't", r.stdout + r.stderr + str(sf)[:200])
g = lambda *v: round(math.exp(sum(math.log(x) for x in v) / len(v)), 2)
ok(P.get("Fr1 Lr1", [0] * 5)[2:] == [g(1, 2, 1), 1.0, 3] and P.get("Fr2 Lr2", [0] * 5)[2:] == [g(2, 1, 2), 1.0, 3], f"averages by hand: 1, 2, 1 = {g(1, 2, 1)} and 2, 1, 2 = {g(2, 1, 2)}, from 3 drafts", str(P.get("Fr1 Lr1")))
ok(P.get("Fr30 Lr30", [0] * 5)[2:] == [30.0, 0.667, 2], "a player the live draft hasn't reached: it says nothing about him (2 drafts, not 3)", str(P.get("Fr30 Lr30")))
ok("oneqb" not in doc["classes"].get(str(Y), {}), "one 1QB draft is too few: no 1QB list")
ok(not re.search(r"Secret|user-|\bD\d|\bL\d+\"", open(F).read()) and "Secret" not in open(f"{T}/adp.json").read(), "no league, draft or user in the file or the saved state")
n1 = len(hits); hits.clear(); D["L3"] = dr(3, swap(base[:14]), "drafting"); r = go(); P = {p[0]: p for p in json.load(open(F))["classes"][str(Y)]["sf"]["p"]}
ok("/draft/D1/picks" not in hits and "/league/L1/drafts" not in hits and "/draft/D3/picks" in hits and P["Fr1 Lr1"][2] == g(1, 2, 2), f"second run: finished drafts aren't read again ({n1} calls, then {len(hits)}), the live one is, and its new picks count", str(hits))
b4 = open(F).read(); r = go(2031); ok(r.returncode == 0 and open(F).read() == b4 and "isn't over yet" in r.stdout, "a class whose NFL draft isn't over: nothing read, file unchanged", r.stdout + r.stderr)
# the evening itself: 3 drafts finished, 77 still in their first round. A man all three finished ones took at 18 is in the list; one taken in 2 of 60 finished drafts isn't (under 5%), one in 3 of 60 is
sys.path.insert(0, f"{ROOT}/scripts/drafts"); import rookie_adp as A
men = lambda ids: {p: (i + 1, p, "WR") for i, p in enumerate(ids)}; full = [f"m{i}" for i in range(1, 49)]; eve = [{"T": 48, "c": 48, "picks": men(full)}] * 3 + [{"T": 48, "c": 8, "picks": men(full[:8])}] * 77; q = {r[0]: r for r in A.average(eve)["p"]}
ok(q.get("m18", [0] * 5)[2:] == [18.0, 0.037, 3] and len(q) == 48 and q["m1"][4] == 80, "77 drafts in their first round don't hide a man the 3 finished ones took at 18", str(q.get("m18")))
rare = lambda k: {r[0] for r in A.average([{"T": 49, "c": 49, "picks": men(full + ["late"])}] * k + [{"T": 49, "c": 49, "picks": men(full + ["other"])}] * (60 - k))["p"]}
ok("late" not in rare(2) and "late" in rare(3), "among finished drafts the cut is still 5%: 2 of 60 isn't listed, 3 of 60 is")
# the half-hourly lines (rookie-adp.yml): every half hour from 3:20 to 11:50 pm Central on the draft's last day, whichever day that is; on any other day they read nothing
from datetime import datetime, timedelta, timezone
yml = open(f"{ROOT}/.github/workflows/rookie-adp.yml").read(); half = [c for c in re.findall(r'cron: "([^"]+)"', yml) if c.startswith("20,50 ")]
fits = lambda f, v: any((int(a.split("-")[0]) <= v <= int(a.split("-")[-1])) for a in f.split(","))
fires = lambda t: any(fits(h, t.hour) and fits(d, t.day) and fits(m, t.month) and str(t.minute) in mi.split(",") for mi, h, d, m, _w in (c.split() for c in half))
gaps, late, stray = [], [], []; ends0 = dict(A.DRAFT_END)
for d in range(7):
    end = datetime(2027, 4, 25, tzinfo=timezone.utc) + timedelta(days=d); A.DRAFT_END[2027] = end.strftime("%Y-%m-%d"); first = end + timedelta(hours=20, minutes=20)
    for i in range(18): t = first + timedelta(minutes=30 * i); (gaps if not fires(t) else late if not (A.evening(2027, t.timestamp()) and A.evening(2027, t.timestamp() + 80 * 60)) else []).append(t.isoformat())
    for h in range(24 * 10): t = datetime(2027, 4, 24, 0, 20, tzinfo=timezone.utc) + timedelta(hours=h); (stray.append(t.isoformat()) if fires(t) and A.evening(2027, t.timestamp()) and not first <= t <= first + timedelta(hours=8, minutes=30) else None)
A.DRAFT_END.clear(); A.DRAFT_END.update(ends0)
ok(len(half) == 4 and not gaps and not late and not stray and "SCHEDULE: ${{ github.event.schedule || inputs.slot }}" in yml, "the half-hourly lines cover 3:20 to 11:50 pm Central for a draft ending on any day from April 25 to May 1, a job 80 minutes late still reads, and no other day does", [gaps[:3], late[:3], stray[:3]])
ok(re.search(r"- name: Commit if anything changed.*\n\s+if: \$\{\{ !cancelled\(\) \}\}", yml), "the experts' order is committed also when the drafts couldn't be read")
b4 = open(F).read(); hits.clear(); env["SCHEDULE"] = half[0]; r = go(); n_e = len(hits); hits.clear(); env["SCHEDULE"] = "5 */2 25-30 4 *"; r2 = go()
ok(r.returncode == 0 and n_e == 0 and "two-hourly reads are enough" in r.stdout and len(hits) > 0, f"started by a half-hourly line on another day it asks Sleeper for nothing; by a two-hourly one it reads ({len(hits)} calls)", r.stdout + r.stderr)
shutil.rmtree(T); srv.shutdown(); print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed"); sys.exit(0 if all(res) else 1)
