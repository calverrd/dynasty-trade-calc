#!/usr/bin/env python3
"""A trial, not part of the site (owner, Dec 24 2026: "If we can't get real news, then we'll scrap the idea."). Can a GitHub job keep up with
RotoWire's NFL feed (rotowire.com/rss, offered "for blogs and personal websites")? The feed holds only its newest few notes, so this checks it every
EVERY seconds and answers three things: does it let GitHub in, how many notes come through, and does a check ever find nothing it has seen
before (then notes may have gone by in between). Saves headline, link and time only, never the note itself.
usage: trial.py OUT.json [--url U] [--every SECONDS] [--for SECONDS] [--ids FILE]"""
import datetime as dt, json, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT, URL, EVERY, FOR = sys.argv[1], arg("--url", "https://www.rotowire.com/rss/news.php?sport=NFL"), float(arg("--every", 120)), float(arg("--for", 19500))
UA = {"User-Agent": "calverrd-dynasty-site news trial (github.com/calverrd/dynasty-trade-calc)"}
def get(u, cap=30_000_000):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45) as r: return r.status, r.read(cap)
def notes(xml):
    """[(guid, title, link, pubDate, length of the note)], newest first"""
    if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml: raise ValueError("a feed with its own entities")
    t = lambda i, k: (i.findtext(k) or "").strip()
    return [(t(i, "guid") or t(i, "link"), t(i, "title"), t(i, "link").replace(".com//", ".com/"), t(i, "pubDate"), len(t(i, "description"))) for i in ET.fromstring(xml).iter("item")]
def rwid(link): m = re.search(r"-(\d+)/?$", link); return m.group(1) if m else ""
def load():
    try: return json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError): return {"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "every": EVERY, "checks": 0, "failed": {}, "allnew": [], "size": {}, "notes": {}}
def step(D, ids, fetch=get):
    """one check; returns a line for the log"""
    D["checks"] += 1; now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    try: code, xml = fetch(URL); L = notes(xml)
    except Exception as e: k = f"{type(e).__name__} {getattr(e, 'code', '')}".strip(); D["failed"][k] = D["failed"].get(k, 0) + 1; return f"{now} no answer: {k}"
    new = [n for n in L if n[0] not in D["notes"]]; D["size"][str(len(L))] = D["size"].get(str(len(L)), 0) + 1
    if D["notes"] and L and len(new) == len(L): D["allnew"].append(now)   # nothing seen before: some may have gone by
    for g, title, link, pub, n in new: D["notes"][g] = {"t": title, "l": link, "d": pub, "n": n, "seen": now, "sid": ids.get(rwid(link), "")}
    D["last"] = now; return f"{now} {len(L)} in the feed, {len(new)} new" + "".join(f"\n    {n[1]}" for n in new)
def save(D):
    tmp = OUT + ".tmp"; os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True); open(tmp, "w", encoding="utf-8").write(json.dumps(D, ensure_ascii=False, indent=0)); os.replace(tmp, OUT)
def words(D):
    N = list(D["notes"].values()); return f"{D['checks']} checks, {sum(D['failed'].values())} unanswered {D['failed'] or ''}; {len(N)} notes, {sum(1 for x in N if x['sid'])} matched to a Sleeper player; {len(D['allnew'])} checks found nothing but new notes; notes per answer {D['size']}"
if __name__ == "__main__":
    f = arg("--ids", ""); raw = json.load(open(f, encoding="utf-8")) if f else json.loads(get("https://api.sleeper.app/v1/players/nfl")[1])
    ids = {str(p["rotowire_id"]): s for s, p in raw.items() if p.get("rotowire_id")}; print(len(ids), "players with a RotoWire number", flush=True)
    D = load(); end = time.time() + FOR
    while True:
        print(step(D, ids), flush=True); save(D)
        if D["checks"] >= 5 and not D["notes"]: print("::error::five checks and no notes: the feed doesn't answer here"); print(words(D)); sys.exit(1)
        if time.time() + EVERY > end: break
        time.sleep(EVERY)
    print(words(D))
