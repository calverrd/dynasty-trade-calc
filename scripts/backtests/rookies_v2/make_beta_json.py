"""data/rookies-beta.json for the Rookies 2.0 Beta tab (rookies-beta.html), from <pos>_odds.csv, <pos>_current.csv and summary.json. python3 make_beta_json.py [repo root]

At each position the numbers come from the model summary.json says to show: the new one, or the live rookie model converted to the same target (PLAN.md's rule). Odds and points are rounded down, as on the Prospects 2.0 Beta tab, and
the tiers are cut on the numbers shown. The 2024 class is left out: it stays shut until January's own tests are done. A rookie the converted model can't score (0-1 games) has no odds, only his draft-day number.
"""
import json, math, os, sys
import pandas as pd
import forms as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", "..", "..")); SUM = json.load(open(os.path.join(HERE, "summary.json"))); TIERS = [("A", 50), ("B", 25), ("C", 10), ("D", 0)]      # the live rookie page's cuts (NUMBERS.md N27)
FIELDS = ["n", "yr", "pk", "rd", "k", "g", "hu", "be", "pg", "h", "s", "t", "c", "nx", "dd", "tier", "v", "y", "b", "bs", "bsy", "sn", "hs"]
dn = lambda x, p=1: None if x is None or pd.isna(x) else math.floor(float(x) * 10 ** p + 1e-6) / 10 ** p
out = {"version": "rookies-2.0-beta 2026-12-22", "season": 2026, "through": int(pd.read_csv(os.path.join(HERE, "wr_weeks.csv")).query("yr == 2026").week.max()), "held": [2024], "pos": {}}
for pos, S in F.SPEC.items():
    h, s, top, m = S["head"], S["second"], S["rungs"][3], "new" if SUM[pos]["shows"] == "new" else "live"; past, now = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")), pd.read_csv(os.path.join(HERE, f"{pos.lower()}_current.csv")); rows = []
    top = {"WR": 16, "RB": 16, "TE": 14, "QB": 24}[pos]
    for D in (now, past):
        for r in D.sort_values(["yr", "pick"], ascending=[False, True]).to_dict("records"):
            old = r["yr"] < 2024; o = dn(r[f"{m}{h}"]); nx = r["next" if m == "new" else "livenext"]; tier = None if o is None else next(n for n, c in TIERS if o >= c)
            v = [dn(r.get(f"{m}_g{k}"), 1 if r["yr"] == 2026 else 0) for k in range(4, 16)]; v += [o if r["yr"] == 2026 else dn(o, 0)] if r["yr"] < 2026 else []; v = [None if x is None else int(x) if x == int(x) else x for x in v]
            while v and v[-1] is None: v.pop()
            rows.append([r["name"], int(r["yr"]), int(r["pick"]), int(r["rd"]), int(r["team_games"]) if r["yr"] == 2026 else None, int(r["games"]), int(r["hurt"]), int(r["benched"]), dn(r["ppg"]) if r["games"] else None, o, None if o is None else max(dn(r[f"{m}{s}"]), o), None if o is None else min(dn(r[f"{m}{top}"]), o),
                         max(dn(r["career"]), o or 0), None if o is None else min(dn(nx), o), dn(r["draft_day"]), tier, v, [dn(r["y1"])] + [dn(r["y2"]), dn(r["y3"])] if old else [dn(r["y1"])] if r["yr"] == 2025 else [], dn(r["hit"]) if old else None, dn(r["best_any"]) if old and r["best_any"] > 0 else None, int(r["best_yr"]) if old and r["best_any"] > 0 else None, int(r["seasons"]) if old else None, int(r["hits"]) if old else None])
    L = [dict(zip(FIELDS, x)) for x in rows]; T = []; q = [x for x in L if x["yr"] < 2024 and x["g"] >= 2 and x["h"] is not None and x["yr"] >= (S["first"] if m == "live" else 2011)]; ge = lambda x, k: x is not None and x >= k - 1e-9
    for n, c in TIERS:
        g = [x for x in q if x["tier"] == n]; T.append(dict(tier=n, n=len(g), said=dn(sum(x["h"] for x in g) / len(g)) if g else None, hit=[sum(ge(x["b"], k) for x in g) for k in S["rungs"]], any=[sum(ge(x["bs"], k) for x in g) for k in S["rungs"]], now={str(y): sum(x["yr"] == y and x["tier"] == n for x in L) for y in (2026, 2025)}))
    Z = SUM[pos]; out["pos"][pos] = dict(marks=S["rungs"], head=h, second=s, top=top, tiers=[dict(name=n, min=c, max=([101] + [x[1] for x in TIERS])[i]) for i, (n, c) in enumerate(TIERS)], shows=m, verdict=Z["verdict"], fields=FIELDS, rows=rows, matrix=T, grade=dict(classes=[2011, 2023], n=Z["n"], hits=Z["hits"], auc=Z["auc"], better=Z["test"]["better"], of=Z["test"]["classes"], tops={a: next(dict(n=t["n"], hit=t["hit"]) for t in Z["tiers"] if t["model"] == b and t["tier"] == "A") for a, b in (("new", "new"), ("live", "R"))}))
p = os.path.join(ROOT, "data", "rookies-beta.json"); json.dump(out, open(p, "w"), separators=(",", ":"), ensure_ascii=False); print("wrote", p, os.path.getsize(p) // 1024, "KB", {k: (v["shows"], len(v["rows"]), [t["n"] for t in v["matrix"]]) for k, v in out["pos"].items()})
