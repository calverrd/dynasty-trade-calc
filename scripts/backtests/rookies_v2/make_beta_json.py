"""data/rookies-beta.json for the Rookies 2.0 Beta tab (rookies-beta.html). python3 make_beta_json.py

Since Dec 28 2026 (owner; PLAN.md, Amendments 6 and 7) the tab's odds are over Years 2-4: the chance his best two of those seasons, averaged, reach each mark (QB: his best one). From <pos>_ahead.csv (past classes, each by fits that never saw it),
<pos>_current.csv (last season's and this season's) and ahead.json (how they did). The Years 1-3 odds it showed before are still built (grade.py, current.py) and stay in the lab's files.
Odds and points are rounded down, and the tiers are cut on the numbers shown. The 2024 class is left out: it stays shut until January's own tests are done. Nothing here is settled by a rookie year, so an open chance never reads 100.
Every drafted rookie has odds from the draft on (dd). They move after each game, from the game ahead.json says (start: Week 1; QB his 4th): until then v holds the draft-day number.
v: after his team's games 1-15, then the season's end (QB: his 16th game stands there until the end). k is a rookie's own count of team games. A quarterback's points a game are the games he threw or ran in; os is games on the field without a stat.
y: his seasons so far, Year 1 first (Years 2-4 decide b). b: the result, classes with a finished Year 4 only. rk, of: his place in his class at the position, by the projection p (the middle of his odds). m, a: his odds at each mark, over Years 2-4 and at any point of his career.
The career number (c, a) is career.py's, from 4 games played on (N173), never below the odds over Years 2-4; w18 is his rookie points a game with Week 18 in, only where that is what makes his career season.
"high" is how past rookies at 90% or more at the end of the rookie year did, all four positions together; "bands" what the main odds said and what happened, from the first game on, all positions together (ahead.py; the six marks together are in ahead.txt).
"""
import json, math, os
import pandas as pd
import forms as F, refresh
from nextup import LEARN, future
from season import NOW
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); TIERS = [("A", 50), ("B", 25), ("C", 10), ("D", 0)]      # the live rookie page's cuts (NUMBERS.md N27)
FIELDS = ["n", "yr", "pk", "rd", "k", "g", "os", "hu", "be", "pg", "h", "s", "t", "c", "dd", "tier", "v", "y", "b", "bs", "bsy", "sn", "hs", "w18", "p", "rk", "of", "m", "a"]; CAREER_FROM, HIGH = 4, 90; high = []; AH, LAD = (json.load(open(os.path.join(HERE, f"{n}.json"))) for n in ("ahead", "ladder"))
dn = lambda x, p=1: None if x is None or pd.isna(x) else math.floor(float(x) * 10 ** p + 1e-6) / 10 ** p; ge = lambda x, k: x is not None and x >= k - 1e-9
out = {"version": "rookies-2.0-beta 2026-12-28", "season": NOW, "through": json.load(open(refresh.STAMP))["week"], "held": [2024], "pos": {}}
for pos, S in F.SPEC.items():
    f = lambda n: pd.read_csv(os.path.join(HERE, f"{pos.lower()}_{n}.csv")); h, s = S["head"], S["second"]; top = {"WR": 16, "RB": 16, "TE": 14, "QB": 24}[pos]; now, past = f("current"), f("odds"); l1 = f("rookies").set_index(["yr", "pick"]).l1.to_dict(); start = AH["start"][pos]; one = S["kind"] == "one"
    A = f("ahead").drop(columns="name").rename(columns={f"e_{g}": f"y24_{g}" for g in S["rungs"]} | {f"{k}_{h}": f"y24_g{k}" for k in range(1, 17)} | {f"d_{h}": "y24_d", "proj": "y24_proj"}); past = past.merge(A, on=["yr", "pick"], validate="1:1").merge(f("ladder")[["yr", "pick"] + [f"c{g}" for g in S["rungs"]]], on=["yr", "pick"], validate="1:1"); past["real"] = future(pos, past)[1]
    Y4 = pd.read_csv(os.path.join(HERE, "year4.csv")); y4 = Y4[Y4.pos == pos].set_index(["yr", "pick"]).y4.to_dict()
    wk = f("weeks"); last = wk[wk.yr == NOW].week.max(); assert last == min(out["through"], 18 if one else 17), f"{pos}: the week file stops at week {last}"; wk = wk.groupby(["yr", "pick", "box"]).pts.agg(["size", "sum"]).to_dict("index"); ppg = lambda r: (lambda q: q["sum"] / q["size"])(wk[(r["yr"], r["pick"], "P")])      # points in the games that count, over those games
    done = lambda r: pd.notna(r["y1"]); over = bool(now[now.yr == NOW].y1.notna().all()); rows = []      # over: this season's class has finished the rookie year
    for D in (now, past):
        place = D.sort_values(["y24_proj"] + [f"y24_{g}" for g in S["rungs"]], ascending=False).groupby("yr").cumcount() + 1; D["rk"], D["of"] = place, D.groupby("yr").pick.transform("size")
        for r in D.sort_values(["yr", "pick"], ascending=[False, True]).to_dict("records"):
            key = (r["yr"], r["pick"]); f1 = l1[key]; old = r["yr"] <= LEARN; three = r["yr"] < 2024; up = lambda x, ok=False: x if x is None or ok else min(x, 99.9); ever = lambda x, g: up(x, f1 >= g - 1e-9 or (done(r) and r["y1"] >= g * (1 if one else 2) - 1e-9))      # 100 is for what's done
            M = [up(dn(r[f"y24_{g}"])) for g in S["rungs"]]; o = M[S["rungs"].index(h)]; dd = up(dn(r["y24_d"])); q1 = 1 if r["yr"] == NOW else 0; end = done(r); played = 0 if end else int(r["team_games"])
            if not end and played < start: M, o, r["y24_proj"] = [up(dn(r[f"y24_d{g}"])) for g in S["rungs"]], dd, r["y24_dproj"]      # not moving yet: his draft-day odds
            v = [up(dn(r["y24_d"] if k < start else r.get(f"y24_g{k}"), q1)) for k in range(1, 17) if end or k <= played]; v = v[:15] + [dn(o, q1)] if end else v; v = [int(x) if x == int(x) else x for x in v]
            ca = None if r["games"] < CAREER_FROM else [max(ever(dn(r[f"c{g}"]), g), M[i]) if LAD[pos]["career_ok"][i] else None for i, g in enumerate(S["rungs"])]; y1 = dn(ppg(r)) if one and done(r) and r["y1"] > 0 else dn(r["y1"]); b = dn(r["real"]) if old else None
            rows.append([r["name"], int(r["yr"]), int(r["pick"]), int(r["rd"]), int(r["team_games"]) if r["yr"] == NOW else None, int(r["games"]), wk.get((*key, "S"), {"size": 0})["size"], int(r["hurt"]), int(r["benched"]), dn(ppg(r)) if r["games"] else None, o, M[S["rungs"].index(s)], M[S["rungs"].index(top)],
                         max(ever(dn(r["career"]), h), o) if r["games"] >= CAREER_FROM else None, dd, next(n for n, c in TIERS if o >= c), v, ([y1] + ([dn(r["y2"]), dn(r["y3"])] if three else []) + ([dn(y4[key])] if old else [])) if done(r) else [], b, dn(r["best_any"]) if three and r["best_any"] > 0 else None, int(r["best_yr"]) if three and r["best_any"] > 0 else None,
                         int(r["seasons"]) if three else None, int(r["hits"]) if three else None, dn(f1) if f1 >= h - 1e-9 and dn(ppg(r)) < h else None, dn(r["y24_proj"], 2), int(r["rk"]), int(r["of"]), M, ca])
            q = dict(zip(FIELDS, rows[-1])); assert M == sorted(M, reverse=True) and all((x < 50.1 or q["p"] >= g - .011) and (x > 49.8 or q["p"] < g + .001) for g, x in zip(S["rungs"], M)), q      # the projection is at a mark or above exactly when his odds there are 50% or more
            assert ca is None or (ca[S["rungs"].index(h)] == q["c"] and [x for x in ca if x is not None] == sorted([x for x in ca if x is not None], reverse=True)), (q, ca)
    L = [dict(zip(FIELDS, x)) for x in rows]; T = []; q = [x for x in L if x["yr"] <= LEARN]; assert len(q) == AH[pos]["n"] and sum(ge(x["b"], h) for x in q) == AH[pos]["hits"]
    for n, c in TIERS:
        g = [x for x in q if x["tier"] == n]; T.append(dict(tier=n, n=len(g), said=dn(sum(x["h"] for x in g) / len(g)) if g else None, hit=[sum(ge(x["b"], k) for x in g) for k in S["rungs"]], any=[sum(ge(x["bs"], k) for x in g) for k in S["rungs"]], now={str(y): sum(x["yr"] == y and x["tier"] == n for x in L) for y in (NOW, NOW - 1, LEARN + 1)}))
    high += [(x["h"], ge(x["b"], h)) for x in q if x["h"] >= HIGH]; Z = AH[pos]; out["pos"][pos] = dict(marks=S["rungs"], head=h, second=s, top=top, tiers=[dict(name=n, min=c, max=([101] + [x[1] for x in TIERS])[i]) for i, (n, c) in enumerate(TIERS)], over=over, start=start, miss=Z["miss"], fields=FIELDS, rows=rows, span=[2011, LEARN], matrix=T, grade=dict(n=Z["n"], hits=Z["hits"], auc=Z["auc"], early=Z["error"]["early"]["d"], late=Z["error"]["late"]["d"], end=Z["error"]["end"]["d"], order={k: Z["order"][k] for k in ("was", "now")}))
