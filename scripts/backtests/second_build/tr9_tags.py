"""Trade 2 (plan item 9): the BUY / HOLD / SELL call for a contender (C:) and a rebuilder (R:), every player on the Trade Chart, from the Strategy call text in How it works and NUMBERS N85.
Ranks run over the players with a redraft value (the tags' own words). Choices the words leave open are marked (mine). usage: python3 tr9_tags.py"""
import re
from common import *
import market as K, panel as P, tr10_sell as T10, ss3_lineups as S3
import ss1_proj as S1
GAP = dict(QB=5, RB=6, WR=6, TE=5); YOUNG = dict(QB=26.5, RB=23.5, WR=25.5, TE=25.5); YOUNG_IR = dict(QB=29., RB=24.5, WR=27., TE=27.)


def models():
    """{key: (year in the league 1-3, Year 2-3 odds shown now, pre-draft tier, NFL games)} for the classes of 2024, 2025 and 2026: the odds are the site's own (item 11 checks them)"""
    o = {}; D = site("data/rookie-y2.json")
    for p, v in D["pos"].items():
        for x in v["players"]:
            if x["yr"] < NOW - 2: continue
            o[(p, K.key(x["n"]))] = dict(year=NOW - x["yr"] + 1, odds=x["s2"] if x.get("s2") is not None else x.get("now"), tier=x.get("ptier"), gp=x.get("gp") or 0, gid=x.get("gid"))
    return o


def tags(tag, me, md, inj, three=False):
    """{key: (C tag, its reason, R tag, its reason, dynasty rank, redraft rank, value)}. three: a hit season backs a young player in his NFL Years 1-3 only (the page's rule; How it works leaves that limit out)"""
    sf, rec, tep = K.fmt(tag); M = K.market(sf, rec, tep); slot = {s for r in S3.league(tag)["rosters"] for s in (r.get("reserve") or [])}; cap = dict(QB=24 if sf else 16, RB=36, WR=48, TE=18); o = {}; pid = {}
    for g, x in P.people().items():
        if g in P.GAMES: pid.setdefault((x["pos"] if x["pos"] != "FB" else "RB", K.key(x["name"])), []).append(g)
    for p in cap:
        L = [m for m in M.values() if m["pos"] == p and m["rd"] is not None and (m["rd"] > 0 or "IR" in {inj.get(a_) for a_ in {(p, K.key(m["name"]))} | m["also"]} or m["sid"] in slot)]; dy = {id(m): i + 1 for i, m in enumerate(sorted(sorted(L, key=lambda m: m["name"]), key=lambda m: -fix(m["v"], 0)))}; some = sum(m["rd"] > 0 for m in L); rd = {id(m): i + 1 if m["rd"] > 0 else some + 1 for i, m in enumerate(sorted(L, key=lambda m: -m["rd"]))}
        med = st.median(sorted((m["rd"] for m in L), reverse=True)[:cap[p]])
        for m in [m for m in M.values() if m["pos"] == p]:
            q = (p, K.key(m["name"])); hurt = {inj.get(a_) for a_ in {q} | m["also"]}; d, r = dy.get(id(m)), rd.get(id(m)); v = m["v"]; y = md.get(q); ir = "IR" in hurt or m["sid"] in slot; lost = ir and (m["rd"] or 0) < .25 * med; inside = r is not None and r <= cap[p]
            hits = P.best(max(pid[q], key=lambda g: P.GAMES[g][-1]["y"]), p, range(1999, NOW)) if q in pid else None; hit = hits is not None and hits >= P.MARK[p] and (not three or bool(y))
            backed = bool(y and ((y["odds"] or 0) >= 50 or (y["year"] == 1 and y["gp"] < 2 and y["tier"] in (("Blue Chip",) if p == "QB" else ("Blue Chip", "Cornerstone"))))) or hit
            c = why = rr = rwhy = None; a = m["age"] or 99; now = me["age"].get(q, int(a))
            if v >= 1500 or inside:
                if lost and v >= 2500: c, why = "SELL", "out for the season"
                elif d is None: pass
                elif v >= 2000 and (r - d >= GAP[p] or (d <= cap[p] and not inside)): c, why = "SELL", "dynasty rank ahead of redraft"
                elif inside and not ir and (d - r >= GAP[p] or (r <= 8 and d - r >= 4) or (r <= 12 and d >= 16)): c, why = "BUY", "redraft rank ahead of dynasty"
            if v >= 1500 or inside:
                gap = None if d is None else r - d
                if lost and v >= 3500 and a <= YOUNG_IR[p] and (y is None or backed): rr, rwhy = "BUY", "young and out for the season"
                elif not lost and a <= YOUNG[p] and gap is not None and gap >= 4 and backed: rr, rwhy = "BUY", "young, backed by a model"
                elif (me["flag"].get(q) or (None,))[0]: rr, rwhy = "SELL", "age flag"
                elif p in ("WR", "TE") and now >= 28 and d is not None and d - r >= GAP[p]: rr, rwhy = "SELL", "28 or older, redraft ahead"
                elif c == "SELL" and not ir and pid.get(q) and NOW - min(P.people_first(g) for g in pid[q]) >= 2 and not (y and backed): rr, rwhy = "SELL", "Year 3 or later, no model behind him"
            for a_ in {q} | m["also"]: o[a_] = (c, why, rr, rwhy, d, r, round(v))
    return o

