#!/usr/bin/env python3
"""The challenge's locked files (PLAN.md): what Prospects 2.0 and Rookies 2.0 said, on a date, about classes whose results aren't in, and what their rivals said. No result is read: only the name, class, pick, odds and projected points are copied.
usage: python3 lock.py SITE DATE               locked_DATE.csv. A class already locked on real picks is never written again, so the file of draft night holds the class of 2027 alone, and only once that draft is whole
       python3 lock.py --adp CLASS FILE DATE   adp_DATE.csv: rookie-draft ADP of a class the lock had none for. FILE: shaped like data/rookie-adp.json (the class of 2027: that file, on June 1 2027)
       python3 lock.py --check                 the files still have the hashes they were locked with"""
import csv, hashlib, json, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); POS = ("QB", "RB", "WR", "TE"); CLASSES = {"prospects": (2025, 2026, 2027), "rookies": (2025, 2026)}; sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def key(s):
    """a name without accents, dots, capitals or a Jr. at its end"""
    w = "".join(c if c.isalnum() else " " if c in " -" else "" for c in unicodedata.normalize("NFKD", str(s).lower())).split()
    while len(w) > 1 and w[-1] in ("jr", "sr", "ii", "iii", "iv", "v"): w.pop()
    return "".join(w)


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


def lock(site, day, here=HERE):
    done = set()
    if os.path.exists(os.path.join(here, "locked.sha256")):
        for f in listed(here):
            if f.startswith("locked_"): done |= {(r["model"], int(r["class"]), r["pick_is"]) for r in csv.DictReader(open(os.path.join(here, f)))}
    P, R, A = (json.load(open(os.path.join(site, "data", f))) for f in ("prospects-beta.json", "rookies-beta.json", "rookie-adp.json")); rows = []
    adp = {(c, k, n): x for c, v in A["classes"].items() for k in ("one", "sf", "oneqb") if k in v for n, _, x, *_ in v[k]["p"]}
    for what, D in (("prospects", P), ("rookies", R)):
        assert D["held"] in ([2024], [])          # the class of 2024 has its own locked files and its own exam in January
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
    v = json.load(open(path))["classes"][str(c)]; L = {}; who = {}
    for f in listed(here):
        if f.startswith("adp_"): assert str(c) not in {r["class"] for r in csv.DictReader(open(os.path.join(here, f)))}, f"{c} has its ADP already ({f})"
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