Y = json.load(open(os.path.join(ROOT, "data", "rookie-y2.json"))); live = {(p, x["pk"]): x for p, v in Y["pos"].items() for x in v["players"] if x["yr"] == NOW == Y["season"]}      # a second look: the live page counts games with a target, a carry or a snap, this one any stat line, so it can never have more. Only where it isn't ahead: from Thursday on it has games of a week that isn't over. The schedule check in refresh.py is the real guard
G = {(p, r[2]): dict(zip(FIELDS, r)) for p, v in out["pos"].items() for r in v["rows"] if r[1] == NOW}; both = [x for x in G if x in live and live[x]["k"] <= G[x]["k"]]; short = [G[x]["n"] for x in both if (live[x]["gp"] or 0) > G[x]["g"]]; assert not short, f"games missing from the weekly file: {short}"
print(f"games compared with the live rookie file (through week {Y['through']} of {Y['season']}): {len(both)} of {len(G)} rookies")
why = refresh.passed(out["season"], out["through"]); assert not why, why
out["bands"] = [{k: b[k] for k in ("lo", "hi", "said", "did", "who")} for b in AH["main"]]; out["high"] = dict(min=HIGH, n=len(high), hit=sum(b for _, b in high), said=round(sum(a for a, _ in high) / len(high)))
p = os.path.join(ROOT, "data", "rookies-beta.json"); json.dump(out, open(p, "w"), separators=(",", ":"), ensure_ascii=False); print("wrote", p, os.path.getsize(p) // 1024, "KB", {k: (len(v["rows"]), [t["n"] for t in v["matrix"]]) for k, v in out["pos"].items()})
