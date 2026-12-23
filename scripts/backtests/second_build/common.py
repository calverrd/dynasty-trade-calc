"""Shared by the second build of the weekly and trade numbers (PLAN.md). Written from METHODS.md, NUMBERS.md and the words on the pages; nothing here or beside it imports the site's code.
Folders, by environment variable: SB_RAW = nflverse and Sleeper downloads (fetch.sh, fetch_sleeper.py); SB_PRIV = what the real page printed and the Sleeper answers it was given (league data: never committed);
SB_SITE = the repo, read for its data files only (proj.json, lines.json, ktc.json, data/fc ...)."""
import csv, collections, gzip, json, math, os, statistics as st, sys, unicodedata
from decimal import Decimal, ROUND_HALF_UP
import numpy as np

RAW = os.environ.get("SB_RAW", os.path.expanduser("~/sb_raw")); PRIV = os.environ.get("SB_PRIV", os.path.expanduser("~/sb_priv"))
SITE = os.environ.get("SB_SITE", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
NOW, WEEK = 2026, 16                                        # the season going on and the week the page projects
MODERN = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "RAM": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA", "WSH": "WAS", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}
tm = lambda t: MODERN.get(t, t)
num = lambda v: float(v) if v not in ("", "NA", None, "NaN") else 0.0
OUTS = {"Out", "Doubtful", "IR", "PUP", "Sus"}      # Sleeper statuses that zero a projection: the page's own words (Out / Doubtful / IR / Suspended / PUP). "NA" is not among them


def fix(x, d=1):
    """x as the page prints it: JavaScript's toFixed (exact binary value, ties away from 0)"""
    q = Decimal(10) ** -d; v = Decimal(float(x)).quantize(q, ROUND_HALF_UP); return float(v) + 0.0


def rows(name):
    with open(os.path.join(RAW, name), newline="", encoding="utf-8") as h: yield from csv.DictReader(h)


def site(path):
    with open(os.path.join(SITE, path), encoding="utf-8") as h: return json.load(h)


def priv(path):
    with open(os.path.join(PRIV, path), encoding="utf-8") as h: return json.load(h)


def sleeper(kind, y, w):
    with gzip.open(os.path.join(RAW, "sleeper", f"{kind}_{y}_{w:02d}.json.gz")) as h: return json.load(h)


def page_feed():
    """this week's projection feed, the very answer the page was given when its numbers were read"""
    with open(os.path.join(PRIV, "snap", "index.json")) as h: ix = json.load(h)
    for u, f in ix.items():
        if f"/projections/nfl/{NOW}/{WEEK}" in u:
            with open(os.path.join(PRIV, "snap", f), encoding="utf-8") as h: return json.load(h)
    raise SystemExit("no projection feed in the page's snapshot")


def page_sleeper(part):
    """every Sleeper answer the page was given whose address contains `part`: {address: json}"""
    with open(os.path.join(PRIV, "snap", "index.json")) as h: ix = json.load(h)
    o = {}
    for u, f in ix.items():
        if part in u:
            with open(os.path.join(PRIV, "snap", f), encoding="utf-8") as h: o[u] = json.load(h)
    return o


def score(line, rules):
    """a Sleeper stat line in a league's own scoring: every stat both sides name"""
    return sum(v * rules[k] for k, v in line.items() if k in rules and isinstance(v, (int, float)))


phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2)))
plain = lambda s: "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def games():
    """regular season games: {(season, week, team): dict(opp, home, imp, oimp, fav, total, dome, fixed, done, day)}; imp / oimp = implied totals from the closing or posted line, fav = points favored by"""
    G = {}
    for r in rows("games.csv"):
        if r["game_type"] != "REG": continue
        s, w, h, a = int(r["season"]), int(r["week"]), tm(r["home_team"]), tm(r["away_team"])
        sp = num(r["spread_line"]) if r["spread_line"] not in ("", "NA") else None; tot = num(r["total_line"]) if r["total_line"] not in ("", "NA") else None
        done = r["home_score"] not in ("", "NA"); hs, as_ = (num(r["home_score"]), num(r["away_score"])) if done else (None, None)
        for t, o, home in ((h, a, 1), (a, h, 0)):
            f = None if sp is None else (sp if home else -sp)
            G[(s, w, t)] = dict(opp=o, home=home, fav=f, total=tot, imp=None if f is None or tot is None else tot / 2 + f / 2, oimp=None if f is None or tot is None else tot / 2 - f / 2,
                                roof=r["roof"], done=done, day=r["gameday"], pf=hs if home else as_, pa=as_ if home else hs, host=h)
    # a retractable roof is blank until the game is over: count it closed at a team whose home games of this season and the last two were posted open or closed more than half the time (NUMBERS N180)
    seen = collections.defaultdict(list)
    for (s, w, t), g in G.items():
        if g["home"] and g["done"]: seen[(t, s)].append(g["roof"] in ("open", "closed"))
    for (s, w, t), g in G.items():
        rf = g["roof"]
        if rf in ("", "NA") and not g["done"]:
            v = [x for k in range(3) for x in seen.get((g["host"], s - k), [])]; rf = "closed" if v and sum(v) / len(v) > .5 else "outdoors"
        g["dome"] = 1.0 if rf in ("dome", "closed") else 0.0; g["fixed"] = 1.0 if rf == "dome" else 0.0; g["outdoor"] = 1.0 if rf == "outdoors" else 0.0
    return G


