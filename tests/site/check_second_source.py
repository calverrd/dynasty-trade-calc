#!/usr/bin/env python3
"""Our box scores against a second source, Sleeper's own weekly stats: games, teams, opponents, snaps and thirteen counts for every QB, RB, WR and TE.
Why (Dec 31 2026): the Stats tab left out about one game in eight of 2020-2025 (men who played without touching the ball) and nothing noticed, because every check read our own files. Ours come from
nflverse, Sleeper's from another company, so a hole or a wrong column on our side shows up here.
FAIL: a season where more than the share in LIMITS is missing, extra or different, and any whole week or club's game that isn't there, or game that's there twice. A finished season has to have every week; the newest one every
week whose last game is LATE days past. Any line of ours past the season's last week (a playoff game), any club's week in which nobody has a single stat (a bye), and a compared column our file hasn't got: these three are read before Sleeper is asked, so they fail on a day it doesn't answer too.
NOTE: Sleeper can't be reached, has no such week, or has the week's men without their stats, for all clubs or some (their fault, not the data's: what they lack isn't compared that day), and the men behind the biggest gaps.
Left out on purpose: fullbacks (our files don't carry them), men without a Sleeper id, points (Sleeper took 2 for an interception until 2022).
What it can't see (Fable, Dec 31 2026): a fault smaller than its limit, such as one position's games without a stat (0.3% missing) or two weeks of one club swapped; the columns it doesn't read: two-point tries, return touchdowns, fumbles kept, completions;
a touchdown on a recovered fumble left out (13 lines in eight seasons: it can only catch one too many); four empty lines or fewer, or copied stat lines, in a club's bye (the second up to the limit for extra); and a newest week we have too early, if Sleeper already lists its men without stats.
Usage: python3 tests/site/check_second_source.py [repo root] [--seasons 2018-2026] [--raw DIR]     the newest season, and one finished season a day in turn, about 36 calls; --raw keeps and reuses what was fetched
       python3 tests/site/check_second_source.py [repo root] --selftest                            made-up faults, nothing fetched"""
import collections, copy, datetime as dt, gzip, json, os, sys, time, urllib.request

