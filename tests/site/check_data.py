"""Data checks for the automated site checks (.github/workflows/site-checks.yml).
FAIL: a JSON file in data/ (or ktc.json) that doesn't parse; pick-odds rows that don't add to 100 or have the hit share
above starter-or-better; Year 2-3 odds outside 0-100 or a hit odds above the starter odds; the current season's stats
file missing. NOTE: Sleeper's "Player Invalid" placeholder still in the trade-log names (the crawler rewrites it).
Patch 119 adds:
  Freshness (a stalled updater turns the daily run red). Each file's own timestamp or date key, never file times (a
  checkout stamps every file "now"). Year round: ktc.json, ktc-history.json, fc-history.json, data/fc/manifest.json
  (and no format marked stale or failed) and data/depth-chart.json within 48 hours; data/trades/index.json within 72;
  data/board-consensus.json within 10 days. In season only (Sep-Jan and the current stats file not final, so it goes
  quiet after Week 18 by itself): data/proj.json and data/streamers.json within 8 days; the latest Weekly Report
  edition, ppg.json, the current stats file and the newest data/pred-log file within 10; data/rookie-y2.json no more
  than one week behind the stats file. SKIP_FRESH=1 skips freshness (local runs on old copies).
  Integrity: prospect model files (rows, the current class, tier names, odds 0-100 and in order, settled rows' six
  season counts); best-two-seasons models (all four positions, matching lengths, sd above 0, values 0-35); Year 2-3
  (four positions, tiers, projected best 0-40); weekly projections and streamers (counts, ranges, kickoff times in
  season); the age table, the WR next-year formula and ppg.json's last-season PPG.
Patch 121 adds the college matching checks (build.py's transfer and alias rules on made-up rows; the eleven fixed
  breakout ages in data/predraft_dataset.csv) and a NOTE when data/predraft-wr.json hasn't been refit to the dataset.
Patch 122 adds: predraft-wr.json's two season counts agree (both count a season exactly on the mark).
Patch 124 adds: the site's words for how numbers were checked (no old over-claims; untested notes in place).
Dec 13 (Gemini's Value chart audit) adds: the repo-root JSON the pages read parses (ktc.json had been the only one);
  depth.json, data/sleeper-names.json (48 hours) and data/trades/counts.json (72) with their shapes; in season,
  signals.json and bf.json for the stats file's season (from Week 2).
Dec 14 (Gemini's Prospects review) adds: once the draft file is for the Prospects page's class, a pick that matches no
  listed prospect while one at his position shares his last name fails (a name form or nickname to add to ALIAS).
Dec 14 (QBs on TE's four tiers) adds: tiers vs odds. The QB and TE files' tiers are 50 / 25 / 10; every prospect row's
  tier is the one its odds fall in; data/rookie-y2.json's pd / ptier equal the pre-draft files' (planted errors caught).
Dec 23 (the Weather tab) adds: data/venues.json and data/weather-effect.json. The season's games are lines.json's, the current
  week's kickoffs are streamers.json's (all written by the same runs), every team plays once a week, and each stadium has a
  place to ask the forecast for (a NOTE when one hasn't: add it to scripts/proj/stadiums.json). And the weather in data/proj.json
  ("wx"): games of the file's week inside 36 hours, the kinds the effect file has, both teams of a game alike.
Dec 24: always the site's real files, never the saved prices the page checks use on a push (prices.mjs). It stops if it's given a folder with those.
Usage: python3 tests/site/check_data.py [repo root]"""
import csv, json, math, os, re, sys
from datetime import datetime, timezone

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
if os.path.exists(os.path.join(ROOT, ".saved-prices")):   # (Dec 24) a copy made by prices.mjs: its price files are a saved day's, not the site's
    sys.exit("check_data.py checks the site's real files, and this folder has the saved prices in their place: run it on the repo")
fails, notes, passes = [], [], []


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


# 1. every JSON file parses
bad = []; n = 0
for base in ("data",):
    for dp, _, fs in os.walk(os.path.join(ROOT, base)):
        for fn in fs:
            if fn.endswith(".json"):
                n += 1
                try:
                    load(os.path.relpath(os.path.join(dp, fn), ROOT))
                except Exception as e:  # noqa: BLE001
                    bad.append(f"{os.path.relpath(os.path.join(dp, fn), ROOT)}: {str(e)[:120]}")
# the repo-root files the pages read (Dec 13, Gemini chart audit: depth.json, bf.json, signals.json and the rest were
# never parse-checked; only ktc.json was)
for fn in ("ktc.json", "ktc-history.json", "fc-history.json", "depth.json", "bf.json", "signals.json", "ppg.json"):
    try:
        load(fn); n += 1
    except Exception as e:  # noqa: BLE001
        bad.append(f"{fn}: {str(e)[:120]}")
(fails.append(("JSON files", "; ".join(bad[:5]))) if bad else passes.append(f"all {n} JSON files parse"))

# 2. pick odds: [lo, hi, hit, starter only, bust] rows add to 100
try:
    po = load("data/pick-odds.json"); badr = []
    for k in ("sf", "oneQb"):
        if not po.get(k):
            badr.append(f"{k} table missing or empty")   # (Gemini) an empty table can't pass silently
        for r in po.get(k) or []:
            lo, hi, h, s, b = r[:5]
            if abs(h + s + b - 100) > 1 or lo > hi or min(h, s, b) < 0:
                badr.append(f"{k} {r}")
    (fails.append(("pick odds rows", "; ".join(badr[:4]))) if badr else passes.append("pick-odds rows add to 100"))
except Exception as e:  # noqa: BLE001
    fails.append(("pick odds", str(e)[:160]))

# 3. Year 2-3 odds: 0-100, hit odds not above starter odds
try:
    y2 = load("data/rookie-y2.json"); badr = []; cnt = 0
    for pos, d in (y2.get("pos") or {}).items():
        for r in d.get("players") or []:
            a, b = r.get("now"), r.get("now12")
            if a is None:
                continue
            cnt += 1
            if not 0 <= a <= 100 or (b is not None and (not 0 <= b <= 100 or a > b + 0.05)):
                badr.append(f"{pos} {r.get('n')} {a} / {b}")
    (fails.append(("Year 2-3 odds", "; ".join(badr[:4]))) if badr else passes.append(f"Year 2-3 odds in range, hit at or under starter ({cnt} players)"))
except Exception as e:  # noqa: BLE001
    fails.append(("Year 2-3 odds", str(e)[:160]))

# 4. the current season's stats file exists
try:
    cur = load("data/stats/index.json").get("current")
    (passes.append(f"stats file for {cur} present") if os.path.exists(os.path.join(ROOT, f"data/stats/{cur}.json")) else fails.append(("stats", f"data/stats/{cur}.json missing")))
