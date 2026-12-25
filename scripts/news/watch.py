#!/usr/bin/env python3
"""Player news for the card's News tab (owner, Dec 24-25 2026: "just nested in the player card as a news tab"; "Build the news tab"). Watches RotoWire's NFL feed (rotowire.com/rss, offered for blogs and
personal websites), which holds only its five newest notes, and saves each one's headline, time and link. Never the note itself: the tab links to RotoWire for that.

usage: watch.py OUT [--for SECONDS] [--every SECONDS] [--push] [--ids FILE]      OUT = a checkout of the branch news-data (never main: each note would rebuild the site)
  OUT/news.json          what the page reads: {"v", "since", "at" (when the newest note came), "p": {Sleeper id: {"r": his RotoWire page, "n": [[minutes since 1970, headline], ...newest first]}}}
  OUT/state.json         the notes already saved, so none is saved twice
  OUT/log/YYYY-MM.csv    every note, matched to a player or not
A trial on Dec 24 (branch news-trial): 489 checks in 16 hours, none refused; five newer notes took 21 minutes at the fastest. Numbers: NUMBERS N233."""
import csv, datetime as dt, json, os, re, subprocess, sys, time, unicodedata, urllib.request
import xml.etree.ElementTree as ET
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
URL = "https://www.rotowire.com/rss/news.php?sport=NFL"; UA = {"User-Agent": "calverrd-dynasty-site news (github.com/calverrd/dynasty-trade-calc)"}
KEEP, DAYS, SEEN, REFUSED, LONG = 10, 365, 400, 10, 160      # notes kept a player; days kept; note ids remembered; checks in a row with no answer before it stops and says so; longest headline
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
    git = lambda *a: subprocess.run(["git", "-C", out, *a], capture_output=True, text=True)
    git("add", "-A"); git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com", "commit", "-qm", f"News: {n} new")
    for k in range(3):
        r = git("push", "-q", "origin", "HEAD:news-data")
        if r.returncode == 0: return True
        time.sleep(wait * (k + 1)); git("pull", "-q", "--rebase", "origin", "news-data").returncode and git("rebase", "--abort")
    print(f"::warning::not pushed, kept for the next one: {r.stderr.strip()[:200]}", flush=True); return False


def watch(out, ids, every, last, fetch=lambda: get(URL), clock=lambda: dt.datetime.now(dt.timezone.utc), sleep=time.sleep, send=None):
    """checks the feed until `last` seconds are up. 0, or 1 when the feed hasn't answered REFUSED times running"""
    D, S = load(out, clock()); end = clock() + dt.timedelta(seconds=last); bad = 0; waiting = False
    while True:
        now = clock()
        try: L = notes(fetch()); bad = 0 if L else bad + 1; why = "no notes in it"
        except Exception as e: L = []; bad += 1; why = f"{type(e).__name__} {getattr(e, 'code', '')}".strip()
        gap = bool(S["seen"]) and bool(L) and not any(x[0] in S["seen"] for x in L); rows = add(D, S, L, ids, now)
        if gap: print(f"::warning::{iso(now)} nothing in the feed was seen before: some notes may have gone by", flush=True)
        if rows: save(out, D, S, rows); print(iso(now), *(f"\n    {r[3]}: {r[4]}{'' if r[1] else '  (no Sleeper id)'}" for r in rows), flush=True)
        if send and (rows or waiting): waiting = not send(len(rows))
        if bad >= REFUSED: print(f"::error::the news feed hasn't answered {bad} times running ({why}). The News tab keeps what it has."); return 1
        if clock() + dt.timedelta(seconds=every) > end: return 0
        sleep(every)


if __name__ == "__main__":
    OUT = sys.argv[1]; f = arg("--ids", ""); raw = json.load(open(f, encoding="utf-8")) if f else json.loads(get("https://api.sleeper.app/v1/players/nfl"))
    IDS = {str(p["rotowire_id"]): s for s, p in raw.items() if p.get("rotowire_id")}; print(len(IDS), "players with a RotoWire number", flush=True)
    if len(IDS) < 1000: sys.exit("::error::Sleeper's player list has too few RotoWire numbers to match notes by")
    sys.exit(watch(OUT, IDS, float(arg("--every", 150)), float(arg("--for", 19500)), send=(lambda n: push(OUT, n)) if "--push" in sys.argv else None))
