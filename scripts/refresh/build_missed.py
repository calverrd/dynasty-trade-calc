#!/usr/bin/env python3
"""Why a player has no stat line in a week: data/stats/missed/YYYY.json (owner, Dec 29 2026: "show all of their games, including
their byes and games they may have missed due to injury"). Read by the player card's Stats table and the Stats tab's game log
(index.html statsWeeks). Display only: no model, projection, value or odds reads it.

Usage: python build_missed.py RAW_DIR STATS_DIR [--rebuild] [--seasons 2025,2026]
  RAW_DIR gets nflverse's roster_weekly_YYYY.csv (2002 on), injuries_YYYY.csv (2009 on), snap_counts_YYYY.csv and the weekly stats (2013 on), players.csv
  and games.csv (the schedule). By default the current season is built, plus any earlier one with no file yet. A season that fails its checks keeps its
  old file, and the run ends 1.

Output: {season, weeks, built, p: {gsis id: {r: [[first week, last week, team, code, injury, report status, report week], ...]}}}
  Runs of weeks he has no stat line in, whether his team played or not; trailing empty fields are left off. A man with no stat
  line all season also has n, pos and s (Sleeper id), so his card can find him.
  "np" (played, no stats) and "pk" (played, and data/stats leaves out what he did) come from the snap counts, and their fifth field is his share of the
  offense's snaps, a whole number. The 2016-2025 files of data/stats list a man only in games he has a stat in (2013-2015 and 2026 list every
  game he took a snap in), so having no line there never means he didn't play. (Dec 29 2026: Gemini found them reading "No offensive snaps" or "Did not play": 7,824 weeks.)

What nflverse's files can and can't say (checked Dec 29 2026 against how often the men under each code have a stat line):
  2016 on     status is that week's: RES has no stat line (but for 8 rows in 2016). 2016-2018 don't say who was inactive on game day: ACT with no
              stat line is "dnp" unless the injury report had him Out. A man who isn't in the file that week is "off": the files
              leave out some reserve lists (Calvin Ridley's first eight weeks of 2022) and, in 2016, nearly every cut and practice
              squad man (Tom Brady's suspension). "none" (not on a roster) only where the file has him cut.
  2002-2015   status is where he ENDED the season (76% of RES rows with A01 have a stat line that week), so it is not used as
              the week's. The week's own flag is: A01 dressed, I01 / I02 inactive. A man on injured reserve or a practice squad
              isn't in the file that week: "off", or "res" when he ended the season on a reserve list and never came back.
The R, P and E codes have no published key: each meaning below was read from players whose case is known (named beside it), and from
which code follows which (R48 comes after R01 569 times, R49 after R27 in 7 of 9 stints and after R01 never)."""
import csv
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

REL = "https://github.com/nflverse/nflverse-data/releases/download"
FIRST, FIRST_INJ, FIRST_SNAP = 2002, 2009, 2013   # the first seasons nflverse has weekly rosters, injury reports and snap counts for (its 2012 snap file is empty)
WEEKLY_STATUS, GAME_DAY = 2016, 2019   # status is the week's from here on; INA (inactive on game day) is told apart from here on
POS = {"QB", "RB", "WR", "TE"}
# nflverse's roster files spell some teams another way, by era; data/stats uses today's
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "SL": "LA", "JAC": "JAX",
        "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU"}
RES = {"R01": "ir", "R48": "ir",                          # injured reserve; 48 = marked to return (James Conner 2026)
       "R04": "pup",                                      # Tarik Cohen 2021, Deshaun Watson 2025
       "R05": "nfi", "R27": "nfi", "R49": "nfi",          # Joe Mixon 2025, Nyheim Hines 2023; John Metchie 2022 (illness); 49 = marked to return (Clyde Edwards-Helaire 2024)
       "R59": "cov", "R62": "opt",                        # A.J. Dillon 2020; Damien Williams 2020 (opted out)
       "R30": "sus", "R33": "sus", "R40": "sus",          # Calvin Ridley 2022; Diontae Johnson 2024 (by the club); DeAndre Hopkins 2022
       "R02": "away", "R03": "away", "R06": "away", "R09": "away"}   # Drew Brees 2021 (retired); Brandon Aiyuk 2025 (left)