except Exception as e:  # noqa: BLE001
    fails.append(("stats index", str(e)[:160]))

# 5. note: Sleeper's placeholder name
try:
    nm = load("data/trades/names.json")
    inv = [k for k, v in nm.items() if v and str(v[0]).strip().lower() == "player invalid"]
    if inv:
        notes.append(("trade-log names", f"{len(inv)} 'Player Invalid' entries (the page shows them as Unknown player; the crawler rewrites them on its next run)"))
except Exception:  # noqa: BLE001
    pass

# ---------------------------------------------------------------- patch 119: freshness
NOW = datetime.now(timezone.utc)
fin = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def ts(v):
    """a file's own time: ISO with or without seconds / a trailing Z, or a bare date (read as midnight UTC)"""
    v = str(v).strip().replace("Z", "+00:00")
    d = datetime.fromisoformat(v) if "T" in v else datetime.fromisoformat(v + "T00:00:00+00:00")
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def hours(v):
    return (NOW - ts(v)).total_seconds() / 3600


def date_age(v):
    """whole days since a date key (today = 0), for files keyed by day"""
    return (NOW.date() - ts(v).date()).days


fresh_ok, fresh_bad = [], []


def fresh(name, when, limit_h, kind="hours"):
    try:
        if when is None:
            fresh_bad.append((name, "no timestamp in the file"))
            return
        age = hours(when) if kind == "hours" else date_age(when)
        lim = limit_h if kind == "hours" else limit_h / 24
        if age > lim:
            fresh_bad.append((name, f"last updated {when} ({age:.0f} {'hours' if kind == 'hours' else 'days'} ago; limit {lim:.0f})"))
        else:
            fresh_ok.append(f"{name} {age:.0f}{'h' if kind == 'hours' else 'd'}")
    except Exception as e:  # noqa: BLE001
        fresh_bad.append((name, f"unreadable time {when!r}: {str(e)[:80]}"))


try:
    CUR = load("data/stats/index.json").get("current")
    STATS = load(f"data/stats/{CUR}.json")
except Exception:  # noqa: BLE001
    CUR, STATS = None, {}
IN_SEASON = NOW.month in (9, 10, 11, 12, 1) and bool(STATS) and not STATS.get("final")

if os.environ.get("SKIP_FRESH") == "1":
    notes.append(("freshness", "skipped (SKIP_FRESH=1)"))
else:
    try:
        k = load("ktc.json")
        fresh("ktc.json", k.get("updatedAt"), 48)
        if len(k.get("players") or []) < 300:
            fails.append(("ktc.json", f"only {len(k.get('players') or [])} players (expected 300+)"))
        kh = load("ktc-history.json")
        fresh("ktc-history.json", kh.get("updatedAt"), 48)
        fresh("ktc-history.json newest day", max(kh.get("days") or {"1970-01-01": 0}), 48, "days")
        fh = load("fc-history.json")
        fresh("fc-history.json", fh.get("updatedAt"), 48)
        fresh("fc-history.json newest day", max(fh.get("days") or {"1970-01-01": 0}), 48, "days")
        mf = load("data/fc/manifest.json")
        fresh("FantasyCalc cache", mf.get("updated"), 48)
        st = sorted(n for n, v in (mf.get("files") or {}).items() if isinstance(v, dict) and v.get("stale"))
        if st or mf.get("failed"):
            fails.append(("FantasyCalc cache", f"formats kept from an earlier day (stale): {', '.join(st) or 'none'}; failed today: {', '.join(map(str, mf.get('failed') or [])) or 'none'}"))
        fresh("depth chart", load("data/depth-chart.json").get("updatedAt"), 48)
        fresh("trade log", load("data/trades/index.json").get("updated"), 72)
        fresh("rookie big board", load("data/board-consensus.json").get("fetched"), 240)
        # (Dec 13, Gemini chart audit) the files the Value chart, the calculator and the strategy tags read that nothing
        # checked: the page drops a depth.json more than 4 days old without saying so (injury chips, IR tags, long-term
        # outs); sleeper-names.json gives the tags' NFL experience; counts.json the player card's real-trade counts
        dj = load("depth.json")
        fresh("depth.json (injuries, IR / PUP / suspended)", dj.get("updatedAt"), 48)
        if not dj.get("teams") or not dj.get("out"):
            fails.append(("depth.json", f"{len(dj.get('teams') or {})} teams, {len(dj.get('out') or {})} long-term outs (both expected)"))
        sn = load("data/sleeper-names.json")
        fresh("Sleeper names", sn.get("updatedAt"), 48)
        if len(sn.get("p") or {}) < 1000:
            fails.append(("data/sleeper-names.json", f"only {len(sn.get('p') or {})} players (expected 1,000+)"))
        tc = load("data/trades/counts.json")
        fresh("trade counts", tc.get("built"), 72)
        if not tc.get("c"):
            fails.append(("data/trades/counts.json", "no player counts"))
    except Exception as e:  # noqa: BLE001
        fails.append(("freshness (daily files)", str(e)[:160]))
    if IN_SEASON:
        try:
            fresh("weekly projections", load("data/proj.json").get("built"), 8 * 24)
            fresh("streamers", load("data/streamers.json").get("built"), 8 * 24)
            # (patch 125, Fable R42-03) build_report.py writes no edition until 3 weeks are played, so in early September
            # the newest edition is last season's and a plain age rule went red on good data for about two weeks. Now:
            # an edition for THIS season is required from Week 4 (a week's grace after the first one is due).
            WKS = STATS.get("weeks") or 0
            eds = [e for e in (load("data/reports/index.json").get("editions") or []) if e.get("season") == CUR]
            if WKS < 4:
                notes.append(("Weekly Report", f"{CUR}: the first edition comes after Week 3 is played (Week {WKS} so far); not checked"))
            elif eds:
                last = max(eds, key=lambda e: e.get("week", 0))
                fresh(f"Weekly Report ({last.get('file')})", load(f"data/reports/{last['file']}").get("built"), 10 * 24)
            else:
                fresh_bad.append(("Weekly Report", f"no {CUR} edition after Week {WKS}"))
            fresh("ppg.json", load("ppg.json").get("built"), 10 * 24)
            fresh(f"stats {CUR}", STATS.get("built"), 10 * 24, "days")
            pl = sorted(f for f in os.listdir(os.path.join(ROOT, "data/pred-log")) if f[:4].isdigit() and f.endswith(".json"))
            fresh("prediction log", pl[-1][:10] if pl else None, 10 * 24, "days")
            y2 = load("data/rookie-y2.json")
            # (patch 125, Fable R42-03) every weekly file is for the stats file's season. A file left from last season
            # ("through" 18 against Week 1) used to pass the lag rule below. From Week 2 on (a week's grace while the
            # jobs roll over to the new season), a file for another season is stale.
            if WKS >= 2:
                # (Dec 13) signals.json and bf.json carry a season, not a time, so they're checked by season
                for nm, ss in (("ppg.json", load("ppg.json").get("season")), ("Year 2-3 odds", y2.get("season")),
                               ("signals.json", load("signals.json").get("season")), ("bf.json (backfield shares)", load("bf.json").get("season")),
                               ("weekly projections", load("data/proj.json").get("season")),
                               ("streamers", load("data/streamers.json").get("season"))):
                    if ss != CUR:
                        fresh_bad.append((nm, f"for season {ss}; the stats file is {CUR} (Week {WKS})"))
            lag = (STATS.get("weeks") or 0) - (y2.get("through") or 0)
            if y2.get("season") != CUR:
                pass   # reported just above (from Week 2), or still rolling over
            elif lag >= 2:
                fresh_bad.append(("Year 2-3 odds", f"through Week {y2.get('through')}, the stats file has {STATS.get('weeks')} weeks"))
            else:
                fresh_ok.append(f"Year 2-3 through Week {y2.get('through')} of {STATS.get('weeks')}")
        except Exception as e:  # noqa: BLE001
            fails.append(("freshness (weekly files)", str(e)[:160]))
    else:
        notes.append(("freshness", "weekly in-season files not checked (offseason, or the current stats file is final)"))
    fails.extend((f"stale: {a}", b) for a, b in fresh_bad)
    if fresh_ok:
        passes.append("fresh: " + ", ".join(fresh_ok))

