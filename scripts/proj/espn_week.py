"""ESPN's public weekly projections for the week about to be played, as one more source for mix.py (J24, J153). Held: build_proj.ESPN_ON is off until J24's January exam and the owner's yes.

  read(season, week)   {ESPN id: projected points} for QB, RB, WR and TE, or {} on any trouble (an error, a page without players, another season's page, too few men)
  by_sleeper(...)      the same by Sleeper id, for the men Sleeper projects this run; {} when ESPN's page has no numbers for the week yet

One request a build (no login, no cookie), the one scripts/backtests/espn_proj_lab/fetch_espn.py made for 2018-2026 (branch swarm/proj-lab). Points are ESPN's default full PPR, -2 an interception,
as they were in both tests."""
from __future__ import annotations

import json
import urllib.request

URL = "https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/{s}/segments/0/leaguedefaults/3?scoringPeriodId={w}&view=kona_player_info"
SLOTS = [0, 2, 4, 6]                        # ESPN's slot numbers for QB, RB, WR, TE
FILTER = {"players": {"filterSlotIds": {"value": SLOTS}, "limit": 1200, "sortPercOwned": {"sortPriority": 1, "sortAsc": False}}}
POS = {1: "QB", 2: "RB", 3: "WR", 4: "TE"}
HOLE, FOUR = .2, 4.                         # NUMBERS N341: when more than this share of the men Sleeper has at 4 or more stand at 0, ESPN's page isn't filled in for the week (86% in Week 1 of 2023, 1.7% at most in any other week of 2018-2025)
LEAST = 5                                   # NUMBERS N341: fewer men with a number than this a team still to play is a broken answer, N178's rule for the mix itself


def fetch(season, week):
    req = urllib.request.Request(URL.format(s=season, w=week), headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0", "X-Fantasy-Filter": json.dumps(FILTER)})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode())


def parse(doc, season, week):
    """the week's projection rows (statSourceId 1 = projected, statSplitTypeId 1 = one week) of that season alone"""
    out = {}
    for e in doc["players"]:
        p = e.get("player") or {}
        if p.get("defaultPositionId") not in POS or p.get("id") is None: continue
        for s in p.get("stats") or []:
            if (s.get("seasonId"), s.get("scoringPeriodId"), s.get("statSourceId"), s.get("statSplitTypeId")) == (season, week, 1, 1) and isinstance(s.get("appliedTotal"), (int, float)): out[str(p["id"])] = float(s["appliedTotal"])
    return out


def read(season, week, fetch=fetch):
    try: out = parse(fetch(season, week), season, week)
    except Exception as e: print(f"  ESPN: not used ({type(e).__name__}: {str(e)[:120]})"); return {}      # noqa: BLE001  a source less, never a broken build
    print(f"  ESPN: {len(out)} players with a number for Week {week}"); return out


def by_sleeper(raw, sid_of, lines, teams):
    """{Sleeper id: ESPN's points} for the men in lines (mix.sleeper_lines), or {}: nobody at all when the page is a hole or too thin. sid_of: {ESPN id: Sleeper id}"""
    got = {sid_of[k]: v for k, v in raw.items() if sid_of.get(k) in lines}; big = [v for k, v in got.items() if lines[k]["sl"] >= FOUR]; zero = sum(v <= 0 for v in big) / len(big) if big else 1.
    if raw and (len(got) < LEAST * len(teams) or zero > HOLE): print(f"  ESPN: not used ({len(got)} players matched, {zero:.0%} of those Sleeper has at {FOUR:g} or more stand at 0)"); return {}
    return got
