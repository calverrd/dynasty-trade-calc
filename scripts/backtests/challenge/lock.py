#!/usr/bin/env python3
"""The challenge's locked files (PLAN.md): what Prospects 2.0 and Rookies 2.0 said, on a date, about classes whose results aren't in, and what their rivals said. No result is read: only the name, class, pick, odds and projected points are copied.
usage: python3 lock.py SITE DATE               locked_DATE.csv. A class already locked on real picks is never written again, so the file of draft night holds the class of 2027 alone, and only once that draft is whole
       python3 lock.py --adp CLASS FILE DATE   adp_DATE.csv: rookie-draft ADP of a class the lock had none for. FILE: shaped like data/rookie-adp.json (the class of 2027: that file, on June 1 2027)
       python3 lock.py --check                 the files still have the hashes they were locked with
names.csv (class,pos,name,other,is): what a person has looked up when a name stops one of these files. "same": two spellings of one man; "two": two men who look alike; "off": a drafted man the page leaves out on purpose, and other says why"""
import csv, hashlib, json, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); POS = ("QB", "RB", "WR", "TE"); CLASSES = {"prospects": (2025, 2026, 2027), "rookies": (2025, 2026)}; ADP_DAYS = {2027: ("2027-06-01", "2027-06-07")}; sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def key(s):
    """a name without accents, dots, capitals or a Jr. at its end"""
    w = "".join(c if c.isalnum() else " " if c in " -" else "" for c in unicodedata.normalize("NFKD", str(s).lower())).split()
    while len(w) > 1 and w[-1] in ("jr", "sr", "ii", "iii", "iv", "v"): w.pop()
    return "".join(w)


def looked_up(word, here=HERE):
    """names.csv's pairs of that word, both ways round: (class, pos or "", name, other)"""
    f = os.path.join(here, "names.csv")
    if not os.path.exists(f): return set()
    R = list(csv.DictReader(open(f))); assert all(r["is"] in ("same", "two", "off") and r["name"] and r["other"] and (r["is"] != "off" or r["pos"] in POS) for r in R), "names.csv: class,pos,name,other,is, and is says same, two or off (off needs his position)"
    return {(int(r["class"]), *q) for r in R if r["is"] == word for q in ((key(r["name"]), key(r["other"])), (key(r["other"]), key(r["name"])))}


def left_out(here=HERE):
    """names.csv's men the page leaves out on purpose: {(class, pos, key): why}"""
    f = os.path.join(here, "names.csv"); return {(int(r["class"]), r["pos"], key(r["name"])): r["other"] for r in csv.DictReader(open(f)) if r["is"] == "off"} if looked_up("off", here) else {}


def listed(here=HERE):
    """every locked file, oldest first; stops when one isn't what it was"""
    L = [l.split() for l in open(os.path.join(here, "locked.sha256")).read().splitlines() if l.strip()]; bad = [f for h, f in L if not os.path.exists(os.path.join(here, f)) or sha(os.path.join(here, f)) != h]
    if bad: sys.exit("changed since they were locked: " + ", ".join(bad))
    return [f for _, f in L]


def put(name, head, rows, here=HERE):
    out = os.path.join(here, name); assert not os.path.exists(out), f"{name} is locked already"
    with open(out, "w", newline="") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    with open(os.path.join(here, "locked.sha256"), "a") as f: f.write(f"{sha(out)}  {name}\n")


def whole(site, c):
    """is that class's NFL draft all in? Classes up to 2026 are"""
    if c <= 2026: return True
    try: d = json.load(open(os.path.join(site, "draft_latest.json")))
    except (OSError, ValueError): return False
    return int(d.get("season") or 0) == c and bool(d["whole"] if "whole" in d else any((v or {}).get("rd", 0) >= 7 for v in (d.get("picks") or {}).values()))


def put_in(site, c, rows, here=HERE):
    """(Fable, Jan 1 2027) the draft being whole doesn't say the page has it: December's expected picks would have been locked as real ones. Every man of that class has to stand in the page's file as the draft's own list has him: his round filled in, his name and position at that pick. And every quarterback, back, receiver and tight end on that list has to be on the page: a position whose model failed that night still holds its morning file (Fable, check 27)"""
    if c <= 2026: return
    at = {v["pick"]: k for k, v in json.load(open(os.path.join(site, "draft_latest.json")))["picks"].items()}; same = looked_up("same", here); bad = []
    for p, n, pick, rd in rows:
        who, _, pos = at.get(pick, "nobody|").partition("|")
        if rd is None or pos != p or key(who) != key(n) and (c, key(n), key(who)) not in same: bad.append(f"{n} {p} at {pick} (the draft's list: {who} {pos})")
    if bad: sys.exit(f"the page's file doesn't have the draft's picks yet for {len(bad)} of {len(rows)} men of {c}: {'; '.join(bad[:4])}. Run the refresh job first; if it is a spelling, add it to names.csv as the same man")
    off = left_out(here); have = {r[2] for r in rows}; gone = [(w, pos, pick) for pick, k in sorted(at.items()) for w, _, pos in [k.partition("|")] if pos in POS and pick not in have]; known = [g for g in gone if (c, g[1], key(g[0])) in off]; gone = [g for g in gone if g not in known]
    if gone: sys.exit(f"{len(gone)} drafted men of {c} aren't on the page: {'; '.join(f'{w} {pos} at {pick}' for w, pos, pick in gone[:6])}. Did every model run that night? If the page leaves one out on purpose, say so in names.csv (is: off)")
    if known: print(f"drafted in {c}, and the page leaves them out on purpose: {', '.join(g[0] for g in known)}")