# ---------------------------------------------------------------- patch 119: model and data integrity
# prospect models: rows, the current class, tier names, odds 0-100 and in order, settled rows' six season counts
try:
    badr, tot = [], 0
    ODDS = {"wr": ("p14", "p12"), "rb": ("ph", "p2"), "te": ("ph", "p2"), "qb": ("ph", "p2", "pe")}
    for pos, keys in ODDS.items():
        d = load(f"data/predraft-{pos}.json")
        F, rows = d.get("fields") or [], d.get("rows") or []
        if not rows:
            badr.append(f"{pos}: no rows"); continue
        R = [dict(zip(F, r)) for r in rows]; tot += len(R)
        names = {t.get("name") for t in d.get("tiers") or []}
        cs = (d.get("current") or {}).get("season")
        if not any(r.get("yr") == cs for r in R):
            badr.append(f"{pos}: no rows for the current class {cs}")
        for r in R:
            who = f"{pos} {r.get('n')} {r.get('yr')}"
            if r.get("tier") is not None and r["tier"] not in names:
                badr.append(f"{who}: tier {r['tier']!r} not in the file's tiers")
            for kk in keys:
                v = r.get(kk)
                if v is not None and not (fin(v) and 0 <= v <= 100):
                    badr.append(f"{who}: {kk} {v}")
            g = lambda kk: r.get(kk) if fin(r.get(kk)) else None
            if pos == "wr" and g("p14") is not None and g("p12") is not None and g("p14") > g("p12") + 0.1:
                badr.append(f"{who}: 14+ {g('p14')} above 12+ {g('p12')}")
            if pos == "rb" and g("ph") is not None and g("p2") is not None and g("ph") > g("p2") + 0.1:
                badr.append(f"{who}: 15+ {g('ph')} above 12+ {g('p2')}")
            if pos == "te" and g("ph") is not None and g("p2") is not None and g("p2") > g("ph") + 0.1:
                badr.append(f"{who}: 17+ {g('p2')} above 12+ {g('ph')}")
            if pos == "qb" and g("ph") is not None and ((g("p2") is not None and g("ph") > g("p2") + 0.1) or (g("pe") is not None and g("pe") > g("ph") + 0.1)):
                badr.append(f"{who}: 20+ {g('ph')} out of order with 16+ {g('p2')} / 24+ {g('pe')}")
            if r.get("oof") == 1:
                sc = r.get("sc6")
                if not (isinstance(sc, list) and len(sc) == 6 and all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in sc)):
                    badr.append(f"{who}: settled row's season counts {sc}")
    (fails.append(("prospect models", f"{len(badr)} problem(s): " + "; ".join(badr[:4]))) if badr else passes.append(f"prospect models: rows, current class, tiers, odds 0-100 and in order, season counts ({tot} rows)"))
except Exception as e:  # noqa: BLE001
    fails.append(("prospect models", str(e)[:160]))

# (Dec 14, QBs on TE's four tiers) tiers against odds, and the Year 2-3 file's copy of them. tier_seam() returns the
# problems: the QB file's tiers are TE's four (50 / 25 / 10, the owner's call; NUMBERS.md N53); every row's tier is the one
# its headline odds fall in (a stored odds exactly on a cut may sit one tier down: the builders cut on the unrounded odds,
# Jake Locker's 49.96 is stored 50.0); every rookie-y2.json player's pd / ptier equal his pre-draft row's odds / tier,
# joined as y2_model.py joins them (position, class, pick). The Year 2-3 file copies ptier when it's rebuilt, so a
# pre-draft change it missed (a failed rebuild step) shows here. Run on the real files, then on a copy with one planted
# wrong ptier and one planted wrong tier, which must both be caught.
QB4 = [{"name": "Blue Chip", "min": 50, "max": 100}, {"name": "Cornerstone", "min": 25, "max": 50}, {"name": "Upside", "min": 10, "max": 25},
       {"name": "Longshot", "min": 0, "max": 10}]
HEADK = {"wr": "p14", "rb": "ph", "te": "ph", "qb": "ph"}


def tier_seam(files, y2):
    out = []
    if files["qb"].get("tiers") != QB4:
        out.append(f"qb tiers {[(t.get('name'), t.get('min')) for t in files['qb'].get('tiers') or []]}, not TE's 50 / 25 / 10")
    if files["te"].get("tiers") != QB4:
        out.append("te tiers are not 50 / 25 / 10")
    pd_ = {}
    for pos, d in files.items():
        T = sorted(d.get("tiers") or [], key=lambda t: -t["min"])
        for r in d.get("rows") or []:
            o = dict(zip(d["fields"], r)); v = o.get(HEADK[pos])
            if o.get("pk"):
                pd_[(pos.upper(), o["yr"], o["pk"])] = (v, o.get("tier"))
            if v is None:
                if o.get("tier") is not None:
                    out.append(f"{pos} {o['n']} {o['yr']}: tier {o['tier']} with no odds")
                continue
            i = next((k for k, t in enumerate(T) if v >= t["min"]), None)
            okk = i is not None and (o.get("tier") == T[i]["name"] or (v == T[i]["min"] and i + 1 < len(T) and o.get("tier") == T[i + 1]["name"]))
            if not okk:
                out.append(f"{pos} {o['n']} {o['yr']}: odds {v} but tier {o.get('tier')}")
    for pos, d in (y2.get("pos") or {}).items():
        for x in d.get("players") or []:
            v, t = pd_.get((pos, x.get("yr"), x.get("pk")), (None, None))
            if x.get("ptier") != t or (x.get("pd") is None) != (v is None) or (v is not None and abs(x["pd"] - v) > 0.051):
                out.append(f"rookie-y2 {pos} {x.get('n')} {x.get('yr')}: pd {x.get('pd')} / {x.get('ptier')}, pre-draft file {v} / {t}")
    return out