FIRST = 2018      # Sleeper's weekly stats with snaps begin here
POS = ("QB", "RB", "WR", "TE")
COLS = dict(rec="rec", cy="rec_yd", ctd="rec_td", car="rush_att", ry="rush_yd", rtd="rush_td", att="pass_att", py="pass_yd", ptd="pass_td", int="pass_int", fl="fum_lost", tgt="rec_tgt", frtd="fum_rec_td")
# NUMBERS N310. Per cent of a season's player-games. On Dec 31 2026 the mended seasons 2018-2026 stood at most at: missing 0.40, extra 0.29, a count 0.26 (targets), team and opponent 0, snaps 2.6 (2020; 0.1 elsewhere). The fault this was made for: 11 to 14 missing
# nobody (their man played, and we have him nowhere) 1.53 in 2026, 0.55 elsewhere; one club left out is 3. noid (our games under no Sleeper id, which nothing here can compare) 0.79. position 0.66. week, club, twice, playoff, bye, column: 0, and one is a fault
LIMITS = dict(missing=2.0, extra=2.0, count=1.0, team=0.5, opponent=0.5, snaps=5.0, nobody=2.5, noid=2.5, position=2.0, week=0, club=0, twice=0, playoff=0, bye=0, column=0)
NEW = ("frtd",)     # columns the builder writes since Dec 31 2026: the newest season's file may be older than that, a note until the next Tuesday job; a finished season has to have them
last_week = lambda y: 17 if y < 2021 else 18
LATE = 4          # days after a week's last game (N310): the stats job runs on Tuesday and Wednesday, this check in the morning
STOPPED = {(2022, 17): ("BUF", "CIN")}      # Bills at Bengals, stopped in the first quarter and never finished: Sleeper lists those minutes, no box score counts them
FIX = {"JAC": "JAX", "LA": "LAR", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LAR"}
club = lambda t: FIX.get(t, t)


def fetch(y, w, raw):
    f = raw and os.path.join(raw, f"{y}_{w:02d}.json.gz")
    if f and os.path.exists(f): return json.loads(gzip.open(f).read())
    u = f"https://api.sleeper.com/stats/nfl/{y}/{w}?season_type=regular&" + "&".join(f"position%5B%5D={p}" for p in POS + ("FB",))
    for k in range(3):
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read(); break
        except Exception as e:
            if k == 2: raise
            time.sleep(3 * (k + 1))
    time.sleep(.15); d = json.loads(b)
    if f: gzip.open(f, "wb").write(b)
    return d


def compare(d, theirs, y=0):
    """d: our season file. theirs: {week: Sleeper's list}. Returns (games in both, {kind: n}, {kind: [(size, words)]})"""
    c = {k: i for i, k in enumerate(d["cols"])}; ours, name = {}, {}
    for p in d["players"].values():
        if p.get("sl"):
            name[p["sl"]] = f"{p['n']} {p['pos']}"
            for r in p["rows"]: ours[(p["sl"], r[c["w"]])] = r
    k, ex, both = collections.Counter(), collections.defaultdict(list), 0
    every = [(p, r) for p in d["players"].values() for r in p["rows"] if r[c["w"]] in theirs]; per = collections.Counter((club(r[c["tm"]]), r[c["w"]]) for _, r in every)
    for p, r in every:
        if not p.get("sl"): k["noid"] += 1; ex["noid"].append((r[c["snp"]] or 0, f"{p['n']} {p['pos']}"))
    whose = {g: p for g, p in d["players"].items()}      # by Sleeper's id, or our own number: two men of one name are two men (Fable, Dec 31 2026)
    for (i, w), n in collections.Counter((p.get("sl") or g, r[c["w"]]) for g, p in whose.items() for r in p["rows"] if r[c["w"]] in theirs).items():
        if n > 1: k["twice"] += n - 1; ex["twice"].append((n, f"{name.get(i) or whose[i]['n']} week {w}: {n} lines"))
    twin = collections.defaultdict(set)      # and one man under two of our numbers, whoever has a Sleeper id: the same name, place and whole line in one week
    for g, p in whose.items():
        for r in p["rows"]:
            if r[c["w"]] in theirs and (r[c["snp"]] or any(r[c[a]] for a in COLS if a in c)): twin[(p["n"], p["pos"], json.dumps(r))].add(g)
    for (n, q, r), g in twin.items():
        if len(g) > 1: k["twice"] += len(g) - 1; ex["twice"].append((len(g), f"{n} {q} week {json.loads(r)[c['w']]}: one line under {len(g)} of our numbers"))
    for w, rows in theirs.items():
        seen, side = {}, collections.Counter()
        for x in rows: seen[str(x["player_id"])] = x
        if not any(q == w for _, q in per): k["week"] += 1; ex["week"].append((99 - w, f"week {w}: no game of ours"))
        for i, x in seen.items():
            s, who = x.get("stats") or {}, x.get("player") or {}; r = ours.get((i, w)); snp = s.get("off_snp") or 0
            real = who.get("position") in POS and "FB" not in (who.get("fantasy_positions") or []); play = snp > 0 or any(s.get(b) for b in COLS.values()); side[club(x.get("team"))] += real and play
            if r is None:
                if play and real:
                    if i in name: k["missing"] += 1; ex["missing"].append((snp, f"{name[i]} week {w}, {snp:.0f} snaps"))
                    else: k["nobody"] += 1; ex["nobody"].append((snp, f"{who.get('first_name')} {who.get('last_name')} {who['position']}"))
                continue
            both += 1; g = lambda q: r[c[q]] or 0
            for a, b in COLS.items():
                if a in c and g(a) != (s.get(b) or 0): k[a] += 1; ex[a].append((abs(g(a) - (s.get(b) or 0)), f"{name[i]} week {w} {a}: ours {g(a)}, theirs {s.get(b) or 0:.0f}"))
            if real and who["position"] != name[i].split()[-1]: k["position"] += 1; ex["position"].append((1, f"{name[i]}: theirs {who['position']}"))
            if snp and abs(g("snp") - snp) > 3: k["snaps"] += 1; ex["snaps"].append((abs(g("snp") - snp), f"{name[i]} week {w} snaps: ours {g('snp')}, theirs {snp:.0f}"))
            for a, b in (("tm", "team"), ("opp", "opponent")):
                if x.get(b) and club(x[b]) != club(r[c[a]]): kind = "team" if a == "tm" else "opponent"; k[kind] += 1; ex[kind].append((1, f"{name[i]} week {w} {kind}: ours {r[c[a]]}, theirs {x[b]}"))
        for t, n in side.items():
            if t and n >= 5 and t not in STOPPED.get((y, w), ()) and per[(t, w)] < n / 2 and any(q == w for _, q in per): k["club"] += 1; ex["club"].append((n - per[(t, w)], f"{t} week {w}: {per[(t, w)]} men, theirs {n}"))
        for (i, q), r in ours.items():
            if q == w and i not in seen: k["extra"] += 1; ex["extra"].append((r[c["snp"]] or 0, f"{name[i]} week {w}, {r[c['snp']] or 0} snaps, no line on Sleeper"))
    return both, k, ex


def alone(d, y, newest=False):
    """what our file shows wrong by itself, before Sleeper is asked: a compared column that isn't there, games past the season's last week, and a club's week in which at least five men have a line and none has a stat (a bye). Fable, Dec 31 2026: both stayed green, because only weeks Sleeper lists were looked at"""
    c = {k: i for i, k in enumerate(d["cols"])}; k, ex, sides = collections.Counter(), collections.defaultdict(list), collections.defaultdict(list)
    for a in COLS:
        if a not in c and not (newest and a in NEW): k["column"] += 1; ex["column"].append((1, f"our file has no {a}"))
    for p in d["players"].values():
        for r in p["rows"]:
            if not 1 <= r[c["w"]] <= last_week(y): k["playoff"] += 1; ex["playoff"].append((r[c["w"]], f"{p['n']} {p['pos']} week {r[c['w']]}"))
            else: sides[(r[c["tm"]], r[c["w"]])].append(any(r[c[a]] for a in COLS if a in c))
    for (t, w), x in sides.items():
        if len(x) >= 5 and not any(x): k["bye"] += 1; ex["bye"].append((len(x), f"{t} week {w}: {len(x)} men, not one stat"))
    return k, ex


def trim(d, th, recent):
    """leaves out of both sides what Sleeper hasn't filled in yet: a club it lists for the week (five men or more) where under a third as many men have a stat as in our file. Only in `recent`, the newest season's last two weeks: later than that a hole is looked into,
    whoever's it is. Returns (our file, Sleeper's lists, {week: clubs left out})"""
    c = {k: i for i, k in enumerate(d["cols"])}; out = {}
    for w in recent:
        if w not in th: continue
        mine = collections.Counter(club(r[c["tm"]]) for p in d["players"].values() for r in p["rows"] if r[c["w"]] == w and any(r[c[a]] for a in COLS if a in c)); got, men = collections.Counter(), collections.Counter()
        for x in th[w]: s = x.get("stats") or {}; t = club(x.get("team")); men[t] += 1; got[t] += bool(s.get("off_snp") or any(s.get(b) for b in COLS.values()))
        t = {t for t, n in mine.items() if n >= 3 and men[t] >= 5 and got[t] < n / 3}
        if t: out[w] = t
    d = dict(d, players={g: dict(p, rows=[r for r in p["rows"] if r[c["w"]] in th and club(r[c["tm"]]) not in out.get(r[c["w"]], ())]) for g, p in d["players"].items()})
    left = {w: [x for x in q if club(x.get("team")) not in out.get(w, ())] for w, q in th.items()}; played = {r[c["w"]] for p in d["players"].values() for r in p["rows"]}
    return d, {w: q for w, q in left.items() if w in played or w not in out}, out


def judge(both, k):
    """the kinds over their limit, as per cent of the games both have"""
    return {q: round(100 * n / max(both, 1), 2) for q, n in k.items() if 100 * n / max(both, 1) > LIMITS.get(q, LIMITS["count"])} or ({} if both else {"nothing compared": 100})


def expected(y, newest, weeks, get, day):
    """the weeks our file has to have. get(w): Sleeper's list"""
    if not newest: return list(range(1, last_week(y) + 1))
    w = max(weeks, default=0); out = list(range(1, w + 1))
    while w < 18:
        w += 1; q = get(w); last = max((x.get("date") or "" for x in q), default="")
        if len(q) <= 100 or not last or (day - dt.date.fromisoformat(last)).days < LATE: break
        out.append(w)
    return out


def told(y, own, ex):
    """on a day Sleeper doesn't answer: what our file shows wrong by itself. 1 when there is something"""
    if own: print(f"FAIL {y}, by our file alone: " + "; ".join(f"{q} {len(ex[q])} (" + "; ".join(t for _, t in ex[q][:4]) + ")" for q in own))
    return bool(own)


def today(root, seasons, day):
    """the newest season and one finished one a day in turn"""
    old = [y for y in seasons[:-1] if y >= FIRST]; return ([old[day.toordinal() % len(old)]] if old else []) + seasons[-1:]


def blind(th, y):
    "what the other source's list has lost that this check looks by (a field renamed there): without it holes go unseen on a green run"
    rows = [x for v in th.values() for x in v if x.get("stats")]; out = []
    if rows and sum((x.get("player") or {}).get("position") in POS for x in rows) < .2 * len(rows): out.append("positions")
    if rows and y >= 2020 and not any(x["stats"].get("off_snp") for x in rows): out.append("snap counts")
    return out


def selftest(root):
    good = bad = 0
    def ok(n, yes):
        nonlocal good, bad
        good += yes; bad += not yes; print(("ok   " if yes else "FAIL ") + n)
    cols = ["w", "tm", "opp", "snp"] + list(COLS); base = dict(cols=cols, players={}); th = collections.defaultdict(list)
    for i in range(200):
        base["players"][f"g{i}"] = dict(n=f"Man {i}", pos=POS[i % 4], sl=str(i), rows=[[w, "LA", "JAX", 40] + [i % 5 + j % 3 for j in range(len(COLS))] for w in range(1, 6)])
        for w in range(1, 6): th[w].append(dict(player_id=str(i), team="LAR", opponent="JAC", player=dict(position=POS[i % 4], fantasy_positions=[POS[i % 4]]), stats=dict({b: i % 5 + j % 3 for j, b in enumerate(COLS.values())}, off_snp=40.)))
    b, k, _ = compare(base, th); ok("the same games: nothing to report, two spellings of a team are one", b == 1000 and not k and not judge(b, k))
    d = copy.deepcopy(base); [p["rows"].pop(2) for p in list(d["players"].values())[::4]]; b, k, ex = compare(d, th); ok("a game in twenty left out: fails as missing", "missing" in judge(b, k) and k["missing"] == 50 and "week 3" in ex["missing"][0][1])
    d = copy.deepcopy(base); [r.__setitem__(cols.index("fl"), r[cols.index("fl")] + 1) for p in list(d["players"].values())[::20] for r in p["rows"]]; b, k, _ = compare(d, th); ok("one count wrong in one game of twenty: fails by that count's name", list(judge(b, k)) == ["fl"])
    d = copy.deepcopy(base); [r.__setitem__(2, "KC") for p in list(d["players"].values())[::20] for r in p["rows"]]; b, k, _ = compare(d, th); ok("a wrong opponent fails", list(judge(b, k)) == ["opponent"])
    d = copy.deepcopy(base); [p["rows"].append([1, "LA", "JAX", 9] + [0] * len(COLS)) or p.__setitem__("sl", p["sl"] + "x") for p in list(d["players"].values())[::10]]; b, k, _ = compare(d, th); ok("games Sleeper doesn't know fail as extra", "extra" in judge(b, k))
    t = copy.deepcopy(th); [x["stats"].__setitem__("off_snp", 60.) for x in t[1][:80]]; b, k, _ = compare(base, t); ok("snap counts far apart fail", list(judge(b, k)) == ["snaps"])
    d = copy.deepcopy(base); d["players"]["g0"]["rows"].pop(); b, k, _ = compare(d, th); ok("one man's one game is a note, not a failure", k["missing"] == 1 and not judge(b, k))
    t = copy.deepcopy(th); t[1].append(dict(player_id="999", team="SF", player=dict(position="RB", fantasy_positions=["FB"]), stats=dict(off_snp=30.))); t[1].append(dict(player_id="998", team="SF", player=dict(position="WR"), stats=dict(off_snp=30.))); b, k, x = compare(base, t); ok("a fullback or a man we have nowhere isn't a missing game, and the second is named", k == {"nobody": 1} and not judge(b, k) and len(x["nobody"]) == 1)
    d = copy.deepcopy(base); [p.__setitem__("rows", [r for r in p["rows"] if r[0] != 5]) for p in d["players"].values()]; b, k, _ = compare(d, th); ok("a whole week gone fails, by its name", {"week", "missing"} <= set(judge(b, k)) and k["week"] == 1)
    d = copy.deepcopy(base); [d["players"].pop(f"g{i}") for i in range(0, 200, 3)]; b, k, _ = compare(d, th); ok("a third of all men gone fails", list(judge(b, k)) == ["nobody"])
    d = copy.deepcopy(base); [p.__setitem__("sl", None) for p in d["players"].values()]; b, k, _ = compare(d, th); ok("no Sleeper ids at all fails, though nothing could be compared", b == 0 and {"nobody", "noid"} <= set(judge(b, k)))
    ok("nothing in both and nothing counted fails too", judge(0, collections.Counter()) == {"nothing compared": 100} and judge(5, collections.Counter()) == {})
    d = copy.deepcopy(base); [r.__setitem__(3, 0) for p in d["players"].values() for r in p["rows"]]; b, k, _ = compare(d, th); ok("our snap counts all zero fails", list(judge(b, k)) == ["snaps"])
    t = copy.deepcopy(th); [x["player"].__setitem__("pos", x["player"].pop("position")) for v in t.values() for x in v]; u = copy.deepcopy(th); [x["stats"].pop("off_snp") for v in u.values() for x in v]
    ok("their positions or snap counts gone by another name fails; before 2020 no snaps is how it is", blind(t, 2026) == ["positions"] and blind(u, 2026) == ["snap counts"] and not blind(u, 2018) and not blind(th, 2026))
    t = copy.deepcopy(th); [x.__setitem__("stats", {}) for v in t.values() for x in v]; w1 = trim(copy.deepcopy(base), {1: t[1]}, [1])[1]; ok("Week 1 with nobody's stats in yet leaves nothing to compare, and that is no failure", not w1)
    d = copy.deepcopy(base); d["players"]["g0"]["rows"] *= 2; b, k, _ = compare(d, th); ok("one man's games listed twice fails", list(judge(b, k)) == ["twice"])
    d, t = copy.deepcopy(base), copy.deepcopy(th)
    for i in range(12):
        for r in d["players"][f"g{i}"]["rows"]: r[1] = "KC"
        for w in t: t[w][i]["team"] = "KC"
    b, k, _ = compare(d, t); fine = not judge(b, k); [d["players"][f"g{i}"]["rows"].pop(2) for i in range(12)]; b, k, _ = compare(d, t); ok("one club's one game gone fails, though it is 1 in 100 of the games", fine and list(judge(b, k)) == ["club"])
    d = copy.deepcopy(base); [p.__setitem__("pos", "QB") for p in list(d["players"].values())[1::16]]; b, k, _ = compare(d, th); ok("one man in sixteen at the wrong position fails", list(judge(b, k)) == ["position"])
    d = copy.deepcopy(base); [p["rows"].append([19, "LA", "JAX", 40] + [1] * len(COLS)) for p in d["players"].values()]; k, _ = alone(d, 2026); ok("a playoff game in our file fails, and week 18 before 2021 is one", list(judge(1000, k)) == ["playoff"] and k["playoff"] == 200 and not alone(base, 2026)[0]
       and alone(dict(base, players={"a": dict(n="A", pos="QB", rows=[[18, "LA", "JAX", 1] + [1] * len(COLS)])}), 2020)[0]["playoff"] == 1)
    d = copy.deepcopy(base); [p["rows"].append([6, "LA", "JAX", 0] + [0] * len(COLS)) for p in list(d["players"].values())[:8]]; k, _ = alone(d, 2026); ok("a club's bye with eight empty lines fails", list(judge(1000, k)) == ["bye"])
    nil = lambda t, w, n: [x.__setitem__("stats", {}) for x in t[w][:n]]
    t = copy.deepcopy(th); nil(t, 5, 200); a, u, o = trim(base, t, [4, 5]); b, k, _ = compare(a, u); ok("the newest week listed on Sleeper without its stats: left out with a note, not a failure", o == {5: {"LAR"}} and b == 800 and not judge(b, k) and bool(judge(*compare(base, t)[:2])))
    a, u, o = trim(base, t, []); b, k, _ = compare(a, u); ok("the same hole in an older week isn't let off", not o and bool(judge(b, k)))
    d = copy.deepcopy(base); t = copy.deepcopy(th)
    for i in range(20):
        d["players"][f"g{i}"]["rows"][4][1] = "KC"; t[5][i]["team"] = "KC"; t[5][i]["stats"] = {}
    a, u, o = trim(d, t, [4, 5]); b, k, _ = compare(a, u); ok("one club's stats not in yet: that club's game alone is left out", o == {5: {"KC"}} and b == 980 and not judge(b, k))
    a, u, o = trim(d, {w: [x for x in q if x["team"] != "KC"] for w, q in t.items()}, [4, 5]); b, k, _ = compare(a, u); ok("a club Sleeper doesn't list at all that week isn't let off: that is our line too many", not o and "extra" in judge(b, k))
    d = copy.deepcopy(base); [d["players"][g].update(n="Man 0", pos="QB", sl=None) for g in ("g0", "g4")]; b, k, _ = compare(d, th); ok("two men of one name without a Sleeper id aren't one man twice", not k["twice"] and not judge(b, k))
    d["players"]["g4"]["rows"] *= 2; b, k, x = compare(d, th); ok("and one of them listed twice still is", k["twice"] == 5 and "Man 0" in x["twice"][0][1])
    d = copy.deepcopy(base); d["players"]["h0"] = dict(copy.deepcopy(d["players"]["g0"]), sl=None); b, k, x = compare(d, th); ok("one man under two of our numbers, the second without a Sleeper id, fails", k["twice"] == 5 and "twice" in judge(b, k) and "under 2 of our numbers" in x["twice"][0][1])
    d["players"]["g0"]["sl"] = None; b, k, _ = compare(d, th); ok("and with neither under one", k["twice"] == 5 and "twice" in judge(b, k))
    d = copy.deepcopy(base); i = cols.index("tgt"); d["cols"] = [x for x in cols if x != "tgt"]; [[r.pop(i) for r in p["rows"]] for p in d["players"].values()]; k, x = alone(d, 2023); ok("a compared column gone from our file fails, by its name, though nothing else can see it", list(judge(1, k)) == ["column"] and "no tgt" in x["column"][0][1] and not judge(*compare(d, th)[:2]) and alone(d, 2026, True)[0]["column"] == 1)
    d = dict(base, cols=[x for x in cols if x != "frtd"]); ok("the newest column may be missing from the newest season only", alone(d, 2026, True)[0]["column"] == 0 and alone(d, 2025)[0]["column"] == 1)
    import io, contextlib; say = io.StringIO()
    with contextlib.redirect_stdout(say): a, b = told(2024, {"playoff": 100}, {"playoff": [(19, "Man 1 QB week 19")]}), told(2024, {}, {})
    ok("on a day Sleeper doesn't answer our own faults still fail", a and not b and "Man 1 QB week 19" in say.getvalue() and say.getvalue().count("FAIL") == 1)
    wk = lambda last: lambda w: [dict(date=last)] * 200 if w == 16 else []; day = dt.date(2026, 12, 31)
    ok("a finished season needs every week, 17 or 18", expected(2020, False, {1}, None, day) == list(range(1, 18)) and len(expected(2024, False, set(), None, day)) == 18)
    ok("the newest season: a week we lack counts once its last game is four days old", expected(2026, True, {1, 15}, wk("2026-12-28"), day) == list(range(1, 16)) and expected(2026, True, {15}, wk("2026-12-27"), day) == list(range(1, 17)) and expected(2026, True, {15}, lambda w: [], day) == list(range(1, 16)))
    s = list(range(1999, 2027)); ok("every finished season comes round, and the newest every day", {today(root, s, dt.date(2027, 1, 1) + dt.timedelta(days=j))[0] for j in range(8)} == set(range(2018, 2026)) and today(root, s, dt.date(2027, 1, 1))[-1] == 2026)
    ok("a limit for every kind", set(LIMITS) == {"missing", "extra", "count", "team", "opponent", "snaps", "nobody", "noid", "position", "week", "club", "twice", "playoff", "bye", "column"}); print(f"{good} of {good + bad} pass"); return bad


def main():
    a = sys.argv[1:]; root = os.path.abspath(a[0]) if a and not a[0].startswith("--") else "."; opt = lambda n: a[a.index(n) + 1] if n in a else None
    if "--selftest" in a: sys.exit(1 if selftest(root) else 0)
    have = sorted(int(f[:4]) for f in os.listdir(f"{root}/data/stats") if f[:4].isdigit() and f.endswith(".json") and len(f) == 9); raw = opt("--raw"); s = opt("--seasons"); red = 0
    if raw: raw = os.path.expanduser(raw)
    for y in range(int(s[:4]), int(s[-4:]) + 1) if s else today(root, have, dt.date.today()):
        d = json.load(open(f"{root}/data/stats/{y}.json")); th = {}; k0, ex0 = alone(d, y, y == have[-1]); own = judge(1, k0) if k0 else {}
        for a in NEW:
            if y == have[-1] and a not in d["cols"]: print(f"NOTE {y}: our file has no {a} yet (written since Dec 31 2026); not compared")
        try:
            weeks = expected(y, y == have[-1], {r[0] for p in d["players"].values() for r in p["rows"]}, lambda w: fetch(y, w, None), dt.date.today())
            for w in weeks:
                q = fetch(y, w, raw)
                if len(q) > 100: th[w] = q
        except Exception as e: print(f"NOTE {y}: Sleeper didn't answer ({type(e).__name__}); not compared"); red += told(y, own, ex0); continue
        if len(th) < len(weeks): print(f"NOTE {y}: Sleeper has no list for week {', '.join(str(w) for w in weeks if w not in th)}")
        if not th: red += told(y, own, ex0); continue
        d, th, empty = trim(d, th, weeks[-2:] if y == have[-1] else [])
        for w, t in sorted(empty.items()): print(f"NOTE {y}: Sleeper lists week {w} without stats for {', '.join(sorted(t)) if len(t) < 9 else f'{len(t)} clubs'}; not compared there")
        if not th: red += told(y, own, ex0); continue      # nobody has stats there yet (Week 1, before they're in)
        gone = blind(th, y)
        if gone: print(f"FAIL {y}: Sleeper's lists have no {' and no '.join(gone)} any more, so this check can't see everything it looks for"); red += 1
        both, k, ex = compare(d, th, y); k.update(k0); ex.update(ex0); over = judge(both, k); red += bool(over); pc = lambda n: f"{100 * n / both:.2f}%" if both else "none to compare"
        print(f"{'FAIL' if over else 'ok  '} {y}, {len(th)} weeks: {both:,} player-games in both; missing {k['missing']} ({pc(k['missing'])}), extra {k['extra']} ({pc(k['extra'])}), " + ", ".join(f"{q} {n}" for q, n in k.most_common() if q not in ("missing", "extra", "nobody", "noid")) + f"; men we haven't got {k['nobody']} ({pc(k['nobody'])}), games under no Sleeper id {k['noid']} ({pc(k['noid'])})")
        if not any((x.get("stats") or {}).get("off_snp") for v in th.values() for x in v): print("     their lists have no snaps that season, so a game without a touch that we left out can't be seen there")
        men = collections.Counter(t for _, t in ex["nobody"])
        if men: print("     games of men this file hasn't got, or has under no Sleeper id (games): " + ", ".join(f"{t} {n}" for t, n in men.most_common(6)))
        for q in ([x for x in over if ex[x] and x != "nobody"] or [x for x in ("missing", "team", "opponent") if k[x]]):
            print(f"     {q}{f' {over[q]}% is over the limit' if q in over else ''}: " + "; ".join(t for _, t in sorted(ex[q], key=lambda z: -z[0])[:4 if not over else 10]))
    sys.exit(1 if red else 0)


if __name__ == "__main__": main()