def lock(site, day, here=HERE):
    done = set()
    if os.path.exists(os.path.join(here, "locked.sha256")):
        for f in listed(here):
            if f.startswith("locked_"): done |= {(r["model"], int(r["class"]), r["pick_is"]) for r in csv.DictReader(open(os.path.join(here, f)))}
    P, R, A = (json.load(open(os.path.join(site, "data", f))) for f in ("prospects-beta.json", "rookies-beta.json", "rookie-adp.json")); rows = []
    adp = {(c, k, n): x for c, v in A["classes"].items() if int(c) not in ADP_DAYS for k in ("one", "sf", "oneqb") if k in v for n, _, x, *_ in v[k]["p"]}      # a class whose ADP has its own day gets it then: on draft night the site's file may hold three drafts of it (Fable, check 27)
    for what, D in (("prospects", P), ("rookies", R)):
        assert D["held"] in ([2024], [])          # the class of 2024 has its own locked files and its own exam in January
        for c in CLASSES[what]:
            if whole(site, c) and (what, c, "real") not in done: put_in(site, c, [(p, r[0], r[2], r[3]) for p in POS for r in D["pos"][p]["rows"] if r[1] == c], here)
        for p in POS:
            d = D["pos"][p]; i = {k: j for j, k in enumerate(d["fields"])}; odds = i["b6" if what == "prospects" else "m"]; pts = i["pb" if what == "prospects" else "p"]
            for r in d["rows"]:
                if r[1] not in CLASSES[what]: continue
                real = "real" if whole(site, r[1]) else "expected"
                if (what, r[1], "real") in done or (what, r[1], real) in done: continue
                assert len(r[odds]) == 6; rows.append([what, r[1], p, r[0], r[2], real] + r[odds] + [r[pts]] + ([r[i["pl"]], r[i["pi"]]] if what == "prospects" else ["", ""]) + [adp.get((str(r[1]), "sf", r[0]), ""), adp.get((str(r[1]), "oneqb", r[0]), adp.get((str(r[1]), "one", r[0]), ""))])
    if not rows: sys.exit("nothing to lock: every class is locked on its real picks, or that draft isn't whole yet")
    rows.sort(key=lambda r: (r[0], r[1], r[2], r[4] if r[4] is not None else 999, r[3])); put(f"locked_{day}.csv", ["model", "class", "pos", "name", "pick", "pick_is"] + [f"mark{j}" for j in range(1, 7)] + ["points", "plays", "points_if_he_plays", "adp_superflex", "adp_one_qb"], rows, here)
    n = {}; [n.__setitem__((r[0], r[1]), n.get((r[0], r[1]), 0) + 1) for r in rows]; print(f"locked_{day}.csv", len(rows), "lines:", ", ".join(f"{a} {b} {c}" for (a, b), c in sorted(n.items()))); return rows


def adp(c, path, day, here=HERE):
    assert c in ADP_DAYS, f"no day was named for the ADP of {c}"; d = json.load(open(path)); v = d["classes"][str(c)]; L = {}; who = {}; a, b = ADP_DAYS[c]; assert a <= str(d.get("built"))[:10] <= b, f"the ADP of {c} is the one of {a} (up to {b} if the job was late), and this file was built {str(d.get('built'))[:10]}"
    for f in listed(here):
        if f.startswith(("adp_", "locked_")): assert not any(r["class"] == str(c) and (r["adp_one_qb"] or r["adp_superflex"]) for r in csv.DictReader(open(os.path.join(here, f)))), f"{c} has its ADP already ({f})"
        if f.startswith("locked_"): [who.__setitem__((r["pos"], key(r["name"])), r["name"]) for r in csv.DictReader(open(os.path.join(here, f))) if r["class"] == str(c)]
    for k, j in (("oneqb", 0), ("sf", 1)):
        for n, p, x, *_ in v.get(k, {"p": []})["p"]:
            if (p, key(n)) in who: L.setdefault((p, who[p, key(n)]), ["", ""])[j] = x
    left = [f"{n} {x}" for n, p, x, *_ in v["oneqb"]["p"] if (p, key(n)) not in who]; put(f"adp_{day}.csv", ["class", "pos", "name", "adp_one_qb", "adp_superflex", "drafts_one_qb", "drafts_superflex"], [[c, *k, *x, v["oneqb"]["n"], v["sf"]["n"]] for k, x in sorted(L.items())], here)
    print(f"adp_{day}.csv: {len(L)} of {len(who)} locked men of {c}; {v['oneqb']['n']} one-quarterback drafts, {v['sf']['n']} superflex. In the drafts and not in the lock: {', '.join(left) or 'nobody'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--check"]: listed(); print("every locked file is as it was")
    elif a[:1] == ["--adp"] and len(a) == 4: adp(int(a[1]), a[2], a[3])
    elif len(a) == 2 and not a[0].startswith("-"): lock(*a)
    else: sys.exit(__doc__)