try:
    import copy
    PF = {p: load(f"data/predraft-{p}.json") for p in ("wr", "rb", "te", "qb")}
    Y2 = load("data/rookie-y2.json")
    probs = tier_seam(PF, Y2)
    PF2, Y22 = copy.deepcopy(PF), copy.deepcopy(Y2)
    q = next(x for x in Y22["pos"]["QB"]["players"] if x.get("ptier") == "Cornerstone")
    q["ptier"] = "Contributor"   # planted: the old five-tier name
    F2 = PF2["wr"]["fields"]; w = next(r for r in PF2["wr"]["rows"] if r[F2.index("tier")] == "Longshot" and (r[F2.index("p14")] or 99) < 9)
    w[F2.index("tier")] = "Upside"   # planted: a tier its odds don't fall in
    planted = [s for s in tier_seam(PF2, Y22) if s not in probs]
    wn = f"wr {w[F2.index('n')]} {w[F2.index('yr')]}: odds"
    caught = [k for k, hit in (("ptier", any(s.startswith(f"rookie-y2 QB {q['n']} {q['yr']}:") for s in planted)), ("tier", any(s.startswith(wn) for s in planted))) if hit]
    nq = sum(1 for x in Y2["pos"]["QB"]["players"])
    if probs:
        fails.append(("tiers vs odds", f"{len(probs)} problem(s): " + "; ".join(probs[:4])))
    elif len(caught) != 2:
        fails.append(("tiers vs odds", f"self-test: {len(caught)} of 2 planted errors caught ({caught}; {planted[:3]})"))
    else:
        passes.append(f"tiers vs odds: QB and TE tiers 50 / 25 / 10, every row's tier from its odds, rookie-y2 pd / ptier = the pre-draft files "
                      f"({sum(len(d['rows']) for d in PF.values())} rows, {nq} Year 2-3 QBs); 2 planted errors caught")
except Exception as e:  # noqa: BLE001
    fails.append(("tiers vs odds", str(e)[:160]))

# best two seasons: four positions; coefficient lists the same length as cols; sd above 0; values 0-35
try:
    b2 = load("data/predraft-b2s.json"); badr = []; tot = 0
    for pos in ("WR", "RB", "TE", "QB"):
        v = (b2.get("pos") or {}).get(pos)
        if not v or not v.get("rows"):
            badr.append(f"{pos}: missing or no rows"); continue
        m = v.get("model") or {}
        ls = [len(v.get("cols") or [])] + [len(m.get(kk) or []) for kk in ("coef", "mu", "sd", "impute")]
        if len(set(ls)) != 1 or not ls[0]:
            badr.append(f"{pos}: cols / coef / mu / sd / impute lengths {ls}")
        if any(not (fin(x) and x > 0) for x in m.get("sd") or []):
            badr.append(f"{pos}: sd {m.get('sd')}")
        for kk in ("coef", "mu", "impute"):   # (Gemini) json.load accepts NaN
            if any(not fin(x) for x in m.get(kk) or []):
                badr.append(f"{pos}: {kk} {m.get(kk)}")
        if not fin(m.get("intercept")):
            badr.append(f"{pos}: intercept {m.get('intercept')}")
        for r in v["rows"]:
            tot += 1
            if r[-1] is not None and not (fin(r[-1]) and 0 <= r[-1] <= 35):
                badr.append(f"{pos} {r[0]} {r[1]}: {r[-1]}")
    (fails.append(("best two seasons", "; ".join(badr[:4]))) if badr else passes.append(f"best-two-seasons models: four positions, lengths match, sd above 0, values 0-35 ({tot} rows)"))
except Exception as e:  # noqa: BLE001
    fails.append(("best two seasons", str(e)[:160]))

# Year 2-3: four positions, tiers, projected best 0-40 (odds are section 3)
try:
    y2 = load("data/rookie-y2.json"); badr = []
    miss = [p for p in ("WR", "RB", "TE", "QB") if p not in (y2.get("pos") or {})]
    if miss:
        badr.append(f"positions missing: {', '.join(miss)}")
    if not y2.get("tiers"):
        badr.append("no tiers")
    for pos, d in (y2.get("pos") or {}).items():
        for r in d.get("players") or []:
            pj = r.get("proj")
            if pj is not None and not (fin(pj) and 0 <= pj <= 40):
                badr.append(f"{pos} {r.get('n')}: proj {pj}")
    (fails.append(("Year 2-3 file", "; ".join(badr[:4]))) if badr else passes.append("Year 2-3 file: four positions, tiers, projected best 0-40"))
except Exception as e:  # noqa: BLE001
    fails.append(("Year 2-3 file", str(e)[:160]))

# weekly projections and streamers. No "6-pt TD >= 4-pt TD" rule for QBs: the 6-pt format here also takes -4 an
# interception (against -2) and the two numbers are separate fits, so a QB can project lower at 6 points.
try:
    pj = load("data/proj.json"); badr = []
    P, T = pj.get("p") or {}, pj.get("teams") or []
    if T and len(P) < 9 * len(T):
        badr.append(f"{len(P)} players for {len(T)} teams (expected 9+ a team)")
    for sid, o in P.items():
        if not isinstance(o, list) or not o:
            badr.append(f"{sid}: {o}"); continue
        if o[0] is not None and not (fin(o[0]) and 0 <= o[0] <= 60):
            badr.append(f"{sid}: {o[0]}")
        if len(o) > 1 and o[1] is not None and not (fin(o[1]) and -10 <= o[1] <= 60):
            badr.append(f"{sid}: 6-pt {o[1]}")
    # (Dec 22) the learned mix: points to add to Sleeper's number (scripts/proj/mix.py; -6 to +10.5 on 28,131 past player-games)
    MX = pj.get("m") or {}
    for sid, v in MX.items():
        if not (fin(v) and abs(v) <= 15):
            badr.append(f"{sid}: mix {v}")
    if MX and T and len(MX) < 5 * len(T):
        badr.append(f"mix: {len(MX)} players for {len(T)} teams (expected 5+ a team)")
    # (Dec 24) his next game's number for the usage forecast (build_proj.py next_game; the page reads it only when its week follows the stats file's): made with proj.json, so the same season and week
    if os.path.exists(os.path.join(ROOT, "data/next-game.json")):
        ng = load("data/next-game.json"); np_, nt = ng.get("p") or {}, ng.get("teams") or []
        if (ng.get("season"), ng.get("week")) != (pj.get("season"), pj.get("week")):
            badr.append(f"next-game.json is for {ng.get('season')} week {ng.get('week')}, proj.json for {pj.get('season')} week {pj.get('week')}")
        if not 20 <= len(nt) <= 32 or len(np_) < 8 * len(nt) or not all(fin(v) and 0 < v <= 45 for v in np_.values()):
            badr.append(f"next-game.json: {len(np_)} players for {len(nt)} teams (expected 8+ a team, each over 0 and up to 45 points)")
    sm = load("data/streamers.json"); C = sm.get("cols") or []
    oi = C.index("odds") if "odds" in C else None
    for r in sm.get("rows") or []:
        if oi is not None and r[oi] is not None and not (fin(r[oi]) and 0 <= r[oi] <= 100):
            badr.append(f"streamer {r[1] if len(r) > 1 else r}: odds {r[oi]}")
    if IN_SEASON and not sm.get("ko"):
        badr.append("streamers: no kickoff times in season")
    (fails.append(("projections / streamers", "; ".join(badr[:4]))) if badr else passes.append(f"projections and streamers in range ({len(P)} projections, {len(sm.get('rows') or [])} streamers)"))
