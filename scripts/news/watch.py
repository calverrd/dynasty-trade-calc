#!/usr/bin/env python3
"""Player news for the card's News tab (owner, Dec 24-25 2026: "just nested in the player card as a news tab"; "Build the news tab"). Watches RotoWire's NFL feed (rotowire.com/rss, offered for blogs and
personal websites), which holds only its five newest notes, and saves each one's headline, time and link. Never the note itself: the tab links to RotoWire for that.

One look, and it ends, in seconds, unless notes are coming fast: with BUSY or more new ones it stays, looking every EVERY seconds, until QUIET seconds have passed with none (LAST at the most).
usage: watch.py OUT [--push] [--ids FILE]      OUT = a checkout of the branch news-data (never main: each note would rebuild the site)
  OUT/news.json          what the page reads: {"v", "since", "at" (when the newest note came), "p": {Sleeper id: {"r": his RotoWire page, "n": [[minutes since 1970, headline], ...newest first]}}}
  OUT/state.json         the notes already saved, so none is saved twice; OUT/ids.json = RotoWire's numbers for Sleeper's players, asked for once a day
  OUT/log/YYYY-MM.csv    every note, matched to a player or not
A trial on Dec 24 (branch news-trial): 489 checks in 16 hours, none refused; five newer notes took 21 minutes at the fastest. Numbers: NUMBERS N233."""
import csv, datetime as dt, json, os, re, subprocess, sys, time, unicodedata, urllib.request
import xml.etree.ElementTree as ET
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
URL = "https://www.rotowire.com/rss/news.php?sport=NFL"; UA = {"User-Agent": "calverrd-dynasty-site news (github.com/calverrd/dynasty-trade-calc)"}
KEEP, DAYS, SEEN, LONG = 10, 365, 400, 160      # notes kept a player; days kept; note ids remembered; longest headline
BUSY, EVERY, QUIET, LAST, TRIES, SILENT = 3, 150, 900, 7200, 3, 3      # when to stay and for how long (above); looks in a row with no answer before it leaves; days without news before a feed that doesn't answer turns the run red, once a day
PAGE = re.compile(r"^https?://(?:www\.)?rotowire\.com/+football/player/([A-Za-z0-9.'-]{1,80}-(\d{1,9}))/?$"); ZONE = {"PST": -8, "PDT": -7, "EST": -5, "EDT": -4, "UTC": 0, "GMT": 0}
EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc); mins = lambda t: int((t - EPOCH).total_seconds() // 60); iso = lambda t: t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def get(u, cap=30_000_000):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45) as r: return r.read(cap)


def clean(s): return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c)[0] != "C" or c in "\n\t")).strip()[:LONG]


def notes(xml):
    """[(id, name, headline, RotoWire page, RotoWire id, time as printed)], newest first. One with no player page or no headline is left out"""
    if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml: raise ValueError("a feed with its own entities")
    out = []
    for i in ET.fromstring(xml).iter("item"):
        t = lambda k: (i.findtext(k) or "").strip()
        m, (name, _, head) = PAGE.match(t("link")), clean(t("title")).partition(": ")
        if m and head: out.append((clean(t("guid") or f"{m.group(2)} {t('pubDate')}"), name, head, m.group(1), m.group(2), t("pubDate")))
    return out


def when(pub, now):
    """the time a note was posted; the time it was seen if the feed's can't be read, is ahead of the clock or is over two days old"""
    m = re.match(r"^\w{3}, (\d{1,2} \w{3} \d{4} \d{1,2}:\d\d:\d\d(?: [AP]M)?) ([A-Z]{3}|[+-]\d{4})$", pub)
    try:
        z = ZONE[m.group(2)] if m.group(2) in ZONE else int(m.group(2)[:3]); t = dt.datetime.strptime(m.group(1), "%d %b %Y %I:%M:%S %p" if m.group(1).endswith("M") else "%d %b %Y %H:%M:%S").replace(tzinfo=dt.timezone(dt.timedelta(hours=z)))
    except (AttributeError, KeyError, ValueError): return now
    return t if now - dt.timedelta(days=2) <= t <= now + dt.timedelta(minutes=10) else now


def add(D, S, L, ids, now):
    """puts the notes of one check into D (news.json) and S (state.json); returns the new ones as log rows, oldest first"""
    rows = []
    for g, name, head, page, rw, pub in reversed(L):
        if g in S["seen"]: continue
        t = when(pub, now); sid = ids.get(rw, ""); S["seen"].append(g); rows.append([iso(t), sid, rw, name, head, g])
        if sid: p = D["p"].setdefault(sid, {"r": page, "n": []}); p["r"] = page; p["n"] = sorted([[mins(t), head]] + [x for x in p["n"] if x != [mins(t), head]], key=lambda x: -x[0])[:KEEP]
        D["at"] = max(D["at"], iso(t))
    if rows:
        S["seen"] = S["seen"][-SEEN:]; old = mins(now - dt.timedelta(days=DAYS))
        for sid in list(D["p"]):
            D["p"][sid]["n"] = [x for x in D["p"][sid]["n"] if x[0] >= old]
            if not D["p"][sid]["n"]: del D["p"][sid]
    return rows


def load(out, now):
    def j(f, d):
        try: return json.load(open(os.path.join(out, f), encoding="utf-8"))
        except FileNotFoundError: return d
    return j("news.json", {"v": 1, "since": now.strftime("%Y-%m-%d"), "at": "", "p": {}}), j("state.json", {"seen": []})