# RSR: from 2016 on only in 2020, Weeks 1-7, before R59 began, and it is two things: the COVID list (Cam Newton, Week 4) or, for a man already on a reserve or
# PUP list, usually his practice window before he comes off it (Denzel Mims, Week 6). read_rosters tells them apart by the week before. NWT: Le'Veon Bell 2018
STATUS = {"PUP": "pup", "RSN": "nfi", "SUS": "sus", "EXE": "ex", "DEV": "ps", "INA": "ina", "ACT": "act", "NWT": "away", "RET": "away",
          "RSR": "cov", "CUT": "none", "UFA": "none", "RFA": "none"}
MOVED = {"TRC", "TRD", "TRT"}          # a trade's or a claim's own row: it doesn't say where he was that week, so from 2016 on it is as if he weren't listed
BOX = ("attempts", "carries", "targets", "receptions", "passing_yards", "rushing_yards", "receiving_yards", "passing_tds", "rushing_tds", "receiving_tds")   # nflverse's weekly stats: something he did on offense
LISTED = {"ir", "res", "pup", "nfi", "cov", "opt", "sus", "ex", "out", "ina", "away", "np"}   # a man with no stat line all season is kept if he has one of these
FEWEST = 300        # NUMBERS N277: a season's file with fewer players than this isn't written (2002-2026 have 565 to 753)
MAX_DROP = 0.15     # the same 15% build_stats.py's check() allows a season's player count to fall by before it keeps the old file


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return True
        except Exception as e:  # noqa: BLE001
            if getattr(e, "code", None) == 404 or attempt == 3:
                print(f"  not available: {os.path.basename(path)} ({e})")
                return False
            time.sleep(5 * (attempt + 1))
    return False


def body(*parts):
    """The report's injury in a few words, or "" when it isn't one ("Not injury related - resting player")."""
    out = []
    for s in parts:
        s = " ".join((s or "").lower().split())
        if "personal" in s and len(s) < 40:
            s = "personal"
        elif "covid" in s:
            s = "COVID"
        elif "not injury" in s or "decision" in s or "suspension" in s or s in ("", "other", "note", "--") or len(s) > 28:   # NUMBERS N277: a sentence, not an injury (the longest real one is 25)
            continue
        s = {"quadricep": "quad", "achilles": "Achilles", "medical illness": "illness"}.get(s, s)
        if s not in out:
            out.append(s)
    return ", ".join(out)