except Exception as e:  # noqa: BLE001
    fails.append(("projections / streamers", str(e)[:160]))

# (Dec 23) the Weather tab's two files: when and where each game is (scripts/proj/build_venues.py), and each kind of weather's change in points (scripts/backtests/weather_report)
try:
    vn = load("data/venues.json"); G = vn.get("g") or []; ST = vn.get("st") or {}; badr = []; seen = [(r[0], t) for r in G for t in r[1:3]]; key = lambda L: {tuple(r[:3]) for r in L}
    if not 240 <= len(G) <= 300 or len(seen) != len(set(seen)):
        badr.append(f"{len(G)} games (expected 272), a team twice in a week: {sorted({x for x in seen if seen.count(x) > 1})[:3]}")
    if IN_SEASON and (STATS.get("weeks") or 0) >= 2 and vn.get("season") != CUR:
        badr.append(f"for season {vn.get('season')}; the stats file is {CUR}")
    ln = load("data/lines.json"); sm = load("data/streamers.json"); at = {(r[0], t): r[3] for r in G for t in r[1:3]}
    if ln.get("season") == vn.get("season") and key(ln.get("g") or []) != key(G):
        badr.append(f"games that lines.json hasn't, or the other way round: {sorted(key(ln['g']) ^ key(G))[:3]}")
    if sm.get("season") == vn.get("season"):
        off = [f"{t} {at.get((sm.get('week'), t))} against {k}" for t, k in (sm.get("ko") or {}).items() if at.get((sm.get("week"), t)) != k]
        if off:
            badr.append(f"Week {sm.get('week')} kickoffs differ from streamers.json's: {'; '.join(off[:2])}")
    lost = sorted({f"{r[4]} {(ST.get(r[4]) or ['?'])[0]}" for r in G if (ST.get(r[4]) or [0, 0, None])[2] is None})
    if lost:
        notes.append(("Weather tab", f"no place on file, so no forecast, for {', '.join(lost)}: add to scripts/proj/stadiums.json"))
    we = load("data/weather-effect.json"); W = we.get("parts") or {}
    if set(W) != set("little rain heavy snow deep w10 w20 cold bitter hot indoors".split()) or we.get("cols") != ["pass", "QB", "RB", "WR", "TE", "K", "DST"]:
        badr.append(f"weather-effect.json: parts {sorted(W)}, columns {we.get('cols')}")
    badr += [f"weather-effect.json {k}: {x.get('g')} games, {x.get('v')}" for k, x in W.items() if not (x.get("g") or 0) > 20 or len(x["v"]) != 7 or len(x["ok"]) != 7 or not all(-60 <= lo <= v <= hi <= 60 for v, lo, hi in x["v"])]
    # and what the last projections run put into Proj (proj.json "wx", scripts/proj/wx.py): this week's games inside 36 hours, both teams of a game alike, only where there's weather
    pj = load("data/proj.json"); wxd = pj.get("wx"); inproj = "no forecast in this projections run"
    if wxd is not None:
        wk = {f"{r[2]}@{r[1]}" for r in G if r[0] == pj.get("week")}; GM, AD = wxd.get("games") or {}, wxd.get("adj") or {}; of = {t: k for k in GM for t in k.split("@")}
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", str(wxd.get("built"))) or pj.get("season") != vn.get("season"):
            badr.append(f"proj.json wx: built {wxd.get('built')!r}, season {pj.get('season')}")
        badr += [f"proj.json wx {k}: {g}" for k, g in GM.items() if k not in wk or not 0 < (g.get("lead") or 0) <= 36 or set(g.get("parts") or []) - (set(W) - {"indoors"}) or (g.get("roof") != "open" and g.get("parts"))]
        badr += [f"proj.json wx {t}: {a} in {of.get(t)}" for t, a in AD.items() if t not in of or not GM[of[t]].get("parts") or set(a) != {"QB", "RB", "WR", "TE", "K"} or not all(-50 <= v <= 25 for v in a.values()) or any(AD.get(o) != a for o in of[t].split("@"))]
        badr += [f"proj.json wx {k}: {g['parts']} but nothing moved" for k, g in GM.items() if g.get("parts") and k.split("@")[0] not in AD]
        blank = [k for k, g in GM.items() if g.get("none")]
        if blank:
            notes.append(("Weather in Proj", f"the forecast came back empty for {', '.join(blank)}"))
        inproj = f"{len(AD) // 2} games with weather in Proj of {len(GM)} inside 36 hours"
    (fails.append(("Weather tab files", "; ".join(badr[:4]))) if badr else passes.append(f"Weather tab: {len(G)} games of {vn.get('season')} at {len(ST)} stadiums, the same as lines.json's and streamers.json's; {len(W)} kinds of weather; {inproj}"))
except Exception as e:  # noqa: BLE001
    fails.append(("Weather tab files", str(e)[:160]))

# (Dec 22) the Role Forecast's extra inputs on the current season's players (scripts/build_stats.py role_priors): last season's PPG or null, NFL season, pick
try:
    RF = [(p.get("n"), p["rf"]) for p in (STATS.get("players") or {}).values() if "rf" in p]
    badr = [f"{n}: {r}" for n, r in RF if not (isinstance(r, list) and len(r) == 3 and (r[0] is None or (fin(r[0]) and -5 <= r[0] <= 40))
                                               and (r[1] is None or 1 <= r[1] <= 25) and fin(r[2]) and 1 <= r[2] <= 262)]
    if RF and sum(1 for _, r in RF if r[0] is not None) < 100:
        badr.append(f"only {sum(1 for _, r in RF if r[0] is not None)} of {len(RF)} players have a last season")
    if RF:
        (fails.append(("Role Forecast inputs", "; ".join(badr[:4]))) if badr else passes.append(f"Role Forecast inputs on {len(RF)} players"))
    else:
        notes.append(("Role Forecast inputs", "not in this season's file yet: the Stats tab shows the older forecast until the next stats build"))
