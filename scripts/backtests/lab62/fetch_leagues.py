#!/usr/bin/env python3
"""Lab 62 Part B, step 1 (PLAN.md): each sampled league's trades, read the trade crawler's way.

Runs in GitHub Actions only. It reads the crawler's league list (restored read-only from the Actions cache), takes a fixed-
seed sample, and reads each league's transactions with the crawler's own get() (same rate limit) and trade_row() (same
parse). It writes a temp file grouped by league: no league id, name or user goes in it (leagues are numbered 0, 1, ...),
and the workflow never uploads or commits it. It prints counts only.

usage: python scripts/backtests/lab62/fetch_leagues.py <repo root> <out.json>
env:   TRADE_STATE (the crawler's league list), LAB62_LEAGUES (600), LAB62_SEED (62), SLEEPER_BASE / TRADE_RATE (crawler's)
"""
import json, os, random, sys
from concurrent.futures import ThreadPoolExecutor
ROOT, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(ROOT, "scripts", "trades"))
import crawl_trades as ct   # the crawler's own helpers; importing runs nothing (main() is guarded)

N = int(os.environ.get("LAB62_LEAGUES", 600))   # the plan's sample size (PLAN.md Part B)
SEED = int(os.environ.get("LAB62_SEED", 62))
BUDGET = float(os.environ.get("LAB62_BUDGET_MINUTES", 45))   # the workflow's 60-minute limit, less time for the rest of the job

state = ct.get("/state/nfl")
if not state or not state.get("league_season"): sys.exit("Sleeper state not readable")
season = str(state["league_season"]); week = int(state.get("week") or 0); stype = state.get("season_type")
last_round = 18 if stype == "post" else max(1, week)
with open(ct.STATE, encoding="utf-8") as f: leagues = json.load(f)
pool = sorted(l for l, v in leagues.items() if v.get("s") == season)
random.Random(SEED).shuffle(pool)
sample = pool[:N]
# the call budget, before any league is read (CLAUDE.md rule 4): calls / rate against the time allowed
planned = len(sample) * last_round; minutes = planned / ct.RATE / 60
print(f"Lab 62 Part B fetch plan: {len(sample)} leagues x {last_round} weeks = {planned} calls at {ct.RATE:g} a second = {minutes:.1f} minutes (budget {BUDGET:g}).")
if minutes > BUDGET: sys.exit(f"Over the time budget: nothing fetched. Lower LAB62_LEAGUES or raise the budget with the workflow's timeout.")
calls_before = ct.CALLS[0]
# four workers, as the crawler uses; ct.get's rate limit is shared across threads (its lock), so the call rate is unchanged
jobs = [(i, r) for i in range(len(sample)) for r in range(1, last_round + 1)]
with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda j: (j, ct.get(f"/league/{sample[j[0]]}/transactions/{j[1]}")), jobs))
per = [{"ok": True, "rows": {}} for _ in sample]
for (i, r), tx in got:
    if tx is None: per[i]["ok"] = False; continue
    for t in tx:
        row = ct.trade_row(t, leagues[sample[i]]["f"])
        if row and row[1] > 0: per[i]["rows"][row[0]] = row
out = [{"ok": p["ok"], "rows": sorted(p["rows"].values(), key=lambda x: x[1])} for p in per]
with open(OUT, "w", encoding="utf-8") as f: json.dump({"season": season, "week": week, "rounds": last_round, "leagues": out}, f)
print(f"Lab 62 Part B fetch: {len(pool)} current-season leagues in the crawler's list; sampled {len(sample)} (seed {SEED}); "
      f"weeks 1-{last_round}; {ct.CALLS[0] - calls_before} calls, {ct.CALLS[1]} failed; "
      f"{sum(1 for x in out if x['ok'])} leagues read in full; {sum(len(x['rows']) for x in out)} trades.")