def read_rosters(path, y):
    """{(gsis id, week): (team, code, name, pos, sleeper id)} for the regular season, one row a man a week."""
    rank, best, last, opted, rsr = {"act": 0, "ina": 1}, {}, {}, set(), set()
    with open(path, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            if x.get("game_type") != "REG" or not x.get("gsis_id") or not str(x.get("week", "")).split(".")[0].isdigit():
                continue
            st, d, w = (x.get("status") or "").strip(), (x.get("status_description_abbr") or "").strip(), int(float(x["week"]))
            if y < WEEKLY_STATUS:
                code = "ina" if d.startswith("I") else "act"
                last[x["gsis_id"]] = max(last.get(x["gsis_id"], (0, "")), (w, st))
            elif st in MOVED:
                continue
            elif st == "RES":
                if d == "R62":
                    opted.add(x["gsis_id"])
                code = RES.get(d, "ir" if y < 2020 and not d else "res")
            elif st == "ACT" and d.startswith("I"):
                code = "ina"
            else:
                code = STATUS.get(st, "")
                if st == "RSR":
                    rsr.add((x["gsis_id"], w))
            v = (TEAM.get(x["team"], x["team"]), code, x.get("full_name") or "", x.get("position") or "", str(x.get("sleeper_id") or "").split(".")[0])
            k = (x["gsis_id"], w)
            if k not in best or rank.get(code, 2) < rank.get(best[k][1], 2):
                best[k] = v
    for g, w in rsr:                    # on a reserve or PUP list the last week he was listed before it: "Reserve list", which is true whether he was coming back or moved to the COVID list
        was = max(((x, best[(h, x)][1]) for h, x in best if h == g and x < w and (h, x) not in rsr), default=(0, ""))[1]
        if best[(g, w)][1] == "cov" and was in ("ir", "res", "pup", "nfi"):
            best[(g, w)] = (best[(g, w)][0], "res", *best[(g, w)][2:])
    for k, v in best.items():           # the 2020 opt-outs read "not with the team" until the file gave them a code of their own in Week 8
        if k[0] in opted and v[1] == "away":
            best[k] = (v[0], "opt", *v[2:])
    return best, {g: s for g, (_, s) in last.items()}


def read_injuries(path):
    """{(gsis id, week): (injury, status)} from the game-status part of the report; a man listed only in practice isn't there."""
    out = {}
    if not path:
        return out
    with open(path, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            if x.get("game_type") != "REG" or not x.get("gsis_id"):
                continue
            b, s = body(x.get("report_primary_injury"), x.get("report_secondary_injury")), (x.get("report_status") or "").strip()
            if b or s in ("Out", "Doubtful", "Questionable"):
                out[(x["gsis_id"], int(float(x["week"])))] = (b, s if s in ("Out", "Doubtful", "Questionable", "Probable") else "")
    return out


def read_sched(path, y):
    """{(team, week)} with a regular-season game on the schedule; a game that was called off isn't on it (Buffalo and Cincinnati, Week 17 of 2022)."""
    with open(path, encoding="utf-8", newline="") as f:
        return {(TEAM.get(x[t], x[t]), int(x["week"])) for x in csv.DictReader(f) if x["game_type"] == "REG" and int(x["season"]) == y for t in ("home_team", "away_team")}


def pfr_ids(raw):
    """the snap counts' player id (Pro Football Reference) -> gsis id, from nflverse's players.csv, as build_stats.py does it"""
    with open(os.path.join(raw, "players.csv"), encoding="utf-8", newline="") as f:
        ids = {}
        for x in csv.DictReader(f):
            if x.get("pfr_id") and x.get("gsis_id"):
                ids.setdefault(x["pfr_id"], x["gsis_id"])
        return ids


def read_snaps(snap, stats, ids):
    """{(gsis id, week): (team, share of the offense's snaps, he has something in the box score)} for every man with an offensive snap, and the team-weeks counted"""
    did, out, teams = set(), {}, set()
    with open(stats, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            if x["season_type"] == "REG" and any(float(x.get(c) or 0) for c in BOX):
                did.add((x["player_id"], int(float(x["week"]))))
    with open(snap, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            if x["game_type"] != "REG":
                continue
            tm, w, g = TEAM.get(x["team"], x["team"]), int(float(x["week"])), ids.get(x["pfr_player_id"])
            teams.add((tm, w))
            if g and float(x["offense_snaps"] or 0) > 0:
                out[(g, w)] = (tm, max(1, round(100 * float(x["offense_pct"] or 0))), (g, w) in did)
    return out, teams


def build(F, rost, ended, inj, in_file, sched, played=None, counted=()):
    """F = the season's data/stats file; the runs of weeks each man has no stat line in. played, counted: read_snaps"""
    y, W, iw, it = F["season"], F["weeks"], F["cols"].index("w"), F["cols"].index("tm")
    played = played or {}
    dc = F["def"]["cols"]
    games = {(r[dc.index("tm")], r[dc.index("w")]) for r in F["def"]["rows"]}   # team-weeks with a game
    line = defaultdict(dict)                                                    # gsis id -> {week: team} he has a stat line in
    for g, pl in F["players"].items():
        for r in pl["rows"]:
            line[g][r[iw]] = r[it]
            games.add((r[it], r[iw]))
    # a team's first week off is its bye; a second one is a game never played (Buffalo and Cincinnati, Week 17 of 2022)
    # ("late" = on the schedule, but its stats aren't in: a Wednesday run can go ahead without a game)
    idle = {t: [w for w in range(1, W + 1) if (t, w) not in games and (t, w) not in sched] for t in {t for t, _ in games}}
    covered = {w for (_, w) in rost}
    men = set(F["players"]) | {g for (g, _), v in rost.items() if v[3] in POS}
    out = {}
    for g in men:
        wk, seen = {}, {}                              # week -> [team, code, injury, status, report week]; week -> team known
        for w in range(1, W + 1):
            if w in line[g]:
                seen[w] = line[g][w]
            elif (g, w) in played:
                seen[w] = played[(g, w)][0]
            elif (g, w) in rost and rost[(g, w)][1] != "none":
                seen[w] = rost[(g, w)][0]
        if not seen:
            continue
        carry = None                                   # the injury he went out with, while the same absence lasts
        for w in range(1, W + 1):
            if w in line[g]:
                carry = None
                continue
            if (g, w) in played:                       # on the field, whatever the roster file calls him
                tm, pct, box = played[(g, w)]
                wk[w], carry = [tm, "pk" if box else "np", pct], None
                continue
            before = next((seen[v] for v in range(w - 1, 0, -1) if v in seen), "")
            after = next((seen[v] for v in range(w + 1, W + 1) if v in seen), "")
            r = rost.get((g, w))
            if r and r[1] != "none":
                tm, code = r[0], r[1]
            elif w not in covered:                     # the roster file isn't out for this week yet
                tm, code = before or after, ""
            elif y < WEEKLY_STATUS:
                gone = not after and ended.get(g) == "RES"
                tm, code = (before, "res") if gone else (before if before == after else "", "off")
            else:
                tm, code = ("", "none") if r else (before if before == after else "", "off")   # cut: no team, so no opponent and no bye, even between two stints with one
            # his team's week off: the roster files leave those out, so a man listed the week before or after has it too
            off = [t for t in ([tm] if tm else [seen.get(w - 1), seen.get(w + 1)]) if t and (t, w) not in games]
            if off:
                wk[w] = [off[0], "late" if (off[0], w) in sched else "bye" if w == next(iter(idle.get(off[0], ())), w) else "nog"]
                continue
            b, s = inj.get((g, w), ("", ""))
            if code == "act":
                code = ("out" if s == "Out" else "" if (tm, w) not in counted else "dnp" if WEEKLY_STATUS <= y < GAME_DAY else "ns")
            elif code == "ina" and s == "Out":
                code = "out"
            if code in ("none", "off", "ps", "sus", "away", "ex", "opt"):
                b, s, carry = "", "", None
            at = w if b else None
            if b:
                carry = (b, w)
            elif code in ("ir", "res", "pup") and carry:
                b, at = carry
                s = ""
            elif code not in ("ir", "res", "pup"):
                carry = None
            wk[w] = [tm, code, b, s, at if b and at != w else ""]
        if not wk or (not line[g] and not (LISTED & {v[1] for v in wk.values()})):
            continue
        runs = []
        for w in sorted(wk):
            v = wk[w]
            while v and v[-1] == "":
                v = v[:-1]
            if runs and runs[-1][1] == w - 1 and runs[-1][2:] == v:
                runs[-1][1] = w
            else:
                runs.append([w, w, *v])
        o = {"r": runs}
        if not line[g]:
            v = next(rost[(g, w)] for w in range(1, W + 1) if (g, w) in rost)
            o.update({"n": v[2], "pos": v[3], "s": v[4] or in_file.get(g, "")})
        out[g] = o
    return out


def check(y, new, old, F):
    if len(new) < FEWEST and F["final"]:
        return f"only {len(new)} players"
    if old and old.get("weeks", 0) <= F["weeks"] and len(new) < (1 - MAX_DROP) * len(old["p"]):
        return f"{len(new)} players, the old file has {len(old['p'])}"
    bad = [g for g, o in new.items() if g in F["players"] and {w for r in o["r"] for w in range(r[0], r[1] + 1)} & {r[F["cols"].index("w")] for r in F["players"][g]["rows"]}]
    return f"{len(bad)} players missed a week they have a stat line in" if bad else ""


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    raw, stats = a[0], a[1]
    out = os.path.join(stats, "missed")
    os.makedirs(raw, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    idx = json.load(open(os.path.join(stats, "index.json"), encoding="utf-8"))
    cur = idx["current"]
    pick = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--seasons=")), None)
    have = [s["season"] for s in idx["seasons"] if s["season"] >= FIRST and s["weeks"] > 0]
    todo = [int(x) for x in pick.split(",")] if pick else [y for y in have if "--rebuild" in sys.argv or y == cur or not os.path.exists(os.path.join(out, f"{y}.json"))]
    failed = []
    if not get("https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv", os.path.join(raw, "games.csv")):
        print("::error::Missed games: no schedule, nothing built")
        sys.exit(1)
    for y in sorted(todo):
        F = json.load(open(os.path.join(stats, f"{y}.json"), encoding="utf-8"))
        rp, ip = os.path.join(raw, f"roster_weekly_{y}.csv"), os.path.join(raw, f"injuries_{y}.csv")
        # no roster file, or no injury report from 2009 on: the old file stays (without the report every "Out" would turn into "Inactive")
        if not get(f"{REL}/weekly_rosters/roster_weekly_{y}.csv", rp) or (y >= FIRST_INJ and not get(f"{REL}/injuries/injuries_{y}.csv", ip)):
            failed.append(y)
            continue
        # the same for the snap counts: without them a man who played would read as one who didn't
        cp, wp = os.path.join(raw, f"snap_counts_{y}.csv"), os.path.join(raw, f"stats_player_week_{y}.csv")
        if y >= FIRST_SNAP and not (get(f"{REL}/snap_counts/snap_counts_{y}.csv", cp) and get(f"{REL}/stats_player/stats_player_week_{y}.csv", wp) and get(f"{REL}/players/players.csv", os.path.join(raw, "players.csv"))):
            failed.append(y)
            continue
        rost, ended = read_rosters(rp, y)
        played, counted = read_snaps(cp, wp, pfr_ids(raw)) if y >= FIRST_SNAP else ({}, ())
        new = build(F, rost, ended, read_injuries(ip if y >= FIRST_INJ else None), {g: p.get("sl") or "" for g, p in F["players"].items()}, read_sched(os.path.join(raw, "games.csv"), y), played, counted)
        path = os.path.join(out, f"{y}.json")
        old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
        why = check(y, new, old, F)
        if why:
            print(f"::error::data/stats/missed/{y}.json not written: {why}")
            failed.append(y)
            continue
        d = {"season": y, "weeks": F["weeks"], "built": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "p": {g: new[g] for g in sorted(new)}}
        if old and {**old, "built": ""} == {**d, "built": ""}:
            print(f"{y}: no change")
            continue
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        n = Counter(r[3] if len(r) > 3 else "" for o in new.values() for r in o["r"] for _ in range(r[0], r[1] + 1))
        print(f"{y}: {len(new)} players ({sum('n' in o for o in new.values())} with no stat line), Weeks 1-{F['weeks']}, "
              f"{os.path.getsize(path) // 1000} KB; player-weeks by reason: {dict(n.most_common())}")
    if failed:
        print(f"::error::Missed games: not built for {', '.join(map(str, failed))}; the old files were kept")
        sys.exit(1)


if __name__ == "__main__":
    main()