except Exception as e:  # noqa: BLE001
    fails.append(("Role Forecast inputs", str(e)[:160]))

# age table, WR next-year formula, ppg.json's last-season PPG (patch 118)
try:
    ac = load("data/age-curves.json"); badr = []
    for pos, t in ((ac.get("sell") or {}).get("table") or {}).items():
        for side in ("top", "bot"):
            for c in t.get(side) or []:
                if not (isinstance(c, list) and len(c) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in c) and c[1] > 0 and 0 <= c[0] <= c[1]):
                    badr.append(f"sell {pos} {side} {c}")
    M = (ac.get("nextYear") or {}).get("WR") or {}
    miss = [kk for kk in ("intercept", "ppg", "age", "prev", "noprev", "prevMean") if not fin(M.get(kk))]
    if miss:
        badr.append(f"nextYear.WR missing or not a number: {', '.join(miss)}")
    pp = load("ppg.json").get("players") or {}
    npv = sum(1 for v in pp.values() if fin(v.get("pv")))
    if len(pp) < 200:
        badr.append(f"ppg.json has {len(pp)} players (expected 200+)")
    if npv * 2 < len(pp):
        badr.append(f"ppg.json: last-season PPG on {npv} of {len(pp)} players (expected half or more)")
    (fails.append(("age table / next-year / ppg", "; ".join(badr[:4]))) if badr else passes.append(f"age table cells, WR next-year formula, ppg.json ({len(pp)} players, {npv} with last season)"))
except Exception as e:  # noqa: BLE001
    fails.append(("age table / next-year / ppg", str(e)[:160]))

# ---------------------------------------------------------------- patch 121: college matching (Fable R40-01, R40-03)
# build.py's career_rows on made-up rows (every school's seasons only when they read as one career), its six college
# name aliases, and the eleven fixed breakout ages in data/predraft_dataset.csv (seven transfers, four aliases), so a
# rebuild that loses a fix turns red. NOTE (not a failure) when data/predraft-wr.json's early-breakout flags don't
# match the dataset yet: the next Prospect Models run refits it.
try:
    import ast, csv, re, unicodedata
    from collections import defaultdict, namedtuple
    src = open(os.path.join(ROOT, "scripts", "predraft", "build.py"), encoding="utf-8").read()
    keep = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in ("norm", "name_key", "career_rows", "breakout_age"))
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "COLLEGE_NAME" for t in n.targets))]
    g = dict(re=re, unicodedata=unicodedata, defaultdict=defaultdict, age_at=lambda birth, season: season - birth)
    exec(compile(ast.Module(body=keep, type_ignores=[]), "build.py", "exec"), g)
    R = namedtuple("R", "season pos_team_id receiving_yards targets games t_rec rushes t_rush")
    r = lambda season, team, yds, games=10, tot=2500: R(season, team, yds, 1 if yds else 0, games, tot, 0, 500)
    cr, ba, wr = g["career_rows"], g["breakout_age"], {"pos": "WR", "yr": 2024, "birth": 2002}
    badc = []
    two = [r(2021, 1, 600), r(2022, 2, 400, tot=3000)]   # broke out at school 1 (24% at 19), moved
    if cr(two) != two: badc.append("two schools, one career: not kept")
    if ba(wr, cr(two)) != 19 or ba(wr, two[1:]) != 24.0: badc.append(f"breakout age across the move {ba(wr, cr(two) or [])}, want 19")
    for lbl, rows in (("same season at two schools", [r(2021, 1, 600), r(2021, 2, 300), r(2022, 2, 400)]), ("one school", [r(2021, 1, 600), r(2022, 1, 700)]),
                      ("seven seasons apart", [r(2016, 1, 600), r(2022, 2, 400)]), ("two seasons missing", [r(2018, 1, 600), r(2021, 2, 400)])):
        if cr(rows) is not None: badc.append(f"{lbl}: read as one career")
    mixed = [r(2021, 1, 600), r(2021, 3, 0), r(2022, 2, 400)]   # a namesake with no catches does not count as a second school that year
    if cr(mixed) != [mixed[0], mixed[2]]: badc.append("a no-catch namesake blocked the career")
    nk = lambda n, y: g["name_key"]({"name": n, "yr": y})
    for n, y, f in (("Walt Powell", 2014, "Walter Powell"), ("Will Fuller", 2016, "William Fuller V"), ("Olabisi Johnson", 2019, "Bisi Johnson"),
                    ("Marquise Brown", 2019, "Hollywood Brown"), ("D'Wayne Eskridge", 2021, "Dee Eskridge"), ("Josh Palmer", 2021, "Joshua Palmer")):
        if nk(n, y) != g["norm"](f): badc.append(f"alias {n} ({y}) -> {nk(n, y)}, want {g['norm'](f)}")
    if nk("Will Fuller", 2017) != "will fuller": badc.append("an alias leaked to another class")
    want = {("Jordan Addison", 2023): 1, ("Tahj Washington", 2024): 1, ("Zavion Thomas", 2026): 1, ("Barion Brown", 2026): 1,
            ("Tre Harris", 2025): 0, ("De'Zhaun Stribling", 2026): 0, ("Skyler Bell", 2026): 0,
            ("Josh Palmer", 2021): 1, ("Will Fuller", 2016): 0, ("Olabisi Johnson", 2019): 0, ("D'Wayne Eskridge", 2021): 0}   # aliases
    ds = {(x["name"], int(x["yr"])): x for x in csv.DictReader(open(os.path.join(ROOT, "data", "predraft_dataset.csv"), encoding="utf-8")) if x["pos"] == "WR" and x["pick"]}
    for k, early in want.items():
        bo = float(ds[k]["breakout_age"]) if k in ds and ds[k]["breakout_age"] else None
        if bo is None or bo >= 23.9 or (early and bo > 20.0) or (not early and bo <= 20.0):
            badc.append(f"{k[0]} ({k[1]}) breakout age {bo}: the transfer / alias fix is lost")
    if badc:
        fails.append(("college matching (patch 121)", "; ".join(badc[:4])))
    else:
        passes.append(f"college matching: transfers read as one career only when they should, 6 name aliases, 11 fixed breakout ages (patch 121)")
    pw = load("data/predraft-wr.json"); fi = {f: i for i, f in enumerate(pw["fields"])}
    off = []
    for row in pw["rows"]:
        x = ds.get((row[fi["n"]], row[fi["yr"]]))
        if x is None:
            continue
        bo = float(x["breakout_age"]) if x["breakout_age"] else 21.5
        if int(bo <= 20.0) != row[fi["eb"]]:
            off.append(row[fi["n"]])
    if off:
        notes.append(("predraft-wr.json", f"early-breakout flag differs from the dataset for {len(off)} ({', '.join(off[:4])}): the next Prospect Models run refits it"))