if __name__ == "__main__":
    B = T10.base(); C, med = T10.cells(B); me = dict(flag=T10.current(C, med), age={}); md = models(); inj = {}
    for x in P.people().items():
        if x[1]["born"] and x[1]["first"] and x[1]["first"] >= 2005: me["age"][(x[1]["pos"] if x[1]["pos"] != "FB" else "RB", K.key(x[1]["name"]))] = P.age(x[1]["born"], 2026, 12, 22)
    for s, x in S1.FEED.items(): inj[({"FB": "RB"}.get(x["player"]["position"], x["player"]["position"]), K.key(x["player"]["first_name"] + x["player"]["last_name"]))] = x["player"].get("injury_status")
    for three, lab in ((False, "as How it works words it"), (True, "with the model check held to NFL Years 1-3, as the page has it")):
        names = collections.defaultdict(set); t2 = collections.Counter(); print("   " + lab + ":")
        for tag in "ABCDEF":
            mine = tags(tag, me, md, inj, three); n = same = 0; bad = []
            for r in priv(f"cap/chart_{tag}.json")["rows"]:
                p = re.match("[A-Z]+", r["chip"])
                if not p or p.group(0) not in P.MARK: continue
                q = (p.group(0), K.key(r["name"])); page = {t.split(":")[0]: (t.split(":")[1], w.split("\n")[0]) for t, w in r["tags"] if ":" in t}; a = mine.get(q)
                if not a: print("   not in my list:", r["name"]); continue
                for side, i in (("C", 0), ("R", 2)):
                    n += 1; g = page.get(side, (None, ""))
                    if a[i] == g[0]: same += 1; t2[(side, g[0] or "hold")] += 1
                    else: bad.append(f"{r['name']} {side}: mine {a[i] or 'hold'} ({a[i + 1] or '-'}; dynasty {a[4]}, redraft {a[5]}, value {a[6]}), page {g[0] or 'hold'} {g[1][:200]}"); names[r["name"]].add(side)
            print(f"  {'PASS' if same == n else 'MISS'} League {tag}: {n} calls, {same} the same"); [print("        ", b) for b in bad[:14]]; results.append(dict(item="9 C: / R: tags" + (", Years 1-3" if three else ""), what=f"League {tag}", n=n, same=same, ok=same == n))
        print("   players with any difference:", sorted(names), "; the same over six leagues:", dict(t2))
    # valued players FantasyCalc gives no redraft value at all and who aren't on injured reserve: the page leaves them out of both ranks, so they never get a tag
    M = K.market(*K.fmt("A")); slot = {s for r in S3.league("A")["rosters"] for s in (r.get("reserve") or [])}; cap = dict(QB=24, RB=36, WR=48, TE=18)
    for p in cap:
        L = sorted((m for m in M.values() if m["pos"] == p), key=lambda m: -m["v"]); no = [(m["name"], round(m["v"]), i + 1, inj.get((p, K.key(m["name"])))) for i, m in enumerate(L) if m["rd"] == 0 and m["v"] >= 2000 and i < cap[p] and inj.get((p, K.key(m["name"]))) != "IR" and m["sid"] not in slot]
        print(f"   League A, {p}s worth 2,000+ and inside the count on dynasty value, redraft value 0, not on IR, so no tag:", no)
    save("tr9")