def ids():
    """(gsis -> sleeper, gsis -> pfr, gsis -> name)"""
    g2s, g2p, nm = {}, {}, {}
    for r in rows("db_playerids.csv"):
        if r["gsis_id"] not in ("", "NA"):
            if r["sleeper_id"] not in ("", "NA"): g2s[r["gsis_id"]] = r["sleeper_id"]
            if r["pfr_id"] not in ("", "NA"): g2p[r["gsis_id"]] = r["pfr_id"]
    for r in rows("players.csv"):
        if r["gsis_id"]:
            nm[r["gsis_id"]] = r["display_name"]
            if r["pfr_id"] not in ("", "NA"): g2p.setdefault(r["gsis_id"], r["pfr_id"])
    return g2s, g2p, nm


results = []


def compare(item, what, pairs, tol, big=None, unit="", exact=False, show=4, pct=False, dec=1):
    """pairs: [(label, mine, the page's)], mine not rounded. exact: rounded as the page rounds, both sides printed alike or not (a number that lands exactly on a rounding edge, x.x5, can go either way in floating point: counted as the same and reported apart).
    tol: the plan's line for the typical (mean absolute) gap; big: the size above which each one is named and has to be explained."""
    P = [(l, float(a), float(b)) for l, a, b in pairs if a is not None and b is not None]; n = len(P); half = .5 * 10 ** -dec; edge = 0
    if not n: print(f"  {what}: nothing to compare"); results.append(dict(item=item, what=what, n=0, ok=False)); return
    if exact:
        Q = []
        for l, a, b in P:
            r = fix(a, dec)
            if abs(r - b) > 1e-9 and abs(abs(a - b) - half) < 1e-7: edge += 1; r = b
            Q.append((l, r, b))
        P = Q
    gap = sorted(((abs(a - b), l, a, b) for l, a, b in P), key=lambda g: (-g[0], g[1])); mean = sum(g[0] for g in gap) / n; med = st.median(g[0] for g in gap); same = sum(g[0] < 1e-9 for g in gap)
    over = [g for g in gap if big is not None and g[0] > big]
    ok = same == n if exact else mean <= tol
    d = 1 if pct else 3
    print(f"  {'PASS' if ok else 'MISS'} {what}: {n} compared, {same} the same as printed{f' ({edge} on a rounding edge)' if edge else ''}, typical gap {mean:.{d}f}{unit} (median {med:.{d}f}), biggest {gap[0][0]:.2f}{unit}" + (f" {gap[0][1]} (mine {gap[0][2]:.2f}, page {gap[0][3]:.2f})" if gap[0][0] > 1e-9 else "") + (f"; {len(over)} over {big}{unit}" if big is not None else ""))
    for g in gap[:show]:
        if g[0] > 1e-9: print(f"        {g[1]}: mine {g[2]:.3f}, page {g[3]:.3f}, gap {g[2] - g[3]:+.3f}")
    results.append(dict(item=item, what=what, n=n, same=same, edge=edge, mean=mean, median=med, biggest=gap[0][0], whose=gap[0][1], mine=gap[0][2], page=gap[0][3], over=len(over), big=big, tol=None if exact else tol, exact=exact, ok=bool(ok), unit=unit))
    return gap


def save(name):
    with open(os.path.join(OUT, name + ".json"), "w") as h: json.dump(results, h, indent=1)