except Exception as e:  # noqa: BLE001
    fails.append(("college matching (patch 121)", str(e)[:160]))

# ---------------------------------------------------------------- patch 122: marks include the season exactly on them
# (owner on R29-02: "15+" includes exactly 15.0) predraft-wr.json carries two season counts from the same seasons: sc
# (12+ / 14+ / 16+ / 18+) and sc6 (10+ ... 20+). With both at-or-above, sc equals sc6's 12-18 part on every row; a
# strict ">" anywhere makes them differ for the few seasons that land exactly on a mark (Torrey Smith 2011, 12.0).
try:
    pw = load("data/predraft-wr.json"); fi = {f: i for i, f in enumerate(pw["fields"])}
    off = [r[fi["n"]] for r in pw["rows"] if isinstance(r[fi["sc"]], list) and isinstance(r[fi["sc6"]], list) and r[fi["sc"]] != r[fi["sc6"]][1:5]]
    # RB / TE have no second count to compare, so two players with a season exactly on a mark (Gemini on 122):
    # Elijah Mitchell 2021 (15.0 PPG in 2021, the RB hit mark) and Dalton Schultz 2018 (12.0 at 1.5 TEP in 2023)
    for f, nm, yr, k, at_least in (("rb", "Elijah Mitchell", 2021, 2, 1), ("te", "Dalton Schultz", 2018, 2, 3)):
        d = load(f"data/predraft-{f}.json"); fj = {x: i for i, x in enumerate(d["fields"])}
        row = next((r for r in d["rows"] if r[fj["n"]] == nm and r[fj["yr"]] == yr), None)
        got = (row[fj["sc6"]] or [None] * 6)[k] if row else None
        if got is None or got < at_least:
            off.append(f"{nm} ({f.upper()}, {d['marks'][k]}+ seasons {got}, want {at_least}+)")
    if off:
        fails.append(("season counts at or above the mark (patch 122)", f"{len(off)} off: {', '.join(off[:4])} (a strict > somewhere, or the files predate patch 122's regrade)"))
    else:
        passes.append("season counts include a season exactly on the mark (predraft-wr.json sc = sc6 on every row; Mitchell 2021 and Schultz 2018 counted, patch 122)")
except Exception as e:  # noqa: BLE001
    fails.append(("season counts at or above the mark (patch 122)", str(e)[:160]))

# ---------------------------------------------------------------- patch 124: honest labels (Fable brief 41)
# The words the site uses for how a number was checked. Static, on the page source: the old over-claims must not come
# back, and the never-tested rules keep their notes. (A real league's Waivers list can't be built here, so the chip
# label is checked in the source.)
try:
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    badl = []
    for old in ("every signal here was kept only if it held up in a backtest", "Each one graded on seasons it never saw",
                "out.push(['Role change'"):
        if old in src:
            badl.append(f'"{old[:40]}" is back')
    for need, what in (("out.push(['Strong role'", "the Waivers Strong role chip"), ("<b>Not tested:</b> the playoff odds were checked", "the trade odds strip's untested note"),
                       ("(value + fit, rules-based)", "the trade verdict's rules-based label"), ("(a rule of thumb, not tested)", "the injury return note"),
                       ("Checked once (Dec 2026", "the team timeline's check note")):
        if need not in src:
            badl.append(f"missing {what}")
    if os.path.exists(os.path.join(ROOT, "data", "rookie-odds.json")):
        badl.append("data/rookie-odds.json is back (retired Dec 9; nothing reads it)")
    (fails.append(("labels for how numbers were checked (patch 124)", "; ".join(badl[:4]))) if badl else passes.append("labels for how numbers were checked: no over-claims, untested notes in place (patch 124)"))
except Exception as e:  # noqa: BLE001
    fails.append(("labels for how numbers were checked (patch 124)", str(e)[:160]))

# ---------------------------------------------------------------- patch 125: Fable brief 42
# R42-04: each report-card line's test word, fixed here, so changing one is a deliberate edit (check_site.mjs only checks
# that a line has a word). R42-06: a prospect model's odds print floored everywhere they show as a whole percent (the
# hub, chips and class lists always did; Prospects, the Models table, the Compare bars and the Draft Board rounded, so
# half of all model rows showed two numbers). Static, on the page source.
try:
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    from model_facts import facts   # a line named after a model says mf('rookie.name') in the page: the name is in model-facts.js
    src = re.sub(r"\{ name: mf\('(\w+)\.name'\)", lambda m: "{ name: '" + facts("use", m[1])["name"] + "'", src)
    WORDS = {"Weekly projections (Proj)": "mostly", "K and D/ST projections": "seasons", facts("use", "rookie")["name"]: "classes",
             "Prospect Models": "classes", "Projected best two seasons": "classes", "Weekly Report and Scout signals": "count",
             "Weekly Report top-24 / top-12 odds": "seasons", "Weekly Report: Streamers": "seasons",
             "League: Playoff odds": "seasons", "Trade card: the Hold read": "seasons", "Role Forecast": "seasons",
             "Rest-of-season finish ranges": "seasons", "Schedule Edge": "seasons",
             # (Dec 29) J74, J75, J77, J78: made-up leagues played forward on real results
             "Trade Finder: its suggestions": "replay", "Trade Finder: its goals": "replay",
             "League: the Fit score": "replay", "Trade card: which parts held up": "replay",
             "Players for picks": "replay"}
    got = dict(re.findall(r"\{ name: '([^']+)', test: '(\w+)'", src))
    badw = [f"{k}: {got.get(k)!r} (expected {v!r})" for k, v in WORDS.items() if got.get(k) != v]
    badw += [f"{k}: a line not in this table" for k in got if k not in WORDS]
    ROUNDED = [("bucket-explorer.html", r"Math\.round\(\s*[\w.]*\.(?:p14|p12|pe|ph|p2)\s*\)"),
               ("bucket-explorer.html", r"Number\(mk\.(?:up|safe)\)\.toFixed\(0\)"),
               ("prospects.html", r"Math\.round\(\s*e?p\.(?:hit|second)\s*\)"),
               ("draft-board.html", r"Math\.round\(\s*md\.odds\s*\)"),
               ("index.html", r"Math\.round\(\s*(?:L\.m\.|m\.)?r\.odds\s*\)")]
    for f, pat in ROUNDED:
        n = len(re.findall(pat, open(os.path.join(ROOT, f), encoding="utf-8").read()))
        if n:
            badw.append(f"{f}: {n} prospect-model odds rounded, not floored ({pat})")
    (fails.append(("report-card words and floored model odds (patch 125)", f"{len(badw)} off: " + "; ".join(badw))) if badw
     else passes.append(f"report-card test words match the table ({len(WORDS)} lines); prospect-model odds floored on every page (patch 125)"))
