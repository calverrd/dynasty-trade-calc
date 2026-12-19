"""Daily signal log: every player the site flags today, plus an unflagged comparison group, with that day's market
prices and model odds.

Point-in-time prices can't be rebuilt later (ktc.json / data/fc/ are overwritten every day), so this keeps a dated
snapshot that a later backtest can join to what the players actually did over the next 6-12 months.

Flags logged, with the site's own rules (index.html):
  WR BUY, Y2 JUMPED, MISSED TIME   signals.json `sig` ('buy', 'jump', 'missed')
  CHEAP / PRICEY                   signalPlayers(): current rookie class, Weeks 1-4 odds rank vs KTC rank at the
                                   position; |rank gap| >= max(3, 20% of the pool) AND a real value gap
                                   (>= max(500, 15% of his KTC))
  SELL NOW / SELL WINDOW           sellInfo(): position, age and last season's PPG against data/age-curves.json
Market: KTC superflex (12-team, no TE premium) and 1QB, FantasyCalc superflex PPR (data/fc/fc-sf-ppr1-none.json).
The hub ranks on each league's own KTC values (TE premium, league size), so a flag near the cutoff can differ by
league; this log is the plain superflex baseline.

Writes data/signal-log/YYYY-MM-DD.json (UTC date; a rerun the same day overwrites). Never fails the workflow.
Usage: python3 scripts/log_signals.py [repo root]
"""
import datetime, json, math, os, re, sys, unicodedata


def mv_expired(cls, today=None):
    """Same rule as the hub's mvExpired(): CHEAP / PRICEY run Weeks 5-8 only, off from the Tuesday after Week 8
    (Week 1 = the Thursday after Labor Day)."""
    d = datetime.date(cls, 9, 1)
    while d.weekday() != 0:
        d += datetime.timedelta(days=1)
    return (today or datetime.datetime.now(datetime.timezone.utc).date()) >= d + datetime.timedelta(days=3 + 54)

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
RULES = "v2 (2026-11-26): + FantasyCalc check on CHEAP/PRICEY"
# Log layout: 1 = flagged players only; 2 = + an unflagged comparison group (cohort "rookie" / "veteran", flags []),
# and mv.flag / mv.stale: CHEAP / PRICEY after Week 8 are recorded in mv only (stale: true), not in flags, as the site hides them
LOG_SCHEMA = 3   # 3 (Dec 11, patch 118): sell cell by age on Sep 1 of the PPG season (R38-01); + age_s, pv, wr_formula_odds


def key(name):   # same matching key as check_names.py / the hub's value hand-off: letters only, suffixes dropped
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)


# FantasyCalc / Sleeper spelling <-> KTC spelling, the pairs in the hub's NAME_ALIASES (normName form, with spaces)
ALIAS_PAIRS = [("hollywood brown", "marquise brown"), ("chig okonkwo", "chigoziem okonkwo"), ("cameron ward", "cam ward"),
               ("joshua palmer", "josh palmer"), ("gabe davis", "gabriel davis"), ("mitchell trubisky", "mitch trubisky"),
               ("nathaniel dell", "tank dell"), ("ken walker", "kenneth walker"), ("joshua dobbs", "josh dobbs"),
               ("jeffery wilson", "jeff wilson"), ("scotty miller", "scott miller"), ("olabisi johnson", "bisi johnson"),
               ("kenny gainwell", "kenneth gainwell"), ("matt hibner", "matthew hibner"),
               ("kc concepcion", "kevin concepcion"), ("jam miller", "jamarion miller"),
               ("zonovan knight", "bam knight")]   # (Dec 13, Gemini) was missing; tests/site/check_ktc_names.mjs now checks this list
# (Dec 18, Gemini SC-A6) one join key for every alias pair, built from ALIAS_PAIRS itself: both spellings of a pair map to
# the second one's key, on both sides of every FantasyCalc / KTC / signals join. The hand-kept FC_TO_KTC map (6 of the 17
# pairs) is gone, so a pair added to ALIAS_PAIRS joins everywhere at once.
CANON = {}
for _a2, _b2 in ALIAS_PAIRS:
    CANON[key(_a2)] = key(_b2)


