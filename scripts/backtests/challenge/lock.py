#!/usr/bin/env python3
"""The challenge's locked picks (PLAN.md): what Prospects 2.0 and Rookies 2.0 said, on a date, about classes whose results aren't in. No result is read: only the name, class, pick, odds and projected points are copied.
usage: python3 lock.py SITE DATE   writes locked_DATE.csv and its sha256        python3 lock.py --check   the files still have the hashes they were locked with"""
import csv, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); POS = ("QB", "RB", "WR", "TE"); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
if sys.argv[1] == "--check":
    bad = [l for l in open(os.path.join(HERE, "locked.sha256")).read().splitlines() if sha(os.path.join(HERE, l.split()[1])) != l.split()[0]]; print("changed since they were locked: " + ", ".join(bad) if bad else "every locked file is as it was"); sys.exit(bool(bad))
site, day = sys.argv[1:]; name = f"locked_{day}.csv"; out = os.path.join(HERE, name); assert not os.path.exists(out), f"{name} is locked already"
P, R, A = (json.load(open(os.path.join(site, "data", f))) for f in ("prospects-beta.json", "rookies-beta.json", "rookie-adp.json")); rows = []
adp = {(c, k, n): x for c, v in A["classes"].items() for k in ("one", "sf", "oneqb") if k in v for n, _, x, *_ in v[k]["p"]}
for what, D in (("prospects", P), ("rookies", R)):
    assert D["held"] == [2024]          # the class of 2024 has its own locked files and its own exam in January
    for p in POS:
        d = D["pos"][p]; i = {k: j for j, k in enumerate(d["fields"])}; odds = i["b6" if what == "prospects" else "m"]; pts = i["pb" if what == "prospects" else "p"]
        for r in d["rows"]:
            if r[1] >= 2025: assert len(r[odds]) == 6; rows.append([what, r[1], p, r[0], r[2], "real" if r[1] <= 2026 else "expected"] + r[odds] + [r[pts]] + ([r[i["pl"]], r[i["pi"]]] if what == "prospects" else ["", ""]) + [adp.get((str(r[1]), "sf", r[0]), ""), adp.get((str(r[1]), "oneqb", r[0]), adp.get((str(r[1]), "one", r[0]), ""))])
rows.sort(key=lambda r: (r[0], r[1], r[2], r[4] if r[4] is not None else 999, r[3]))
with open(out, "w", newline="") as f: w = csv.writer(f); w.writerow(["model", "class", "pos", "name", "pick", "pick_is"] + [f"mark{j}" for j in range(1, 7)] + ["points", "plays", "points_if_he_plays", "adp_superflex", "adp_one_qb"]); w.writerows(rows)
with open(os.path.join(HERE, "locked.sha256"), "a") as f: f.write(f"{sha(out)}  {name}\n")
n = {}; [n.__setitem__((r[0], r[1]), n.get((r[0], r[1]), 0) + 1) for r in rows]; print(name, len(rows), "lines:", ", ".join(f"{a} {b} {c}" for (a, b), c in sorted(n.items()))); print("with a superflex ADP", sum(r[-2] != "" for r in rows), "one-quarterback", sum(r[-1] != "" for r in rows))