def save(out, D, S, rows):
    os.makedirs(os.path.join(out, "log"), exist_ok=True)
    for f, d in (("news.json", D), ("state.json", S)):
        p = os.path.join(out, f)
        with open(p + ".tmp", "w", encoding="utf-8") as h: h.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
        os.replace(p + ".tmp", p)
    for r in rows:
        p = os.path.join(out, "log", f"{r[0][:7]}.csv"); new = not os.path.exists(p)
        with open(p, "a", newline="", encoding="utf-8") as f: w = csv.writer(f); new and w.writerow(["time", "sleeper", "rotowire", "player", "headline", "id"]); w.writerow(r)


def push(out, n, wait=5):
    """commits and pushes to news-data. A push that fails leaves the commit for the next one: the watch goes on"""
    git = lambda *a: subprocess.run(["git", "-C", out, "-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com", *a], capture_output=True, text=True)      # the name on every step: catching up after a refused push makes commits too, and GitHub's machine has none of its own
    git("add", "-A"); git("commit", "-qm", f"News: {n} new")
    for k in range(3):
        r = git("push", "-q", "origin", "HEAD:news-data")
        if r.returncode == 0: return True
        time.sleep(wait * (k + 1)); git("pull", "-q", "--rebase", "origin", "news-data").returncode and git("rebase", "--abort")
    print(f"::warning::not pushed, kept for the next one: {r.stderr.strip()[:200]}", flush=True); return False


def watch(out, ids, fetch=lambda: get(URL), clock=lambda: dt.datetime.now(dt.timezone.utc), sleep=time.sleep, send=None, due=False):
    """one look, longer when it's busy. due: something else is waiting to be saved (the day's player list), so the first look sends even with nothing new. 0; or 1 when notes couldn't be pushed, or the feed has been silent for days (said once a day)"""
    D, S = load(out, clock()); start = new = clock(); bad = 0; waiting = due and bool(send); first = True
    while True:
        now = clock()
        try: L = notes(fetch()); why = "no notes in it"
        except Exception as e: L = []; why = f"{type(e).__name__} {getattr(e, 'code', '')}".strip()
        gap = bool(S["seen"]) and bool(L) and not any(x[0] in S["seen"] for x in L); rows = add(D, S, L, ids, now)
        if gap: print(f"::warning::{iso(now)} nothing in the feed was seen before: some notes may have gone by", flush=True)
        if rows: new = now; save(out, D, S, rows); print(iso(now), *(f"\n    {r[3]}: {r[4]}{'' if r[1] else '  (no Sleeper id)'}" for r in rows), flush=True)
        if send and (rows or waiting): waiting = not send(len(rows))
        if not L:
            bad += 1
            if bad < TRIES: sleep(20); continue
            print(f"::warning::the news feed didn't answer ({why}). The News tab keeps what it has.", flush=True); day = now.strftime("%Y-%m-%d")
            if D["at"] < iso(now - dt.timedelta(days=SILENT)) and S.get("told") != day:
                S["told"] = day; save(out, D, S, []); send and send(0); print(f"::error::no news since {D['at'] or 'the start'}, and the feed doesn't answer"); return 1
            break
        bad = 0
        if (first and len(rows) < BUSY) or (now - new).total_seconds() >= QUIET or (now - start).total_seconds() >= LAST: break
        first = False; sleep(EVERY)
    if waiting: print("::error::the last notes couldn't be saved to news-data. The next look picks up the five newest"); return 1
    return 0


def listed(out):
    """the day the player list on file is from"""
    try: return json.load(open(os.path.join(out, "ids.json"), encoding="utf-8"))["day"]
    except (FileNotFoundError, ValueError, KeyError): return ""


def players(out, now, fetch=lambda: json.loads(get("https://api.sleeper.app/v1/players/nfl"))):
    """{RotoWire number: Sleeper id}, from Sleeper once a day; yesterday's if Sleeper doesn't answer"""
    p = os.path.join(out, "ids.json"); day = now.strftime("%Y-%m-%d")
    try: old = json.load(open(p, encoding="utf-8"))
    except (FileNotFoundError, ValueError): old = {"day": "", "ids": {}}
    if old["day"] == day: return old["ids"]
    try:
        new = {str(x["rotowire_id"]): s for s, x in fetch().items() if x.get("rotowire_id")}
        if len(new) < 1000: raise ValueError(f"only {len(new)} players")
    except Exception as e:
        if not old["ids"]: raise
        print(f"::warning::Sleeper's player list didn't come ({type(e).__name__}); using {old['day']}'s", flush=True); return old["ids"]
    with open(p, "w", encoding="utf-8") as h: h.write(json.dumps({"day": day, "ids": dict(sorted(new.items(), key=lambda x: int(x[0])))}, separators=(",", ":"), indent=None).replace(",", ",\n"))
    return new


if __name__ == "__main__":
    # (Dec 29, Gemini) a new day's player list is saved to news-data by the first look, news or not. Left for the next note, a quiet day fetched all of Sleeper's players on every look
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); f = arg("--ids", ""); was = listed(OUT); IDS = json.load(open(f, encoding="utf-8")) if f else players(OUT, dt.datetime.now(dt.timezone.utc))
    sys.exit(watch(OUT, IDS, send=(lambda n: push(OUT, n)) if "--push" in sys.argv else None, due=listed(OUT) != was))