except Exception as e:  # noqa: BLE001
    fails.append(("report-card words and floored model odds (patch 125)", str(e)[:160]))
# R42-01 (a February item, house rule: no model inputs change during the fantasy playoffs): early_declare counts only
# the seasons at a transfer's last school. Fable's brief 42 list (d42c.py): these 15 WRs read as one career by
# career_rows have the flag wrong (14 should be 0, McCaffrey should be 1). A watch note now; once build.py counts the
# whole career (February), make it a failure.
R42_01 = [("Josh Doctson", 2016, 0), ("Jalen Hurd", 2019, 0), ("Ben Skowronek", 2021, 0), ("Luke McCaffrey", 2024, 1),
          ("Malik Washington", 2024, 0), ("Tahj Washington", 2024, 0), ("Tre Harris", 2025, 0), ("Jack Bech", 2025, 0),
          ("Jordan Watkins", 2025, 0), ("De'Zhaun Stribling", 2026, 0), ("Malachi Fields", 2026, 0), ("Skyler Bell", 2026, 0),
          ("Barion Brown", 2026, 0), ("CJ Daniels", 2026, 0), ("CJ Williams", 2026, 0)]
try:
    nk = lambda s: re.sub(r"[^a-z]", "", (s or "").lower().replace("’", "'"))
    with open(os.path.join(ROOT, "data", "predraft_dataset.csv"), encoding="utf-8") as fh:
        ed = {(nk(r.get("name")), int(float(r.get("yr") or 0))): r.get("early_declare") for r in csv.DictReader(fh) if r.get("pos") == "WR"}
    miss = [f"{n} {y}" for n, y, _ in R42_01 if (nk(n), y) not in ed]
    wrong = [f"{n} {y}" for n, y, want in R42_01 if (nk(n), y) in ed and int(float(ed[(nk(n), y)] or 0)) != want]
    if miss:
        fails.append(("early declare watch list (patch 125)", f"not in the dataset: {', '.join(miss)}"))
    elif wrong:
        notes.append(("early declare (Fable R42-01, fix in February)", f"{len(wrong)} of {len(R42_01)} transfers still carry the one-school flag: "
                      + ", ".join(wrong[:5]) + (" ..." if len(wrong) > 5 else "")))
    else:
        passes.append(f"early declare counts the whole college career for the {len(R42_01)} transfers on Fable's R42-01 list")
except Exception as e:  # noqa: BLE001
    fails.append(("early declare watch list (patch 125)", str(e)[:160]))

# Dec 14 (Gemini's Prospects review): once draft_latest.json is for the class on the Prospects page, a drafted prospect
# whose draft-file name differs from the list's would show "Not drafted" there. The board's nicknames are handled
# (sync_boards.py ALIAS, copied in both pages). What's left is a first-name form: over the 2011-2025 classes, 3 of the
# drafted WRs / RBs / TEs that the owner's sheet lists were spelled differently from the draft data (Matt / Matthew
# Dayes, Chig / Chigoziem Okonkwo, Gabe / Gabriel Davis), with no suffix, hyphen or punctuation mismatch. So: every pick
# is matched to the list (and the board players the page adds, R15-02, read from the board files, which keep them
# through the draft) with the board sync's name key and ALIAS, and a pick that matches no one while an unpicked
# prospect at his position has the same last name fails, naming both. (Gemini, Dec 14: no first-initial gate, so an
# unaliased nickname with another initial, Hollywood / Daylan, is caught too; a common surname can raise a false one.)
# Fix: add the pair to sync_boards.py ALIAS and both pages' copies; a pair that is really two players goes in NOT_SAME.
NOT_SAME = set()   # ("draft-file key", "listed name") pairs checked by hand and found to be different players
try:
    sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
    import sync_boards as SB   # plain-library module; its main() runs only as a script
    html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
    pros = json.loads(re.search(r"const D = (\{.*?\});\n", html, re.S).group(1))["pros"]
    cls = max(p["yr"] for p in pros)
    dl = load("draft_latest.json")
    if dl.get("season") != cls:
        passes.append(f"draft file is for {dl.get('season')}, the Prospects page for {cls}: its names are checked against the list once the {cls} draft is in")
    else:
        nk = lambda n: SB.ALIAS.get(SB.norm(n), SB.norm(n))
        listed = {(nk(p["n"]), p["pos"]): p["n"] for p in pros if p["yr"] == cls}
        for pos in ("WR", "RB", "TE", "QB"):   # the board files: every name sync_boards.py added stays, through the draft
            b = load(f"data/{pos.lower()}-board.json")
            if int(b.get("season") or 0) == cls:
                for x in b.get(pos.lower()) or b.get("players") or []:
                    if x.get("name"):
                        listed.setdefault((nk(x["name"]), pos), x["name"])
        picked = {(nk(k.rsplit("|", 1)[0]), k.rsplit("|", 1)[1]): k for k in dl.get("picks") or {}}
        unl, undr = [k for k in picked if k not in listed], [k for k in listed if k not in picked]
        sim = lambda a, b: a[1] == b[1] and a[0].split()[-1:] == b[0].split()[-1:]
        sus = [(picked[a], listed[b]) for a in unl for b in undr if sim(a, b) and (picked[a], listed[b]) not in NOT_SAME]
        if sus:
            fails.append(("draft names vs the prospect list", "; ".join(f"pick '{a}' looks like '{b}' (add the pair to sync_boards.py ALIAS and both pages)" for a, b in sus[:5])))
        else:
            passes.append(f"{cls} draft file: {len(picked) - len(unl)} of {len(picked)} picks matched to the prospect list; none of the rest looks like a listed prospect")
except Exception as e:  # noqa: BLE001
    fails.append(("draft names vs the prospect list", str(e)[:160]))

md = [f"## Data checks: {f'{len(fails)} failed' if fails else 'all passed'}", ""]
if fails:
    md += ["### Failed"] + [f"- **{a}**: {b}" for a, b in fails] + [""]
md += ["### Passed"] + [f"- {p}" for p in passes] + [""]
if notes:
    md += ["### Notes (not failures)"] + [f"- {a}: {b}" for a, b in notes]
out = "\n".join(md)
print(out)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write(out + "\n")
sys.exit(1 if fails else 0)
