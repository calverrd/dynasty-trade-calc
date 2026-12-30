#!/usr/bin/env python3
"""How far ahead does The Odds API list NFL games? One-off check, run by hand (.github/workflows/odds-check.yml).

Question: would early betting lines (1-3 weeks ahead) be there to improve Schedule Edge, now and in past seasons?
Uses the free plan: 2 credits for today's odds (spreads + totals, US books) and 1 per past date (events only).
Prints counts only, never a line or a price: this repo is public and their terms don't allow passing the data on.
Writes nothing in the repo. Key: the ODDS_API_KEY secret.
Weeks run Tuesday to Monday; week 0 is the one we're in.
"""
import json, os, statistics, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://api.the-odds-api.com/v4"; SPORT = "americanfootball_nfl"
# a Tuesday in early-to-mid October of each season with odds history (it starts June 2020)
PAST = ["2020-10-13", "2021-10-12", "2022-10-11", "2023-10-10", "2024-10-08", "2025-10-14"]


def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))


def week_start(now):
    """The Tuesday 08:00 UTC at or before now (after Monday night's game is over)."""
    d = (now - timedelta(hours=8)); d = d - timedelta(days=(d.weekday() - 1) % 7)
    return d.replace(hour=8, minute=0, second=0, microsecond=0)


def weeks_ahead(events, now):
    """{weeks ahead: [events]} for games that haven't kicked off."""
    s, out = week_start(now), {}
    for e in events:
        t = ts(e["commence_time"])
        if t > now: out.setdefault((t - s).days // 7, []).append(e)
    return out


def books_with_both(e):
    """Books with a spread and a total for this game."""
    n = 0
    for b in e.get("bookmakers") or []:
        have = {m["key"] for m in b.get("markets") or [] if any(o.get("point") is not None for o in m.get("outcomes") or [])}
        n += {"spreads", "totals"} <= have
    return n


def call(path, **q):
    """(json, credits left, error). The address holds the key, so it is never printed."""
    q["apiKey"] = os.environ["ODDS_API_KEY"].strip()
    try:
        with urllib.request.urlopen(f"{BASE}{path}?{urllib.parse.urlencode(q)}", timeout=30) as r:
            return json.load(r), r.headers.get("x-requests-remaining"), None
    except urllib.error.HTTPError as e:
        try: code = json.load(e).get("error_code", "")
        except Exception: code = ""   # noqa: BLE001
        return None, None, f"HTTP {e.code} {code}".strip()
    except Exception as e:   # noqa: BLE001
        return None, None, type(e).__name__


def report(call=call, now=None):
    now = now or datetime.now(timezone.utc); L = ["## Today's odds, by weeks ahead (spreads and totals, US books)", ""]
    ev, left, err = call(f"/sports/{SPORT}/odds", regions="us", markets="spreads,totals")
    if err: return L + [f"**Failed: {err}.** Check the ODDS_API_KEY secret (401 = wrong key or out of credits)."], False
    by = weeks_ahead(ev, now); L += ["| Weeks ahead | Games listed | With a spread and total | Books per game (median) |", "|---|---|---|---|"]
    for w in sorted(by):
        n = [books_with_both(e) for e in by[w]]; L.append(f"| {w} | {len(n)} | {sum(x > 0 for x in n)} | {statistics.median(n):g} |")
    if not by: L.append("| none | 0 | 0 | 0 |")
    L += ["", "## Past seasons: games listed on one October Tuesday, by weeks ahead", "",
          "A listed game doesn't prove a line was up: the free plan shows games, not odds, for past dates.", "",
          "| Date | This week | 1 ahead | 2 ahead | 3 ahead | 4+ ahead |", "|---|---|---|---|---|---|"]
    for d in PAST:
        at = f"{d}T16:00:00Z"; r, lf, err = call(f"/historical/sports/{SPORT}/events", date=at); left = lf or left
        if err: L.append(f"| {d} | {err} | | | | |"); continue
        b = weeks_ahead(r.get("data") or [], ts(at)); c = [len(b.get(i, [])) for i in range(4)] + [sum(len(v) for k, v in b.items() if k > 3)]
        L.append(f"| {d} | " + " | ".join(map(str, c)) + " |")
    return L + ["", f"Credits left this month: {left}"], True


if __name__ == "__main__":
    if not os.environ.get("ODDS_API_KEY", "").strip():
        sys.exit("::error::No ODDS_API_KEY secret yet: repo Settings > Secrets and variables > Actions > New repository secret")
    lines, good = report(); text = "\n".join(lines); print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(text + "\n")
    sys.exit(0 if good else 1)