def ckey(name):
    k = key(name)
    return CANON.get(k, k)


SPELLINGS = {}
for _a, _b in ALIAS_PAIRS:
    SPELLINGS.setdefault(_a, []).append(_b)
    SPELLINGS.setdefault(_b, []).append(_a)


def norm_name(name):   # the hub's normName (ppg.json keys)
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", re.sub(r"['’.]", "", s)))).strip()


def scale_map(pairs):
    """The hub's buildScaleMap(): FantasyCalc -> KTC by quantile over assets both sources value."""
    fcv = sorted((a for a, b in pairs if a > 0), reverse=True)
    ktv = sorted((b for a, b in pairs if b > 0), reverse=True)
    n = min(len(fcv), len(ktv))
    if n < 25:
        return lambda x: x
    F, K = fcv[:n], ktv[:n]

    def to_ktc(x):
        if x >= F[0]:
            return K[0] * (x / F[0])
        if x <= F[-1]:
            return K[-1] * (x / F[-1])
        lo, hi = 0, n - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if F[mid] >= x:
                lo = mid
            else:
                hi = mid
        if F[lo] == x:   # tied values: the middle of the tie block
            a = lo
            while a > 0 and F[a - 1] == x:
                a -= 1
            return (K[a] + K[lo]) / 2
        t = (F[lo] - x) / ((F[lo] - F[hi]) or 1)
        return K[lo] + (K[hi] - K[lo]) * t
    return to_ktc


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


def main():
    sig = load("signals.json")
    ktc = load("ktc.json")
    fc = load("data/fc/fc-sf-ppr1-none.json")
    ppg_file = load("ppg.json")
    ppg, ppg_season = ppg_file.get("players", {}), ppg_file.get("season")
    curves = load("data/age-curves.json")
    sell = curves["sell"]["table"]
    nxt = (curves.get("nextYear") or {}).get("WR")   # the WR formula (patch 118)
    now = datetime.datetime.now(datetime.timezone.utc)

    K = {}
    for p in ktc.get("players", []):
        K[f"{p.get('position')}|{ckey(p.get('playerName'))}"] = {
            "name": p.get("playerName"), "pos": p.get("position"), "team": p.get("team"), "age": p.get("age"),
            "sid": p.get("sleeperId"),
            "ktc_sf": (p.get("superflexValues") or {}).get("value"), "ktc_1qb": (p.get("oneQBValues") or {}).get("value"),
        }
    ci = {x: i for i, x in enumerate(fc["fields"])}
    F = {f"{r[ci['pos']]}|{ckey(r[ci['name']])}": r for r in fc["players"]}

    rows = {}   # pos|key -> logged row

    def row(pos, name):
        k = f"{pos}|{ckey(name)}"
        if k not in rows:
            m, f = K.get(k, {}), F.get(k)
            rows[k] = {
                "name": m.get("name") or name, "pos": pos, "team": m.get("team") or (f[ci["team"]] if f else None),
                "sid": m.get("sid") or (f[ci["sleeperId"]] if f else None),
                "age": (f[ci["age"]] if f else None) or m.get("age"),   # FantasyCalc first, like the hub
                "ktc_sf": m.get("ktc_sf"), "ktc_1qb": m.get("ktc_1qb"),
                "fc_sf": f[ci["val"]] if f else None, "fc_redraft": f[ci["rval"]] if f else None,
                "flags": [],
            }
        return rows[k]

    # ---- rookie signals (signals.json) ----
    season = sig.get("season")
    players = sig.get("players", [])
    names = {"buy": "WR BUY", "jump": "Y2 JUMPED", "missed": "MISSED TIME"}
    for s in players:
        tags = [names[t] for t in s.get("sig", []) if t in names]
        if tags:
            r = row(s["pos"], s["n"])
            r["flags"] += tags

    # CHEAP / PRICEY: the hub's signalPlayers() rule on KTC superflex
    # FantasyCalc on the KTC scale, mapped the way the hub does (quantiles over players both sources value; picks
    # left out), so the 500-point / 15% gap reads the same
    fc_on_ktc = scale_map([(F[k][ci["val"]] or 0, m["ktc_sf"] or 0) for k, m in K.items() if k in F and m["pos"] != "RDP"])
    fc_flags = {}
    for pos in ("WR", "RB", "TE"):
        fpool = []
        for s in players:
            if s["pos"] != pos or s.get("yr") != season or (s.get("hp") or {}).get("4") is None:
                continue
            f = F.get(f"{pos}|{ckey(s['n'])}")
            if (K.get(f"{pos}|{ckey(s['n'])}") or {}).get("ktc_sf") and f and f[ci["val"]]:
                fpool.append((s, fc_on_ktc(f[ci["val"]])))
        if len(fpool) < 6:
            continue
        th = max(3, round(len(fpool) * 0.2))
        by_f = sorted(fpool, key=lambda x: -x[1])
        for i, (s, fv) in enumerate(sorted(fpool, key=lambda x: (-x[0]["hp"]["4"], -x[1]))):
            fr = next(j for j, x in enumerate(by_f) if x[0] is s) + 1
            gap = fr - (i + 1)
            big = abs(fv - by_f[i][1]) >= max(500, 0.15 * fv)
            fc_flags[f"{pos}|{ckey(s['n'])}"] = ("CHEAP" if gap >= th else "PRICEY" if gap <= -th else "") if big else ""
    for pos in ("WR", "RB", "TE"):
        pool = []
        for s in players:
            if s["pos"] != pos or s.get("yr") != season or (s.get("hp") or {}).get("4") is None:
                continue
            kv = (K.get(f"{pos}|{ckey(s['n'])}") or {}).get("ktc_sf") or 0
            if kv > 0:
                pool.append((s, kv))
        n = len(pool)
        if n < 6:
            continue
        th = max(3, round(n * 0.2))
        by_k = sorted(pool, key=lambda x: -x[1])
        by_odds = sorted(pool, key=lambda x: (-x[0]["hp"]["4"], -x[1]))
        for i, (s, kv) in enumerate(by_odds):
            kr = next(j for j, x in enumerate(by_k) if x[0] is s) + 1
            gap = kr - (i + 1)
            big = abs(kv - by_k[i][1]) >= max(500, 0.15 * kv)
            flag = ("CHEAP" if gap >= th else "PRICEY" if gap <= -th else None) if big else None
            # every pool member is logged (flagged or not), so a later test can compare flagged players with
            # unflagged peers priced on the same day
            # after Week 8 the site hides CHEAP / PRICEY; the would-be flag is still logged (not in `flags`) as stale
            stale = mv_expired(season)
            r = row(pos, s["n"])
            if flag and not stale:
                r["flags"].append(flag)
            r["mv"] = {"odds_rank": i + 1, "ktc_rank": kr, "pool": n, "fc_flag": fc_flags.get(f"{pos}|{ckey(s['n'])}", ""),
                       "flag": flag or "", "stale": stale}

    # comparison group: every rookie on the rookie tabs this season and last (the WR BUY / JUMP / MISSED classes)
    for s in players:
        row(s["pos"], s["n"])

    # odds and draft info for every logged rookie
    by_key = {f"{s['pos']}|{ckey(s['n'])}": s for s in players}
    for k, r in rows.items():
        s = by_key.get(k)
        if s:
            r.update({"class": s.get("yr"), "rd": s.get("rd"), "pk": s.get("pk"), "nfl": s.get("tm"),
                      "hp": s.get("hp"), "he": s.get("he"), "usage4": s.get("u"), "usage8": s.get("u8")})

    # ---- veteran sells (sellInfo) ----
    # every player either source values (the hub's pool is both), FantasyCalc age first, ppg.json under either spelling
    vets = {k: {"name": m["name"], "pos": m["pos"], "age": m.get("age")} for k, m in K.items()}
    for k, f in F.items():
        v = vets.setdefault(k, {"name": f[ci["name"]], "pos": f[ci["pos"]], "age": None})
        v["age"] = f[ci["age"]] or v["age"]
    for k, m in vets.items():
        pos, age = m["pos"], m.get("age")
        nn0 = norm_name(m["name"])
        p = next((ppg[x] for x in [nn0] + SPELLINGS.get(nn0, []) if x in ppg), None)
        cfg = sell.get(pos)
        if not p or not cfg or not age or p.get("pos") != pos or p.get("ppg", 0) < 12:
            continue
        # (patch 118, Fable R38-01) the cell uses his age on Sep 1 of the season the PPG is from, like the hub; the flags
        # below still read today's age
        s0 = int(p.get("s") or now.year)
        age_s = age - max(0.0, (now - datetime.datetime(s0, 9, 1, tzinfo=datetime.timezone.utc)).total_seconds()) / (365.25 * 86400)
        i = len([a for a in cfg["ages"] if age_s >= a])
        kk, nn = (cfg["top"] if p["ppg"] >= cfg["med"] else cfg["bot"])[i]
        flag = None
# copies of index.html sellInfo(): NUMBERS.md N73 (SELL rules are the owner's call)
        if pos == "RB":
            flag = "SELL NOW" if age >= 28 else "SELL WINDOW" if age >= 27 else None
        elif pos == "WR":
            flag = "SELL NOW" if age >= 31 else "SELL WINDOW" if (age >= 29 and p["ppg"] < cfg["med"]) else None
        elif pos == "TE" and p["ppg"] < cfg["med"]:
            flag = "SELL NOW" if age >= 32 else "SELL WINDOW" if age >= 31 else None
        # every 12+ PPG veteran the sell table covers is logged, flagged or not (the veteran comparison group)
        r = row(pos, m["name"])
        if flag:
            r["flags"].append(flag)
        r["sell"] = {"repeat12_odds": round(100 * kk / nn), "k": kk, "n": nn, "ppg": p["ppg"], "season": p.get("s"), "gp": p.get("gp"),
                     "age_s": round(age_s, 2), "pv": p.get("pv")}
        # (patch 120, R39-02) a last-season row shows no percent on the site; the table cell stays here for grading
        last = bool(ppg_season and p.get("s") and p["s"] < ppg_season)
        if last:
            r["sell"]["last"] = True
        if pos == "WR" and not flag and nxt and not last:   # the card's number for an unflagged WR (the table's stays in repeat12_odds)
            pv = p.get("pv")
            z = (nxt["intercept"] + nxt["ppg"] * p["ppg"] + nxt["age"] * age_s + nxt["prev"] * (pv if pv is not None else nxt["prevMean"])
                 + nxt["noprev"] * (0 if pv is not None else 1))
            r["sell"]["wr_formula_odds"] = round(100 / (1 + math.exp(-z)))

    for k, r in rows.items():   # rookie = on the rookie tabs (this class or last); veteran = the sell table's group
        r["cohort"] = "rookie" if k in by_key else "veteran"

    out = {
        "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "rules": RULES,
        "log_schema": LOG_SCHEMA,
        "sources": {"ktc_updated": ktc.get("updatedAt"), "fc_updated": fc.get("updated"), "signals_season": season},
        "count": len(rows),
        "flagged": sum(1 for r in rows.values() if r["flags"]),
        "players": sorted(rows.values(), key=lambda r: (r["pos"], -(r.get("ktc_sf") or 0))),
    }
    os.makedirs(os.path.join(ROOT, "data/signal-log"), exist_ok=True)
    path = os.path.join(ROOT, "data/signal-log", f"{out['date']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    tally = {}
    for r in rows.values():
        for t in r["flags"]:
            tally[t] = tally.get(t, 0) + 1
    print(f"signal log {out['date']}: {len(rows)} players · " + " · ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    nomkt = [r["name"] for r in rows.values() if r["ktc_sf"] is None and r["fc_sf"] is None]
    if nomkt:
        print(f"  no market value found for {len(nomkt)} (mostly deep rookies): {', '.join(nomkt[:12])}{' …' if len(nomkt) > 12 else ''}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # a log, never a blocker
        print("signal log skipped:", e)
